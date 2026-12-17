"""Pilot: label-free local competition normalization (LCN) of link scores.

For each query, candidates are bucketed by structural difficulty (CN bucket);
a candidate's score is compared with the other candidates in its own bucket.
Variants: subtract bucket mean, z-score within bucket, or subtract a global
CN-conditional baseline.  No labels are used by the rule.
"""
import os, json
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SNAP = os.path.dirname(HERE)
DATA = os.path.join(SNAP, 'DATASETS', 'citation')
RUNS = os.path.join(HERE, 'resp_hn_runs')


def load(ds):
    z = np.load(os.path.join(DATA, ds + '.npz'))
    return {k: z[k] for k in ('x', 'train', 'valid_pos', 'valid_neg')}


def cn_of(pairs, ds):
    a = load(ds); n = len(a['x']); tr = np.asarray(a['train'])
    import scipy.sparse as sp
    g = sp.csr_matrix((np.ones(2 * len(tr), np.float32),
                       (np.r_[tr[:, 0], tr[:, 1]], np.r_[tr[:, 1], tr[:, 0]])), shape=(n, n))
    g.sum_duplicates(); g.data[:] = 1; g.sort_indices()
    CN = (g @ g).tocsr()
    p = np.asarray(pairs).reshape(-1, 2)
    return np.asarray(CN[p[:, 0], p[:, 1]]).ravel()


def metrics(pos, neg):
    ranks = 1 + (neg > pos[:, None]).sum(1) + 0.5 * (neg == pos[:, None]).sum(1)
    scores = np.r_[pos, neg.ravel()].astype(np.float64)
    labels = np.r_[np.ones(len(pos)), np.zeros(neg.size)]
    order = np.argsort(scores); sl = labels[order][::-1]; tp = np.cumsum(sl)
    ap = float((tp / np.arange(1, len(scores) + 1) * sl).sum() / labels.sum())
    srt = np.argsort(scores); rk = np.empty(len(scores)); rk[srt] = np.arange(1, len(scores) + 1)
    auc = float((rk[labels == 1].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * neg.size))
    return dict(mrr=float((1 / ranks).mean()), ap=ap, auc=auc,
                hits10=float((ranks <= 10).mean()), hits20=float((ranks <= 20).mean()))


def adjust(pos, neg, cn_pos, cn_neg, mode):
    q, k = neg.shape
    pp = pos.copy(); nn = neg.copy()
    for i in range(q):
        all_s = np.r_[pos[i], neg[i]]; all_c = np.r_[cn_pos[i], cn_neg[i]]
        buckets = [0, 1, 2]
        for b in buckets:
            m = (all_c >= 2) if b == 2 else (all_c == b)
            if m.sum() < 2: continue
            mu = all_s[m].mean(); sd = all_s[m].std() + 1e-8
            if mode == 'mean':
                all_s[m] = all_s[m] - mu
            elif mode == 'z':
                all_s[m] = (all_s[m] - mu) / sd
            elif mode == 'rank':
                order = np.argsort(all_s[m]); r = np.empty(m.sum()); r[order] = np.arange(m.sum())
                all_s[m] = r / max(m.sum() - 1, 1)
        pp[i] = all_s[0]; nn[i] = all_s[1:]
    return pp, nn


def run(ds, arm, seed, pool):
    z = np.load(os.path.join(RUNS, ds, arm + '_a3', 'seed%d' % seed, 'scores.npz'))
    pos = z['random_pos' if pool == 'random' else ('hard_pos' if pool == 'hard' else 'strata_pos')].astype(np.float64)
    neg = z['random_neg' if pool == 'random' else ('hard_neg' if pool == 'hard' else 'strata_neg')].astype(np.float64)
    a = load(ds); vp = np.asarray(a['valid_pos']).reshape(-1, 2)
    if pool == 'random': npairs = np.asarray(a['valid_neg']).reshape(-1, 2)
    elif pool == 'hard': npairs = np.load(os.path.join(HERE, 'hard_pool_%s.npz' % ds), allow_pickle=True)['negative'].reshape(-1, 2)
    else: npairs = np.load(os.path.join(HERE, 'strata_pool_%s.npz' % ds), allow_pickle=True)['negative'].reshape(-1, 2)
    q, k = neg.shape
    cn_pos = cn_of(vp, ds); cn_neg = cn_of(npairs, ds).reshape(q, k)
    out = {'raw': metrics(pos, neg)}
    for mode in ['mean', 'z', 'rank']:
        pp, nn = adjust(pos, neg, cn_pos, cn_neg, mode)
        out[mode] = metrics(pp, nn)
    return out


def main():
    res = {}
    for ds in ['citeseer', 'cora']:
        for arm in ['M0', 'RESP_SET', 'RAW_SET']:
            for pool in ['random', 'hard', 'strata']:
                rows = [run(ds, arm, s, pool) for s in [0, 1, 2]]
                agg = {mode: {m: float(np.mean([r[mode][m] for r in rows])) for m in ['mrr', 'ap', 'auc']}
                       for mode in ['raw', 'mean', 'z', 'rank']}
                res[(ds, arm, pool)] = agg
                print(ds, arm, pool, 'raw %.4f' % agg['raw']['mrr'],
                      'mean %.4f' % agg['mean']['mrr'], 'z %.4f' % agg['z']['mrr'], 'rank %.4f' % agg['rank']['mrr'])
    with open(os.path.join(HERE, 'LOCAL_COMPETITION_PILOT.json'), 'w') as f:
        json.dump({f'{a}|{b}|{c}': v for (a, b, c), v in res.items()}, f, indent=2)


if __name__ == '__main__':
    main()
