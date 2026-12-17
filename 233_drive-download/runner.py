import os
for key in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ.setdefault(key,'4')
import sys,argparse,json,time,gzip,random,hashlib
from pathlib import Path
import numpy as np
import torch
from torch import nn
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;PARENT=ROOT/'PAPER_OGBL_COLLAB_20261019';sys.path.insert(0,str(PARENT));import runner as r
ARMS=['ADAPTIVE','ORDINARY_MLP','SHUFFLED_CONDITION']
def write(p,d):r.write(p,d)
def prepare():
 if (HERE/'cache/READY.json').is_file():return
 p=HERE/'cache';p.mkdir(exist_ok=True);a=r.inputs();n=len(a['x']);keys=np.load(PARENT/'cache/keys.npy',mmap_mode='r');raw=np.load(PARENT/'cache/raw.npy',mmap_mode='r');module,x,sums,degree,edgekeys=r.semantic(a);start=time.perf_counter()
 out=np.lib.format.open_memmap(str(p/'features.npy'),mode='w+',dtype=np.float32,shape=(len(keys),4))
 for j in range(0,len(keys),8192):
  kk=keys[j:j+8192];u,v=kk//n,kk%n;loc=np.searchsorted(edgekeys,kk);present=edgekeys[loc.clip(max=len(edgekeys)-1)]==kk
  xu,xv=x[u],x[v];mu=sums[u]-present[:,None]*xv;mv=sums[v]-present[:,None]*xu;mu[(degree[u]-present)==0]=0;mv[(degree[v]-present)==0]=0;mu/=np.maximum(np.linalg.norm(mu,axis=1,keepdims=True),1e-12);mv/=np.maximum(np.linalg.norm(mv,axis=1,keepdims=True),1e-12)
  q=.5*(np.einsum('ij,ij->i',xu,mv)+np.einsum('ij,ij->i',xv,mu));b=.5*(np.einsum('ij,ij->i',xu,mu)+np.einsum('ij,ij->i',xv,mv));out[j:j+len(kk)]=np.c_[q,b,np.minimum(raw[j:j+len(kk),18],raw[j:j+len(kk),19]),raw[j:j+len(kk),15]]
  if j==0:
   reference=module.features(kk[:128],x,sums,degree,edgekeys);assert np.allclose(out[j:j+128,:2],reference[:,[2,3]],atol=1e-7)
  if j%131072==0:write(p/'progress.json',dict(state='PREPARING_Q_B',done=j+len(kk),total=len(keys),seconds=time.perf_counter()-start))
 out.flush();valididx=np.unique(np.searchsorted(keys,r.keys(np.r_[a['valid_pos'],a['valid_neg']],n)));summary={}
 def donor(ids,seed,name):
  bins=np.floor((raw[ids,27].astype(np.float64)+1)*5).astype(np.int32);perm=np.arange(len(keys),dtype=np.int32);rng=np.random.RandomState(seed)
  for b in np.unique(bins):
   ix=ids[bins==b];perm[ix]=rng.permutation(ix)
  changed=np.any(out[ids][:,[2,3,1]]!=out[perm[ids]][:,[2,3,1]],axis=1);np.save(p/name,perm);return dict(unique_candidates=len(ids),changed_unique_fraction=float(changed.mean()))
 for seed in range(3):
  tridx=np.searchsorted(keys,r.keys(a['train'],n));negidx=np.searchsorted(keys,r.keys(np.load(PARENT/'cache'/('negative_seed%d.npy'%seed)),n));ix=np.r_[tridx,negidx];mu=np.zeros(4);ss=np.zeros(4)
  for j in range(0,len(ix),65536):v=out[ix[j:j+65536]].astype(np.float64);mu+=v.sum(0);ss+=(v*v).sum(0)
  mu/=len(ix);std=np.sqrt(np.maximum(ss/len(ix)-mu*mu,0)).clip(min=1e-6);write(p/('norm_seed%d.json'%seed),dict(mean=mu.tolist(),std=std.tolist(),fit='training positive+seed-specific negative occurrences only'))
  trunique=np.unique(ix);d=donor(trunique,20261020+seed,'train_donor_seed%d.npy'%seed);d['valid']=donor(valididx,20262020+seed,'valid_donor_seed%d.npy'%seed)
  perm=np.load(p/('train_donor_seed%d.npy'%seed),mmap_mode='r');d['changed_training_occurrence_fraction']=float(np.any(out[ix][:,[2,3,1]]!=out[perm[ix]][:,[2,3,1]],axis=1).mean());summary[str(seed)]=d
 write(p/'READY.json',dict(state='COMPLETE',pairs=len(keys),features=['q','b','log_min_degree','log_CN'],shuffle=summary,seconds=time.perf_counter()-start,test_opened=False))
class Zero(nn.Module):
 def forward(self,x):return x.new_zeros((len(x),1))
class SemanticHead(nn.Module):
 def __init__(self,oldhead,seed,arm):
  super().__init__();self.arm=arm
  with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
   torch.manual_seed(20261020+seed)
   if arm=='ORDINARY_MLP':
    self.mlp=nn.Sequential(nn.Linear(5,3),nn.ReLU(),nn.Linear(3,7),nn.ReLU(),nn.Linear(7,1)).cuda();nn.init.zeros_(self.mlp[4].weight);nn.init.zeros_(self.mlp[4].bias)
   else:
    self.context_head=oldhead;self.lambda_net=nn.Sequential(nn.Linear(3,4),nn.ReLU(),nn.Linear(4,1)).cuda();nn.init.zeros_(self.lambda_net[2].weight);nn.init.zeros_(self.lambda_net[2].bias)
  assert sum(p.numel() for p in self.parameters())==54
 def forward(self,old,extra,rel,b,rstd):
  if self.arm=='ORDINARY_MLP':return self.mlp(torch.cat((old[:,:1],extra[:,[0,1,2,3]]),1)).flatten()
  lam=2*torch.sigmoid(self.lambda_net(rel));adaptive=old[:,1:2]+(1-lam)*b[:,None]/rstd;return self.context_head(torch.cat((old[:,:1],adaptive),1)).flatten()
class Wrapper(nn.Module):
 def __init__(self,base,seed,arm):
  super().__init__();self.base=base;self.arm=arm;old=base.head;base.head=Zero();self.semantic=SemanticHead(old,seed,arm)
  raw=np.load(HERE/'cache/features.npy',mmap_mode='r');norm=json.loads((HERE/'cache'/('norm_seed%d.json'%seed)).read_text());mu=np.array(norm['mean']);sd=np.array(norm['std']);self.extra=torch.empty((len(raw),4),device='cuda');self.b=torch.tensor(np.array(raw[:,1]),device='cuda')
  for j in range(0,len(raw),65536):self.extra[j:j+65536]=torch.tensor(((raw[j:j+65536]-mu)/sd).astype(np.float32),device='cuda')
  self.rstd=float(json.loads((PARENT/'cache'/('norm_seed%d.json'%seed)).read_text())['std'][28])
  if arm=='SHUFFLED_CONDITION':self.train_donor=torch.tensor(np.load(HERE/'cache'/('train_donor_seed%d.npy'%seed)),device='cuda',dtype=torch.long);self.valid_donor=torch.tensor(np.load(HERE/'cache'/('valid_donor_seed%d.npy'%seed)),device='cuda',dtype=torch.long)
 def setalpha(self,a):return self.base.setalpha(a)
 def delta(self,edge):
  pp=edge.T;k=torch.minimum(pp[:,0],pp[:,1])*self.base.n+torch.maximum(pp[:,0],pp[:,1]);idx=torch.searchsorted(self.base.k,k);assert torch.equal(self.base.k[idx],k);x=self.extra[idx];rel=x[:,[2,3,1]]
  if self.arm=='SHUFFLED_CONDITION':rel=self.extra[(self.train_donor if self.training else self.valid_donor)[idx]][:,[2,3,1]]
  return self.semantic(self.base.values[idx,27:29],x,rel,self.b[idx],self.rstd)
 def forward(self,x,adj,edge,*args,**kw):
  z=self.base(x,adj,edge,*args,**kw);return z+self.delta(edge).reshape((-1,)+(1,)*(z.ndim-1))
 def multidomainforward(self,x,adj,edge,*args,**kw):
  z=self.base.multidomainforward(x,adj,edge,*args,**kw);return z+self.delta(edge).reshape((-1,)+(1,)*(z.ndim-1))
def train(seed,arm):
 a=r.inputs();dest=HERE/'results'/arm/('seed%d'%seed);dest.mkdir(exist_ok=True,parents=True);assert not (dest/'result.json').exists();model,base,_,data,tr,scope,initial=r.make_ncnc(a,seed,'Proposed');pred=Wrapper(base,seed,arm).cuda();opt=torch.optim.Adam([dict(params=model.parameters(),lr=.0082),dict(params=pred.parameters(),lr=.0037)]);total=sum(p.numel() for obj in [model,pred] for p in obj.parameters());assert total==39949
 history=[];curves={};start=time.perf_counter();torch.cuda.reset_peak_memory_stats()
 # Initial lambda1 and zero-residual checks; preserve paired CPU/CUDA RNG.
 cpu=torch.get_rng_state();gpu=torch.cuda.get_rng_state();pred.eval();model.eval()
 with torch.no_grad():
  edge=torch.tensor(np.array(a['train'][:32]),device='cuda').T;assert torch.allclose(pred.delta(edge),torch.zeros(32,device='cuda'),atol=1e-7)
  if arm!='ORDINARY_MLP':assert torch.allclose(2*torch.sigmoid(pred.semantic.lambda_net(torch.zeros((32,3),device='cuda'))),torch.ones((32,1),device='cuda'),atol=1e-7)
 torch.set_rng_state(cpu);torch.cuda.set_rng_state(gpu)
 for ep in range(1,21):
  before=time.perf_counter();loss=scope['train'](model,pred,data,{'train':{'edge':tr}},opt,8192,True,[],None);torch.cuda.synchronize();assert np.isfinite(loss);history.append(dict(epoch=ep,loss=float(loss),seconds=time.perf_counter()-before));write(dest/'progress.json',dict(state='TRAINING',arm=arm,seed=seed,epoch=ep,loss=float(loss),seconds=time.perf_counter()-start,test_opened=False));print('ADAPTIVE_EPOCH',arm,seed,ep,loss,flush=True)
  if ep in [5,20]:
   curves[str(ep)],_=r.eval_ncnc(model,pred,data,a,dest,ep)
   with gzip.open(dest/('epoch%d.pt.gz'%ep),'wb',compresslevel=1) as f:torch.save(dict(model=model.state_dict(),predictor=pred.state_dict(),epoch=ep,arm=arm,seed=seed),f)
 write(dest/'result.json',dict(state='COMPLETE',arm=arm,seed=seed,epochs=20,validation=curves,history=history,seconds=time.perf_counter()-start,parameters=total,semantic_parameters=54,added_parameters=1802,initial_backbone_hash=initial,peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,test_opened=False,new_graph_split=False))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('command',choices=['prepare','train']);ap.add_argument('--seed',type=int,default=0);ap.add_argument('--arm',choices=ARMS,default='ADAPTIVE');args=ap.parse_args();prepare() if args.command=='prepare' else train(args.seed,args.arm)
