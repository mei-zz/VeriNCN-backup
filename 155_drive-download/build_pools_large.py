"""Build mixed pools for large sparse graphs using random + 2-hop candidate banks.

Writes mix_pool_<ds>_<name>.npz for valid queries and test_mix_pool_<ds>_<name>.npz
for test queries.  Pools: A 10/6/4, B 5/5/10, D 10 random + 10 hard.
"""
import sys, os, json, numpy as np, scipy.sparse as sp

HERE = os.path.dirname(os.path.abspath(__file__)); SNAP = os.path.dirname(HERE); DATA = os.path.join(SNAP, 'DATASETS', 'citation')
SEED = 20261022


def keys(a):
    a = np.sort(np.asarray(a, dtype=np.int64), axis=1)
    return a[:, 0] * 10_000_000 + a[:, 1]


def main(ds, n2=20_000_000, nrand=5_000_000, test_only=False):
    z = np.load(os.path.join(DATA, ds + '.npz'))
    tr = np.asarray(z['train']); vp = np.asarray(z['valid_pos']).reshape(-1, 2)
    if 'test_pos' in z.files:
        tp = np.asarray(z['test_pos']).reshape(-1, 2)
    elif os.path.exists(os.path.join(DATA, 'test_%s.npz' % ds)):
        _t = np.load(os.path.join(DATA, 'test_%s.npz' % ds)); tp = np.asarray(_t['test_pos']).reshape(-1, 2)
    else:
        tp = np.empty((0, 2), np.int64)
    n = len(z['x'])
    g = sp.csr_matrix((np.ones(2 * len(tr), np.float32), (np.r_[tr[:, 0], tr[:, 1]], np.r_[tr[:, 1], tr[:, 0]])), shape=(n, n))
    g.sum_duplicates(); g.data[:] = 1; g.sort_indices(); CN = (g @ g).tocsr()
    rng = np.random.RandomState(SEED)
    # forbidden positives (train, valid, test) and self
    pos_all = np.r_[tr, vp, tp] if len(tp) else np.r_[tr, vp]
    posk = np.sort(keys(pos_all))
    indptr, indices = g.indptr, g.indices
    deg = np.diff(indptr)

    print('sampling 2-hop', n2, flush=True)
    w = rng.randint(n, size=n2)
    d = deg[w]
    ok = d >= 2
    w = w[ok]; d = d[ok]
    a = (rng.random(len(w)) * d).astype(np.int64); b = (rng.random(len(w)) * d).astype(np.int64)
    u = indices[indptr[w] + a]; v = indices[indptr[w] + b]
    keep = u != v
    u, v = u[keep], v[keep]
    key = keys(np.stack([u, v], 1))
    # exclude edges/positives via searchsorted
    j = np.searchsorted(posk, key); j = np.minimum(j, len(posk) - 1)
    keep = posk[j] != key
    u, v, key = u[keep], v[keep], key[keep]
    _, uq = np.unique(key, return_index=True)
    u, v = u[uq], v[uq]
    lo = np.minimum(u, v); hi = np.maximum(u, v)
    cn = np.asarray(CN[lo, hi]).ravel().astype(np.int64)
    print('2-hop bank', len(cn), 'CN>=1', int((cn >= 1).sum()), 'CN>=2', int((cn >= 2).sum()), flush=True)

    print('sampling random', nrand, flush=True)
    ru = rng.randint(n, size=nrand); rv = rng.randint(n, size=nrand)
    keep = ru != rv; ru, rv = ru[keep], rv[keep]
    rk = keys(np.stack([ru, rv], 1))
    j = np.searchsorted(posk, rk); j = np.minimum(j, len(posk) - 1)
    keep = posk[j] != rk; ru, rv, rk = ru[keep], rv[keep], rk[keep]
    rlo = np.minimum(ru, rv); rhi = np.maximum(ru, rv)
    rcn = np.asarray(CN[rlo, rhi]).ravel().astype(np.int64)
    z0 = rcn == 0
    rlo, rhi = rlo[z0], rhi[z0]
    print('random bank CN=0', len(rlo), flush=True)

    # banks of pair endpoints
    banks = {0: (rlo, rhi), 1: (lo[cn == 1], hi[cn == 1]), 2: (lo[cn >= 2], hi[cn >= 2])}
    mixes = {'A_10_6_4': (10, 6, 4), 'B_5_5_10': (5, 5, 10)}
    for split, pos in [('valid', vp), ('test', tp)]:
        if len(pos) == 0: continue
        if test_only and split == 'valid': continue
        for name, want in mixes.items():
            neg = np.empty((len(pos), 20, 2), np.int64); bl = np.full((len(pos), 20), -1, np.int64)
            cur = {k: 0 for k in banks}; ords = {}
            for k in banks: ords[k] = np.random.RandomState(SEED + k).permutation(len(banks[k][0]))
            for i in range(len(pos)):
                col = 0
                for k, wnt in enumerate(want):
                    pool = ords[k]
                    if cur[k] + wnt > len(pool): cur[k] = 0
                    pick = pool[cur[k]:cur[k] + wnt]; cur[k] += wnt; take = len(pick)
                    neg[i, col:col + take, 0] = banks[k][0][pick]; neg[i, col:col + take, 1] = banks[k][1][pick]
                    bl[i, col:col + take] = k; col += take
                if col < 20:
                    fill = np.r_[ords[0], ords[1]]
                    pick = fill[rng.randint(len(fill), size=20 - col)]
                    neg[i, col:, 0] = banks[0][0][pick]; neg[i, col:, 1] = banks[0][1][pick]; bl[i, col:] = 0
            out = os.path.join(HERE, ('mix_pool_%s_%s.npz' if split == 'valid' else 'test_mix_pool_%s_%s.npz') % (ds, name))
            np.savez_compressed(out, positive=pos, negative=neg, bucket=bl, meta=json.dumps(dict(dataset=ds, split=split, mix=name)))
            print(out, [round(float((bl == k).sum() / len(pos)), 2) for k in [0, 1, 2]], flush=True)
        # D: 10 random + 10 hard
        neg = np.empty((len(pos), 20, 2), np.int64); bl = np.full((len(pos), 20), -1, np.int64)
        p0 = np.random.RandomState(SEED + 9).permutation(len(banks[0][0]))
        comb0 = np.r_[banks[1][0], banks[2][0]]; comb1 = np.r_[banks[1][1], banks[2][1]]
        comb_b = np.r_[np.ones(len(banks[1][0]), np.int64), np.full(len(banks[2][0]), 2, np.int64)]
        ph = np.random.RandomState(SEED + 10).permutation(len(comb0)); c0 = ch = 0
        for i in range(len(pos)):
            if c0 + 10 > len(p0): c0 = 0
            pick = p0[c0:c0 + 10]; c0 += 10
            neg[i, :10, 0] = banks[0][0][pick]; neg[i, :10, 1] = banks[0][1][pick]; bl[i, :10] = 0
            if ch + 10 > len(ph): ch = 0
            pick = ph[ch:ch + 10]; ch += 10
            neg[i, 10:, 0] = comb0[pick]; neg[i, 10:, 1] = comb1[pick]
            bl[i, 10:] = comb_b[pick]
        out = os.path.join(HERE, ('mix_pool_%s_D_random2hop.npz' if split == 'valid' else 'test_mix_pool_%s_D_random2hop.npz') % ds)
        np.savez_compressed(out, positive=pos, negative=neg, bucket=bl, meta=json.dumps(dict(dataset=ds, split=split, mix='D')))
        print(out, [round(float((bl == k).sum() / len(pos)), 2) for k in [0, 1, 2]], flush=True)


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 20_000_000, test_only=(len(sys.argv) > 3 and sys.argv[3] == 'test'))
