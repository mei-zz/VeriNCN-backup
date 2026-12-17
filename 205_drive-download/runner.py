"""Two missing ablations; historical FULL/LOO/random/generic results reused."""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ.setdefault(k,'3')
os.environ.setdefault('NUMBA_NUM_THREADS','4');os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import sys,importlib.util,json,time,argparse
from pathlib import Path
import numpy as np
import torch
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;PARENT=ROOT/'L3_LOO_TEN100_20261021';sys.path.insert(0,str(PARENT))
sp=importlib.util.spec_from_file_location('role_parent',PARENT/'runner.py');p=importlib.util.module_from_spec(sp);sys.modules[sp.name]=p;sp.loader.exec_module(p)
import role_ops as f
from scipy.sparse import csr_matrix
l=p.l;c=p.c;write=p.write;ah=p.ah;DS=p.DS;ARMS=['ROLE_ADD_ONLY','ROLE_SIZE_ONLY']

def data(ds):
 a=l.joint().f.inputs('FINAL',ds);g=l.buddy().graph(a);x=a['x'].astype(np.float64);x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12);xx=csr_matrix(x);S=g.dot(x);return a,g,x,(g.indptr,g.indices,xx.indptr,xx.indices,xx.data,x,S,np.linalg.norm(S,axis=1))

def prepare(ds):
 dest=HERE/'cache'/ds;dest.mkdir(parents=True,exist_ok=True)
 if (dest/'READY.json').is_file():return
 start=time.perf_counter();a,g,x,args=data(ds);norms={str(s):{} for s in range(3)};meta={};n=len(x)
 for split in ['train','valid']:
  with np.load(l.joint().lm.DATA/ds/(split+'_features.npz')) as z:keys=z['keys'].copy();freq=z['frequency'][:,:3].copy() if split=='train' else None
  raw=np.empty((len(keys),8),np.float32)
  for lo in range(0,len(keys),8192):
   kk=keys[lo:lo+8192];raw[lo:lo+len(kk)]=f.compute(*args,np.c_[kk//n,kk%n]);write(dest/'progress.json',dict(split=split,done=lo+len(kk),total=len(keys)))
  assert np.isfinite(raw).all()
  with np.load(PARENT/'cache'/ds/(split+'_ROLE_COALITION.npz')) as z:err=float(np.abs(z['values']-raw[:,:2]).max());assert err<2e-6,('ROLE_MISMATCH',err)
  with np.load(PARENT/'cache'/ds/(split+'_LOO_DUP.npz')) as z:looerr=float(np.abs(z['values']-raw[:,6:8]).max());assert looerr<2e-5,('LOO_MISMATCH',looerr)
  kk=keys[:64];assert np.array_equal(raw[:64],f.compute(*args,np.c_[kk%n,kk//n]))
  np.savez_compressed(dest/(split+'.npz'),keys=keys,values=raw[:,2:6]);meta[split]=dict(candidates=len(keys),keys_hash=ah(keys),role_error=err,loo_error=looerr,endpoint_swap_exact=True,feature_std=raw[:,2:6].std(0).tolist())
  if split=='train':
   for s in range(3):
    for i,arm in enumerate(ARMS):norms[str(s)][arm]=p.p.norm(raw[:,2+i*2:4+i*2].astype(np.float64),freq[:,s].astype(np.float64))
 write(dest/'norms.json',norms);write(dest/'READY.json',dict(state='COMPLETE',seconds=time.perf_counter()-start,splits=meta,test_opened=False))

class Supplement(p.Supplement):
 def __init__(self,base,ds,seed,arm,stores):
  # Reuse inherited output, store and symmetry methods; only feature loading differs.
  torch.nn.Module.__init__(self);self.base=base;self.arm=arm;self.store=stores['train'];self.values={};self.supplement=c.oldsoc().Supplement(seed+97,'SOC');normal=json.loads((HERE/'cache'/ds/'norms.json').read_text())[str(seed)][arm];i=ARMS.index(arm)
  for split,store in stores.items():
   with np.load(HERE/'cache'/ds/(split+'.npz')) as z:assert np.array_equal(z['keys'],store.keys.cpu().numpy());v=z['values'][:,i*2:i*2+2]
   self.values[id(store)]=torch.tensor(((v.astype(np.float64)-normal['mean'])/normal['std']).astype(np.float32),device='cuda')

def make(ds,seed,arm):
 model,base,oldopt,data,tr,scope,a,stores,ev,audit,batch,ref=p.p.make(ds,seed,'LOO_INFLUENCE');pred=Supplement(base,ds,seed,arm,stores).cuda();pred.set_store(stores['train']);rates=[g['lr'] for g in oldopt.param_groups];opt=torch.optim.Adam([dict(params=model.parameters(),lr=rates[0]),dict(params=pred.parameters(),lr=rates[1])]);count=sum(z.numel() for z in pred.supplement.parameters());assert count==33
 reference=json.loads((PARENT/'results'/ds/'ROLE_COALITION'/('seed%d'%seed)/'result.json').read_text());assert c.statehash(pred.supplement)==reference['parameter_audit']['initial_new_head_hash'];assert audit['initial_full_host_hash']==reference['parameter_audit']['initial_full_host_hash'];assert sum(z.numel() for obj in [model,pred] for z in obj.parameters())==reference['parameter_audit']['total_parameters']
 audit.update(arm=arm,new_supplement_parameters=33,full_added_parameters_over_NCNC=1847,total_parameters=reference['parameter_audit']['total_parameters'],initial_new_head_hash=c.statehash(pred.supplement),initial_base_loo_head_hash=c.statehash(base.supplement),comparison='same frozen role groups and eligibility; vary nonadditive response vs additive response vs size; FULL reused')
 return model,pred,opt,data,tr,scope,a,stores,ev,audit,batch,ref

def cost(ds):
 from numba import set_num_threads
 dest=HERE/'reports';a,g,x,args=data(ds);n=len(x)
 with np.load(PARENT/'cache'/ds/'valid.npz') as z:keys=z['keys'];pairs=np.c_[keys//n,keys%n]
 # Warm each signature before timing, then paired alternating sweeps on one CPU thread budget.
 f.compute(*args,pairs[:16],True);f.compute(*args,pairs[:16],False);set_num_threads(8);times=[]
 for repeat in range(5):
  for groups in ([False,True] if repeat%2==0 else [True,False]):
   start=time.perf_counter();raw=f.compute(*args,pairs,groups);seconds=time.perf_counter()-start;times.append(dict(repeat=repeat,groups=groups,seconds=seconds,candidates=len(pairs)))
 head=c.oldsoc().Supplement(97,'SOC');z=torch.zeros((8192,2),device='cuda');torch.cuda.synchronize()
 with torch.no_grad():
  for _ in range(20):head(z)
  torch.cuda.synchronize();start=time.perf_counter()
  for _ in range(200):head(z)
  torch.cuda.synchronize();gpu_seconds=(time.perf_counter()-start)/200
 report=dict(dataset=ds,scope='predeclared fixed validation population,5 paired CPU repetitions8threads; excludes graph loading and JIT; all10 legacy preparation timing not treated as ROLE cost',cpu=times,gpu_head_batch=8192,gpu_head_seconds_per_batch=gpu_seconds,new_head_parameters=33,feature_bytes_per_candidate=8,torch_version=torch.__version__,test_opened=False)
 write(dest/('COST_'+ds+'.json'),report)

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('command',choices=['prepare','smoke','train','cost']);ap.add_argument('--dataset',choices=DS,required=True);ap.add_argument('--arm',choices=ARMS,default=ARMS[0]);ap.add_argument('--seed',type=int,default=0);a=ap.parse_args()
 if a.command=='prepare':prepare(a.dataset)
 elif a.command=='cost':cost(a.dataset)
 else:p.HERE=HERE;p.make=make;p.train(a.dataset,a.seed,a.arm,a.command=='smoke')
