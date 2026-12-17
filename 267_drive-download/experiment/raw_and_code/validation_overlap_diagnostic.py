"""Saved-score sensitivity to known validation-positive collisions; never alters the primary population."""
from pathlib import Path
import sys,json
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;OUT=ROOT/'result'/HERE.name
sys.path.insert(0,str(ROOT/'PAPER_BUDDY_BASELINE_20261018'))
from remote import connect,remote_python
c=connect()
try:
    data=remote_python(c,"""import pathlib,json,numpy as np,importlib.util,sys
r=pathlib.Path('/home/ubuntu/DCDLP-main');result={}
def key(a,n):return np.minimum(a[...,0],a[...,1])*n+np.maximum(a[...,0],a[...,1])
for ds in ('cora','pubmed','citeseer'):
 with np.load(r/'PAPER_THREE_INNOVATIONS_FINAL_20261017/common_inputs'/(ds+'.npz')) as z:
  n=len(z['x']);pp=z['valid_pos'].copy();ng=z['valid_neg'].copy()
 pk=key(pp,n);nk=key(ng,n);bad=np.isin(nk,pk);where=np.argwhere(bad);examples=[]
 for q,j in where:
  examples.append(dict(query_row=int(q),negative_column=int(j),negative_pair=ng[q,j].tolist(),current_query_positive=pp[q].tolist(),matching_positive_rows=np.flatnonzero(pk==nk[q,j]).tolist(),own_query_collision=bool(nk[q,j]==pk[q])))
 arms={}
 for arm in ('D_CONTEXT','COUNT_CONTEXT','FIXED_CONTEXT','D_COS'):
  values=[]
  for seed in range(10):
   folder=r/'BUDGET20_20261017/training'/ds/('seed_'+str(seed))/arm
   with np.load(folder/'validation_scores_epoch20.npz') as z:ps=z['positive'];ns=z['negative']
   contribution=.5*((ns>=ps[:,None])+(ns>ps[:,None]).astype(np.float64))
   rank=1+contribution.sum(1);rank_sensitivity=1+np.where(bad,0,contribution).sum(1)
   original=float(np.mean(1/rank));sensitivity=float(np.mean(1/rank_sensitivity))
   saved=json.loads((folder/'result.json').read_text())['validation']['mrr'];assert abs(original-saved)<1e-12
   values.append(dict(seed=seed,original_mrr=original,diagnostic_mrr=sensitivity,change=sensitivity-original))
  arms[arm]=dict(records=values,mean_change=float(np.mean([v['change'] for v in values])))
 delta={}
 for arm in ('COUNT_CONTEXT','FIXED_CONTEXT','D_COS'):
  full=arms['D_CONTEXT']['records'];other=arms[arm]['records'];delta[arm]=dict(original=float(np.mean([a['original_mrr']-b['original_mrr'] for a,b in zip(full,other)])),diagnostic=float(np.mean([a['diagnostic_mrr']-b['diagnostic_mrr'] for a,b in zip(full,other)])))
 result[ds]=dict(known_collision_count=int(bad.sum()),affected_queries=int(np.any(bad,axis=1).sum()),examples=examples,arms=arms,full_minus_control=delta,primary_scores_changed=False)
print(json.dumps(dict(datasets=result,role='posthoc validation-only sensitivity removing only known validation-positive negative entries',test_arrays_opened=False,new_model_evaluation=False)))
""")
    (OUT/'VALIDATION_COLLISION_SENSITIVITY.json').write_text(json.dumps(data,indent=2),encoding='utf8')
    print(json.dumps({ds:dict(count=v['known_collision_count'],examples=v['examples'],full_minus_control=v['full_minus_control']) for ds,v in data['datasets'].items()}))
finally:c.close()
