"""Paired analysis for the anchored-head experiment. Reads result.json only."""
import json, glob, itertools, random, statistics, sys
from collections import defaultdict

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
METRICS = ['mrr', 'ap', 'auc', 'ce', 'hits10']

rows = defaultdict(dict)
for p in glob.glob(ROOT + '/results/*/seed*/result.json'):
    arm = p.replace('\\', '/').split('/')[-3]
    seed = p.split('/')[-2].replace('seed', '')
    d = json.load(open(p))
    rows[arm][int(seed)] = d['validation']['100']

arms = sorted(rows)
seeds = sorted(set.intersection(*[set(v) for v in rows.values()]))

print('FIXED EPOCH 100, seeds', seeds)
print('-' * 78)
print('arm'.ljust(14) + ''.join(m.rjust(12) for m in METRICS))
for a in arms:
    print(a.ljust(14) + ''.join(f"{statistics.mean(rows[a][s][m] for s in seeds):12.6f}" for m in METRICS))

print('\nPAIRED DELTAS (mean over seeds; wins/ties/losses)')
print('-' * 78)
pairs = [('ANCHOR_SET', 'ANCHOR_ONLY'), ('ANCHOR_SET', 'RESP_SET'), ('ANCHOR_SET', 'M0'),
         ('ANCHOR_ONLY', 'M0'), ('RESP_SET', 'M0')]
for hi, lo in pairs:
    if hi not in rows or lo not in rows:
        continue
    print(f'{hi} - {lo}')
    for m in METRICS:
        ds = [rows[hi][s][m] - rows[lo][s][m] for s in seeds]
        w = sum(d > 1e-9 for d in ds); l = sum(d < -1e-9 for d in ds); t = len(ds) - w - l
        print(f"  {m:8s} mean={statistics.mean(ds):+.6f} per-seed={[round(x, 6) for x in ds]} W/T/L={w}/{t}/{l}")
    print()

print('PER-SEED RAW')
for a in arms:
    for s in seeds:
        print(a, s, {m: round(rows[a][s][m], 6) for m in METRICS})
