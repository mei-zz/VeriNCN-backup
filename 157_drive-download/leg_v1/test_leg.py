"""Exercise visible relations, matched controls and one differentiable leg step."""
import torch
from torch_sparse import SparseTensor
from leg_update import LegUpdate, permute_relations, visible_relation


def main():
    device = "cuda"
    n = 9
    # 0 and 1 are target endpoints. 2/3 share the legal anchor 6.
    # 2/4 share endpoint 0, which must be excluded.
    edges = torch.tensor([[0,2],[0,4],[1,3],[2,6],[3,6],[2,5],[5,7]],device=device)
    graph = SparseTensor(row=edges[:,0],col=edges[:,1],sparse_sizes=(n,n)).to_symmetric()
    target = torch.tensor([[0],[1]],device=device)
    nodes = torch.tensor([[2,3,4,5,7,8]],device=device)
    role = torch.tensor([[0,1,0,1,0,1]],device=device)
    valid = torch.tensor([[True,True,True,True,True,False]],device=device)
    bridge = torch.zeros((1,6,6),device=device,dtype=torch.bool)
    bridge[:,0,3]=bridge[:,3,0]=True
    w = visible_relation(nodes,target,valid,bridge,*graph.csr()[:2])
    assert w[0,0,1]>0 and w[0,0,2]==0 and w[0,0,3]==1
    assert not w[0,-1].any() and not w[0,:,-1].any()
    assert torch.allclose(w,w.transpose(-2,-1)) and not w.diagonal(dim1=-2,dim2=-1).any()
    torch.testing.assert_close(w,visible_relation(nodes,target.flip(0),valid,bridge,*graph.csr()[:2]))
    null = permute_relations(w,role,valid)
    assert (null!=w).any()
    assert not null.diagonal(dim1=-2,dim2=-1).any()
    for side in (0,1):
        mask = (role==side)[:,None,:]
        torch.testing.assert_close((w*mask).sum(-1),(null*mask).sum(-1))
    p0=torch.full((1,6),.2,device=device)*valid
    z=torch.randn((1,6,8),device=device)
    layer=LegUpdate(8).to(device)
    p,shift,_=layer(p0,valid,z,z*.8,z*.7,w,role,"leg_graph")
    torch.testing.assert_close(p,p0)
    assert not shift.any()
    (-(p[0,0].log())).backward()
    assert torch.isfinite(layer.shift[-1].weight.grad).all()
    assert layer.shift[-1].weight.grad.abs().sum()>0
    with torch.no_grad():
        layer.shift[-1].weight.add_(torch.randn_like(layer.shift[-1].weight)*.2)
    g,sg,_=layer(p0,valid,z,z*.8,z*.7,w,role,"leg_graph")
    shuffled,_,_=layer(p0,valid,z,z*.8,z*.7,w,role,"leg_shuffle")
    independent,_,_=layer(p0,valid,z,z*.8,z*.7,w,role,"leg_independent")
    assert (g!=shuffled).any() and (g!=independent).any()
    assert (sg.abs()<=1).all() and (g[valid]>0).all() and (g[valid]<1).all()
    torch.testing.assert_close(g[~w.any(-1)],p0[~w.any(-1)])
    print("PASS: observed anchor, endpoint exclusion, padding, symmetry, role-matched null, identity/fallback, bounded updates, nonzero gradients")


if __name__ == "__main__":
    main()

