"""Compare gated CDF calibration vs gated mean calibration on all hosts."""
import os, json, numpy as np
from ablate_final_6ds import DSETS, graph, vals, pq, diversity, buckets

HERE = os.path.dirname(os.path.abspath(__file__)); RUNS = os.path.join(HERE, 'resp_hn_runs'); EXT = os.path.join(HERE, 'external_runs')


def neg_refs(neg, cn, idx, mode):
    sc = []; cc = []
    for i in idx:
        sc.append(neg[i]); cc.append(buckets(cn[i]))
    sc = np.concatenate(sc); cc = np.concatenate(cc)
    if mode == 'mean':
        return {b: float(np.mean(sc[cc == b])) for b in [0, 1, 2] if (cc == b).any()}
    return {b: np.sort(sc[cc == b]) for b in [0, 1, 2] if (cc == b).any()}


def apply_t(s, c, refs, mode):
    if mode == 'mean':
        for b in [0, 1, 2]:
            m = (c >= 2) if b == 2 else (c == b)
            if m.any(): s[m] = s[m] - refs.get(b, 0.0)
        return s
    u = np.empty_like(s)
    for b in [0, 1, 2]:
        m = (c >= 2) if b == 2 else (c == b)
        if not m.any(): continue
        arr = refs.get(b); x = s[m]
        if arr is None or len(arr) == 0: u[m] = x; continue
        lo = np.searchsorted(arr, x, 'left'); hi = np.searchsorted(arr, x, 'right'); u[m] = (lo + hi) / 2 / len(arr)
    return u


def gated(pos, neg, cp, cn, mode, thr=0.0):
    q = neg.shape[0]; pp = pos.copy(); nn = neg.copy(); ph = float((np.r_[cp, cn.ravel()] >= 1).mean()); applied = 0
    if ph < .25: return pq(pos, neg), 0.0
    outer = np.arange(q) % 5
    for f in range(5):
        cal = np.where(outer != f)[0]; te = np.where(outer == f)[0]
        inner = np.arange(len(cal)) % 4; gains = []
        for g in range(4):
            itr = cal[np.where(inner != g)[0]]; ite = cal[np.where(inner == g)[0]]
            refs = neg_refs(neg, cn, itr, mode)
            tp = pos[ite].copy(); tn = neg[ite].copy()
            for j, i in enumerate(ite):
                c = np.r_[cp[i], cn[i]]
                if diversity(c) < .2: continue
                s = np.r_[pos[i], neg[i]]; u = apply_t(s, buckets(c), refs, mode); tp[j] = u[0]; tn[j] = u[1:]
            gains.append(pq(tp, tn)['mrr'] - pq(pos[ite], neg[ite])['mrr'])
        if np.mean(gains) > thr:
            refs = neg_refs(neg, cn, cal, mode)
            for i in te:
                c = np.r_[cp[i], cn[i]]
                if diversity(c) < .2: continue
                s = np.r_[pos[i], neg[i]]; u = apply_t(s, buckets(c), refs, mode); pp[i] = u[0]; nn[i] = u[1:]
            applied += 1
    return pq(pp, nn), applied / 5


def rd(ds):
    for sub in ['M0_mix', 'M0_mix6']:
        d = os.path.join(RUNS, ds, sub)
        if os.path.isdir(d): return d


def run_host(ds, a, CN, cp, rdir, arm, seeds, pools):
    vp = len(cp); out = []
    for pool in pools:
        p = os.path.join(HERE, ('hard_pool_%s.npz' % ds) if pool == 'hard' else ('mix_pool_%s_%s.npz' % (ds, pool)))
        if pool == 'random': npairs = np.asarray(a['valid_neg']).reshape(-1, 2)
        elif os.path.exists(p): npairs = np.load(p, allow_pickle=True)['negative'].reshape(-1, 2)
        else: continue
        cn = vals(CN, npairs).reshape(vp, 20); R = {'raw': [], 'cdf': [], 'mean': []}; apps = []
        for seed in seeds:
            sp = os.path.join(rdir, 'seed%d' % seed, 'scores.npz')
            if not os.path.exists(sp): continue
            z = np.load(sp); key = 'random' if pool == 'random' else pool
            if pool == 'random': pos = z.get('random_pos'); neg = z.get('random_neg')
            elif pool == 'hard': pos = z.get('hard_pos'); neg = z.get('hard_neg')
            else: pos = z.get('mix_%s_pos' % pool); neg = z.get('mix_%s_neg' % pool)
            if pos is None: continue
            pos = pos.astype(np.float64); neg = neg.astype(np.float64).reshape(vp, 20)
            R['raw'].append(pq(pos, neg)['mrr'])
            m, ap = gated(pos, neg, cp, cn, 'cdf'); R['cdf'].append(m['mrr']); apps.append(ap)
            m, ap = gated(pos, neg, cp, cn, 'mean'); R['mean'].append(m['mrr'])
        if R['raw']:
            rec = dict(dataset=ds, arm=arm, pool=pool, n=len(R['raw']), raw=float(np.mean(R['raw'])),
                       gated_cdf=float(np.mean(R['cdf'])), gated_mean=float(np.mean(R['mean'])), applied=float(np.mean(apps)))
            out.append(rec)
            print('%-15s %-8s %-12s n=%d raw %.4f cdf %.4f mean %.4f app %.2f' % (ds, arm, pool, rec['n'], rec['raw'], rec['gated_cdf'], rec['gated_mean'], rec['applied']), flush=True)
    return out


if __name__ == '__main__':
    out = []
    for ds in DSETS:
        a, CN = graph(ds); cp = vals(CN, np.asarray(a['valid_pos']).reshape(-1, 2))
        d = rd(ds)
        if d: out += run_host(ds, a, CN, cp, d, 'M0', [0, 1, 2], ['A_10_6_4', 'B_5_5_10', 'D_random2hop'])
        for arm in ['ELPH', 'GCN_DOT']:
            d = os.path.join(EXT, ds, arm)
            if os.path.isdir(d): out += run_host(ds, a, CN, cp, d, arm, [0, 1, 2], ['A_10_6_4', 'D_random2hop'])
    json.dump(out, open(os.path.join(HERE, 'GATED_MEAN_VS_CDF.json'), 'w'), indent=2)
