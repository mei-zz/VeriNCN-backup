"""ASNC-auto: adaptive structural null calibration with CV-selected null statistic.

Per outer fold, four inner folds choose between a negative-reference CDF and a
negative-reference mean offset (and no-op if neither validates).  The chosen
transform is fitted on the outer calibration queries and applied to the held-out
queries.  No test arrays are used.
"""
import os, json, numpy as np
from ablate_final_6ds import DSETS, graph, vals, pq, diversity, buckets

HERE = os.path.dirname(os.path.abspath(__file__)); RUNS = os.path.join(HERE, 'resp_hn_runs'); EXT = os.path.join(HERE, 'external_runs')
ALL_POOLS = ['random', 'hard', 'A_10_6_4', 'B_5_5_10', 'C_15_3_2', 'D_random2hop', 'E_7_7_6']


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


def apply_lcn(s, c):
    lam = diversity(c)
    if lam < 1e-8: return s
    for b in [0, 1, 2]:
        m = (c >= 2) if b == 2 else (c == b)
        if m.sum() >= 2: s[m] = s[m] - lam * s[m].mean()
    return s


def asnc_auto(pos, neg, cp, cn):
    q = neg.shape[0]; pp = pos.copy(); nn = neg.copy()
    ph = float((np.r_[cp, cn.ravel()] >= 1).mean())
    if ph < .25: return pq(pos, neg), ph, 0.0, {'cdf': 0, 'mean': 0, 'lcn': 0}
    outer = np.arange(q) % 5; applied = 0; votes = {'cdf': 0, 'mean': 0, 'lcn': 0}
    modes = ('cdf', 'mean', 'lcn')
    for f in range(5):
        cal = np.where(outer != f)[0]; te = np.where(outer == f)[0]
        inner = np.arange(len(cal)) % 4
        gains = {m: [] for m in modes}
        for g in range(4):
            itr = cal[np.where(inner != g)[0]]; ite = cal[np.where(inner == g)[0]]
            for mode in modes:
                refs = None if mode == 'lcn' else neg_refs(neg, cn, itr, mode)
                tp = pos[ite].copy(); tn = neg[ite].copy()
                for j, i in enumerate(ite):
                    c = np.r_[cp[i], cn[i]]
                    if diversity(c) < .2: continue
                    s = np.r_[pos[i], neg[i]]
                    u = apply_lcn(s, buckets(c)) if mode == 'lcn' else apply_t(s, buckets(c), refs, mode)
                    tp[j] = u[0]; tn[j] = u[1:]
                gains[mode].append(pq(tp, tn)['mrr'] - pq(pos[ite], neg[ite])['mrr'])
        mg = {m: float(np.mean(gains[m])) for m in gains}
        bg = max(mg['cdf'], mg['mean'])
        if mg['lcn'] > bg + 0.01:
            mode = 'lcn'
        elif bg > 0:
            mode = 'cdf' if mg['cdf'] >= mg['mean'] else 'mean'
        else:
            mode = None
        if mode is not None:
            refs = None if mode == 'lcn' else neg_refs(neg, cn, cal, mode)
            for i in te:
                c = np.r_[cp[i], cn[i]]
                if diversity(c) < .2: continue
                s = np.r_[pos[i], neg[i]]
                u = apply_lcn(s, buckets(c)) if mode == 'lcn' else apply_t(s, buckets(c), refs, mode)
                pp[i] = u[0]; nn[i] = u[1:]
            applied += 1; votes[mode] += 1
    return pq(pp, nn), ph, applied / 5, votes


def rd(ds):
    for sub in ['M0_mix', 'M0_mix6']:
        d = os.path.join(RUNS, ds, sub)
        if os.path.isdir(d): return d


def main():
    out = {}
    for ds in DSETS:
        a, CN = graph(ds); cp = vals(CN, np.asarray(a['valid_pos']).reshape(-1, 2)); out[ds] = {}
        arms = []
        d = rd(ds)
        if d: arms.append(('M0', d, [0, 1, 2, 3, 4]))
        for arm in ['ELPH', 'GCN_DOT']:
            d = os.path.join(EXT, ds, arm)
            if os.path.isdir(d): arms.append((arm, d, [0, 1, 2]))
        for arm, rdir, seeds in arms:
            out[ds][arm] = {}
            for pool in ALL_POOLS:
                if arm != 'M0' and pool not in ('A_10_6_4', 'D_random2hop'): continue
                if pool == 'random': npairs = np.asarray(a['valid_neg']).reshape(-1, 2)
                else:
                    p = os.path.join(HERE, ('hard_pool_%s.npz' % ds) if pool == 'hard' else ('mix_pool_%s_%s.npz' % (ds, pool)))
                    if not os.path.exists(p): continue
                    npairs = np.load(p, allow_pickle=True)['negative'].reshape(-1, 2)
                cn = vals(CN, npairs).reshape(len(cp), 20); rows = []
                for seed in seeds:
                    sp = os.path.join(rdir, 'seed%d' % seed, 'scores.npz')
                    if not os.path.exists(sp): continue
                    z = np.load(sp)
                    if pool == 'random': pos, neg = z.get('random_pos'), z.get('random_neg')
                    elif pool == 'hard': pos, neg = z.get('hard_pos'), z.get('hard_neg')
                    else: pos, neg = z.get('mix_%s_pos' % pool), z.get('mix_%s_neg' % pool)
                    if pos is None: continue
                    pos = pos.astype(np.float64); neg = neg.astype(np.float64).reshape(len(cp), 20)
                    m, ph, ap, votes = asnc_auto(pos, neg, cp, cn)
                    rows.append(dict(seed=seed, raw=pq(pos, neg), asnc=m, pool_phard=ph, applied=ap, votes=votes))
                if rows:
                    out[ds][arm][pool] = rows
                    print('%-17s %-8s %-12s n=%d ph=%.2f raw %.4f auto %.4f app %.2f votes %s' % (
                        ds, arm, pool, len(rows), rows[0]['pool_phard'],
                        np.mean([r['raw']['mrr'] for r in rows]), np.mean([r['asnc']['mrr'] for r in rows]),
                        np.mean([r['applied'] for r in rows]),
                        {k: int(np.sum([r['votes'][k] for r in rows])) for k in ('cdf', 'mean', 'lcn')}), flush=True)
    json.dump(out, open(os.path.join(HERE, 'ASNC_AUTO_LCN_FINAL.json'), 'w'), indent=2)


if __name__ == '__main__':
    main()
