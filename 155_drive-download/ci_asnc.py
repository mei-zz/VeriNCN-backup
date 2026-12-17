"""Per-query bootstrap CIs for ASNC on the M0 host, all datasets."""
import os, json, numpy as np
from ablate_final_6ds import DSETS, graph, vals, pq

HERE = os.path.dirname(os.path.abspath(__file__)); RUNS = os.path.join(HERE, 'resp_hn_runs')


def run_dir(ds):
    for sub in ['M0_mix', 'M0_mix6']:
        d = os.path.join(RUNS, ds, sub)
        if os.path.isdir(d): return d
    return None


def ranks(pos, neg):
    return 1 / (1 + (neg > pos[:, None]).sum(1) + 0.5 * (neg == pos[:, None]).sum(1))


def boot(delta, n_boot=2000, seed=20261022):
    rng = np.random.RandomState(seed); q = len(delta)
    vals = [float(delta[rng.randint(q, size=q)].mean()) for _ in range(n_boot)]
    return [float(np.quantile(vals, .025)), float(np.quantile(vals, .975))]


def main():
    out = []
    for ds in DSETS:
        a, CN = graph(ds)
        vp = np.asarray(a['valid_pos']).reshape(-1, 2); cp = vals(CN, vp)
        rdir = run_dir(ds)
        if rdir is None: continue
        for pool in ['random', 'hard', 'A_10_6_4', 'B_5_5_10', 'C_15_3_2', 'D_random2hop', 'E_7_7_6']:
            if pool == 'random':
                npairs = np.asarray(a['valid_neg']).reshape(-1, 2)
            else:
                p = os.path.join(HERE, ('hard_pool_%s.npz' % ds) if pool == 'hard' else ('mix_pool_%s_%s.npz' % (ds, pool)))
                if not os.path.exists(p): continue
                npairs = np.load(p, allow_pickle=True)['negative'].reshape(-1, 2)
            cn = vals(CN, npairs).reshape(len(vp), 20)
            for seed in [0, 1, 2, 3, 4]:
                p = os.path.join(rdir, 'seed%d' % seed, 'scores.npz')
                if not os.path.exists(p): continue
                z = np.load(p)
                key = 'random' if pool == 'random' else ('hard' if pool == 'hard' else 'mix_%s' % pool)
                pos = z[key + '_pos'].astype(np.float64); neg = z[key + '_neg'].astype(np.float64).reshape(len(vp), 20)
                ph = float((np.r_[cp, cn.ravel()] >= 1).mean())
                r1 = ranks(pos, neg)
                # recompute calibrated ranks by calling the internal transform through asnc output is not exposed;
                # use delta from per-query MRR via a local reimplementation of the applied folds.
                from ablate_final_6ds import refs_from, cdf_u, diversity, buckets
                pp = pos.copy(); nn = neg.copy(); q = len(pos); outer = np.arange(q) % 5
                applied = 0
                if ph >= .25:
                    for f in range(5):
                        cal_idx = np.where(outer != f)[0]; te = np.where(outer == f)[0]
                        inner = np.arange(len(cal_idx)) % 4; gains = []
                        for g in range(4):
                            itr = cal_idx[np.where(inner != g)[0]]; ite = cal_idx[np.where(inner == g)[0]]
                            refs = refs_from(pos, neg, cp, cn, itr, True)
                            tp = pos[ite].copy(); tn = neg[ite].copy()
                            for j, i in enumerate(ite):
                                c = np.r_[cp[i], cn[i]]
                                if diversity(c) < .2: continue
                                s = np.r_[pos[i], neg[i]]; u = cdf_u(s, buckets(c), refs); tp[j] = u[0]; tn[j] = u[1:]
                            gains.append(float((ranks(tp, tn)).mean() - ranks(pos[ite], neg[ite]).mean()))
                        if np.mean(gains) > 0:
                            refs = refs_from(pos, neg, cp, cn, cal_idx, True)
                            for i in te:
                                c = np.r_[cp[i], cn[i]]
                                if diversity(c) < .2: continue
                                s = np.r_[pos[i], neg[i]]; u = cdf_u(s, buckets(c), refs); pp[i] = u[0]; nn[i] = u[1:]
                            applied += 1
                r2 = ranks(pp, nn); d = r2 - r1
                out.append(dict(dataset=ds, pool=pool, seed=seed, raw=float(r1.mean()), asnc=float(r2.mean()),
                                delta=float(d.mean()), ci=boot(d, seed=20261022 + seed),
                                wins=int((d > 0).sum()), losses=int((d < 0).sum()), n=q, applied=applied / 5))
                print('%-17s %-12s s%d raw %.4f asnc %.4f d %+.4f CI [%+.4f,%+.4f] W/L %d/%d' % (
                    ds, pool, seed, r1.mean(), r2.mean(), d.mean(), out[-1]['ci'][0], out[-1]['ci'][1], out[-1]['wins'], out[-1]['losses']), flush=True)
    json.dump(out, open(os.path.join(HERE, 'ASNC_CI.json'), 'w'), indent=2)


if __name__ == '__main__':
    main()
