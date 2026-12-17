"""Self-contained citation link-prediction screen on the NCNC host.

This is a mechanism screen, not a reproduction of the paper's full
R-HSPE/DSR host.  It uses train/valid arrays only; no test is present.
"""
import os
for _k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):
    os.environ.setdefault(_k,'4')
os.environ.setdefault('NUMBA_NUM_THREADS','8')
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import argparse, importlib.util, json, random, sys, time
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import scipy.sparse as sp
import torch
from torch import nn
from torch.nn import functional as F
from torch_sparse import SparseTensor

HERE=Path(__file__).resolve().parent
ROOT=Path('/home/ubuntu2/DCDLP_RESP')
DATA=ROOT/'CITATION_DATA'
VENDOR=next((ROOT/'HYPERGRAPH_RESEARCH/R_HSPE_BENCHMARK_V17_3/vendor').glob('NeuralCommonNeighbor-*'))
sys.path.insert(0,str(VENDOR));sys.path.insert(0,str(HERE))
import model as nm
import event_ops as ev

DS=('cora','pubmed','citeseer','citeseer_cold1','citeseer_cold2','citeseer_cold3','cora_cold1','cora_cold2','cora_cold3','pubmed_cold1','pubmed_cold2','pubmed_cold3','amazon_computers_cold1','amazon_computers_cold2','amazon_computers_cold3','amazon_photo_cold1','amazon_photo_cold2','amazon_photo_cold3','coauthor_cs_cold1','coauthor_cs_cold2','coauthor_cs_cold3','chameleon_cold1','squirrel_cold1','actor_cold1')
ARMS=('M0','RAW_SET','RESP_SET','MIX_SET','MIX_RAND','RG_SET','RG_RAND','OLD_L3','L3_SHUFFLE','L3_RAW_SUM','L3_RAW_GATE','L3_RAW_SHUFFLE','SC_L3','DEG_ADD','COS_ONLY')
EVAL_EPOCHS=(5,10,20,30,40,50,60,70,80,90,100)

def write(p,d):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    t=p.with_name(p.name+'.tmp-'+str(os.getpid()));t.write_text(json.dumps(d,indent=2,allow_nan=False));os.replace(t,p)
def ah(x):return __import__('hashlib').sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def keys(p,n):
    p=np.asarray(p).reshape(-1,2);return np.minimum(p[:,0],p[:,1]).astype(np.int64)*n+np.maximum(p[:,0],p[:,1]).astype(np.int64)
def pairs(k,n):return np.column_stack((k//n,k%n)).astype(np.int64)
def inputs(ds):
    z=np.load(DATA/(ds+'.npz'));return {k:z[k] for k in z.files}
def graph(a):
    n=len(a['x']);p=a['train'];g=sp.csr_matrix((np.ones(2*len(p),np.float32),(np.r_[p[:,0],p[:,1]],np.r_[p[:,1],p[:,0]])),shape=(n,n))
    g.sum_duplicates();g.data[:]=1;g.sort_indices();return g
def set_seed(seed):
    random.seed(seed);np.random.seed(seed);torch.manual_seed(seed);torch.cuda.manual_seed_all(seed)

def build_cache(ds,seed,train_negs):
    dest=HERE/'cache'/ds/('seed%d_n%d'%(seed,train_negs));dest.mkdir(parents=True,exist_ok=True)
    if (dest/'READY.json').exists():return json.loads((dest/'READY.json').read_text())
    start=time.perf_counter();a=inputs(ds);n=len(a['x']);g=graph(a);tr=np.sort(np.asarray(a['train'],np.int64),axis=1)
    tk=set(keys(tr,n).tolist());E=len(tr);need=E*train_negs;rng=np.random.RandomState(20261021+seed)
    out=np.empty((0,2),np.int64)
    while len(out)<need:
        pp=rng.randint(n,size=(max(4096,need-len(out)),2));kk=keys(pp,n)
        ok=(pp[:,0]!=pp[:,1])&np.array([int(x) not in tk for x in kk])
        out=np.r_[out,pp[ok]]
    neg=out[:need].reshape(E,train_negs,2)
    vp=np.asarray(a['valid_pos'],np.int64);vn=np.asarray(a['valid_neg'],np.int64)
    allkeys=np.unique(np.concatenate((keys(tr,n),keys(neg.reshape(-1,2),n),keys(vp,n),keys(vn.reshape(-1,2),n))))
    np.save(dest/'train.npy',tr);np.save(dest/'train_neg.npy',neg);np.save(dest/'valid_pos.npy',vp);np.save(dest/'valid_neg.npy',vn);np.save(dest/'keys.npy',allkeys)
    np.save(dest/'ptr.npy',g.indptr.astype(np.int64));np.save(dest/'ix.npy',g.indices.astype(np.int64));np.save(dest/'x.npy',np.asarray(a['x'],np.float32))
    write(dest/'READY.json',dict(state='COMPLETE',dataset=ds,seed=seed,train_negatives=train_negs,nodes=n,train_edges=E,valid_pos=len(vp),valid_neg=len(vn.reshape(-1,2)),keys=len(allkeys),seconds=time.perf_counter()-start,test_opened=False))
    return json.loads((dest/'READY.json').read_text())

def write_norms(dest):
    z=np.load(dest/'events.npz');values=z['values'];keys_=z['keys'];off=z['offset'];n=len(np.load(dest/'x.npy',mmap_mode='r'))
    tr=np.load(dest/'train.npy');neg=np.load(dest/'train_neg.npy');freq=np.bincount(np.searchsorted(keys_,keys(tr,n)),minlength=len(keys_)).astype(np.float64)
    freq+=np.bincount(np.searchsorted(keys_,keys(neg.reshape(-1,2),n)),minlength=len(keys_)).astype(np.float64)
    lens=np.diff(off);w=np.repeat(freq,lens);resp=values[:,:6].astype(np.float64);base=values[:,[6,7,2,3,4,5]].astype(np.float64);mix=values[:,[0,1,6,7,2,3,4,5]].astype(np.float64);den=w.sum();norms={}
    for name,z in [('RESP_SET',resp),('RAW_SET',base),('MIX_SET',mix)]:
        mu=(z*w[:,None]).sum(0)/den;sd=np.maximum(np.sqrt(np.maximum((z*z*w[:,None]).sum(0)/den-mu*mu,0)),1e-8);norms[name]=dict(mean=mu.tolist(),std=sd.tolist())
    (dest/'norms.json').write_text(json.dumps(norms,indent=2))

def build_context(ds,seed,train_negs):
    dest=HERE/'cache'/ds/('seed%d_n%d'%(seed,train_negs))
    if (dest/'ctx.npz').exists():return
    keys_=np.load(dest/'keys.npy');x=np.load(dest/'x.npy').astype(np.float64);tr=np.load(dest/'train.npy');neg=np.load(dest/'train_neg.npy');n=len(x)
    x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12)
    g=sp.csr_matrix((np.ones(2*len(tr),np.float32),(np.r_[tr[:,0],tr[:,1]],np.r_[tr[:,1],tr[:,0]])),shape=(n,n));g.sum_duplicates();g.data[:]=1;g.sort_indices()
    sums=g.dot(x);degrees=np.diff(g.indptr);edgekeys=np.sort(keys(tr,n));ctx=np.empty((len(keys_),5),np.float32)
    for st in range(0,len(keys_),4096):
        kh=keys_[st:st+4096];u,v=kh//n,kh%n;exists=np.isin(kh,edgekeys);xu,xv=x[u],x[v]
        mu=sums[u]-exists[:,None]*xv;mv=sums[v]-exists[:,None]*xu
        mu[(degrees[u]-exists)==0]=0;mv[(degrees[v]-exists)==0]=0
        mu/=np.maximum(np.linalg.norm(mu,axis=1,keepdims=True),1e-12);mv/=np.maximum(np.linalg.norm(mv,axis=1,keepdims=True),1e-12)
        cos=np.einsum('ij,ij->i',xu,xv);mean=np.einsum('ij,ij->i',mu,mv)
        cross=.5*(np.einsum('ij,ij->i',xu,mv)+np.einsum('ij,ij->i',xv,mu));selfm=.5*(np.einsum('ij,ij->i',xu,mu)+np.einsum('ij,ij->i',xv,mv))
        ctx[st:st+len(kh)]=np.column_stack((cos,mean,cross,selfm,cross-selfm))
    np.savez_compressed(dest/'ctx.npz',ctx=ctx)
    idx=np.r_[np.searchsorted(keys_,keys(tr,n)),np.searchsorted(keys_,keys(neg.reshape(-1,2),n))];vals=ctx[idx][:,[4,0]].astype(np.float64);mu=vals.mean(0);sd=np.maximum(vals.std(0),1e-8)
    (dest/'ctx_norms.json').write_text(json.dumps(dict(mean=mu.tolist(),std=sd.tolist())))

def build_events(ds,seed,train_negs):
    dest=HERE/'cache'/ds/('seed%d_n%d'%(seed,train_negs))
    if (dest/'events.npz').exists():
        if not (dest/'norms.json').exists() or 'MIX_SET' not in json.loads((dest/'norms.json').read_text()):write_norms(dest)
        return
    keys_=np.load(dest/'keys.npy');ptr=np.load(dest/'ptr.npy');ix=np.load(dest/'ix.npy');x=np.load(dest/'x.npy').astype(np.float64)
    x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12)
    g=sp.csr_matrix((np.ones(len(ix),np.float32),ix,ptr),shape=(len(x),len(x)));sums=g.dot(x);norm=np.linalg.norm(sums,axis=1)
    xx=sp.csr_matrix(x);h=ev.edge_dot(ptr,ix,xx.indptr,xx.indices,xx.data,sums)
    du,length=ev.sizes(ptr,ix,keys_,len(x));off=np.r_[0,np.cumsum(length,dtype=np.int64)]
    values=ev.tokens_only(ptr,ix,xx.indptr,xx.indices,xx.data,sums,norm,h,keys_,len(x),off,du)
    np.savez_compressed(dest/'events.npz',keys=keys_,offset=off,du=du,values=values)
    write_norms(dest)
    write(dest/'EVENTS_READY.json',dict(state='COMPLETE',dataset=ds,seed=seed,events=int(len(values)),bytes=int(values.nbytes),test_opened=False))

class CtxStore:
    def __init__(self,dest,device='cuda',shuffle_r=False):
        z=np.load(dest/'ctx.npz');self.keys=torch.as_tensor(np.load(dest/'keys.npy'),device=device);ctx=z['ctx'][:,[4,0]]
        if shuffle_r:
            perm=np.random.RandomState(20261099).permutation(len(ctx));ctx[:,0]=ctx[perm,0]
        self.ctx=torch.as_tensor(ctx,device=device)
        norm=json.loads((dest/'ctx_norms.json').read_text());self.mu=torch.tensor(norm['mean'],device=device);self.sd=torch.tensor(norm['std'],device=device)
        self.n=int(np.load(dest/'x.npy',mmap_mode='r').shape[0]);self.device=device
    def batch(self,pairs):
        p=pairs.T
        if p.dtype!=torch.long:p=p.long()
        kk=torch.minimum(p[:,0],p[:,1])*self.n+torch.maximum(p[:,0],p[:,1]);ci=torch.searchsorted(self.keys,kk);assert torch.equal(self.keys[ci],kk),'candidate key missing from ctx'
        return (self.ctx[ci]-self.mu)/self.sd

class DegStore:
    def __init__(self,dest,device='cuda'):
        keys_=np.load(dest/'keys.npy');ptr=np.load(dest/'ptr.npy');ix=np.load(dest/'ix.npy');tr=np.load(dest/'train.npy');n=len(np.load(dest/'x.npy',mmap_mode='r'))
        edgekeys=np.sort(keys(tr,n));rel=np.empty((len(keys_),3),np.float32)
        for st in range(0,len(keys_),8192):
            kh=keys_[st:st+8192];u,v=kh//n,kh%n;present=np.isin(kh,edgekeys).astype(np.int64)
            du=ptr[u+1]-ptr[u]-present;dv=ptr[v+1]-ptr[v]-present
            rel[st:st+len(kh)]=np.column_stack((np.log1p(du+dv),np.log1p(np.minimum(du,dv)),present))
        self.keys=torch.as_tensor(keys_,device=device);self.rel=torch.as_tensor(rel,device=device);self.n=n;self.device=device
    def batch(self,pairs):
        p=pairs.T
        if p.dtype!=torch.long:p=p.long()
        kk=torch.minimum(p[:,0],p[:,1])*self.n+torch.maximum(p[:,0],p[:,1]);ci=torch.searchsorted(self.keys,kk);assert torch.equal(self.keys[ci],kk)
        return self.rel[ci]

class DegHead(nn.Module):
    def __init__(self,seed):
        super().__init__()
        with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
            torch.manual_seed(20261081+seed);self.net=nn.Linear(3,1)
        nn.init.zeros_(self.net.weight);nn.init.zeros_(self.net.bias)
    def forward(self,x):return self.net(x).flatten()

class L3Head(nn.Module):
    def __init__(self,seed):
        super().__init__()
        with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
            torch.manual_seed(20261061+seed);self.net=nn.Sequential(nn.Linear(2,8),nn.ReLU(),nn.Linear(8,1))
        nn.init.zeros_(self.net[-1].weight);nn.init.zeros_(self.net[-1].bias)
        assert sum(p.numel() for p in self.parameters())==33
    def forward(self,x):return self.net(x).flatten()

class EventBank:
    def __init__(self,dest,arm,device='cuda'):
        z=np.load(dest/'events.npz');self.keys=torch.as_tensor(z['keys'],device=device);self.offset=torch.as_tensor(z['offset'],device=device);self.du=torch.as_tensor(z['du'],device=device)
        spec={'RESP_SET':([0,1,2,3,4,5],'RESP_SET',4),'RAW_SET':([6,7,2,3,4,5],'RAW_SET',4),
              'MIX_SET':([0,1,6,7,2,3,4,5],'MIX_SET',6),'MIX_RAND':([0,1,6,7,2,3,4,5],'MIX_SET',6),
              'RG_SET':([0,1,6,7,2,3,4,5],'MIX_SET',6),'RG_RAND':([0,1,6,7,2,3,4,5],'MIX_SET',6)}
        cols,key,self.common_idx=spec[arm]
        vals=np.array(z['values'])[:,cols]
        if arm in ('MIX_RAND','RG_RAND'):
            rng=np.random.RandomState(20261077);perm=rng.permutation(len(vals))
            if arm=='MIX_RAND':vals[:,2]=vals[perm,2];vals[:,3]=vals[perm,3]
            else:vals[:,0]=vals[perm,0];vals[:,1]=vals[perm,1]
        self.raw=torch.as_tensor(vals,device=device);norm=json.loads((dest/'norms.json').read_text())[key]
        self.mu=torch.tensor(norm['mean'],device=device);self.sd=torch.tensor(norm['std'],device=device)
        self.n=int(np.load(dest/'x.npy',mmap_mode='r').shape[0]);self.device=device
    def batch(self,pairs):
        p=pairs.T
        if p.dtype!=torch.long:p=p.long()
        kk=torch.minimum(p[:,0],p[:,1])*self.n+torch.maximum(p[:,0],p[:,1]);ci=torch.searchsorted(self.keys,kk)
        assert torch.equal(self.keys[ci],kk),'candidate key missing from event bank'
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
            if mode=='gate':
                self.raw_input=nn.Linear(6,16);self.gate=nn.Linear(6,1)
            else:
                self.input=nn.Linear(in_dim,16)
            self.self_map=nn.Linear(16,16,bias=False);self.endpoint_map=nn.Linear(16,16,bias=False);self.shared_map=nn.Linear(16,16,bias=False);self.bias=nn.Parameter(torch.zeros(16));self.net=nn.Sequential(nn.Linear(32,8),nn.ReLU(),nn.Linear(8,1))
        nn.init.zeros_(self.net[-1].weight);nn.init.zeros_(self.net[-1].bias)
        expected=1176 if mode=='gate' else (1169 if in_dim==6 else 1201)
        assert sum(p.numel() for p in self.parameters())==expected,(in_dim,mode,sum(p.numel() for p in self.parameters()))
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
        else:pool=torch.zeros((B,2,16),device=z.device)
        feat=torch.cat((pool.sum(1),torch.abs(pool[:,0]-pool[:,1])),1)
        return self.net(feat).flatten()

class Wrapped(nn.Module):
    def __init__(self,old,head,bank,cos_only=False):
        super().__init__();self.old=old;self.head=head;self.bank=bank;self.cos_only=cos_only
    def setalpha(self,a):return self.old.setalpha(a)
    def _in(self,edge):
        x=self.bank.batch(edge)
        if self.cos_only:
            x=x.clone();x[:,0]=0
        return x
    def forward(self,x,adj,edge,*a,**kw):
        z=self.old(x,adj,edge,*a,**kw);return z+self.head(self._in(edge)).reshape(z.shape)
    def multidomainforward(self,x,adj,edge,*a,**kw):
        z=self.old.multidomainforward(x,adj,edge,*a,**kw);return z+self.head(self._in(edge)).reshape(z.shape)

class TwoHead(nn.Module):
    def __init__(self,old,l3,raw,ctx,bank,arm,seed):
        super().__init__();self.old=old;self.l3=l3;self.raw=raw;self.ctx=ctx;self.bank=bank;self.arm=arm
        if arm=='L3_RAW_GATE':
            with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
                torch.manual_seed(20261071+seed);self.gate=nn.Linear(2,1)
            nn.init.zeros_(self.gate.weight);nn.init.zeros_(self.gate.bias)
        else:self.gate=None
    def setalpha(self,a):return self.old.setalpha(a)
    def _delta(self,edge):
        l3s=self.l3(self.ctx.batch(edge));raw=self.raw(self.bank.batch(edge))
        if self.arm=='L3_RAW_SHUFFLE':
            l3s=l3s[torch.randperm(len(l3s),device=l3s.device)]
        if self.arm=='SC_L3':
            counts=self.bank.batch(edge)['counts'].reshape(-1,2);kmin=counts.min(1).values;w=(kmin>=3).to(l3s.dtype)
            return l3s+w*raw
        if self.gate is not None:
            g=torch.sigmoid(self.gate(torch.stack((l3s,raw),1))).flatten();return g*l3s+(1-g)*raw
        return l3s+raw
    def forward(self,x,adj,edge,*a,**kw):
        z=self.old(x,adj,edge,*a,**kw);return z+self._delta(edge).reshape(z.shape)
    def multidomainforward(self,x,adj,edge,*a,**kw):
        z=self.old.multidomainforward(x,adj,edge,*a,**kw);return z+self._delta(edge).reshape(z.shape)

def make(ds,seed,arm,train_negs):
    dest=HERE/'cache'/ds/('seed%d_n%d'%(seed,train_negs));a=dict(x=np.load(dest/'x.npy',mmap_mode='r'),train=np.load(dest/'train.npy'))
    n=len(a['x']);set_seed(seed);tr=torch.as_tensor(np.asarray(a['train']),device='cuda').T.contiguous();ei=torch.cat((tr,tr.flip(0)),1)
    adj=SparseTensor.from_edge_index(ei,sparse_sizes=(n,n)).to_symmetric().coalesce().cuda();x=torch.as_tensor(np.array(a['x']),device='cuda')
    model=nm.GCN(x.shape[1],64,64,1,.1,True,True,-1,'gcn',False,.25,xdropout=.25,taildropout=.05,noinputlin=False).cuda()
    pred=nm.predictor_dict['incn1cn1'](64,64,1,3,.3,0.,True,cndeg=-1,use_xlin=True,tailact=True,twolayerlin=False,beta=1.,depth=1,splitsize=131072,scale=2.5,offset=6.,trainresdeg=-1,testresdeg=-1,pt=.1,learnablept=False,alpha=1.05).cuda()
    head=None;bank=None
    if arm=='OLD_L3':
        head=L3Head(seed).cuda();bank=CtxStore(dest);pred=Wrapped(pred,head,bank).cuda()
    elif arm=='L3_SHUFFLE':
        head=L3Head(seed).cuda();bank=CtxStore(dest,shuffle_r=True);pred=Wrapped(pred,head,bank).cuda()
    elif arm=='COS_ONLY':
        head=L3Head(seed).cuda();bank=CtxStore(dest);pred=Wrapped(pred,head,bank,cos_only=True).cuda()
    elif arm=='DEG_ADD':
        head=DegHead(seed).cuda();bank=DegStore(dest);pred=Wrapped(pred,head,bank).cuda()
    elif arm in ('L3_RAW_SUM','L3_RAW_GATE','L3_RAW_SHUFFLE','SC_L3'):
        l3=L3Head(seed).cuda();raw=RespHead(seed,6,'plain').cuda();ctx=CtxStore(dest);bank=EventBank(dest,'RAW_SET');pred=TwoHead(pred,l3,raw,ctx,bank,arm,seed).cuda();head=None
    elif arm!='M0':
        gate=arm.startswith('RG');head=RespHead(seed,8 if (arm.startswith('MIX') or gate) else 6,'gate' if gate else 'plain').cuda();bank=EventBank(dest,arm);pred=Wrapped(pred,head,bank).cuda()
    opt=torch.optim.Adam([dict(params=model.parameters(),lr=.0082),dict(params=pred.parameters(),lr=.0037)])
    data=SimpleNamespace(x=x,edge_index=ei,adj_t=adj,num_nodes=n)
    return model,pred,opt,data,tr,dict(head=head,bank=bank)

def metrics(ps,ns):
    from sklearn.metrics import roc_auc_score,average_precision_score
    ps=np.asarray(ps,np.float64);ns=np.asarray(ns,np.float64)
    rank=1.+(ns>ps[:,None]).sum(1)+.5*(ns==ps[:,None]).sum(1)
    y=np.r_[np.ones(len(ps)),np.zeros(ns.size)];s=np.r_[ps,ns.ravel()]
    return dict(mrr=float((1./rank).mean()),hits10=float((rank<=10).mean()),ap=float(average_precision_score(y,s)),auc=float(roc_auc_score(y,s)),ce=float((np.logaddexp(0,s)-y*s).mean()))

@torch.no_grad()
def evaluate(model,pred,data,dest):
    model.eval();pred.eval();z=np.load(dest/'valid_pos.npy');vn=np.load(dest/'valid_neg.npy');ps=[];ns=[]
    h=model(data.x,data.adj_t)
    for p in (z,vn.reshape(-1,2)):
        r=[]
        for j in range(0,len(p),2048):r.append(pred.multidomainforward(h,data.adj_t,torch.as_tensor(p[j:j+2048],device='cuda').T).flatten().cpu().numpy())
        (ps if p is z else ns).append(np.concatenate(r))
    ps=np.concatenate(ps);ns=np.concatenate(ns).reshape(len(z),-1);return metrics(ps,ns),ps,ns

def train(ds,seed,arm,epochs,train_negs,rank_lambda,temp):
    dest=HERE/'cache'/ds/('seed%d_n%d'%(seed,train_negs));rd=HERE/'results'/ds/arm/('seed%d_n%d_e%d_rl%s'%(seed,train_negs,epochs,str(rank_lambda).replace('.','p')));rd.mkdir(parents=True,exist_ok=True)
    if (rd/'result.json').exists():print('ALREADY',ds,arm,seed);return
    model,pred,opt,data,tr,aux=make(ds,seed,arm,train_negs);tn=torch.as_tensor(np.load(dest/'train_neg.npy'),device='cuda');E=tr.shape[1];B=512
    curves={};hist=[];start=time.perf_counter();torch.cuda.reset_peak_memory_stats()
    for ep in range(1,epochs+1):
        model.train();pred.train();perm=torch.randperm(E,device='cuda');losses=[];t=time.perf_counter()
        for j in range(0,E,B):
            idx=perm[j:j+B];pos=tr[:,idx];neg=tn[idx];bn=len(idx)
            mask=torch.ones(E,dtype=torch.bool,device='cuda');mask[idx]=False
            adj=SparseTensor.from_edge_index(tr[:,mask],sparse_sizes=(data.num_nodes,data.num_nodes)).to_symmetric().coalesce().cuda()
            h=model(data.x,adj);ps=pred.multidomainforward(h,adj,pos).flatten();ns=pred.multidomainforward(h,adj,neg.reshape(-1,2).T).flatten().reshape(bn,-1)
            lb=F.binary_cross_entropy_with_logits(ps,torch.ones_like(ps))+F.binary_cross_entropy_with_logits(ns,torch.zeros_like(ns))
            if rank_lambda>0:
                logits=torch.cat((ps[:,None],ns),1)/temp;lr=F.cross_entropy(logits,torch.zeros(bn,dtype=torch.long,device='cuda'));loss=lb+rank_lambda*lr
            else:loss=lb
            opt.zero_grad(set_to_none=True);loss.backward();opt.step();losses.append(float(loss.detach()))
        torch.cuda.synchronize();hist.append(dict(epoch=ep,loss=float(np.mean(losses)),seconds=time.perf_counter()-t))
        if ep in EVAL_EPOCHS:
            mm,ps,ns=evaluate(model,pred,data,dest);curves[str(ep)]=mm;np.savez_compressed(rd/('valid_epoch%d.npz'%ep),positive=ps,negative=ns);print('EVAL',ds,arm,seed,ep,json.dumps(mm),flush=True)
        write(rd/'progress.json',dict(state='TRAINING',dataset=ds,arm=arm,seed=seed,epoch=ep,epochs=epochs,loss=hist[-1]['loss'],validation=curves,test_opened=False))
    extra=0
    if hasattr(pred,'old'):extra=sum(p.numel() for p in pred.parameters())-sum(p.numel() for p in pred.old.parameters())
    if arm in ('L3_RAW_SUM','L3_RAW_GATE','OLD_L3'):
        torch.save(dict(model=model.state_dict(),pred=pred.state_dict(),arm=arm,seed=seed,epochs=epochs),rd/'final.pt')
    write(rd/'result.json',dict(state='COMPLETE',dataset=ds,arm=arm,seed=seed,epochs=epochs,train_negs=train_negs,rank_lambda=rank_lambda,temperature=temp,validation=curves,history=hist,seconds=time.perf_counter()-start,peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,response_parameters=extra,test_opened=False))

def main():
    ap=argparse.ArgumentParser();ap.add_argument('cmd',choices=['prepare','train','all']);ap.add_argument('--dataset',choices=DS,default='citeseer');ap.add_argument('--arm',choices=ARMS,default='RESP_SET');ap.add_argument('--seed',type=int,default=0);ap.add_argument('--epochs',type=int,default=100);ap.add_argument('--train-negs',type=int,default=20);ap.add_argument('--rank-lambda',type=float,default=0.0);ap.add_argument('--temperature',type=float,default=1.0);z=ap.parse_args()
    if z.cmd=='prepare':
        build_cache(z.dataset,z.seed,z.train_negs);build_events(z.dataset,z.seed,z.train_negs);build_context(z.dataset,z.seed,z.train_negs);print('PREPARED',z.dataset,z.seed,z.train_negs)
    else:train(z.dataset,z.seed,z.arm,z.epochs,z.train_negs,z.rank_lambda,z.temperature)
if __name__=='__main__':main()
