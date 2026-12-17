"""Zero-retraining alpha sweep: blend host and head scores on ogbl-collab validation."""
import numpy as np, statistics, os

R = '/home/zhoulihui/DCDLP_MAIN/L3_RESP_SET_COLLAB100_20261021/results'
A = '/home/zhoulihui/DCDLP_MAIN/L3_COLLAB_ANCHOR_20261022/results'


def scores(arm, seed):
    root = A if arm == 'ANCHOR_ONLY' else R
    z = np.load(f'{root}/{arm}/seed{seed}/validation_epoch100.npz')
    return z['positive'].astype(np.float64), z['negative'].astype(np.float64)


def metrics(pos, neg):
    o = np.sort(neg)
    r = 1 + (len(neg) - np.searchsorted(o, pos, 'right')) + 0.5 * (np.searchsorted(o, pos, 'right') - np.searchsorted(o, pos, 'left'))
    return dict(h10=float((r <= 10).mean()), h50=float((r <= 50).mean()), mrr=float((1 / r).mean())), r


print('score scales (mean/std):')
for arm in ('M0', 'RESP_SET', 'ANCHOR_ONLY'):
    p, n = scores(arm, 0)
    print(f'  {arm:12s} pos {p.mean():.3f}/{p.std():.3f}  neg {n.mean():.3f}/{n.std():.3f}')

for head in ('RESP_SET', 'ANCHOR_ONLY'):
    print(f'\n=== host + alpha*(head-host), head={head} ===')
    print('alpha   h10      h50      mrr      dH50      dMRR   seeds_h50+')
    for alpha in [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]:
        hs, h50s, mrrs, d50, dmrr, pos_seeds = [], [], [], [], [], 0
        for s in range(3):
            pm, nm = scores('M0', s)
            ph, nh = scores(head, s)
            # blend scores; negatives and positives scale identically
            pb = (1 - alpha) * pm + alpha * ph
            nb = (1 - alpha) * nm + alpha * nh
            mb, _ = metrics(pb, nb)
            m0, _ = metrics(pm, nm)
            hs.append(mb['h10']); h50s.append(mb['h50']); mrrs.append(mb['mrr'])
            d50.append(mb['h50'] - m0['h50']); dmrr.append(mb['mrr'] - m0['mrr'])
            pos_seeds += int(mb['h50'] > m0['h50'])
        print(f'{alpha:4.1f}  {statistics.mean(hs):.5f}  {statistics.mean(h50s):.5f}  {statistics.mean(mrrs):.5f}  '
              f'{statistics.mean(d50):+.5f}  {statistics.mean(dmrr):+.5f}   {pos_seeds}/3')
