import json, glob, statistics
rows = {}
for p in sorted(glob.glob('/home/zhoulihui/DCDLP_MAIN/L3_ANCHOR_PUBMED_20261022/results/*/seed*/result.json')):
    d = json.load(open(p)); v = d['validation']['100']
    arm = p.replace('\\', '/').split('/')[-3]; seed = p.replace('\\', '/').split('/')[-2]
    rows.setdefault(arm, {})[seed] = {k: round(v[k], 6) for k in ('mrr', 'ap', 'auc', 'ce')}
for arm, sd in rows.items():
    print(arm, sd)
    print('  mean', {k: round(statistics.mean(x[k] for x in sd.values()), 6) for k in ('mrr', 'ap', 'auc', 'ce')})
