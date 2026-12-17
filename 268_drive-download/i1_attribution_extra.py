"""Local zero-training extension of the I1 rank/count attribution.

Reuses the archived BUDGET20 per-candidate validation scores and the frozen
validation fixtures. Reproduces the server overall deltas, then adds the
zero-token split and rank-association diagnostics. No training, no test.
"""
import json
import os
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent
ARCH = Path(os.environ.get('BUDGET20_ARCHIVE', r'E:/Z/后续实验结果_20261018/01_BUDGET20_20epoch_validation'))
FIX = PROJ / 'PAPER_REVIEW_COMPLETION_20261018' / 'validation_fixtures'
VF = PROJ / 'result/PAPER_FINAL_EXPERIMENTS/runtime/dsr32/data/FINAL'
DATASETS = ('cora', 'pubmed', 'citeseer')
SEEDS = range(10)
FEATURES = ('T', 'S', 'degree_sum', 'rank_std', 'rank_unique_frac')


def read_scores(ds, seed, arm, epoch):
    path = ARCH / 'training' / ds / ('seed_' + str(seed)) / arm / ('validation_scores_epoch' + str(epoch) + '.npz')
    with np.load(path, allow_pickle=False) as z:
        pos = z['positive'].astype(np.float64).ravel()
        neg = z['negative'].astype(np.float64)
    rank = 1.0 + 0.5 * ((neg >= pos[:, None]).sum(1) + (neg > pos[:, None]).sum(1))
    return 1.0 / rank


def qbins(values):
    order = np.argsort(values, kind='stable')
    return [g for g in np.array_split(order, 4) if len(g)]


def boot_ci(d, seed=20261018, draws=10000):
    rng = np.random.RandomState(seed)
    boot = d[rng.randint(len(d), size=(draws, len(d)))].mean(1)
    return [float(np.quantile(boot, .025)), float(np.quantile(boot, .975))]


def spearman(x, y):
    rx = np.argsort(np.argsort(x, kind='stable'), kind='stable').astype(np.float64)
    ry = np.argsort(np.argsort(y, kind='stable'), kind='stable').astype(np.float64)
    rx = (rx - rx.mean()) / rx.std()
    ry = (ry - ry.mean()) / ry.std()
    return float((rx * ry).mean())


def perm_p(x, y, rho, draws=5000, seed=20261018):
    rng = np.random.RandomState(seed)
    rx = np.argsort(np.argsort(x, kind='stable'), kind='stable').astype(np.float64)
    rx = (rx - rx.mean()) / rx.std()
    ry = np.argsort(np.argsort(y, kind='stable'), kind='stable').astype(np.float64)
    ry = (ry - ry.mean()) / ry.std()
    hits = 0
    for _ in range(draws):
        rng.shuffle(ry)
        if abs(float((rx * ry).mean())) >= abs(rho):
            hits += 1
    return (hits + 1) / (draws + 1)


def holm(pvals):
    m = len(pvals)
    order = np.argsort(pvals)
    adj = np.empty(m)
    prev = 0.0
    for i, j in enumerate(order):
        prev = max(prev, min(1.0, (m - i) * pvals[j]))
        adj[j] = prev
    return adj


def subgroup(full_minus_count, mask):
    vals = full_minus_count[:, mask]
    d = vals.mean(0)
    k = max(1, int(0.1 * len(d)))
    s = np.sort(d)
    return dict(n=int(mask.sum()), mean=float(d.mean()), median=float(np.median(d)),
                trimmed10=float(s[k:len(s) - k].mean()) if len(s) > 2 * k else float(d.mean()),
                wins=int((d > 0).sum()), ci=boot_ci(d),
                seed_means=[float(x) for x in vals.mean(1)],
                seed_wins=[int((x > 0).sum()) for x in vals])


def main():
    out = dict(state='COMPLETE', task=HERE.name,
               orientation='D_CONTEXT_minus_COUNT_CONTEXT; positive=full token better',
               metric='MRR per query; query mean across ten seeds; validation only',
               test_accessed=False, training_runs=0,
               provenance=dict(archive=str(ARCH), fixtures=str(FIX), valid_features=str(VF)))
    out['reproduction'] = []
    out['zero_token'] = []
    out['correlations'] = []
    out['quartiles'] = {}
    all_p = []
    for ds in DATASETS:
        with np.load(FIX / (ds + '.npz'), allow_pickle=False) as z:
            train = z['train'].astype(np.int64)
            pos = z['valid_pos'].astype(np.int64).reshape(-1, 2)
            n = int(z['num_nodes'])
        with np.load(VF / ds / 'valid_features.npz', allow_pickle=False) as z:
            keys = z['keys'].copy()
            offsets = z['offsets'].copy()
            support = z['support'].copy()
            tokens_rank = z['tokens_rank'].copy()
        pos_keys = np.minimum(pos[:, 0], pos[:, 1]) * n + np.maximum(pos[:, 0], pos[:, 1])
        ix = np.searchsorted(keys, pos_keys)
        assert np.all(ix < len(keys)) and np.array_equal(keys[ix], pos_keys)
        T = np.diff(offsets)[ix].astype(np.float64)
        S = support[ix].astype(np.float64)
        degree = np.bincount(train.ravel(), minlength=n).astype(np.float64)
        degree_sum = degree[pos[:, 0]] + degree[pos[:, 1]]
        rank_std = np.zeros(len(pos))
        rank_unique_frac = np.zeros(len(pos))
        for j in range(len(pos)):
            r = tokens_rank[offsets[ix[j]]:offsets[ix[j] + 1], 0]
            if len(r):
                rank_std[j] = float(np.std(r))
                rank_unique_frac[j] = float(len(np.unique(r)) / len(r))
        feats = dict(T=T, S=S, degree_sum=degree_sum, rank_std=rank_std,
                     rank_unique_frac=rank_unique_frac)
        for budget in (5, 20):
            full = np.stack([read_scores(ds, s, 'D_CONTEXT', budget) for s in SEEDS])
            count = np.stack([read_scores(ds, s, 'COUNT_CONTEXT', budget) for s in SEEDS])
            delta = full - count
            d = delta.mean(0)
            out['reproduction'].append(dict(dataset=ds, budget=budget, n=int(len(d)),
                                            mean=float(d.mean()), pos=int((d > 0).sum()),
                                            neg=int((d < 0).sum()), ties=int((d == 0).sum()),
                                            wins=int((d > 0).sum()), ci=boot_ci(d),
                                            seed_means=[float(x) for x in delta.mean(1)],
                                            seed_wins=int((delta.mean(1) > 0).sum())))
            if budget != 20:
                continue
            nz = T > 0
            out['zero_token'].append(dict(dataset=ds, frac_zero=float((~nz).mean()),
                                          zero=subgroup(delta, ~nz), nonzero=subgroup(delta, nz)))
            for feature in FEATURES:
                x = feats[feature]
                rho = spearman(x, d)
                p = perm_p(x, d, rho)
                all_p.append((ds, feature, rho, p))
                rho_nz = spearman(x[nz], d[nz])
                out['correlations'].append(dict(dataset=ds, feature=feature, rho=rho, p_perm=p,
                                                rho_nonzero=rho_nz,
                                                p_nonzero=perm_p(x[nz], d[nz], rho_nz)))
            qs = {}
            for feature in FEATURES:
                qs[feature] = [dict(quartile='Q' + str(i + 1), **{
                    k: v for k, v in zip(('n', 'mean', 'wins', 'ci'),
                                         (len(g), float(d[g].mean()), int((d[g] > 0).sum()), boot_ci(d[g])))
                }) for i, g in enumerate(qbins(feats[feature]))]
            out['quartiles'][ds] = qs
    for (ds, feature, rho, p), adj in zip(all_p, holm([x[3] for x in all_p])):
        for row in out['correlations']:
            if row['dataset'] == ds and row['feature'] == feature:
                row['p_holm_15'] = float(adj)
    server = HERE / 'I1_ATTRIBUTION_RESULTS.json'
    if server.exists():
        with server.open(encoding='utf8') as stream:
            ref = json.load(stream)
        ref_map = {(r['dataset'], r['budget']): r['mean'] for r in ref['overall']}
        out['reproduction_matches_server'] = all(
            abs(r['mean'] - ref_map[(r['dataset'], r['budget'])]) < 1e-12 for r in out['reproduction'])
    (HERE / 'I1_ATTRIBUTION_EXTRA.json').write_text(json.dumps(out, indent=2), encoding='utf8')
    print(json.dumps(dict(state='COMPLETE', reproduction_matches_server=out.get('reproduction_matches_server'),
                          zero_token=[dict(dataset=r['dataset'], **{k: r[k]['mean'] for k in ('zero', 'nonzero')})
                                      for r in out['zero_token']],
                          correlations=[(r['dataset'], r['feature'], round(r['rho'], 3),
                                         round(r['rho_nonzero'], 3)) for r in out['correlations']]),
                     indent=2))


if __name__ == '__main__':
    main()
