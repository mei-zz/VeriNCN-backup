"""Independent exactness checks on small graphs; no evaluation labels."""
import ast,json,math,sys
from pathlib import Path
from collections import defaultdict
import numpy as np
import torch
from torch import nn
import scipy.sparse as sp
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(HERE));import features as f
v34=ROOT/'AUTONOMOUS_INNOVATION_3/03_EXPERIMENTS/V34A/local_preflight_snapshot/experiment/v34a.py'
# Remote deployment need not contain old research archive; copy one frozen function source.
path=HERE/'frozen_make_graph_tokens.py'
sc=dict(np=np,defaultdict=defaultdict);exec(path.read_text(),sc);reference=sc['make_graph_tokens']
path=HERE/'frozen_graph_kernel.py'
import importlib.util
s=importlib.util.spec_from_file_location('frozen_graph_kernel',path);ker=importlib.util.module_from_spec(s);s.loader.exec_module(ker)
sys.path.insert(0,str(ROOT/'HYPERGRAPH_RESEARCH/DA_NBR_V30A/scripts'));import paths
rng=np.random.RandomState(20261019);checks=0;maxerror=0.
for n in [4,6,8]:
    for rep in range(4):
        edges=np.array([(u,v) for u in range(n) for v in range(u+1,n) if rng.rand()<.4],np.int64).reshape(-1,2)
        if not len(edges):continue
        g=sp.csr_matrix((np.ones(2*len(edges)),(np.r_[edges[:,0],edges[:,1]],np.r_[edges[:,1],edges[:,0]])),shape=(n,n));g.sort_indices();ptr=g.indptr.astype(np.int64);ix=g.indices.astype(np.int64);deg=np.diff(ptr);dist=np.sort(deg[deg>0]+1);adj=[set(g.getrow(i).indices.tolist()) for i in range(n)]
        pp=np.array([(u,v) for u in range(n) for v in range(u+1,n)],np.int64);batch=f.many(ptr,ix,pp,n,deg,dist)
        for (u,v),got in zip(pp,batch):
            t,w,G,P,st,counts=got;ref,support,_,_=reference(adj,deg,dist,int(u),int(v),v in adj[u])
            assert int(w.sum())==len(ref)==counts[0] and len(support)==counts[1]
            tt=np.repeat(t,w,axis=0)
            def canon(x):return x[np.lexsort(tuple(x[:,i] for i in range(5,-1,-1)))] if len(x) else x
            assert np.array_equal(canon(ref),canon(tt)), 'R_TOKEN_MISMATCH'
            A,C,du,dv,cn=ker.assemble(u,v,ptr,ix,deg)
            expected=np.array([np.log1p(cn),cn/max(min(du,dv),1)],np.float32);assert np.array_equal(G,expected),('GRAPH_MISMATCH',G,expected)
            p3=paths.brute(ptr,ix,int(u),int(v),3);p4=paths.brute(ptr,ix,int(u),int(v),4);assert round(np.expm1(st[7]))==len(p3) and round(np.expm1(st[8]))==len(p4)
            cu=defaultdict(int);cv=defaultdict(int)
            for z in p3:cu[z[1]]+=1;cv[z[2]]+=1
            dd1=len(p3)**2/sum(z*z for z in cu.values()) if p3 else 0.;dd2=len(p3)**2/sum(z*z for z in cv.values()) if p3 else 0.
            assert np.allclose(P,np.log1p([(dd1+dd2)/2,abs(dd1-dd2)]),atol=1e-7)
            reverse=f.one(ptr,ix,int(v),int(u),n,deg,dist)
            for a,b in zip(got,reverse):assert np.array_equal(a,b),'ENDPOINT_SWAP'
            if len(ref):
                torch.manual_seed(1);enc=nn.Linear(6,8);x=torch.relu(enc(torch.tensor(ref)));compressed=torch.relu(enc(torch.tensor(t)));weighted=(compressed*torch.tensor(w,dtype=torch.float32)[:,None]).sum(0)/sum(w)
                err=float((x.mean(0)-weighted).abs().max());maxerror=max(maxerror,err);assert err<2e-6 and torch.allclose(x.max(0).values,compressed.max(0).values,atol=1e-7)
            checks+=1
out=dict(state='PASS',candidate_checks=checks,token_multiset_exact=True,weighted_pooling_max_error=maxerror,graph_exact=True,p3_p4_bruteforce=True,pbd_bruteforce=True,endpoint_swap_exact=True,test_opened=False)
(HERE/'reports').mkdir(exist_ok=True);(HERE/'reports/SANITY.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
