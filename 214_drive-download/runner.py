"""Frozen RESP_SET coverage. Existing citation protocol, no test or split changes."""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ.setdefault(k,'3')
os.environ.setdefault('NUMBA_NUM_THREADS','8')
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import sys,json,time,argparse,importlib.util
from pathlib import Path
import numpy as np
import torch
from torch import nn
from scipy import sparse
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT/'L3_RESPONSE_GRAPH100_20261021'))
sp=importlib.util.spec_from_file_location('frozen_response',ROOT/'L3_RESPONSE_GRAPH100_20261021/runner.py');p=importlib.util.module_from_spec(sp);sys.modules[sp.name]=p;sp.loader.exec_module(p)
sp=importlib.util.spec_from_file_location('compact_events',ROOT/'L3_RESP_SET_COLLAB100_20261021/event_ops.py');f=importlib.util.module_from_spec(sp);sys.modules[sp.name]=f;sp.loader.exec_module(f)
ORIGINAL_WRAPPER=p.Wrapper
def features(v,arm):return np.c_[v[:,6:8],v[:,2:6]] if arm=='RAW_SET' else v[:,:6]

def prepare(ds):
 dest=HERE/ds/'cache';dest.mkdir(parents=True,exist_ok=True)
 if (dest/'READY.json').exists():return
 start=time.perf_counter();a=p.l.joint().f.inputs('FINAL',ds);g=p.l.buddy().graph(a);x=a['x'].astype(np.float64);x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12)
 sx=sparse.csr_matrix(x);sums=g.dot(x);norm_sums=np.linalg.norm(sums,axis=1);h=f.edge_dot(g.indptr,g.indices,sx.indptr,sx.indices,sx.data,sums)
 norms={str(s):{} for s in range(3)};stats={}
 for split in ['train','valid']:
  with np.load(p.l.joint().lm.DATA/ds/(split+'_features.npz')) as z:keys=z['keys'].copy();freq=z['frequency'][:,:3].copy() if split=='train' else None
  du,length=f.sizes(g.indptr,g.indices,keys,g.shape[0]);off=np.r_[0,np.cumsum(length)];values=np.empty((int(off[-1]),8),np.float32)
  for lo in range(0,len(keys),10000):
   hi=min(lo+10000,len(keys));values[off[lo]:off[hi]]=f.tokens_only(g.indptr,g.indices,sx.indptr,sx.indices,sx.data,sums,norm_sums,h,keys[lo:hi],g.shape[0],off[lo:hi+1]-off[lo],du[lo:hi])
   p.write(dest/'progress.json',dict(split=split,candidates_done=hi,total=len(keys),seconds=time.perf_counter()-start))
  # Compare independent dense frozen implementation, including present-target edges.
  sample=np.unique(np.r_[np.arange(min(12,len(keys))),np.linspace(0,len(keys)-1,12).astype(int)])
  old=p.f.build(g,x,keys[sample]);idx=np.concatenate([np.arange(off[i],off[i+1]) for i in sample]);err=float(np.abs(old['values']-values[idx]).max()) if len(idx) else 0.
  assert err<2e-5,(ds,split,err)
  assert np.array_equal(old['du'],du[sample])
  np.savez_compressed(dest/(split+'.npz'),keys=keys,offset=off,du=du,values=values)
  stats[split]=dict(candidates=len(keys),events=len(values),values_hash=p.ah(values),keys_hash=p.ah(keys),frozen_dense_max_error=err,event_quantiles=np.quantile(length,[0,.5,.99,1]).tolist())
  if split=='train':
   for seed in range(3):
    w=np.repeat(freq[:,seed].astype(np.float64),length);total=w.sum()
    for arm in ['RESP_SET','RAW_SET']:
     v=features(values,arm).astype(np.float64);mu=(v*w[:,None]).sum(0)/total;sd=np.sqrt(np.maximum((v*v*w[:,None]).sum(0)/total-mu*mu,0)).clip(min=1e-8);norms[str(seed)][arm]=dict(mean=mu.tolist(),std=sd.tolist())
 p.write(dest/'norms.json',norms);p.write(dest/'READY.json',dict(state='COMPLETE',dataset=ds,seconds=time.perf_counter()-start,splits=stats,test_opened=False,normalization='original training event occurrence frequency, train-only'))

class Cache:
 def __init__(self,split,seed,arm,store):
  with np.load(p.HERE/'cache'/(split+'.npz')) as z:
   assert np.array_equal(z['keys'],store.keys.cpu().numpy());self.off=torch.as_tensor(z['offset'],device='cuda');self.du=torch.as_tensor(z['du'].astype(np.int64),device='cuda');v=features(z['values'],arm).astype(np.float64);self.common=torch.as_tensor(z['values'][:,4]>0,device='cuda')
  norm=json.loads((p.HERE/'cache/norms.json').read_text())[str(seed)][arm];self.v=torch.as_tensor(((v-norm['mean'])/norm['std']).astype(np.float32),device='cuda')
 def batch(self,ix):
  B=len(ix);start=self.off[ix];length=self.off[ix+1]-start;before=length.cumsum(0)-length;bid=torch.repeat_interleave(torch.arange(B,device='cuda'),length);local=torch.arange(len(bid),device='cuda');glob=start[bid]+local-before[bid];endpoint=bid*2+(local-before[bid]>=self.du[ix][bid]).long();counts=torch.stack((self.du[ix],length-self.du[ix]),1).flatten()
  return dict(B=B,tokens=self.v[glob],common=self.common[glob],batch=bid,endpoint=endpoint,counts=counts)

class Wrapper(ORIGINAL_WRAPPER):
 def added_delta(self,edge):
  if self.arm=='M0':return torch.zeros(edge.shape[1],device=edge.device)
  ix=self.store.lookup(edge.T);return torch.cat([self.supplement(self.cache[id(self.store)].batch(ix[lo:lo+p.CHUNK]),'RESP_SET') for lo in range(0,len(ix),p.CHUNK)])
 def forward(self,x,adj,edge,*args,**kw):
  y=self.base(x,adj,edge,*args,**kw);assert y.numel()==edge.shape[1],(y.shape,edge.shape)
  d=self.added_delta(edge);assert d.numel()==y.numel();return y+d.reshape(y.shape)

def main():
 ap=argparse.ArgumentParser();ap.add_argument('command',choices=['prepare','smoke','train']);ap.add_argument('--dataset',choices=['cora','pubmed'],required=True);ap.add_argument('--arm',choices=['M0','RESP_SET','RAW_SET'],default='RESP_SET');ap.add_argument('--seed',type=int,default=0);z=ap.parse_args()
 p.DS=z.dataset;p.HERE=HERE/z.dataset;p.HERE.mkdir(exist_ok=True);p.Cache=Cache;p.Wrapper=Wrapper
 if z.command=='prepare':prepare(z.dataset)
 else:p.train(z.seed,z.arm,z.command=='smoke')
if __name__=='__main__':main()
