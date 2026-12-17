"""Build a label-blind, structure-matched hard-negative validation pool for CiteSeer.

Positives are the canonical validation positives.  Negatives are sampled from
pairs that are not training edges and not validation positives, matched to each
positive on common-neighbour count and endpoint-degree buckets.  Only graph
structure is used; no model score or label enters the sampler.
"""
import json, os
import numpy as np
import scipy.sparse as sp

HERE = os.path.dirname(os.path.abspath(__file__))
SNAP = os.path.dirname(HERE)
DATA = os.path.join(SNAP, 'DATASETS', 'citation', 'citeseer.npz')
OUT = os.path.join(HERE, 'hard_pool_citeseer.npz')
RNG = np.random.RandomState(20261021)
K = 20

def bucket(x, edges):
    return np.digitize(x, edges, right=True)

def main():
    z = np.load(DATA)
    x = z['x']; train = np.asarray(z['train']); pos = np.asarray(z['valid_pos'])
    n = len(x)
    g = sp.csr_matrix((np.ones(2 * len(train), np.float32),
                       (np.r_[train[:, 0], train[:, 1]], np.r_[train[:, 1], train[:, 0]])),
                      shape=(n, n))
    g.sum_duplicates(); g.data[:] = 1; g.sort_indices()
    deg = np.asarray(g.sum(1)).ravel().astype(np.int64)
    # common-neighbour counts for all pairs, sparse
    cn = (g @ g).tocsr()
    # candidate pool: all non-edges in the training graph, excluding validation positives
    # sample a large pool to avoid materialising the full complement
    n_candidates = 2_000_000
    u = RNG.randint(n, size=n_candidates)
    v = RNG.randint(n, size=n_candidates)
    keep = u != v
    u, v = u[keep], v[keep]
    lo = np.minimum(u, v); hi = np.maximum(u, v)
    key = lo.astype(np.int64) * n + hi
    # remove train edges
    tr_key = np.sort(np.minimum(train[:, 0], train[:, 1]).astype(np.int64) * n +
                     np.maximum(train[:, 0], train[:, 1]))
    j = np.searchsorted(tr_key, key)
    is_train = (j < len(tr_key)) & (tr_key[np.clip(j, 0, len(tr_key) - 1)] == key)
    # remove validation positives
    pos_key = np.minimum(pos[:, 0], pos[:, 1]).astype(np.int64) * n + np.maximum(pos[:, 0], pos[:, 1])
    j2 = np.searchsorted(np.sort(pos_key), key)
    pos_sorted = np.sort(pos_key)
    is_valpos = (j2 < len(pos_sorted)) & (pos_sorted[np.clip(j2, 0, len(pos_sorted) - 1)] == key)
    keep = ~is_train & ~is_valpos
    u, v = u[keep], v[keep]; lo, hi = lo[keep], hi[keep]
    cnv = np.asarray(cn[lo, hi]).ravel().astype(np.int64)
    # deduplicate
    key = lo.astype(np.int64) * n + hi
    _, uniq = np.unique(key, return_index=True)
    u, v, lo, hi, cnv = u[uniq], v[uniq], lo[uniq], hi[uniq], cnv[uniq]
    key = key[uniq]
    # buckets: CN count (0,1,2,3+), min degree (0,1,2,3-4,5-8,9+), degree diff (0,1,2,3+)
    cn_b = bucket(cnv, [0, 1, 2, 3])
    dmin = np.minimum(deg[lo], deg[hi]); dmax = np.maximum(deg[lo], deg[hi])
    dmin_b = bucket(dmin, [0, 1, 2, 4, 8])
    ddiff_b = bucket(dmax - dmin, [0, 1, 2])
    # target buckets for positives
    pcn = np.asarray(cn[pos[:, 0], pos[:, 1]]).ravel().astype(np.int64)
    pmin = np.minimum(deg[pos[:, 0]], deg[pos[:, 1]]); pmax = np.maximum(deg[pos[:, 0]], deg[pos[:, 1]])
    pcn_b = bucket(pcn, [0, 1, 2, 3]); pmin_b = bucket(pmin, [0, 1, 2, 4, 8]); pdiff_b = bucket(pmax - pmin, [0, 1, 2])
    # index candidates by exact bucket triple; fall back to CN bucket + degree sum bucket
    from collections import defaultdict
    by_full = defaultdict(list); by_cn = defaultdict(list)
    for i in range(len(u)):
        by_full[(cn_b[i], dmin_b[i], ddiff_b[i])].append(i)
        by_cn[cn_b[i]].append(i)
    neg = np.empty((len(pos), K, 2), np.int64); used = set()
    fallback = 0
    for q in range(len(pos)):
        target = (pcn_b[q], pmin_b[q], pdiff_b[q])
        pool = by_full.get(target, [])
        if len(pool) < K:
            pool = by_cn[pcn_b[q]]; fallback += 1
        if len(pool) < K:
            pool = list(range(len(u))); fallback += 1
        # prefer unused candidates, then allow reuse
        avail = [i for i in pool if i not in used]
        if len(avail) < K: avail = list(pool)
        pick = RNG.choice(avail, size=K, replace=False)
        for i in pick: used.add(i)
        neg[q, :, 0] = lo[pick]; neg[q, :, 1] = hi[pick]
    np.savez_compressed(OUT, positive=pos, negative=neg, meta=json.dumps(dict(
        seed=20261021, k=K, candidates=len(u), fallback_rows=fallback,
        positive_cn_mean=float(pcn.mean()), positive_cn_hist=np.bincount(pcn, minlength=8).tolist(),
        negative_cn_mean=float(np.asarray(cn[neg[:, :, 0].ravel(), neg[:, :, 1].ravel()]).ravel().mean()),
        negative_cn_hist=np.bincount(np.asarray(cn[neg[:, :, 0].ravel(), neg[:, :, 1].ravel()]).ravel().astype(int), minlength=8).tolist(),
        label_blind=True, uses_only_train_graph_structure=True)))
    # quick heuristic hardness comparison
    def cn_score(pairs):
        return np.asarray(cn[pairs[:, 0], pairs[:, 1]]).ravel().astype(np.float64)
    random_neg = z['valid_neg']
    print(json.dumps(dict(
        positive_cn_mean=float(pcn.mean()),
        random_negative_cn_mean=float(np.asarray(cn[random_neg[:, :, 0].ravel(), random_neg[:, :, 1].ravel()]).ravel().mean()),
        hard_negative_cn_mean=float(np.asarray(cn[neg[:, :, 0].ravel(), neg[:, :, 1].ravel()]).ravel().mean()),
        positive_cn_hist=np.bincount(pcn, minlength=5).tolist(),
        random_negative_cn_hist=np.bincount(np.asarray(cn[random_neg[:, :, 0].ravel(), random_neg[:, :, 1].ravel()]).ravel().astype(int), minlength=5).tolist(),
        hard_negative_cn_hist=np.bincount(np.asarray(cn[neg[:, :, 0].ravel(), neg[:, :, 1].ravel()]).ravel().astype(int), minlength=5).tolist(),
        fallback_rows=fallback), indent=2))

if __name__ == '__main__':
    main()
