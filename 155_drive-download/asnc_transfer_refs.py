"""Calibrate with references from an independently built hard pool.

The evaluation pool (A/B/D) and the reference pool (CN/degree-matched hard pool)
are constructed separately; references come from other queries.  This tests
whether ASNC needs the evaluated negatives as its null reference.
"""
import os, json, numpy as np
from ablate_final_6ds import graph, vals, pq, diversity, buckets

HERE = os.path.dirname(os.path.abspath(__file__)); RUNS = os.path.join(HERE, 'resp_hn_runs')


def rd(ds):
    for sub in ['M0_mix', 'M0_mix6']:
        d = os.path.join(RUNS, ds, sub)
        if os.path.isdir(d): return d


def refs_from(ref_neg, ref_cn, idx, mode, budget):
    sc = []; cc = []
    for i in idx:
        sc.append(ref_neg[i, :budget]); cc.append(buckets(ref_cn[i, :budget]))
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


def run(pos, neg, cp, cn, ref_neg, ref_cn, budget):
    q = neg.shape[0]; pp = pos.copy(); nn = neg.copy()
    ph = float((np.r_[cp, cn.ravel()] >= 1).mean())
    if ph < .25: return pq(pos, neg), 0.0, {'cdf': 0, 'mean': 0}
    outer = np.arange(q) % 5; applied = 0; votes = {'cdf': 0, 'mean': 0}
    for f in range(5):
        cal = np.where(outer != f)[0]; te = np.where(outer == f)[0]
        inner = np.arange(len(cal)) % 4; gains = {'cdf': [], 'mean': []}
        for g in range(4):
            itr = cal[np.where(inner != g)[0]]; ite = cal[np.where(inner == g)[0]]
            for mode in ('cdf', 'mean'):
                refs = refs_from(ref_neg, ref_cn, itr, mode, budget)
                tp = pos[ite].copy(); tn = neg[ite].copy()
                for j, i in enumerate(ite):
                    c = np.r_[cp[i], cn[i]]
                    if diversity(c) < .2: continue
                    s = np.r_[pos[i], neg[i]]; u = apply_t(s, buckets(c), refs, mode); tp[j] = u[0]; tn[j] = u[1:]
                gains[mode].append(pq(tp, tn)['mrr'] - pq(pos[ite], neg[ite])['mrr'])
        mg = {m: float(np.mean(gains[m])) for m in gains}
        mode = max(mg, key=mg.get)
        if mg[mode] > 0:
            refs = refs_from(ref_neg, ref_cn, cal, mode, budget)
            for i in te:
                c = np.r_[cp[i], cn[i]]
                if diversity(c) < .2: continue
                s = np.r_[pos[i], neg[i]]; u = apply_t(s, buckets(c), refs, mode); pp[i] = u[0]; nn[i] = u[1:]
            applied += 1; votes[mode] += 1
    return pq(pp, nn), applied / 5, votes


def main():
    out = []
    for ds in ['citeseer', 'cora', 'pubmed']:
        a, CN = graph(ds); cp = vals(CN, np.asarray(a['valid_pos']).reshape(-1, 2)); rdir = rd(ds)
        hp = os.path.join(HERE, 'hard_pool_%s.npz' % ds)
        if not os.path.exists(hp) or rdir is None: continue
        hz = np.load(hp, allow_pickle=True)
        ref_cn = vals(CN, hz['negative'].reshape(-1, 2)).reshape(len(cp), 20)
        rng = np.random.RandomState(20261022)
        perm = np.argsort(rng.rand(len(cp), 20), axis=1)
        ref_cn = np.take_along_axis(ref_cn, perm, 1)
        for pool in ['A_10_6_4', 'B_5_5_10', 'D_random2hop']:
            p = os.path.join(HERE, 'mix_pool_%s_%s.npz' % (ds, pool))
            if not os.path.exists(p): continue
            npairs = np.load(p, allow_pickle=True)['negative'].reshape(-1, 2)
            cn = vals(CN, npairs).reshape(len(cp), 20)
            for budget in [5, 10, 20]:
                rr = []; cc = []; aa = []
                for seed in [0, 1, 2, 3, 4]:
                    sp = os.path.join(rdir, 'seed%d' % seed, 'scores.npz')
                    if not os.path.exists(sp): continue
                    z = np.load(sp); pos = z['mix_%s_pos' % pool].astype(float); neg = z['mix_%s_neg' % pool].astype(float)
                    ref_neg = np.take_along_axis(z['hard_neg'].astype(float), perm, 1)
                    m, ap, votes = run(pos, neg, cp, cn, ref_neg, ref_cn, budget)
                    rr.append(pq(pos, neg)['mrr']); cc.append(m['mrr']); aa.append(ap)
                if rr:
                    rec = dict(dataset=ds, pool=pool, budget=budget, n=len(rr), raw=float(np.mean(rr)),
                               cal=float(np.mean(cc)), applied=float(np.mean(aa)))
                    out.append(rec)
                    print('%-10s %-12s budget %2d raw %.4f cal %.4f d %+.4f app %.2f' % (
                        ds, pool, budget, rec['raw'], rec['cal'], rec['cal'] - rec['raw'], rec['applied']), flush=True)
    json.dump(out, open(os.path.join(HERE, 'TRANSFER_REFS.json'), 'w'), indent=2)


if __name__ == '__main__':
    main()
