"""Tune alpha on half the validation queries, evaluate on the held-out half.

For each seed: deterministic even/odd query split. Choose alpha on half A by
max Hits@50 subject to MRR >= host MRR; evaluate at that alpha on half B.
"""
import numpy as np, statistics

R = '/home/zhoulihui/DCDLP_MAIN/L3_RESP_SET_COLLAB100_20261021/results'
A = '/home/zhoulihui/DCDLP_MAIN/L3_COLLAB_ANCHOR_20261022/results'
ALPHAS = [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]


def raw(arm, seed):
    root = A if arm == 'ANCHOR_ONLY' else R
    z = np.load(f'{root}/{arm}/seed{seed}/validation_epoch100.npz')
    return z['positive'].astype(np.float64), z['negative'].astype(np.float64)


def met(pos, neg):
    o = np.sort(neg)
    r = 1 + (len(neg) - np.searchsorted(o, pos, 'right')) + 0.5 * (np.searchsorted(o, pos, 'right') - np.searchsorted(o, pos, 'left'))
    return float((r <= 50).mean()), float((r <= 10).mean()), float((1 / r).mean())


for head in ('ANCHOR_ONLY', 'RESP_SET'):
    print(f'\n=== split-half tuned alpha, head={head} ===')
    rows = []
    for s in range(3):
        pm, nm = raw('M0', s); ph, nh = raw(head, s)
        idx = np.arange(len(pm)); tr = idx % 2 == 0; te = ~tr
        best = None
        for a in ALPHAS:
            pb = (1 - a) * pm + a * ph; nb = (1 - a) * nm + a * nh
            h50, _, mrr = met(pb[tr], nb)
            m0h, _, m0m = met(pm[tr], nm)
            if mrr >= m0m - 1e-12:
                if best is None or h50 > best[1]:
                    best = (a, h50)
        if best is None:
            best = (0.0, 0.0)
        a = best[0]
        pb = (1 - a) * pm + a * ph; nb = (1 - a) * nm + a * nh
        h50, h10, mrr = met(pb[te], nb); m0h, m0h10, m0m = met(pm[te], nm)
        rows.append((a, h50 - m0h, h10 - m0h10, mrr - m0m))
        print(f'seed{s}: alpha*={a:.1f}  held-out dH50={h50-m0h:+.5f}  dH10={h10-m0h10:+.5f}  dMRR={mrr-m0m:+.5f}')
    print('mean  alpha*=%.2f  dH50=%+.6f  dH10=%+.6f  dMRR=%+.6f  seeds_h50+ %d/3  seeds_mrr+ %d/3' % (
        statistics.mean(r[0] for r in rows), statistics.mean(r[1] for r in rows),
        statistics.mean(r[2] for r in rows), statistics.mean(r[3] for r in rows),
        sum(r[1] > 0 for r in rows), sum(r[3] > 0 for r in rows)))
