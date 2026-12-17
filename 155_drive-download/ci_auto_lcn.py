"""Per-query bootstrap CIs for the final auto-LCN selector (M0 host)."""
import os, json, numpy as np
from ablate_final_6ds import DSETS, graph, vals, pq, diversity, buckets
from asnc_auto_lcn import neg_refs, apply_t, apply_lcn

HERE = os.path.dirname(os.path.abspath(__file__)); RUNS = os.path.join(HERE, 'resp_hn_runs')


def rd(ds):
    for sub in ['M0_mix', 'M0_mix6']:
        d = os.path.join(RUNS, ds, sub)
        if os.path.isdir(d): return d


def transform(pos, neg, cp, cn):
    q = neg.shape[0]; pp = pos.copy(); nn = neg.copy()
    ph = float((np.r_[cp, cn.ravel()] >= 1).mean())
    if ph < .25: return pp, nn, 0.0, {'cdf': 0, 'mean': 0, 'lcn': 0}
    outer = np.arange(q) % 5; applied = 0; votes = {'cdf': 0, 'mean': 0, 'lcn': 0}
    for f in range(5):
        cal = np.where(outer != f)[0]; te = np.where(outer == f)[0]
        inner = np.arange(len(cal)) % 4; gains = {m: [] for m in ('cdf', 'mean', 'lcn')}
        for g in range(4):
            itr = cal[np.where(inner != g)[0]]; ite = cal[np.where(inner == g)[0]]
            for mode in ('cdf', 'mean', 'lcn'):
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
        if mg['lcn'] > bg + 0.01: mode = 'lcn'
        elif bg > 0: mode = 'cdf' if mg['cdf'] >= mg['mean'] else 'mean'
        else: mode = None
        if mode is not None:
            refs = None if mode == 'lcn' else neg_refs(neg, cn, cal, mode)
            for i in te:
                c = np.r_[cp[i], cn[i]]
                if diversity(c) < .2: continue
                s = np.r_[pos[i], neg[i]]
                u = apply_lcn(s, buckets(c)) if mode == 'lcn' else apply_t(s, buckets(c), refs, mode)
                pp[i] = u[0]; nn[i] = u[1:]
            applied += 1; votes[mode] += 1
    return pp, nn, applied / 5, votes


def ranks(pos, neg):
    return 1 / (1 + (neg > pos[:, None]).sum(1) + 0.5 * (neg == pos[:, None]).sum(1))


def boot(d, n=2000, seed=20261022):
    rng = np.random.RandomState(seed); q = len(d)
    v = [float(d[rng.randint(q, size=q)].mean()) for _ in range(n)]
    return [float(np.quantile(v, .025)), float(np.quantile(v, .975))]


def main():
    out = []
    for ds in DSETS:
        a, CN = graph(ds); cp = vals(CN, np.asarray(a['valid_pos']).reshape(-1, 2)); rdir = rd(ds)
        if rdir is None: continue
        for pool in ['A_10_6_4', 'B_5_5_10', 'D_random2hop']:
            p = os.path.join(HERE, 'mix_pool_%s_%s.npz' % (ds, pool))
            if not os.path.exists(p): continue
            npairs = np.load(p, allow_pickle=True)['negative'].reshape(-1, 2)
            cn = vals(CN, npairs).reshape(len(cp), 20)
            for seed in [0, 1, 2, 3, 4]:
                sp = os.path.join(rdir, 'seed%d' % seed, 'scores.npz')
                if not os.path.exists(sp): continue
                z = np.load(sp); pos = z['mix_%s_pos' % pool].astype(float); neg = z['mix_%s_neg' % pool].astype(float)
                pp, nn, app, votes = transform(pos, neg, cp, cn)
                r1 = ranks(pos, neg); r2 = ranks(pp, nn); d = r2 - r1
                out.append(dict(dataset=ds, pool=pool, seed=seed, raw=float(r1.mean()), asnc=float(r2.mean()),
                                delta=float(d.mean()), ci=boot(d, seed=20261022 + seed),
                                wins=int((d > 0).sum()), losses=int((d < 0).sum()), n=len(d),
                                applied=app, votes=votes))
                print('%-17s %-12s s%d raw %.4f auto %.4f d %+.4f CI [%+.4f,%+.4f] W/L %d/%d' % (
                    ds, pool, seed, r1.mean(), r2.mean(), d.mean(), out[-1]['ci'][0], out[-1]['ci'][1],
                    out[-1]['wins'], out[-1]['losses']), flush=True)
    json.dump(out, open(os.path.join(HERE, 'ASNC_CI.json'), 'w'), indent=2)


if __name__ == '__main__':
    main()
