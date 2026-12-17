"""Corrected-pool analysis: seen/unseen split, CN strata, seed-level statistics."""
import numpy as np, statistics
from scipy import stats
import os

R = '/home/zhoulihui/DCDLP_MAIN/HARD_EVAL4/L3_HARD_EVAL/results'
M = '/home/zhoulihui/DCDLP_MAIN'
seen = np.load(f'{M}/CORRECT_POOL_seen.npy')
pos_cn = np.load(f'{M}/CORRECT_POOL_pos_cn.npy')
covered = pos_cn >= 1
MASKS = {
    'all': np.ones_like(seen, bool),
    'unseen': ~seen,
    'unseen&covered': (~seen) & covered,
    'seen': seen,
    'cn1': pos_cn == 1,
    'cn2+': pos_cn >= 2,
}
ARMS = [a for a in ('M0', 'RESP_SET', 'RAW_SET', 'ANCHOR_ONLY') if os.path.exists(f'{R}/{a}/seed0/validation_epoch100.npz')]


def ranks(arm, seed):
    z = np.load(f'{R}/{arm}/seed{seed}/validation_epoch100.npz')
    p, n = z['positive'], z['negative']
    o = np.sort(n)
    return 1 + (len(n) - np.searchsorted(o, p, 'right')) + 0.5 * (np.searchsorted(o, p, 'right') - np.searchsorted(o, p, 'left'))


print('arms', ARMS, 'pool', len(np.load(f'{M}/CORRECT_POOL_20261022.npy')))
for name, m in MASKS.items():
    print(f'\n== {name}  n_pos={int(m.sum())} ==')
    for arm in ARMS:
        h50 = [float((ranks(arm, s)[m] <= 50).mean()) for s in range(3)]
        h10 = [float((ranks(arm, s)[m] <= 10).mean()) for s in range(3)]
        mrr = [float((1.0 / ranks(arm, s)[m]).mean()) for s in range(3)]
        print(f'  {arm:12s} H@10 {statistics.mean(h10):.5f}  H@50 {statistics.mean(h50):.5f}  MRR {statistics.mean(mrr):.5f}')
    for hi in ('RESP_SET', 'ANCHOR_ONLY'):
        if hi not in ARMS or 'M0' not in ARMS:
            continue
        for met, fn in (('H@50', lambda r, mm: (r[mm] <= 50).astype(float)), ('MRR', lambda r, mm: 1.0 / r[mm])):
            d = [float((fn(ranks(hi, s), m) - fn(ranks('M0', s), m)).mean()) for s in range(3)]
            sd = np.std(d, ddof=1)
            t = np.mean(d) / (sd / np.sqrt(3)) if sd else 0
            p = 2 * (1 - stats.t.cdf(abs(t), 2))
            print(f'    {hi}-M0 {met}: {np.mean(d):+.5f} +- {1.96*sd/np.sqrt(3):.5f} (seed t={t:+.2f}, p={p:.3f}) per-seed {[round(x,5) for x in d]}')
