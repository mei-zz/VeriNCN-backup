"""CPU algebraic attributed-graph example. No fitting or empirical labels."""
from pathlib import Path
import json
import numpy as np
OUT=Path(__file__).resolve().parent
def make(eps):
 ab=np.array([[.6,.1]]*3+[[.1,.6]]*3)
 H=np.zeros((6,6))
 for i,j,z in [(0,1,1),(0,2,-1),(1,3,-1),(2,3,1)]:H[i,j]=H[j,i]=z
 gram=np.diag(1-(ab*ab).sum(1))+eps*H
 assert np.linalg.eigvalsh(gram).min()>0
 x=np.c_[ab,np.linalg.cholesky(gram)];S=x.sum(0)
 def F(v):
  n=np.linalg.norm(v)
  return .5*v[:2][::-1]/n if n>1e-10 else np.zeros(2)
 single=np.array([F(S)-F(S-w) for w in x]);roles=2*(single[:,0]>0)+(single[:,1]>0)
 J=np.zeros((6,2));K=np.zeros_like(J)
 for c in range(4):
  m=roles==c
  if not m.any():continue
  R=x[~m].sum(0);J[m]=F(S)-F(R)-single[m].sum(0)
  for i in np.flatnonzero(m):K[i]=F(R+x[i])-F(R)-single[i]
 # Same six-neighbor endpoint graph in both examples, all witness degree1,
 # no common witnesses; a separate opposite endpoint context remains fixed.
 old=np.c_[single,np.repeat(np.log1p(6),6),np.repeat(np.log1p(1),6),np.zeros(6),np.repeat(np.linalg.norm(S)/6,6),ab[:,::-1]]
 return old,J,K,roles,gram
a,j,k,role,g=make(0);b,j2,k2,role2,g2=make(.1)
assert np.max(np.abs(a-b))<1e-12
assert np.array_equal(role,role2)
assert np.max(np.abs(j-j2))<1e-12
assert np.max(np.abs(k-k2))>1e-4
assert np.ptp(k2[role==1],axis=0).max()>1e-4
record=dict(state='PASS',scope='attributed graph endpoint star, candidate target absent,6 distinct witnesses; other endpoint context fixed',gram_min_eigenvalues=[float(np.linalg.eigvalsh(g).min()),float(np.linalg.eigvalsh(g2).min())],old8D_tokens_max_difference=float(np.abs(a-b).max()),old_group_J_max_difference=float(np.abs(j-j2).max()),new_K_max_difference=float(np.abs(k-k2).max()),roles=role.tolist(),K_graph1=k.tolist(),K_graph2=k2.tolist(),limitation='real-valued attributes with signed residual coordinates; not a binary-attribute counterexample; full node attributes and thus GNN embeddings differ, so no full-host expressivity theorem',training_started=False,test_opened=False)
(OUT/'CONDITIONAL_COUNTEREXAMPLE.json').write_text(json.dumps(record,indent=2),encoding='utf8')
print(json.dumps(record))
