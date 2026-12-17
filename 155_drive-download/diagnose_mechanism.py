"""Mechanism diagnostic: where do mistakes come from before/after structural calibration?

For the M0 host on the A pool, bucket candidates by CN and count how many
negatives outrank the positive, split by whether the negative is from a lower,
equal, or higher structural bucket than the positive.
"""
import os, json, numpy as np
from ablate_final_6ds import DSETS, load, graph, vals, crossfit_cdf, pq, diversity, buckets

HERE = os.path.dirname(os.path.abspath(__file__)); RUNS = os.path.join(HERE, 'resp_hn_runs')


def run_dir(ds):
    for sub in ['M0_mix', 'M0_mix6']:
        d = os.path.join(RUNS, ds, sub)
        if os.path.isdir(d): return d
    return None


def analyse(ds, pool='A_10_6_4'):
    a, CN = graph(ds)
    vp = np.asarray(a['valid_pos']).reshape(-1, 2); cp = vals(CN, vp)
    pth = os.path.join(HERE, 'mix_pool_%s_%s.npz' % (ds, pool))
    if not os.path.exists(pth): return None
    rdir = run_dir(ds)
    if rdir is None: return None
    z = np.load(os.path.join(rdir, 'seed0', 'scores.npz'))
    pos = z['mix_%s_pos' % pool].astype(np.float64); neg = z['mix_%s_neg' % pool].astype(np.float64)
    cn = vals(CN, np.load(pth, allow_pickle=True)['negative'].reshape(-1, 2)).reshape(len(vp), 20)
    pp, nn = crossfit_cdf(pos, neg, cp, cn, True)
    q = len(pos); bpos = buckets(cp)
    cnt = np.zeros((3, 3)); cnt_cal = np.zeros((3, 3)); bdist = np.bincount(bpos, minlength=3)
    pos_mean = np.zeros(3); neg_mean = np.zeros(3); pos_mean_cal = np.zeros(3); neg_mean_cal = np.zeros(3)
    no = np.zeros(3); no_cal = np.zeros(3)
    lower = same = higher = lower_cal = same_cal = higher_cal = 0
    for i in range(q):
        b = buckets(np.r_[cp[i], cn[i]])
        above = neg[i] > pos[i]; above_cal = nn[i] > pp[i]
        for k in range(3):
            m = b[1:] == k
            cnt[bpos[i], k] += above[m].sum(); cnt_cal[bpos[i], k] += above_cal[m].sum()
            no[k] += m.sum(); no_cal[k] += m.sum()
            if m.any():
                neg_mean[k] += neg[i][m].mean(); neg_mean_cal[k] += nn[i][m].mean()
        pos_mean[bpos[i]] += pos[i]; pos_mean_cal[bpos[i]] += pp[i]
        for k in range(3):
            if bpos[i] > k: lower += above[b[1:] == k].sum(); lower_cal += above_cal[b[1:] == k].sum()
            elif bpos[i] == k: same += above[b[1:] == k].sum(); same_cal += above_cal[b[1:] == k].sum()
            else: higher += above[b[1:] == k].sum(); higher_cal += above_cal[b[1:] == k].sum()
    denom = max(bdist.sum(), 1)
    res = dict(dataset=ds, pool=pool, q=q,
               pos_bucket_frac=(bdist / denom).tolist(),
               above_by_pos_bucket=(cnt / np.maximum(bdist[:, None], 1)).tolist(),
               above_by_pos_bucket_cal=(cnt_cal / np.maximum(bdist[:, None], 1)).tolist(),
               lower_above=int(lower), same_above=int(same), higher_above=int(higher),
               lower_above_cal=int(lower_cal), same_above_cal=int(same_cal), higher_above_cal=int(higher_cal),
               raw=pq(pos, neg), cal=pq(pp, nn), applied_frac=float(np.mean([diversity(np.r_[cp[i], cn[i]]) >= .2 for i in range(q)])))
    return res


if __name__ == '__main__':
    out = []
    for ds in DSETS:
        r = analyse(ds)
        if r:
            out.append(r)
            print('%-17s q=%d raw %.4f cal %.4f | above lower/same/higher %d/%d/%d -> %d/%d/%d' % (
                ds, r['q'], r['raw']['mrr'], r['cal']['mrr'], r['lower_above'], r['same_above'], r['higher_above'],
                r['lower_above_cal'], r['same_above_cal'], r['higher_above_cal']), flush=True)
            print('   pos bucket frac', np.round(r['pos_bucket_frac'], 3), 'above-by-pos-bucket', np.round(r['above_by_pos_bucket'], 2).tolist(), '->', np.round(r['above_by_pos_bucket_cal'], 2).tolist())
    json.dump(out, open(os.path.join(HERE, 'MECHANISM.json'), 'w'), indent=2)
