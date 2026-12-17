"""Per-epoch MRR curve for the PubMed anchor experiment (12 checkpoints x 4 arms x 3 seeds)."""
import numpy as np, glob, statistics, os

import sys
ROOT = sys.argv[1] if len(sys.argv) > 1 else '/home/zhoulihui/DCDLP_MAIN/L3_ANCHOR_PUBMED_20261022/results'
ARMS = ['M0', 'ANCHOR_ONLY', 'RESP_SET', 'ANCHOR_SET']
EPOCHS = [5] + list(range(10, 101, 10))


def mrr(path):
    z = np.load(path)
    p, n = z['positive'], z['negative']
    if p.ndim != 1:
        return None
    p = p.reshape(-1, 1)
    worse = (n >= p).sum(1); better = (n > p).sum(1)
    r = 1 + (worse + better) / 2.0
    return float((1.0 / r).mean())


curves = {}
for arm in ARMS:
    per_ep = {}
    for e in EPOCHS:
        vals = []
        for p in glob.glob(f'{ROOT}/{arm}/seed*/validation_epoch{e}.npz'):
            v = mrr(p)
            if v is not None:
                vals.append(v)
        if vals:
            per_ep[e] = (statistics.mean(vals), len(vals))
    curves[arm] = per_ep

print('epoch ' + ' '.join(f'{a:>12s}' for a in ARMS) + '   ANCHOR_ONLY-M0')
for e in EPOCHS:
    row = [curves[a].get(e, (float('nan'), 0))[0] for a in ARMS]
    d = row[1] - row[0]
    print(f'{e:5d} ' + ' '.join(f'{x:12.6f}' for x in row) + f'   {d:+.6f}')
