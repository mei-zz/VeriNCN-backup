"""Degree-stratified analysis of ogbl-collab validation (shared 100k pool)."""
import numpy as np, statistics, os

CACHE = '/home/zhoulihui/DCDLP_MAIN/PAPER_OGBL_COLLAB_20261019/cache'
R = {
    'M0': '/home/zhoulihui/DCDLP_MAIN/L3_RESP_SET_COLLAB100_20261021/results/M0',
    'ANCHOR_ONLY': '/home/zhoulihui/DCDLP_MAIN/L3_COLLAB_ANCHOR_20261022/results/ANCHOR_ONLY',
}

ptr = np.load(f'{CACHE}/ptr.npy')
deg = np.diff(ptr)
vpos = np.load(f'{CACHE}/valid_pos.npy')
qdeg = np.minimum(deg[vpos[:, 0]], deg[vpos[:, 1]])
print('queries', len(vpos), 'deg<4', int((qdeg < 4).sum()), 'deg>=4', int((qdeg >= 4).sum()),
      'deg quantiles', np.quantile(qdeg, [.1, .25, .5, .75, .9]))

low = qdeg < 4


def ranks(arm, seed):
    z = np.load(f"{R[arm]}/seed{seed}/validation_epoch100.npz")
    pos, neg = z['positive'], z['negative']
    o = np.sort(neg)
    return 1.0 + (len(neg) - np.searchsorted(o, pos, 'right')) + 0.5 * (
        np.searchsorted(o, pos, 'right') - np.searchsorted(o, pos, 'left'))


seeds = [s for s in range(3) if os.path.exists(f"{R['ANCHOR_ONLY']}/seed{s}/validation_epoch100.npz")]
print('seeds', seeds)
for label, mask in [('deg<4', low), ('deg>=4', ~low), ('all', np.ones_like(low))]:
    ds = []
    for s in seeds:
        ra, rb = ranks('ANCHOR_ONLY', s), ranks('M0', s)
        ha, hb = (ra <= 50).astype(float), (rb <= 50).astype(float)
        ds.append(float((ha - hb)[mask].mean()))
    print(f"ANCHOR_ONLY-M0 hits50 {label:6s} n={int(mask.sum()):6d} mean={statistics.mean(ds):+.6f} per-seed={[round(x,5) for x in ds]}")

# gated rule: head for deg<4, M0 otherwise
for s in seeds:
    ra, rb = ranks('ANCHOR_ONLY', s), ranks('M0', s)
    g = np.where(low, (ra <= 50), (rb <= 50)).astype(float)
    print('gated hits50 seed', s, round(float(g.mean()), 6), 'delta', round(float(g.mean() - (rb <= 50).mean()), 6))
