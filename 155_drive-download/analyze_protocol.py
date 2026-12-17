"""Saturation-aware protocol analysis: heuristics, difficulty strata, bootstrap CIs."""
import json, os, sys
import numpy as np
import scipy.sparse as sp

HERE = os.path.dirname(os.path.abspath(__file__))
SNAP = os.path.dirname(HERE)
DATA = os.path.join(SNAP, 'DATASETS', 'citation')
RUNS = os.path.join(HERE, 'resp_hn_runs')
OUT = os.path.join(HERE, 'PROTOCOL_ANALYSIS.json')


def load(ds):
    z = np.load(os.path.join(DATA, ds + '.npz'))
    return {k: z[k] for k in ('x', 'train', 'valid_pos', 'valid_neg')}


def graph_stats(train, n):
    g = sp.csr_matrix((np.ones(2 * len(train), np.float32),
                       (np.r_[train[:, 0], train[:, 1]], np.r_[train[:, 1], train[:, 0]])),
                      shape=(n, n))
    g.sum_duplicates(); g.data[:] = 1; g.sort_indices()
    deg = np.asarray(g.sum(1)).ravel().astype(np.float64)
    invlog = np.where(deg > 1, 1.0 / np.log(np.maximum(deg, 2.0)), 0.0)
    invdeg = np.where(deg > 0, 1.0 / np.maximum(deg, 1.0), 0.0)
    CN = (g @ g).tocsr()
    AA = (g @ sp.diags(invlog) @ g).tocsr()
    RA = (g @ sp.diags(invdeg) @ g).tocsr()
    return g, deg, CN, AA, RA


def pair_vals(M, pairs):
    pairs = np.asarray(pairs).reshape(-1, 2)
    return np.asarray(M[pairs[:, 0], pairs[:, 1]]).ravel().astype(np.float64)


def metrics(pos, neg):
    pos = np.asarray(pos).ravel(); neg = np.asarray(neg)
    ranks = 1 + (neg > pos[:, None]).sum(1) + 0.5 * (neg == pos[:, None]).sum(1)
    scores = np.r_[pos, neg.ravel()].astype(np.float64)
    labels = np.r_[np.ones(len(pos)), np.zeros(neg.size)]
    order = np.argsort(scores)
    sl = labels[order][::-1]
    tp = np.cumsum(sl)
    ap = float((tp / np.arange(1, len(scores) + 1) * sl).sum() / labels.sum())
    srt = np.argsort(scores); rk = np.empty(len(scores)); rk[srt] = np.arange(1, len(scores) + 1)
    auc = float((rk[labels == 1].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * neg.size))
    ce = float((np.logaddexp(0, scores) - labels * scores).mean())
    return dict(mrr=float((1.0 / ranks).mean()), ap=ap, auc=auc, ce=ce,
                hits10=float((ranks <= 10).mean()), hits20=float((ranks <= 20).mean()),
                mean_rank=float(ranks.mean()))


def strata_metrics(pos, neg, cn_neg):
    """Per-query ranks within CN buckets, plus pooled AP/AUC per bucket."""
    buckets = {'cn0': cn_neg == 0, 'cn1': cn_neg == 1, 'cn2': cn_neg >= 2}
    out = {}
    for name, mask in buckets.items():
        rows = []
        for i in range(len(pos)):
            m = mask[i]
            if not m.any(): continue
            r = 1 + (neg[i][m] > pos[i]).sum() + 0.5 * (neg[i][m] == pos[i]).sum()
            rows.append(1.0 / r)
        pooled_pos = [pos[i] for i in range(len(pos)) if mask[i].any()]
        pooled_neg = [neg[i][mask[i]] for i in range(len(pos)) if mask[i].any()]
        if pooled_pos:
            out[name] = dict(n_queries=len(rows), mrr=float(np.mean(rows)),
                             ap=metrics(np.asarray(pooled_pos), np.concatenate(pooled_neg))['ap'],
                             auc=metrics(np.asarray(pooled_pos), np.concatenate(pooled_neg))['auc'])
        else:
            out[name] = dict(n_queries=0)
    return out


def bootstrap_ci(pos, neg, fn, n_boot=1000, seed=20261022):
    rng = np.random.RandomState(seed); q = len(pos); vals = []
    for _ in range(n_boot):
        ix = rng.randint(q, size=q)
        vals.append(fn(pos[ix], neg[ix]))
    vals = np.asarray(vals)
    return [float(np.quantile(vals, 0.025)), float(np.quantile(vals, 0.975))]


def analyze_dataset(ds, heur_only=False):
    a = load(ds); n = len(a['x']); train = np.asarray(a['train'])
    vp = np.asarray(a['valid_pos']).reshape(-1, 2); vn = np.asarray(a['valid_neg']).reshape(-1, 2)
    g, deg, CN, AA, RA = graph_stats(train, n)
    hard = np.load(os.path.join(HERE, 'hard_pool_%s.npz' % ds), allow_pickle=True)
    hp = hard['positive']; hn = hard['negative'].reshape(-1, 2)
    q = len(vp); k = vn.shape[0] // q
    cn_pos = pair_vals(CN, vp); cn_rand = pair_vals(CN, vn).reshape(q, k)
    cn_hard = pair_vals(CN, hn).reshape(q, k)
    res = dict(dataset=ds, queries=q, negatives_per_query=k,
               saturation=dict(positive_cn_mean=float(cn_pos.mean()),
                               random_negative_cn_mean=float(cn_rand.mean()),
                               hard_negative_cn_mean=float(cn_hard.mean()),
                               positive_cn_hist=np.bincount(cn_pos.astype(int), minlength=6).tolist(),
                               random_cn_hist=np.bincount(cn_rand.ravel().astype(int), minlength=6).tolist(),
                               hard_cn_hist=np.bincount(cn_hard.ravel().astype(int), minlength=6).tolist()),
               heuristics={})
    # heuristic scores
    for name, mat in [('CN', CN), ('AA', AA), ('RA', RA)]:
        rp = pair_vals(mat, vp); rn = pair_vals(mat, vn).reshape(q, k)
        hpv = pair_vals(mat, hp); hnv = pair_vals(mat, hn).reshape(q, k)
        res['heuristics'][name] = dict(random=metrics(rp, rn), hard=metrics(hpv, hnv),
                                       strata_hard=strata_metrics(hpv, hnv, cn_hard))
    # learned scores if present
    if not heur_only:
        res['learned'] = {}
        for arm in ['M0_a2', 'RESP_SET_a2', 'RAW_SET_a2']:
            vals = []
            for s in range(3):
                p = os.path.join(RUNS, ds, arm, 'seed%d' % s, 'scores.npz')
                if not os.path.exists(p): continue
                z = np.load(p)
                vals.append(z)
            if not vals: continue
            # concatenate seeds for descriptive mean; per-seed metrics separately
            per_seed = []
            for z in vals:
                per_seed.append(dict(random=metrics(z['random_pos'], z['random_neg']),
                                     hard=metrics(z['hard_pos'], z['hard_neg']),
                                     strata_hard=strata_metrics(z['hard_pos'], z['hard_neg'], cn_hard)))
            res['learned'][arm] = dict(per_seed=per_seed)
    return res


def main():
    out = {}
    for ds in ['citeseer', 'cora', 'pubmed']:
        try:
            out[ds] = analyze_dataset(ds, heur_only=(ds == 'pubmed'))
            print('DONE', ds)
        except Exception as e:
            print('ERR', ds, e)
    with open(OUT, 'w') as f: json.dump(out, f, indent=2)
    # concise summary
    for ds, r in out.items():
        print('\n==', ds, '==')
        print('CN positive/random/hard', {k: round(v, 4) for k, v in r['saturation'].items() if 'mean' in k})
        for h, v in r['heuristics'].items():
            print(h, 'random', {k: round(v['random'][k], 4) for k in ['mrr', 'ap', 'auc']},
                  'hard', {k: round(v['hard'][k], 4) for k in ['mrr', 'ap', 'auc']})
            print('  strata', {s: {k: (round(x[k], 4) if isinstance(x[k], float) else x[k]) for k in ['n_queries', 'mrr', 'ap', 'auc']} for s, x in v['strata_hard'].items()})
        if 'learned' in r:
            for arm, v in r['learned'].items():
                means = {split: {m: float(np.mean([x[split][m] for x in v['per_seed']])) for m in ['mrr', 'ap', 'auc']} for split in ['random', 'hard']}
                print(arm, 'random', {k: round(x, 4) for k, x in means['random'].items()},
                      'hard', {k: round(x, 4) for k, x in means['hard'].items()})


if __name__ == '__main__':
    main()
