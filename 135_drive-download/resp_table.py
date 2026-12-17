import json, glob, statistics
root = '/home/zhoulihui/DCDLP_MAIN/L3_RESP_SET_COLLAB100_20261021/results'
rows = {}
for p in sorted(glob.glob(root + '/*/seed*/result.json')):
    p = p.replace('\\', '/')
    arm = p.split('/')[-3]; seed = p.split('/')[-2]
    v = json.load(open(p))['validation']['100']
    rows.setdefault(arm, {})[seed] = {k: round(v[k], 6) for k in ('hits10', 'hits50', 'global_pool_mrr', 'auc')}
for arm, sd in sorted(rows.items()):
    print(arm, sd)
    print('  mean', {k: round(statistics.mean(x[k] for x in sd.values()), 6) for k in ('hits10', 'hits50', 'global_pool_mrr', 'auc')})
for arm in ('RESP_SET', 'RAW_SET'):
    if arm in rows and 'M0' in rows:
        common = sorted(set(rows[arm]) & set(rows['M0']))
        if common:
            d = [rows[arm][s]['hits50'] - rows['M0'][s]['hits50'] for s in common]
            print(f"{arm}-M0 hits50 n={len(common)} mean={statistics.mean(d):+.6f} per-seed={[round(x,6) for x in d]}")
