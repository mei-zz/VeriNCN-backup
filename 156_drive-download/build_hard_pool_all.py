"""Structure-matched hard-negative validation pools for Cora/PubMed/CiteSeer.

Negatives are sampled from training-graph non-edges and matched per positive on
common-neighbour count and endpoint-degree buckets.  Only graph structure is
used; no model score or label enters the sampler.
"""
import argparse, json, os
import numpy as np
import scipy.sparse as sp

HERE = os.path.dirname(os.path.abspath(__file__))
SNAP = os.path.dirname(HERE)
DATA = os.path.join(SNAP, 'DATASETS', 'citation')
K = 20


def bucket(x, edges):
    return np.digitize(x, edges, right=True)


def build(ds, candidates=1_500_000, seed=20261022):
    z = np.load(os.path.join(DATA, ds + '.npz'))
    x = z['x']; train = np.asarray(z['train']); pos = np.asarray(z['valid_pos'])
    vn = np.asarray(z['valid_neg']).reshape(-1, 2)
    n = len(x)
    g = sp.csr_matrix((np.ones(2 * len(train), np.float32),
                       (np.r_[train[:, 0], train[:, 1]], np.r_[train[:, 1], train[:, 0]])),
                      shape=(n, n))
    g.sum_duplicates(); g.data[:] = 1; g.sort_indices()
    deg = np.asarray(g.sum(1)).ravel().astype(np.int64)
    CN = (g @ g).tocsr()
    rng = np.random.RandomState(seed)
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
    u, v, lo, hi, key = u[uniq], v[uniq], lo[uniq], hi[uniq], key[uniq]
    cnv = np.asarray(CN[lo, hi]).ravel().astype(np.int64)
    cn_b = bucket(cnv, [0, 1, 2, 3])
    dmin = np.minimum(deg[lo], deg[hi]); dmax = np.maximum(deg[lo], deg[hi])
    dmin_b = bucket(dmin, [0, 1, 2, 4, 8]); ddiff_b = bucket(dmax - dmin, [0, 1, 2])
    pcn = np.asarray(CN[pos[:, 0], pos[:, 1]]).ravel().astype(np.int64)
    pmin = np.minimum(deg[pos[:, 0]], deg[pos[:, 1]]); pmax = np.maximum(deg[pos[:, 0]], deg[pos[:, 1]])
    pcn_b = bucket(pcn, [0, 1, 2, 3]); pmin_b = bucket(pmin, [0, 1, 2, 4, 8]); pdiff_b = bucket(pmax - pmin, [0, 1, 2])
    from collections import defaultdict
    by_full = defaultdict(list); by_cn = defaultdict(list)
    for i in range(len(u)):
        by_full[(cn_b[i], dmin_b[i], ddiff_b[i])].append(i)
        by_cn[cn_b[i]].append(i)
    neg = np.empty((len(pos), K, 2), np.int64); used = set(); fallback = 0
    for q in range(len(pos)):
        target = (pcn_b[q], pmin_b[q], pdiff_b[q])
        pool = by_full.get(target, [])
        if len(pool) < K: pool = by_cn[pcn_b[q]]; fallback += 1
        if len(pool) < K: pool = list(range(len(u))); fallback += 1
        avail = [i for i in pool if i not in used]
        if len(avail) < K: avail = list(pool)
        pick = rng.choice(avail, size=K, replace=False)
        for i in pick: used.add(i)
        neg[q, :, 0] = lo[pick]; neg[q, :, 1] = hi[pick]
    out = os.path.join(HERE, 'hard_pool_%s.npz' % ds)
    np.savez_compressed(out, positive=pos, negative=neg, meta=json.dumps(dict(
        dataset=ds, seed=seed, k=K, candidates=len(u), fallback_rows=fallback,
        positive_cn_mean=float(pcn.mean()),
        random_negative_cn_mean=float(np.asarray(CN[vn[:, 0], vn[:, 1]]).ravel().mean()),
        hard_negative_cn_mean=float(np.asarray(CN[neg[:, :, 0].ravel(), neg[:, :, 1].ravel()]).ravel().mean()),
        label_blind=True, uses_only_train_graph_structure=True)))
    print(out, json.loads(np.load(out, allow_pickle=True)['meta'].item()))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--ds', nargs='+', default=['cora', 'pubmed'])
    z = ap.parse_args()
    for ds in z.ds: build(ds)
