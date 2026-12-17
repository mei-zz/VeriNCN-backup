"""Run validation-only JSC v3 and the NCNC learning-rate counterfactual."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import sys
import time

import numpy as np
import torch
import pyarrow as pa
import pyarrow.parquet as pq
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from torch.nn import functional as F

V2 = Path(os.environ.get("JSC_V2_ROOT", "/home/collaborator/jsc_ncn_v2"))
sys.path.insert(0, str(V2))
from run_jsc import (OFFICIAL, UPSTREAM, build, checkpoint, csv_file, link_metrics, load, log,
                     negative_sampling, seed_all, source_hashes, write_json)
from jsc_data import adjacency, assert_absent, digest, hide_edges, oracle_labels, target_removed
from witness_model import WitnessHead, factors, pair_nll, rank2, shuffled_amplitude

VARIANTS = ("leg_graph", "leg_independent", "leg_shuffle")
DEV = torch.device("cuda")


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def original(dataset, seed):
    run = V2/"runs/formal_40_v1"/f"{dataset}_B0_s{seed}"
    cfg = json.loads((run/"config.json").read_text())
    meta = json.loads((run/"metadata.json").read_text())
    assert meta["source_sha256"] == source_hashes()
    done = json.loads((run/"summary.json").read_text())
    path = run/done["best_checkpoint"]
    return cfg, run, done, path


@torch.no_grad()
def mask_views(enc, base, head, x, train, cfg, calib=None):
    """Train-only mask intervention. Disjoint target blocks fit and diagnose calibration."""
    enc.eval()
    base.eval()
    n=len(x)
    ids=torch.randperm(len(train), generator=torch.Generator().manual_seed(28199)).to(DEV)
    size=min(512,len(train)//2)
    for i,pattern in enumerate(("independent","fixed","degree","independent","fixed","degree")):
        sub=ids[:size] if i<3 else ids[size:2*size]
        seed=cfg["seed"]*10000+780000+i
        visible=target_removed(train,sub,n)
        masked,hidden=hide_edges(visible,n,seed,.15,pattern)
        assert_absent(masked,train[sub],n)
        graph=adjacency(masked,n)
        h=enc(x,graph)
        edges=train[sub].T.sort(dim=0).values
        prepared=head.prepare(base,h,graph)
        parts=[]
        counts={k:dict(bridge_found=0,bridge_candidates=0,raw_found=0,raw_candidates=0,pool_found=0)
                for k in sorted(set((min(4,head.k),min(8,head.k),head.k)))}
        for e in edges.split(128,dim=1):
            node,role,p,valid,source,bridge,pool=head.proposals(base,h,graph,e,prepared,"bridge")
            labels=oracle_labels(hidden,e,pool,h.shape[0])
            # Labels for the selected candidates are obtained by node identity.
            chosen=(pool.node.unsqueeze(1)==node.unsqueeze(-1)) & pool.valid.unsqueeze(1)
            z=(chosen & labels.unsqueeze(1)).any(-1) & valid
            parts.append((p,source,valid,z,bridge))
            for k, row in counts.items():
                row["bridge_found"]+=int(z[:,:k].sum())
                row["bridge_candidates"]+=int(valid[:,:k].sum())
                row["raw_found"]+=int(labels[:,:k].sum())
                row["raw_candidates"]+=int(pool.valid[:,:k].sum())
                row["pool_found"]+=int(labels.sum())
        cols=tuple(torch.cat(col) for col in zip(*parts))
        yield i,pattern,seed,digest(masked),cols,counts


def features(p, source):
    return torch.stack((p.clamp(1e-6,1-1e-6).logit(),source.float()),dim=-1).cpu().numpy()


def calibration(enc,base,head,x,train,cfg):
    views=list(mask_views(enc,base,head,x,train,cfg))
    xs=np.concatenate([features(p,s)[v.cpu().numpy()] for _,_,_,_,(p,s,v,z,b),_ in views[:3]])
    ys=np.concatenate([z[v].cpu().numpy() for _,_,_,_,(p,s,v,z,b),_ in views[:3]])
    model=LogisticRegression(C=1000,max_iter=250).fit(xs,ys)
    coeff=(float(model.coef_[0,0]),float(model.intercept_[0]),float(model.coef_[0,1]))
    diagnostics=[]
    for i,pat,seed,graph_hash,(p,s,v,z,b),counts in views:
        rec=dict(view=i,part="fit" if i<3 else "diagnose",pattern=pat,mask_seed=seed,graph_sha256=graph_hash,
                 candidates=int(v.sum()),positive=int(z.sum()),bridge_coverage=float(b.any(-1)[v].float().mean()),
                 retrieval_by_k=counts)
        y=z[v].float().cpu().numpy()
        pr= p[v].cpu().numpy()
        pc=(coeff[0]*p.logit()+coeff[1]+coeff[2]*s).sigmoid()[v].cpu().numpy()
        for name,prob in (("raw",pr),("calibrated",pc)):
            bins=np.minimum((prob*10).astype(int),9)
            ece=sum(abs(prob[bins==j].mean()-y[bins==j].mean())*(bins==j).mean()
                    for j in range(10) if (bins==j).any())
            rec[name]=dict(mean_p=float(prob.mean()),brier=float(np.mean((prob-y)**2)),ece=float(ece),
                           ap=float(average_precision_score(y,prob)))
        diagnostics.append(rec)
    return coeff,diagnostics


def config_parser():
    p=argparse.ArgumentParser()
    p.add_argument("--dataset",choices=OFFICIAL,required=True)
    p.add_argument("--seed",type=int,required=True)
    p.add_argument("--run",type=Path,required=True)
    p.add_argument("--variant",choices=VARIANTS,default="leg_graph")
    p.add_argument("--mode",choices=("frozen","staged","joint","lr25"),default="frozen")
    p.add_argument("--epochs",type=int,default=4)
    p.add_argument("--k",type=int,default=12)
    p.add_argument("--aux",type=float,default=.05)
    p.add_argument("--retrieval",choices=("bridge","raw"),default="bridge")
    p.add_argument("--no-route",action="store_true")
    p.add_argument("--resume",action="store_true")
    p.add_argument("--stop-after",type=int,help="Return after a committed epoch for resume checks")
    return p.parse_args()


def scores(base, head, h, graph, edges, prep, calib, a, collect=False):
    # Keep upstream scorer ordering and evaluate all positive/negative edges
    # through the same batch-scoped candidate context.
    old=base(h,graph,edges.T).flatten()
    if a.variant == "off":
        return old,old,[]
    out,details=[],[]
    for e in edges.T.sort(dim=0).values.split(128,dim=1):
        add,d=head(base,h,graph,e,prep,calib,a.variant,a.retrieval,not a.no_route)
        out.append(add)
        if collect:
            details.append(d)
    return old,old+torch.cat(out),details


def recovery(enc,base,head,x,train,visible,pos,neg,calib,a,mask_seed,grad):
    # Same graph and candidates for joint, independent and shuffle likelihoods.
    query=torch.cat((pos[:128],neg[:128])).T.sort(dim=0).values
    masked,hidden=hide_edges(visible,len(x),mask_seed,.15,"independent")
    assert_absent(masked,pos,len(x))
    graph=adjacency(masked,len(x))
    with torch.set_grad_enabled(grad):
        h=enc(x,graph)
        prep=head.prepare(base,h,graph)
        sums=[]
        for e in query.split(128,dim=1):
            _,d=head(base,h,graph,e,prep,calib,a.variant,a.retrieval,not a.no_route)
            p=d["p"]
            node,role=d["node"],d["role"]
            u,v=e
            missing=torch.where(role==0,v[:,None],u[:,None])
            keys=(torch.minimum(missing,node)*len(x)+torch.maximum(missing,node))
            hidden_keys=(hidden.min(-1).values*len(x)+hidden.max(-1).values).sort().values
            from jsc_data import contains
            z=contains(hidden_keys,keys) & d["valid"]
            _,shuffled=factors(p,shuffled_amplitude(d["amplitude"],d["valid"]),d["bridge"])
            mask=d["bridge"]
            if a.variant=="rank2":
                reverse=torch.stack([shuffled_amplitude(t,d["valid"]) for t in d["amp_logits"].unbind(-1)],dim=-1)
                _,shuffled=rank2(p,reverse,d["valid"])
            joint,count=pair_nll(p,z,d["cov"],mask)
            independent,_=pair_nll(p,z,torch.zeros_like(d["cov"]),mask)
            shuffle,_=pair_nll(p,z,shuffled,mask)
            eligible=d["leg_support"] & d["valid"]
            marginal=F.binary_cross_entropy(p[eligible],z[eligible].to(p.dtype),reduction="sum")
            marginal0=F.binary_cross_entropy(d["p0"][eligible],z[eligible].to(p.dtype),reduction="sum")
            sums.append((joint,independent,shuffle,count,marginal,marginal0,eligible.sum()))
        joint,independent,shuffle,count,marginal,marginal0,legs=map(sum,zip(*sums))
        denom=count.clamp_min(1)
        loss=(joint-independent)/denom + marginal/legs.clamp_min(1)
    diag=dict(mask_seed=mask_seed,graph_hash=digest(masked),hidden_hash=digest(hidden),pairs=int(count),
              joint=float((joint/denom).detach()),independent=float((independent/denom).detach()),
              shuffle=float((shuffle/denom).detach()),legs=int(legs),
              leg_nll=float((marginal/legs.clamp_min(1)).detach()),
              leg_nll_before=float((marginal0/legs.clamp_min(1)).detach()))
    return loss,diag


@torch.no_grad()
def validation(enc,base,head,x,graph,valid,calib,a,cache=None,collect=False):
    for m in (enc,base,head):
        m.eval()
    torch.cuda.synchronize()
    start=time.perf_counter()
    if cache is None:
        h=enc(x,graph)
        prep=head.prepare(base,h,graph) if a.variant!="off" else None
    else:
        h,prep=cache
    query=torch.cat((valid["edge"],valid["edge_neg"]))
    y=np.arange(len(query))<len(valid["edge"])
    orig,final,detail=[],[],[]
    # Match v2's positive/negative scorer chunking for parity.
    for part in (valid["edge"],valid["edge_neg"]):
        for e in part.split(8192):
            old,new,rows=scores(base,head,h,graph,e,prep,calib,a,collect)
            orig.extend(old.cpu().tolist())
            final.extend(new.cpu().tolist())
            detail.extend(rows)
    torch.cuda.synchronize()
    return (link_metrics(np.array(final),y), np.array(orig),np.array(final),y,query.cpu().numpy(),detail,
            time.perf_counter()-start)


def export(run,result):
    metrics,old,new,y,edges,parts,_=result
    cn,k,degree,pmean,covmean,mu_norm,var_norm,dep_norm=[],[],[],[],[],[],[],[]
    candidates=[]
    coverage, reassigned, shift_mean=[],[],[]
    for d in parts:
        d={k:t.cpu().numpy() for k,t in d.items()}
        begin=len(cn)
        for i in range(len(d["cn"])):
            cn.append(int(d["cn"][i]))
            count=int(d["valid"][i].sum())
            k.append(count)
            coverage.append(int(d["leg_support"][i].sum()))
            reassigned.append(int(d["reassigned"][i].sum()))
            shift_mean.append(float(np.abs(d["leg_shift"][i,:count]).mean()) if count else 0.)
            degree.append(int(d["degree"][i].max()))
            pmean.append(float(d["p"][i,:count].mean()) if count else 0.)
            covmean.append(float(np.abs(d["cov"][i]).mean()))
            mu_norm.append(float(np.linalg.norm(d["mu"][i])))
            var_norm.append(float(np.linalg.norm(d["var_ind"][i])))
            dep_norm.append(float(np.linalg.norm(d["dep"][i])))
            edge=edges[begin+i]
            # Deterministic edge hash sampling within the reported CN groups.
            eid=hashlib.sha256(f"{edge[0]}:{edge[1]}".encode()).hexdigest()[:20]
            if int(eid,16)%13==0:
                for j in range(count):
                    candidates.append(dict(edge_hash=eid,node=int(d["node"][i,j]),rank=j+1,
                                           role=int(d["role"][i,j]),source=int(d["source"][i,j]),
                                           raw_p=float(d["raw_p"][i,j]),p=float(d["p"][i,j]),p0=float(d["p0"][i,j]),
                                           leg_shift=float(d["leg_shift"][i,j]),leg_supported=bool(d["leg_support"][i,j]),
                                           amplitude=float(d["amplitude"][i,j]),loading=float(d["load"][i,j]),
                                           connected=int(d["bridge"][i,j].sum()),selected=True))
    if not parts:
        cn=k=degree=[-1]*len(y)
        pmean=covmean=mu_norm=var_norm=dep_norm=[0.]*len(y)
    threshold=lambda s: float(np.partition(s[~y],-100)[-100])
    tb,tn=threshold(old),threshold(new)
    data=[]
    for i,(u,v) in enumerate(edges):
        eid=hashlib.sha256(f"{u}:{v}".encode()).hexdigest()[:20]
        data.append(dict(edge_hash=eid,u=int(u),v=int(v),label=bool(y[i]),base_logit=float(old[i]),logit=float(new[i]),
                         cn=cn[i],k=k[i],degree=degree[i],base_hit=bool(old[i]>tb),hit=bool(new[i]>tn)))
    pq.write_table(pa.Table.from_pylist(data),run/"per_edge_val.parquet")
    candidate_table=pa.Table.from_pylist(candidates) if candidates else pa.table({"edge_hash":pa.array([],type=pa.string())})
    pq.write_table(candidate_table,run/"per_candidate_val_sample.parquet")
    pq.write_table(pa.table(dict(edge_hash=[r["edge_hash"] for r in data],p_mean=pmean,cov_mean_abs=covmean,leg_supported_count=coverage,
                                 leg_reassigned_count=reassigned,leg_mean_abs_logit_shift=shift_mean,
                                 mu_norm=mu_norm,var_ind_norm=var_norm,var_dep_norm=dep_norm)),run/"joint_diagnostics.parquet")
    groups=[]
    masks={"cn0":np.array(cn)==0,"cn_pos":np.array(cn)>0,"k_lt2":np.array(k)<2,"k_ge2":np.array(k)>=2,
           "degree_le5":np.array(degree)<=5,"degree_gt5":np.array(degree)>5}
    for name,mask in masks.items():
        z=y&mask
        if z.any():
            groups.append(dict(group=name,n=int(mask.sum()),positive=int(z.sum()),
                               base_hits=float((old[z]>tb).mean()),hits=float((new[z]>tn).mean())))
    csv_file(run/"group_metrics.csv",groups)
    return dict(base_threshold=tb,threshold=tn,base_metrics=link_metrics(old,y),
                bridge_edge_fraction=float(np.mean(np.array(covmean)>0)),candidate_samples=len(candidates),
                leg_edge_coverage=float(np.mean(np.array(coverage)>0)),
                leg_candidate_coverage=sum(coverage)/max(1,sum(k)),
                leg_reassigned_fraction=sum(reassigned)/max(1,sum(coverage)),
                mean_abs_leg_logit_shift=float(np.mean(shift_mean)))


def main():
    a=config_parser()
    if not torch.cuda.is_available():
        raise RuntimeError("This experiment uses the verified CUDA environment")
    torch.set_num_threads(2)
    cfg,prior,prev,path=original(a.dataset,a.seed)
    x,train,valid,_,raw=load(cfg,DEV)
    expected=json.loads((prior/"data_split_hashes.json").read_text())
    hashes=dict(train=digest(train),features=digest(x),validation={k:digest(v) for k,v in valid.items()},raw_planetoid=raw)
    assert hashes==expected,"split/features differ from frozen B0"
    full=adjacency(train,len(x))
    enc,base,_unused=build(cfg,x)
    head=WitnessHead(cfg["dim"],k=a.k).to(DEV)
    source_prior=checksum(path)
    if a.mode!="lr25":
        ck=torch.load(path,map_location=DEV,weights_only=False)
        enc.load_state_dict(ck["model"][0])
        base.load_state_dict(ck["model"][1])
    models=(enc,base,head)
    optimizer=torch.optim.Adam((dict(params=enc.parameters(),lr=cfg["official"]["gnnlr"]),
                                dict(params=base.parameters(),lr=cfg["official"]["prelr"]),
                                dict(params=head.parameters(),lr=.002)))
    run=a.run
    resolved={**{k:v for k,v in vars(a).items() if k!="stop_after"},"run":str(run),"resume":False,"v2_root":str(V2),"base_checkpoint":str(path),
              "base_checkpoint_sha256":source_prior,"test_enabled":False,"official":cfg["official"],
              "baseline_val":prev["val"],"source_v3":{p.name:checksum(p) for p in
                  (Path(__file__).resolve(),Path(__file__).with_name("witness_model.py"),
                   Path(__file__).with_name("leg_update.py"))}}
    if a.resume:
        assert json.loads((run/"config_resolved.yaml").read_text())==resolved
        assert not (run/"summary.json").exists()
        saved=torch.load(run/"last.ckpt",map_location="cpu",weights_only=False)
        for m,st in zip(models,saved["model"]):m.load_state_dict(st)
        optimizer.load_state_dict(saved["optimizer"])
        if "rng" in saved:
            import random
            torch.set_rng_state(saved["rng"]["torch"])
            torch.cuda.set_rng_state_all(saved["rng"]["cuda"])
            np.random.set_state(saved["rng"]["numpy"])
            random.setstate(saved["rng"]["python"])
        start=saved["epoch"]+1
        calib=json.loads((run/"calibration.json").read_text())["coeff"]
        for name in ("train.jsonl","val.jsonl","train_schedule_events.jsonl","seed_and_neg_sampling_hashes.jsonl"):
            journal=run/name
            keep=[line for line in journal.read_text().splitlines() if json.loads(line)["epoch"]<start]
            journal.write_text("\n".join(keep)+"\n" if keep else "",encoding="utf8")
        best_epoch=saved["best_epoch"]
        assert (run/f"best_epoch_{best_epoch:03d}.ckpt").exists()
    else:
        run.mkdir(parents=True,exist_ok=False)
        write_json(run/"config_resolved.yaml",resolved)
        write_json(run/"environment.json",dict(platform=platform.platform(),python=sys.version,torch=torch.__version__,
                                               cuda=torch.version.cuda,gpu=torch.cuda.get_device_name()))
        (run/"git_commit.txt").write_text("NCNC upstream "+UPSTREAM+"\nV3 source hashes in config_resolved.yaml\n")
        write_json(run/"split_and_graph_hashes.json",hashes)
        calib,caldiag=((1.,0.,0.),[]) if a.variant=="off" else calibration(enc,base,head,x,train,cfg)
        write_json(run/"calibration.json",dict(coeff=calib,views=caldiag))
        start=1
    val0=validation(enc,base,head,x,full,valid,calib,a)
    if a.mode!="lr25" and not a.resume:
        assert np.max(np.abs(val0[1]-val0[2]))<=1e-5,"identity initialization failed"
        assert abs(val0[0]["hits100"]-prev["val"]["hits100"])<1e-7,"NCNC B0 replay mismatch"
        reference={tuple(sorted((int(r["u"]),int(r["v"])))):float(r["new_logit"])
                   for r in csv.DictReader((prior/"per_edge_val.csv").open())}
        error=max(abs(s-reference[tuple(sorted(map(int,e)))]) for s,e in zip(val0[1],val0[4]))
        assert error<=1e-5,("per-edge B0 replay",error)
        write_json(run/"identity_replay.json",dict(max_abs_delta=float(error),hits100=val0[0]["hits100"]))
    history=[json.loads(l) for l in (run/"train.jsonl").read_text().splitlines()] if a.resume else []
    if a.resume:
        best=torch.load(run/f"best_epoch_{best_epoch:03d}.ckpt",map_location="cpu",weights_only=False)["val"]["hits100"]
    else:
        best,best_epoch=-1.,0
    cum=float(sum(t["seconds"] for t in history))
    frozen_cache=None
    if a.mode=="frozen":
        with torch.no_grad():
            enc.eval()
            base.eval()
            h=enc(x,full)
            frozen_cache=(h,head.prepare(base,h,full) if a.variant!="off" else None)
    torch.cuda.reset_peak_memory_stats()
    for epoch in range(start,a.epochs+1):
        stage="frozen" if a.mode=="frozen" or (a.mode=="staged" and epoch<=a.epochs//2) else a.mode
        train_enc=stage in {"joint","lr25"}
        train_base=stage!="frozen"
        enc.requires_grad_(train_enc).train(train_enc)
        base.requires_grad_(train_base).train(train_base)
        head.train()
        scale=.25 if a.mode=="lr25" and epoch>5 else .1 if a.mode in {"joint","staged"} else 1.
        optimizer.param_groups[0]["lr"]=cfg["official"]["gnnlr"]*scale
        optimizer.param_groups[1]["lr"]=cfg["official"]["prelr"]*scale
        log(run/"train_schedule_events.jsonl",dict(epoch=epoch,stage=stage,encoder_train=train_enc,base_train=train_base,
                                                   lrs=[g["lr"] for g in optimizer.param_groups],aux=a.aux))
        link_epoch=epoch if a.mode=="lr25" else cfg["epochs"]+epoch
        seed_all(a.seed*100000+link_epoch)
        negative=negative_sampling(torch.stack(full.coo()[:2]),len(x))
        perm=torch.randperm(len(train),device=DEV)
        bs=cfg["batch"]
        start_time=time.perf_counter()
        losses=[]
        for b,ids in enumerate(perm[:len(perm)//bs*bs].split(bs)):
            optimizer.zero_grad(set_to_none=True)
            visible=target_removed(train,ids,len(x))
            graph=adjacency(visible,len(x))
            pos,neg=train[ids],negative[:,ids].T
            emb=enc(x,graph)
            prep=head.prepare(base,emb,graph) if a.variant!="off" else None
            _,sp,_=scores(base,head,emb,graph,pos,prep,calib,a)
            _,sn,_=scores(base,head,emb,graph,neg,prep,calib,a)
            link_loss=F.softplus(-sp).mean()+F.softplus(sn).mean()
            diag={}
            loss=link_loss
            if a.variant.startswith("leg_") and a.aux>0:
                rec,diag=recovery(enc,base,head,x,train,visible,pos,neg,calib,a,79000000+a.seed*100000+epoch*128+b,True)
                loss=loss+a.aux*rec
            assert torch.isfinite(loss)
            loss.backward()
            grad=torch.nn.utils.clip_grad_norm_(head.parameters(),5.)
            assert torch.isfinite(grad)
            optimizer.step()
            losses.append((float(loss.detach()),float(link_loss.detach()),float(grad)))
            log(run/"seed_and_neg_sampling_hashes.jsonl",dict(epoch=epoch,batch=b,link_epoch=link_epoch,
                target_hash=digest(pos),negative_hash=digest(neg),graph_hash=digest(visible),recovery=diag))
        torch.cuda.synchronize()
        sec=time.perf_counter()-start_time
        cum+=sec
        log(run/"train.jsonl",dict(epoch=epoch,seconds=sec,steps=len(losses),loss=float(np.mean([v[0] for v in losses])),
                                  link=float(np.mean([v[1] for v in losses])),head_grad=float(np.mean([v[2] for v in losses]))))
        val,*_=validation(enc,base,head,x,full,valid,calib,a,cache=frozen_cache)
        log(run/"val.jsonl",dict(epoch=epoch,**val))
        if val["hits100"]>best:
            best,best_epoch=val["hits100"],epoch
            checkpoint(run,"best.tmp",models,optimizer,epoch,val)
            (run/"best.tmp").replace(run/f"best_epoch_{best_epoch:03d}.ckpt")
        import random
        torch.save(dict(model=[m.state_dict() for m in models],optimizer=optimizer.state_dict(),
                        epoch=epoch,best_epoch=best_epoch,val=val,rng=dict(torch=torch.get_rng_state(),
                        cuda=torch.cuda.get_rng_state_all(),numpy=np.random.get_state(),python=random.getstate())),
                   run/"last.tmp")
        (run/"last.tmp").replace(run/"last.ckpt")
        print(a.run.name,epoch,val["hits100"],flush=True)
        if a.stop_after==epoch:
            return
    chosen=run/f"best_epoch_{best_epoch:03d}.ckpt"
    shutil.copyfile(chosen,run/"best.tmp")
    (run/"best.tmp").replace(run/"best.ckpt")
    saved=torch.load(chosen,map_location="cpu",weights_only=False)
    torch.save(saved["optimizer"],run/"optimizer_state.pt")
    torch.save(saved["rng"],run/"rng_state.pt")
    for m,st in zip(models,saved["model"]):m.load_state_dict(st)
    result=validation(enc,base,head,x,full,valid,calib,a,collect=True)
    diag=export(run,result)
    if a.variant!="off":
        # Held-out synthetic diagnostic at selected checkpoint, using a different
        # target block from calibration and masks from a disjoint seed range.
        gen=torch.Generator().manual_seed(979013)
        for i in range(3):
            ids=torch.randperm(len(train),generator=gen)[:256].to(DEV)
            visible=target_removed(train,ids,len(x))
            _,r=recovery(enc,base,head,x,train,visible,train[ids],train[ids].flip((0,)),calib,a,991013+i,False)
            log(run/"heldout_pair_nll.jsonl",r)
    # Dominant pair-score tensor contraction only. Excludes proposal sorting,
    # NCNC sparse scoring, GNN encoding and MLP FLOPs.
    pair_flops_upper_bound=4*len(result[3])*a.k*a.k*head.proj.out_features
    timing=dict(train_seconds=cum,infer_seconds=result[-1],val_edges_per_second=len(result[3])/result[-1],
                pair_matmul_flops_upper_bound=pair_flops_upper_bound,
                peak_allocated_mib=torch.cuda.max_memory_allocated()/2**20,parameters=sum(p.numel() for m in models for p in m.parameters()))
    write_json(run/"resource_profile.json",timing)
    write_json(run/"summary.json",dict(status="completed",best_epoch=saved["epoch"],val=result[0],
                                       last_epoch=a.epochs,**timing,**diag))
    (run/"run_summary.md").write_text(f"# {run.name}\n\nValidation Hits@100 {result[0]['hits100']:.6f}\n"
                                      f"Best epoch {saved['epoch']} of {a.epochs}\n")
    if result[0]["hits100"]<=prev["val"]["hits100"]:
        (run/"failure_analysis.md").write_text("Validation Hits@100 did not exceed the source B0. "
            "See paired arms, negative score threshold and same-checkpoint base score before attributing the difference.\n")


if __name__=="__main__":
    main()

