"""Pilot: label-free pool-diversity gate for Local Competition Normalization.

LCN subtracts the within-query CN-bucket mean from each candidate score.  It is
only applied when the candidate set is structurally diverse enough; otherwise
the raw ranking is kept.  Gate uses candidate structure only, never labels.
"""
import os, json
import numpy as np
import scipy.sparse as sp

HERE = os.path.dirname(os.path.abspath(__file__))
SNAP = os.path.dirname(HERE)
DATA = os.path.join(SNAP, 'DATASETS', 'citation')
RUNS = os.path.join(HERE, 'resp_hn_runs')


def load(ds):
    z = np.load(os.path.join(DATA, ds + '.npz'))
    return {k: z[k] for k in ('x', 'train', 'valid_pos', 'valid_neg')}


def cn_of(pairs, ds):
    a = load(ds); n = len(a['x']); tr = np.asarray(a['train'])
    g = sp.csr_matrix((np.ones(2 * len(tr), np.float32),
                       (np.r_[tr[:, 0], tr[:, 1]], np.r_[tr[:, 1], tr[:, 0]])), shape=(n, n))
    g.sum_duplicates(); g.data[:] = 1; g.sort_indices()
    CN = (g @ g).tocsr(); p = np.asarray(pairs).reshape(-1, 2)
    return np.asarray(CN[p[:, 0], p[:, 1]]).ravel()


def metrics(pos, neg):
    ranks = 1 + (neg > pos[:, None]).sum(1) + 0.5 * (neg == pos[:, None]).sum(1)
    scores = np.r_[pos, neg.ravel()].astype(np.float64)
    labels = np.r_[np.ones(len(pos)), np.zeros(neg.size)]
    order = np.argsort(scores); sl = labels[order][::-1]; tp = np.cumsum(sl)
    ap = float((tp / np.arange(1, len(scores) + 1) * sl).sum() / labels.sum())
    srt = np.argsort(scores); rk = np.empty(len(scores)); rk[srt] = np.arange(1, len(scores) + 1)
    auc = float((rk[labels == 1].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * neg.size))
    return dict(mrr=float((1 / ranks).mean()), ap=ap, auc=auc)


def lcn_query(pos, neg, cn_pos, cn_neg, min_bucket, min_buckets, mode='mean'):
    """Adjust only if >=min_buckets buckets have >=min_bucket candidates."""
    q, k = neg.shape
    pp = pos.copy(); nn = neg.copy(); used = 0
    for i in range(q):
        s = np.r_[pos[i], neg[i]]; c = np.r_[cn_pos[i], cn_neg[i]]
        present = []
        for b in [0, 1, 2]:
            m = (c >= 2) if b == 2 else (c == b)
            if m.sum() >= min_bucket: present.append(b)
        if len(present) < min_buckets: continue
        used += 1
        for b in present:
            m = (c >= 2) if b == 2 else (c == b)
            mu = s[m].mean()
            if mode == 'mean': s[m] = s[m] - mu
            elif mode == 'z': s[m] = (s[m] - mu) / (s[m].std() + 1e-8)
        pp[i] = s[0]; nn[i] = s[1:]
    return pp, nn, used


def run(ds, arm, seed, pool, min_bucket, min_buckets):
    z = np.load(os.path.join(RUNS, ds, arm + '_a3', 'seed%d' % seed, 'scores.npz'))
    pos = z['random_pos' if pool == 'random' else ('hard_pos' if pool == 'hard' else 'strata_pos')].astype(np.float64)
    neg = z['random_neg' if pool == 'random' else ('hard_neg' if pool == 'hard' else 'strata_neg')].astype(np.float64)
    a = load(ds); vp = np.asarray(a['valid_pos']).reshape(-1, 2)
    if pool == 'random': npairs = np.asarray(a['valid_neg']).reshape(-1, 2)
    elif pool == 'hard': npairs = np.load(os.path.join(HERE, 'hard_pool_%s.npz' % ds), allow_pickle=True)['negative'].reshape(-1, 2)
    else: npairs = np.load(os.path.join(HERE, 'strata_pool_%s.npz' % ds), allow_pickle=True)['negative'].reshape(-1, 2)
    q, k = neg.shape
    cn_pos = cn_of(vp, ds); cn_neg = cn_of(npairs, ds).reshape(q, k)
    raw = metrics(pos, neg)
    pp, nn, used = lcn_query(pos, neg, cn_pos, cn_neg, min_bucket, min_buckets)
    adj = metrics(pp, nn)
    return raw, adj, used, q


def main():
    configs = [(2, 2), (2, 3), (3, 2), (3, 3), (5, 2), (5, 3)]
    for cfg in configs:
        print('\nCONFIG min_bucket=%d min_buckets=%d' % cfg)
        for ds in ['citeseer', 'cora']:
            for pool in ['random', 'hard', 'strata']:
                for arm in ['M0', 'RESP_SET', 'RAW_SET']:
                    raws = []; adjs = []; useds = []
                    for s in [0, 1, 2]:
                        raw, adj, used, q = run(ds, arm, s, pool, *cfg)
                        raws.append(raw); adjs.append(adj); useds.append(used / q)
                    print(ds, pool, arm, 'raw %.4f adj %.4f dMRR %+.4f used %.2f' % (
                        np.mean([r['mrr'] for r in raws]), np.mean([r['mrr'] for r in adjs]),
                        np.mean([a['mrr'] - r['mrr'] for a, r in zip(adjs, raws)]), np.mean(useds)))


if __name__ == '__main__':
    main()
