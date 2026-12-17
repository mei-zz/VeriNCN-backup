"""Degree-stratified mechanism analysis of the anchored-head experiment."""
import numpy as np, itertools, os, statistics

ROOT = r"E:/Z/PAPER_INNOVATION_SNAPSHOT_20261021"
DS = os.path.join(ROOT, "DATASETS/citation/citeseer.npz")
NPZ = os.path.join(ROOT, "experiments/anchor_npz")

d = np.load(DS)
train = d['train']; vpos = d['valid_pos']
n = int(max(train.max(), vpos.max())) + 1
deg = np.bincount(train.ravel(), minlength=n)
qdeg = np.minimum(deg[vpos[:, 0]], deg[vpos[:, 1]])
print("queries", len(vpos), "deg<4", int((qdeg < 4).sum()), "deg>=4", int((qdeg >= 4).sum()))


def ranks(arm, seed):
    z = np.load(os.path.join(NPZ, f"{arm}_seed{seed}.npz"))
    pos, neg = z['positive'], z['negative']
    p = pos.reshape(-1, 1)
    worse = (neg >= p).sum(1); better = (neg > p).sum(1)
    return 1.0 + (worse + better) / 2.0


def mrr_by_bucket(arm, seed, mask):
    r = ranks(arm, seed)
    return r[mask]


base = 'M0'
print("\nMRR by degree bucket (mean over queries), per seed, and paired delta vs M0")
for arm in ['ANCHOR_ONLY', 'RESP_SET', 'ANCHOR_SET']:
    for label, mask in [('deg<4', qdeg < 4), ('deg>=4', qdeg >= 4)]:
        ms, ds_ = [], []
        for s in range(3):
            ra = 1.0 / mrr_by_bucket(arm, s, mask)
            rb = 1.0 / mrr_by_bucket(base, s, mask)
            ms.append(ra.mean()); ds_.append(ra.mean() - rb.mean())
        print(f"{arm:12s} {label:7s} n={int(mask.sum()):3d} "
              f"MRR={statistics.mean(ms):.6f} delta_vs_M0={statistics.mean(ds_):+.6f} "
              f"per-seed={[round(x, 5) for x in ds_]}")
