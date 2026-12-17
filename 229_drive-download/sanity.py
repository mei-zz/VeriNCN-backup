import importlib.util,json
from pathlib import Path
import numpy as np
import scipy.sparse as sp
HERE=Path(__file__).resolve().parent;s=importlib.util.spec_from_file_location('witness_sanity_features',HERE/'features.py');f=importlib.util.module_from_spec(s);s.loader.exec_module(f)
def graph(n,edges):
 e=np.asarray(edges).reshape(-1,2);g=sp.csr_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n));g.sort_indices();return g
def run():
 rng=np.random.RandomState(20261020);err=0.;swerr=0.;checks=0
 for n,F in [(7,3),(11,5)]:
  x=rng.normal(size=(n,F));x/=np.linalg.norm(x,axis=1,keepdims=True);e=np.array([(i,j) for i in range(n-1) for j in range(i+1,n-1) if rng.rand()<.35],np.int64).reshape(-1,2);g=graph(n,e);pairs=np.array([(i,j) for i in range(n) for j in range(i+1,n)],np.int64);perm=rng.permutation(F);raw=f.Evidence(x,g,.1,perm).compute(pairs);brute=f.brute(x,g,pairs,.1,perm);err=max(err,float(abs(raw-brute).max()));assert np.allclose(raw,brute,atol=1e-10)
  rev=f.Evidence(x,g,.1,perm).compute(pairs[:,::-1]);order=[1,0,3,2,5,4,7,6,9,8,11,10,13,12,15,14,17,16,19,18,21,20];swerr=max(swerr,float(abs(raw[:,order]-rev).max()));assert np.allclose(raw[:,order],rev,atol=1e-10)
  for arm in ['WITNESS','LINEAR_PAIR','SHUFFLED_AXES']:assert np.allclose(f.feature(raw,arm),f.feature(rev,arm),atol=1e-7)
  for ix,(u,v) in enumerate(pairs[:8]):
   keep=~(((e[:,0]==u)&(e[:,1]==v))|((e[:,0]==v)&(e[:,1]==u)));fresh=f.Evidence(x,graph(n,e[keep]),.1,perm).compute(np.array([[u,v]]));assert np.allclose(raw[ix],fresh[0],atol=1e-10)
  checks+=len(pairs)
 angle=np.pi/8;A=np.array([[1,0],[0,1],[-1,0],[0,-1]],np.float64);theta=np.pi/4;R=np.array([[np.cos(theta),-np.sin(theta)],[np.sin(theta),np.cos(theta)]]);B=A@R.T
 assert np.allclose(A.mean(0),B.mean(0)) and np.allclose(A.T@A/4,B.T@B/4)
 e=np.array([[0,i] for i in range(2,6)]+[[1,i] for i in range(6,10)]);g=graph(10,e);rows=[]
 for neigh in [A,B]:
  x=np.r_[np.array([[1,0],[np.cos(angle),np.sin(angle)]]),A,neigh];raw=f.Evidence(x,g,.1,np.array([1,0])).compute(np.array([[0,1]]));rows.append(dict(raw=raw[0].tolist(),witness=f.feature(raw,'WITNESS')[0].tolist(),same_mean=[0.,0.],same_covariance=(A.T@A/4).tolist()))
 assert abs(rows[0]['witness'][0]-rows[1]['witness'][0])>1e-4
 d=dict(state='PASS',toy_candidates=checks,max_brute_error=err,max_swap_error=swerr,fresh_target_deletion=True,unit_attributes=True,same_full_mean_covariance_counterexample=rows,test_opened=False)
 (HERE/'reports').mkdir(exist_ok=True);(HERE/'reports/SANITY.json').write_text(json.dumps(d,indent=2));print(json.dumps(d))
if __name__=='__main__':run()
