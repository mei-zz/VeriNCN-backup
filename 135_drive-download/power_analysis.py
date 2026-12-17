"""Minimum detectable effect at 80% power for the CiteSeer 1:20 protocol."""
import numpy as np, os

B40 = r"E:/Z/后续实验结果_20261018/40_L3_RESPONSE_GRAPH100_20261021/results"
B41 = r"E:/Z/后续实验结果_20261018/41_L3_RAW_SET_CONTROL100_20261021/results"


def load(base, arm, seed):
    z = np.load(os.path.join(base, arm, 'seed%d' % seed, 'validation_epoch100.npz'))
    return z['positive'], z['negative']


def pq(pos, neg):
    pos = pos.reshape(-1, 1)
    worse = (neg >= pos).sum(1); better = (neg > pos).sum(1); eq = (neg == pos).sum(1)
    rank = 1 + (worse + better) / 2.0
    return 1.0 / rank, (neg < pos).mean(1) + 0.5 * eq / neg.shape[1]


Z = 1.96 + 0.8416
for a, b, ba, bb in [('RESP_SET', 'M0', B40, B40), ('RESP_SET', 'RAW_SET', B40, B41),
                     ('ANCHOR_ONLY', 'M0', None, B40)]:
    if ba is None:
        continue
    for metric in ('mrr', 'auc'):
        sds = []
        for s in range(3):
            pa, na = load(ba, a, s); pb, nb = load(bb, b, s)
            va = pq(pa, na)[0 if metric == 'mrr' else 1]
            vb = pq(pb, nb)[0 if metric == 'mrr' else 1]
            sds.append((va - vb).std(ddof=1))
        sd = float(np.mean(sds)); Q = len(va)
        mde = Z * sd / np.sqrt(Q)
        n_for = lambda d: (Z * sd / d) ** 2
        print(f"{a}-{b} {metric}: per-query SD(delta)={sd:.4f} Q={Q} "
              f"MDE80={mde:.4f} | n needed for 0.002={n_for(.002):.0f}, 0.005={n_for(.005):.0f}, 0.010={n_for(.010):.0f}")
