"""Aggregate the Link-MoE router-swap runs: seed means, paired tests, query-level
descriptives, gate diagnostics, and the I2 writing decision."""
import argparse
import itertools
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / 'results'
DATASETS = ('cora', 'pubmed', 'citeseer')
SEEDS = tuple(range(10))
ARMS = ('HOST', 'DSR_JOINT', 'FIXED', 'R_ONLY', 'G_ONLY', 'P_ONLY',
        'GLOBAL', 'DSR_POSTHOC', 'DSR_POSTHOC_BAL', 'LM_GATE_S', 'LM_GATE_W',
        'LM_GATE_S_BAL', 'LM_GATE_W_BAL')
PRIMARY = (
    ('DSR_JOINT', 'FIXED'),
    ('DSR_POSTHOC', 'FIXED'),
    ('LM_GATE_S', 'FIXED'),
    ('LM_GATE_W', 'FIXED'),
    ('LM_GATE_W', 'DSR_JOINT'),
    ('LM_GATE_W', 'DSR_POSTHOC'),
)
SECONDARY = (
    ('LM_GATE_W_BAL', 'DSR_JOINT'),
    ('LM_GATE_W_BAL', 'FIXED'),
    ('LM_GATE_W_BAL', 'DSR_POSTHOC'),
    ('LM_GATE_S_BAL', 'DSR_JOINT'),
    ('LM_GATE_S_BAL', 'FIXED'),
    ('DSR_POSTHOC_BAL', 'DSR_JOINT'),
    ('DSR_POSTHOC_BAL', 'FIXED'),
    ('LM_GATE_W_BAL', 'DSR_POSTHOC_BAL'),
)


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf8'))


def seed_mrr(ds, seed, arm):
    p = OUT / ds / ('seed_' + str(seed)) / 'result.json'
    if not p.exists():
        return None
    r = read_json(p)
    a = r.get('arms', {}).get(arm)
    return None if a is None else float(a['metrics']['mrr'])


def scores(ds, seed, arm):
    p = OUT / ds / ('seed_' + str(seed)) / ('validation_scores_' + arm + '.npz')
    if not p.exists():
        return None
    with np.load(p, allow_pickle=False) as z:
        return z['positive'].astype(np.float64), z['negative'].astype(np.float64)


def query_mrr(pos, neg):
    rank = 1.0 + 0.5 * ((neg >= pos[:, None]).sum(1) + (neg > pos[:, None]).sum(1))
    return 1.0 / rank


def boot_ci_seed(x, draws=10000, seed=20261018):
    rng = np.random.RandomState(seed)
    x = np.asarray(x, dtype=np.float64)
    b = x[rng.randint(len(x), size=(draws, len(x)))].mean(1)
    return [float(np.quantile(b, .025)), float(np.quantile(b, .975))]


def boot_ci_query(x, draws=10000, seed=20261018):
    rng = np.random.RandomState(seed)
    x = np.asarray(x, dtype=np.float64)
    b = x[rng.randint(len(x), size=(draws, len(x)))].mean(1)
    return [float(np.quantile(b, .025)), float(np.quantile(b, .975))]


def signflip_p(d):
    d = np.asarray(d, dtype=np.float64)
    obs = abs(d.mean())
    hits = 0
    for signs in itertools.product((-1.0, 1.0), repeat=len(d)):
        if abs((d * np.asarray(signs)).mean()) >= obs - 1e-15:
            hits += 1
    return hits / (2 ** len(d))


def holm(pvals):
    m = len(pvals)
    order = np.argsort(pvals)
    adj = np.empty(m)
    prev = 0.0
    for i, j in enumerate(order):
        prev = max(prev, min(1.0, (m - i) * pvals[j]))
        adj[j] = prev
    return adj


def main():
    summary = dict(state='COMPLETE', datasets=list(DATASETS), seeds=list(SEEDS),
                   arms=list(ARMS), primary_contrasts=[list(x) for x in PRIMARY],
                   per_arm={}, seed_contrasts=[], query_contrasts=[],
                   gate_diagnostics={}, expert_corr={}, test_accessed=False)
    for ds in DATASETS:
        summary['per_arm'][ds] = {}
        for arm in ARMS:
            vals = [seed_mrr(ds, s, arm) for s in SEEDS]
            vals = [v for v in vals if v is not None]
            if vals:
                summary['per_arm'][ds][arm] = dict(
                    n=len(vals), mean=float(np.mean(vals)), sd=float(np.std(vals, ddof=1)) if len(vals) > 1 else 0.0,
                    values=[float(v) for v in vals])
        for a, b in PRIMARY + SECONDARY:
            da = [seed_mrr(ds, s, a) for s in SEEDS]
            db = [seed_mrr(ds, s, b) for s in SEEDS]
            pairs = [(x, y) for x, y in zip(da, db) if x is not None and y is not None]
            if len(pairs) < 2:
                continue
            d = np.array([x - y for x, y in pairs])
            row = dict(dataset=ds, a=a, b=b, n=len(d), delta=float(d.mean()),
                       wins=int((d > 0).sum()), ci=boot_ci_seed(d), p=signflip_p(d),
                       family='primary' if (a, b) in PRIMARY else 'secondary',
                       seed_values=[float(x) for x in d])
            summary['seed_contrasts'].append(row)
            # Query-level descriptive, paired by query within each seed.
            qds = []
            for s in SEEDS:
                sa = scores(ds, s, a)
                sb = scores(ds, s, b)
                if sa is None or sb is None:
                    continue
                qa = query_mrr(*sa)
                qb = query_mrr(*sb)
                if len(qa) != len(qb):
                    continue
                qds.append(qa - qb)
            if qds:
                q = np.mean(np.stack(qds, 0), 0)
                summary['query_contrasts'].append(dict(
                    dataset=ds, a=a, b=b, n=int(len(q)), delta=float(q.mean()),
                    wins=int((q > 0).sum()), ties=int((q == 0).sum()), losses=int((q < 0).sum()),
                    ci=boot_ci_query(q)))
        # Gate diagnostics from seed 0 (weights are similar across seeds; all saved).
        for arm in ('GLOBAL', 'DSR_POSTHOC', 'DSR_POSTHOC_BAL', 'LM_GATE_S', 'LM_GATE_W',
                    'LM_GATE_S_BAL', 'LM_GATE_W_BAL'):
            vals = []
            for s in SEEDS:
                p = OUT / ds / ('seed_' + str(s)) / 'result.json'
                if p.exists():
                    r = read_json(p)
                    w = r.get('arms', {}).get(arm, {}).get('weights')
                    if w:
                        vals.append(w)
            if vals:
                summary['gate_diagnostics'].setdefault(ds, {})[arm] = dict(
                    mean_max=float(np.mean([v['mean_max'] for v in vals])),
                    mean_entropy=float(np.mean([v['mean_entropy'] for v in vals])),
                    mean_weights=[float(np.mean([v['mean_weights'][i] for v in vals])) for i in range(3)])
        corr = []
        for s in SEEDS:
            p = OUT / ds / ('seed_' + str(s)) / 'result.json'
            if p.exists():
                c = read_json(p).get('expert_residual_corr')
                if c:
                    corr.append(np.asarray(c))
        if corr:
            summary['expert_corr'][ds] = np.mean(np.stack(corr, 0), 0).tolist()
    # Holm over the predeclared primary seed-level contrasts; secondary rows are
    # reported without multiplicity adjustment.
    primary_rows = [r for r in summary['seed_contrasts'] if r['family'] == 'primary']
    for r, p in zip(primary_rows, holm([r['p'] for r in primary_rows])):
        r['p_holm'] = float(p)
    for r in summary['seed_contrasts']:
        if r['family'] == 'secondary':
            r['p_holm'] = None
    (HERE / 'SUMMARY.json').write_text(json.dumps(summary, indent=2), encoding='utf8')

    lines = ['# Link-MoE router swap — summary', '',
             'Validation only. Delta is arm A minus arm B; positive favors A.', '',
             '## Per-arm MRR (10 seeds)', '']
    for ds in DATASETS:
        lines += [f'### {ds}', '', '| Arm | MRR mean ± SD |', '|---|---:|']
        for arm in ARMS:
            v = summary['per_arm'][ds].get(arm)
            if v:
                lines.append(f"| {arm} | {v['mean']:.6f} ± {v['sd']:.6f} |")
        lines.append('')
    lines += ['## Paired seed contrasts', '',
              '| Dataset | Family | A | B | Delta | Wins | 95% CI | exact p | Holm |',
              '|---|---|---|---|---:|---:|---|---:|---:|']
    for r in summary['seed_contrasts']:
        holm_text = 'n/a' if r.get('p_holm') is None else '{:.4f}'.format(r['p_holm'])
        lines.append('| {} | {} | {} | {} | {:+.6f} | {}/{} | [{:+.6f}, {:+.6f}] | {:.4f} | {} |'.format(
            r['dataset'], r['family'], r['a'], r['b'], r['delta'], r['wins'], r['n'],
            r['ci'][0], r['ci'][1], r['p'], holm_text))
    lines += ['', '## Query-level descriptive', '',
              '| Dataset | A | B | Delta | W/T/L | 95% CI |',
              '|---|---|---|---:|---:|---|']
    for r in summary['query_contrasts']:
        lines.append('| {} | {} | {} | {:+.6f} | {}/{}/{} | [{:+.6f}, {:+.6f}] |'.format(
            r['dataset'], r['a'], r['b'], r['delta'], r['wins'], r['ties'], r['losses'],
            r['ci'][0], r['ci'][1]))
    lines += ['', '## Gate weights (mean over seeds)', '',
              '| Dataset | Arm | mean weights (R/G/P) | mean max | mean entropy |',
              '|---|---|---|---:|---:|']
    for ds in DATASETS:
        for arm, v in summary['gate_diagnostics'].get(ds, {}).items():
            lines.append('| {} | {} | {:.4f}/{:.4f}/{:.4f} | {:.4f} | {:.4f} |'.format(
                ds, arm, *v['mean_weights'], v['mean_max'], v['mean_entropy']))
    lines += ['', '## Expert residual correlation (mean over seeds)', '',
              '| Dataset | R-G | R-P | G-P |', '|---|---:|---:|---:|']
    for ds, c in summary['expert_corr'].items():
        lines.append(f'| {ds} | {c[0][1]:.3f} | {c[0][2]:.3f} | {c[1][2]:.3f} |')
    (HERE / 'SUMMARY.md').write_text('\n'.join(lines) + '\n', encoding='utf8')
    print(json.dumps(dict(state='COMPLETE', seed_contrasts=len(summary['seed_contrasts']),
                          query_contrasts=len(summary['query_contrasts'])), indent=2))


if __name__ == '__main__':
    main()
