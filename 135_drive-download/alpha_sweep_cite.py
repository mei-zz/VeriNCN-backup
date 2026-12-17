"""Alpha sweep for citation/PubMed saved scores: host + alpha*(head-host)."""
import numpy as np, statistics, sys

DS = sys.argv[1] if len(sys.argv) > 1 else 'citeseer'
ROOT = ('/home/zhoulihui/DCDLP_MAIN/L3_ANCHOR_SET100_20261021/results' if DS == 'citeseer'
        else '/home/zhoulihui/DCDLP_MAIN/L3_ANCHOR_PUBMED_20261022/results')


def scores(arm, seed):
    z = np.load(f'{ROOT}/{arm}/seed{seed}/validation_epoch100.npz')
    return z['positive'].astype(np.float64), z['negative'].astype(np.float64)


def metrics(pos, neg):
    p = pos.reshape(-1, 1)
    r = 1 + ((neg >= p).sum(1) + (neg > p).sum(1)) / 2.0
    return dict(h10=float((r <= 10).mean()), h20=float((r <= 20).mean()), mrr=float((1 / r).mean()))


print(f'=== {DS}: host + alpha*(ANCHOR_ONLY-host) ===')
print('alpha     mrr       h10      h20     dH20      dMRR   seeds_mrr+/seeds_h20+')
for alpha in [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.7, 1.0]:
    ms = []
    for s in range(3):
        pm, nm = scores('M0', s)
        ph, nh = scores('ANCHOR_ONLY', s)
        mb = metrics((1 - alpha) * pm + alpha * ph, (1 - alpha) * nm + alpha * nh)
        m0 = metrics(pm, nm)
        ms.append((mb, m0))
    dm = [b['mrr'] - a['mrr'] for b, a in ms]
    dh = [b['h20'] - a['h20'] for b, a in ms]
    print(f'{alpha:4.1f}  {statistics.mean(b["mrr"] for b, _ in ms):.6f}  '
          f'{statistics.mean(b["h10"] for b, _ in ms):.5f}  {statistics.mean(b["h20"] for b, _ in ms):.5f}  '
          f'{statistics.mean(dh):+.6f}  {statistics.mean(dm):+.6f}   '
          f'{sum(x > 0 for x in dm)}/3, {sum(x > 0 for x in dh)}/3')
