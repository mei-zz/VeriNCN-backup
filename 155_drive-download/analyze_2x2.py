"""2x2 controlled attribution: random, hard, difficulty-stratified pools."""
import json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(HERE, 'resp_hn_runs')
OUT = os.path.join(HERE, 'TWO_BY_TWO.json')
ARMS = ['M0', 'RESP_SET', 'RAW_SET']
SEEDS = [0, 1, 2]


def metrics(pos, neg):
    pos = np.asarray(pos).ravel(); neg = np.asarray(neg)
    ranks = 1 + (neg > pos[:, None]).sum(1) + 0.5 * (neg == pos[:, None]).sum(1)
    scores = np.r_[pos, neg.ravel()].astype(np.float64)
    labels = np.r_[np.ones(len(pos)), np.zeros(neg.size)]
    order = np.argsort(scores); sl = labels[order][::-1]; tp = np.cumsum(sl)
    ap = float((tp / np.arange(1, len(scores) + 1) * sl).sum() / labels.sum())
    srt = np.argsort(scores); rk = np.empty(len(scores)); rk[srt] = np.arange(1, len(scores) + 1)
    auc = float((rk[labels == 1].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * neg.size))
    ce = float((np.logaddexp(0, scores) - labels * scores).mean())
    return dict(mrr=float((1.0 / ranks).mean()), ap=ap, auc=auc, ce=ce,
                hits10=float((ranks <= 10).mean()), hits20=float((ranks <= 20).mean()))


def ranks_of(pos, neg):
    pos = np.asarray(pos).ravel(); neg = np.asarray(neg)
    return 1 + (neg > pos[:, None]).sum(1) + 0.5 * (neg == pos[:, None]).sum(1)


def strata_metrics(pos, neg, bucket):
    out = {}
    for b, name in enumerate(['cn0', 'cn1', 'cn2']):
        mask = bucket == b
        rows = []
        for i in range(len(pos)):
            if not mask[i].any(): continue
            rows.append(1.0 / (1 + (neg[i][mask[i]] > pos[i]).sum() + 0.5 * (neg[i][mask[i]] == pos[i]).sum()))
        pp = [pos[i] for i in range(len(pos)) if mask[i].any()]
        nn = [neg[i][mask[i]] for i in range(len(pos)) if mask[i].any()]
        if pp:
            m = metrics(np.asarray(pp), np.concatenate(nn))
            out[name] = dict(n_queries=len(rows), mrr=float(np.mean(rows)), ap=m['ap'], auc=m['auc'])
        else:
            out[name] = dict(n_queries=0)
    return out


def paired_mrr_ci(pa, na, pb, nb, n_boot=2000, seed=20261022):
    ra = 1.0 / ranks_of(pa, na); rb = 1.0 / ranks_of(pb, nb)
    d = ra - rb; rng = np.random.RandomState(seed); q = len(d); vals = []
    for _ in range(n_boot):
        ix = rng.randint(q, size=q); vals.append(float(d[ix].mean()))
    return dict(mean=float(d.mean()), ci=[float(np.quantile(vals, .025)), float(np.quantile(vals, .975))],
                wins=int((d > 0).sum()), losses=int((d < 0).sum()), n=q)


def load_scores(ds, arm, seed):
    return np.load(os.path.join(RUNS, ds, arm + '_a3', 'seed%d' % seed, 'scores.npz'))


def main():
    out = {'datasets': {}, 'paired': {}}
    for ds in ['citeseer', 'cora']:
        z = np.load(os.path.join(HERE, 'strata_pool_%s.npz' % ds), allow_pickle=True)
        bucket = z['bucket']
        rows = {}
        for arm in ARMS:
            per_seed = []
            for s in SEEDS:
                sc = load_scores(ds, arm, s)
                per_seed.append(dict(random=metrics(sc['random_pos'], sc['random_neg']),
                                     hard=metrics(sc['hard_pos'], sc['hard_neg']),
                                     strata=strata_metrics(sc['strata_pos'], sc['strata_neg'], bucket)))
            rows[arm] = per_seed
        out['datasets'][ds] = rows
        # paired comparisons per seed + mean
        pairs = {}
        for a, b in [('RESP_SET', 'M0'), ('RAW_SET', 'M0'), ('RAW_SET', 'RESP_SET')]:
            item = {}
            for split, pk, nk in [('random', 'random_pos', 'random_neg'), ('hard', 'hard_pos', 'hard_neg'),
                                  ('strata', 'strata_pos', 'strata_neg')]:
                ci = []
                for s in SEEDS:
                    sa = load_scores(ds, a, s); sb = load_scores(ds, b, s)
                    ci.append(paired_mrr_ci(sa[pk], sa[nk], sb[pk], sb[nk], seed=20261022 + s))
                item[split] = dict(per_seed=ci, mean_delta=float(np.mean([c['mean'] for c in ci])),
                                   wins_seeds=int(sum(c['mean'] > 0 for c in ci)))
            pairs[a + '-' + b] = item
        out['paired'][ds] = pairs
    with open(OUT, 'w') as f: json.dump(out, f, indent=2)
    # print compact table
    for ds, rows in out['datasets'].items():
        print('\n==', ds, '==')
        for arm in ARMS:
            r = rows[arm]
            print(arm, 'random', {k: round(float(np.mean([x['random'][k] for x in r])), 4) for k in ['mrr', 'ap', 'auc', 'ce']},
                  'hard', {k: round(float(np.mean([x['hard'][k] for x in r])), 4) for k in ['mrr', 'ap', 'auc']})
            print('  strata', {b: {k: round(float(np.mean([x['strata'][b][k] for x in r])), 4) for k in ['mrr', 'ap', 'auc']} for b in ['cn0', 'cn1', 'cn2']})
        for p, v in out['paired'][ds].items():
            print(p, {s: (round(v[s]['mean_delta'], 4), v[s]['wins_seeds']) for s in ['random', 'hard', 'strata']})


if __name__ == '__main__':
    main()
