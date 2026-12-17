"""Frozen RESP_SET cross-network validation on official ogbl-collab; never reads test."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'): os.environ.setdefault(k,'4')
os.environ.setdefault('NUMBA_NUM_THREADS','32'); os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import argparse, hashlib, importlib.util, json, sys, time, traceback, shutil, gzip
from pathlib import Path
import numpy as np
import scipy.sparse as sp
import torch
from torch import nn
from torch.nn import functional as F

HERE=Path(__file__).resolve().parent; ROOT=HERE.parent
PARENT=ROOT/'PAPER_OGBL_COLLAB_20261019'
spc=importlib.util.spec_from_file_location('collab_parent_resp_set',PARENT/'runner.py')
c=importlib.util.module_from_spec(spc);sys.modules[spc.name]=c;spc.loader.exec_module(c)
import event_ops as ev
ARMS=('M0','RESP_SET','RAW_SET','MIX_SET','MIX_RAND','RG_SET','RG_RAND','L3RSF'); SEEDS=range(3); EPOCHS=100; BATCH=8192; EVAL=(20,50,100)

def write(p,d):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_name(p.name+'.tmp-'+str(os.getpid()));tmp.write_text(json.dumps(d,indent=2,allow_nan=False));os.replace(tmp,p)
def ah(x): return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def model_hash(m):
    h=hashlib.sha256()
    for name,p in m.named_parameters():h.update(name.encode());h.update(p.detach().cpu().contiguous().numpy().tobytes())
    return h.hexdigest()
def ramroot(): return Path('/dev/shm/RESP_SET_COLLAB_20261021')
def arrays(): return c.inputs()
def keyfreq(train,neg,n,keys):
    kk=np.concatenate((c.keys(train,n),c.keys(neg,n)))
    ix=np.searchsorted(keys,kk);assert np.array_equal(keys[ix],kk)
    return np.bincount(ix,minlength=len(keys)).astype(np.int64)

def prepare():
    ready=ramroot()/'READY.json'
    if ready.is_file(): return json.loads(ready.read_text())
    started=time.perf_counter();r=ramroot();r.mkdir(parents=True,exist_ok=True);a=arrays();n=len(a['x'])
    keys=np.load(PARENT/'cache/keys.npy',mmap_mode='r');ptr=np.load(PARENT/'cache/ptr.npy',mmap_mode='r');ix=np.load(PARENT/'cache/ix.npy',mmap_mode='r')
    assert len(keys)==4636534 and len(ptr)==n+1 and len(ix)==2*967632
    g=sp.csr_matrix((np.ones(len(ix),np.float32),np.asarray(ix),np.asarray(ptr)),shape=(n,n));g.sort_indices()
    x=np.asarray(a['x'],dtype=np.float64);x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12)
    from scipy.sparse import csr_matrix
    xx=csr_matrix(x);sums=g.dot(x);norm=np.linalg.norm(sums,axis=1);h=ev.edge_dot(ptr,ix,xx.indptr,xx.indices,xx.data,sums)
    dpath=r/'du.npy';op=r/'offset.npy';vpath=r/'events.npy'
    du=np.lib.format.open_memmap(dpath,mode='w+',dtype=np.int32,shape=(len(keys),))
    off=np.lib.format.open_memmap(op,mode='w+',dtype=np.int64,shape=(len(keys)+1,));off[0]=0
    for st in range(0,len(keys),131072):
        end=min(st+131072,len(keys));d,l=ev.sizes(ptr,ix,keys[st:end],n);du[st:end]=d;off[st+1:end+1]=int(off[st])+np.cumsum(l,dtype=np.int64)
        if st==0 or end%524288==0: write(HERE/'reports/PREPARE_PROGRESS.json',dict(stage='COUNT_EVENTS',done=end,total=len(keys),events=int(off[end]),test_opened=False))
    du.flush();off.flush();total=int(off[-1]);bytes_needed=total*8*4
    assert shutil.disk_usage(r).free>bytes_needed+4*2**30,dict(event_count=total,bytes_needed=bytes_needed,shm_free=shutil.disk_usage(r).free)
    values=np.lib.format.open_memmap(vpath,mode='w+',dtype=np.float32,shape=(total,8))
    for st in range(0,len(keys),32768):
        end=min(st+32768,len(keys));local_off=np.asarray(off[st:end+1])-int(off[st]);values[int(off[st]):int(off[end])]=ev.tokens_only(ptr,ix,xx.indptr,xx.indices,xx.data,sums,norm,h,keys[st:end],n,local_off,np.asarray(du[st:end]))
        values.flush()
        write(HERE/'reports/PREPARE_PROGRESS.json',dict(stage='BUILD_EVENT_FEATURES',done=end,total=len(keys),events=total,seconds=time.time(),test_opened=False))
    del values
    # Standardization is fitted only on each seed's train-positive and fixed train-negative occurrences.
    norms={}
    for seed in SEEDS:
        freq=keyfreq(a['train'],np.load(PARENT/'cache'/('negative_seed%d.npy'%seed),mmap_mode='r'),n,keys)
        sums6=np.zeros((2,6),np.float64);sq6=np.zeros((2,6),np.float64);sums8=np.zeros(8,np.float64);sq8=np.zeros(8,np.float64);den=0
        raw=np.load(vpath,mmap_mode='r')
        for st in range(0,len(keys),32768):
            end=min(st+32768,len(keys));lens=np.diff(off[st:end+1]);cnt=int(off[end]-off[st])
            if not cnt: continue
            evv=np.asarray(raw[int(off[st]):int(off[end])],dtype=np.float64)
            w=np.repeat(freq[st:end],lens).astype(np.float64)
            resp=evv[:,:6];base=evv[:,[6,7,2,3,4,5]];mix=evv[:,[0,1,6,7,2,3,4,5]]
            for q,z in enumerate((resp,base)):
                sums6[q]+=np.sum(z*w[:,None],axis=0);sq6[q]+=np.sum(z*z*w[:,None],axis=0)
            sums8+=np.sum(mix*w[:,None],axis=0);sq8+=np.sum(mix*mix*w[:,None],axis=0)
            den+=float(w.sum())
        assert den>0
        norms[str(seed)]={}
        for name,q in [('RESP_SET',0),('RAW_SET',1)]:
            mu=sums6[q]/den;sd=np.maximum(np.sqrt(np.maximum(sq6[q]/den-mu*mu,0)),1e-8)
            norms[str(seed)][name]=dict(mean=mu.tolist(),std=sd.tolist(),fit='train positive and paired fixed train negative occurrences only')
        mu=sums8/den;sd=np.maximum(np.sqrt(np.maximum(sq8/den-mu*mu,0)),1e-8)
        norms[str(seed)]['MIX_SET']=dict(mean=mu.tolist(),std=sd.tolist(),fit='train positive and paired fixed train negative occurrences only')
    write(HERE/'cache/norms.json',norms)
    meta=dict(state='COMPLETE',nodes=n,candidates=len(keys),events=total,event_bytes=bytes_needed,seconds=time.perf_counter()-started,feature='target-masked endpoint-neighbor events; exact full neighbors; no truncation',training_only_normalization=True,test_opened=False)
    write(ready,meta);write(HERE/'reports/PREPARE_COMPLETE.json',meta);return meta

def toy_audit():
    # Independent dense reference checks edge deletion, zero degree, event fields and endpoint reversal.
    from scipy.sparse import csr_matrix
    n=7;x=np.array([[1,0,0],[0,1,0],[1,1,0],[0,0,1],[1,0,1],[0,1,1],[1,1,1]],np.float64);x/=np.linalg.norm(x,axis=1,keepdims=True)
    tr=np.array([[0,1],[0,2],[1,3],[2,3],[2,4],[3,5]],np.int64);g=csr_matrix((np.ones(2*len(tr)),(np.r_[tr[:,0],tr[:,1]],np.r_[tr[:,1],tr[:,0]])),shape=(n,n));g.sort_indices();ptr,ix=g.indptr,g.indices;xx=csr_matrix(x);S=g.dot(x);nm=np.linalg.norm(S,axis=1);h=ev.edge_dot(ptr,ix,xx.indptr,xx.indices,xx.data,S)
    pairs=np.array([[0,1],[0,6],[4,6],[3,4]],np.int64);keys=c.keys(pairs,n);du,l=ev.sizes(ptr,ix,keys,n);off=np.r_[0,np.cumsum(l)];z=ev.tokens_only(ptr,ix,xx.indptr,xx.indices,xx.data,S,nm,h,keys,n,off,du)
    errs=[]
    for row,(u,v) in enumerate(pairs):
        target=g[u,v]!=0;segments=[]
        for i,other in ((u,v),(v,u)):
            ns=list(g.getrow(i).indices);ns=[w for w in ns if not (target and w==other)];records=[]
            for w in ns:
                m=x[ns].sum(0);mm=m/max(np.linalg.norm(m),1e-12);rem=[q for q in ns if q!=w];mr=x[rem].sum(0);mrm=mr/max(np.linalg.norm(mr),1e-12)
                dq=.5*(x[other]@mm-x[other]@mrm);db=.5*(x[i]@mm-x[i]@mrm);common=float(g[other,w]!=0)
                records.append([dq,db,np.log1p(len(ns)),np.log1p(g.getrow(w).nnz),common,np.linalg.norm(m)/len(ns) if ns else 0,x[other]@x[w],x[i]@x[w]])
            segments.extend(records)
        manual=np.asarray(segments,np.float32).reshape(-1,8);actual=z[off[row]:off[row+1]]
        assert np.allclose(actual,manual,atol=2e-6,rtol=2e-6),(row,float(np.max(np.abs(actual-manual))))
        errs.append(float(np.max(np.abs(actual-manual))) if len(actual) else 0.)
    write(HERE/'reports/TOY_EXACTNESS.json',dict(state='PASS',pairs=len(pairs),target_edge_present=True,empty_endpoint=True,endpoint_symmetric_definition=True,max_error=max(errs),test_opened=False))

class EventBank:
    def __init__(self,seed,arm,device='cuda'):
        self.n=235868;self.keys=torch.as_tensor(np.load(PARENT/'cache/keys.npy'),device=device)
        self.offset=torch.as_tensor(np.load(ramroot()/'offset.npy'),device=device);self.du=torch.as_tensor(np.load(ramroot()/'du.npy'),device=device)
        spec={'RESP_SET':([0,1,2,3,4,5],'RESP_SET',4),'RAW_SET':([6,7,2,3,4,5],'RAW_SET',4),
              'MIX_SET':([0,1,6,7,2,3,4,5],'MIX_SET',6),'MIX_RAND':([0,1,6,7,2,3,4,5],'MIX_SET',6),
              'RG_SET':([0,1,6,7,2,3,4,5],'MIX_SET',6),'RG_RAND':([0,1,6,7,2,3,4,5],'MIX_SET',6)}
        cols,key,self.common_idx=spec[arm];raw=np.load(ramroot()/'events.npy',mmap_mode='r');vals=np.array(raw)[:,cols]
        if arm in ('MIX_RAND','RG_RAND'):
            perm=np.random.RandomState(20261077).permutation(len(vals))
            if arm=='MIX_RAND':vals[:,2]=vals[perm,2];vals[:,3]=vals[perm,3]
            else:vals[:,0]=vals[perm,0];vals[:,1]=vals[perm,1]
        self.raw=torch.as_tensor(vals,device=device)
        norm=json.loads((HERE/'cache/norms.json').read_text())[str(seed)][key];self.mu=torch.tensor(norm['mean'],device=device);self.sd=torch.tensor(norm['std'],device=device)
        self.device=device
    def batch(self,pairs):
        p=pairs.T;assert p.ndim==2 and p.shape[1]==2;kk=torch.minimum(p[:,0],p[:,1])*self.n+torch.maximum(p[:,0],p[:,1]);ci=torch.searchsorted(self.keys,kk);assert torch.equal(self.keys[ci],kk)
        st=self.offset[ci];length=self.offset[ci+1]-st;total=int(length.sum().item());B=len(ci)
        if total:
            row=torch.repeat_interleave(torch.arange(B,device=self.device),length);before=torch.cumsum(length,0)-length;loc=torch.arange(total,device=self.device)-before[row];glob=st[row]+loc
            raw=self.raw[glob];tok=(raw-self.mu)/self.sd;common=raw[:,self.common_idx]>0.5
            side=(loc>=self.du[ci][row]).long();endpoint=row*2+side
        else:
            row=torch.empty(0,dtype=torch.long,device=self.device);tok=torch.empty((0,len(self.mu)),device=self.device);common=torch.empty(0,dtype=torch.bool,device=self.device);endpoint=row
        count=torch.stack((self.du[ci],length-self.du[ci]),dim=1).flatten()
        return dict(B=B,tokens=tok,common=common,row=row,endpoint=endpoint,counts=count)

def mean_pool(z,idx,n):
    out=torch.zeros((n,z.shape[1]),device=z.device,dtype=z.dtype)
    if len(z):out.index_add_(0,idx,z)
    den=torch.bincount(idx,minlength=n).to(z.dtype).clamp(min=1)
    return out/den[:,None]

class RespHead(nn.Module):
    def __init__(self,seed,in_dim=6,mode='plain'):
        super().__init__();self.mode=mode
        with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
            torch.manual_seed(20261061+seed)
            if mode=='gate':self.raw_input=nn.Linear(6,16);self.gate=nn.Linear(6,1)
            else:self.input=nn.Linear(in_dim,16)
            self.self_map=nn.Linear(16,16,bias=False);self.endpoint_map=nn.Linear(16,16,bias=False);self.shared_map=nn.Linear(16,16,bias=False);self.bias=nn.Parameter(torch.zeros(16));self.net=nn.Sequential(nn.Linear(32,8),nn.ReLU(),nn.Linear(8,1))
        nn.init.zeros_(self.net[-1].weight);nn.init.zeros_(self.net[-1].bias)
        assert sum(p.numel() for p in self.parameters())==(1176 if mode=='gate' else (1169 if in_dim==6 else 1201))
    def forward(self,b):
        B=b['B'];end=b['endpoint'];row=b['row'];common=b['common']
        if self.mode=='gate':
            tok=b['tokens'];z=torch.relu(self.raw_input(tok[:,[2,3,4,5,6,7]]))*torch.sigmoid(self.gate(tok[:,[0,1,4,5,6,7]]))
        else:z=torch.relu(self.input(b['tokens']))
        means=mean_pool(z,end,2*B)
        if len(z):
            den=torch.bincount(row[common],minlength=B).to(z.dtype).clamp(min=1);shared=torch.zeros((B,16),device=z.device).index_add_(0,row[common],z[common])/den[:,None]
            y=torch.relu(self.self_map(z)+self.endpoint_map(means[end])+self.shared_map(shared[row]*common[:,None])+self.bias)
            pool=mean_pool(y,end,2*B).reshape(B,2,16)
        else: pool=torch.zeros((B,2,16),device=z.device)
        feat=torch.cat((pool.sum(1),torch.abs(pool[:,0]-pool[:,1])),1)
        return self.net(feat).flatten()

class ZeroL3(nn.Module):
    def forward(self,x):return x.new_zeros((x.shape[0],))

class Wrapped(nn.Module):
    def __init__(self,old,seed,arm,keep_old=False):
        super().__init__();self.old=old
        if not keep_old:self.old.head=ZeroL3()
        self.arm=arm;self.response=None;self.bank=None
        if arm!='M0':
            gate=arm.startswith('RG');self.response=RespHead(seed,8 if (arm.startswith('MIX') or gate) else 6,'gate' if gate else 'plain').cuda();self.bank=EventBank(seed,'RAW_SET' if arm=='L3RSF' else arm)
        self.initial_fusion_sha256=model_hash(self.old)
        self.initial_response_sha256=model_hash(self.response) if self.response is not None else None
    def setalpha(self,a):return self.old.setalpha(a)
    def forward(self,x,adj,edge,*args,**kw):
        base=self.old(x,adj,edge,*args,**kw)
        if self.response is None:return base
        out=base+self.response(self.bank.batch(edge)).reshape(base.shape)
        assert out.shape==base.shape,(out.shape,base.shape)
        return out
    def multidomainforward(self,x,adj,edge,*args,**kw):
        z=self.old.multidomainforward(x,adj,edge,*args,**kw)
        if self.response is None:return z
        return z+self.response(self.bank.batch(edge)).reshape((-1,)+(1,)*(z.ndim-1))

def build(seed,arm):
    a=arrays();model,old,_,data,tr,scope,initial=c.make_ncnc(a,seed,'Proposed')
    pred=Wrapped(old,seed,arm,keep_old=(arm=='L3RSF')).cuda()
    opt=torch.optim.Adam([dict(params=model.parameters(),lr=.0082),dict(params=pred.parameters(),lr=.0037)])
    return model,pred,opt,data,tr,scope,initial,a

def run_smoke(arm):
    model,pred,opt,data,tr,scope,initial,a=build(0,arm);torch.cuda.reset_peak_memory_stats();neg=np.load(PARENT/'cache/negative_seed0.npy',mmap_mode='r');scope['negative_sampling']=lambda *args,**kwargs:torch.as_tensor(np.array(neg[:8192]).T.copy(),device='cuda',dtype=torch.long)
    loss=scope['train'](model,pred,data,{'train':{'edge':tr[:8192]}},opt,8192,False,[],None);torch.cuda.synchronize();assert np.isfinite(loss)
    grad=float(torch.sqrt(sum((p.grad.float()**2).sum() for p in pred.parameters() if p.grad is not None)))
    d=dict(state='PASS',arm=arm,loss=float(loss),gradient_l2=grad,peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,old_head_zero=True,base_init_sha256=initial,initial_fusion_sha256=pred.initial_fusion_sha256,initial_response_sha256=pred.initial_response_sha256,parameters=sum(p.numel() for p in pred.parameters()),response_parameters=sum(p.numel() for p in pred.response.parameters()) if arm!='M0' else 0,test_opened=False)
    write(HERE/'smoke'/(arm+'_SMOKE.json'),d);return d

def train_locked(arm,seed,epochs=EPOCHS):
    dest=HERE/'results'/arm/('seed%d_e%d'%(seed,epochs));dest.mkdir(parents=True,exist_ok=True);assert not (dest/'result.json').exists()
    model,pred,opt,data,tr,scope,initial,a=build(seed,arm);neg=np.load(PARENT/'cache'/('negative_seed%d.npy'%seed),mmap_mode='r');scope['negative_sampling']=lambda *args,**kwargs:torch.as_tensor(np.array(neg).T.copy(),device='cuda',dtype=torch.long)
    hist=[];curves={};start=time.perf_counter();torch.cuda.reset_peak_memory_stats()
    for ep in range(1,epochs+1):
        t=time.perf_counter();loss=scope['train'](model,pred,data,{'train':{'edge':tr}},opt,BATCH,True,[],None);torch.cuda.synchronize();assert np.isfinite(loss)
        hist.append(dict(epoch=ep,loss=float(loss),seconds=time.perf_counter()-t));write(dest/'progress.json',dict(state='TRAINING',arm=arm,seed=seed,epoch=ep,epochs=epochs,loss=float(loss),test_opened=False));print('RESP_SET_COLLAB',arm,seed,ep,float(loss),flush=True)
        if ep in EVAL:
            curves[str(ep)],_=c.eval_ncnc(model,pred,data,a,dest,ep)
            if ep==100:
                with gzip.open(dest/'epoch100.pt.gz.tmp','wb',compresslevel=1) as f:torch.save(dict(model=model.state_dict(),predictor=pred.state_dict(),epoch=ep,arm=arm,seed=seed,base_sha256=initial),f)
                os.replace(dest/'epoch100.pt.gz.tmp',dest/'epoch100.pt.gz')
            write(dest/'progress.json',dict(state='TRAINING',arm=arm,seed=seed,epoch=ep,validation=curves,test_opened=False))
    write(dest/'result.json',dict(state='COMPLETE',dataset='ogbl-collab',arm=arm,seed=seed,epochs=epochs,validation=curves,history=hist,seconds=time.perf_counter()-start,initial_backbone_sha256=initial,initial_fusion_sha256=pred.initial_fusion_sha256,initial_response_sha256=pred.initial_response_sha256,parameters=sum(p.numel() for p in pred.parameters())+sum(p.numel() for p in model.parameters()),peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,negative_pool_sha256=ah(np.asarray(neg)),official_metric='hits50',test_opened=False))

def train(arm,seed,epochs=EPOCHS):
    import fcntl
    dest=HERE/'results'/arm/('seed%d_e%d'%(seed,epochs));dest.mkdir(parents=True,exist_ok=True)
    with (dest/'.run.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        if (dest/'result.json').is_file():
            print('RESP_SET_COLLAB_ALREADY_COMPLETE',arm,seed,flush=True);return
        return train_locked(arm,seed,epochs)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('cmd',choices=['exactness','prepare','smoke','train']);ap.add_argument('--arm',choices=ARMS,default='M0');ap.add_argument('--seed',type=int,default=0);ap.add_argument('--epochs',type=int,default=EPOCHS);z=ap.parse_args()
    if z.cmd=='exactness':toy_audit()
    elif z.cmd=='prepare':print(json.dumps(prepare()))
    elif z.cmd=='smoke':print(json.dumps(run_smoke(z.arm)))
    else:train(z.arm,z.seed,z.epochs)
if __name__=='__main__':
    try:main()
    except Exception:write(HERE/'STATUS.json',dict(state='FAILED',error=traceback.format_exc(),test_opened=False));raise
