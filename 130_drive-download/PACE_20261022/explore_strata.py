"""PACE exploration: degree deciles, joint endpoint-bin coverage, pool fill rates."""
import json

import numpy as np

M = '/home/zhoulihui/DCDLP_MAIN'
C = f'{M}/PAPER_OGBL_COLLAB_20261019/cache'
OUT = f'{M}/PACE_20261022'

ptr = np.load(f'{C}/ptr.npy')
ix = np.load(f'{C}/ix.npy')
deg = np.diff(ptr)
n = len(deg)
vpos = np.load(f'{C}/valid_pos.npy')
vneg = np.load(f'{C}/valid_neg.npy')
pool = np.load(f'{M}/CORRECT_POOL_20261022.npy')
pos_cn = np.load(f'{M}/CORRECT_POOL_pos_cn.npy')
seen = np.load(f'{M}/CORRECT_POOL_seen.npy')

logdeg = np.log1p(deg)
qs = np.quantile(logdeg, np.linspace(0, 1, 11))
edges = np.unique(qs[1:-1])
print('deg quantiles(deg)', np.quantile(deg, np.linspace(0, 1, 11)))
print('logdeg quantiles', qs)
print('edges', edges, 'nbins', len(edges) + 1)


def binof(d):
    return np.searchsorted(edges, np.log1p(d), side='right')


nb = binof(deg)
print('bin sizes', np.bincount(nb, minlength=len(edges) + 1).tolist())
print('bin deg ranges', [(int(deg[nb == b].min()), int(deg[nb == b].max())) for b in range(len(edges) + 1)])


def canon(pairs):
    d0, d1 = deg[pairs[:, 0]], deg[pairs[:, 1]]
    swap = (d0 > d1) | ((d0 == d1) & (pairs[:, 0] > pairs[:, 1]))
    lo = np.where(swap, pairs[:, 1], pairs[:, 0])
    hi = np.where(swap, pairs[:, 0], pairs[:, 1])
    return lo, hi


df = {s: (seen if s == 'seen' else ~seen) for s in ('seen', 'unseen')}
cf = {'cn0': pos_cn == 0, 'cn1': pos_cn == 1, 'cn2p': pos_cn >= 2}
strata = {f'{s}|{c}': df[s] & cf[c] for s in ('seen', 'unseen') for c in ('cn0', 'cn1', 'cn2p')}

# candidate negatives
def cn_batch(pairs):
    out = np.empty(len(pairs), np.int64)
    for i, (u, v) in enumerate(pairs):
        a = ix[ptr[u]:ptr[u + 1]]
        b = ix[ptr[v]:ptr[v + 1]]
        if len(a) > len(b):
            a, b = b, a
        out[i] = np.isin(a, b, assume_unique=True).sum() if len(a) else 0
    return out


# CN arrays were computed in verify; recompute quickly and cache in PACE dir
try:
    vneg_cn = np.load(f'{OUT}/vneg_cn.npy')
    pool_cn = np.load(f'{OUT}/pool_cn.npy')
except FileNotFoundError:
    vneg_cn = cn_batch(vneg)
    pool_cn = cn_batch(pool)
    np.save(f'{OUT}/vneg_cn.npy', vneg_cn)
    np.save(f'{OUT}/pool_cn.npy', pool_cn)
print('cn loaded', np.bincount(np.minimum(vneg_cn, 2)), np.bincount(np.minimum(pool_cn, 2)))

# dedupe hard pool by canonical unordered key
pool_keys = np.minimum(pool[:, 0], pool[:, 1]) * n + np.maximum(pool[:, 0], pool[:, 1])
uniq, first = np.unique(pool_keys, return_index=True)
print('hard unique', len(uniq), 'first idx sorted?', np.all(np.diff(first) > 0))
pool_u = pool[first]
pool_u_cn = pool_cn[first]

# duplicate score consistency
for arm, root in (('M0', f'{M}/HARD_EVAL4/L3_HARD_EVAL/results/M0'),
                  ('RESP_SET', f'{M}/HARD_EVAL4/L3_HARD_EVAL/results/RESP_SET'),
                  ('RAW_SET', f'{M}/HARD_EVAL4/L3_HARD_EVAL/results/RAW_SET')):
    z = np.load(f'{root}/seed0/validation_epoch100.npz')['negative']
    order = np.argsort(pool_keys, kind='stable')
    ks = pool_keys[order]
    sv = z[order]
    starts = np.r_[0, np.flatnonzero(np.diff(ks)) + 1]
    spans = np.diff(np.r_[starts, len(ks)])
    multi = spans > 1
    mx = 0.0
    for st, sp in zip(starts[multi], spans[multi]):
        mx = max(mx, float(sv[st:st + sp].max() - sv[st:st + sp].min()))
    print(arm, 'duplicate groups', int(multi.sum()), 'max within-group score range', mx)

# candidate pool sets
cand = {}
mask_vneg = vneg_cn == 0
train_keys = np.minimum(np.load(f'{C}/train.npy')[:, 0], np.load(f'{C}/train.npy')[:, 1]) * n + \
             np.maximum(np.load(f'{C}/train.npy')[:, 0], np.load(f'{C}/train.npy')[:, 1])
vk = np.minimum(vneg[:, 0], vneg[:, 1]) * n + np.maximum(vneg[:, 0], vneg[:, 1])
train_neg = np.isin(vk, train_keys)
print('official CN=0', int(mask_vneg.sum()), 'of which train edges', int((mask_vneg & train_neg).sum()))
cand['cn0'] = vneg[mask_vneg & ~train_neg]
cand['cn1'] = pool_u[pool_u_cn == 1]
cand['cn2p'] = pool_u[pool_u_cn >= 2]
print({k: len(v) for k, v in cand.items()})
# overlaps between cand cn0 and hard
ck = {k: np.minimum(v[:, 0], v[:, 1]) * n + np.maximum(v[:, 0], v[:, 1]) for k, v in cand.items()}
print('cn0 overlap cn1/cn2p', int(np.isin(ck['cn0'], ck['cn1']).sum()), int(np.isin(ck['cn0'], ck['cn2p']).sum()))

# joint bin coverage
for name, pm in strata.items():
    lo, hi = canon(vpos[pm])
    bl, bh = binof(deg[lo]), binof(deg[hi])
    cells, cnt = np.unique(np.stack([bl, bh], 1), axis=0, return_counts=True)
    d = {(int(a), int(b)): int(c) for (a, b), c in zip(cells, cnt)}
    cname = name.split('|')[1]
    neg = cand[cname]
    nlo, nhi = canon(neg)
    nbl, nbh = binof(deg[nlo]), binof(deg[nhi])
    ncells, ncnt = np.unique(np.stack([nbl, nbh], 1), axis=0, return_counts=True)
    nd = {(int(a), int(b)): int(c) for (a, b), c in zip(ncells, ncnt)}
    covered = sum(c for (a, b), c in d.items() if nd.get((a, b), 0) >= 1)
    filled = sum(min(c, nd.get((a, b), 0)) for (a, b), c in d.items())
    print(f'{name:14s} n={int(pm.sum()):6d} cells={len(d):2d} empty={int(sum(1 for k in d if k not in nd)):2d} '
          f'covered={covered / pm.sum():.4f} fill1to1={filled / pm.sum():.4f} hardcells={len(nd):2d}')
    print('   cells', sorted(d.items(), key=lambda z: -z[1])[:8])

report = dict(
    deg_quantiles=[float(v) for v in np.quantile(deg, np.linspace(0, 1, 11))],
    logdeg_quantiles=[float(v) for v in qs], edges=[float(v) for v in edges],
    bin_sizes=np.bincount(nb, minlength=len(edges) + 1).tolist(),
    bin_ranges=[(int(deg[nb == b].min()), int(deg[nb == b].max())) for b in range(len(edges) + 1)],
    cand_sizes={k: len(v) for k, v in cand.items()},
    strata={k: int(v.sum()) for k, v in strata.items()},
)
json.dump(report, open(f'{OUT}/explore_strata.json', 'w'), indent=2)
print('wrote explore_strata.json')
