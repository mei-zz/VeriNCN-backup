"""Frozen stage46 coalition definition on the existing collab protocol."""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ.setdefault(k,'4')
os.environ.setdefault('NUMBA_NUM_THREADS','16')
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import sys,json,time,argparse,importlib.util,gzip
from pathlib import Path
import numpy as np
import torch
from torch import nn
H=Path(__file__).resolve().parent;ROOT=H.parent;HERE=H/'collab'
sys.path.insert(0,str(ROOT/'L3_RESP_SET_COLLAB100_20261021'))
def load(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
p=load('coverage55_collab_parent',ROOT/'L3_RESP_SET_COLLAB100_20261021/runner.py')
role=load('coverage55_role',ROOT/'L3_RESPONSE_ROLE_COALITION100_20261022/role_ops.py')
p.HERE=HERE;p.ramroot=lambda:Path('/dev/shm/L3_COALITION_COVERAGE_20261023')
ARMS=['COALITION','ROLE_RANDOM','FULL_EVENT'];OLD_HEAD=p.RespHead;OLD_WRAP=p.Wrapped

def prepare():
 p.prepare();ram=p.ramroot();ready=HERE/'cache/ROLE_READY.json'
 if ready.exists():return
 started=time.perf_counter();a=p.arrays();x=a['x'].astype(np.float64);x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12)
 ptr=np.load(p.PARENT/'cache/ptr.npy');ix=np.load(p.PARENT/'cache/ix.npy');keys=np.load(p.PARENT/'cache/keys.npy');off=np.load(ram/'offset.npy');du=np.load(ram/'du.npy');values=np.load(ram/'events.npy',mmap_mode='r')
 from scipy.sparse import csr_matrix
 g=csr_matrix((np.ones(len(ix)),ix,ptr),shape=(len(x),len(x)));sums=g.dot(x)
 out=np.lib.format.open_memmap(ram/'coalitions.npy',mode='w+',dtype=np.float32,shape=(len(values),4));proper_total=0;changed=0
 for lo in range(0,len(keys),8192):
  hi=min(lo+8192,len(keys));start=int(off[lo]);end=int(off[hi]);z,proper=role.build(ptr,ix,x,keys[lo:hi],off[lo:hi+1]-start,du[lo:hi],np.array(values[start:end]),sums,len(x));out[start:end,:2]=z[:,:2];out[start:end,2:4]=z[:,4:6];proper_total+=int((proper>0).sum());changed+=int((np.max(np.abs(z[:,:2]-z[:,4:6]),axis=1)>1e-7).sum());out.flush()
  p.write(HERE/'reports/ROLE_PROGRESS.json',dict(done=hi,total=len(keys),seconds=time.perf_counter()-started))
 norms=json.loads((HERE/'cache/norms.json').read_text());allnorm={}
 for seed in range(3):
  freq=p.keyfreq(a['train'],np.load(p.PARENT/'cache'/('negative_seed%d.npy'%seed)),len(x),keys);s=np.zeros((3,2));sq=s.copy();den=0.
  for lo in range(0,len(keys),32768):
   hi=min(lo+32768,len(keys));st=int(off[lo]);en=int(off[hi]);w=np.repeat(freq[lo:hi],np.diff(off[lo:hi+1])).astype(np.float64)
   for j,v in enumerate((out[st:en,:2],out[st:en,2:4],values[st:en,6:8])):
    v=np.asarray(v,dtype=np.float64);s[j]+=(v*w[:,None]).sum(0);sq[j]+=(v*v*w[:,None]).sum(0)
   den+=w.sum()
  allnorm[str(seed)]={}
  for j,arm in enumerate(ARMS):
   mu=s[j]/den;sd=np.sqrt(np.maximum(sq[j]/den-mu*mu,0)).clip(min=1e-8);base=norms[str(seed)]['RESP_SET'];allnorm[str(seed)][arm]=dict(mean=base['mean']+mu.tolist(),std=base['std']+sd.tolist())
 p.write(HERE/'cache/role_norms.json',allnorm);p.write(ready,dict(state='PASS',events=len(values),candidates=len(keys),proper_candidates=proper_total,random_changed_events=changed,seconds=time.perf_counter()-started,definition='stage46 unchanged signed q/b response-sign quadrant coalition',test_opened=False))

class Bank(p.EventBank):
 def __init__(self,seed,arm):
  super().__init__(seed,'RESP_SET');self.extra=torch.as_tensor(np.array(np.load(p.ramroot()/'coalitions.npy',mmap_mode='r')),device='cuda');self.arm=arm
  n=json.loads((HERE/'cache/role_norms.json').read_text())[str(seed)][arm];self.mu8=torch.tensor(n['mean'],device='cuda');self.sd8=torch.tensor(n['std'],device='cuda')
 def batch(self,pairs):
  b=super().batch(pairs);p2=pairs.T;k=torch.minimum(p2[:,0],p2[:,1])*self.n+torch.maximum(p2[:,0],p2[:,1]);ci=torch.searchsorted(self.keys,k);st=self.offset[ci];ln=self.offset[ci+1]-st;before=ln.cumsum(0)-ln;row=torch.repeat_interleave(torch.arange(len(ci),device='cuda'),ln);local=torch.arange(len(row),device='cuda')-before[row];idx=st[row]+local
  first=self.raw[idx,:6];extra=self.raw[idx,6:8] if self.arm=='FULL_EVENT' else self.extra[idx,0:2] if self.arm=='COALITION' else self.extra[idx,2:4];v=torch.cat((first,extra),1);b['tokens']=(v-self.mu8)/self.sd8;return b

class Head(OLD_HEAD):
 def __init__(self,seed):
  super().__init__(seed);old=self.input
  with torch.random.fork_rng(devices=[torch.cuda.current_device()]):torch.manual_seed(20261082+seed);self.input=nn.Linear(8,16)
  with torch.no_grad():self.input.weight[:,:6].copy_(old.weight);self.input.weight[:,6:].zero_();self.input.bias.copy_(old.bias)
  assert sum(x.numel() for x in self.parameters())==1201

class Wrapped(OLD_WRAP):
 def __init__(self,old,seed,arm):
  super().__init__(old,seed,'M0');self.arm=arm;self.response=Head(seed).cuda();self.bank=Bank(seed,arm);self.initial_response_sha256=p.model_hash(self.response)

def build(seed,arm):
 a=p.arrays();model,old,_,data,tr,scope,initial=p.c.make_ncnc(a,seed,'Proposed');pred=Wrapped(old,seed,arm).cuda();opt=torch.optim.Adam([dict(params=model.parameters(),lr=.0082),dict(params=pred.parameters(),lr=.0037)]);return model,pred,opt,data,tr,scope,initial,a

def smoke(arm):
 model,pred,opt,data,tr,scope,initial,a=build(0,arm);neg=np.load(p.PARENT/'cache/negative_seed0.npy');scope['negative_sampling']=lambda *args,**kw:torch.as_tensor(neg.T.copy(),device='cuda');torch.cuda.reset_peak_memory_stats();hist=[]
 original=scope['PermIterator']
 def first_only(*args,**kw):
  for perm in original(*args,**kw):yield perm;break
 scope['PermIterator']=first_only
 for step in range(2):
  loss=scope['train'](model,pred,data,{'train':{'edge':tr}},opt,8192,True,[],None);assert np.isfinite(loss);hist.append(float(loss))
 scope['PermIterator']=original
 assert pred.response.input.weight.grad.norm()>0
 edge=torch.tensor(a['valid_pos'][:64].T,device='cuda')
 with torch.no_grad():
  z=pred.response(pred.bank.batch(edge));zz=pred.response(pred.bank.batch(edge.flip(0)));assert z.shape==(64,) and torch.allclose(z,zz,atol=1e-6)
 dest=HERE/'smoke'/arm;dest.mkdir(parents=True,exist_ok=True);metric,_=p.c.eval_ncnc(model,pred,data,a,dest,2)
 p.write(dest/'SMOKE.json',dict(state='PASS',parameters=sum(t.numel() for t in pred.response.parameters()),initial_host=initial,initial_head=pred.initial_response_sha256,history=hist,validation=metric,peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,test_opened=False))

def train(arm,seed):
 dest=HERE/'results'/arm/('seed%d'%seed);dest.mkdir(parents=True,exist_ok=True)
 if (dest/'result.json').exists():return
 model,pred,opt,data,tr,scope,initial,a=build(seed,arm);neg=np.load(p.PARENT/'cache'/('negative_seed%d.npy'%seed));scope['negative_sampling']=lambda *args,**kw:torch.as_tensor(neg.T.copy(),device='cuda');hist=[];curves={};start=time.perf_counter();torch.cuda.reset_peak_memory_stats()
 for epoch in range(1,101):
  t=time.perf_counter();loss=scope['train'](model,pred,data,{'train':{'edge':tr}},opt,8192,True,[],None);torch.cuda.synchronize();assert np.isfinite(loss);hist.append(dict(epoch=epoch,loss=float(loss),seconds=time.perf_counter()-t));p.write(dest/'progress.json',dict(state='TRAINING',epoch=epoch,epochs=100,arm=arm,seed=seed,loss=float(loss),test_opened=False));print('COALITION_COVERAGE',arm,seed,epoch,float(loss),flush=True)
  if epoch in [20,50,100]:curves[str(epoch)],_=p.c.eval_ncnc(model,pred,data,a,dest,epoch);p.write(dest/'validation_curve.json',curves)
 with gzip.open(dest/'epoch100.pt.gz','wb',compresslevel=1) as f:torch.save(dict(model=model.state_dict(),predictor=pred.state_dict(),epoch=100,seed=seed,arm=arm),f)
 p.write(dest/'result.json',dict(state='COMPLETE',dataset='ogbl-collab',arm=arm,seed=seed,epochs=100,validation=curves,history=hist,seconds=time.perf_counter()-start,initial_host=initial,initial_head=pred.initial_response_sha256,negative_hash=p.ah(neg),new_parameters=1201,torch_version=torch.__version__,peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,test_opened=False))

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('command',choices=['prepare','smoke','train']);ap.add_argument('--arm',choices=ARMS,default='COALITION');ap.add_argument('--seed',type=int,default=0);z=ap.parse_args();HERE.mkdir(exist_ok=True,parents=True)
 if z.command=='prepare':prepare()
 elif z.command=='smoke':smoke(z.arm)
 else:train(z.arm,z.seed)
