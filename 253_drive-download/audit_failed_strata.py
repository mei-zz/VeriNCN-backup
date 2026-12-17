"""Count full eligible strata only; never resample, rescue gates, or train."""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ.setdefault(k,'1')
import sys,json,time
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;P=HERE.parent/'PAPER_OGBL_COLLAB_20261019';sys.path.insert(0,str(HERE));from null_reference import NullReference,sim_bin
x=np.load(P/'cache/x.npy').astype(np.float64);x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12);n=len(x);ptr=np.load(P/'cache/ptr.npy');ix=np.load(P/'cache/ix.npy');ref=NullReference(x,ptr,ix);check=json.loads((HERE/'reports/FEATURE_PRECHECK.json').read_text());rows=[];start=time.perf_counter()
for example in check['unmatched_examples'][:20]:
 u,v=divmod(example['key'],n)
 for anchor,other,reasons in [(u,v,example['u_reason']),(v,u,example['v_reason'])]:
  if not reasons:continue
  for reason in reasons[:2]:
   db=reason['degree_bin'];sb=reason['similarity_bin'];neighbors=ix[ptr[anchor]:ptr[anchor+1]];pool=ref.pools[db];pool=pool[~np.isin(pool,np.r_[neighbors,anchor,other])];count=0
   for j in range(0,len(pool),8192):count+=int(np.count_nonzero(sim_bin(np.einsum('ij,j->i',x[pool[j:j+8192]],x[anchor]))==sb))
   rows.append(dict(anchor=int(anchor),counterpart=int(other),degree_bin=db,similarity_bin=sb,required=reason['required'],proposal_size=reason['proposal_size'],proposal_eligible=reason['eligible_proposed'],full_degree_eligible_pool=len(pool),full_joint_eligible_count=count,full_pool_has_enough=count>=reason['required']))
out=dict(state='COMPLETE',purpose='read-only failure cause audit; original finite-bank features and NO_GO unchanged',examined_strata=len(rows),enough_in_full_pool=sum(r['full_pool_has_enough'] for r in rows),insufficient_even_in_full_pool=sum(not r['full_pool_has_enough'] for r in rows),sampling='first20 predeclared stored failure examples,at most2strata per endpoint; not a representative population estimate',rows=rows,seconds=time.perf_counter()-start,test_opened=False,neural_training_started=False)
(HERE/'reports/FAILED_STRATA_FULL_POOL_AUDIT.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items() if k!='rows'}))
