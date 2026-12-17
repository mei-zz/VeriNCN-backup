"""Fixed difficulty-stratified negative pools: CN=0 / CN=1 / CN>=2 per query."""
import argparse, json, os
import numpy as np
import scipy.sparse as sp

HERE = os.path.dirname(os.path.abspath(__file__))
SNAP = os.path.dirname(HERE)
DATA = os.path.join(SNAP, 'DATASETS', 'citation')
# target counts per query; total 20
COUNTS = {'cn0': 10, 'cn1': 6, 'cn2': 4}
SEED = 20261022


def build(ds, candidates=3_000_000):
    z = np.load(os.path.join(DATA, ds + '.npz'))
    train = np.asarray(z['train']); pos = np.asarray(z['valid_pos'])
    vn = np.asarray(z['valid_neg']).reshape(-1, 2)
    n = len(z['x'])
    g = sp.csr_matrix((np.ones(2 * len(train), np.float32),
                       (np.r_[train[:, 0], train[:, 1]], np.r_[train[:, 1], train[:, 0]])),
                      shape=(n, n))
    g.sum_duplicates(); g.data[:] = 1; g.sort_indices()
    deg = np.asarray(g.sum(1)).ravel().astype(np.int64)
    CN = (g @ g).tocsr()
    rng = np.random.RandomState(SEED)
    u = rng.randint(n, size=candidates); v = rng.randint(n, size=candidates)
    keep = u != v; u, v = u[keep], v[keep]
    lo = np.minimum(u, v); hi = np.maximum(u, v)
    key = lo.astype(np.int64) * n + hi
    trk = np.sort(np.minimum(train[:, 0], train[:, 1]).astype(np.int64) * n +
                  np.maximum(train[:, 0], train[:, 1]))
    vpk = np.sort(np.minimum(pos[:, 0], pos[:, 1]).astype(np.int64) * n +
                  np.maximum(pos[:, 0], pos[:, 1]))
    vnk = np.sort(np.minimum(vn[:, 0], vn[:, 1]).astype(np.int64) * n +
                  np.maximum(vn[:, 0], vn[:, 1]))
    def present(sorted_keys, q):
        j = np.searchsorted(sorted_keys, q)
        return (j < len(sorted_keys)) & (sorted_keys[np.clip(j, 0, len(sorted_keys) - 1)] == q)
    bad = present(trk, key) | present(vpk, key) | present(vnk, key)
    u, v, lo, hi, key = u[~bad], v[~bad], lo[~bad], hi[~bad], key[~bad]
    _, uniq = np.unique(key, return_index=True)
    u, v, lo, hi = u[uniq], v[uniq], lo[uniq], hi[uniq]
    cn = np.asarray(CN[lo, hi]).ravel().astype(np.int64)
    buckets = np.digitize(cn, [1, 2])  # 0: cn0, 1: cn1, 2: cn>=2
    idxs = {b: np.flatnonzero(buckets == b) for b in range(3)}
    q = len(pos)
    neg = np.empty((q, 20, 2), np.int64); bl = np.full((q, 20), -1, np.int64)
    avail = {name: 0 for name in ['cn0', 'cn1', 'cn2']}
    for i, (pu, pv) in enumerate(pos):
        col = 0
        for b, name in enumerate(['cn0', 'cn1', 'cn2']):
            want = COUNTS[name]; pool = idxs[b]
            if len(pool) == 0: continue
            take = min(want, len(pool)); pick = rng.choice(pool, size=take, replace=False)
            neg[i, col:col + take, 0] = u[pick]; neg[i, col:col + take, 1] = v[pick]
            bl[i, col:col + take] = b; col += take
            avail[name] += take
        if col < 20:
            # fill remaining with random cn0/cn1, keeping labels
            fill_pool = np.r_[idxs[0], idxs[1]]
            take = 20 - col; pick = rng.choice(fill_pool, size=take, replace=False)
            neg[i, col:, 0] = u[pick]; neg[i, col:, 1] = v[pick]
            bl[i, col:] = np.where(cn[pick] == 0, 0, 1)
    out = os.path.join(HERE, 'strata_pool_%s.npz' % ds)
    np.savez_compressed(out, positive=pos, negative=neg, bucket=bl, meta=json.dumps(dict(
        dataset=ds, seed=SEED, candidates=len(u), counts=COUNTS,
        cn_positive_mean=float(np.asarray(CN[pos[:, 0], pos[:, 1]]).ravel().mean()),
        cn_negative_mean=float(cn.mean()), available=avail)))
    print(out, json.loads(np.load(out, allow_pickle=True)['meta'].item()))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--ds', nargs='+', default=['citeseer', 'cora', 'pubmed'])
    z = ap.parse_args()
    for ds in z.ds: build(ds)
