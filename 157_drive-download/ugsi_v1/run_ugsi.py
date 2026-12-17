"""Validation-only UGSI preparation and paired two-epoch joint fits."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import sys
import time

import numpy as np
import torch
from torch.nn import functional as F
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
import pyarrow as pa
import pyarrow.parquet as pq

V2 = Path(os.environ.get("JSC_V2_ROOT", "/home/collaborator/jsc_ncn_v2"))
sys.path.insert(0, str(V2))
from run_jsc import (UPSTREAM, build, digest, link_metrics, loaddataset, negative_sampling,
                     proposal_embeddings, propose, seed_all, source_hashes)
from jsc_data import adjacency, assert_absent, hide_edges, oracle_labels, target_removed
from torch_geometric.data import Data
from torch_geometric.data.data import DataEdgeAttr, DataTensorAttr
from torch_geometric.data.storage import GlobalStorage
from ugsi import UGSIHead


MODES = ("ncnc","mlp","b2","b3","concat","lite","no_u","shuffle","drop_lh","rel","rel_no_u","rel_shuffle","p_rank")
DEV=torch.device("cuda")


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def write(path,data):
    path.write_text(json.dumps(data,indent=2,allow_nan=False)+"\n",encoding="utf8")


def journal(path,data):
    with path.open("a",encoding="utf8") as f:
        f.write(json.dumps(data,allow_nan=False)+"\n")


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sources():
    p=Path(__file__).resolve()
    return {f.name:checksum(f) for f in (p,p.with_name("ugsi.py"))}


def archive(dataset,seed):
    run=V2/"runs/formal_40_v1"/f"{dataset}_B0_s{seed}"
    cfg=read(run/"config.json")
    assert read(run/"metadata.json")["source_sha256"]==source_hashes()
    ck=run/read(run/"summary.json")["best_checkpoint"]
    return run,cfg,ck


def host(cfg,x,ck):
    enc,base,_=build(cfg,x)
    ckpt=torch.load(ck,map_location=x.device,weights_only=False)
    enc.load_state_dict(ckpt["model"][0])
    base.load_state_dict(ckpt["model"][1])
    return enc,base


@torch.no_grad()
def cache_candidates(base,h,graph,edges,k,labels=None):
    adj_a,adj_b,_=graph.coo()
    keys=(adj_a*len(h)+adj_b).sort().values
    prepared=proposal_embeddings(base,h)
    parts=[]
    for pairs in edges.T.sort(dim=0).values.split(256,dim=1):
        c=propose(base,h,graph,pairs,k,prepared)
        node,role,p,valid,cn=c.node,c.role,c.p,c.valid,c.cn_count
        lookup=node.unsqueeze(-1)*len(h)+node.unsqueeze(-2)
        loc=torch.searchsorted(keys,lookup).clamp_max(len(keys)-1)
        bridge=(keys[loc]==lookup)&valid.unsqueeze(-1)&valid.unsqueeze(-2)&(role.unsqueeze(-1)!=role.unsqueeze(-2))
        row=(node,role,p,valid,cn,bridge)
        if labels is not None:
            row=(*row,oracle_labels(labels,pairs,c,len(h)))
        parts.append(tuple(t.cpu() for t in row))
    return tuple(torch.cat(ts) for ts in zip(*parts))


def raw_calibration(enc,base,x,train,cfg,k):
    ids=torch.randperm(len(train),generator=torch.Generator().manual_seed(39031)).to(DEV)
    size=min(512,len(train)//2)
    views=[]
    for i,pattern in enumerate(("independent","fixed","degree","independent","fixed","degree")):
        selected=ids[:size] if i<3 else ids[size:2*size]
        visible=target_removed(train,selected,len(x))
        mask_seed=310000+cfg["seed"]*100+i
        masked,hidden=hide_edges(visible,len(x),mask_seed,.15,pattern)
        assert_absent(masked,train[selected],len(x))
        graph=adjacency(masked,len(x))
        with torch.no_grad():
            p=cache_candidates(base,enc(x,graph),graph,train[selected],k,hidden)
        vals=p[2][p[3]].clamp(1e-6,1-1e-6).numpy()
        labels=p[-1][p[3]].numpy()
        views.append((vals,labels,pattern,mask_seed,digest(masked),digest(hidden)))
    logits=lambda p:np.log(p)-np.log1p(-p)
    p,y=(np.concatenate([v[i] for v in views[:3]]) for i in (0,1))
    cal=LogisticRegression(C=1000,max_iter=250).fit(logits(p)[:,None],y)
    slope,intercept=float(cal.coef_[0,0]),float(cal.intercept_[0])
    def prob(p):
        return 1/(1+np.exp(-np.clip(slope*logits(p)+intercept,-20,20)))
    fitted=prob(p)
    logs=np.log(np.maximum(fitted*(1-fitted),1e-8))
    ctr,temp=float(np.median(logs)),float(max(.2,np.std(logs)))
    result=[]
    def metrics(pred,y):
        bins=np.minimum((pred*10).astype(int),9)
        ece=sum(abs(pred[bins==i].mean()-y[bins==i].mean())*(bins==i).mean()
                for i in range(10) if (bins==i).any())
        return dict(mean=float(pred.mean()),brier=float(np.mean((pred-y)**2)),ece=float(ece),
                    ap=float(average_precision_score(y,pred)),above_half=float(np.mean(pred>.5)))
    for i,(p,y,pattern,seed,mhash,hhash) in enumerate(views):
        result.append(dict(used_for_fit=i<3,pattern=pattern,seed=seed,mask_sha256=mhash,hidden_sha256=hhash,
                           n=len(y),positives=int(y.sum()),raw=metrics(p,y),calibrated=metrics(prob(p),y)))
    return dict(slope=slope,intercept=intercept,center=ctr,temperature=temp,views=result)


def prepare(args):
    started=time.perf_counter()
    r,cfg,ck=archive(args.dataset,args.seed)
    seed_all(args.seed)
    with torch.serialization.safe_globals([Data,DataEdgeAttr,DataTensorAttr,GlobalStorage]):
        data,split=loaddataset(args.dataset,False)
    x=data.x.to(DEV)
    train=split["train"]["edge"].to(DEV)
    valid={k:v.to(DEV) for k,v in split["valid"].items()}
    assert_absent(train,valid["edge"],len(x))
    hashes=read(r/"data_split_hashes.json")
    assert hashes["train"]==digest(train) and hashes["features"]==digest(x)
    assert hashes["validation"]=={k:digest(v) for k,v in valid.items()}
    enc,base=host(cfg,x,ck)
    enc.eval()
    base.eval()
    enc.requires_grad_(False)
    base.requires_grad_(False)
    cal=raw_calibration(enc,base,x,train,cfg,args.k)
    full=adjacency(train,len(x))
    query=torch.cat((valid["edge"],valid["edge_neg"]))
    with torch.no_grad():
        full_emb=enc(x,full)
        val_cache=cache_candidates(base,full_emb,full,query,args.k)
        old_scores=torch.cat([base(full_emb,full,chunk.T).flatten().cpu()
                              for part in (valid["edge"],valid["edge_neg"]) for chunk in part.split(8192)])
    with (r/"per_edge_val.csv").open() as f:
        ref={(int(row["u"]),int(row["v"])):float(row["new_logit"]) for row in csv.DictReader(f)}
    ref_score=np.array([ref[tuple(sorted(e))] for e in query.cpu().tolist()])
    replay=float(np.max(np.abs(ref_score-old_scores.numpy())))
    assert replay<=1e-5,("frozen NCNC logits",replay)
    def calibrated(cache):
        node,role,p,valid,cn,bridge=cache
        p=(p.clamp(1e-6,1-1e-6).logit()*cal["slope"]+cal["intercept"]).sigmoid().clamp(1e-6,1-1e-6)*valid
        return node,role,p,valid,cn,bridge
    val_cache=calibrated(val_cache)
    schedule=[]
    for ep in range(1,args.epochs+1):
        seed=cfg["seed"]*100000+cfg["epochs"]+ep
        seed_all(seed)
        neg=negative_sampling(torch.stack(full.coo()[:2]),len(x))
        perm=torch.randperm(len(train),device=DEV)
        bs=cfg["batch"]
        batches=[]
        for ids in perm[:len(perm)//bs*bs].split(bs):
            visible=target_removed(train,ids,len(x))
            g=adjacency(visible,len(x))
            pos,negative=train[ids],neg[:,ids].T
            with torch.no_grad():
                cache=calibrated(cache_candidates(base,enc(x,g),g,torch.cat((pos,negative)),args.k))
            batches.append(dict(ids=ids.cpu(),negative=negative.cpu(),candidate=cache,
                                graph_hash=digest(visible),target_hash=digest(pos),negative_hash=digest(negative)))
        schedule.append(dict(epoch=ep,seed=seed,batches=batches))
    args.cache.parent.mkdir(parents=True,exist_ok=True)
    if args.cache.exists():raise FileExistsError(args.cache)
    obj=dict(x=x.cpu(),train=train.cpu(),valid={k:v.cpu() for k,v in valid.items()},
             candidates=val_cache,schedule=schedule,split_hash=hashes,source=sources(),
             cfg=cfg,checkpoint=str(ck),checkpoint_sha=checksum(ck),calibration=cal,
             replay_max_error=replay,k=args.k,prepare_wall_seconds=time.perf_counter()-started)
    tmp=args.cache.with_suffix(".tmp")
    torch.save(obj,tmp)
    tmp.replace(args.cache)
    write(args.cache.with_suffix(".calibration.json"),cal)
    print("prepared",args.cache,"replay_error",replay,"Brier",cal["views"][3]["raw"]["brier"],cal["views"][3]["calibrated"]["brier"],flush=True)


def correction(head,h,edges,cache,uncertainty,mode,keep=False):
    if mode=="ncnc":
        return h.new_zeros(len(edges)),{}
    parts,details=[],[]
    for start in range(0,len(edges),256):
        end=start+256
        add,info=head(h,edges[start:end].T.sort(dim=0).values,
                      *(v[start:end] for v in cache),uncertainty,mode)
        parts.append(add)
        if keep:details.append({k:v.cpu().numpy() for k,v in info.items()})
    return torch.cat(parts),{k:np.concatenate([r[k] for r in details]) for k in details[0]} if keep else {}


@torch.no_grad()
def evaluate(enc,base,head,x,train,valid,cache,uncertainty,mode,keep=False):
    for m in (enc,base,head):m.eval()
    query=torch.cat((valid["edge"],valid["edge_neg"]))
    y=np.arange(len(query))<len(valid["edge"])
    torch.cuda.synchronize()
    t=time.perf_counter()
    full=adjacency(train,len(x))
    h=enc(x,full)
    old=torch.cat([base(h,full,chunk.T).flatten()
                   for part in (valid["edge"],valid["edge_neg"]) for chunk in part.split(8192)])
    add,info=correction(head,h,query,cache,uncertainty,mode,keep)
    new=(old+add).cpu().numpy()
    torch.cuda.synchronize()
    return link_metrics(new,y),time.perf_counter()-t,new,old.cpu().numpy(),query.cpu().numpy(),y,info


def fit(args):
    obj=torch.load(args.cache,map_location="cpu",weights_only=False)
    cfg=obj["cfg"]
    assert obj["source"]==sources()
    assert obj["checkpoint_sha"]==checksum(Path(obj["checkpoint"]))
    x,train=obj["x"].to(DEV),obj["train"].to(DEV)
    valid={k:v.to(DEV) for k,v in obj["valid"].items()}
    vc=tuple(v.to(DEV) for v in obj["candidates"])
    seed_all(cfg["seed"])
    enc,base=host(cfg,x,obj["checkpoint"])
    head=UGSIHead(cfg["dim"]).to(DEV)
    models=(enc,base,head)
    opt=torch.optim.Adam([dict(params=enc.parameters(),lr=.1*cfg["official"]["gnnlr"]),
                          dict(params=base.parameters(),lr=.1*cfg["official"]["prelr"]),
                          dict(params=head.parameters(),lr=.002)])
    mode=args.arm
    cal=obj["calibration"]
    uncertainty=(cal["center"],cal["temperature"])
    run=args.run
    settings=dict(arm=mode,dataset=cfg["dataset"],seed=cfg["seed"],epochs=len(obj["schedule"]),k=obj["k"],
                  cache=str(args.cache.resolve()),cache_sha=checksum(args.cache),checkpoint=obj["checkpoint"],
                  checkpoint_sha=obj["checkpoint_sha"],upstream_commit=UPSTREAM,source=sources(),test=False,
                  lr=[p["lr"] for p in opt.param_groups],loss="two-class softplus",mode="joint with frozen candidates")
    start=1
    best=-1.
    if args.resume:
        assert read(run/"config.json")==settings and not (run/"summary.json").exists()
        saved=torch.load(run/"last.ckpt",map_location=DEV,weights_only=False)
        for m,w in zip(models,saved["models"]):m.load_state_dict(w)
        opt.load_state_dict(saved["optimizer"])
        start,best=saved["epoch"]+1,saved["best"]
    else:
        run.mkdir(parents=True,exist_ok=False)
        write(run/"config.json",settings)
        write(run/"split_hash.json",obj["split_hash"])
        write(run/"calibration.json",cal)
        write(run/"environment.json",dict(torch=torch.__version__,cuda=torch.version.cuda,gpu=torch.cuda.get_device_name()))
        write(run/"batch_hashes.json",[
            dict(epoch=ep["epoch"],seed=ep["seed"],batches=[
                {k:b[k] for k in ("graph_hash","target_hash","negative_hash")} for b in ep["batches"]])
            for ep in obj["schedule"]])
        _,_,new,old,*_=evaluate(enc,base,head,x,train,valid,vc,uncertainty,mode)
        assert np.array_equal(new,old),"zero-initialization replay"
    torch.cuda.reset_peak_memory_stats()
    for ep in obj["schedule"][start-1:]:
        seed_all(ep["seed"])
        for m in models:m.train()
        losses,grad=[],[]
        torch.cuda.synchronize()
        t=time.perf_counter()
        for b in ep["batches"]:
            ids,neg=b["ids"].to(DEV),b["negative"].to(DEV)
            pos=train[ids]
            visible=target_removed(train,ids,len(x))
            assert digest(visible)==b["graph_hash"]
            g=adjacency(visible,len(x))
            h=enc(x,g)
            cache=tuple(v.to(DEV) for v in b["candidate"])
            add,_=correction(head,h,torch.cat((pos,neg)),cache,uncertainty,mode)
            oldp,oldn=base(h,g,pos.T).flatten(),base(h,g,neg.T).flatten()
            p,n=add.split(len(ids))
            loss=F.softplus(-oldp-p).mean()+F.softplus(oldn+n).mean()
            assert torch.isfinite(loss)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            gn=torch.nn.utils.clip_grad_norm_(head.parameters(),5.)
            assert torch.isfinite(gn)
            opt.step()
            losses.append(float(loss.detach()))
            grad.append(float(gn))
        torch.cuda.synchronize()
        seconds=time.perf_counter()-t
        val,*_=evaluate(enc,base,head,x,train,valid,vc,uncertainty,mode)
        entry=dict(epoch=ep["epoch"],seed=ep["seed"],loss=float(np.mean(losses)),
                   head_grad_mean=float(np.mean(grad)),train_seconds=seconds,**val)
        journal(run/"curve.jsonl",entry)
        save=dict(models=[m.state_dict() for m in models],optimizer=opt.state_dict(),epoch=ep["epoch"],
                  val=val,rng_seed=ep["seed"])
        if val["hits100"]>best:
            best=val["hits100"]
            torch.save(save,run/"best.tmp")
            (run/"best.tmp").replace(run/"best.ckpt")
        save["best"]=best
        torch.save(save,run/"last.tmp")
        (run/"last.tmp").replace(run/"last.ckpt")
        print(run.name,entry,flush=True)
    chosen=torch.load(run/"best.ckpt",map_location=DEV,weights_only=False)
    for m,w in zip(models,chosen["models"]):m.load_state_dict(w)
    val,inf,new,old,query,y,info=evaluate(enc,base,head,x,train,valid,vc,uncertainty,mode,True)
    p=vc[2].cpu().numpy()
    group=vc[4].cpu().numpy()
    t=np.partition(new[~y],-100)[-100]
    degree=torch.bincount(train.flatten(),minlength=len(x)).cpu().numpy()[query].max(1)
    mean_var=(p*(1-p)).sum(1)/np.maximum(vc[3].sum(1).cpu().numpy(),1)
    pq.write_table(pa.table(dict(u=query[:,0],v=query[:,1],label=y,logit=new,base_logit=old,
                                 cn=group,k=vc[3].sum(1).cpu().numpy(),p_sum=p.sum(1),hit100=new>t,
                                 degree=degree,mean_variance=mean_var)),
                   run/"per_edge_val.parquet")
    if info:np.savez_compressed(run/"interaction_arrays.npz",**info,node=vc[0].cpu().numpy(),probability=p,
                                valid=vc[3].cpu().numpy(),role=vc[1].cpu().numpy())
    groups={}
    for tag,mask in (("cn0",group==0),("cn1",group==1),("cn2plus",group>=2),("degree_le5",degree<=5),("degree_gt5",degree>5)):
        take=y&mask
        groups[tag]=dict(positives=int(take.sum()),hits100=float(np.mean(new[take]>t)) if take.any() else None)
    write(run/"group_metrics.json",groups)
    entries=[json.loads(l) for l in (run/"curve.jsonl").read_text().splitlines()]
    by_epoch={r["epoch"]:r for r in entries}
    diag={}
    if info:
        active=vc[3].cpu().numpy()
        diag["nonidentical_membership_fraction"]=float(np.mean(np.abs(info["high"][active]-info["natural"][active])>1e-7))
        diag["p_above_half_fraction"]=float(np.mean(p[active]>.5))
        diag["mean_abs_branch_contribution"]=np.abs(info["contribution"]).mean(0).tolist()
    write(run/"summary.json",dict(val=val,last=by_epoch[len(obj["schedule"])],best_epoch=chosen["epoch"],
                                  wall_train=sum(q["train_seconds"] for q in by_epoch.values()),
                                  infer_seconds_cached=inf,edges_per_second_cached=len(y)/inf,
                                  prepare_seconds_shared=obj["prepare_wall_seconds"],
                                  parameters=sum(v.numel() for m in (models if mode!="ncnc" else models[:2]) for v in m.parameters()),
                                  peak_mib=torch.cuda.max_memory_allocated()/2**20,**diag))


def main():
    p=argparse.ArgumentParser()
    p.add_argument("stage",choices=("prepare","fit"))
    p.add_argument("--dataset",choices=("Cora","Pubmed"))
    p.add_argument("--seed",type=int)
    p.add_argument("--epochs",type=int,default=2)
    p.add_argument("--k",type=int,default=12)
    p.add_argument("--arm",choices=MODES)
    p.add_argument("--cache",type=Path,required=True)
    p.add_argument("--run",type=Path)
    p.add_argument("--resume",action="store_true")
    a=p.parse_args()
    torch.set_num_threads(2)
    if not torch.cuda.is_available():raise RuntimeError("CUDA required for this matrix")
    if a.stage=="prepare":
        if a.dataset is None or a.seed is None:p.error("prepare requires dataset and seed")
        prepare(a)
    else:
        if a.arm is None or a.run is None:p.error("fit requires arm and run")
        fit(a)


if __name__=="__main__":
    main()

