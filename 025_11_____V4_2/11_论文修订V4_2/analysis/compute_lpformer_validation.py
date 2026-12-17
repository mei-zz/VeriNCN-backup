import csv
import glob
from pathlib import Path

import numpy as np

ROOT = Path('E:/Z/论文与实验完整总结_20261017')
LP = ROOT / '04_正式实验全量数据/逐次运行与模型评分/lpformer/runtime/training'
BUDGET = ROOT / '10_后续实验_20261017/budget20/server_results/reports/ALL_PER_SEED_METRICS.csv'
OUT = Path(__file__).resolve().parent / 'LPFORMER_VALIDATION_BUDGET.csv'


def mrr(path):
    with np.load(path, allow_pickle=False) as z:
        positive = z['positive']
        negative = z['negative']
    rank = 1 + 0.5 * ((negative > positive[:, None]).sum(1) + (negative >= positive[:, None]).sum(1))
    return float(np.mean(1.0 / rank))


full20 = {}
with BUDGET.open(encoding='utf-8-sig') as stream:
    for row in csv.DictReader(stream):
        if row['arm'] == 'D_CONTEXT':
            full20[(row['dataset'], int(row['seed']))] = float(row['mrr20'])

rows = []
for ds in ('cora', 'pubmed', 'citeseer'):
    for seed in range(10):
        row = dict(dataset=ds, seed=seed)
        for epoch in (5, 20, 100):
            path = LP / ds / ('seed_' + str(seed)) / ('validation_epoch' + str(epoch) + '.npz')
            row['lpformer_epoch' + str(epoch)] = mrr(path)
        row['complete_model_epoch20'] = full20[(ds, seed)]
        rows.append(row)

with OUT.open('w', newline='', encoding='utf-8-sig') as stream:
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)

for ds in ('cora', 'pubmed', 'citeseer'):
    subset = [r for r in rows if r['dataset'] == ds]
    print(ds, {k: (float(np.mean([r[k] for r in subset])), float(np.std([r[k] for r in subset], ddof=1)))
               for k in ('lpformer_epoch5', 'lpformer_epoch20', 'lpformer_epoch100', 'complete_model_epoch20')})
print('WROTE', OUT)
