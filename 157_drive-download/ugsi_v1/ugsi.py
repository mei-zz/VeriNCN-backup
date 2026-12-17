"""Uncertainty typed interactions over a fixed NCNC candidate pool."""
import torch
from torch import nn
from torch.nn import functional as F


def typed_moments(x, high):
    """Ordered off-diagonal products split into LL, LH, HH in O(Kd)."""
    lo = (1 - high).unsqueeze(-1) * x
    hi = high.unsqueeze(-1) * x
    l, h = lo.sum(1), hi.sum(1)
    return torch.stack((l.square() - lo.square().sum(1),
                        2 * (l * h - (lo * hi).sum(1)),
                        h.square() - hi.square().sum(1)), dim=1)


def reverse_valid(high, valid):
    # Candidates are sorted with padding at the end by NCNC propose().
    slot = torch.arange(high.shape[-1], device=high.device)
    src = (valid.sum(1, keepdim=True) - 1 - slot).clamp_min(0)
    return high.gather(1, src) * valid


class UGSIHead(nn.Module):
    def __init__(self, d, width=32):
        super().__init__()
        self.project = nn.Linear(d, width, bias=False)
        self.first = nn.Sequential(nn.Linear(width + 1, width), nn.SiLU(), nn.Linear(width, width))
        self.condition = nn.Linear(2 * width + 3, 3 * width + 3)
        self.rel = nn.Linear(2 * width, 3 * width)
        nn.init.zeros_(self.condition.weight)
        nn.init.zeros_(self.condition.bias)
        self.width = width

    def explicit(self, x, e, high, context, bridge, role, valid):
        # Link-conditioned affinity acts inside each uncertainty relation.
        lo = 1 - high
        li, lj = lo.unsqueeze(-1), lo.unsqueeze(-2)
        hi, hj = high.unsqueeze(-1), high.unsqueeze(-2)
        assignment = torch.stack((li*lj, li*hj+hi*lj, hi*hj),dim=1)
        q = F.normalize(e,dim=-1)
        rel = self.rel(context).reshape(-1,3,self.width).tanh()
        compat = torch.einsum("btd,bid,bjd->btij", rel, q, q)
        cross = (role.unsqueeze(-1)!=role.unsqueeze(-2)).unsqueeze(1)
        affinity = torch.sigmoid(compat + bridge.unsqueeze(1).float() + 0.25*cross)
        k = valid.shape[-1]
        allow = valid.unsqueeze(-1) & valid.unsqueeze(-2) & ~torch.eye(k,device=x.device,dtype=torch.bool)
        weights = assignment * affinity * allow.unsqueeze(1)
        return torch.einsum("btij,bid,bjd->btd",weights,x,x)

    def forward(self,h,edges,node,role,p,valid,cn_count,bridge,uncertainty,mode):
        u,v=edges
        pu,pv=self.project(h[u]),self.project(h[v])
        context=torch.cat((pu*pv,(pu-pv).abs()),dim=-1)
        e=self.project(h[node])
        p=p*valid
        mass=p.sum(1,keepdim=True).clamp_min(.05)
        x=p.unsqueeze(-1)*e/mass.unsqueeze(-1)
        first=x.sum(1)
        b2=((p*(1-p)).unsqueeze(-1)*e.square()).sum(1)/mass.square()
        b3=first.square()-x.square().sum(1)
        center,temperature=uncertainty
        u_raw=p*(1-p)
        high=((u_raw.clamp_min(1e-8).log()-center)/temperature).sigmoid()
        natural=high
        if mode in {"shuffle","rel_shuffle"}:
            high=reverse_valid(high,valid)
        elif mode in {"no_u","rel_no_u"}:
            high=torch.full_like(high,.5)
        elif mode=="p_rank":
            # Keep each query's membership values; reassign them in ascending p order.
            pad=torch.full_like(high,float("inf"))
            sorted_high=torch.where(valid,high,pad).sort(dim=-1).values
            ranks=p.masked_fill(~valid,float("inf")).argsort(dim=-1,stable=True).argsort(dim=-1)
            high=sorted_high.gather(-1,ranks).masked_fill(~valid,0)
        high=high*valid
        typed=typed_moments(x,high)
        if mode.startswith("rel"):
            typed=self.explicit(x,e,high,context,bridge,role,valid)
        if mode=="drop_lh":
            typed=typed*typed.new_tensor([1.,0.,1.])[None,:,None]
        if mode=="b2":
            typed=torch.stack((b2,b2,b2),dim=1)
        elif mode=="b3":
            typed=torch.stack((b3,b3,b3),dim=1)
        elif mode=="concat":
            typed=torch.stack((b2,b3,torch.zeros_like(first)),dim=1)
        elif mode=="mlp":
            out=(p.unsqueeze(-1)*self.first(torch.cat((e,p.unsqueeze(-1)),dim=-1))).sum(1)/mass
            typed=torch.stack((out,out,out),dim=1)
        stats=torch.stack((cn_count.float().log1p(),valid.sum(1).float()/node.shape[1],p.sum(1)),dim=-1)
        gate=self.condition(torch.cat((context,stats),dim=-1))
        weight=gate[:,-3:].softmax(dim=-1)
        kernel=gate[:,:-3].reshape(-1,3,self.width)
        contribution=(kernel*typed).sum(-1)/self.width**.5*weight
        residual=contribution.sum(-1)*(valid.sum(1)>=2)
        return residual, {"b2":b2,"b3":b3,"typed":typed,"weight":weight,
                          "contribution":contribution,"high":high,"natural":natural,
                          "uncertainty":u_raw}

