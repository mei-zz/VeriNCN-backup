"""Candidate-local leg updates using visible witness relations."""
import torch
from torch import nn


def visible_relation(nodes, edges, valid, bridge, rowptr, col, cap=16):
    """Connect witnesses through direct bridges and a shared non-endpoint anchor."""
    n = rowptr.numel() - 1
    b, k = nodes.shape
    if not col.numel():
        return bridge.float()
    begin, end = rowptr[nodes], rowptr[nodes + 1]
    offsets = torch.arange(cap, device=nodes.device)
    pos = begin[..., None] + offsets
    adj = col[pos.clamp_max(col.numel() - 1)]
    u, v = edges
    legal = ((pos < end[..., None]) & valid[..., None] & (adj != nodes[..., None]) &
             (adj != u[:, None, None]) & (adj != v[:, None, None]))
    adj = adj.masked_fill(~legal, n).sort(dim=-1).values
    search = adj[:, None, :, :].expand(b, k, k, cap).contiguous()
    query = adj[:, :, None, :].expand(b, k, k, cap).contiguous()
    pos = torch.searchsorted(search, query).clamp_max(cap - 1)
    matches = (search.gather(-1, pos) == query) & (query != n)
    degree = rowptr[1:] - rowptr[:-1]
    inverse_degree = degree[adj.clamp_max(n - 1)].float().clamp_min(1).reciprocal()
    shared = (matches * inverse_degree[:, :, None, :]).sum(-1)
    self_pair = torch.eye(k, device=nodes.device, dtype=torch.bool)
    return bridge.float() + shared.masked_fill(self_pair, 0).clamp_max(1)


def permute_relations(relation, roles, valid):
    """Reverse available senders within each role, preserving each row's weights."""
    k = valid.shape[-1]
    slots = torch.arange(k, device=valid.device)
    no_self = ~torch.eye(k, device=valid.device, dtype=torch.bool)
    out = torch.zeros_like(relation)
    for role in (0, 1):
        allowed = (valid[:, None, :] & (roles[:, None, :] == role) & no_self)
        order = slots.expand_as(relation).masked_fill(~allowed, k).argsort(dim=-1)
        reverse_rank = allowed.sum(-1, keepdim=True) - allowed.cumsum(dim=-1)
        source = order.gather(-1, reverse_rank.clamp(0, k - 1))
        out = out + relation.gather(-1, source) * allowed
    return out


class LegUpdate(nn.Module):
    def __init__(self, width):
        super().__init__()
        self.state = nn.Linear(2 * width + 1, width)
        self.shift = nn.Sequential(nn.Linear(3 * width, width), nn.SiLU(), nn.Linear(width, 1))
        nn.init.zeros_(self.shift[-1].weight)
        nn.init.zeros_(self.shift[-1].bias)

    def forward(self, p0, valid, owner, receiver, witness, relation, roles, mode):
        log_odds = p0.clamp(1e-6, 1 - 1e-6).logit()
        token = torch.cat((owner * witness, receiver * witness, log_odds[..., None] / 4), dim=-1)
        state = self.state(token).tanh() * valid[..., None]
        degree = relation.sum(dim=-1, keepdim=True)
        control = permute_relations(relation, roles, valid) if mode == "leg_shuffle" else relation
        weight = degree / degree.clamp_min(1)
        if mode == "leg_independent":
            message = state * weight
        else:
            message = (control @ state) / degree.clamp_min(1)
        shift = self.shift(torch.cat((state, message, state * message), dim=-1)).squeeze(-1).tanh()
        shift = shift * ((degree[..., 0] > 0) & valid)
        updated = (log_odds + shift).sigmoid().clamp(1e-6, 1 - 1e-6) * valid
        return updated, shift, (control != relation).any(-1)

