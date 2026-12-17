"""Bounded end-to-end L2 optimization on existing20epoch schedules; test sealed."""
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ.setdefault(key,'2')
os.environ.setdefault('NUMBA_NUM_THREADS','4')
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import argparse
import hashlib
import json
from pathlib import Path
import sys
import time
import types
import numpy as np
import torch
from torch import nn

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT/'LINKMOE_ROUTING_20261018'))
import linkmoe_routing as lm
b=lm.b
f=b.f
DATASETS=('cora','pubmed','citeseer')
ARMS=('RICH_JOINT','CONTRAST_JOINT','SUM_JOINT','SHUFFLE_JOINT')


def write(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(path.suffix+'.tmp')
    tmp.write_text(json.dumps(value,indent=2,allow_nan=False),encoding='utf8')
    os.replace(tmp,path)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def cache(ds,split):
    return HERE/'cache'/ds/(split+'.npz')


def semantic_path(ds,split):
    return ROOT/'PAPER_THREE_INNOVATIONS_FINAL_20261017/context_cache'/ds/(split+'.npz')


def verify():
    lock=json.loads((HERE/'SOURCE_FREEZE.json').read_text())
    for rel,expected in lock['files'].items():
        assert sha(ROOT/rel)==expected,'SOURCE_CHANGED '+rel


def donor_for(struct,cos,seed):
    degree=np.minimum(np.floor(struct[:,[3,4]]/np.log(2.0)),6).astype(np.int64)
    degree.sort(axis=1)
    bins=np.column_stack((degree,np.minimum(np.floor(struct[:,[10,7]]/np.log(2.0)),6),np.floor(cos*4))).astype(np.int64)
    _,group=np.unique(bins,axis=0,return_inverse=True)
    order=np.argsort(group,kind='stable');bounds=np.r_[0,np.flatnonzero(np.diff(group[order]))+1,len(order)]
    donor=np.arange(len(struct),dtype=np.int32);rng=np.random.RandomState(seed)
    for lo,hi in zip(bounds[:-1],bounds[1:]):
        ix=order[lo:hi];donor[ix]=rng.permutation(ix)
    assert np.array_equal(bins,bins[donor])
    return donor


def prepare(ds):
    verify();started=time.perf_counter()
    ready=HERE/'cache'/ds/'READY.json'
    if ready.exists():
        row=json.loads(ready.read_text())
        for split in ('train','valid'):assert sha(cache(ds,split))==row['splits'][split]['sha256']
        return row
    a=f.inputs('FINAL',ds);n=len(a['x']);pairs={};keys={}
    for split in ('train','valid'):
        with np.load(lm.DATA/ds/(split+'_features.npz'),allow_pickle=False) as z:keys[split]=z['keys'].copy()
        pairs[split]=np.column_stack((keys[split]//n,keys[split]%n))
    struct=lm.build_struct(ds,pairs['train'],pairs['valid'])
    row=dict(dataset=ds,state='COMPLETE',splits={},test_opened=False,new_split=False)
    for j,split in enumerate(('train','valid')):
        pair=lm.pair_summary(a['x'],pairs[split])
        with np.load(semantic_path(ds,split),allow_pickle=False) as z:
            assert np.array_equal(z['keys'],keys[split]);sem=z['raw'][:,:5].copy()
        assert np.allclose(sem[:,4],sem[:,2]-sem[:,3],atol=1e-7)
        donor=donor_for(struct[j],sem[:,0],20261019+100*DATASETS.index(ds)+j)
        p=cache(ds,split);p.parent.mkdir(parents=True,exist_ok=True)
        tmp=p.with_suffix('.tmp')
        with tmp.open('wb') as handle:
            np.savez_compressed(handle,keys=keys[split],pair=pair,struct=struct[j],donor=donor)
        os.replace(tmp,p)
        row['splits'][split]=dict(keys=len(keys[split]),sha256=sha(p),bytes=p.stat().st_size,
            semantic_cache_sha256=sha(semantic_path(ds,split)),
            contrast_shuffle_change=float((np.abs(sem[:,4]-sem[donor,4])>1e-7).mean()))
    row['seconds']=time.perf_counter()-started
    write(ready,row)
    return row


class Gate(nn.Module):
    def __init__(self):
        super().__init__()
        self.feat=nn.Sequential(nn.Linear(11,16),nn.ReLU(),nn.Linear(16,16),nn.ReLU())
        self.struct=nn.Sequential(nn.Linear(12,16),nn.ReLU(),nn.Linear(16,16),nn.ReLU())
        self.score=nn.Sequential(nn.Linear(32,16),nn.ReLU(),nn.Linear(16,3))
        nn.init.zeros_(self.score[2].weight);nn.init.zeros_(self.score[2].bias)

    def forward(self,x):
        return torch.softmax(self.score(torch.cat((self.feat(x[:,:11]),self.struct(x[:,11:])),1)),1)


def weighted_norm(values,weights):
    x=values.astype(np.float64)
    w=weights.astype(np.float64)
    total=w.sum();assert total>0
    mu=(x*w[:,None]).sum(0)/total
    sd=np.maximum(np.sqrt(((x-mu)**2*w[:,None]).sum(0)/total),1e-6)
    return mu,sd


def gate_arrays(ds,seed,arm,stores):
    raw={}
    donors={}
    for split in ('train','valid'):
        with np.load(cache(ds,split),allow_pickle=False) as z:
            assert np.array_equal(z['keys'],stores[split].keys.cpu().numpy())
            pair=z['pair'].copy();struct=z['struct'].copy();donors[split]=z['donor'].copy()
        with np.load(semantic_path(ds,split),allow_pickle=False) as z:
            assert np.array_equal(z['keys'],stores[split].keys.cpu().numpy())
            sem=z['raw'][:,:5].copy()
        col=pair[:,1] if arm=='RICH_JOINT' else sem[:,2]+sem[:,3] if arm=='SUM_JOINT' else sem[:,4]
        raw[split]=np.column_stack((pair,col,struct)).astype(np.float32)
    with np.load(lm.DATA/ds/'train_features.npz',allow_pickle=False) as z:
        weights=z['frequency'][:,seed].copy()
    mu,sd=weighted_norm(raw['train'],weights)
    if arm=='SHUFFLE_JOINT':
        for split in raw:
            raw[split][:,10]=raw[split][donors[split],10]
    result={id(stores[split]):torch.as_tensor(((raw[split].astype(np.float64)-mu)/sd).astype(np.float32),device='cuda') for split in raw}
    return result,dict(mean=mu.tolist(),std=sd.tolist(),fit='frozen original5epoch training occurrence frequency; no validation labels',
                       shuffled_scaling='use unshuffled-r training statistics')


def make(ds,seed,arm):
    v,model,pred,opt,data,tr,scope,a,stores,audit=b.make(ds,seed,'D_CONTEXT')
    dsr=pred.base
    old_l3=f.statehash(torch,pred.head)
    old_branches=[f.statehash(torch,z) for z in dsr.branches]
    values,norm=gate_arrays(ds,seed,arm,stores)
    with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
        torch.manual_seed(20261019+seed)
        dsr.router=Gate().cuda()
    dsr.gate_values=values
    def alpha(self,pairs):
        return self.router(self.gate_values[id(self.store)][self.store.lookup(pairs)])
    dsr.alpha=types.MethodType(alpha,dsr)
    assert sum(x.numel() for x in dsr.router.parameters())==1523
    assert f.statehash(torch,pred.head)==old_l3
    assert [f.statehash(torch,z) for z in dsr.branches]==old_branches
    opt=torch.optim.Adam([{'params':model.parameters(),'lr':v.p.b.NCFG[ds]['gnnlr']},
                          {'params':pred.parameters(),'lr':v.p.b.NCFG[ds]['prelr']}])
    total=sum(p.numel() for m in (model,pred) for p in m.parameters())
    assert total-audit['base_parameters']==1781
    pred.set_store(stores['valid']);model.eval();pred.eval()
    cpu=torch.get_rng_state();gpu=torch.cuda.get_rng_state()
    with torch.no_grad():
        e=torch.as_tensor(a['valid_pos'][:32],device='cuda',dtype=torch.long).T
        w=dsr.alpha(e.T)
        assert torch.allclose(w,torch.full_like(w,1/3),atol=1e-7)
        assert torch.allclose(w,dsr.alpha(e.flip(0).T),atol=1e-7)
        h=model(data.x,data.adj_t)
        assert torch.allclose(pred(h,data.adj_t,e),dsr.base(h,data.adj_t,e),atol=1e-7)
    torch.set_rng_state(cpu);torch.cuda.set_rng_state(gpu)
    audit=dict(audit,arm=arm,gate_parameters=1523,added_parameters=1781,total_parameters=total,
        initial_full_state_sha256=f.statehash(torch,model,pred),original_RGP_initial_hashes=old_branches,
        original_L3_initial_sha256=old_l3,gate_norm=norm,
        sanity=dict(endpoint_swap=True,uniform_initial_gate=True,initial_prediction_is_host=True))
    return v,model,pred,opt,data,tr,scope,a,stores,audit


def run(ds,seed,arm):
    verify();started=time.perf_counter();dest=HERE/'results'/ds/('seed_'+str(seed))/arm
    dest.mkdir(parents=True,exist_ok=True)
    if (dest/'result.json').exists():return json.loads((dest/'result.json').read_text())
    for split in ('train','valid'):
        ready=json.loads((HERE/'cache'/ds/'READY.json').read_text())
        assert sha(cache(ds,split))==ready['splits'][split]['sha256']
        assert sha(semantic_path(ds,split))==ready['splits'][split]['semantic_cache_sha256']
    v,model,pred,opt,data,tr,scope,a,stores,audit=make(ds,seed,arm)
    torch.cuda.reset_peak_memory_stats()
    plan=np.load(b.schedule_path(ds,seed),mmap_mode='r')
    assert len(plan)==20
    old=np.load(lm.DATA/ds/('negatives_seed'+str(seed)+'.npy'),mmap_mode='r')
    assert np.array_equal(plan[:5],old)
    context={};trace=[];history=[];curve={}
    original_iterator=scope['PermIterator']
    def negatives(*args,**kwargs):
        x=np.asarray(plan[context['epoch']-1]);context['negative_hash']=f.ah(x)
        return torch.as_tensor(x.T.copy(),dtype=torch.long,device=tr.device)
    def iterator(*args,**kwargs):
        it=original_iterator(*args,**kwargs);context['permutation_hash']=f.ah(it.idx.cpu().numpy());return it
    scope['negative_sampling']=negatives;scope['PermIterator']=iterator
    for epoch in range(1,21):
        context['epoch']=epoch;pred.set_store(stores['train'])
        before=time.perf_counter()
        loss=scope['train'](model,pred,data,{'train':{'edge':tr}},opt,v.p.b.NCFG[ds]['batch'],True,[],None)
        torch.cuda.synchronize();assert np.isfinite(loss)
        trace.append(dict(epoch=epoch,negative_hash=context['negative_hash'],permutation_hash=context['permutation_hash'],
            cpu_rng_hash=f.ah(torch.get_rng_state().numpy()),cuda_rng_hash=f.ah(torch.cuda.get_rng_state().cpu().numpy())))
        history.append(dict(epoch=epoch,loss=float(loss),seconds=time.perf_counter()-before))
        write(dest/'progress.json',dict(state='RUNNING',dataset=ds,seed=seed,arm=arm,epoch=epoch,epochs=20,
            loss=float(loss),seconds=time.perf_counter()-started,test_opened=False))
        print('JOINT_EPOCH',ds,seed,arm,epoch,float(loss),flush=True)
        if epoch in (5,20):
            metrics,ps,ns,seconds=b._evaluate(v,model,pred,data,a,stores,'D_CONTEXT')
            curve[str(epoch)]=metrics
            np.savez_compressed(dest/('validation_scores_epoch'+str(epoch)+'.npz'),positive=ps,negative=ns)
    path=dest/'final.pt'
    torch.save(dict(epoch=20,dataset=ds,seed=seed,arm=arm,model=model.state_dict(),predictor=pred.state_dict()),path)
    result=dict(state='COMPLETE',dataset=ds,seed=seed,arm=arm,epochs=20,validation=curve['20'],validation_epoch5=curve['5'],
        parameter_audit=audit,trace=trace,history=history,seconds=time.perf_counter()-started,
        schedule_sha256=f.ah(plan),input_hashes={name:f.ah(z) for name,z in a.items()},
        peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,checkpoint_sha256=sha(path),
        test_opened=False,new_split=False,original_definitions_modified=False)
    write(dest/'result.json',result);write(dest/'progress.json',dict(state='COMPLETE',epoch=20,test_opened=False))
    return result


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('command',choices=('prepare','run'))
    ap.add_argument('--dataset',choices=DATASETS,required=True);ap.add_argument('--seed',type=int,choices=range(3),default=0)
    ap.add_argument('--arm',choices=ARMS,default='CONTRAST_JOINT');args=ap.parse_args()
    print(json.dumps(prepare(args.dataset) if args.command=='prepare' else run(args.dataset,args.seed,args.arm)))
