"""RESP-HN: controlled link-prediction harness for deletion-response hard negatives.

Self-contained NCN-style host + RESP_SET/RAW_SET heads.  All arms share the host,
data, splits, optimizer and evaluation; only the negative distribution and the
optional response head change.  Validation only; never reads test.
"""
import argparse, glob, json, os, sys, time
import numpy as np
import scipy.sparse as sp
import torch
from torch import nn
from torch.nn import functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
SNAP = os.path.dirname(HERE)
DATA = os.path.join(SNAP, 'DATASETS', 'citation')
OUT = os.path.join(HERE, 'resp_hn_runs')
DEV = 'cuda' if torch.cuda.is_available() else 'cpu'
sys.path.insert(0, HERE)
import event_ops as ev


def log(*a):
    print(*a, flush=True)


def set_seed(seed):
    np.random.seed(seed); torch.manual_seed(seed); torch.cuda.manual_seed_all(seed)


def load_data(ds):
    z = np.load(os.path.join(DATA, ds + '.npz'))
    return {k: z[k] for k in ('x', 'train', 'valid_pos', 'valid_neg')}


def keys_of(p, n):
    p = np.asarray(p).reshape(-1, 2)
    return np.minimum(p[:, 0], p[:, 1]).astype(np.int64) * n + np.maximum(p[:, 0], p[:, 1])


def build_graph(train, n):
    g = sp.csr_matrix((np.ones(2 * len(train), np.float32),
                       (np.r_[train[:, 0], train[:, 1]], np.r_[train[:, 1], train[:, 0]])),
                      shape=(n, n))
    g.sum_duplicates(); g.data[:] = 1; g.sort_indices()
    return g


def norm_adj(g, drop=0.0, rng=None):
    n = g.shape[0]
    coo = g.tocoo()
    rows, cols = coo.row, coo.col
    data = np.ones(len(rows), np.float32)
    if drop > 0 and rng is not None:
        keep = rng.rand(len(rows)) >= drop
        rows, cols, data = rows[keep], cols[keep], data[keep]
    deg = np.bincount(rows, minlength=n).astype(np.float32)
    dinv = 1.0 / np.sqrt(np.maximum(deg, 1.0) + 1.0)
    data = data * dinv[rows] * dinv[cols]
    sl = np.arange(n)
    rows = np.r_[rows, sl]; cols = np.r_[cols, sl]
    data = np.r_[data, dinv * dinv]
    idx = torch.as_tensor(np.stack((rows, cols)), dtype=torch.long, device=DEV)
    val = torch.as_tensor(data, dtype=torch.float32, device=DEV)
    return torch.sparse_coo_tensor(idx, val, (n, n)).coalesce()


def precompute_pair_stats(train, n, g):
    deg = np.asarray(g.sum(1)).ravel().astype(np.float64)
    invlog = np.where(deg > 1, 1.0 / np.log(np.maximum(deg, 2.0)), 0.0)
    invdeg = np.where(deg > 0, 1.0 / np.maximum(deg, 1.0), 0.0)
    CN = (g @ g).tocsr()
    AA = (g @ sp.diags(invlog) @ g).tocsr()
    RA = (g @ sp.diags(invdeg) @ g).tocsr()
    return deg, CN, AA, RA


def pair_features(pairs, deg, CN, AA, RA):
    u, v = pairs[:, 0], pairs[:, 1]
    cn = np.asarray(CN[u, v]).ravel().astype(np.float64)
    aa = np.asarray(AA[u, v]).ravel().astype(np.float64)
    ra = np.asarray(RA[u, v]).ravel().astype(np.float64)
    du, dv = deg[u], deg[v]
    feats = np.column_stack((np.log1p(cn), np.log1p(aa), np.log1p(ra),
                             np.log1p(du), np.log1p(dv), np.log1p(du + dv),
                             np.log1p(np.abs(du - dv)), cn / (np.minimum(du, dv) + 1.0)))
    return feats.astype(np.float32)


class GCN(nn.Module):
    def __init__(self, in_dim, hidden=256, dropout=0.25):
        super().__init__()
        self.lin1 = nn.Linear(in_dim, hidden)
        self.lin2 = nn.Linear(hidden, hidden)
        self.drop = nn.Dropout(dropout)
        self.act = nn.ReLU()

    def forward(self, x, adj):
        x = self.drop(x)
        x = self.act(torch.sparse.mm(adj, self.lin1(x)))
        x = self.drop(x)
        return torch.sparse.mm(adj, self.lin2(x))


class Host(nn.Module):
    def __init__(self, in_dim, pair_dim=8, hidden=256, dropout=0.25):
        super().__init__()
        self.gcn = GCN(in_dim, hidden, dropout)
        self.pair = nn.Sequential(nn.Linear(2 * hidden + 1 + pair_dim, 256), nn.ReLU(),
                                  nn.Dropout(dropout), nn.Linear(256, 64), nn.ReLU(),
                                  nn.Linear(64, 1))

    def forward(self, x, adj, pairs, pf):
        h = self.gcn(x, adj)
        u, v = pairs[:, 0], pairs[:, 1]
        hu, hv = h[u], h[v]
        cos = F.cosine_similarity(hu, hv, dim=1, eps=1e-8)
        z = torch.cat((hu * hv, (hu - hv).abs(), cos[:, None], pf), dim=1)
        return self.pair(z).flatten()


class RespHead(nn.Module):
    def __init__(self, hidden=16):
        super().__init__()
        self.input = nn.Linear(6, hidden)
        self.self_map = nn.Linear(hidden, hidden, bias=False)
        self.endpoint_map = nn.Linear(hidden, hidden, bias=False)
        self.shared_map = nn.Linear(hidden, hidden, bias=False)
        self.bias = nn.Parameter(torch.zeros(hidden))
        self.net = nn.Sequential(nn.Linear(2 * hidden, 8), nn.ReLU(), nn.Linear(8, 1))
        nn.init.zeros_(self.net[-1].weight); nn.init.zeros_(self.net[-1].bias)

    def forward(self, tok, pair_id, endpoint, common, B):
        z = torch.relu(self.input(tok))
        m = torch.zeros((2 * B, z.shape[1]), device=z.device, dtype=z.dtype)
        m.index_add_(0, pair_id * 2 + endpoint, z)
        cnt = torch.bincount(pair_id * 2 + endpoint, minlength=2 * B).to(z.dtype).clamp(min=1)
        m = m / cnt[:, None]
        csum = torch.zeros((B, z.shape[1]), device=z.device, dtype=z.dtype)
        csum.index_add_(0, pair_id[common], z[common])
        ccnt = torch.bincount(pair_id[common], minlength=B).to(z.dtype).clamp(min=1)
        ctx = csum / ccnt[:, None]
        g = torch.relu(self.self_map(z) + self.endpoint_map(m[pair_id * 2 + endpoint]) +
                       self.shared_map(ctx[pair_id] * common[:, None].to(z.dtype)) + self.bias)
        p = torch.zeros((2 * B, g.shape[1]), device=g.device, dtype=g.dtype)
        p.index_add_(0, pair_id * 2 + endpoint, g)
        p = (p / cnt[:, None]).reshape(B, 2, g.shape[1])
        feat = torch.cat((p.sum(1), (p[:, 0] - p[:, 1]).abs()), 1)
        return self.net(feat).flatten()


def event_tensors(values, offset, du, B):
    length = np.diff(offset)
    total = int(length.sum())
    pair_id = np.repeat(np.arange(B), length)
    start = np.repeat(offset[:-1], length)
    local = np.arange(total) - start
    endpoint = (local >= np.repeat(du, length)).astype(np.int64)
    common = values[:, 4] > 0.5
    return (torch.as_tensor(pair_id, dtype=torch.long, device=DEV),
            torch.as_tensor(endpoint, dtype=torch.long, device=DEV),
            torch.as_tensor(common, dtype=torch.bool, device=DEV), total)


def in_sorted(a, sorted_b):
    i = np.searchsorted(sorted_b, a)
    return (i < len(sorted_b)) & (sorted_b[np.clip(i, 0, len(sorted_b) - 1)] == a)


def safe_negatives(rng, n, train_keys_sorted, forbidden_keys_sorted, count):
    out = np.empty((0, 2), np.int64)
    for _ in range(100):
        need = count - len(out)
        if need <= 0: break
        cand = rng.randint(n, size=(max(8192, need + 8192), 2))
        cand = cand[cand[:, 0] != cand[:, 1]]
        kk = keys_of(cand, n)
        bad = in_sorted(kk, train_keys_sorted) | in_sorted(kk, forbidden_keys_sorted)
        out = np.r_[out, cand[~bad]]
    if len(out) < count:
        raise RuntimeError('NOT_ENOUGH_NEGATIVES')
    return out[:count]


def candidate_pool_for_positive(rng, u, v, g, n, train_set, valid_set, k):
    out = []
    for _ in range(80):
        if rng.rand() < 0.6:
            endpoint = u if rng.rand() < 0.5 else v
            nbrs = g.indices[g.indptr[endpoint]:g.indptr[endpoint + 1]]
            if len(nbrs) == 0: continue
            w = int(nbrs[rng.randint(len(nbrs))])
            nbrs2 = g.indices[g.indptr[w]:g.indptr[w + 1]]
            if len(nbrs2) == 0: continue
            z = int(nbrs2[rng.randint(len(nbrs2))])
            cand = (endpoint, z)
        else:
            z = int(rng.randint(n)); cand = (u, z)
        a, b = int(cand[0]), int(cand[1])
        if a == b: continue
        key = min(a, b) * n + max(a, b)
        if key in train_set or key in valid_set: continue
        out.append((a, b))
        if len(out) >= k: break
    while len(out) < k:
        a, b = rng.randint(n, size=2)
        if a == b: continue
        key = min(a, b) * n + max(a, b)
        if key in train_set or key in valid_set: continue
        out.append((a, b))
    # dedupe, then pad by cycling if the local neighbourhood is tiny
    seen = set(); uniq = []
    for p in out:
        q = (min(p), max(p))
        if q not in seen:
            seen.add(q); uniq.append(p)
    if not uniq:
        raise RuntimeError('EMPTY_CANDIDATE_POOL')
    while len(uniq) < k:
        uniq.append(uniq[len(uniq) % len(uniq)])
    return np.asarray(uniq[:k], np.int64)


def build_hard_candidates(ds, k=16):
    """Precompute response/CN/degree scores for a candidate pool per positive."""
    a = load_data(ds); n = len(a['x']); train = np.asarray(a['train'])
    vp = np.asarray(a['valid_pos']).reshape(-1, 2); vn = np.asarray(a['valid_neg']).reshape(-1, 2)
    g = build_graph(train, n)
    deg, CN, AA, RA = precompute_pair_stats(train, n, g)
    trk = set(keys_of(train, n).tolist()); vk = set(keys_of(np.r_[vp, vn], n).tolist())
    rng = np.random.RandomState(20261022)
    cand = []
    for i, (u, v) in enumerate(train):
        cand.append(candidate_pool_for_positive(rng, int(u), int(v), g, n, trk, vk, k))
        if (i + 1) % 2000 == 0: log('CAND', ds, i + 1, len(train))
    cand = np.asarray(cand)
    N, M, _ = cand.shape
    keys = keys_of(np.r_[train, cand.reshape(-1, 2)], n)
    x = a['x'].astype(np.float64); x /= np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-12)
    xx = sp.csr_matrix(x); S = g.dot(x); norm = np.linalg.norm(S, axis=1)
    h = ev.edge_dot(g.indptr, g.indices, xx.indptr, xx.indices, xx.data, S)
    du, length = ev.sizes(g.indptr, g.indices, keys, n)
    off = np.r_[0, np.cumsum(length)]
    vals = ev.tokens_only(g.indptr, g.indices, xx.indptr, xx.indices, xx.data, S, norm, h,
                          keys, n, off, du)
    resp = np.abs(vals[:, :2]).sum(1)
    pair_resp = np.zeros(len(keys), np.float64)
    np.add.at(pair_resp, np.repeat(np.arange(len(keys)), length), resp)
    pair_resp = pair_resp / np.maximum(length, 1)
    cn = np.asarray(CN[cand[:, :, 0].ravel(), cand[:, :, 1].ravel()]).ravel()
    dsum = (deg[cand[:, :, 0]] + deg[cand[:, :, 1]]).ravel()
    out = os.path.join(OUT, 'hardcand_%s.npz' % ds)
    os.makedirs(OUT, exist_ok=True)
    assert len(pair_resp) == N + N * M, (len(pair_resp), N, M, cand.shape)
    np.savez_compressed(out, positives=train, candidates=cand,
                        resp=pair_resp[N:].reshape(N, M),
                        cn=cn.reshape(N, M), deg=dsum.reshape(N, M),
                        meta=json.dumps(dict(seed=20261022, k=k, ds=ds)))
    log('HARDCAND_DONE', out, cand.shape)
    return out


def load_hardcand(ds):
    p = os.path.join(OUT, 'hardcand_%s.npz' % ds)
    if not os.path.exists(p):
        build_hard_candidates(ds)
    z = np.load(p, allow_pickle=True)
    return z['candidates'], z['resp'], z['cn'], z['deg']


def load_hard_pool(ds):
    p = os.path.join(HERE, 'hard_pool_%s.npz' % ds)
    if not os.path.exists(p):
        return None
    z = np.load(p, allow_pickle=True)
    return z['positive'], z['negative']


def load_strata_pool(ds):
    p = os.path.join(HERE, 'strata_pool_%s.npz' % ds)
    if not os.path.exists(p):
        return None
    z = np.load(p, allow_pickle=True)
    return z['positive'], z['negative']


def metrics(pos, neg):
    pos = np.asarray(pos).ravel(); neg = np.asarray(neg)
    ranks = 1 + (neg > pos[:, None]).sum(1) + 0.5 * (neg == pos[:, None]).sum(1)
    scores = np.r_[pos, neg.ravel()].astype(np.float64)
    labels = np.r_[np.ones(len(pos)), np.zeros(neg.size)]
    order = np.argsort(scores)
    sorted_labels = labels[order][::-1]
    tp = np.cumsum(sorted_labels)
    ap = float((tp / np.arange(1, len(scores) + 1) * sorted_labels).sum() / labels.sum())
    srt = np.argsort(scores); rk = np.empty(len(scores)); rk[srt] = np.arange(1, len(scores) + 1)
    auc = float((rk[labels == 1].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * neg.size))
    ce = float((np.logaddexp(0, scores) - labels * scores).mean())
    return dict(mrr=float((1.0 / ranks).mean()), ap=ap, auc=auc, ce=ce,
                hits10=float((ranks <= 10).mean()), hits20=float((ranks <= 20).mean()),
                mean_rank=float(ranks.mean()))


class Runner:
    def __init__(self, ds, seed, arm, epochs=100, batch=2048, lr_enc=0.0082, lr_head=0.0037,
                 edge_drop=0.25, hard_frac=0.5, rank_weight=0.0, tag='', test_mode=False, anneal_start=10**9):
        self.ds, self.seed, self.arm, self.epochs, self.batch = ds, seed, arm, epochs, batch
        self.lr_enc, self.lr_head, self.edge_drop, self.hard_frac = lr_enc, lr_head, edge_drop, hard_frac
        self.rank_weight = rank_weight
        self.tag = tag
        self.anneal_start = anneal_start
        self.epoch = 0
        self.a = load_data(ds); self.n = len(self.a['x'])
        self.train = np.asarray(self.a['train']); self.vp = np.asarray(self.a['valid_pos']).reshape(-1, 2)
        self.vn = np.asarray(self.a['valid_neg']).reshape(-1, 2)
        self.tp = self.tn = None
        if test_mode:
            zz = np.load(os.path.join(DATA, self.ds + '.npz'))
            if 'test_pos' in zz.files:
                self.tp = np.asarray(zz['test_pos']).reshape(-1, 2); self.tn = np.asarray(zz['test_neg']).reshape(-1, 20, 2)
            else:
                tz = np.load(os.path.join(DATA, 'test_%s.npz' % self.ds))
                self.tp = np.asarray(tz['test_pos']).reshape(-1, 2); self.tn = np.asarray(tz['test_neg']).reshape(-1, 20, 2)
        self.g = build_graph(self.train, self.n)
        self.deg, self.CN, self.AA, self.RA = precompute_pair_stats(self.train, self.n, self.g)
        self.trk = np.sort(keys_of(self.train, self.n))
        self.vk = np.sort(keys_of(np.r_[self.vp, self.vn], self.n))
        self.x = torch.as_tensor(self.a['x'], dtype=torch.float32, device=DEV)
        self.x_np = self.a['x'].astype(np.float64)
        self.x_np /= np.maximum(np.linalg.norm(self.x_np, axis=1, keepdims=True), 1e-12)
        self.xx = sp.csr_matrix(self.x_np)
        self.S = self.g.dot(self.x_np); self.norm = np.linalg.norm(self.S, axis=1)
        self.h = ev.edge_dot(self.g.indptr, self.g.indices, self.xx.indptr, self.xx.indices, self.xx.data, self.S)
        self.adj_eval = norm_adj(self.g, 0.0)
        self.hard = None
        if arm in ('RESP_SET', 'RAW_SET', 'RESP_HN', 'CN_HN', 'RAND_HN'):
            self._fit_token_stats()
        if arm in ('RESP_HN', 'CN_HN', 'RAND_HN', 'RESP_HN_M0'):
            self.hard = load_hardcand(ds)
        self.mix_train = None
        if arm == 'MIX_HN_M0':
            pth = os.path.join(HERE, 'mix_train_pool_%s.npz' % ds)
            self.mix_train = np.load(pth, allow_pickle=True)['negative']
        self.host = Host(self.a['x'].shape[1]).to(DEV)
        self.head = None
        if arm in ('RESP_SET', 'RAW_SET', 'RESP_HN', 'CN_HN', 'RAND_HN'):
            self.head = RespHead().to(DEV)
        self.opt = torch.optim.Adam([
            dict(params=self.host.parameters(), lr=lr_enc),
            dict(params=self.head.parameters() if self.head is not None else [], lr=lr_head),
        ])

    def _tokens(self, pairs):
        keys = keys_of(pairs, self.n)
        du, length = ev.sizes(self.g.indptr, self.g.indices, keys, self.n)
        off = np.r_[0, np.cumsum(length)]
        vals = ev.tokens_only(self.g.indptr, self.g.indices, self.xx.indptr, self.xx.indices,
                              self.xx.data, self.S, self.norm, self.h, keys, self.n, off, du)
        return vals, off, du

    def _fit_token_stats(self):
        neg = self.vn[:64]
        sample = np.r_[self.train, neg]
        vals, off, du = self._tokens(sample)
        length = np.diff(off)
        w = np.repeat(1.0 / np.maximum(length, 1), length)
        for name, cols in (('tok', [0, 1, 2, 3, 4, 5]), ('raw', [6, 7, 2, 3, 4, 5])):
            v = vals[:, cols].astype(np.float64)
            mu = (v * w[:, None]).sum(0) / w.sum()
            sd = np.sqrt(((v - mu) ** 2 * w[:, None]).sum(0) / w.sum())
            sd = np.maximum(sd, 1e-8)
            setattr(self, name + '_mu', torch.as_tensor(mu, dtype=torch.float32, device=DEV))
            setattr(self, name + '_sd', torch.as_tensor(sd, dtype=torch.float32, device=DEV))

    def _head_logits(self, pairs, vals, off, du):
        if self.head is None:
            return torch.zeros(len(pairs), device=DEV)
        cols = [0, 1, 2, 3, 4, 5] if self.arm != 'RAW_SET' else [6, 7, 2, 3, 4, 5]
        tok = torch.as_tensor(vals[:, cols], dtype=torch.float32, device=DEV)
        mu, sd = (self.tok_mu, self.tok_sd) if self.arm != 'RAW_SET' else (self.raw_mu, self.raw_sd)
        tok = (tok - mu) / sd
        pid, ep, common, total = event_tensors(vals, off, du, len(pairs))
        if total == 0:
            return torch.zeros(len(pairs), device=DEV)
        return self.head(tok, pid, ep, common, len(pairs))

    def _negatives(self, idx, rng):
        B = len(idx)
        if self.mix_train is not None and self.epoch < self.anneal_start:
            cols = rng.randint(self.mix_train.shape[1], size=B)
            return self.mix_train[idx, cols]
        if self.hard is None or rng.rand() > self.hard_frac:
            return safe_negatives(rng, self.n, self.trk, self.vk, B)
        cand, resp, cn, deg = self.hard
        c = cand[idx]
        if self.arm in ('RESP_HN', 'RESP_HN_M0'):
            sel = np.argmax(resp[idx], axis=1)
        elif self.arm == 'CN_HN':
            sel = np.argmax(cn[idx] + 1e-6 * resp[idx], axis=1)
        else:
            sel = rng.randint(c.shape[1], size=B)
        return c[np.arange(B), sel]

    def fit(self):
        rng = np.random.RandomState(20261022 + self.seed)
        N = len(self.train)
        hist = []
        start = time.time()
        for ep in range(1, self.epochs + 1):
            self.epoch = ep
            order = rng.permutation(N)
            losses = []
            for st in range(0, N, self.batch):
                idx = order[st:st + self.batch]
                pos = self.train[idx]
                neg = self._negatives(idx, rng)
                pairs = np.r_[pos, neg]
                labels = np.r_[np.ones(len(pos)), np.zeros(len(neg))].astype(np.float32)
                adj = norm_adj(self.g, self.edge_drop, rng) if self.edge_drop > 0 else self.adj_eval
                pf = pair_features(pairs, self.deg, self.CN, self.AA, self.RA)
                pf = torch.as_tensor(pf, dtype=torch.float32, device=DEV)
                logits = self.host(self.x, adj, torch.as_tensor(pairs, dtype=torch.long, device=DEV), pf)
                if self.head is not None:
                    vals, off, du = self._tokens(pairs)
                    logits = logits + self._head_logits(pairs, vals, off, du)
                loss = F.binary_cross_entropy_with_logits(logits, torch.as_tensor(labels, device=DEV))
                if self.rank_weight > 0:
                    lp = logits[:len(pos)]; ln = logits[len(pos):]
                    loss = loss + self.rank_weight * (-F.logsigmoid(lp - ln).mean())
                self.opt.zero_grad(set_to_none=True); loss.backward(); self.opt.step()
                losses.append(float(loss.detach()))
            hist.append(dict(epoch=ep, loss=float(np.mean(losses)), seconds=time.time() - start))
            if ep % 10 == 0 or ep == 1:
                log('EPOCH', self.ds, self.arm, self.seed, ep, hist[-1]['loss'], '%.1fs' % (time.time() - start))
        return hist

    @torch.no_grad()
    def predict(self, pos, neg):
        pos = np.asarray(pos).reshape(-1, 2); neg = np.asarray(neg).reshape(-1, 2)
        q = len(pos); k = len(neg) // q
        pairs = np.r_[pos, neg]
        pf = pair_features(pairs, self.deg, self.CN, self.AA, self.RA)
        pf = torch.as_tensor(pf, dtype=torch.float32, device=DEV)
        logits = self.host(self.x, self.adj_eval, torch.as_tensor(pairs, dtype=torch.long, device=DEV), pf)
        if self.head is not None:
            vals, off, du = self._tokens(pairs)
            logits = logits + self._head_logits(pairs, vals, off, du)
        s = logits.cpu().numpy()
        return s[:q], s[q:].reshape(q, k)

    def evaluate(self, pos, neg):
        ps, ns = self.predict(pos, neg)
        return metrics(ps, ns)

    def run(self):
        hist = self.fit()
        rp, rn = self.predict(self.vp, self.vn)
        random_m = metrics(rp, rn)
        hard = load_hard_pool(self.ds)
        hp = hn = None
        hard_m = None
        if hard is not None:
            hp, hn = self.predict(hard[0], hard[1])
            hard_m = metrics(hp, hn)
        strata = load_strata_pool(self.ds)
        sp = sn = None
        strata_m = None
        if strata is not None:
            sp, sn = self.predict(strata[0], strata[1])
            strata_m = metrics(sp, sn)
        mix_scores = {}
        mix_metrics = {}
        for path in sorted(glob.glob(os.path.join(HERE, 'mix_pool_%s_*.npz' % self.ds))):
            name = os.path.basename(path).replace('mix_pool_%s_' % self.ds, '').replace('.npz', '')
            zz = np.load(path, allow_pickle=True)
            mp, mn = self.predict(zz['positive'], zz['negative'])
            mix_scores[name] = (mp, mn)
            mix_metrics[name] = metrics(mp, mn)
        res = dict(dataset=self.ds, seed=self.seed, arm=self.arm, epochs=self.epochs,
                   random=random_m, hard=hard_m, strata=strata_m, mix=mix_metrics, history=hist, test_opened=False, tag=self.tag,
                   hard_frac=self.hard_frac, edge_drop=self.edge_drop, rank_weight=self.rank_weight,
                   host_params=sum(p.numel() for p in self.host.parameters()),
                   head_params=sum(p.numel() for p in self.head.parameters()) if self.head else 0)
        d = os.path.join(OUT, self.ds, self.arm + (('_' + self.tag) if self.tag else ''), 'seed%d' % self.seed)
        os.makedirs(d, exist_ok=True)
        payload = dict(random_pos=rp, random_neg=rn)
        if hp is not None:
            payload.update(hard_pos=hp, hard_neg=hn)
        if sp is not None:
            payload.update(strata_pos=sp, strata_neg=sn)
        for name, (mp, mn) in mix_scores.items():
            payload['mix_%s_pos' % name] = mp
            payload['mix_%s_neg' % name] = mn
        if self.tp is not None:
            tp_sc, tn_sc = self.predict(self.tp, self.tn)
            test_m = metrics(tp_sc, tn_sc); res['test_random'] = test_m; res['test_opened'] = True
            payload['test_random_pos'] = tp_sc; payload['test_random_neg'] = tn_sc
            test_mix = {}
            for path in sorted(glob.glob(os.path.join(HERE, 'test_mix_pool_%s_*.npz' % self.ds))):
                name = os.path.basename(path).replace('test_mix_pool_%s_' % self.ds, '').replace('.npz', '')
                zz = np.load(path, allow_pickle=True)
                mp, mn = self.predict(zz['positive'], zz['negative'])
                test_mix[name] = metrics(mp, mn)
                payload['test_mix_%s_pos' % name] = mp; payload['test_mix_%s_neg' % name] = mn
            res['test_mix'] = test_mix
        np.savez_compressed(os.path.join(d, 'scores.npz'), **payload)
        with open(os.path.join(d, 'result.json'), 'w') as f: json.dump(res, f, indent=2)
        log('RESULT', json.dumps(res))
        return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['build_hard', 'run'])
    ap.add_argument('--ds', default='citeseer')
    ap.add_argument('--arm', default='M0')
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--epochs', type=int, default=100)
    ap.add_argument('--batch', type=int, default=2048)
    ap.add_argument('--hard_frac', type=float, default=0.5)
    ap.add_argument('--edge_drop', type=float, default=0.25)
    ap.add_argument('--rank_weight', type=float, default=0.0)
    ap.add_argument('--tag', default='')
    ap.add_argument('--test', action='store_true')
    ap.add_argument('--anneal_start', type=int, default=10**9)
    z = ap.parse_args()
    if z.cmd == 'build_hard':
        build_hard_candidates(z.ds)
    else:
        set_seed(z.seed)
        Runner(z.ds, z.seed, z.arm, z.epochs, z.batch, hard_frac=z.hard_frac, edge_drop=z.edge_drop, rank_weight=z.rank_weight, tag=z.tag, test_mode=z.test, anneal_start=z.anneal_start).run()


if __name__ == '__main__':
    main()
