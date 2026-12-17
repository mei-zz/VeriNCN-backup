"""Author ELPH with explicit shared-protocol adaptation; validation only."""
import os
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):
    os.environ.setdefault(key,'2')
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import random
import sys
import time
from types import SimpleNamespace
import numpy as np
import torch

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
OFFICIAL=ROOT/'PAPER_BUDDY_BASELINE_20261018/third_party/BUDDY_official'
sys.path.insert(0,str(OFFICIAL))
from src.models.elph import ELPH
import src.hashing as hashing
hashing.tqdm=lambda values,*a,**kw:values
torch.set_num_threads(2)
DATASETS=('cora','pubmed','citeseer')


def write(path,obj):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_text(json.dumps(obj,indent=2,allow_nan=False),encoding='utf8');os.replace(tmp,path)


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def ah(array):return hashlib.sha256(np.ascontiguousarray(array).tobytes()).hexdigest()


def verify():
    for rel,h in json.loads((HERE/'SOURCE_FREEZE.json').read_text())['files'].items():
        assert sha(ROOT/rel)==h,'SOURCE_CHANGED '+rel


def config(ds):
    c=json.loads((HERE/'config.json').read_text())['model']
    return SimpleNamespace(**c,max_hash_hops=3 if ds=='pubmed' else 2,feature_dropout=.2 if ds=='pubmed' else .5)


def arrays(ds):
    p=ROOT/'PAPER_THREE_INNOVATIONS_FINAL_20261017/common_inputs'/(ds+'.npz')
    with np.load(p,allow_pickle=False) as z:
        assert set(z.files)=={'x','train','valid_pos','valid_neg'},'TRAIN_VALID_ONLY_INPUT_EXPECTED'
        return {k:z[k].copy() for k in z.files}


def schedule(ds,seed):
    return np.load(ROOT/'BUDGET20_20261017/schedules'/ds/('negatives_seed'+str(seed)+'.npy'),mmap_mode='r')


def canonical(pairs):
    return np.sort(np.asarray(pairs,dtype=np.int64).reshape(-1,2),axis=1)


class Graph:
    def __init__(self,a):
        self.n=len(a['x'])
        tr=np.unique(canonical(a['train']),axis=0)
        self.train=torch.as_tensor(tr,device='cuda')
        self.keys=self.train[:,0]*self.n+self.train[:,1]
        loops=torch.arange(self.n,device='cuda').repeat(2,1)
        self.edges=torch.cat((self.train.T,self.train.flip(1).T,loops),1)
        self.e=len(tr)
        self.loops_keep=torch.ones(self.n,dtype=torch.bool,device='cuda')
        self.x=torch.as_tensor(a['x'],dtype=torch.float32,device='cuda')

    def masked(self,positive_pairs):
        if not len(positive_pairs):return self.edges
        pairs=torch.sort(positive_pairs,dim=1).values
        key=pairs[:,0]*self.n+pairs[:,1]
        ix=torch.searchsorted(self.keys,key)
        keep=torch.ones(self.e,dtype=torch.bool,device='cuda');keep[ix]=False
        return self.edges[:,torch.cat((keep,keep,self.loops_keep))]


def logits(model,features,hashes,cards,pairs):
    # Canonicalization is explicit because the official labeling vector is ordered.
    pairs=torch.sort(pairs,dim=1).values
    sf=model.elph_hashes.get_subgraph_features(pairs,hashes,cards).float()
    return model.predictor(sf,features[pairs]).view(-1)


def metrics(ps,ns):
    from sklearn.metrics import roc_auc_score,average_precision_score
    rank=1+.5*((ns>=ps[:,None]).sum(1)+(ns>ps[:,None]).sum(1))
    score=np.r_[ps,ns.ravel()].astype(np.float64);y=np.r_[np.ones(len(ps)),np.zeros(ns.size)]
    return dict(mrr=float((1/rank).mean()),hits10=float((rank<=10).mean()),hits20=float((rank<=20).mean()),
        ce=float((np.logaddexp(0,score)-y*score).mean()),auc=float(roc_auc_score(y,score)),ap=float(average_precision_score(y,score)))


@torch.no_grad()
def evaluate(model,graph,a,dest,epoch):
    model.eval();start=time.perf_counter()
    features,hashes,cards=model(graph.x,graph.edges);cards=cards.cuda()
    def score(raw):
        pairs=torch.as_tensor(canonical(raw),dtype=torch.long,device='cuda');values=[]
        for start in range(0,len(pairs),4096):
            values.append(logits(model,features,hashes,cards,pairs[start:start+4096]).cpu().numpy())
        return np.concatenate(values)
    ps=score(a['valid_pos']);ns=score(a['valid_neg']).reshape(a['valid_neg'].shape[:2])
    np.savez_compressed(dest/('validation_epoch'+str(epoch)+'.npz'),positive=ps,negative=ns)
    torch.cuda.synchronize()
    return metrics(ps,ns),time.perf_counter()-start


def sanity():
    verify();torch.manual_seed(9919);np.random.seed(9919)
    a=dict(x=np.arange(40,dtype=np.float32).reshape(8,5)/40,
        train=np.array([[0,1],[0,2],[1,2],[1,3],[2,4],[4,5],[5,6]],dtype=np.int64))
    graph=Graph(a);c=config('cora');c.hidden_channels=16
    model=ELPH(c,5).cuda().eval()
    target=torch.tensor([[0,1],[1,3]],device='cuda')
    masked=graph.masked(target)
    tr=canonical(a['train']);remove=np.isin(tr[:,0]*8+tr[:,1],[1,11])
    manual=Graph(dict(x=a['x'],train=tr[~remove]))
    with torch.no_grad():
        x1,h1,c1=model(graph.x,masked);x2,h2,c2=model(manual.x,manual.edges)
        assert torch.allclose(x1,x2,atol=1e-6)
        for hop in h1:
            assert torch.equal(h1[hop]['minhash'],h2[hop]['minhash'])
            assert torch.equal(h1[hop]['hll'],h2[hop]['hll'])
        one=logits(model,x1,h1,c1.cuda(),target)
        two=logits(model,x1,h1,c1.cuda(),target.flip(1))
        assert torch.allclose(one,two,atol=1e-7)
    row=dict(state='PASS',batch_positive_target_deletion=True,manual_graph_hashes_and_embeddings_match=True,
        canonical_endpoint_invariance=True,isolated_high_node_included=True,profiles={})
    del model,graph,manual,x1,x2,h1,h2,c1,c2
    torch.cuda.empty_cache()
    for ds in DATASETS:
        row['profiles'][ds]=profile(ds)
        torch.cuda.empty_cache()
    raw_bytes=sum(x['parameter_count']*4*6 for x in row['profiles'].values())
    row['raw_weight_storage_upper_estimate']=raw_bytes+18*128*1024
    write(HERE/'reports/SANITY.json',row)
    return row


def profile(ds):
    a=arrays(ds);g=Graph(a);c=config(ds)
    torch.cuda.reset_peak_memory_stats();model=ELPH(c,g.x.shape[1]).cuda();model.train()
    opt=torch.optim.Adam(model.parameters(),lr=c.lr,weight_decay=c.weight_decay)
    neg=np.asarray(schedule(ds,0)[0,:512]);pp=np.r_[canonical(a['train'][:512]),canonical(neg)]
    pairs=torch.as_tensor(pp,dtype=torch.long,device='cuda');y=torch.cat((torch.ones(512),torch.zeros(512))).cuda()
    edge=g.masked(pairs[:512]);start=time.perf_counter()
    opt.zero_grad(set_to_none=True);x,h,card=model(g.x,edge)
    score=logits(model,x,h,card.cuda(),pairs)
    loss=torch.nn.functional.binary_cross_entropy_with_logits(score,y);assert torch.isfinite(loss)
    loss.backward();assert all(torch.isfinite(p.grad).all() for p in model.parameters() if p.grad is not None)
    opt.step();torch.cuda.synchronize()
    return dict(parameter_count=sum(p.numel() for p in model.parameters()),peak_allocated_mib=torch.cuda.max_memory_allocated()/2**20,
        batch_size=1024,forward_backward_seconds=time.perf_counter()-start,finite_loss_gradient=True)


def save_checkpoint(path,model,ds,seed,epoch,c):
    tmp=path.with_suffix(path.suffix+'.tmp')
    # Lossless compression preserves original float32 parameters, saves scarce disk.
    with gzip.open(tmp,'wb',compresslevel=1) as handle:
        torch.save(dict(epoch=epoch,dataset=ds,seed=seed,model=model.state_dict(),config=vars(c)),handle)
    os.replace(tmp,path)
    return sha(path)


def run(ds,seed):
    verify();dest=HERE/'results'/ds/('seed_'+str(seed))/'ELPH';dest.mkdir(parents=True,exist_ok=True)
    if (dest/'result.json').exists():return json.loads((dest/'result.json').read_text())
    random.seed(seed);np.random.seed(seed);torch.manual_seed(seed);torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic=True;torch.backends.cudnn.benchmark=False
    a=arrays(ds);g=Graph(a);c=config(ds);model=ELPH(c,g.x.shape[1]).cuda()
    opt=torch.optim.Adam(model.parameters(),lr=c.lr,weight_decay=c.weight_decay)
    plan=schedule(ds,seed);assert len(plan)==20
    # Same occurrence population as the NCNC/BUDDY20 protocol.
    pos=np.concatenate((a['train'],a['train'][:,::-1]));n=g.n
    pool_keys=np.unique(np.minimum(plan[:5,:,0],plan[:5,:,1])*n+np.maximum(plan[:5,:,0],plan[:5,:,1]))
    pool=np.column_stack((pool_keys//n,pool_keys%n))
    rng=np.random.RandomState(20261018+seed*997+DATASETS.index(ds)*1000003)
    torch.cuda.reset_peak_memory_stats();started=time.perf_counter();history=[];trace=[];curves={};checkpoints={}
    for epoch in range(1,101):
        start=time.perf_counter()
        neg=np.asarray(plan[epoch-1]).copy() if epoch<=20 else pool[rng.randint(len(pool),size=len(pos))]
        pp=np.concatenate((pos,neg));y=torch.cat((torch.ones(len(pos)),torch.zeros(len(neg)))).cuda()
        pairs=torch.as_tensor(canonical(pp),dtype=torch.long,device='cuda');perm=torch.randperm(len(pairs),device='cuda')
        model.train();total=0.;seen=0
        for batch,start_at in enumerate(range(0,len(pairs),c.batch_size)):
            ix=perm[start_at:start_at+c.batch_size]
            opt.zero_grad(set_to_none=True)
            edge=g.masked(pairs[ix][y[ix]>.5])
            features,hashes,cards=model(g.x,edge)
            score=logits(model,features,hashes,cards.cuda(),pairs[ix])
            loss=torch.nn.functional.binary_cross_entropy_with_logits(score,y[ix]);assert torch.isfinite(loss)
            loss.backward();opt.step();total+=float(loss)*len(ix);seen+=len(ix)
            if batch%25==0:
                write(dest/'progress.json',dict(state='TRAINING',dataset=ds,seed=seed,epoch=epoch,epochs=100,batch=batch,
                    batches=int(np.ceil(len(pairs)/c.batch_size)),loss=float(loss),seconds=time.perf_counter()-started,test_opened=False))
        torch.cuda.synchronize();history.append(dict(epoch=epoch,loss=total/seen,seconds=time.perf_counter()-start))
        trace.append(dict(epoch=epoch,negative_sha256=ah(neg),negative_count=len(neg)))
        if epoch in (5,20,100):
            metric,seconds=evaluate(model,g,a,dest,epoch);curves[str(epoch)]=dict(validation=metric,seconds=seconds)
            if epoch in (20,100):
                ck=dest/('epoch'+str(epoch)+'.pt.gz');checkpoints[str(epoch)]=save_checkpoint(ck,model,ds,seed,epoch,c)
        write(dest/'progress.json',dict(state='TRAINING',dataset=ds,seed=seed,epoch=epoch,epochs=100,
            loss=history[-1]['loss'],seconds=time.perf_counter()-started,validation=curves,test_opened=False))
        print('ELPH_EPOCH',ds,seed,epoch,history[-1]['loss'],history[-1]['seconds'],flush=True)
    row=dict(state='COMPLETE',dataset=ds,seed=seed,epochs=100,config=vars(c),curve=curves,validation=curves['20']['validation'],
        parameter_count=sum(p.numel() for p in model.parameters()),history=history,trace=trace,checkpoint_sha256=checkpoints,
        seconds=time.perf_counter()-started,peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,
        input_hashes={k:ah(x) for k,x in a.items()},official_commit='3562d94a07d1166faa0949030824bf75ad9bb2c4',
        method='author ELPH model, shared-protocol adaptation, not published-split score reproduction',
        target_masking='all positive edges in minibatch deleted from feature and sketch message-passing graph; validation uses train-only graph',
        test_opened=False,new_split=False)
    write(dest/'result.json',row);write(dest/'progress.json',dict(state='COMPLETE',epoch=100,test_opened=False))
    return row


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('command',choices=('sanity','run'))
    ap.add_argument('--dataset',choices=DATASETS,default='cora');ap.add_argument('--seed',type=int,choices=range(3),default=0)
    args=ap.parse_args();print(json.dumps(sanity() if args.command=='sanity' else run(args.dataset,args.seed)))
