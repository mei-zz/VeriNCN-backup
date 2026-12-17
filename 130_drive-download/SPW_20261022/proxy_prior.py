"""Train-internal temporal-holdout proxy prior for SPW + MDE for unseen H@50.

Proxy prior: CN distribution of 2017 training edges measured in the graph of edges with
year <= 2016. Validation split starts 2018, so the proxy uses no validation information.
MDE: query-level paired SD of unseen H@50 between M0 and RESP_SET on the official pool.
"""
import json
import numpy as np
import torch
from numba import njit

M = '/home/zhoulihui/DCDLP_MAIN'
CACHE = f'{M}/PAPER_OGBL_COLLAB_20261019/cache'
OUT = f'{M}/SPW_20261022'


@njit(cache=False)
def cn_counts(ptr, ix, us, vs):
    out = np.empty(len(us), np.int64)
    for k in range(len(us)):
        u = us[k]; v = vs[k]
        i = ptr[u]; j = ptr[v]; e = ptr[u + 1]; f = ptr[v + 1]; c = 0
        while i < e and j < f:
            a = ix[i]; b = ix[j]
            if a == b:
                c += 1; i += 1; j += 1
            elif a < b:
                i += 1
            else:
                j += 1
        out[k] = c
    return out


def build(ptr_src, ix_src, n, edges):
    import scipy.sparse as sp
    g = sp.csr_matrix((np.ones(2 * len(edges), np.float32),
                       (np.r_[edges[:, 0], edges[:, 1]], np.r_[edges[:, 1], edges[:, 0]])),
                      shape=(n, n))
    g.sum_duplicates(); g.data[:] = 1; g.sort_indices()
    return g.indptr.astype(np.int64), g.indices.astype(np.int64)


tr = torch.load(f'{M}/PAPER_OGBL_COLLAB_20261019/data/collab/split/time/train.pt',
                map_location='cpu', weights_only=False)
edges = np.sort(np.asarray(tr['edge'], np.int64), axis=1)
year = np.asarray(tr['year'], np.int64)
x = np.load(f'{CACHE}/x.npy', mmap_mode='r'); n = len(x)
ptr, ix = build(None, None, n, edges[year <= 2016])
last = edges[year == 2017]
last_u = np.unique(last.min(axis=1) * n + last.max(axis=1))
last_u_pairs = np.stack((last_u // n, last_u % n), 1)
cn2017 = cn_counts(ptr, ix, last_u_pairs[:, 0].copy(), last_u_pairs[:, 1].copy())
b = np.array([(cn2017 == 0).mean(), (cn2017 == 1).mean(), (cn2017 >= 2).mean()])
print('2017 edges (unique):', len(last_u), 'CN prior in pre-2017 graph:', np.round(b, 5).tolist())

prior = json.load(open(f'{OUT}/PRIOR_CHECK.json'))
train_frac = np.array(prior['train_cn']); unseen_frac = np.array(prior['unseen_cn'])
w_proxy = b / np.maximum(train_frac, 1e-12); w_proxy = w_proxy / (train_frac * w_proxy).sum()
w_unseen = np.array(prior['weights_unseen_over_trainocc'])
print('weights from proxy prior :', np.round(w_proxy, 4).tolist())
print('weights from unseen prior:', np.round(w_unseen, 4).tolist())
print('max relative difference  :', float(np.abs(w_proxy - w_unseen).max() / np.minimum(w_proxy, w_unseen).max()))

res = dict(proxy_year=2017, proxy_edges_unique=int(len(last_u)),
           proxy_cn_prior=b.tolist(), weights_proxy=w_proxy.tolist(),
           weights_unseen=w_unseen.tolist(),
           note='proxy uses only training edges with year<=2016; validation untouched')
json.dump(res, open(f'{OUT}/PROXY_PRIOR.json', 'w'), indent=2)

# --- MDE for unseen H@50 on the official pool (M0 vs RESP_SET saved scores) ---
seen = np.load(f'{M}/CORRECT_POOL_seen.npy')
unseen = ~seen


def ranks(arm, seed):
    z = np.load(f'{M}/L3_RESP_SET_COLLAB100_20261021/results/{arm}/seed{seed}/validation_epoch100.npz')
    p, nn = z['positive'], z['negative']
    o = np.sort(nn)
    return 1 + (len(nn) - np.searchsorted(o, p, 'right')) + 0.5 * (
        np.searchsorted(o, p, 'right') - np.searchsorted(o, p, 'left'))


for pair in [('M0', 'RESP_SET'), ('M0', 'RAW_SET'), ('M0', 'ANCHOR_ONLY')]:
    if pair[1] == 'ANCHOR_ONLY':
        def ranks2(seed, arm=pair[1]):
            z = np.load(f'{M}/L3_COLLAB_ANCHOR_20261022/results/{arm}/seed{seed}/validation_epoch100.npz')
            p, nn = z['positive'], z['negative']
            o = np.sort(nn)
            return 1 + (len(nn) - np.searchsorted(o, p, 'right')) + 0.5 * (
                np.searchsorted(o, p, 'right') - np.searchsorted(o, p, 'left'))
        hits = [(ranks(pair[0], s) <= 50)[unseen].astype(float) for s in range(3)]
        hits2 = [(ranks2(s) <= 50)[unseen].astype(float) for s in range(3)]
    else:
        hits = [(ranks(pair[0], s) <= 50)[unseen].astype(float) for s in range(3)]
        hits2 = [(ranks(pair[1], s) <= 50)[unseen].astype(float) for s in range(3)]
    seed_deltas = [float((a - b2).mean()) for a, b2 in zip(hits2, hits)]
    pooled = np.concatenate(hits2) - np.concatenate(hits)
    sd_pool = pooled.std(ddof=1)
    n = pooled.size
    mde_query = 2.8 * sd_pool / np.sqrt(n)
    sd_seed = np.std(seed_deltas, ddof=1)
    mde_seed = 2.8 * sd_seed / np.sqrt(3)
    print(f'{pair[1]}-M0 unseen H@50: per-seed {[round(x,5) for x in seed_deltas]}',
          f'MDE80 query-pooled {mde_query:.5f} seed-level {mde_seed:.5f}')
    res[f'mde80_unseen_h50_{pair[1]}'] = dict(query_pooled=float(mde_query), seed_level=float(mde_seed),
                                              per_seed_delta=seed_deltas)
json.dump(res, open(f'{OUT}/PROXY_PRIOR.json', 'w'), indent=2)
