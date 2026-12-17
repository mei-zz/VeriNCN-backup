"""Link-MoE-style router swap over frozen B3 experts.

Prepare per-dataset gate features once, then run 10 seeds per dataset. Only the
routing weights are trained; the NCNC host and R/G/P experts are frozen.
Validation only; test is never opened.
"""
import argparse
import hashlib
import json
import os
import random
import sys
import time
from pathlib import Path

import numpy as np
import scipy.sparse as sp
import torch
import torch.nn as nn
import torch.nn.functional as F
from numba import njit, prange
from sklearn.metrics import average_precision_score, roc_auc_score

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BUDGET = ROOT / 'BUDGET20_20261017'
DATA = ROOT / 'result/PAPER_FINAL_EXPERIMENTS/runtime/dsr32/data/FINAL'
CTX = ROOT / 'result/PAPER_FINAL_EXPERIMENTS/runtime/dsr32/router_features/FINAL'
CACHE = HERE / 'cache'
OUT = HERE / 'results'
for p in (CACHE, OUT):
    p.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(BUDGET))
import budget20_common as b  # noqa: E402
f = b.f  # frozen formal common

DATASETS = ('cora', 'pubmed', 'citeseer')
SEEDS = tuple(range(10))
BATCH = 2048
MAX_EPOCHS = 300
PATIENCE = 30
STRUCT_NAMES = ('cn', 'aa', 'ra', 'deg_u', 'deg_v', 'deg_sum', 'deg_diff',
                'p3', 'p4', 'token_count', 'support', 'sp_proxy')
PAIR_NAMES = ('dot', 'cos', 'l1', 'l2', 'prod_mean', 'prod_std', 'prod_max',
              'prod_min', 'overlap', 'jaccard')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def canon(pairs):
    p = np.asarray(pairs, dtype=np.int64).reshape(-1, 2)
    return np.sort(p, axis=1)


def unique_pairs(pairs):
    return np.unique(canon(pairs), axis=0)


def key_of(pairs, n):
    p = canon(pairs)
    return p[:, 0] * n + p[:, 1]


@njit(cache=True, parallel=True)
def _cn_aa_ra(indptr, indices, degree, u, v):
    m = len(u)
    cn = np.zeros(m, np.float64)
    aa = np.zeros(m, np.float64)
    ra = np.zeros(m, np.float64)
    for i in prange(m):
        a = u[i]
        c = v[i]
        ia = indptr[a]
        ib = indptr[c]
        ja = indptr[a + 1]
        jb = indptr[c + 1]
        while ia < ja and ib < jb:
            x = indices[ia]
            y = indices[ib]
            if x == y:
                cn[i] += 1.0
                d = degree[x]
                aa[i] += 1.0 / np.log(d + 1.0) if d > 0 else 0.0
                ra[i] += 1.0 / d if d > 0 else 0.0
                ia += 1
                ib += 1
            elif x < y:
                ia += 1
            else:
                ib += 1
    return cn, aa, ra


def pair_summary(x, pairs, chunk=4096):
    x = np.asarray(x, dtype=np.float32)
    out = np.empty((len(pairs), len(PAIR_NAMES)), dtype=np.float32)
    for start in range(0, len(pairs), chunk):
        p = pairs[start:start + chunk]
        xu = x[p[:, 0]]
        xv = x[p[:, 1]]
        dot = (xu * xv).sum(1)
        nu = np.linalg.norm(xu, axis=1)
        nv = np.linalg.norm(xv, axis=1)
        out[start:start + len(p), 0] = dot
        out[start:start + len(p), 1] = dot / (nu * nv + 1e-8)
        out[start:start + len(p), 2] = np.abs(xu - xv).sum(1)
        out[start:start + len(p), 3] = np.sqrt(((xu - xv) ** 2).sum(1))
        prod = xu * xv
        out[start:start + len(p), 4] = prod.mean(1)
        out[start:start + len(p), 5] = prod.std(1)
        out[start:start + len(p), 6] = prod.max(1)
        out[start:start + len(p), 7] = prod.min(1)
        overlap = ((xu > 0) & (xv > 0)).sum(1)
        union = ((xu > 0) | (xv > 0)).sum(1)
        out[start:start + len(p), 8] = overlap
        out[start:start + len(p), 9] = overlap / (union + 1)
    return out


def build_struct(ds, pool_pairs, valid_pairs):
    a = f.inputs('FINAL', ds)
    n = len(a['x'])
    train = np.asarray(a['train'], dtype=np.int64)
    rows = np.r_[train[:, 0], train[:, 1]]
    cols = np.r_[train[:, 1], train[:, 0]]
    A = sp.csr_matrix((np.ones(len(rows), dtype=np.float32), (rows, cols)), shape=(n, n))
    A.sum_duplicates()
    A.data[:] = 1.0
    A.sort_indices()
    degree = np.asarray(A.sum(1)).ravel()
    with np.load(DATA / ds / 'train_features.npz', allow_pickle=False) as z:
        train_keys = z['keys'].copy()
    with np.load(CTX / ds / 'train_context_raw.npz', allow_pickle=False) as z:
        assert np.array_equal(z['keys'], train_keys)
        tr_fields = {k: z[k].copy() for k in ('degree_u', 'degree_v', 'P3', 'P4', 'token_count', 'support')}
    with np.load(DATA / ds / 'valid_features.npz', allow_pickle=False) as z:
        valid_keys = z['keys'].copy()
    with np.load(CTX / ds / 'valid_context_raw.npz', allow_pickle=False) as z:
        assert np.array_equal(z['keys'], valid_keys)
        va_fields = {k: z[k].copy() for k in ('degree_u', 'degree_v', 'P3', 'P4', 'token_count', 'support')}

    def one(pairs, keys, fields):
        pk = key_of(pairs, n)
        ix = np.searchsorted(keys, pk)
        assert np.all(ix < len(keys)) and np.array_equal(keys[ix], pk), (ds, 'MISSING_STRUCT')
        cn, aa, ra = _cn_aa_ra(A.indptr, A.indices, degree.astype(np.float64),
                              pairs[:, 0].astype(np.int64), pairs[:, 1].astype(np.int64))
        du = fields['degree_u'][ix].astype(np.float64)
        dv = fields['degree_v'][ix].astype(np.float64)
        p3 = fields['P3'][ix].astype(np.float64)
        p4 = fields['P4'][ix].astype(np.float64)
        tc = fields['token_count'][ix].astype(np.float64)
        sup = fields['support'][ix].astype(np.float64)
        sp_proxy = np.where(cn > 0, 2.0, np.where(p3 > 0, 3.0, np.where(p4 > 0, 4.0, 5.0)))
        mat = np.column_stack((
            np.log1p(cn), np.log1p(aa), np.log1p(ra),
            np.log1p(du), np.log1p(dv), np.log1p(du + dv), np.log1p(np.abs(du - dv)),
            np.log1p(p3), np.log1p(p4), np.log1p(tc), np.log1p(sup), sp_proxy,
        )).astype(np.float32)
        return mat

    return one(pool_pairs, train_keys, tr_fields), one(valid_pairs, valid_keys, va_fields)


def prepare(ds):
    t0 = time.perf_counter()
    cache = CACHE / (ds + '_gate_features.npz')
    if cache.exists():
        with np.load(cache, allow_pickle=False) as z:
            return dict(state='EXISTS', dataset=ds, path=str(cache), sha256=sha(cache),
                        pool=int(len(z['pool_labels'])), valid=int(len(z['valid_pairs'])))
    a = f.inputs('FINAL', ds)
    n = len(a['x'])
    train = unique_pairs(a['train'])
    neg = unique_pairs(np.load(DATA / ds / 'negatives_seed0.npy', mmap_mode='r')[0])
    train_keys = set(key_of(train, n).tolist())
    neg = neg[~np.isin(key_of(neg, n), list(train_keys))]
    pool_pairs = np.concatenate((train, neg), 0)
    pool_keys = key_of(pool_pairs, n)
    order = np.argsort(pool_keys, kind='stable')
    pool_pairs = pool_pairs[order]
    pool_keys = pool_keys[order]
    pool_labels = np.zeros(len(pool_pairs), np.float32)
    pool_labels[np.isin(pool_keys, key_of(train, n))] = 1.0
    is_val = np.zeros(len(pool_pairs), bool)
    for label in (0.0, 1.0):
        idx = np.flatnonzero(pool_labels == label)
        rng = np.random.RandomState(20261018 + int(label))
        perm = rng.permutation(len(idx))
        is_val[idx[perm[:max(1, int(0.10 * len(idx)))]]] = True
    valid_pos = np.asarray(a['valid_pos'], dtype=np.int64).reshape(-1, 2)
    valid_neg = np.asarray(a['valid_neg'], dtype=np.int64)  # (q, 20, 2)
    valid_pairs = np.concatenate((valid_pos, valid_neg.reshape(-1, 2)), 0)
    pool_struct, valid_struct = build_struct(ds, pool_pairs, valid_pairs)
    pool_pair = pair_summary(a['x'], pool_pairs)
    valid_pair = pair_summary(a['x'], valid_pairs)
    np.savez_compressed(
        cache,
        pool_pairs=pool_pairs, pool_labels=pool_labels, pool_is_val=is_val,
        pool_struct=pool_struct, pool_pair=pool_pair,
        valid_pairs=valid_pairs, valid_pos=valid_pos, valid_neg=valid_neg,
        valid_struct=valid_struct, valid_pair=valid_pair,
        struct_names=np.array(STRUCT_NAMES), pair_names=np.array(PAIR_NAMES),
    )
    return dict(state='COMPLETE', dataset=ds, path=str(cache), sha256=sha(cache),
                pool=int(len(pool_pairs)), valid=int(len(valid_pairs)),
                positives=int(pool_labels.sum()), negatives=int((1 - pool_labels).sum()),
                gate_train=int((~is_val).sum()), gate_val=int(is_val.sum()),
                seconds=time.perf_counter() - t0, test_accessed=False)


class DSRLikeGate(nn.Module):
    def __init__(self, in_dim=6, hidden=8):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(in_dim, hidden), nn.ReLU(), nn.Linear(hidden, 3))
        nn.init.zeros_(self.net[2].weight)
        nn.init.zeros_(self.net[2].bias)

    def forward(self, x):
        return torch.softmax(self.net(x), dim=1)


class LinkMoEGate(nn.Module):
    def __init__(self, pair_dim, struct_dim, hf=16, hs=16, hidden=16):
        super().__init__()
        self.feat = nn.Sequential(nn.Linear(pair_dim, hf), nn.ReLU(),
                                  nn.Linear(hf, hf), nn.ReLU())
        self.struct = nn.Sequential(nn.Linear(struct_dim, hs), nn.ReLU(),
                                    nn.Linear(hs, hs), nn.ReLU())
        self.score = nn.Sequential(nn.Linear(hf + hs, hidden), nn.ReLU(),
                                   nn.Linear(hidden, 3))
        nn.init.zeros_(self.score[2].weight)
        nn.init.zeros_(self.score[2].bias)

    def forward(self, pair, struct):
        return torch.softmax(self.score(torch.cat((self.feat(pair), self.struct(struct)), 1)), 1)


class GlobalGate(nn.Module):
    def __init__(self):
        super().__init__()
        self.logits = nn.Parameter(torch.zeros(3))

    def forward(self, ref):
        return torch.softmax(self.logits, 0).unsqueeze(0).expand(len(ref), 3)


def select(inputs, idx):
    if inputs is None:
        return None
    if isinstance(inputs, tuple):
        return tuple(x[idx] for x in inputs)
    return inputs[idx]


def gate_weights(gate, inputs, ref):
    if inputs is None:
        return gate(ref)
    if isinstance(inputs, tuple):
        return gate(*[x for x in inputs])
    return gate(inputs)


def fit_standardize(train, *others):
    mu = train.mean(0)
    sd = train.std(0)
    sd[sd < 1e-6] = 1.0
    return [(x - mu) / sd for x in (train, *others)]


def train_gate(gate, inputs, host, res, labels, is_val, lr, seed, neg_weight=10.0):
    torch.manual_seed(seed)
    device = host.device
    train_idx = torch.as_tensor(np.flatnonzero(~is_val), device=device)
    val_idx = torch.as_tensor(np.flatnonzero(is_val), device=device)
    pos_tr = train_idx[labels[train_idx] > 0.5]
    neg_tr = train_idx[labels[train_idx] < 0.5]
    pos_va = val_idx[labels[val_idx] > 0.5]
    neg_va = val_idx[labels[val_idx] < 0.5]
    opt = torch.optim.Adam(gate.parameters(), lr=lr, weight_decay=0.0)
    best = float('inf')
    best_state = None
    wait = 0
    history = []
    for epoch in range(1, MAX_EPOCHS + 1):
        gate.train()
        pp = pos_tr[torch.randperm(len(pos_tr), device=device)]
        nn_ = neg_tr[torch.randperm(len(neg_tr), device=device)]
        nb = min((len(pp) + BATCH - 1) // BATCH, (len(nn_) + BATCH - 1) // BATCH)
        total = 0.0
        seen = 0
        for k in range(nb):
            pi = pp[k * BATCH:(k + 1) * BATCH]
            ni = nn_[k * BATCH:(k + 1) * BATCH]
            if len(pi) == 0 or len(ni) == 0:
                continue
            opt.zero_grad(set_to_none=True)
            wi = gate_weights(gate, select(inputs, pi), host[pi])
            lp = host[pi] + (wi * res[pi]).sum(1)
            wn = gate_weights(gate, select(inputs, ni), host[ni])
            ln = host[ni] + (wn * res[ni]).sum(1)
            loss = (F.binary_cross_entropy_with_logits(lp, torch.ones_like(lp))
                    + neg_weight * F.binary_cross_entropy_with_logits(ln, torch.zeros_like(ln)))
            loss.backward()
            opt.step()
            total += float(loss) * (len(pi) + len(ni))
            seen += len(pi) + len(ni)
        gate.eval()
        with torch.no_grad():
            wp = gate_weights(gate, select(inputs, pos_va), host[pos_va])
            lp = host[pos_va] + (wp * res[pos_va]).sum(1)
            wn = gate_weights(gate, select(inputs, neg_va), host[neg_va])
            ln = host[neg_va] + (wn * res[neg_va]).sum(1)
            vl = (F.binary_cross_entropy_with_logits(lp, torch.ones_like(lp))
                  + neg_weight * F.binary_cross_entropy_with_logits(ln, torch.zeros_like(ln)))
        vl = float(vl)
        history.append(dict(epoch=epoch, train_loss=total / max(seen, 1), val_loss=vl))
        if vl < best - 1e-6:
            best = vl
            best_state = {k: t.detach().clone() for k, t in gate.state_dict().items()}
            wait = 0
        else:
            wait += 1
            if wait >= PATIENCE:
                break
    if best_state is not None:
        gate.load_state_dict(best_state)
    gate.eval()
    return gate, history, best


def ranking_metrics(ps, ns):
    rank = 1.0 + 0.5 * ((ns >= ps[:, None]).sum(1) + (ns > ps[:, None]).sum(1))
    scores = np.r_[ps, ns.ravel()].astype(np.float64)
    labels = np.r_[np.ones(len(ps)), np.zeros(ns.size)]
    return dict(mrr=float(np.mean(1.0 / rank)),
                hits10=float(np.mean(rank <= 10)),
                hits20=float(np.mean(rank <= 20)),
                ce=float((np.logaddexp(0, scores) - labels * scores).mean()),
                auc=float(roc_auc_score(labels, scores)),
                ap=float(average_precision_score(labels, scores)))


def weights_diag(w):
    w = np.asarray(w, dtype=np.float64)
    return dict(mean_max=float(w.max(1).mean()), std_max=float(w.max(1).std()),
                mean_std=float(w.std(1).mean()),
                mean_entropy=float((-(w * np.log(w + 1e-12)).sum(1)).mean()),
                mean_weights=[float(x) for x in w.mean(0)])


def load_base(ds, seed):
    v, model, pred, opt, data, tr, scope, a, stores, audit = b.make(ds, seed, 'B3')
    ckpt = BUDGET / 'training' / ds / ('seed_' + str(seed)) / 'B3' / 'final.pt'
    state = torch.load(ckpt, map_location='cuda', weights_only=True)
    model.load_state_dict(state['model'])
    pred.load_state_dict(state['predictor'])
    model.eval()
    pred.eval()
    return v, model, pred, data, a, stores, ckpt


@torch.no_grad()
def extract(pred, h, data, stores, pairs, split):
    store = stores[split]
    pred.set_store(store)
    host = []
    res = []
    ctx = []
    for start in range(0, len(pairs), 4096):
        p = pairs[start:start + 4096]
        t = torch.as_tensor(p, dtype=torch.long, device='cuda')
        e = t.T
        host.append(pred.base(h, data.adj_t, e).flatten())
        res.append(torch.stack([br(e.T) for br in pred.branches], 1))
        ctx.append(store.context[store.lookup(t)])
    return (torch.cat(host).cpu().numpy(), torch.cat(res).cpu().numpy(),
            torch.cat(ctx).cpu().numpy())


def run(ds, seed, force=False):
    dest = OUT / ds / ('seed_' + str(seed))
    dest.mkdir(parents=True, exist_ok=True)
    if (dest / 'result.json').exists() and not force:
        return json.loads((dest / 'result.json').read_text(encoding='utf8'))
    t0 = time.perf_counter()
    with np.load(CACHE / (ds + '_gate_features.npz'), allow_pickle=False) as z:
        pool_pairs = z['pool_pairs'].copy()
        pool_labels = z['pool_labels'].copy()
        pool_is_val = z['pool_is_val'].copy()
        pool_struct = z['pool_struct'].copy()
        pool_pair = z['pool_pair'].copy()
        valid_pairs = z['valid_pairs'].copy()
        valid_pos = z['valid_pos'].copy()
        valid_neg = z['valid_neg'].copy()
        valid_struct = z['valid_struct'].copy()
        valid_pair = z['valid_pair'].copy()
    v, model, pred, data, a, stores, ckpt = load_base(ds, seed)
    h = model(data.x, data.adj_t)
    host_p, res_p, ctx_p = extract(pred, h, data, stores, pool_pairs, 'train')
    host_v, res_v, ctx_v = extract(pred, h, data, stores, valid_pairs, 'valid')
    del model, pred, data, stores, a, h
    torch.cuda.empty_cache()

    dev = 'cuda'
    host_p = torch.as_tensor(host_p, dtype=torch.float32, device=dev)
    res_p = torch.as_tensor(res_p, dtype=torch.float32, device=dev)
    ctx_p = torch.as_tensor(ctx_p, dtype=torch.float32, device=dev)
    host_v = torch.as_tensor(host_v, dtype=torch.float32, device=dev)
    res_v = torch.as_tensor(res_v, dtype=torch.float32, device=dev)
    ctx_v = torch.as_tensor(ctx_v, dtype=torch.float32, device=dev)
    y = torch.as_tensor(pool_labels, dtype=torch.float32, device=dev)
    is_val = pool_is_val

    pair_tr, pair_va, pair_v = fit_standardize(
        torch.as_tensor(pool_pair[~is_val], device=dev),
        torch.as_tensor(pool_pair[is_val], device=dev),
        torch.as_tensor(valid_pair, device=dev))
    struct_tr, struct_va, struct_v = fit_standardize(
        torch.as_tensor(pool_struct[~is_val], device=dev),
        torch.as_tensor(pool_struct[is_val], device=dev),
        torch.as_tensor(valid_struct, device=dev))
    # Build split-aligned LM inputs.
    pair_all = torch.empty_like(torch.as_tensor(pool_pair, device=dev))
    struct_all = torch.empty_like(torch.as_tensor(pool_struct, device=dev))
    mask_tr = torch.as_tensor(~is_val, device=dev)
    pair_all[mask_tr] = pair_tr
    pair_all[~mask_tr] = pair_va
    struct_all[mask_tr] = struct_tr
    struct_all[~mask_tr] = struct_va
    lm_pool = (pair_all, struct_all)
    lm_valid = (pair_v, struct_v)

    ref = np.load(BUDGET / 'training' / ds / ('seed_' + str(seed)) / 'B3' / 'validation_scores_epoch20.npz')
    ps_ref = ref['positive'].astype(np.float64)
    ns_ref = ref['negative'].astype(np.float64)
    assert ps_ref.shape[0] == len(valid_pos) and ns_ref.shape == valid_neg.shape[:2]

    arms = {}
    scores = {}
    gates = {}

    def evaluate(name, logits, w=None):
        lv = np.asarray(logits, dtype=np.float64)
        q = len(valid_pos)
        ps = lv[:q]
        ns = lv[q:].reshape(q, 20)
        m = ranking_metrics(ps, ns)
        arms[name] = dict(metrics=m, params=int(sum(p.numel() for p in gates[name].parameters())) if name in gates else 0,
                          weights=weights_diag(w) if w is not None else None)
        scores[name] = (ps, ns)
        if w is not None:
            np.savez_compressed(dest / ('validation_scores_' + name + '.npz'),
                                positive=ps, negative=ns, weights=np.asarray(w))
        else:
            np.savez_compressed(dest / ('validation_scores_' + name + '.npz'),
                                positive=ps, negative=ns)
        if name in gates:
            torch.save(gates[name].state_dict(), dest / ('gate_' + name + '.pt'))

    evaluate('HOST', host_v.cpu().numpy())
    evaluate('DSR_JOINT', np.r_[ps_ref, ns_ref.ravel()])
    wfix = np.full((len(valid_pairs), 3), 1 / 3, dtype=np.float32)
    evaluate('FIXED', (host_v + res_v.mean(1)).cpu().numpy(), wfix)
    for i, name in enumerate(('R_ONLY', 'G_ONLY', 'P_ONLY')):
        evaluate(name, (host_v + res_v[:, i]).cpu().numpy())

    # GLOBAL
    g = GlobalGate().to(dev)
    gates['GLOBAL'] = g
    g, hist_g, best_g = train_gate(g, None, host_p, res_p, y, is_val, 1e-2, 20261018 + seed)
    with torch.no_grad():
        wv = gate_weights(g, None, host_v)
        evaluate('GLOBAL', (host_v + (wv * res_v).sum(1)).cpu().numpy(), wv.cpu().numpy())
    arms['GLOBAL']['gate_training'] = dict(best_val_loss=best_g, epochs=len(hist_g))

    # DSR_POSTHOC
    g = DSRLikeGate(6, 8).to(dev)
    gates['DSR_POSTHOC'] = g
    g, hist_d, best_d = train_gate(g, ctx_p, host_p, res_p, y, is_val, 1e-3, 20261018 + seed)
    with torch.no_grad():
        wv = gate_weights(g, ctx_v, host_v)
        evaluate('DSR_POSTHOC', (host_v + (wv * res_v).sum(1)).cpu().numpy(), wv.cpu().numpy())
    arms['DSR_POSTHOC']['gate_training'] = dict(best_val_loss=best_d, epochs=len(hist_d))

    # Balanced-loss DSR router: isolates the loss from the rich Link-MoE inputs.
    g = DSRLikeGate(6, 8).to(dev)
    gates['DSR_POSTHOC_BAL'] = g
    g, hist_db, best_db = train_gate(g, ctx_p, host_p, res_p, y, is_val, 1e-3, 20261018 + seed, 1.0)
    with torch.no_grad():
        wv = gate_weights(g, ctx_v, host_v)
        evaluate('DSR_POSTHOC_BAL', (host_v + (wv * res_v).sum(1)).cpu().numpy(), wv.cpu().numpy())
    arms['DSR_POSTHOC_BAL']['gate_training'] = dict(best_val_loss=best_db, epochs=len(hist_db), neg_weight=1.0)

    # LM_GATE_S / LM_GATE_W / balanced-loss and capacity diagnostics
    for name, hf, hs, hidden, nw in (
            ('LM_GATE_S', 4, 4, 4, 10.0),
            ('LM_GATE_W', 16, 16, 16, 10.0),
            ('LM_GATE_S_BAL', 4, 4, 4, 1.0),
            ('LM_GATE_W_BAL', 16, 16, 16, 1.0)):
        g = LinkMoEGate(pair_all.shape[1], struct_all.shape[1], hf, hs, hidden).to(dev)
        gates[name] = g
        g, hist, best = train_gate(g, lm_pool, host_p, res_p, y, is_val, 1e-3, 20261018 + seed, nw)
        with torch.no_grad():
            wv = gate_weights(g, lm_valid, host_v)
            evaluate(name, (host_v + (wv * res_v).sum(1)).cpu().numpy(), wv.cpu().numpy())
        arms[name]['gate_training'] = dict(best_val_loss=best, epochs=len(hist), neg_weight=nw)

    rv = res_v.cpu().numpy()
    corr = np.corrcoef(rv.T).tolist() if len(rv) > 2 else None
    result = dict(state='COMPLETE', dataset=ds, seed=seed, checkpoint=str(ckpt),
                  checkpoint_sha256=sha(ckpt), feature_cache=sha(CACHE / (ds + '_gate_features.npz')),
                  arms=arms, expert_residual_corr=corr,
                  expert_residual_std=[float(x) for x in rv.std(0)],
                  test_accessed=False,
                  gate_training=dict(batch=BATCH, max_epochs=MAX_EPOCHS, patience=PATIENCE,
                                     negatives='first frozen 5-epoch schedule',
                                     split='fixed 90/10 by label, same pool all seeds'),
                  seconds=time.perf_counter() - t0)
    (dest / 'result.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    return result


def run_all(ds, force=False):
    for seed in SEEDS:
        print('RUN', ds, seed, flush=True)
        print(json.dumps(run(ds, seed, force), indent=2), flush=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('command', choices=('prepare', 'run', 'run-all'))
    ap.add_argument('--dataset', required=True, choices=DATASETS)
    ap.add_argument('--seed', type=int, default=0, choices=SEEDS)
    ap.add_argument('--force', action='store_true')
    args = ap.parse_args()
    if args.command == 'prepare':
        print(json.dumps(prepare(args.dataset), indent=2))
    elif args.command == 'run':
        print(json.dumps(run(args.dataset, args.seed, args.force), indent=2))
    else:
        run_all(args.dataset, args.force)
