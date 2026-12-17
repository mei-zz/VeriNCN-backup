"""Regenerate only missing, deterministic validation context and Cora schedules."""
import runner as r
import numpy as np
from pathlib import Path
p=r.p;j=p.l.joint();f=j.f
for ds in ['cora','pubmed']:
 dest=f.cache(ds,'valid')
 if not dest.exists():
  a=f.inputs('FINAL',ds);d=f.context_module();x,sums,degree,edgekeys,_=d.contexts({'x':a['x'],'train':np.sort(a['train'],axis=1)})
  with np.load(f.OLD/'data/FINAL'/ds/'valid_features.npz') as z:
   keys=z['keys'].copy();counts=np.column_stack((np.log1p(np.diff(z['offsets'])),np.log1p(z['support'])))
  raw=np.column_stack((d.features(keys,x,sums,degree,edgekeys),counts)).astype(np.float32)
  u,w=keys//len(x),keys%len(x);present=np.isin(keys,edgekeys);lo=np.minimum(degree[u]-present,degree[w]-present);hi=np.maximum(degree[u]-present,degree[w]-present)
  bins=np.column_stack((np.minimum(np.floor(np.log2(lo+1)),6),np.minimum(np.floor(np.log2(hi+1)),6),np.floor(raw[:,0]*4))).astype(np.int64)
  _,g=np.unique(bins,axis=0,return_inverse=True);order=np.argsort(g,kind='stable');bounds=np.r_[0,1+np.flatnonzero(np.diff(g[order])),len(order)];rng=np.random.RandomState(20261017+f.DS.index(ds)*10+1);donor=np.arange(len(keys))
  for l,h in zip(bounds[:-1],bounds[1:]):ix=order[l:h];donor[ix]=rng.permutation(ix)
  np.savez_compressed(dest,keys=keys,raw=raw,donor=donor);print('RESTORED_CONTEXT',ds,flush=True)
 for seed in range(3):
  dest=r.ROOT/'BUDGET20_20261017/schedules'/ds/('negatives_seed%d.npy'%seed)
  if not dest.exists():
   frozen=np.load(f.OLD/'data/FINAL'/ds/('negatives_seed%d.npy'%seed));rng=np.random.RandomState(20261017+1000*['cora','pubmed','citeseer'].index(ds)+seed);plan=np.empty((20,)+frozen.shape[1:],dtype=frozen.dtype);plan[:5]=frozen;pool=frozen.reshape(-1,2)
   for ep in range(5,20):plan[ep]=pool[rng.randint(0,len(pool),size=frozen.shape[1])]
   dest.parent.mkdir(parents=True,exist_ok=True);np.save(dest,plan);print('RESTORED_SCHEDULE',ds,seed,flush=True)
  a=f.inputs('FINAL',ds);ref=r.p.c.reference(ds,seed)
  for ep,neg in enumerate(p.l.schedule(ds,seed,a)):assert p.ah(neg)==ref['trace'][ep]['negative_hash'],(ds,seed,ep)
 print('ALL_100_NEGATIVE_HASHES_PASS',ds,flush=True)
