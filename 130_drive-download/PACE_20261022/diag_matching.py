"""Diagnostics: degree-match quality vs bin resolution and negative budget."""
import numpy as np

M = '/home/zhoulihui/DCDLP_MAIN'
C = f'{M}/PAPER_OGBL_COLLAB_20261019/cache'
OUT = f'{M}/PACE_20261022'

ptr = np.load(f'{C}/ptr.npy')
ix = np.load(f'{C}/ix.npy')
deg = np.diff(ptr).astype(np.int64)
n = len(deg)
logdeg = np.log1p(deg.astype(np.float64))
vpos = np.load(f'{C}/valid_pos.npy')
vneg = np.load(f'{C}/valid_neg.npy')
pool = np.load(f'{M}/CORRECT_POOL_20261022.npy')
pos_cn = np.load(f'{M}/CORRECT_POOL_pos_cn.npy')
seen = np.load(f'{M}/CORRECT_POOL_seen.npy')
vneg_cn = np.load(f'{OUT}/vneg_cn.npy')
pool_cn = np.load(f'{OUT}/pool_cn.npy')
keys = np.minimum(pool[:, 0], pool[:, 1]) * n + np.maximum(pool[:, 0], pool[:, 1])
_, first = np.unique(keys, return_index=True)
uniq_rows = np.sort(first)


def canon(pairs):
    d0, d1 = deg[pairs[:, 0]], deg[pairs[:, 1]]
    swap = (d0 > d1) | ((d0 == d1) & (pairs[:, 0] > pairs[:, 1]))
    return np.where(swap, pairs[:, 1], pairs[:, 0]), np.where(swap, pairs[:, 0], pairs[:, 1])


cand = {
    'cn0': vneg[vneg_cn == 0],
    'cn1': pool[uniq_rows[pool_cn[uniq_rows] == 1]],
    'cn2p': pool[uniq_rows[pool_cn[uniq_rows] >= 2]],
}
strata = {f'{a}|{b}': (seen if a == 'seen' else ~seen) & {'cn0': pos_cn == 0, 'cn1': pos_cn == 1,
                                                          'cn2p': pos_cn >= 2}[b]
          for a in ('unseen', 'seen') for b in ('cn0', 'cn1', 'cn2p')}


def wmv(x, w):
    W = w.sum()
    m = (x * w).sum() / W
    return m, ((x - m) ** 2 * w).sum() / W


def smd(p, q, w):
    mp, vp = wmv(p, np.ones_like(p))
    mq, vq = wmv(q, w)
    return (mq - mp) / np.sqrt((vp + vq) / 2)


for nb in (8, 12, 16, 20, 30):
    edges = np.unique(np.quantile(logdeg, np.linspace(0, 1, nb + 1))[1:-1])
    nbins = len(edges) + 1
    print(f'\n### nbins={nbins} edges={np.round(edges,3)}')
    for name, mask in strata.items():
        ckey = name.split('|')[1]
        p = vpos[mask]
        plo, phi = canon(p)
        pbin = np.searchsorted(edges, logdeg[plo], 'right') * nbins + \
            np.searchsorted(edges, logdeg[phi], 'right')
        targets = np.bincount(pbin, minlength=nbins * nbins)
        c = cand[ckey]
        clo, chi = canon(c)
        cbin = np.searchsorted(edges, logdeg[clo], 'right') * nbins + \
            np.searchsorted(edges, logdeg[chi], 'right')
        cidx = {int(v): np.flatnonzero(cbin == v) for v in np.unique(cbin)}
        for budget in (len(p), 100000):
            scale = budget / len(p)
            rng = np.random.default_rng(1)
            sel, w = [], []
            unc = 0
            for cell in np.flatnonzero(targets):
                t = targets[cell] * scale
                av = cidx.get(int(cell), np.empty(0, int))
                if len(av) == 0:
                    unc += t
                    continue
                k = min(int(round(t)), len(av))
                if k == 0:
                    continue
                pick = av if k == len(av) else rng.choice(av, k, replace=False)
                sel.append(pick)
                w.append(np.full(k, t / k))
            sel = np.concatenate(sel) if sel else np.empty(0, int)
            w = np.concatenate(w) if w else np.empty(0)
            W = w.sum()
            lo_smd = smd(logdeg[plo], logdeg[clo[sel]], w)
            hi_smd = smd(logdeg[phi], logdeg[chi[sel]], w)
            ess = W * W / (w * w).sum()
            print(f'{name:14s} budget={budget:6d} used={len(sel):6d} W={W:8.0f} '
                  f'uncov={unc / budget:.4f} maxw={w.max():6.1f} ESS={ess:7.0f} '
                  f'SMD=({lo_smd:+.3f},{hi_smd:+.3f}) pass={abs(lo_smd) < .1 and abs(hi_smd) < .1}')

# exact-degree coverage of positive mass
print('\n### exact (low,high) degree cell coverage of positive mass')
for name, mask in strata.items():
    ckey = name.split('|')[1]
    p = vpos[mask]
    plo, phi = canon(p)
    pk = deg[plo] * 1000 + deg[phi]
    c = cand[ckey]
    clo, chi = canon(c)
    ck = deg[clo] * 1000 + deg[chi]
    cov = np.isin(pk, ck)
    print(f'{name:14s} exact_cells={len(np.unique(pk)):5d} mass_covered={cov.mean():.4f} '
          f'high_deg_pos_mean={deg[phi].mean():.1f} med={np.median(deg[phi]):.0f} '
          f'p99={np.percentile(deg[phi], 99):.0f}')
