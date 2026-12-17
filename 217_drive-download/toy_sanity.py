import runner as r
import numpy as np
from scipy.sparse import csr_matrix
p=r.p
def case(eps,target=False):
 x=np.zeros((7,7));x[0,0]=1;x[1,1]=1;x[6,6]=1
 ab=np.array([[.6,.1],[.6,.1],[.1,.6],[.1,.6]])
 H=np.array([[0,1,-1,0],[1,0,0,-1],[-1,0,0,1],[0,-1,1,0]],dtype=float)
 gram=np.diag(1-(ab*ab).sum(1))+eps*H;L=np.linalg.cholesky(gram);x[2:6,:2]=ab;x[2:6,2:6]=L
 edges=[(0,i) for i in range(2,6)]+[(1,6)]+([(0,1)] if target else [])
 a=np.array(edges+[(v,u) for u,v in edges]);g=csr_matrix((np.ones(len(a)),(a[:,0],a[:,1])),shape=(7,7));g.sort_indices();keys=np.array([1],dtype=np.int64)
 old=p.f.build(g,x,keys);new,proper=r.role_ops.build(g.indptr,g.indices,x,keys,old['offset'],old['du'],old['values'],g.dot(x),7)
 # Independently enumerate each true group on the target-masked vectors.
 for side,(i,other,ids,st) in enumerate([(0,1,list(range(2,6)),0),(1,0,[6],4)]):
  S=x[ids].sum(0)
  def response(y):
   norm=np.linalg.norm(y)
   return .5*np.array([x[other].dot(y),x[i].dot(y)])/norm if norm>1e-10 else np.zeros(2)
  single=np.array([response(S)-response(S-x[w]) for w in ids]);groups=2*(single[:,0]>0)+(single[:,1]>0)
  for group in range(4):
   mask=groups==group;count=int(mask.sum())
   if not count:continue
   expected=response(S)-response(x[np.array(ids)[~mask]].sum(0))-single[mask].sum(0) if 2<=count<len(ids) else np.zeros(2)
   assert np.allclose(new[st+np.flatnonzero(mask),:2],expected,atol=2e-6)
 return old['values'],new
a,b=case(0.);c,d=case(.1);e,f=case(.1,True)
assert np.allclose(a,c,atol=1e-6),'COUNTEREXAMPLE_OLD_TOKENS_DIFFER'
assert np.max(np.abs(b[:,:2]-d[:,:2]))>1e-4,'COUNTEREXAMPLE_NO_NEW_INFORMATION'
assert np.allclose(c,e,atol=1e-6) and np.allclose(d,f,atol=1e-6),'TARGET_MASK_FAILURE'
r.p.write(r.HERE/'TOY_SANITY.json',dict(state='PASS',independent_coalition_enumeration=True,target_edge_deletion=True,old_token_max_difference=float(np.abs(a-c).max()),new_interaction_max_difference=float(np.abs(b[:,:2]-d[:,:2]).max()),limitation='distinguishes L3 token representation, not a theorem that the full host cannot recover it',test_opened=False))
print('TOY_AND_REALIZABLE_TOKEN_COUNTEREXAMPLE_PASS')
