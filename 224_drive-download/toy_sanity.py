import runner as r
import numpy as np
from scipy.sparse import csr_matrix
def graph(size,eps,target=False,swap=False):
 n=2+2*size+1;dim=n;x=np.zeros((n,dim));x[0,0]=1;x[1,1]=1;x[-1,-1]=1;ab=np.array([[.6,.1]]*size+[[.1,.6]]*size);H=np.zeros((2*size,2*size))
 if size>=3:
  for i,j,z in [(0,1,1),(0,2,-1),(1,size,-1),(2,size,1)]:H[i,j]=H[j,i]=z
 residual=np.diag(1-(ab*ab).sum(1))+eps*H;x[2:-1,:2]=ab;x[2:-1,2:-1]=np.linalg.cholesky(residual)
 edges=[(0,i) for i in range(2,n-1)]+[(1,n-1)]+([(0,1)] if target else []);e=np.array(edges+[(v,u) for u,v in edges]);g=csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n));g.sort_indices();keys=np.array([n if swap else 1],np.int64);old=r.p.f.build(g,x,keys);out,info=r.member_ops.build(g.indptr,g.indices,x,keys,old['offset'],old['du'],old['values'],g.dot(x),n)
 # Independent direct vector deletion/add-back, including exact fallback semantics.
 order=[(1,0),(0,1)] if swap else [(0,1),(1,0)];at=0
 for i,j in order:
  ids=g.indices[g.indptr[i]:g.indptr[i+1]];ids=ids[ids!=j];S=x[ids].sum(0)
  def F(v):
   norm=np.linalg.norm(v)
   return .5*np.array([x[j].dot(v),x[i].dot(v)])/norm if norm>1e-10 else np.zeros(2)
  d=np.array([F(S)-F(S-x[w]) for w in ids]);group=2*(d[:,0]>0)+(d[:,1]>0)
  for label in range(4):
   mask=group==label;c=int(mask.sum())
   if not c:continue
   pos=at+np.flatnonzero(mask)
   if not (2<=c<len(ids)):assert np.all(out[pos]==0);continue
   R=x[ids[~mask]].sum(0);J=F(S)-F(R)-d[mask].sum(0)
   expected=np.array([F(R+x[w])-F(R)-dd for w,dd in zip(ids[mask],d[mask])]) if c>=3 else np.tile(J,(c,1))
   assert np.allclose(out[pos,:2],expected,atol=2e-6)
   assert np.allclose(np.sort(out[pos,:2],axis=0),np.sort(out[pos,2:4],axis=0),atol=1e-8)
   if c==2:assert np.allclose(out[pos],np.tile(J,4),atol=2e-6)
   else:
    assert np.allclose(out[pos,4],np.log1p(c));assert np.allclose(out[pos,5],c/len(ids));norm=np.linalg.norm(R)
    assert np.allclose(out[pos,6:8],2*F(R),atol=2e-6)
  at+=len(ids)
 return old,out
a,b=graph(3,.1);c,d=graph(3,.1,True);e,f=graph(3,.1,False,True)
assert np.allclose(a['values'],c['values'],atol=1e-6) and np.allclose(b,d,atol=1e-6)
cut=int(e['du'][0]);assert np.allclose(b,np.r_[f[cut:],f[:cut]],atol=1e-6)
graph(2,0.)
r.p.write(r.HERE/'TOY_SANITY.json',dict(state='PASS',independent_vector_formula=True,role2_exact_J_fallback=True,singleton_and_full_zero=True,target_edge_masking=True,endpoint_swap=True,permutation_preserves_two_channel_multiset=True,control_dimensions_and_fallback=True,test_opened=False))
print('MEMBER_CONDITIONAL_TOY_PASS')
