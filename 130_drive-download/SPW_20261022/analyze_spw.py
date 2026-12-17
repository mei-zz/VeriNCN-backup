"""Post-run stratified analysis for SPW vs frozen M0 on the official ogbl-collab pool.

Applies the pre-registered Stage-1 kill rule from PROTOCOL.md and writes the verdict.
"""
import json
import sys
import numpy as np

ARM = sys.argv[1] if len(sys.argv) > 1 else 'SPW'

M = '/home/zhoulihui/DCDLP_MAIN'
SPW = f'{M}/SPW_20261022'
M0 = f'{M}/L3_RESP_SET_COLLAB100_20261021/results/M0'
seen = np.load(f'{M}/CORRECT_POOL_seen.npy')
pos_cn = np.load(f'{M}/CORRECT_POOL_pos_cn.npy')
rng = np.random.RandomState(20261022)

MASKS = {
    'all': np.ones(len(seen), bool),
    'unseen': ~seen,
    'seen': seen,
    'unseen_cn0': (~seen) & (pos_cn == 0),
    'unseen_cn1': (~seen) & (pos_cn == 1),
    'unseen_cn2+': (~seen) & (pos_cn >= 2),
}


def ranks(path):
    z = np.load(path)
    p, n = z['positive'], z['negative']
    o = np.sort(n)
    return 1 + (len(n) - np.searchsorted(o, p, 'right')) + 0.5 * (
        np.searchsorted(o, p, 'right') - np.searchsorted(o, p, 'left'))


def per_query(r):
    return dict(h50=(r <= 50).astype(float), h10=(r <= 10).astype(float), mrr=1.0 / r)


def boot_ci(d, n_boot=10000):
    idx = rng.randint(0, len(d), (n_boot, len(d)))
    m = d[idx].mean(1)
    return float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


R = {arm: [ranks(f'{SPW}/results/{arm}/seed{s}/validation_epoch100.npz') if arm != 'M0'
           else ranks(f'{M0}/seed{s}/validation_epoch100.npz') for s in range(3)]
     for arm in ('M0', ARM)}

table = {}
verdict_inputs = {}
for name, mask in MASKS.items():
    table[name] = {'n': int(mask.sum())}
    for metric in ('h50', 'h10', 'mrr'):
        dm = [float((per_query(R[ARM][s])[metric][mask]).mean()) for s in range(3)]
        db = [float((per_query(R['M0'][s])[metric][mask]).mean()) for s in range(3)]
        deltas = [a - b for a, b in zip(dm, db)]
        pooled = np.concatenate([per_query(R[ARM][s])[metric][mask] - per_query(R['M0'][s])[metric][mask] for s in range(3)])
        lo, hi = boot_ci(pooled)
        table[name][metric] = dict(M0=[round(x, 5) for x in db], SPW=[round(x, 5) for x in dm],
                                   delta=[round(x, 5) for x in deltas], delta_mean=float(np.mean(deltas)),
                                   sign=int(sum(x > 0 for x in deltas)), ci95=[lo, hi])
        verdict_inputs[f'{name}_{metric}'] = deltas

u_h50 = verdict_inputs['unseen_h50']
mrr_all = verdict_inputs['all_mrr']
seen_h50 = verdict_inputs['seen_h50']
cn1_h50 = verdict_inputs['unseen_cn1_h50']
cn2_h50 = verdict_inputs['unseen_cn2+_h50']
verdict = dict(
    delta_unseen_h50_mean=float(np.mean(u_h50)), signs_unseen_h50=int(sum(x > 0 for x in u_h50)),
    delta_mrr_mean=float(np.mean(mrr_all)),
    seen_h50_delta_mean=float(np.mean(seen_h50)))
kill_reasons = []
if np.mean(u_h50) < 0.005:
    kill_reasons.append('unseen_h50_mean_below_0.005')
if sum(x > 0 for x in u_h50) < 2:
    kill_reasons.append('unseen_h50_fewer_than_2_of_3_positive')
if np.mean(mrr_all) < -0.005:
    kill_reasons.append('mrr_drop_beyond_0.005')
if np.mean(seen_h50) < -0.02:
    kill_reasons.append('seen_h50_drop_beyond_0.02')
if min(np.mean(cn1_h50), np.mean(cn2_h50)) < -0.02:
    kill_reasons.append('closed_strata_degraded_beyond_tolerance')
verdict['decision'] = 'KILL' if kill_reasons else 'PASS_STAGE1'
verdict['kill_reasons'] = kill_reasons
out = dict(state='COMPLETE', arm=ARM, protocol='SPW_20261022/PROTOCOL.md', table=table, verdict=verdict,
           note='official 100k pool; per-query paired bootstrap pooled across 3 seeds; test untouched')
with open(f'{SPW}/{ARM}_ANALYSIS.json', 'w') as f:
    json.dump(out, f, indent=2)
print(json.dumps(verdict, indent=2))
for name in ('unseen', 'unseen_cn0', 'unseen_cn1', 'unseen_cn2+', 'all', 'seen'):
    row = table[name]
    print(name, 'n=%d' % row['n'],
          'H@50', row['h50']['delta_mean'], row['h50']['ci95'], 'signs', row['h50']['sign'],
          '| MRR', round(row['mrr']['delta_mean'], 5))
