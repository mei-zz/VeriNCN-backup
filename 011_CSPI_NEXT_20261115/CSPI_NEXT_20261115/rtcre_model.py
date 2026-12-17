"""Role-typed candidate relation readout on a frozen host. No partition/logZ/cavity."""
import math
import torch
from torch import nn
from torch.nn import functional as F


class RelationEncoder(nn.Module):
    def __init__(self, dim, width=32, layers=2, relation_dim=10, heads=2, relation_mode='real'):
        super().__init__()
        self.width = width
        self.layers = layers
        self.relation_mode = relation_mode
        self.project = nn.Linear(dim, width, bias=False)
        self.node = nn.Sequential(nn.Linear(2 * width + 8, width), nn.SiLU(), nn.Linear(width, width))
        self.rel = nn.Sequential(nn.Linear(relation_dim, width), nn.SiLU(), nn.Linear(width, width))
        self.q = nn.Linear(width, width, bias=False)
        self.k = nn.Linear(width, width, bias=False)
        self.v = nn.Linear(width, width, bias=False)
        self.u = nn.Sequential(nn.Linear(2 * width, width), nn.SiLU(), nn.Linear(width, width))
        self.norm = nn.LayerNorm(width)
        self.out = nn.Linear(5 * width, 1)
        nn.init.zeros_(self.out.weight); nn.init.zeros_(self.out.bias)

    def forward(self, hh, node, role, valid, p, cn, degree, response, variance, bridge, query):
        # hh [N,D] host embedding; candidates are fixed K=12 nodes.
        B, K = node.shape
        dtype = p.dtype
        x = self.project(hh[node])                    # [B,K,w]
        vd = valid.to(dtype)
        rmean = response.mean(-1)
        rstd = response.std(-1) if response.shape[-1] > 1 else torch.zeros_like(rmean)
        scal = torch.stack((p, vd, torch.log1p(variance.clamp_min(0)), torch.log1p(degree.clamp_min(0)),
                            rmean, rstd, cn.to(dtype)[:, None].expand_as(p), role.to(dtype)), -1)
        z = self.node(torch.cat((x, x * p.unsqueeze(-1), scal), -1))
        hu, hv = self.project(hh[query[:, 0]]), self.project(hh[query[:, 1]])
        context = hu + hv
        # relation features [B,K,K,10]
        di = torch.log1p(degree.clamp_min(0))[:, :, None]
        dj = torch.log1p(degree.clamp_min(0))[:, None, :]
        rho = torch.einsum('bkt,blt->bkl', response, response) / max(1, response.shape[-1] - 1)
        cos = torch.einsum('bkd,bld->bkl', F.normalize(x, dim=-1), F.normalize(x, dim=-1))
        cross = (role[:, :, None] != role[:, None, :]).to(dtype)
        rel = torch.stack((bridge.to(dtype), cross, rho, p[:, :, None] * p[:, None, :],
                           (p[:, :, None] - p[:, None, :]).abs(), (di - dj).abs(),
                           cos, (rmean[:, :, None] - rmean[:, None, :]).abs(),
                           (rstd[:, :, None] - rstd[:, None, :]).abs(),
                           vd[:, :, None] * vd[:, None, :]), -1)
        rel = self.rel(rel)
        if self.relation_mode == 'unary':
            rel = torch.zeros_like(rel)
        elif self.relation_mode == 'shuffled':
            # Role-preserving reversal; same relation multiset, destroyed correspondence.
            for rr in (0, 1):
                active = valid & (role == rr)
                cnt = active.sum(-1)
                idx = torch.arange(K, device=node.device)[None].expand(B, K)
                dest = (cnt[:, None] - 1 - idx).clamp_min(0)
                dest = torch.where(active, dest, idx)
                gather = dest[:, :, None].expand(B, K, K)
                idx = gather[..., None].expand(B, K, K, rel.shape[-1])
                rel = torch.gather(rel, 2, idx)
        mask = valid[:, :, None] & valid[:, None, :] & ~torch.eye(K, device=node.device, dtype=torch.bool)[None]
        for _ in range(self.layers):
            hi, hj = self.q(z), self.k(z)
            e = (hi[:, :, None, :] + hj[:, None, :, :] + rel).sum(-1) / math.sqrt(self.width)
            e = e.masked_fill(~mask, -1e4)
            a = e.softmax(-1)
            msg = torch.einsum('bkl,bld->bkd', a, self.v(z))
            z = self.norm(z + self.u(torch.cat((z, msg), -1)))
        def pool(rid):
            m = valid & (role == rid)
            score = z.sum(-1).masked_fill(~m, -1e4)
            w = score.softmax(-1)
            return torch.einsum('bk,bkd->bd', w, z)
        zl, zr = pool(0), pool(1)
        out = torch.cat((zl, zr, (zl - zr).abs(), zl * zr, context), -1)
        return self.out(out).flatten()


class SummaryHead(nn.Module):
    """Parameter-light logistic control on candidate summaries."""
    def __init__(self, dim, width=32):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(18, width), nn.SiLU(), nn.Linear(width, 1))
        nn.init.zeros_(self.net[-1].weight); nn.init.zeros_(self.net[-1].bias)

    def forward(self, hh, node, role, valid, p, cn, degree, response, variance, bridge, query):
        v = valid.double()
        cnt = v.sum(-1).clamp_min(1)
        feats = torch.stack((
            (p * v).sum(-1) / cnt, (p * v).max(-1).values, (p * v).min(-1).values,
            (p * v).std(-1) if p.shape[-1] > 1 else torch.zeros_like(cnt),
            (role == 0).double().mul(v).sum(-1), (role == 1).double().mul(v).sum(-1),
            cn.to(v.dtype), (degree.double() * v).sum(-1) / cnt,
            (degree.double() * v).std(-1) if degree.shape[-1] > 1 else torch.zeros_like(cnt),
            (variance.double() * v).sum(-1) / cnt,
            (variance.double() * v).std(-1) if variance.shape[-1] > 1 else torch.zeros_like(cnt),
            (response.mean(-1) * v).sum(-1) / cnt,
            (response.mean(-1) * v).std(-1) if response.shape[-1] > 1 else torch.zeros_like(cnt),
            (response.std(-1) * v).sum(-1) / cnt,
            (response.std(-1) * v).std(-1) if response.shape[-1] > 1 else torch.zeros_like(cnt),
            ((role == 0).double() * p * v).sum(-1) / cnt,
            ((role == 1).double() * p * v).sum(-1) / cnt,
            (bridge.double() * v[:, :, None] * v[:, None, :]).sum((1, 2)) / (cnt * cnt),
        ), -1)
        return self.net(feats.to(self.net[0].weight.dtype)).flatten()


class MLPControl(nn.Module):
    """Capacity control on flattened candidate features; no explicit relations."""
    def __init__(self, dim, width=32, hidden=64):
        super().__init__()
        self.project = nn.Linear(dim, width, bias=False)
        in_dim = 12 * (width + 8)
        self.net = nn.Sequential(nn.Linear(in_dim, hidden), nn.SiLU(), nn.Linear(hidden, 1))
        nn.init.zeros_(self.net[-1].weight); nn.init.zeros_(self.net[-1].bias)

    def forward(self, hh, node, role, valid, p, cn, degree, response, variance, bridge, query):
        x = self.project(hh[node])
        vp = valid.to(p.dtype)
        scal = torch.stack((p, vp, torch.log1p(variance.clamp_min(0)), torch.log1p(degree.clamp_min(0)),
                            response.mean(-1), response.std(-1), role.to(p.dtype),
                            cn.to(p.dtype)[:, None].expand_as(p)), -1)
        z = torch.cat((x, scal), -1).flatten(1)
        return self.net(z).flatten()


