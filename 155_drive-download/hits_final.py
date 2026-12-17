"""Hits@10/20 for raw vs ASNC (M0 host)."""
import os, json, numpy as np
from ablate_final_6ds import DSETS, graph, vals
from ci_auto import transform


def rank_values(pos, neg):
    return 1 + (neg > pos[:, None]).sum(1) + 0.5 * (neg == pos[:, None]).sum(1)

HERE = os.path.dirname(os.path.abspath(__file__)); RUNS = os.path.join(HERE, 'resp_hn_runs')


def rd(ds):
    for sub in ['M0_mix', 'M0_mix6']:
        d = os.path.join(RUNS, ds, sub)
        if os.path.isdir(d): return d


def main():
    out = []
    for ds in DSETS:
        a, CN = graph(ds); cp = vals(CN, np.asarray(a['valid_pos']).reshape(-1, 2)); rdir = rd(ds)
        if rdir is None: continue
        for pool in ['random', 'A_10_6_4', 'B_5_5_10', 'D_random2hop']:
            if pool == 'random':
                npairs = np.asarray(a['valid_neg']).reshape(-1, 2)
            else:
                p = os.path.join(HERE, 'mix_pool_%s_%s.npz' % (ds, pool))
                if not os.path.exists(p): continue
                npairs = np.load(p, allow_pickle=True)['negative'].reshape(-1, 2)
            cn = vals(CN, npairs).reshape(len(cp), 20)
            rr = []; cc = []
            for seed in [0, 1, 2, 3, 4]:
                sp = os.path.join(rdir, 'seed%d' % seed, 'scores.npz')
                if not os.path.exists(sp): continue
                z = np.load(sp)
                if pool == 'random': pos, neg = z['random_pos'], z['random_neg']
                else: pos, neg = z['mix_%s_pos' % pool], z['mix_%s_neg' % pool]
                pos = pos.astype(float); neg = neg.astype(float)
                pp, nn, app, votes = transform(pos, neg, cp, cn)
                r1 = rank_values(pos, neg); r2 = rank_values(pp, nn)
                rr.append([float((r1 <= k).mean()) for k in (5, 10, 20)])
                cc.append([float((r2 <= k).mean()) for k in (5, 10, 20)])
            if rr:
                rec = dict(dataset=ds, pool=pool, n=len(rr),
                           raw_hits={k: float(np.mean([x[j] for x in rr])) for j, k in enumerate((5, 10, 20))},
                           asnc_hits={k: float(np.mean([x[j] for x in cc])) for j, k in enumerate((5, 10, 20))})
                out.append(rec)
                print('%-17s %-12s raw H10 %.4f H20 %.4f | asnc H10 %.4f H20 %.4f' % (
                    ds, pool, rec['raw_hits'][10], rec['raw_hits'][20], rec['asnc_hits'][10], rec['asnc_hits'][20]), flush=True)
    json.dump(out, open(os.path.join(HERE, 'HITS_FINAL.json'), 'w'), indent=2)


if __name__ == '__main__':
    main()
