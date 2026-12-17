"""Zero-training I1 attribution: full R-HSPE token vs count replacement.

Reuses BUDGET20 validation scores for D_CONTEXT (full token) and
COUNT_CONTEXT (count-only R branch), stratified by candidate coverage/rank
features. Validation only; no test, no training.
"""
import csv
import itertools
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path('/home/ubuntu/DCDLP-main')
BASE = ROOT / 'PAPER_THREE_INNOVATIONS_FINAL_20261017'
BUDGET = ROOT / 'BUDGET20_20261017'
OLD = ROOT / 'result/PAPER_FINAL_EXPERIMENTS/runtime/dsr32'
OUT = Path(__file__).resolve().parent
DATASETS = ('cora', 'pubmed', 'citeseer')
SEEDS = tuple(range(10))
FEATURES = ('T', 'S', 'degree_sum', 'rank_std', 'rank_unique_frac')


def read_scores(ds, seed, arm, epoch):
    path = BUDGET / 'training' / ds / ('seed_' + str(seed)) / arm / ('validation_scores_epoch' + str(epoch) + '.npz')
    with np.load(path, allow_pickle=False) as z:
        pos = z['positive'].astype(np.float64).ravel()
        neg = z['negative'].astype(np.float64)
    assert pos.size == neg.shape[0]
    rank = 1.0 + 0.5 * ((neg >= pos[:, None]).sum(1) + (neg > pos[:, None]).sum(1))
    return 1.0 / rank


def qbins(values, q=4):
    order = np.argsort(np.asarray(values), kind='stable')
    return [group for group in np.array_split(order, q) if len(group)]


def boot_ci(d, rng_seed=20261018, draws=10000):
    d = np.asarray(d, dtype=np.float64)
    rng = np.random.RandomState(rng_seed)
    boot = d[rng.randint(len(d), size=(draws, len(d)))].mean(1)
    return [float(np.quantile(boot, .025)), float(np.quantile(boot, .975))]


def summarize_group(d):
    d = np.asarray(d, dtype=np.float64)
    return dict(n=int(len(d)), mean=float(d.mean()), wins=int((d > 0).sum()),
                ci=boot_ci(d))


def main():
    all_bins = []
    all_overall = []
    all_seed = []
    feature_distributions = {}
    for ds in DATASETS:
        with np.load(BASE / 'common_inputs' / (ds + '.npz'), allow_pickle=False) as z:
            a = {k: z[k].copy() for k in z.files}
        with np.load(OLD / 'data' / 'FINAL' / ds / 'valid_features.npz', allow_pickle=False) as z:
            keys = z['keys'].copy()
            offsets = z['offsets'].copy()
            support = z['support'].copy()
            tokens_rank = z['tokens_rank'].copy()
        n = len(a['x'])
        train = np.asarray(a['train'], dtype=np.int64)
        deg = np.bincount(train.ravel(), minlength=n).astype(np.float64)
        pos = np.asarray(a['valid_pos'], dtype=np.int64).reshape(-1, 2)
        neg = np.asarray(a['valid_neg'], dtype=np.int64).reshape(-1, 2)
        assert len(pos) * 20 == len(neg)
        q = len(pos)
        assert len(keys) >= q, (ds, len(keys), q)
        pos_keys = np.minimum(pos[:, 0], pos[:, 1]) * n + np.maximum(pos[:, 0], pos[:, 1])
        ix = np.searchsorted(keys, pos_keys)
        assert np.all(ix < len(keys)) and np.array_equal(keys[ix], pos_keys)
        T = np.diff(offsets)[ix].astype(np.float64)
        S = support[ix].astype(np.float64)
        degree_sum = deg[pos[:, 0]] + deg[pos[:, 1]]
        rank_std = np.zeros(q, dtype=np.float64)
        rank_unique_frac = np.zeros(q, dtype=np.float64)
        for j in range(q):
            r = tokens_rank[offsets[ix[j]]:offsets[ix[j] + 1], 0]
            if len(r) > 0:
                rank_std[j] = float(np.std(r))
                rank_unique_frac[j] = float(len(np.unique(r)) / len(r))
        feats = dict(T=T, S=S, degree_sum=degree_sum, rank_std=rank_std,
                     rank_unique_frac=rank_unique_frac)
        feature_distributions[ds] = {k: dict(min=float(v.min()), max=float(v.max()),
                                             mean=float(v.mean()), median=float(np.median(v)))
                                     for k, v in feats.items()}
        for budget in (5, 20):
            full = np.stack([read_scores(ds, s, 'D_CONTEXT', budget) for s in SEEDS])
            count = np.stack([read_scores(ds, s, 'COUNT_CONTEXT', budget) for s in SEEDS])
            d = full - count  # positive: full token better
            dmean = d.mean(0)
            overall = dict(dataset=ds, budget=budget, **summarize_group(dmean),
                           per_seed_mean=[float(x) for x in d.mean(1)],
                           per_seed_wins=int((d.mean(1) > 0).sum()))
            all_overall.append(overall)
            all_seed.append(dict(dataset=ds, budget=budget,
                                 per_seed_mean=[float(x) for x in d.mean(1)],
                                 per_seed_query_wins=[int((x > 0).sum()) for x in d]))
            for feature in FEATURES:
                values = feats[feature]
                groups = qbins(values, 4)
                for qi, group in enumerate(groups):
                    all_bins.append(dict(dataset=ds, budget=budget, feature=feature,
                                         quartile='Q' + str(qi + 1),
                                         **summarize_group(dmean[group])))
    result = dict(state='COMPLETE', task=OUT.name, orientation='D_CONTEXT_minus_COUNT_CONTEXT; positive=full token better',
                  datasets=list(DATASETS), seeds=list(SEEDS), budgets=[5, 20],
                  metric='MRR per query; query mean across seeds; validation only',
                  features=feature_distributions, overall=all_overall, bins=all_bins,
                  per_seed=all_seed, test_accessed=False, training_runs=0,
                  note='COUNT_CONTEXT replaces the R-HSPE branch with a count-only expert; router/expert slots/context are unchanged.')
    (OUT / 'I1_ATTRIBUTION_RESULTS.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    with (OUT / 'I1_ATTRIBUTION_BINS.csv').open('w', newline='', encoding='utf-8-sig') as stream:
        fields = ['dataset', 'budget', 'feature', 'quartile', 'n', 'mean', 'wins', 'ci_low', 'ci_high']
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for row in all_bins:
            writer.writerow({**{k: row[k] for k in fields if k not in ('ci_low', 'ci_high')},
                             'ci_low': row['ci'][0], 'ci_high': row['ci'][1]})
    lines = ['# I1 rank/count attribution (validation-only)', '',
             'D_CONTEXT (full token) minus COUNT_CONTEXT (count replacement); positive means full token better.',
             'Same seed, router, experts, context and validation candidates; only the R branch differs.', '',
             '## Overall', '',
             '| Dataset | Budget | Delta MRR | Query wins | 95% CI | Seed means >0 |',
             '|---|---:|---:|---:|---|---:|']
    for row in all_overall:
        lines.append('| {} | {} | {:+.6f} | {}/{} | [{:+.6f}, {:+.6f}] | {}/10 |'.format(
            row['dataset'], row['budget'], row['mean'], row['wins'], row['n'],
            row['ci'][0], row['ci'][1], row['per_seed_wins']))
    lines += ['', '## 20-epoch bins (quartiles by positive-candidate feature)', '',
              '| Dataset | Feature | Quartile | n | Delta MRR | Wins | 95% CI |',
              '|---|---|---|---:|---:|---:|---|']
    for row in all_bins:
        if row['budget'] != 20:
            continue
        lines.append('| {} | {} | {} | {} | {:+.6f} | {}/{} | [{:+.6f}, {:+.6f}] |'.format(
            row['dataset'], row['feature'], row['quartile'], row['n'], row['mean'],
            row['wins'], row['n'], row['ci'][0], row['ci'][1]))
    lines += ['', '## Boundaries', '',
              '- Validation only; no test access and no training.',
              '- Quartiles are post-hoc descriptive strata, not predeclared hypotheses.',
              '- Query means are averaged over ten optimization seeds; query bootstrap is descriptive and queries share the 20 negatives.',
              '- COUNT_CONTEXT uses a different active function class; a null full-vs-count difference does not prove that token-level information is absent from the graph.']
    (OUT / 'I1_ATTRIBUTION_REPORT.md').write_text('\n'.join(lines) + '\n', encoding='utf8')
    print(json.dumps(dict(state='COMPLETE', overall=all_overall,
                          bins=len(all_bins)), indent=2))


if __name__ == '__main__':
    main()
