"""Gate-threshold sensitivity for ASNC (M0, citation A/B/C/D, 3 seeds)."""
import os, json, numpy as np
from ablate_final_6ds import graph, vals, pq, diversity, buckets
from asnc_auto import neg_refs, apply_t

HERE = os.path.dirname(os.path.abspath(__file__)); RUNS = os.path.join(HERE, 'resp_hn_runs')


def rd(ds):
    for sub in ['M0_mix', 'M0_mix6']:
        d = os.path.join(RUNS, ds, sub)
        if os.path.isdir(d): return d


def asnc(pos, neg, cp, cn, ph_thr, d_thr):
    q = neg.shape[0]; pp = pos.copy(); nn = neg.copy()
    ph = float((np.r_[cp, cn.ravel()] >= 1).mean())
    if ph < ph_thr: return pq(pos, neg), 0.0
    outer = np.arange(q) % 5; applied = 0
    for f in range(5):
        cal = np.where(outer != f)[0]; te = np.where(outer == f)[0]
        inner = np.arange(len(cal)) % 4; gains = {'cdf': [], 'mean': []}
        for g in range(4):
            itr = cal[np.where(inner != g)[0]]; ite = cal[np.where(inner == g)[0]]
            for mode in ('cdf', 'mean'):
                refs = neg_refs(neg, cn, itr, mode)
                tp = pos[ite].copy(); tn = neg[ite].copy()
                for j, i in enumerate(ite):
                    c = np.r_[cp[i], cn[i]]
                    if diversity(c) < d_thr: continue
                    s = np.r_[pos[i], neg[i]]; u = apply_t(s, buckets(c), refs, mode); tp[j] = u[0]; tn[j] = u[1:]
                gains[mode].append(pq(tp, tn)['mrr'] - pq(pos[ite], neg[ite])['mrr'])
        mg = {m: float(np.mean(gains[m])) for m in gains}; mode = max(mg, key=mg.get)
        if mg[mode] > 0:
            refs = neg_refs(neg, cn, cal, mode)
            for i in te:
                c = np.r_[cp[i], cn[i]]
                if diversity(c) < d_thr: continue
                s = np.r_[pos[i], neg[i]]; u = apply_t(s, buckets(c), refs, mode); pp[i] = u[0]; nn[i] = u[1:]
            applied += 1
    return pq(pp, nn), applied / 5


def main():
    out = []
    configs = [('base', .25, .20), ('ph20', .20, .20), ('ph30', .30, .20), ('ph35', .35, .20),
               ('d15', .25, .15), ('d25', .25, .25), ('d30', .25, .30)]
    for ds in ['citeseer', 'cora']:
        a, CN = graph(ds); cp = vals(CN, np.asarray(a['valid_pos']).reshape(-1, 2)); rdir = rd(ds)
        for pool in ['A_10_6_4', 'B_5_5_10', 'C_15_3_2', 'D_random2hop']:
            p = os.path.join(HERE, 'mix_pool_%s_%s.npz' % (ds, pool))
            if not os.path.exists(p): continue
            cn = vals(CN, np.load(p, allow_pickle=True)['negative'].reshape(-1, 2)).reshape(len(cp), 20)
            for name, ph_thr, d_thr in configs:
                rr = []; cc = []; aa = []
                for seed in [0, 1, 2]:
                    sp = os.path.join(rdir, 'seed%d' % seed, 'scores.npz')
                    if not os.path.exists(sp): continue
                    z = np.load(sp); pos = z['mix_%s_pos' % pool].astype(float); neg = z['mix_%s_neg' % pool].astype(float)
                    m, ap = asnc(pos, neg, cp, cn, ph_thr, d_thr)
                    rr.append(pq(pos, neg)['mrr']); cc.append(m['mrr']); aa.append(ap)
                if rr:
                    rec = dict(dataset=ds, pool=pool, config=name, ph_thr=ph_thr, d_thr=d_thr,
                               n=len(rr), raw=float(np.mean(rr)), cal=float(np.mean(cc)),
                               delta=float(np.mean(cc) - np.mean(rr)), applied=float(np.mean(aa)))
                    out.append(rec)
                    print('%-10s %-12s %-5s raw %.4f cal %.4f d %+.4f app %.2f' % (
                        ds, pool, name, rec['raw'], rec['cal'], rec['delta'], rec['applied']), flush=True)
    json.dump(out, open(os.path.join(HERE, 'GATE_SENSITIVITY.json'), 'w'), indent=2)


if __name__ == '__main__':
    main()
