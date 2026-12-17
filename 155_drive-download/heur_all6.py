"""Heuristic external baselines (CN/AA/RA) on all datasets, raw vs ASNC."""
import os, json, numpy as np, scipy.sparse as sp
from ablate_final_6ds import DSETS, POOLS, load, vals, pq, asnc, graph

HERE = os.path.dirname(os.path.abspath(__file__))


def graph_all(ds):
    a, CN = graph(ds)
    n = len(a['x']); tr = np.asarray(a['train'])
    g = sp.csr_matrix((np.ones(2 * len(tr), np.float32),
                       (np.r_[tr[:, 0], tr[:, 1]], np.r_[tr[:, 1], tr[:, 0]])), shape=(n, n))
    g.sum_duplicates(); g.data[:] = 1; g.sort_indices()
    deg = np.asarray(g.sum(1)).ravel().astype(np.float64)
    invlog = np.where(deg > 1, 1 / np.log(np.maximum(deg, 2)), 0.0)
    invdeg = np.where(deg > 0, 1 / np.maximum(deg, 1), 0.0)
    AA = (g @ sp.diags(invlog) @ g).tocsr(); RA = (g @ sp.diags(invdeg) @ g).tocsr()
    return a, CN, AA, RA


def main():
    out = []
    for ds in DSETS:
        a, CN, AA, RA = graph_all(ds)
        vp = np.asarray(a['valid_pos']).reshape(-1, 2); cp = vals(CN, vp)
        for arm, mat in [('CN', CN), ('AA', AA), ('RA', RA)]:
            for pool in POOLS:
                if pool == 'random':
                    npairs = np.asarray(a['valid_neg']).reshape(-1, 2)
                elif pool == 'hard':
                    p = os.path.join(HERE, 'hard_pool_%s.npz' % ds)
                    if not os.path.exists(p): continue
                    npairs = np.load(p, allow_pickle=True)['negative'].reshape(-1, 2)
                else:
                    p = os.path.join(HERE, 'mix_pool_%s_%s.npz' % (ds, pool))
                    if not os.path.exists(p): continue
                    npairs = np.load(p, allow_pickle=True)['negative'].reshape(-1, 2)
                pos = vals(mat, vp); neg = vals(mat, npairs).reshape(len(vp), 20)
                raw = pq(pos, neg)
                rec = dict(dataset=ds, arm=arm, pool=pool, raw=raw)
                out.append(rec)
                print('%-17s %-2s %-12s raw %.4f' % (ds, arm, pool, raw['mrr']), flush=True)
    json.dump(out, open(os.path.join(HERE, 'HEUR_FINAL.json'), 'w'), indent=2)


if __name__ == '__main__':
    main()
