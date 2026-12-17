"""Rebuild only missing deterministic CiteSeer train/validation support files."""
import citation as c
import numpy as np
from pathlib import Path
p=c.p;f=p.l.joint().f;ds='citeseer';root=c.ROOT
if not all(f.cache(ds,s).exists() for s in ['train','valid']):
 f.prepare_context(ds,test=False)
for seed in range(3):
 dest=root/'BUDGET20_20261017/schedules'/ds/('negatives_seed%d.npy'%seed)
 if not dest.exists():
  original=np.load(f.OLD/'data/FINAL'/ds/('negatives_seed%d.npy'%seed));rng=np.random.RandomState(20261017+2000+seed);plan=np.empty((20,)+original.shape[1:],dtype=original.dtype);plan[:5]=original;pool=original.reshape(-1,2)
  for epoch in range(5,20):plan[epoch]=pool[rng.randint(0,len(pool),size=original.shape[1])]
  dest.parent.mkdir(parents=True,exist_ok=True);np.save(dest,plan)
 a=f.inputs('FINAL',ds);ref=p.c.reference(ds,seed)
 for epoch,neg in enumerate(p.l.schedule(ds,seed,a)):assert p.ah(neg)==ref['trace'][epoch]['negative_hash'],('RESTORED_SCHEDULE_MISMATCH',seed,epoch)
print('CITESEER_RESTORED_ALL_100_NEGATIVE_HASHES_PASS',flush=True)
