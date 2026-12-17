"""Rank-bin decomposition: where calibration heads move positives."""
import numpy as np, statistics, os, sys

def ranks_collab(arm, seed):
    root = '/home/zhoulihui/DCDLP_MAIN/L3_COLLAB_ANCHOR_20261022/results' if arm == 'ANCHOR_ONLY' else '/home/zhoulihui/DCDLP_MAIN/L3_RESP_SET_COLLAB100_20261021/results'
    z = np.load(f'{root}/{arm}/seed{seed}/validation_epoch100.npz')
    p, n = z['positive'], z['negative']; o = np.sort(n)
    return 1 + (len(n) - np.searchsorted(o, p, 'right')) + 0.5 * (np.searchsorted(o, p, 'right') - np.searchsorted(o, p, 'left'))

BINS = [(1, 10), (11, 50), (51, 100), (101, 1000), (1001, 10**9)]
print('collab rank distribution (% of positives), 3 seeds')
for arm in ('M0', 'ANCHOR_ONLY', 'RESP_SET'):
    try:
        rs = [ranks_collab(arm, s) for s in range(3)]
    except Exception as e:
        print(arm, 'incomplete'); continue
    dist = [np.mean([((r >= lo) & (r <= hi)).mean() for r in rs]) for lo, hi in BINS]
    print(arm, [round(float(x) * 100, 3) for x in dist])
