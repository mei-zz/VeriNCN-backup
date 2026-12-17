"""Fixed J transfer; historical definitions are imported, never edited."""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ.setdefault(k,'3')
os.environ.setdefault('NUMBA_NUM_THREADS','8');os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import sys,json,time,gzip,hashlib,importlib.util,argparse,traceback
from pathlib import Path
import numpy as np
import torch
from torch import nn
from scipy.sparse import csr_matrix
H=Path(__file__).resolve().parent;ROOT=H.parent
def load(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
sys.path.insert(0,str(ROOT/'PAPER_OGBL_COLLAB_20261019'))
source=(ROOT/'PAPER_OGBL_COLLAB_20261019/runner.py').read_text()
# Isolate cache paths only; no architecture or mathematical changes.
adapter=H/'host_adapter57.py'
if not adapter.exists():adapter.write_text(source.replace("Path('/dev/shm/DCDLP_COLLAB_20261019')","Path(os.environ['J57_HOST_RAM'])"))
c=load('j57_host',adapter)
sys.path.insert(0,str(ROOT/'L3_RESPONSE_ROLE_COALITION100_20261022'))
r=load('j57_original46',ROOT/'L3_RESPONSE_ROLE_COALITION100_20261022/runner.py')
ev=load('j57_events',ROOT/'L3_RESP_SET_COLLAB100_20261021/event_ops.py');roles=r.role_ops
BATCH=8192
ARMS=['M0','RAW_SET','COS','FULL_EVENT','COALITION','ROLE_RANDOM'];DS=None;D=None
def write(path,x):c.write(path,x)
def ah(x):return c.ah(x)
def config(ds):
 global DS,D
 DS=ds;D=H/ds;c.HERE=D/'host';os.environ['J57_HOST_RAM']='/dev/shm/J57_HOST_'+ds
def arrays():
 a=c.inputs()
 return {k:(np.asarray(v,dtype=np.int64) if k in ['train','valid_pos','valid_neg'] else v) for k,v in a.items()}
def transformed(raw,role,arm):
 if arm=='RAW_SET':return np.c_[raw[:,[6,7,2,3,4,5]],np.zeros((len(raw),2))]
 return np.c_[raw[:,:6],raw[:,6:8] if arm=='FULL_EVENT' else role[:,:2] if arm=='COALITION' else role[:,4:6]]
def prepare():
 dest=D/'events';dest.mkdir(exist_ok=True)
 if (dest/'READY.json').exists():return
 a=arrays();g=c.graph(a);x=a['x'].astype(np.float64);x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12);sx=csr_matrix(x);S=g.dot(x);nm=np.linalg.norm(S,axis=1);ec=ev.edge_dot(g.indptr,g.indices,sx.indptr,sx.indices,sx.data,S)
 keys=np.load(c.HERE/'cache/keys.npy');du,lens=ev.sizes(g.indptr,g.indices,keys,len(x));off=np.r_[0,np.cumsum(lens)];raw=np.lib.format.open_memmap(str(dest/'raw.npy'),mode='w+',dtype=np.float32,shape=(int(off[-1]),8));out=np.lib.format.open_memmap(str(dest/'role.npy'),mode='w+',dtype=np.float32,shape=(int(off[-1]),6));start=time.time();coverage=[]
 for lo in range(0,len(keys),2048):
  hi=min(lo+2048,len(keys));oo=off[lo:hi+1]-off[lo];v=ev.tokens_only(g.indptr,g.indices,sx.indptr,sx.indices,sx.data,S,nm,ec,keys[lo:hi],len(x),oo,du[lo:hi]);z,proper=roles.build(g.indptr,g.indices,x,keys[lo:hi],oo,du[lo:hi],v,S,len(x));assert np.isfinite(v).all() and np.isfinite(z).all();raw[off[lo]:off[hi]]=v;out[off[lo]:off[hi]]=z;coverage.extend((proper>0).tolist())
  write(dest/'progress.json',dict(state='BUILD_EVENTS',done=hi,total=len(keys),seconds=time.time()-start,test_opened=False))
 raw.flush();out.flush();np.save(dest/'off.npy',off);np.save(dest/'du.npy',du)
 # Independent existing dense implementation, including present target and reversed endpoints.
 sample=keys[:12];dense=r.p.f.build(g,x,sample);idx=np.concatenate([np.arange(off[i],off[i+1]) for i in range(len(sample))]);assert np.allclose(dense['values'],raw[idx],atol=2e-5)
 norms={}
 for seed in range(3):
  train=c.keys(a['train'],len(x));neg=c.keys(np.load(c.HERE/'cache'/('negative_seed%d.npy'%seed)),len(x));freq=np.bincount(np.searchsorted(keys,np.r_[train,neg]),minlength=len(keys));norms[str(seed)]={}
  for arm in ['RAW_SET','FULL_EVENT','COALITION','ROLE_RANDOM']:
   sm=np.zeros(8);sq=sm.copy();den=0.
   for lo in range(0,len(keys),8192):
    hi=min(lo+8192,len(keys));w=np.repeat(freq[lo:hi],lens[lo:hi]).astype(np.float64);v=transformed(raw[off[lo]:off[hi]],out[off[lo]:off[hi]],arm).astype(np.float64);sm+=(v*w[:,None]).sum(0);sq+=(v*v*w[:,None]).sum(0);den+=w.sum()
   mu=sm/den;sd=np.sqrt(np.maximum(sq/den-mu*mu,0)).clip(min=1e-8);norms[str(seed)][arm]=dict(mean=mu.tolist(),std=sd.tolist())
  pairs=np.r_[a['train'],np.load(c.HERE/'cache'/('negative_seed%d.npy'%seed))];cs=(x[pairs[:,0]]*x[pairs[:,1]]).sum(1);norms[str(seed)]['COS']=dict(mean=[float(cs.mean())]+[0.]*7,std=[max(float(cs.std()),1e-8)]+[1.]*7)
 changed=float(np.mean(np.max(np.abs(out[:,:2]-out[:,4:6]),axis=1)>1e-7)) if len(out) else 0.
 assert changed>0 and np.any(np.abs(out[:,:2])>1e-7),'DEGENERATE_J_OR_RANDOM_CONTROL'
 write(dest/'norms.json',norms);write(dest/'READY.json',dict(state='PASS',candidates=len(keys),events=int(off[-1]),proper_candidate_fraction=float(np.mean(coverage)),random_changed_event_fraction=changed,train_only_norms=True,dense_comparison_pass=True,seconds=time.time()-start,test_opened=False))
class Bank:
 def __init__(self,seed,arm):
  a=arrays();self.n=len(a['x']);self.arm=arm;dest=D/'events';self.keys=torch.as_tensor(np.load(c.HERE/'cache/keys.npy'),device='cuda');self.off=torch.as_tensor(np.load(dest/'off.npy'),device='cuda');self.du=torch.as_tensor(np.load(dest/'du.npy'),device='cuda')
  norm=json.loads((dest/'norms.json').read_text())[str(seed)][arm];self.mu=torch.tensor(norm['mean'],device='cuda');self.sd=torch.tensor(norm['std'],device='cuda');self.x=None
  if arm=='COS':
   x=a['x'].copy();x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12);self.x=torch.tensor(x,device='cuda')
  else:
   raw=np.load(dest/'raw.npy',mmap_mode='r');z=np.load(dest/'role.npy',mmap_mode='r');self.v=torch.empty((len(raw),8),device='cuda');self.common=torch.empty(len(raw),dtype=torch.bool,device='cuda')
   for lo in range(0,len(raw),131072):self.v[lo:lo+131072]=torch.as_tensor(transformed(raw[lo:lo+131072],z[lo:lo+131072],arm).astype(np.float32),device='cuda');self.common[lo:lo+131072]=torch.as_tensor(raw[lo:lo+131072,4]>.5,device='cuda')
 def batch(self,edge):
  pairs=edge.T;B=len(pairs);u=torch.minimum(pairs[:,0],pairs[:,1]);v=torch.maximum(pairs[:,0],pairs[:,1]);ci=torch.searchsorted(self.keys,u*self.n+v);assert torch.equal(self.keys[ci],u*self.n+v)
  if self.arm=='COS':
   vals=torch.zeros((B*2,8),device='cuda');vals[:,0]=(self.x[u]*self.x[v]).sum(1).repeat_interleave(2);row=torch.arange(B,device='cuda').repeat_interleave(2);end=torch.arange(B*2,device='cuda');counts=torch.ones(2*B,device='cuda',dtype=torch.long);common=torch.zeros(2*B,device='cuda',dtype=torch.bool)
  else:
   st=self.off[ci];ln=self.off[ci+1]-st;row=torch.repeat_interleave(torch.arange(B,device='cuda'),ln);before=ln.cumsum(0)-ln;local=torch.arange(len(row),device='cuda')-before[row];idx=st[row]+local;vals=self.v[idx];end=row*2+(local>=self.du[ci][row]).long();counts=torch.stack((self.du[ci],ln-self.du[ci]),1).flatten();common=self.common[idx]
  return dict(B=B,tokens=(vals-self.mu)/self.sd,common=common,batch=row,endpoint=end,counts=counts)
class Zero(nn.Module):
 def forward(self,x):return x.new_zeros(len(x))
class Wrapped(nn.Module):
 def __init__(self,base,seed,arm):
  super().__init__();self.base=base;self.base.head=Zero();self.arm=arm;self.bank=None;self.head=None
  if arm!='M0':self.bank=Bank(seed,arm);self.head=r.Head(seed).cuda();assert sum(p.numel() for p in self.head.parameters())==1201
 def setalpha(self,a):return self.base.setalpha(a)
 def delta(self,e):
  if self.head is None:return torch.zeros(e.shape[1],device=e.device)
  return torch.cat([self.head(self.bank.batch(e[:,lo:lo+256]),'RESP_SET') for lo in range(0,e.shape[1],256)])
 def forward(self,x,adj,e,*args,**kw):
  y=self.base(x,adj,e,*args,**kw);return y+self.delta(e).reshape(y.shape)
 def multidomainforward(self,x,adj,e,*args,**kw):
  y=self.base.multidomainforward(x,adj,e,*args,**kw);return y+self.delta(e).reshape(y.shape)
def build(seed,arm):
 assert torch.__version__=='2.5.1+cu124','MATCHED_TRAINING_RUNTIME_REQUIRED'
 a=arrays();model,old,_,data,tr,scope,initial=c.make_ncnc(a,seed,'Proposed');pred=Wrapped(old,seed,arm).cuda();initial_host=c.ah(np.frombuffer(b''.join(v.detach().cpu().numpy().tobytes() for obj in [model,pred.base] for v in obj.parameters()),dtype=np.uint8));opt=torch.optim.Adam([dict(params=model.parameters(),lr=.0082),dict(params=pred.parameters(),lr=.0037)]);return model,pred,opt,data,tr,scope,a,initial_host
def evaluate(model,pred,data,a,dest,epoch,limit=None):
 model.eval();pred.eval();pos=a['valid_pos'] if limit is None else a['valid_pos'][:limit];neg=a['valid_neg'] if limit is None else a['valid_neg'][:limit]
 def score(pp):
  out=[];pp=pp.reshape(-1,2)
  with torch.no_grad():
   x=model(data.x,data.adj_t)
   for lo in range(0,len(pp),1024):out.append(pred(x,data.adj_t,torch.tensor(pp[lo:lo+1024].T,device='cuda')).flatten().cpu().numpy())
  return np.concatenate(out)
 ps=score(pos);ns=score(neg).reshape(len(pos),20);rank=1+.5*((ns>=ps[:,None]).sum(1)+(ns>ps[:,None]).sum(1));from sklearn.metrics import average_precision_score,roc_auc_score
 scores=np.r_[ps,ns.ravel()].astype(np.float64);labels=np.r_[np.ones(len(ps)),np.zeros(ns.size)];m=dict(mrr=float((1/rank).mean()),hits1=float((rank<=1).mean()),hits10=float((rank<=10).mean()),ap=float(average_precision_score(labels,scores)),auc=float(roc_auc_score(labels,scores)),ce=float(np.mean(np.logaddexp(0,scores)-labels*scores)))
 np.savez_compressed(dest/('validation_epoch%d.npz'%epoch),positive=ps,negative=ns,query_pairs=pos);return m
def train(seed,arm,smoke=False):
 dest=D/('smoke' if smoke else 'results')/arm/('seed%d'%seed);dest.mkdir(parents=True,exist_ok=True)
 if (dest/'result.json').exists():return
 model,pred,opt,data,tr,scope,a,initial=build(seed,arm);torch.cuda.reset_peak_memory_stats();neg=np.load(c.HERE/'cache'/('negative_seed%d.npy'%seed));scope['negative_sampling']=lambda *args,**kw:torch.tensor(neg.T.copy(),device='cuda');history=[];start=time.time();edge=torch.tensor(a['train'][:32].T,device='cuda')
 if smoke and pred.head is not None:
  with torch.no_grad():
   assert torch.equal(pred.delta(edge),torch.zeros(32,device='cuda'));last=pred.head.net[-1];old=last.weight.clone();last.weight.fill_(.2);assert torch.allclose(pred.delta(edge),pred.delta(edge.flip(0)),atol=2e-5);last.weight.copy_(old)
 for ep in range(1,3 if smoke else 101):
  t=time.time();loss=scope['train'](model,pred,data,{'train':{'edge':tr[:BATCH] if smoke else tr}},opt,BATCH,True,[],None);torch.cuda.synchronize();assert np.isfinite(loss);history.append(dict(epoch=ep,loss=float(loss),seconds=time.time()-t));write(dest/'progress.json',dict(state='TRAINING',epoch=ep,epochs=100,arm=arm,seed=seed,seconds=time.time()-start,test_opened=False));print(DS,arm,seed,ep,loss,flush=True)
  if smoke:
   if ep==2:
    if pred.head is not None:assert pred.head.input.weight.grad.norm().item()>0
    m=evaluate(model,pred,data,a,dest,2,32);write(dest/'SMOKE.json',dict(state='PASS',initial_host=initial,metrics=m,peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,nonzero_head_symmetry=True,gradient_pass=True,test_opened=False));return
  elif ep==100:
   m=evaluate(model,pred,data,a,dest,100)
   with gzip.open(dest/'epoch100.pt.gz','wb',compresslevel=1) as f:torch.save(dict(model=model.state_dict(),predictor=pred.state_dict(),optimizer=opt.state_dict(),epoch=100),f)
 write(dest/'result.json',dict(state='COMPLETE',dataset=DS,arm=arm,seed=seed,epochs=100,primary='mrr',batch_size=BATCH,optimizer_lrs=[.0082,.0037],metrics=m,history=history,seconds=time.time()-start,initial_host=initial,input_hashes=json.loads((c.HERE/'cache/INPUT_READY.json').read_text())['inputs'],negative_hash=ah(neg),peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,software=dict(torch=torch.__version__,cuda=torch.version.cuda,gpu=torch.cuda.get_device_name()),test_opened=False))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('command',choices=['host','events','smoke','train']);ap.add_argument('--dataset',required=True);ap.add_argument('--arm',choices=ARMS,default='COALITION');ap.add_argument('--seed',type=int,default=0);z=ap.parse_args();config(z.dataset)
 if z.command=='host':c.prepare_proposed()
 elif z.command=='events':prepare()
 else:train(z.seed,z.arm,z.command=='smoke')
if __name__=='__main__':main()
