import json
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
import runner as r
import feature_ops as f
def unit(x):
 n=np.linalg.norm(x);return x/n if n>1e-10 else x*0
def reference(g,x,u,v):
 Nu=set(g.getrow(u).indices)-{v};Nv=set(g.getrow(v).indices)-{u};mu=unit(x[list(Nu)].sum(0)) if Nu else x[u]*0;mv=unit(x[list(Nv)].sum(0)) if Nv else x[v]*0;four=np.array([x[u]@mv,x[v]@mu,x[u]@mu,x[v]@mv]);rawr=.5*(four[0]+four[1]-four[2]-four[3]);e=-.5*(x[u]-x[v])*(mu-mv);P=np.maximum(e,0).sum();N=np.maximum(-e,0).sum();direction=unit(x[u]-x[v]);tu=x[sorted(Nu)]@direction;tv=x[sorted(Nv)]@direction
 fu=np.sign(x[sorted(Nu)]@(x[v]-x[u])).mean() if Nu else 0.;fv=np.sign(x[sorted(Nv)]@(x[u]-x[v])).mean() if Nv else 0.
 if Nu and Nv:
  delta=tu[:,None]-tv;AA=np.where(np.abs(delta)<=1e-12,0.,np.sign(delta)).mean();E=2*np.abs(delta).mean()-np.abs(tu[:,None]-tu).mean()-np.abs(tv[:,None]-tv).mean()
 else:AA=0.;E=0.
 rs=[rawr]
 for w in Nu:
  ids=Nu-{w};m=unit(x[list(ids)].sum(0)) if ids else mu*0;rs.append(.5*(x[u]@mv+x[v]@m-x[u]@m-x[v]@mv))
 for w in Nv:
  ids=Nv-{w};m=unit(x[list(ids)].sum(0)) if ids else mv*0;rs.append(.5*(x[u]@m+x[v]@mu-x[u]@mu-x[v]@m))
 def ego(ids):
  ids=sorted(ids)
  if not ids:return 0.
  z=x[ids]@direction;z-=z.mean();num=den=0.
  for i,a in enumerate(ids):
   for j,b in enumerate(ids):
    if g[a,b]:num+=z[i]*z[j];den+=z[i]**2
  return num/den if den>1e-16 else 0.
 eu=ego(Nu);ev=ego(Nv);paths=[(a,b) for a in Nu for b in Nv if a!=b and g[a,b]]
 if paths:
  sa=np.array([x[a]@direction for a,b in paths]);sb=np.array([x[b]@direction for a,b in paths]);J=(sa*sb).mean()-sa.mean()*sb.mean();den=sa.var()*sb.var();bridge=np.array([J,J/np.sqrt(den) if den>1e-18 else 0.])
 else:bridge=np.zeros(2)
 return np.array([P,N,.5*(fu+fv),abs(fu-fv),AA,max(E,0)]),np.array([rawr-min(rs),max(rs)-rawr]),np.array([.5*(eu+ev),abs(eu-ev)]),bridge
def main():
 rng=np.random.RandomState(20261046);checks=0
 for trial in range(3):
  n=8;g=rng.rand(n,n)<.4;g=np.triu(g,1);g=csr_matrix(g+g.T);x=rng.normal(size=(n,7));x/=np.linalg.norm(x,axis=1,keepdims=True);x[0]=0.;pairs=np.array([(u,v) for u in range(n) for v in range(u+1,n)],dtype=np.int64);args,nodes=r.node_data(g,x);actual=f.compute(*args,pairs)
  assert np.array_equal(actual,f.compute(*args,pairs[:,::-1].copy()))
  for k,(u,v) in enumerate(pairs):
   first,loo,ego,bridge=reference(g,x,u,v);assert np.allclose(actual[k,:6],first,atol=3e-6),(k,actual[k,:6],first);assert np.allclose(actual[k,16:18],loo,atol=3e-6);assert np.allclose(actual[k,18:20],ego,atol=3e-6);assert np.allclose(actual[k,12:14],bridge,atol=3e-6)
   mask=g.tolil();mask[u,v]=0;mask[v,u]=0;mask=mask.tocsr();args2,_=r.node_data(mask,x);deleted=f.compute(*args2,pairs[k:k+1]);assert np.allclose(actual[k],deleted[0],atol=3e-5,rtol=1e-5),(k,actual[k],deleted[0]);checks+=1
 Path(r.HERE/'reports/TOY_SANITY.json').write_text(json.dumps(dict(state='PASS',candidate_pairs=checks,zero_attributes=True,exact_target_delete_all_features=True,brute_rank_energy_signed_loo_ego_bridge=True,swap=True,test_opened=False),indent=2));print('TEN_TOY_SANITY_PASS',checks,flush=True)
if __name__=='__main__':main()
