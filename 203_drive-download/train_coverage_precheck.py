"""CPU-only train feature feasibility. No label-based design, fitting or test.

The reused inputs loader also returns existing validation candidate arrays;
these are not used by this train-only computation or its sample selection.
"""
import os
os.environ.setdefault('NUMBA_NUM_THREADS','8')
os.environ.setdefault('OMP_NUM_THREADS','3')
import sys,json,time,importlib.util
from pathlib import Path
import numpy as np
from numba import njit,prange
ROOT=Path('/home/ubuntu/DCDLP-main');OUT=ROOT/'L3_NEXT_RESEARCH_DISCUSSION_20261022';OUT.mkdir(exist_ok=True)
@njit(parallel=True,cache=True)
def counts(off,du,values):
 out=np.zeros((len(du),5),np.int32)
 for row in prange(len(du)):
  for side in range(2):
   start=off[row]+(0 if side==0 else du[row]);end=off[row]+du[row] if side==0 else off[row+1];count=end-start;c=np.zeros(4,np.int32)
   for k in range(start,end):c[2*int(values[k,0]>0)+int(values[k,1]>0)]+=1
   nonempty=0
   for a in range(4):
    if c[a]>0:nonempty+=1
    if 3<=c[a]<count:out[row,0]+=1;out[row,1]+=c[a]
    if c[a]==2 and count>2:out[row,4]+=c[a]
   if nonempty>=3:out[row,2]+=1
   out[row,3]+=count
 return out

spec=importlib.util.spec_from_file_location('coverage47_parent',ROOT/'L3_RESP_SET_CORA_PUBMED100_20261022/runner.py');q=importlib.util.module_from_spec(spec);sys.modules[spec.name]=q;spec.loader.exec_module(q)
report={}
for ds in ['cora','pubmed']:
 started=time.perf_counter()
 with np.load(ROOT/'L3_RESP_SET_CORA_PUBMED100_20261022'/ds/'cache/train.npz') as z:off=z['offset'];du=z['du'];values=z['values'];keys=z['keys']
 with np.load(q.p.l.joint().lm.DATA/ds/'train_features.npz') as z:assert np.array_equal(keys,z['keys']);freq=z['frequency'][:,:3].astype(np.float64)
 c=counts(off,du,values);active=freq.sum(1)>0
 def stat(w):
  return dict(candidate_proper_role_ge3_fraction=float(np.dot(w,c[:,0]>0)/w.sum()),event_proper_role_ge3_fraction=float(np.dot(w,c[:,1])/max(np.dot(w,c[:,3]),1)),candidate_three_nonempty_roles_fraction=float(np.dot(w,c[:,2]>0)/w.sum()),event_role2_degenerate_fraction=float(np.dot(w,c[:,4])/max(np.dot(w,c[:,3]),1)))
 data=dict(all_cached_train_candidates=stat(np.ones(len(keys))),seed_occurrence_weighted={str(s):stat(freq[:,s]) for s in range(3)},cached_candidate_count=len(keys),active_in_three_seeds=int(active.sum()))
 # Label-free evenly spaced sample among active candidates with possible new information.
 elig=np.flatnonzero(active&(c[:,0]>0));sample=elig[np.linspace(0,len(elig)-1,min(512,len(elig))).astype(int)] if len(elig) else np.array([],dtype=int)
 a=q.p.l.joint().f.inputs('FINAL',ds);g=q.p.l.buddy().graph(a);x=a['x'].astype(np.float64);x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12);sums=g.dot(x);variation=[];checks=[]
 for row in sample:
  u=int(keys[row]//len(x));v=int(keys[row]%len(x))
  for side,(i,j) in enumerate([(u,v),(v,u)]):
   ids=g.indices[g.indptr[i]:g.indptr[i+1]];ids=ids[ids!=j];st=int(off[row]+(du[row] if side else 0));vv=values[st:st+len(ids),:2].astype(np.float64);role=2*(vv[:,0]>0)+(vv[:,1]>0);S=x[ids].sum(0)
   def F(z):
    n=np.linalg.norm(z)
    return .5*np.array([np.dot(x[j],z),np.dot(x[i],z)])/n if n>1e-10 else np.zeros(2)
   for lab in range(4):
    mask=role==lab;size=int(mask.sum())
    if not (2<=size<len(ids)):continue
    R=x[ids[~mask]].sum(0);J=F(S)-F(R)-vv[mask].sum(0);K=np.array([F(R+x[w])-F(R)-d for w,d in zip(ids[mask],vv[mask])])
    if size==2:checks.append(float(np.max(np.abs(K-J))))
    else:variation.append(dict(size=size,k_within_group_range=float(np.ptp(K,axis=0).max()),k_minus_j_max=float(np.abs(K-J).max())))
 data['sample']=dict(candidate_count=len(sample),proper_role_ge3_groups=len(variation),fraction_groups_with_nonconstant_k=float(np.mean([v['k_within_group_range']>1e-6 for v in variation])) if variation else None,k_range_quantiles=np.quantile([v['k_within_group_range'] for v in variation],[0,.5,.9,1]).tolist() if variation else [],role2_k_equals_j_max_error=max(checks) if checks else None)
 data['seconds']=time.perf_counter()-started;report[ds]=data
 (OUT/'TRAIN_FEASIBILITY.json').write_text(json.dumps(dict(state='COMPLETE' if len(report)==2 else 'PARTIAL',datasets=report,training_started=False,validation_labels_used=False,test_opened=False),indent=2));print(ds,json.dumps(data),flush=True)
