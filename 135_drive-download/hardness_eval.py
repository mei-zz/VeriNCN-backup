"""Hardness-stratified evaluation on the existing 100k collab pool.

For each arm/seed, rank positives against subsets of the shared pool defined by
common-neighbour count and endpoint degree. No new pairs, no new scoring.
"""
import numpy as np, statistics, json

C = '/home/zhoulihui/DCDLP_MAIN/PAPER_OGBL_COLLAB_20261019/cache'
R = '/home/zhoulihui/DCDLP_MAIN/L3_RESP_SET_COLLAB100_20261021/results'
A = '/home/zhoulihui/DCDLP_MAIN/L3_COLLAB_ANCHOR_20261022/results'

ptr = np.load(f'{C}/ptr.npy'); ix = np.load(f'{C}/ix.npy')
vpos = np.load(f'{C}/valid_pos.npy'); vneg = np.load(f'{C}/valid_neg.npy')
deg = np.diff(ptr)


def cn(a, b):
    """Common-neighbour count for index arrays."""
    out = np.zeros(len(a), np.int32)
    for i in range(len(a)):
        x, y = a[i], b[i]
        if deg[x] == 0 or deg[y] == 0:
            continue
        out[i] = np.intersect1d(ix[ptr[x]:ptr[x + 1]], ix[ptr[y]:ptr[y + 1]], assume_unique=True).size
    return out


cn_neg = cn(vneg[:, 0], vneg[:, 1])
print('negatives:', len(vneg), 'CN=0', int((cn_neg == 0).sum()), 'CN=1', int((cn_neg == 1).sum()),
      'CN>=2', int((cn_neg >= 2).sum()))
print('neg degree quantiles', np.quantile(np.minimum(deg[vneg[:, 0]], deg[vneg[:, 1]]), [.5, .9, .99]))


def ranks(arm, seed, mask):
    root = A if arm == 'ANCHOR_ONLY' else R
    z = np.load(f'{root}/{arm}/seed{seed}/validation_epoch100.npz')
    p, n = z['positive'], z['negative'][mask]
    o = np.sort(n)
    return 1 + (len(n) - np.searchsorted(o, p, 'right')) + 0.5 * (np.searchsorted(o, p, 'right') - np.searchsorted(o, p, 'left'))


MASKS = {
    'all': np.ones(len(vneg), bool),
    'CN=0 (easy)': cn_neg == 0,
    'CN>=1 (hard)': cn_neg >= 1,
    'CN>=2 (hardest)': cn_neg >= 2,
}
print('\narm          pool             n_neg   Hits@10   Hits@50     MRR')
for arm in ['M0', 'ANCHOR_ONLY', 'RESP_SET', 'RAW_SET']:
    for name, m in MASKS.items():
        rs = [ranks(arm, s, m) for s in range(3)]
        h10 = statistics.mean(float((r <= 10).mean()) for r in rs)
        h50 = statistics.mean(float((r <= 50).mean()) for r in rs)
        mrr = statistics.mean(float((1 / r).mean()) for r in rs)
        print(f'{arm:12s} {name:16s} {int(m.sum()):6d}  {h10:.5f}   {h50:.5f}  {mrr:.5f}')
