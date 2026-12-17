"""Paired analysis for ogbl-collab validation scores (shared 100k pool)."""
import numpy as np, os, glob, statistics, sys

ROOTS = {
    'M0': '/home/zhoulihui/DCDLP_MAIN/L3_RESP_SET_COLLAB100_20261021/results',
    'RESP_SET': '/home/zhoulihui/DCDLP_MAIN/L3_RESP_SET_COLLAB100_20261021/results',
    'RAW_SET': '/home/zhoulihui/DCDLP_MAIN/L3_RESP_SET_COLLAB100_20261021/results',
    'ANCHOR_ONLY': '/home/zhoulihui/DCDLP_MAIN/L3_COLLAB_ANCHOR_20261022/results',
}


def ranks(arm, seed):
    p = f"{ROOTS[arm]}/{arm}/seed{seed}/validation_epoch100.npz"
    z = np.load(p)
    pos, neg = z['positive'], z['negative']
    assert pos.ndim == 1 and neg.ndim == 1, (arm, seed, pos.shape, neg.shape)
    ordered = np.sort(neg)
    left = np.searchsorted(ordered, pos, 'left'); right = np.searchsorted(ordered, pos, 'right')
    return 1.0 + (len(neg) - right) + 0.5 * (right - left)


def metrics(r):
    return dict(hits10=float((r <= 10).mean()), hits50=float((r <= 50).mean()),
                hits100=float((r <= 100).mean()), mrr=float((1.0 / r).mean()))


arms = [a for a in ROOTS if glob.glob(f"{ROOTS[a]}/{a}/seed0/validation_epoch100.npz")]
seeds = [s for s in range(3) if all(os.path.exists(f"{ROOTS[a]}/{a}/seed{s}/validation_epoch100.npz") for a in arms)]
print('arms', arms, 'complete seeds', seeds)
for a in arms:
    ms = [metrics(ranks(a, s)) for s in seeds]
    print(a, {k: round(statistics.mean(m[k] for m in ms), 6) for k in ms[0]})

for hi in ['ANCHOR_ONLY', 'RESP_SET', 'RAW_SET']:
    if hi not in arms or 'M0' not in arms:
        continue
    for met in ['hits50', 'hits10', 'mrr']:
        ds = []
        for s in seeds:
            rh, rb = ranks(hi, s), ranks('M0', s)
            vh = (rh <= 50).astype(float) if met == 'hits50' else ((rh <= 10).astype(float) if met == 'hits10' else 1.0 / rh)
            vb = (rb <= 50).astype(float) if met == 'hits50' else ((rb <= 10).astype(float) if met == 'hits10' else 1.0 / rb)
            d = vh - vb
            ds.append((float(d.mean()), float(1.96 * d.std(ddof=1) / np.sqrt(len(d)))))
        print(f"{hi}-M0 {met}: mean={statistics.mean(x[0] for x in ds):+.6f} "
              f"per-seed={[round(x[0],5) for x in ds]} ci95~{statistics.mean(x[1] for x in ds):.5f}")
