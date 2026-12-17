"""Per-epoch paired CI for ANCHOR_ONLY - M0 on CiteSeer (normal approx over queries, seeds stacked)."""
import numpy as np, glob, statistics

ROOT = '/home/zhoulihui/DCDLP_MAIN/L3_ANCHOR_SET100_20261021/results'
EPOCHS = [5] + list(range(10, 101, 10))


def per_query_mrr(arm, seed, e):
    z = np.load(f'{ROOT}/{arm}/seed{seed}/validation_epoch{e}.npz')
    p, n = z['positive'].reshape(-1, 1), z['negative']
    r = 1 + ((n >= p).sum(1) + (n > p).sum(1)) / 2.0
    return 1.0 / r


print('epoch  delta_mrr   ci95   seeds_positive')
for e in EPOCHS:
    ds = []
    for s in range(3):
        d = per_query_mrr('ANCHOR_ONLY', s, e) - per_query_mrr('M0', s, e)
        ds.append(d)
    D = np.vstack(ds)
    mean = float(D.mean())
    ci = float(1.96 * D.std(ddof=1) / np.sqrt(D.size))
    pos = int(sum(float(d.mean()) > 0 for d in ds))
    print(f'{e:5d}  {mean:+.6f}  {ci:.6f}  {pos}/3')
