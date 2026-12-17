"""Stage55 CiteSeer coverage of frozen46 coalition formula; validation only."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ.setdefault(k,'3')
os.environ.setdefault('NUMBA_NUM_THREADS','4');os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import argparse,importlib.util,json,sys,time
from pathlib import Path
import numpy as np
import torch
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT/'L3_RESPONSE_ROLE_COALITION100_20261022'))
sp=importlib.util.spec_from_file_location('coverage55_role46',ROOT/'L3_RESPONSE_ROLE_COALITION100_20261022/runner.py');r=importlib.util.module_from_spec(sp);sys.modules[sp.name]=r;sp.loader.exec_module(r)
p=r.p;q=r.q;ARMS=('COALITION','ROLE_RANDOM','FULL_EVENT');DS='citeseer';BASE=HERE/DS/'base_events'

def prepare():
 # Stage45 builder is unchanged; relocate ALL of its writes to stage55.
 q.HERE=BASE;q.prepare(DS)
 dest=HERE/DS/'cache';dest.mkdir(parents=True,exist_ok=True)
 if (dest/'READY.json').exists():return
 a=p.l.joint().f.inputs('FINAL',DS);g=p.l.buddy().graph(a);x=a['x'].astype(np.float64);x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12);sums=g.dot(x);norms={str(s):{} for s in range(3)};stats={};start=time.perf_counter()
 for split in ('train','valid'):
  with np.load(BASE/DS/'cache'/(split+'.npz')) as z:keys=z['keys'].copy();off=z['offset'].copy();du=z['du'].copy();values=z['values'].copy()
  out,proper=r.role_ops.build(g.indptr,g.indices,x,keys,off,du,values,sums,len(x));assert np.isfinite(out).all()
  np.savez_compressed(dest/(split+'.npz'),values=out,proper=proper,keys=keys)
  changed=np.r_[0,np.cumsum(np.max(np.abs(out[:,:2]),axis=1)>1e-7)];random_changed=np.r_[0,np.cumsum(np.max(np.abs(out[:,:2]-out[:,4:6]),axis=1)>1e-7)]
  stats[split]=dict(candidates=len(keys),events=len(values),proper_coalition_fraction=float((proper>0).mean()),candidate_nonzero_interaction_fraction=float(((changed[off[1:]]-changed[off[:-1]])>0).mean()),random_control_changed_candidate_fraction=float(((random_changed[off[1:]]-random_changed[off[:-1]])>0).mean()),interaction_std=out[:,:2].std(0).tolist(),keys_hash=p.ah(keys),values_hash=p.ah(out))
  if split=='train':
   assert stats[split]['candidate_nonzero_interaction_fraction']>.01,'INSUFFICIENT_TRAIN_FEATURE_COVERAGE'
   with np.load(p.l.joint().lm.DATA/DS/'train_features.npz') as z:freq=z['frequency'][:,:3]
   base_norm=json.loads((BASE/DS/'cache/norms.json').read_text())
   for seed in range(3):
    w=np.repeat(freq[:,seed].astype(np.float64),np.diff(off));total=w.sum()
    for arm in ARMS:
     v=(values[:,6:8] if arm=='FULL_EVENT' else out[:,{'COALITION':slice(0,2),'ROLE_RANDOM':slice(4,6)}[arm]]).astype(np.float64)
     mu=(v*w[:,None]).sum(0)/total;sd=np.sqrt(np.maximum((v*v*w[:,None]).sum(0)/total-mu*mu,0)).clip(min=1e-8)
     norms[str(seed)][arm]=dict(mean=base_norm[str(seed)]['RESP_SET']['mean']+mu.tolist(),std=base_norm[str(seed)]['RESP_SET']['std']+sd.tolist())
 p.write(dest/'norms.json',norms);p.write(dest/'READY.json',dict(state='PASS',seconds=time.perf_counter()-start,statistics=stats,definition='unchanged46 proper response-sign quadrant coalition, signed q/b nonadditivity; target edge removed first',labels_used=False,test_opened=False,base_event_cache=str(BASE/DS/'cache')))

class Cache(q.Cache):
 def __init__(self,split,seed,arm,store):
  with np.load(BASE/DS/'cache'/(split+'.npz')) as z:
   assert np.array_equal(z['keys'],store.keys.cpu().numpy());self.off=torch.as_tensor(z['offset'],device='cuda');self.du=torch.as_tensor(z['du'].astype(np.int64),device='cuda');orig=z['values'].copy();self.common=torch.as_tensor(orig[:,4]>0,device='cuda')
  with np.load(HERE/DS/'cache'/(split+'.npz')) as z:
   assert np.array_equal(z['keys'],store.keys.cpu().numpy());out=z['values'];v=np.c_[orig[:,:6],orig[:,6:8] if arm=='FULL_EVENT' else out[:,{'COALITION':slice(0,2),'ROLE_RANDOM':slice(4,6)}[arm]]].astype(np.float64)
  n=json.loads((HERE/DS/'cache/norms.json').read_text())[str(seed)][arm];self.v=torch.as_tensor(((v-n['mean'])/n['std']).astype(np.float32),device='cuda')

def make(seed,arm):
 result=r.make(seed,arm);result[9].update(frozen_method='stage46 COALITION/J; no formula/head/init/schedule changes',software=dict(torch=torch.__version__,cuda=torch.version.cuda,python=sys.version.split()[0]),historical_comparator_software='torch2.8 versus new server4 torch2.5; report software difference; all three new arms share software stack',historical_references=['L3_RESPONSE_GRAPH100_20261021/results/{RESP_SET,M0}','L3_RAW_SET_CONTROL100_20261021/results/RAW_SET','SOC_EXTERNAL_LONG100_20261020/results/citeseer/{NCNC,BUDDY}'])
 return result

def main():
 ap=argparse.ArgumentParser();ap.add_argument('command',choices=['prepare','smoke','train']);ap.add_argument('--dataset',choices=[DS],default=DS);ap.add_argument('--arm',choices=ARMS,default=ARMS[0]);ap.add_argument('--seed',type=int,choices=range(3),default=0);z=ap.parse_args()
 p.DS=DS;p.HERE=HERE/DS;p.HERE.mkdir(parents=True,exist_ok=True);p.Cache=Cache;p.Wrapper=q.Wrapper;p.Head=r.Head;p.make=make;p.l.evaluate=r.evaluate
 if z.command=='prepare':prepare()
 else:p.train(z.seed,z.arm,z.command=='smoke')
if __name__=='__main__':main()
