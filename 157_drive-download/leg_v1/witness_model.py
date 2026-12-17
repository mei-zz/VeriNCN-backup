"""V3 witness-graph factors with unchanged NCNC base scoring."""
import torch
from torch import nn

from jsc_model import propose, proposal_embeddings
from leg_update import LegUpdate, visible_relation


def witness_graph(nodes, roles, valid, graph_keys, n):
    a, b = nodes.unsqueeze(-1), nodes.unsqueeze(-2)
    key = torch.minimum(a, b) * n + torch.maximum(a, b)
    if graph_keys.numel() == 0:
        return torch.zeros_like(key, dtype=torch.bool)
    loc = torch.searchsorted(graph_keys, key).clamp_max(graph_keys.numel() - 1)
    return ((graph_keys[loc] == key) & (a != b) &
            (roles.unsqueeze(-1) != roles.unsqueeze(-2)) &
            valid.unsqueeze(-1) & valid.unsqueeze(-2))


def factors(p, amplitude, graph):
    """Each observed witness edge owns an independent Rademacher factor."""
    loading = torch.minimum(p, 1-p) * amplitude / graph.sum(-1).clamp_min(1)
    covariance = loading.unsqueeze(-1) * loading.unsqueeze(-2) * graph
    return loading, covariance


def rank2(p, logits, valid):
    budget = torch.minimum(p, 1-p).unsqueeze(-1)
    amp = logits.tanh()
    load = amp * budget / amp.abs().sum(-1, keepdim=True).clamp_min(1)
    load = load * valid.unsqueeze(-1)
    cov = load @ load.transpose(-1, -2)
    eye = torch.eye(p.shape[-1], device=p.device, dtype=torch.bool)
    return load, cov.masked_fill(eye, 0)


def shuffled_amplitude(amplitude, valid):
    # Reverse valid ranks. The amplitude multiset is unchanged; destination
    # margins and degree budgets are reapplied before forming legal covariance.
    idx = torch.arange(amplitude.shape[-1], device=amplitude.device)
    dest = (valid.sum(-1, keepdim=True) - 1 - idx).clamp_min(0)
    return amplitude.gather(-1, dest) * valid


def pair_nll(p, z, cov, mask):
    marg_a, marg_b = p.unsqueeze(-1), p.unsqueeze(-2)
    obs_a, obs_b = z.unsqueeze(-1), z.unsqueeze(-2)
    qa = torch.where(obs_a, marg_a, 1-marg_a)
    qb = torch.where(obs_b, marg_b, 1-marg_b)
    prob = qa * qb + torch.where(obs_a == obs_b, cov, -cov)
    tri = torch.triu(mask, diagonal=1)
    return -prob[tri].clamp_min(1e-9).log().sum(), tri.sum()


class WitnessHead(nn.Module):
    def __init__(self, dim, width=32, k=12):
        super().__init__()
        self.k = k
        self.proj = nn.Linear(dim, width, bias=False)
        self.leg = LegUpdate(width)
        self.amp = nn.Sequential(nn.Linear(3*width + 2, width), nn.SiLU(), nn.Linear(width, 2))
        self.readout = nn.Sequential(nn.LayerNorm(5*width + 4),
                                     nn.Linear(5*width + 4, width), nn.SiLU(), nn.Linear(width, 1))
        nn.init.zeros_(self.readout[-1].weight)
        nn.init.zeros_(self.readout[-1].bias)

    @staticmethod
    def prepare(base, h, graph):
        a, b, _ = graph.coo()
        keys = (torch.minimum(a,b)*len(h) + torch.maximum(a,b)).unique(sorted=True)
        return proposal_embeddings(base, h), keys, graph.csr()[:2]

    def proposals(self, base, h, graph, edges, prepared, retrieval):
        emb, keys = prepared[:2]
        pool = propose(base,h,graph,edges,2*self.k,emb)
        support = witness_graph(pool.node,pool.role,pool.valid,keys,len(h)).any(-1)
        # Preserve an NCNC-ranked core and allocate the remaining slots to
        # candidates with cross-side support. No use of hidden-edge labels.
        if retrieval == "bridge":
            rank = torch.arange(2*self.k,device=h.device).expand_as(pool.node)
            priority = torch.where(rank < self.k//2, 3+pool.p,
                                   support.to(pool.p.dtype)+pool.p)
        else:
            priority = pool.p
        pick = priority.masked_fill(~pool.valid,-1).argsort(descending=True,stable=True)[:, :self.k]
        node,role,p,valid,source = [a.gather(-1,pick) for a in (pool.node,pool.role,pool.p,pool.valid,support)]
        bridge = witness_graph(node,role,valid,keys,len(h))
        return node,role,p,valid,source,bridge,pool

    def forward(self, base, h, graph, edges, prepared, calib, variant, retrieval="bridge", route=True):
        node,role,raw_p,valid,source,bridge,pool = self.proposals(base,h,graph,edges,prepared,retrieval)
        slope, intercept, source_weight = calib
        p = (slope*raw_p.logit()+intercept+source_weight*source).sigmoid().clamp(1e-6,1-1e-6)
        p = p * valid
        u,v = edges
        pu,pv = self.proj(h[u]),self.proj(h[v])
        w = self.proj(h[node])
        left = role == 0
        owner = torch.where(left.unsqueeze(-1),pu[:,None],pv[:,None])
        receiver = torch.where(left.unsqueeze(-1),pv[:,None],pu[:,None])
        p0 = p
        if variant.startswith("leg_"):
            relation = visible_relation(node, edges, valid, bridge, *prepared[2])
            p, leg_shift, reassigned = self.leg(p0, valid, owner, receiver, w, relation, role, variant)
            leg_support = relation.gt(0).any(-1)
        else:
            leg_shift, leg_support, reassigned = torch.zeros_like(p), torch.zeros_like(valid), torch.zeros_like(valid)
        amp = self.amp(torch.cat((w*owner,w*receiver,w*(pu*pv)[:,None],
                                   p.unsqueeze(-1),source.unsqueeze(-1)),dim=-1))
        amplitude = amp.mean(-1).tanh()*valid
        if variant == "shuffle":
            amplitude = shuffled_amplitude(amplitude,valid)
        load,cov = factors(p,amplitude,bridge)
        if variant == "rank2":
            loads,cov = rank2(p,amp,valid)
            load=loads.norm(dim=-1)
        mass = p.sum(-1,keepdim=True).clamp_min(.03)
        mu = (p.unsqueeze(-1)*w).sum(1)
        var_ind = ((p*(1-p)).unsqueeze(-1)*w.square()).sum(1)
        cov_message = (cov @ w)*w
        dep = cov_message.sum(1)
        if variant in {"independent","nodep"}:
            dep = torch.zeros_like(dep)
            cov_message = torch.zeros_like(cov_message)
        if variant == "mlp":
            dep = ((p*amplitude).unsqueeze(-1)*w).sum(1)
            cov_message = (p*amp[...,1].tanh()).unsqueeze(-1)*w
        # Role 0 has a missing leg on v. A witness therefore updates v.
        evidence = p.unsqueeze(-1)*w + cov_message / mass.unsqueeze(-1)
        if variant == "independent":
            evidence = (p*(1-p)).unsqueeze(-1)*w.square()
            mu = torch.zeros_like(mu)
        if route:
            feedback = (torch.where(left.unsqueeze(-1),pu[:,None],pv[:,None])*evidence).sum(1)/mass
        else:
            feedback = (pu*pv)*evidence.sum(1)/mass
        obs=self.proj(pool.observed)/(1+pool.cn_count.unsqueeze(-1))
        stats=torch.stack((pool.cn_count.float().log1p(),valid.sum(-1).float()/self.k,
                           p.sum(-1),bridge.sum((1,2)).float()/(self.k*self.k)),dim=-1)
        features=torch.cat((pu*pv,obs,mu/mass,(var_ind+dep/mass)/mass,feedback,stats),dim=-1)
        residual=self.readout(features).flatten()*valid.any(-1)
        return residual, dict(node=node,role=role,raw_p=raw_p,p=p,valid=valid,source=source,
                              bridge=bridge,cov=cov,load=load,amplitude=amplitude,amp_logits=amp,mu=mu,
                              p0=p0,leg_shift=leg_shift,leg_support=leg_support,reassigned=reassigned,
                              var_ind=var_ind,dep=dep,cn=pool.cn_count,degree=pool.degree[edges].T)

