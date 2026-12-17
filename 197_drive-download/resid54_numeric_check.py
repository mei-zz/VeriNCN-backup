"""Dependency-light numerical checks of the actual ridge/permutation functions."""
import ast,json
from pathlib import Path
import numpy as np
H=Path(__file__).resolve().parent
tree=ast.parse((H/'runner.py').read_text(encoding='utf8'))
ns={'np':np,'ALPHA':1e-3}
exec(compile(ast.Module(body=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in ['moments','solve','predict','permutation']],type_ignores=[]),'ridge-check','exec'),ns)
rng=np.random.default_rng(54);z=rng.normal(size=(200,6));y=rng.normal(size=(200,2));w=rng.integers(1,10,size=200).astype(float)
coef=ns['solve'](ns['moments'](z,y,w));mu=np.average(z,weights=w,axis=0);sd=np.sqrt(np.average((z-mu)**2,weights=w,axis=0));x=np.c_[np.ones(len(z)),(z-mu)/sd]
beta=np.linalg.solve(x.T@(x*w[:,None])/w.sum()+np.diag([0]+[.001]*6),x.T@(y*w[:,None])/w.sum())
error=float(np.abs(ns['predict'](z,coef)-x@beta).max());assert error<1e-10
# Summed fold moments must reproduce pooled moments exactly enough for the solver.
fold=np.arange(len(z))%5;ms=[ns['moments'](z[fold==f],y[fold==f],w[fold==f]) for f in range(5)]
summed=tuple(sum(m[k] for m in ms) for k in range(3));momenterror=float(np.abs(ns['solve'](summed)-coef).max());assert momenterror<1e-10
off=np.array([0,12,24]);du=np.array([6,6]);common=np.tile([False,False,False,True,True,True],4);r=np.c_[np.arange(24),-np.arange(24)].astype(float)
out=ns['permutation'](r,off,du,common,0)
assert np.array_equal(out[:,0],-out[:,1])
for start in [0,6,12,18]:
 for role in [False,True]:
  ix=np.flatnonzero(common[start:start+6]==role)+start
  assert sorted(out[ix,0])==sorted(r[ix,0])
assert np.mean(np.any(r!=out,axis=1))>.01
report=dict(state='PASS',ridge_direct_max_error=error,fold_moment_max_error=momenterror,permutation_changed_fraction=float(np.mean(np.any(r!=out,axis=1))),test_opened=False)
(H/'NUMERIC_CHECK.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
