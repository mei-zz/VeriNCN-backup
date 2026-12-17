"""External baseline: 2-layer GCN with dot-product link decoder.

Same data/splits/pools as the LCN experiments; scores are saved so LCN can be
applied post-hoc.  No test arrays.
"""
import argparse, glob, json, os, time
import numpy as np
import scipy.sparse as sp
import torch
from torch import nn
from torch.nn import functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
SNAP = os.path.dirname(HERE)
DATA = os.path.join(SNAP, 'DATASETS', 'citation')
OUT = os.path.join(HERE, 'external_runs')
DEV = 'cuda' if torch.cuda.is_available() else 'cpu'


def load(ds):
    z = np.load(os.path.join(DATA, ds + '.npz'))
    x = np.asarray(z['x'], dtype=np.float32)
    rs = x.sum(1, keepdims=True); rs[rs == 0] = 1
    return {'x': x / rs, 'train': z['train'], 'valid_pos': z['valid_pos'], 'valid_neg': z['valid_neg']}


def build_graph(train, n):
    g = sp.csr_matrix((np.ones(2 * len(train), np.float32),
                       (np.r_[train[:, 0], train[:, 1]], np.r_[train[:, 1], train[:, 0]])), shape=(n, n))
    g.sum_duplicates(); g.data[:] = 1; g.sort_indices()
    return g


def norm_adj(g, drop=0.0, rng=None):
    n = g.shape[0]; coo = g.tocoo(); rows, cols = coo.row, coo.col; data = np.ones(len(rows), np.float32)
    if drop > 0 and rng is not None:
        keep = rng.rand(len(rows)) >= drop; rows, cols, data = rows[keep], cols[keep], data[keep]
    deg = np.bincount(rows, minlength=n).astype(np.float32); dinv = 1 / np.sqrt(np.maximum(deg, 1) + 1)
    data = data * dinv[rows] * dinv[cols]; sl = np.arange(n)
    rows = np.r_[rows, sl]; cols = np.r_[cols, sl]; data = np.r_[data, dinv * dinv]
    idx = torch.as_tensor(np.stack((rows, cols)), dtype=torch.long, device=DEV)
    return torch.sparse_coo_tensor(idx, torch.as_tensor(data, device=DEV), (n, n)).coalesce()


class GCN(nn.Module):
    def __init__(self, in_dim, hidden=64, dropout=0.5, layers=2):
        super().__init__(); self.lin1 = nn.Linear(in_dim, hidden); self.lin2 = nn.Linear(hidden, hidden)
        self.drop = nn.Dropout(dropout); self.layers = layers
    def forward(self, x, adj):
        x = self.drop(x); x = torch.relu(torch.sparse.mm(adj, self.lin1(x)))
        if self.layers == 1:
            return x
        x = self.drop(x)
        return torch.sparse.mm(adj, self.lin2(x))


def pair_score(h, pairs, decoder):
    a = h[pairs[:, 0]]; b = h[pairs[:, 1]]
    if decoder == 'cos':
        a = F.normalize(a, dim=1); b = F.normalize(b, dim=1)
    return (a * b).sum(1)


def metrics(pos, neg):
    ranks = 1 + (neg > pos[:, None]).sum(1) + 0.5 * (neg == pos[:, None]).sum(1)
    s = np.r_[pos, neg.ravel()].astype(np.float64); y = np.r_[np.ones(len(pos)), np.zeros(neg.size)]
    o = np.argsort(s); sl = y[o][::-1]; tp = np.cumsum(sl); ap = float((tp / np.arange(1, len(s) + 1) * sl).sum() / y.sum())
    srt = np.argsort(s); rk = np.empty(len(s)); rk[srt] = np.arange(1, len(s) + 1); auc = float((rk[y == 1].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * neg.size))
    return dict(mrr=float((1 / ranks).mean()), ap=ap, auc=auc)


class Runner:
    def __init__(self, ds, seed, epochs=200, batch=4096, steps=5, hidden=64, lr=0.01,
                 dropout=0.5, edrop=0.25, wd=5e-4, layers=2, decoder='cos'):
        self.ds = ds
        self.a = load(ds); self.n = len(self.a['x']); self.train = np.asarray(self.a['train'])
        self.vp = np.asarray(self.a['valid_pos']).reshape(-1, 2); self.vn = np.asarray(self.a['valid_neg']).reshape(-1, 2)
        self.g = build_graph(self.train, self.n); self.adj = norm_adj(self.g, 0.0)
        self.x = torch.as_tensor(self.a['x'], dtype=torch.float32, device=DEV)
        self.trk = set((np.minimum(self.train[:, 0], self.train[:, 1]).astype(np.int64) * self.n + np.maximum(self.train[:, 0], self.train[:, 1])).tolist())
        self.vk = set((np.minimum(np.r_[self.vp, self.vn][:, 0], np.r_[self.vp, self.vn][:, 1]).astype(np.int64) * self.n + np.maximum(np.r_[self.vp, self.vn][:, 0], np.r_[self.vp, self.vn][:, 1])).tolist())
        self.model = GCN(self.a['x'].shape[1], hidden, dropout, layers).to(DEV)
        self.opt = torch.optim.Adam(self.model.parameters(), lr=lr, weight_decay=wd)
        self.seed = seed; self.epochs = epochs; self.batch = batch; self.steps = steps; self.edrop = edrop; self.decoder = decoder

    def neg(self, rng, B):
        out = np.empty((0, 2), np.int64)
        while len(out) < B:
            c = rng.randint(self.n, size=(B + 4096, 2)); c = c[c[:, 0] != c[:, 1]]
            kk = np.minimum(c[:, 0], c[:, 1]) * self.n + np.maximum(c[:, 0], c[:, 1])
            bad = np.array([k in self.trk or k in self.vk for k in kk])
            out = np.r_[out, c[~bad]]
        return out[:B]

    def fit(self):
        rng = np.random.RandomState(20261022 + self.seed); N = len(self.train); t0 = time.time()
        for ep in range(1, self.epochs + 1):
            for st in range(self.steps):
                idx = rng.randint(N, size=self.batch); pos = self.train[idx]; neg = self.neg(rng, self.batch)
                adj = norm_adj(self.g, self.edrop, rng)
                h = self.model(self.x, adj)
                p = torch.as_tensor(pos, device=DEV); q = torch.as_tensor(neg, device=DEV)
                lp = pair_score(h, p, self.decoder); ln = pair_score(h, q, self.decoder)
                loss = F.binary_cross_entropy_with_logits(lp, torch.ones_like(lp)) + F.binary_cross_entropy_with_logits(ln, torch.zeros_like(ln))
                self.opt.zero_grad(set_to_none=True); loss.backward(); self.opt.step()
            if ep % 10 == 0: print('GCN', ep, float(loss), '%.1fs' % (time.time() - t0), flush=True)
        return time.time() - t0

    @torch.no_grad()
    def score(self, pairs):
        self.model.eval(); h = self.model(self.x, self.adj)
        p = torch.as_tensor(np.asarray(pairs).reshape(-1, 2), device=DEV)
        return pair_score(h, p, self.decoder).cpu().numpy()

    def run(self):
        sec = self.fit(); rp = self.score(self.vp); rn = self.score(self.vn).reshape(len(self.vp), 20)
        res = dict(dataset=self.ds, seed=self.seed, random=metrics(rp, rn), seconds=sec)
        payload = dict(random_pos=rp, random_neg=rn)
        for path in sorted(glob.glob(os.path.join(HERE, 'hard_pool_%s.npz' % self.ds))):
            z = np.load(path, allow_pickle=True); hp = self.score(z['positive']); hn = self.score(z['negative']).reshape(len(z['positive']), 20)
            res['hard'] = metrics(hp, hn); payload.update(hard_pos=hp, hard_neg=hn)
        for path in sorted(glob.glob(os.path.join(HERE, 'mix_pool_%s_*.npz' % self.ds))):
            name = os.path.basename(path).replace('mix_pool_%s_' % self.ds, '').replace('.npz', '')
            z = np.load(path, allow_pickle=True); mp = self.score(z['positive']); mn = self.score(z['negative']).reshape(len(z['positive']), 20)
            res.setdefault('mix', {})[name] = metrics(mp, mn); payload['mix_%s_pos' % name] = mp; payload['mix_%s_neg' % name] = mn
        d = os.path.join(OUT, self.ds, 'GCN_DOT', 'seed%d' % self.seed); os.makedirs(d, exist_ok=True)
        np.savez_compressed(os.path.join(d, 'scores.npz'), **payload)
        with open(os.path.join(d, 'result.json'), 'w') as f: json.dump(res, f, indent=2)
        print('GCN_RESULT', json.dumps(res))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--ds', required=True); ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--epochs', type=int, default=200); ap.add_argument('--hidden', type=int, default=64)
    ap.add_argument('--lr', type=float, default=0.01); ap.add_argument('--dropout', type=float, default=0.5)
    ap.add_argument('--edrop', type=float, default=0.25); ap.add_argument('--steps', type=int, default=5)
    ap.add_argument('--layers', type=int, default=2); ap.add_argument('--decoder', default='cos', choices=['dot', 'cos'])
    z = ap.parse_args()
    Runner(z.ds, z.seed, z.epochs, hidden=z.hidden, lr=z.lr, dropout=z.dropout, edrop=z.edrop, steps=z.steps,
           layers=z.layers, decoder=z.decoder).run()
