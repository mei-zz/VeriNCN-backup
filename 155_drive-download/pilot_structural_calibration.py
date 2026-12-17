"""Pilot: can a structure-aware calibrator improve ranking on hard/strata pools?

Query-level 5-fold CV: fit a logistic calibrator on candidate pairs from four
folds, evaluate MRR/AP/AUC/ECE on the held-out queries.  This is a screening
experiment, not the final method; a real method must fit the calibrator on
training candidates only.
"""
import os, json
import numpy as np
import scipy.sparse as sp
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

HERE = os.path.dirname(os.path.abspath(__file__))
SNAP = os.path.dirname(HERE)
DATA = os.path.join(SNAP, 'DATASETS', 'citation')
RUNS = os.path.join(HERE, 'resp_hn_runs')


def load(ds):
    z = np.load(os.path.join(DATA, ds + '.npz'))
    return {k: z[k] for k in ('x', 'train', 'valid_pos', 'valid_neg')}


def graph(ds):
    a = load(ds); n = len(a['x']); tr = np.asarray(a['train'])
    g = sp.csr_matrix((np.ones(2 * len(tr), np.float32),
                       (np.r_[tr[:, 0], tr[:, 1]], np.r_[tr[:, 1], tr[:, 0]])), shape=(n, n))
    g.sum_duplicates(); g.data[:] = 1; g.sort_indices()
    deg = np.asarray(g.sum(1)).ravel().astype(np.float64)
    invlog = np.where(deg > 1, 1 / np.log(np.maximum(deg, 2)), 0.0)
    invdeg = np.where(deg > 0, 1 / np.maximum(deg, 1), 0.0)
    CN = (g @ g).tocsr(); AA = (g @ sp.diags(invlog) @ g).tocsr(); RA = (g @ sp.diags(invdeg) @ g).tocsr()
    return a, deg, CN, AA, RA


def feats(pairs, deg, CN, AA, RA, s):
    u, v = pairs[:, 0], pairs[:, 1]
    cn = np.asarray(CN[u, v]).ravel(); aa = np.asarray(AA[u, v]).ravel(); ra = np.asarray(RA[u, v]).ravel()
    du, dv = deg[u], deg[v]
    z = np.column_stack((s, np.log1p(cn), np.log1p(aa), np.log1p(ra), np.log1p(du), np.log1p(dv),
                         s * np.log1p(cn), s * np.log1p(du + dv)))
    return z


def metrics(pos, neg, prob=False):
    ranks = 1 + (neg > pos[:, None]).sum(1) + 0.5 * (neg == pos[:, None]).sum(1)
    scores = np.r_[pos, neg.ravel()].astype(np.float64)
    labels = np.r_[np.ones(len(pos)), np.zeros(neg.size)]
    order = np.argsort(scores); sl = labels[order][::-1]; tp = np.cumsum(sl)
    ap = float((tp / np.arange(1, len(scores) + 1) * sl).sum() / labels.sum())
    srt = np.argsort(scores); rk = np.empty(len(scores)); rk[srt] = np.arange(1, len(scores) + 1)
    auc = float((rk[labels == 1].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * neg.size))
    ce = float((np.logaddexp(0, scores) - labels * scores).mean())
    ece = float(np.mean(np.abs(scores - labels))) if prob else None
    return dict(mrr=float((1 / ranks).mean()), ap=ap, auc=auc, ce=ce, ece=ece)


def cv_calibrate(pairs, s, y, fold, feats_all):
    q = len(s) // 2  # pairs = positives then negatives per query? caller passes grouped
    pred = np.empty_like(s, dtype=np.float64)
    for f in range(5):
        tr = fold != f; te = fold == f
        if tr.sum() < 20 or te.sum() == 0: continue
        sc = StandardScaler().fit(feats_all[tr])
        clf = LogisticRegression(max_iter=2000, class_weight='balanced')
        clf.fit(sc.transform(feats_all[tr]), y[tr])
        pred[te] = clf.predict_proba(sc.transform(feats_all[te]))[:, 1]
    return pred


def run(ds, arm, seed, pool_name, score_key_pos, score_key_neg, bucket=None):
    a, deg, CN, AA, RA = graph(ds)
    z = np.load(os.path.join(RUNS, ds, arm + '_a3', 'seed%d' % seed, 'scores.npz'))
    pos = z[score_key_pos].astype(np.float64); neg = z[score_key_neg].astype(np.float64)
    q, k = neg.shape
    vp = np.asarray(a['valid_pos']).reshape(-1, 2)
    if pool_name == 'random':
        npairs = np.asarray(a['valid_neg']).reshape(-1, 2)
    elif pool_name == 'hard':
        hp = np.load(os.path.join(HERE, 'hard_pool_%s.npz' % ds), allow_pickle=True)
        npairs = hp['negative'].reshape(-1, 2)
    else:
        spool = np.load(os.path.join(HERE, 'strata_pool_%s.npz' % ds), allow_pickle=True)
        npairs = spool['negative'].reshape(-1, 2)
    allpairs = np.r_[vp, npairs]  # q + q*k
    s = np.r_[pos.ravel(), neg.ravel()]
    y = np.r_[np.ones(q), np.zeros(q * k)]
    # per-pair query id
    qid = np.r_[np.arange(q), np.repeat(np.arange(q), k)]
    feats_all = feats(allpairs, deg, CN, AA, RA, s)
    fold = qid % 5
    # need a single vector ordered [pos_0..pos_q-1, neg_0..neg_qk-1]; query id works
    pred = cv_calibrate(allpairs, s, y, fold, feats_all)
    # reshape predictions: positives first q, negatives q*k
    pp = pred[:q]; nn = pred[q:].reshape(q, k)
    raw = metrics(pos, neg, prob=True)
    cal = metrics(pp, nn, prob=True)
    return dict(dataset=ds, arm=arm, seed=seed, pool=pool_name, raw=raw, calibrated=cal,
                delta_mrr=cal['mrr'] - raw['mrr'], delta_ap=cal['ap'] - raw['ap'],
                delta_auc=cal['auc'] - raw['auc'])


def main():
    out = []
    for ds in ['citeseer', 'cora']:
        for arm in ['M0', 'RESP_SET', 'RAW_SET']:
            for seed in [0, 1, 2]:
                for pool in ['random', 'hard', 'strata']:
                    try:
                        r = run(ds, arm, seed, pool, 'random_pos' if pool == 'random' else ('hard_pos' if pool == 'hard' else 'strata_pos'),
                                'random_neg' if pool == 'random' else ('hard_neg' if pool == 'hard' else 'strata_neg'))
                        out.append(r)
                    except Exception as e:
                        print('ERR', ds, arm, seed, pool, e)
    # summary
    for ds in ['citeseer', 'cora']:
        for pool in ['random', 'hard', 'strata']:
            for arm in ['M0', 'RESP_SET', 'RAW_SET']:
                rows = [r for r in out if r['dataset'] == ds and r['pool'] == pool and r['arm'] == arm]
                if not rows: continue
                print(ds, pool, arm, 'raw', {m: round(float(np.mean([r['raw'][m] for r in rows])), 4) for m in ['mrr', 'ap', 'auc']},
                      'cal', {m: round(float(np.mean([r['calibrated'][m] for r in rows])), 4) for m in ['mrr', 'ap', 'auc']},
                      'dMRR', round(float(np.mean([r['delta_mrr'] for r in rows])), 4))
    with open(os.path.join(HERE, 'STRUCT_CAL_PILOT.json'), 'w') as f: json.dump(out, f, indent=2)


if __name__ == '__main__':
    main()
