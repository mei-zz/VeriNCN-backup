import sys,json,time
from pathlib import Path
import numpy as np
import torch
from torch import nn
import scipy.sparse as sp
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));from moments import ProjectedMoments,brute,derived
def graph(n,edges):
    rows=np.r_[edges[:,0],edges[:,1]];cols=np.r_[edges[:,1],edges[:,0]];g=sp.csr_matrix((np.ones(len(rows)),(rows,cols)),shape=(n,n));g.sort_indices();return g
def run():
    rng=np.random.RandomState(20261023);tests=0;maxerr=0.;swaperr=0.;counter=[]
    for n,F in [(7,3),(11,5),(13,7)]:
        x=rng.normal(size=(n,F));x/=np.linalg.norm(x,axis=1,keepdims=True);edges=np.array([(u,v) for u in range(n-1) for v in range(u+1,n-1) if rng.rand()<.3],np.int64).reshape(-1,2);g=graph(n,edges);neighbors=[set(g.getrow(i).indices) for i in range(n)];pp=np.array([(u,v) for u in range(n) for v in range(u+1,n)],np.int64);perm=rng.permutation(F);gpu=ProjectedMoments(x,g.indptr,g.indices,perm);raw=gpu.compute(pp);reverse=gpu.compute(pp[:,::-1]);expected=np.array([brute(x,neighbors,int(u),int(v),perm) for u,v in pp]);maxerr=max(maxerr,float(abs(raw-expected).max()));assert np.allclose(raw,expected,atol=1e-10)
        order=[1,0,3,2,5,4,7,6,9,8];swaperr=max(swaperr,float(abs(raw[:,order]-reverse).max()));assert np.allclose(raw[:,order],reverse,atol=1e-10);assert np.allclose(derived(raw),derived(reverse),atol=1e-6);assert np.all(abs(derived(raw)[:,1])<=1+1e-6)
        for j,(u,v) in enumerate(pp[:10]):
            mask=~(((edges[:,0]==u)&(edges[:,1]==v))|((edges[:,0]==v)&(edges[:,1]==u)));fresh=graph(n,edges[mask]);z=ProjectedMoments(x,fresh.indptr,fresh.indices,perm).compute(np.array([[u,v]]));assert np.allclose(z[0],raw[j],atol=1e-10)
        tests+=len(pp)
    edges=np.array([[0,2],[0,3],[1,4],[1,5]],np.int64);g=graph(6,edges);s=.6;c=.8;x=np.array([[1,0,0],[0,1,0],[s,0,c],[-s,0,c],[0,s,c],[0,-s,c]],np.float64)
    for xx in [x,x[[0,1,4,5,2,3]]]:
        rr=ProjectedMoments(xx,g.indptr,g.indices,np.array([2,0,1])).compute(np.array([[0,1]]));mu=xx[[2,3]].sum(0);mu/=np.linalg.norm(mu);mv=xx[[4,5]].sum(0);mv/=np.linalg.norm(mv);first=np.array([xx[0]@mu,xx[1]@mv,xx[0]@mv,xx[1]@mu]);counter.append(dict(raw=rr[0].tolist(),soc=derived(rr)[0].tolist(),first_inner=first.tolist(),cos=float(xx[0]@xx[1]),r=float(-.5*(xx[0]-xx[1])@(mu-mv))))
    assert np.allclose(counter[0]['first_inner'],counter[1]['first_inner']) and counter[0]['r']==counter[1]['r']==0
    assert np.allclose([counter[0]['soc'][0],counter[1]['soc'][0]],[-.36,.36],atol=1e-7)
    assert np.allclose(counter[0]['raw'][4:6],counter[1]['raw'][4:6])
    two=nn.Sequential(nn.Linear(2,8),nn.ReLU(),nn.Linear(8,1));four=nn.Sequential(nn.Linear(4,4),nn.ReLU(),nn.Linear(4,2),nn.ReLU(),nn.Linear(2,1));assert sum(p.numel() for p in two.parameters())==sum(p.numel() for p in four.parameters())==33
    q=torch.randn(32,4);swap=q[:,[1,0,3,2]];f=lambda z:.5*(four(z)+four(z[:,[1,0,3,2]]));assert torch.equal(f(q),f(swap))
    out=dict(state='PASS',candidate_checks=tests,max_brute_covariance_error=maxerr,max_swap_error=swaperr,target_fresh_rebuild=True,zero_single_neighbor_covariance=True,matched_extra_parameters=33,symmetric_four_moment_mlp=True,counterexample=counter,test_opened=False)
    (HERE/'reports').mkdir(exist_ok=True);(HERE/'reports/SANITY.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
if __name__=='__main__':run()
