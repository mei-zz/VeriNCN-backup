"""Degree-stratified mechanism analysis + post-hoc degree gate, parameterised by dataset."""
import numpy as np, os, statistics, sys

ROOT = r"E:/Z/PAPER_INNOVATION_SNAPSHOT_20261021"
DS_NAME = sys.argv[1] if len(sys.argv) > 1 else 'citeseer'
NPZ = os.path.join(ROOT, "experiments", sys.argv[2] if len(sys.argv) > 2 else "anchor_npz")
SRC = sys.argv[3] if len(sys.argv) > 3 else "ANCHOR_SET"
DS = os.path.join(ROOT, f"DATASETS/citation/{DS_NAME}.npz")

d = np.load(DS)
train = d['train']; vpos = d['valid_pos']
n = int(max(train.max(), vpos.max())) + 1
deg = np.bincount(train.ravel(), minlength=n)
qdeg = np.minimum(deg[vpos[:, 0]], deg[vpos[:, 1]])
low = qdeg < 4
print(f"{DS_NAME}: queries={len(vpos)} deg<4={int(low.sum())} deg>=4={int((~low).sum())}")


def rank_vec(arm, seed):
    z = np.load(os.path.join(NPZ, f"{arm}_seed{seed}.npz"))
    pos, neg = z['positive'], z['negative']
    p = pos.reshape(-1, 1)
    worse = (neg >= p).sum(1); better = (neg > p).sum(1)
    return 1.0 + (worse + better) / 2.0


def auc_vec(arm, seed):
    z = np.load(os.path.join(NPZ, f"{arm}_seed{seed}.npz"))
    pos, neg = z['positive'].reshape(-1, 1), z['negative']
    eq = (neg == pos).sum(1)
    return (neg < pos).mean(1) + 0.5 * eq / neg.shape[1]


print("\nMRR by bucket, paired vs M0")
for arm in ['ANCHOR_ONLY', 'RESP_SET', 'ANCHOR_SET']:
    for label, mask in [('deg<4', low), ('deg>=4', ~low)]:
        ms, ds_ = [], []
        for s in range(3):
            ra = 1.0 / rank_vec(arm, s)[mask]; rb = 1.0 / rank_vec('M0', s)[mask]
            ms.append(ra.mean()); ds_.append(ra.mean() - rb.mean())
        print(f"{arm:12s} {label:7s} n={int(mask.sum()):4d} MRR={statistics.mean(ms):.6f} "
              f"delta={statistics.mean(ds_):+.6f} per-seed={[round(x,5) for x in ds_]}")

print("\nDegree gate: use {SRC} when deg<4 else M0 (post-hoc, no params)")
for metric in ('mrr', 'auc'):
    vals, deltas = [], []
    for s in range(3):
        if metric == 'mrr':
            ga = 1.0 / rank_vec(SRC, s); gb = 1.0 / rank_vec('M0', s); gated = np.where(low, ga, gb)
        else:
            ga = auc_vec(SRC, s); gb = auc_vec('M0', s); gated = np.where(low, ga, gb)
        vals.append(gated.mean()); deltas.append(gated.mean() - gb.mean())
    print(f"gated {metric}: mean={statistics.mean(vals):.6f} delta_vs_M0={statistics.mean(deltas):+.6f} "
          f"per-seed={[round(x,5) for x in deltas]}")
