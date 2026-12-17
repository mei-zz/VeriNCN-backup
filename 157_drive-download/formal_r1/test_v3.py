"""Small GPU checks for the witness factor model."""
from itertools import product
import torch
import run_v3
from witness_model import factors, pair_nll, rank2, shuffled_amplitude, witness_graph


def main():
    d="cuda"
    p=torch.tensor([[.2,.6,.3]],device=d,dtype=torch.float64)
    amp=torch.tensor([[.8,-.9,.7]],device=d,dtype=p.dtype,requires_grad=True)
    nodes=torch.tensor([[0,1,2]],device=d)
    role=torch.tensor([[0,1,0]],device=d)
    valid=torch.ones_like(role,dtype=torch.bool)
    keys=torch.tensor([1,2,5],device=d)
    graph=witness_graph(nodes,role,valid,keys,3)
    assert graph.sum()==4
    assert torch.equal(graph,witness_graph(nodes,1-role,valid,keys,3))
    loading,cov=factors(p,amp,graph)
    incidence=torch.tensor([[1,0],[1,1],[0,1]],device=d,dtype=p.dtype)
    factors_enum=torch.tensor(list(product((-1.,1.),repeat=2)),device=d,dtype=p.dtype)
    q=p+(factors_enum@incidence.T)*loading
    assert torch.all((q>=0)&(q<=1))
    torch.testing.assert_close(q.mean(0),p[0])
    off=(q-p).T@(q-p)/len(q)
    off.fill_diagonal_(0)
    torch.testing.assert_close(off,cov[0])
    exact=(q[:,0]*q[:,1]).mean()
    z=torch.tensor([[True,True,False]],device=d)
    mask=graph.clone()
    mask[:,1,2]=mask[:,2,1]=False
    loss,n=pair_nll(p,z,cov,mask)
    assert n==1
    torch.testing.assert_close(loss,-exact.log())
    loss.backward()
    assert torch.isfinite(amp.grad).all() and amp.grad.abs().sum()>0
    p=torch.tensor([[1e-6,1-1e-6,0.]],device=d,dtype=torch.float64)
    val=torch.tensor([[True,True,False]],device=d)
    loads,cov=rank2(p,torch.tensor([[[100.,-100.],[-100.,100.],[100.,100.]]],device=d),val)
    q=p+factors_enum@loads[0].T
    assert torch.isfinite(q).all() and (q>=0).all() and (q<=1).all()
    torch.testing.assert_close(q.mean(0),p[0])
    amps=torch.tensor([[.7,.1,0.]],device=d)
    torch.testing.assert_close(shuffled_amplitude(amps,val),torch.tensor([[.1,.7,0.]],device=d))
    for k in (0,1):
        ok=torch.arange(3,device=d).expand_as(val)<k
        g=witness_graph(nodes,role,ok,keys,3)
        assert not g.any()
        _,cov=factors(p,amps,g)
        assert not cov.any()
    print("PASS 7 checks: support and endpoint role exchange, legal marginals, exact covariance, exact pair NLL, gradients, extreme rank-2 and shuffle, K=0/1")


if __name__=="__main__":
    main()


