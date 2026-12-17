"""Check typed pair algebra, limits, controls, and live gradient path."""
import torch
from ugsi import UGSIHead, typed_moments, reverse_valid


def main():
    torch.manual_seed(44)
    x=torch.randn(3,6,5,dtype=torch.float64)
    h=torch.rand(3,6,dtype=x.dtype)
    l=1-h
    pair=x[:,:,None,:]*x[:,None,:,:]
    a=torch.stack((l[:,:,None]*l[:,None,:],
                   l[:,:,None]*h[:,None,:]+h[:,:,None]*l[:,None,:],
                   h[:,:,None]*h[:,None,:]),dim=1)
    eye=torch.eye(6,dtype=torch.bool)
    direct=(a[...,None]*pair[:,None]).masked_fill(eye[None,None,:,:,None],0).sum((2,3))
    torch.testing.assert_close(direct,typed_moments(x,h))
    torch.testing.assert_close(direct.sum(1),x.sum(1).square()-x.square().sum(1))
    torch.testing.assert_close(typed_moments(x[:,:1],h[:,:1]),torch.zeros_like(direct))
    valid=torch.tensor([[True,True,True,False,False,False]]).expand(3,6)
    perm=reverse_valid(h,valid)
    torch.testing.assert_close(perm[:,:3],h[:,:3].flip(1))
    assert not perm[:,3:].any()
    m=UGSIHead(8,4)
    emb=torch.randn(20,8)
    edge=torch.tensor([[0,1,2],[3,4,5]])
    node=torch.arange(6,12)[None].expand(3,6)
    p=torch.rand(3,6)
    roles=torch.randint(0,2,(3,6))
    cn=torch.tensor([1,0,3])
    bridge=torch.zeros(3,6,6,dtype=torch.bool)
    args=(node,roles,p,valid,cn,bridge,(-1.6,1.))
    initial,_=m(emb,edge,*args,"lite")
    assert not initial.any()
    initial.sum().backward()
    assert m.condition.weight.grad.abs().sum()>0
    with torch.no_grad():m.condition.weight.normal_()
    for arm in ("lite","rel","no_u","shuffle","p_rank","drop_lh","concat","mlp","b2","b3","rel_no_u","rel_shuffle"):
        a,d=m(emb,edge,*args,arm)
        b,_=m(emb,edge.flip(0),node,1-roles,p,valid,cn,bridge,(-1.6,1.),arm)
        torch.testing.assert_close(a,b)
        assert torch.isfinite(a).all() and torch.isfinite(d["typed"]).all()
        if arm=="drop_lh":assert not d["typed"][:,1].any()
    print("PASS typed moments, exact B3 sum, K1, padding-safe shuffle, zero-init, gradient, symmetry, branches")


if __name__=="__main__":
    main()

