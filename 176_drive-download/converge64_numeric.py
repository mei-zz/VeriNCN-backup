# coding: utf-8
from converge64_inventory import remote,OUT
import json
CODE=r'''
from pathlib import Path
import sys,json,numpy as np,torch
from torch_sparse import SparseTensor
P=Path.home()/'DCDLP-main/FIXED_MODEL_CONVERGENCE_20261025';sys.path.insert(0,str(P))
from runner64 import HGNNStar,hgb_adj
from types import SimpleNamespace
torch.set_num_threads(2);torch.manual_seed(17)
ei=torch.tensor([[0,1,1,2,2,3],[1,0,2,1,3,2]])
adj=SparseTensor.from_edge_index(ei,sparse_sizes=(5,5)).coalesce();x=torch.randn(5,4);model=HGNNStar(4);model.eval()
H=adj.to_dense()+torch.eye(5);dv=H.sum(1);de=H.sum(0);G=torch.diag(dv.rsqrt())@H@torch.diag(de.reciprocal())@H.T@torch.diag(dv.rsqrt())
expected=G@model.l2(torch.relu(G@model.l1(x)));actual=model(x,adj);err=float((actual-expected).abs().max());assert err<1e-6
data=SimpleNamespace(num_nodes=5,adj_t=adj);tr=torch.tensor([[0,1],[1,0]])
masked=hgb_adj(data,tr,torch.tensor([0]));m=masked.to_dense();assert m[0,1]==0 and m[1,0]==0 and m[1,2]==1
print(json.dumps(dict(state='PASS',sparse_HGNN_matches_dense_normalized_incidence_max_error=err,target_and_inverse_removed=True,unrelated_auxiliary_edge_retained=True,test_opened=False)))
'''
if __name__=='__main__':
 r=remote(4,CODE,python='/home/ubuntu2/anaconda3/envs/mei_env/bin/python');assert r['exit']==0,r['stderr'];j=json.loads(r['stdout']);(OUT/'NUMERIC_AND_MASK_PREFLIGHT.json').write_text(json.dumps(j,indent=2),encoding='utf8');print(json.dumps(j))
