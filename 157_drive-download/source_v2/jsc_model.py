"""Joint scenario completion on top of the unchanged upstream NCNC predictor."""
import math
from dataclasses import dataclass

import torch
from torch import nn
from torch.nn import functional as F
from torch_sparse.matmul import spmm_add

from utils import adjoverlap


MODES = {
    "B0": "off", "B1": "mlp", "B2": "independent", "B3": "product",
    "B4": "joint", "B5": "off", "B6": "joint", "B7": "shuffle",
    "B8": "off", "B9": "attention",
}
RECOVERY = {"B5", "B6", "B7", "B8"}


def conditional_probabilities(p, amplitude):
    delta = torch.minimum(p, 1 - p) * amplitude.tanh()
    return delta, p + delta, p - delta


def moments(p, delta, e, valid):
    p = (p * valid).unsqueeze(-1)
    delta = (delta * valid).unsqueeze(-1)
    e2 = e.square()
    mu = (p * e).sum(1)
    independent = (p * (1 - p) * e2).sum(1)
    dependent = (delta * e).sum(1).square() - (delta.square() * e2).sum(1)
    dependent = dependent * (valid.sum(1) >= 2).unsqueeze(-1)
    return mu, independent, dependent, independent + dependent


def recovery_terms(p, plus, minus, z, valid):
    def nll(q):
        q = q.clamp(1e-7, 1 - 1e-7)
        return (-(z * q.log() + (1 - z) * (-q).log1p()) * valid).sum(-1)

    joint = -torch.logsumexp(-torch.stack((nll(plus), nll(minus))) - math.log(2), dim=0)
    return joint, nll(p)


def permute_legal(delta, p, valid):
    """Exchange adjacent ranked candidates only if both new amplitudes are legal."""
    pairs = delta.shape[1] // 2
    current = delta[:, :2*pairs].reshape(delta.shape[0], pairs, 2)
    limit = torch.minimum(p, 1 - p)[:, :2*pairs].reshape_as(current)
    other = current.flip(-1)
    legal = (other.abs() <= limit).all(-1, keepdim=True)
    legal = legal & valid[:, :2*pairs].reshape_as(current).all(-1, keepdim=True)
    head = torch.where(legal, other, current).flatten(1)
    return torch.cat((head, delta[:, 2*pairs:]), dim=1)


@dataclass
class Candidates:
    node: torch.Tensor
    role: torch.Tensor
    p: torch.Tensor
    valid: torch.Tensor
    observed: torch.Tensor
    cn_count: torch.Tensor
    degree: torch.Tensor


@torch.no_grad()
def proposal_embeddings(base, h):
    previous = base.training
    base.eval()
    try:
        x = h + base.xlin(h)
        return x, x + base.xlin(x)
    finally:
        base.train(previous)


def propose(base, h, adj, edges, k, prepared=None):
    """Use NCNC depth-0 scores and its pre-alpha probability on the actual graph."""
    u, v = edges
    cn, left, right = adjoverlap(adj, adj, edges, calresadj=True)
    degree = adj.storage.rowcount()
    cn_count = cn.storage.rowcount()
    observed = spmm_add(cn, h)
    rows, nodes, roles = [], [], []
    for role, sparse in enumerate((left, right)):
        row, node, _ = sparse.coo()
        good = (node != u[row]) & (node != v[row])
        rows.append(row[good])
        nodes.append(node[good])
        roles.append(torch.full_like(row[good], role))
    row, node, role = map(torch.cat, (rows, nodes, roles))
    shape = (u.numel(), k)
    node_pad = u.new_zeros(shape)
    role_pad = u.new_zeros(shape)
    p_pad = h.new_full(shape, 0.5)
    valid = torch.zeros(shape, dtype=torch.bool, device=h.device)
    if row.numel():
        x, x_completed = proposal_embeddings(base, h) if prepared is None else prepared
        previous = base.training
        base.eval()
        try:
            with torch.no_grad():
                missing = torch.where(role == 0, v[row], u[row])
                pairs = torch.stack((missing, node))
                pieces = []
                for chunk in pairs.split(8192, dim=1):
                    # Upstream depth-0 score, with the two shared xlin passes cached.
                    aux_cn = adjoverlap(adj, adj, chunk, cnsampledeg=base.cndeg)
                    pooled = base.xcnlin(spmm_add(aux_cn, x_completed)) * base.beta
                    pieces.append(base.lin(pooled + base.xijlin(x[chunk[0]] * x[chunk[1]])).flatten())
                logits = torch.cat(pieces)
                # NCNC applies alpha after this odds adjustment. Alpha is a pool weight.
                pt = base.ptlin(h[u] * h[v]).flatten()[row] if base.learnablept else base.pt
                prob = (base.scale * (logits - base.offset) + pt.clamp_min(1e-8).log()).sigmoid()
        finally:
            base.train(previous)
        # Stable node-id tie breaking, followed by probability and edge row.
        order = node.argsort(stable=True)
        order = order[prob[order].argsort(descending=True, stable=True)]
        order = order[row[order].argsort(stable=True)]
        lengths = torch.bincount(row, minlength=u.numel())
        rank = torch.arange(row.numel(), device=h.device) - (lengths.cumsum(0) - lengths)[row[order]]
        choose = rank < k
        order, rank = order[choose], rank[choose]
        dst = (row[order], rank)
        node_pad[dst], role_pad[dst] = node[order], role[order]
        p_pad[dst] = prob[order].clamp(1e-6, 1 - 1e-6)
        valid[dst] = True
    return Candidates(node_pad, role_pad, p_pad, valid, observed, cn_count, degree)


class JSCHead(nn.Module):
    def __init__(self, d, k=16, eta=0.1, identity_projection=False):
        super().__init__()
        self.k, self.eta, self.d = k, eta, d
        width = max(d // 4, 8)
        self.amplitude = nn.Sequential(nn.Linear(3*d + 4, width), nn.SiLU(), nn.Linear(width, 1))
        nn.init.normal_(self.amplitude[-1].weight, std=0.01)
        nn.init.zeros_(self.amplitude[-1].bias)
        self.project = nn.Identity() if identity_projection else nn.Linear(d, d, bias=False)
        if isinstance(self.project, nn.Linear):
            nn.init.eye_(self.project.weight)
        self.gate = nn.Sequential(nn.Linear(3*d, width), nn.SiLU(), nn.Linear(width, d))

    def forward(self, h, edges, c, mode):
        u, v = edges
        a = torch.where(c.role == 0, u[:, None], v[:, None])
        b = torch.where(c.role == 0, v[:, None], u[:, None])
        endpoint = h[u] * h[v]
        hk = h[c.node]
        logdegree = c.degree.float().log1p()
        inputs = torch.cat((endpoint[:, None].expand_as(hk), h[a]*hk, h[b]*hk,
                            c.p.logit().unsqueeze(-1), logdegree[a].unsqueeze(-1),
                            logdegree[b].unsqueeze(-1), logdegree[c.node].unsqueeze(-1)), dim=-1)
        raw = self.amplitude(inputs).squeeze(-1)
        if mode == "baseline":
            raw = torch.zeros_like(raw)
        delta, plus, minus = conditional_probabilities(c.p, raw)
        delta = delta * c.valid
        if mode == "recovery":
            return {"delta": delta, "plus": plus, "minus": minus}
        e = self.project(hk)
        mu, vi, vd, vj = moments(c.p, delta, e, c.valid)
        gate = self.gate(torch.cat((endpoint, c.observed, mu), dim=-1)).tanh()
        if mode == "independent":
            statistic = vi
        elif mode == "product":
            statistic = mu.square() - ((c.p * c.valid).unsqueeze(-1) * e).square().sum(1)
        elif mode == "shuffle":
            shuffled = permute_legal(delta, c.p, c.valid)
            statistic = moments(c.p, shuffled, e, c.valid)[2]
        elif mode in {"mlp", "attention"}:
            weights = raw.tanh() if mode == "mlp" else raw.masked_fill(~c.valid, -1e9).softmax(1)
            statistic = (weights.unsqueeze(-1) * c.valid.unsqueeze(-1) * e).sum(1)
        elif mode == "joint":
            statistic = vd
        else:
            statistic = torch.zeros_like(vd)
        residual = (gate * statistic).sum(1) / math.sqrt(self.d)
        residual = residual * (c.valid.sum(1) >= 2)
        return {"p": c.p, "delta": delta, "plus": plus, "minus": minus, "mu": mu,
                "var_ind": vi, "var_dep": vd, "var_joint": vj, "residual": residual, "e": e}

    def score(self, base, h, adj, edges, mode, diagnostics=False, chunk_size=256):
        edges = edges.sort(dim=0).values
        base_score = base(h, adj, edges).flatten()
        if mode == "off" and not diagnostics:
            return base_score, []
        additions, details = [], []
        prepared = proposal_embeddings(base, h)
        for pairs in edges.split(chunk_size, dim=1):
            c = propose(base, h, adj, pairs, self.k, prepared)
            d = self(h, pairs, c, mode)
            additions.append(d["residual"])
            if diagnostics:
                details.append((pairs, c, d))
        return base_score + self.eta * torch.cat(additions), details
