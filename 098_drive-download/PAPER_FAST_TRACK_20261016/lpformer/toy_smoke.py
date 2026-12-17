"""Dependency and official-model forward/backward test, not a data experiment."""
import run
import torch,json
from torch_sparse import SparseTensor
from compatibility import LinkTransformer
from models.other_models import mlp_score
from util.calc_ppr_scores import get_ppr_matrix,create_sparse_ppr_matrix
torch.set_num_threads(2);torch.manual_seed(0)
edges=torch.tensor([[0,1],[1,2],[2,3],[3,4],[4,5],[5,0],[0,2],[1,3]])
ei=torch.cat([edges.t(),edges.t().flip(0)],1)
rows,vals=get_ppr_matrix(ei,6,.15,1e-5)
ppr=create_sparse_ppr_matrix(rows,vals).to_torch_sparse_coo_tensor().coalesce().cuda()
adj=SparseTensor.from_edge_index(ei,sparse_sizes=(6,6)).cuda()
d=dict(x=torch.rand(6,16,device='cuda'),adj_t=adj,adj_mask=adj.to_torch_sparse_coo_tensor().coalesce().bool().int(),ppr=ppr,degree=torch.bincount(ei[0],minlength=6).float().cuda())
outputs=[]
for ds in ('cora','pubmed','citeseer'):
    c=run.config(ds);m=LinkTransformer(c,d,device='cuda').cuda();s=mlp_score(m.out_dim,m.out_dim,1,2,c['pred_dropout']).cuda()
    out=s(m(torch.tensor([[0,1],[3,5]],device='cuda')));out.sum().backward()
    pair=torch.tensor([[0,1],[3,5]],device='cuda')
    sparse=d['adj_mask'].index_select(0,pair[0])*d['adj_mask'].index_select(0,pair[1])
    ix,tp,sp,dp=m.get_ppr_vals(pair,sparse)
    dense=ppr.to_dense()
    assert torch.equal(sp,dense[pair[0,ix[0]],ix[1]])
    assert torch.equal(dp,dense[pair[1,ix[0]],ix[1]])
    assert torch.isfinite(out).all()
    assert all(p.grad is None or torch.isfinite(p.grad).all() for p in list(m.parameters())+list(s.parameters()))
    outputs.append(dict(dataset_config=ds,forward_shape=list(out.shape),parameters=sum(p.numel() for p in list(m.parameters())+list(s.parameters()))))
run.write(run.HERE/'runtime/TOY_SMOKE.json',dict(state='PASS',results=outputs,test_opened=False,scope='synthetic official model forward/backward only'))
print(json.dumps(outputs))
