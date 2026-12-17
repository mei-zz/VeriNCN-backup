"""Independent dense brute-force tests: masking, missingness, swapping, chunks."""
import numpy as np
from scipy import sparse
from distribution_ops import prepare_contexts, distribution_stats


def graph(n, edges):
    a = np.zeros((n, n), np.float64)
    for i, j in edges:
        a[i, j] = a[j, i] = 1
    return sparse.csr_matrix(a)


def layout(g, pairs):
    du, lens = [], []
    for u, v in pairs:
        e = int(g[u, v] != 0)
        a, b = g.indptr[u+1]-g.indptr[u]-e, g.indptr[v+1]-g.indptr[v]-e
        du.append(a); lens.append(a+b)
    return np.r_[0, np.cumsum(lens)], np.asarray(du)


def brute(graphs, x, pairs):
    rr, gg, identifiers = [], [], []
    for u, v in pairs:
        for i, j in [(u, v), (v, u)]:
            for w in graphs[0][i].indices:
                if w == j:
                    continue
                dq, db, cq, cb = [], [], [], []
                for graph_ in graphs:
                    ns = [k for k in graph_[i].indices if k != j]
                    if w not in ns:
                        continue
                    def cos(ns_):
                        s = x[ns_].sum(0) if len(ns_) else np.zeros(x.shape[1])
                        m = s / np.linalg.norm(s) if np.linalg.norm(s) > 1e-12 else s
                        return np.dot(x[j], m), np.dot(x[i], m)
                    before, after = cos(ns), cos([k for k in ns if k != w])
                    dq.append(.5*(before[0]-after[0])); db.append(.5*(before[1]-after[1]))
                    cq.append(before[0]); cb.append(before[1])
                dq, db = np.asarray(dq), np.asarray(db)
                dq[np.abs(dq) < 1e-12] = 0.
                db[np.abs(db) < 1e-12] = 0.
                rr.append([dq.mean(), db.mean(), dq.std(), db.std(), (dq*dq[0] > 0).mean(), (db*db[0] > 0).mean(), len(dq)/3.])
                gg.append([np.dot(x[j],x[w]),np.dot(x[i],x[w]),np.mean(cq),np.mean(cb),np.std(cq),np.std(cb),len(dq)/3.])
                identifiers.append((i,j,w))
    return np.asarray(rr), np.asarray(gg), identifiers


def main():
    n = 7
    edges = [(0,1),(0,2),(0,3),(0,4),(1,2),(1,5),(1,6),(2,4),(3,5)]
    g = graph(n, edges)
    sub = [graph(n, [e for e in edges if e not in [(0,2),(1,5)]]),
           graph(n, [e for e in edges if e not in [(0,3),(1,6),(0,1)]])]
    x = np.random.RandomState(27).normal(size=(n, 5))
    x /= np.linalg.norm(x, axis=1)[:, None]
    pairs = [(0,1),(1,0),(2,5),(4,6)]
    keys = np.asarray([u*n+v for u,v in pairs], np.int64)
    off, du = layout(g, pairs)
    p = prepare_contexts(g, sparse.csr_matrix(x), sub)
    r, z = distribution_stats(g, sparse.csr_matrix(x), keys, n, off, du, sub, p)
    er, ez, ids = brute([g]+sub, x, pairs)
    np.testing.assert_allclose(r, er, atol=2e-6)
    np.testing.assert_allclose(z, ez, atol=2e-6)
    assert np.any(r[:,6] < 1), 'Toy must include missing events'
    for k, ident in enumerate(ids):
        if ident[0:2] == (0,1):
            reverse = ids.index((1,0,ident[2])) if (1,0,ident[2]) in ids else None
            # Endpoint swap retains physical endpoint identity (i,j,w).
            matching = [j for j, t in enumerate(ids) if t == ident]
            assert len(matching) == 2
            np.testing.assert_array_equal(r[matching[0]], r[matching[1]])
    for row in range(len(keys)):
        cr, cz = distribution_stats(g, x, keys[row:row+1], n, off[row:row+2]-off[row], du[row:row+1], sub, p)
        np.testing.assert_array_equal(cr, r[off[row]:off[row+1]])
        np.testing.assert_array_equal(cz, z[off[row]:off[row+1]])
    # Target absent everywhere must yield the same features for its candidate.
    absent = [graph(n, [e for e in edges if e != (0,1)])] + [s.copy().tolil() for s in sub]
    for k in [1,2]:
        absent[k][0,1] = absent[k][1,0] = 0
        absent[k] = absent[k].tocsr(); absent[k].eliminate_zeros()
    ao, ad = layout(absent[0], [(0,1)])
    ar, az = distribution_stats(absent[0], x, keys[:1], n, ao, ad, absent[1:])
    np.testing.assert_allclose(ar, r[:off[1]], atol=2e-6)
    np.testing.assert_allclose(az, z[:off[1]], atol=2e-6)
    # One visible context: response is base response, not divided by three.
    empty = graph(n, [])
    one_r, one_z = distribution_stats(g, x, keys[:1], n, off[:2], du[:1], [empty,empty])
    one_er, _, _ = brute([g,empty,empty], x, pairs[:1])
    np.testing.assert_allclose(one_r, one_er, atol=2e-6)
    np.testing.assert_array_equal(one_r[:,2:4], 0)
    assert np.all(one_r[:,6] == np.float32(1./3.))
    # Strong GEOM control actually varies with context, rather than raw cosine copies.
    assert np.any(z[:,4:6] > 1e-5)
    # Random sparse attributes, zero rows, empty endpoint neighborhoods and
    # singleton deletion stress the normalization algebra independently.
    rng = np.random.RandomState(104)
    random_count = 0
    for trial in range(8):
        nn = 9
        es = [(i,j) for i in range(nn) for j in range(i+1,nn) if rng.rand() < .35]
        gs = [graph(nn, es)] + [graph(nn, [e for e in es if rng.rand() < .7]) for _ in range(2)]
        xx = rng.uniform(.1, 1., size=(nn,7))
        xx[rng.rand(nn,7) < .6] = 0.
        xx[trial % nn] = 0.
        norms = np.linalg.norm(xx,axis=1); norms[norms == 0] = 1
        xx /= norms[:,None]
        ps = [(i,j) for i in range(nn) for j in range(nn) if i != j]
        kk = np.asarray([i*nn+j for i,j in ps],np.int64)
        oo, dd = layout(gs[0],ps)
        rr, zz = distribution_stats(gs[0],xx,kk,nn,oo,dd,gs[1:])
        br, bz, _ = brute(gs,xx,ps)
        np.testing.assert_allclose(rr,br,atol=3e-6)
        np.testing.assert_allclose(zz,bz,atol=3e-6)
        random_count += len(ps)
    # Reject added context edges and invalid chunk offsets explicitly.
    try:
        prepare_contexts(g,x,[graph(n,edges+[(3,6)]),sub[0]])
        raise AssertionError('Added edge was not rejected')
    except ValueError:
        pass
    try:
        distribution_stats(g,x,keys,n,off+1,du,sub,p)
        raise AssertionError('Nonzero chunk offset was not rejected')
    except ValueError:
        pass
    print('PASS: dense brute-force, target masking, missing exclusion, endpoint swap, chunk parity, variable GEOM; {} randomized pairs incl zero attributes'.format(random_count))


if __name__ == '__main__':
    main()
