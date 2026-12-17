"""Descriptive post-hoc subgroups of existing validation scores only."""
import sys,json,csv,statistics
from pathlib import Path
import numpy as np
sys.path.insert(0,'E:/Z');import loo37_complete_analysis as a
r=a.A;ds='cora';name='ROLE_COALITION'
with np.load(r/'reports/VALID_PAIR_INDEX_cora.npz') as z:n=int(z['n']);pp=z['positive'];nn=z['negative']
with np.load(r/'cache/cora/valid.npz') as z:keys=z['keys']
with np.load(r/'cache/cora/valid_ROLE_COALITION.npz') as z:val=z['values']
def nonzero(p):
 k=np.minimum(p[...,0],p[...,1])*n+np.maximum(p[...,0],p[...,1]);ix=np.searchsorted(keys,k);assert np.array_equal(keys[ix],k);return np.abs(val[ix]).max(-1)>1e-8
mask=nonzero(pp);negmask=nonzero(nn);rows=[]
for arm in [name,'LOO_INFLUENCE','LOO_DUP','RESPONSE_GENERIC','ROLE_RANDOM','NO_SOC','CAPACITY']:
 root=(r/'results') if arm not in ['LOO_INFLUENCE','NO_SOC','CAPACITY'] else (r.parent/'36_L3_TEN_CANDIDATES100_20261021/results') if arm=='LOO_INFLUENCE' else (r.parent/'36_L3_TEN_CANDIDATES100_20261021/reference_scores100')
 for seed in range(3):
  with np.load(root/ds/arm/('seed%d'%seed)/'validation_epoch100.npz') as z:ps=z['positive'].astype(np.float64);ns=z['negative'].astype(np.float64)
  for label,m in [('positive_has_role_feature',mask),('positive_no_role_feature',~mask)]:
   metric=a.metric(ps[m],ns[m]);rows.append(dict(dataset=ds,arm=arm,seed=seed,subgroup=label,positive_count=int(m.sum()),positive_ce=float(np.logaddexp(0,-ps[m]).mean()),negative_ce=float(np.logaddexp(0,ns[m]).mean()),**metric))
summary=[]
for label in ['positive_has_role_feature','positive_no_role_feature']:
 for arm in [name,'LOO_INFLUENCE','LOO_DUP','RESPONSE_GENERIC','ROLE_RANDOM','NO_SOC','CAPACITY']:
  z=[x for x in rows if x['arm']==arm and x['subgroup']==label];summary.append(dict(arm=arm,subgroup=label,positive_count=z[0]['positive_count'],**{m:statistics.mean(x[m] for x in z) for m in a.M+['positive_ce','negative_ce']}))
report=dict(positive_nonzero=int(mask.sum()),positive_total=len(mask),positive_fraction=float(mask.mean()),negative_nonzero=int(negmask.sum()),negative_total=negmask.size,negative_fraction=float(negmask.mean()),summary=summary,post_hoc=True,new_labels_for_feature_design=False,interpretation='Positive-query subgroups defined using frozen raw feature availability. Each query retains all its20 negatives. AP recomputed within subgroup cannot be additively decomposed into overall AP. Joint host updates preclude causal attribution to subgroup alone.',test_opened=False)
a.write(a.D/'ROLE_POSTHOC_SUBGROUPS.json',report);a.csvout('ROLE_POSTHOC_SUBGROUPS_PER_SEED.csv',rows)
print(json.dumps(report,ensure_ascii=False))
