"""Train-only graph construction and synthetic recovery labels."""
import hashlib

import torch
from torch_sparse import SparseTensor


def digest(t):
    return hashlib.sha256(t.detach().cpu().contiguous().numpy().tobytes()).hexdigest()


def edge_keys(edges, n):
    return edges.min(dim=-1).values * n + edges.max(dim=-1).values


def contains(sorted_keys, keys):
    if not sorted_keys.numel():
        return torch.zeros_like(keys, dtype=torch.bool)
    idx = torch.searchsorted(sorted_keys, keys.contiguous()).clamp(max=sorted_keys.numel()-1)
    return sorted_keys[idx] == keys


def assert_absent(graph, target, n):
    if contains(edge_keys(graph, n).sort().values, edge_keys(target, n)).any():
        raise AssertionError("Target edge or reverse leaked into the message graph")


def adjacency(edges, n):
    return SparseTensor.from_edge_index(edges.t().contiguous(), sparse_sizes=(n, n)).to_symmetric()


def target_removed(train, selected, n):
    keep = torch.ones(len(train), dtype=torch.bool, device=train.device)
    keep[selected] = False
    visible = train[keep]
    assert_absent(visible, train[selected], n)
    return visible


def hide_edges(visible, n, seed, rate, pattern):
    gen = torch.Generator(device=visible.device).manual_seed(seed)
    draw = torch.rand(len(visible), generator=gen, device=visible.device)
    if pattern == "independent":
        hidden = draw < rate
    elif pattern == "fixed":
        hidden = torch.zeros_like(draw, dtype=torch.bool)
        hidden[draw.argsort()[:round(rate * len(visible))]] = True
    elif pattern == "degree":
        degree = torch.bincount(visible.flatten(), minlength=n)
        stratum = degree[visible].amax(-1).float().log2().long()
        hidden = torch.zeros_like(draw, dtype=torch.bool)
        for group in stratum.unique():
            rows = (stratum == group).nonzero().flatten()
            hidden[rows[draw[rows].argsort()[:round(rate * len(rows))]]] = True
    else:
        raise ValueError(pattern)
    return visible[~hidden], visible[hidden]


def oracle_labels(hidden, edges, candidates, n):
    """One observed incident edge remains; the other must be deliberately hidden."""
    u, v = edges
    b = torch.where(candidates.role == 0, v[:, None], u[:, None])
    keys = torch.minimum(b, candidates.node) * n + torch.maximum(b, candidates.node)
    return contains(edge_keys(hidden, n).sort().values, keys) & candidates.valid
