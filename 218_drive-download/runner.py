import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ.setdefault(k,'3')
os.environ.setdefault('NUMBA_NUM_THREADS','8');os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import sys,importlib.util,json,time,argparse
from pathlib import Path
import numpy as np
import torch
from torch import nn
import role_ops
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
spec=importlib.util.spec_from_file_location('coverage45',ROOT/'L3_RESP_SET_CORA_PUBMED100_20261022/runner.py');q=importlib.util.module_from_spec(spec);sys.modules[spec.name]=q;spec.loader.exec_module(q)
p=q.p;ARMS=['COALITION','ROLE_RANDOM','ROLE_MEAN','FULL_EVENT'];DS=['cora','pubmed'];OLD_HEAD=p.Head;OLD_EVAL=p.l.evaluate

def prepare(ds):
 dest=HERE/ds/'cache';dest.mkdir(parents=True,exist_ok=True)
 if (dest/'READY.json').exists():return
 a=p.l.joint().f.inputs('FINAL',ds);g=p.l.buddy().graph(a);x=a['x'].astype(np.float64);x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12);sums=g.dot(x);norms={str(s):{} for s in range(3)};stats={};start=time.perf_counter()
 for split in ['train','valid']:
  with np.load(ROOT/'L3_RESP_SET_CORA_PUBMED100_20261022'/ds/'cache'/(split+'.npz')) as z:keys=z['keys'].copy();off=z['offset'].copy();du=z['du'].copy();values=z['values'].copy()
  out,proper=role_ops.build(g.indptr,g.indices,x,keys,off,du,values,sums,len(x));assert np.isfinite(out).all()
  np.savez_compressed(dest/(split+'.npz'),values=out,proper=proper,keys=keys)
  # Segments can be empty: use cumulative changed-event counts, not reduceat spillover.
  changed=np.r_[0,np.cumsum(np.max(np.abs(out[:,:2]),axis=1)>1e-7)];random_changed=np.r_[0,np.cumsum(np.max(np.abs(out[:,:2]-out[:,4:6]),axis=1)>1e-7)]
  stats[split]=dict(candidates=len(keys),events=len(values),proper_coalition_fraction=float((proper>0).mean()),candidate_nonzero_interaction_fraction=float(((changed[off[1:]]-changed[off[:-1]])>0).mean()),random_control_changed_candidate_fraction=float(((random_changed[off[1:]]-random_changed[off[:-1]])>0).mean()),interaction_std=out[:,:2].std(0).tolist(),keys_hash=p.ah(keys),values_hash=p.ah(out))
  if split=='train':
   assert stats[split]['candidate_nonzero_interaction_fraction']>.01,'INSUFFICIENT_TRAIN_FEATURE_COVERAGE'
   with np.load(p.l.joint().lm.DATA/ds/'train_features.npz') as z:freq=z['frequency'][:,:3]
   base_norm=json.loads((ROOT/'L3_RESP_SET_CORA_PUBMED100_20261022'/ds/'cache/norms.json').read_text())
   for seed in range(3):
    w=np.repeat(freq[:,seed].astype(np.float64),np.diff(off));total=w.sum()
    for arm in ARMS:
     v=out[:,{'COALITION':slice(0,2),'ROLE_RANDOM':slice(4,6),'ROLE_MEAN':slice(2,4)}[arm]] if arm!='FULL_EVENT' else values[:,6:8]
     v=v.astype(np.float64);mu=(v*w[:,None]).sum(0)/total;sd=np.sqrt(np.maximum((v*v*w[:,None]).sum(0)/total-mu*mu,0)).clip(min=1e-8)
     norms[str(seed)][arm]=dict(mean=base_norm[str(seed)]['RESP_SET']['mean']+mu.tolist(),std=base_norm[str(seed)]['RESP_SET']['std']+sd.tolist())
 p.write(dest/'norms.json',norms);p.write(dest/'READY.json',dict(state='PASS',seconds=time.perf_counter()-start,statistics=stats,definition='proper response-sign quadrant coalition, signed q/b nonadditivity; target edge removed first',labels_used=False,test_opened=False))

class Cache(q.Cache):
 def __init__(self,split,seed,arm,store):
  with np.load(ROOT/'L3_RESP_SET_CORA_PUBMED100_20261022'/p.DS/'cache'/(split+'.npz')) as z:
   assert np.array_equal(z['keys'],store.keys.cpu().numpy());self.off=torch.as_tensor(z['offset'],device='cuda');self.du=torch.as_tensor(z['du'].astype(np.int64),device='cuda');orig=z['values'].copy();self.common=torch.as_tensor(orig[:,4]>0,device='cuda')
  with np.load(HERE/p.DS/'cache'/(split+'.npz')) as z:
   assert np.array_equal(z['keys'],store.keys.cpu().numpy());out=z['values'];v=np.c_[orig[:,:6],orig[:,6:8] if arm=='FULL_EVENT' else out[:,{'COALITION':slice(0,2),'ROLE_RANDOM':slice(4,6),'ROLE_MEAN':slice(2,4)}[arm]]].astype(np.float64)
  n=json.loads((HERE/p.DS/'cache/norms.json').read_text())[str(seed)][arm];self.v=torch.as_tensor(((v-n['mean'])/n['std']).astype(np.float32),device='cuda')

class Head(OLD_HEAD):
 def __init__(self,seed):
  super().__init__(seed);old=self.input
  with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
   torch.manual_seed(20261082+seed);self.input=nn.Linear(8,16)
  with torch.no_grad():self.input.weight[:,:6].copy_(old.weight);self.input.weight[:,6:].zero_();self.input.bias.copy_(old.bias)
  assert sum(t.numel() for t in self.parameters())==1201

def make(seed,arm):
 model,old,oldopt,data,tr,scope,a,stores,ev,audit,batch,ref=p.c.make(p.DS,seed,'NO_SOC');base=old.base;assert sum(t.numel() for t in old.head.parameters())==33
 pred=q.Wrapper(base,seed,arm,stores).cuda();pred.set_store(stores['train']);rates=[z['lr'] for z in oldopt.param_groups];opt=torch.optim.Adam([dict(params=model.parameters(),lr=rates[0]),dict(params=pred.parameters(),lr=rates[1])]);total=sum(t.numel() for obj in [model,pred] for t in obj.parameters());assert total==audit['total_parameters']-33+1201
 audit.update(arm=arm,total_parameters=total,new_parameters=1201,extra_over_RESP_SET=32,initial_actual_host_hash=p.c.statehash(model,base),initial_new_head_hash=p.c.statehash(pred.supplement),old_independent_l3_removed=True,gate_original_r_preserved=True,decoder_chunk=p.CHUNK,optimizer_batch=batch)
 return model,pred,opt,data,tr,scope,a,stores,ev,audit,batch,ref

def evaluate(ds,arm,model,pred,data,a,stores,store,ev,dest,ep):
 m=OLD_EVAL(ds,arm,model,pred,data,a,stores,store,ev,dest,ep)
 from sklearn.metrics import roc_curve
 with np.load(dest/('validation_epoch%d.npz'%ep)) as z:ps=z['positive'];ns=z['negative']
 assert ps.ndim==1 and ns.shape==(len(ps),20)
 y=np.r_[np.ones(len(ps)),np.zeros(ns.size)];score=np.r_[ps,ns.ravel()];fpr,tpr,_=roc_curve(y,score,drop_intermediate=False);alpha=.01;j=np.searchsorted(fpr,alpha,side='right');xx=np.r_[fpr[:j],alpha];yy=np.r_[tpr[:j],np.interp(alpha,fpr,tpr)];m['mean_tpr_fpr_le_001']=float(np.trapz(yy,xx)/alpha);m['recall_at_fpr_001']=float(np.max(tpr[fpr<=alpha]))
 low=np.minimum(np.diff(p.l.buddy().graph(a).indptr)[a['valid_pos'][:,0]],np.diff(p.l.buddy().graph(a).indptr)[a['valid_pos'][:,1]])<4
 extras={label:dict(n=int(mask.sum()),**p.l.citation_metrics(ps[mask],ns[mask])) for label,mask in [('degree_lt4',low),('degree_ge4',~low)] if mask.any()};p.write(dest/('subgroup_epoch%d.json'%ep),extras);return m

def main():
 ap=argparse.ArgumentParser();ap.add_argument('command',choices=['prepare','smoke','train']);ap.add_argument('--dataset',choices=DS,required=True);ap.add_argument('--arm',choices=ARMS,default=ARMS[0]);ap.add_argument('--seed',type=int,default=0);z=ap.parse_args();p.DS=z.dataset;p.HERE=HERE/z.dataset;p.HERE.mkdir(exist_ok=True);p.Cache=Cache;p.Wrapper=q.Wrapper;p.Head=Head;p.make=make;p.l.evaluate=evaluate
 if z.command=='prepare':prepare(z.dataset)
 else:p.train(z.seed,z.arm,z.command=='smoke')
if __name__=='__main__':main()
