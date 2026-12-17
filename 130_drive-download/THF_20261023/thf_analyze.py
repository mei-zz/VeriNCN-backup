"""THF analysis: THF and THF_SHUF vs frozen M0 on the official pool; pre-registered verdict."""
import json
import sys
import numpy as np

M = '/home/zhoulihui/DCDLP_MAIN'
HERE = f'{M}/THF_20261023'
M0D = f'{M}/L3_RESP_SET_COLLAB100_20261021/results/M0'
seen = np.load(f'{M}/CORRECT_POOL_seen.npy')
pos_cn = np.load(f'{M}/CORRECT_POOL_pos_cn.npy')
rng = np.random.RandomState(20261023)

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


def pq(r):
    return dict(h50=(r <= 50).astype(float), h10=(r <= 10).astype(float), mrr=1.0 / r)


def boot_ci(d, n_boot=10000):
    idx = rng.randint(0, len(d), (n_boot, len(d)))
    return float(np.percentile(d[idx].mean(1), 2.5)), float(np.percentile(d[idx].mean(1), 97.5))


def load(arm, seed):
    base = M0D if arm == 'M0' else f'{HERE}/results/{arm}'
    return ranks(f'{base}/seed{seed}/validation_epoch100.npz')


R = {arm: [load(arm, s) for s in range(3)] for arm in ('M0', 'THF', 'THF_SHUF')}


def compare(a, b):
    out = {}
    for name, mask in MASKS.items():
        out[name] = {'n': int(mask.sum())}
        for metric in ('h50', 'h10', 'mrr'):
            da = [float(pq(R[a][s])[metric][mask].mean()) for s in range(3)]
            db = [float(pq(R[b][s])[metric][mask].mean()) for s in range(3)]
            deltas = [x - y for x, y in zip(da, db)]
            pooled = np.concatenate([pq(R[a][s])[metric][mask] - pq(R[b][s])[metric][mask] for s in range(3)])
            lo, hi = boot_ci(pooled)
            out[name][metric] = dict(delta_mean=float(np.mean(deltas)), per_seed=[round(x, 5) for x in deltas],
                                     signs=int(sum(x > 0 for x in deltas)), ci95=[lo, hi],
                                     a=[round(x, 5) for x in da], b=[round(x, 5) for x in db])
    return out


primary = compare('THF', 'M0')
specificity = compare('THF', 'THF_SHUF')

u_p = primary['unseen']['h50']
u_s = specificity['unseen']['h50']
mrr_p = primary['all']['mrr']
closed = min(primary['unseen_cn1']['h50']['delta_mean'], primary['unseen_cn2+']['h50']['delta_mean'])
kill = []
if u_p['delta_mean'] < 0.005 or u_p['signs'] < 2:
    kill.append('primary_failed')
if closed < -0.02:
    kill.append('closed_strata_degraded')
if mrr_p['delta_mean'] < -0.005:
    kill.append('mrr_drop')
spec_ok = u_s['delta_mean'] >= 0.005 and u_s['ci95'][0] > 0
verdict = dict(primary_unseen_h50=u_p, specificity_unseen_h50=u_s, mrr_delta=mrr_p['delta_mean'],
               closed_strata_min_delta=closed, specificity_pass=spec_ok,
               decision='SUCCESS' if (not kill and spec_ok) else ('KILL' if kill else 'NULL_BATCHING_ARTIFACT'),
               kill_reasons=kill)
out = dict(state='COMPLETE', protocol=f'{HERE}/PROTOCOL_THF.md', primary_THF_minus_M0=primary,
           specificity_THF_minus_SHUF=specificity, verdict=verdict, test_opened=False)
with open(f'{HERE}/THF_ANALYSIS.json', 'w') as f:
    json.dump(out, f, indent=2)
print(json.dumps(verdict, indent=2))
for name in ('unseen', 'unseen_cn0', 'unseen_cn1', 'unseen_cn2+', 'all', 'seen'):
    p = primary[name]['h50']; s = specificity[name]['h50']
    print(name, 'n=%d' % primary[name]['n'],
          'THF-M0 %+.5f' % p['delta_mean'], p['ci95'], p['signs'], '/3',
          '| THF-SHUF %+.5f' % s['delta_mean'], s['ci95'])
