"""Visible-context response distributions, strictly relative to an outer graph.

prepare_contexts(g, x, [drop1, drop2]) is reusable across candidate chunks.
distribution_stats(..., off, du, ..., prepared=p) requires off[0] == 0.
Input attributes are row-normalized CSR (zero rows allowed). No labels are used.
"""
import numpy as np
from scipy import sparse
from numba import njit, prange


@njit(cache=True)
def locate(ptr, ix, u, v):
    lo, hi = ptr[u], ptr[u + 1]
    while lo < hi:
        mid = (lo + hi) // 2
        if ix[mid] < v:
            lo = mid + 1
        else:
            hi = mid
    return lo if lo < ptr[u + 1] and ix[lo] == v else -1


@njit(cache=True)
def dotnodes(ptr, ix, val, u, v):
    a, b, ans = ptr[u], ptr[v], 0.0
    while a < ptr[u + 1] and b < ptr[v + 1]:
        if ix[a] == ix[b]:
            ans += val[a] * val[b]
            a += 1
            b += 1
        elif ix[a] < ix[b]:
            a += 1
        else:
            b += 1
    return ans


@njit(cache=True)
def dotrow(ptr, ix, val, u, y):
    ans = 0.0
    for k in range(ptr[u], ptr[u + 1]):
        ans += val[k] * y[ix[k]]
    return ans


@njit(parallel=True, cache=True)
def aligned_h(bp, bi, cp, ci, xp, xi, xv, sums):
    out = np.empty(len(bi), np.float64)
    for i in prange(len(bp) - 1):
        for edge in range(bp[i], bp[i + 1]):
            w = bi[edge]
            out[edge] = dotrow(xp, xi, xv, w, sums[i]) if locate(cp, ci, i, w) >= 0 else np.nan
    return out


def _csr(a):
    a = sparse.csr_matrix(a, dtype=np.float64, copy=True)
    a.sum_duplicates()
    a.eliminate_zeros()
    a.sort_indices()
    return a


def prepare_contexts(g, x, subgraphs):
    """Prepare three contexts; subgraphs MUST be edge subsets of current g.

    Float64 sums/H avoid cancellation in singleton deletion; outputs float32.
    Memory is O(3*n*d + 3*nnz(g)); never materializes candidate x degree x d.
    """
    if len(subgraphs) != 2:
        raise ValueError('Exactly two further-drop contexts required')
    graphs = [_csr(z) for z in [g] + list(subgraphs)]
    x = _csr(x)
    base = graphs[0]
    if base.shape[0] != x.shape[0]:
        raise ValueError('Graph and attributes disagree')
    for graph in graphs:
        if graph.shape != base.shape or (graph != graph.T).nnz or np.any(graph.diagonal()):
            raise ValueError('Require symmetric loop-free graphs with identical shape')
        if np.any(graph.data != 1):
            raise ValueError('Graphs must be binary')
        if graph.nnz != graph.multiply(base).nnz:
            raise ValueError('Context adds edges beyond current outer graph')
    norm_x = np.asarray(x.multiply(x).sum(axis=1)).ravel()
    if np.any((norm_x > 1e-12) & (np.abs(norm_x - 1) > 2e-5)):
        raise ValueError('Attributes must be unit-normalized or zero')
    sums = np.stack([np.asarray(z.dot(x).toarray(), dtype=np.float64) for z in graphs])
    norm_sq = np.einsum('cnd,cnd->cn', sums, sums)
    # Rectangular padded indices work with old as well as modern Numba prange.
    # Each row is read only through its own CSR indptr, so padding is unused.
    ptr = np.stack([np.asarray(z.indptr, dtype=np.int64) for z in graphs])
    ix = np.zeros((3, base.nnz), np.int64)
    for c, z in enumerate(graphs):
        ix[c, :z.nnz] = z.indices
    xp, xi, xv = x.indptr.astype(np.int64), x.indices.astype(np.int64), x.data
    h = np.stack([aligned_h(ptr[0], ix[0], ptr[c], ix[c], xp, xi, xv, sums[c]) for c in range(3)])
    return dict(ptr=ptr, ix=ix, xp=xp, xi=xi, xv=xv, sums=sums,
                norm_sq=norm_sq, norm_x=norm_x, h=h, n=base.shape[0])


@njit(parallel=True, cache=True)
def _stats(ptr, ix, xp, xi, xv, sums, norm_sq, norm_x, h, keys, n, off, du):
    resp = np.empty((off[-1], 7), np.float32)
    geom = np.empty((off[-1], 7), np.float32)
    bp, bi = ptr[0], ix[0]
    for row in prange(len(keys)):
        u, v = keys[row] // n, keys[row] % n
        uv_cos = dotnodes(xp, xi, xv, u, v)
        for side in range(2):
            i = u if side == 0 else v
            other = v if side == 0 else u
            start = off[row] if side == 0 else off[row] + du[row]
            before_q = np.empty(3, np.float64)
            before_b = np.empty(3, np.float64)
            nr = np.empty(3, np.float64)
            cr = np.empty(3, np.float64)
            ow = np.empty(3, np.float64)
            targets = np.empty(3, np.int64)
            counts = np.empty(3, np.int64)
            for c in range(3):
                cp, ci = ptr[c], ix[c]
                e = int(locate(cp, ci, i, other) >= 0)
                cross_sum = dotrow(xp, xi, xv, other, sums[c, i])
                own_sum = dotrow(xp, xi, xv, i, sums[c, i])
                masked_sq = norm_sq[c, i] - 2 * e * cross_sum + e * norm_x[other]
                if masked_sq < 1e-12 * max(norm_sq[c, i] + e * norm_x[other], 1.0):
                    masked_sq = 0.0
                nr[c] = np.sqrt(max(masked_sq, 0.0))
                cr[c] = cross_sum - e * norm_x[other]
                ow[c] = own_sum - e * uv_cos
                before_q[c] = cr[c] / nr[c] if nr[c] > 1e-12 else 0.0
                before_b[c] = ow[c] / nr[c] if nr[c] > 1e-12 else 0.0
                targets[c] = e
                counts[c] = cp[i + 1] - cp[i] - e
            event = start
            for edge in range(bp[i], bp[i + 1]):
                w = bi[edge]
                if w == other:
                    continue
                cross = dotnodes(xp, xi, xv, other, w)
                own = dotnodes(xp, xi, xv, i, w)
                qs = np.empty(3, np.float64)
                bs = np.empty(3, np.float64)
                gq = np.empty(3, np.float64)
                gb = np.empty(3, np.float64)
                visible = 0
                for c in range(3):
                    if not np.isfinite(h[c, edge]):
                        continue
                    residual_dot = h[c, edge] - targets[c] * cross
                    after_sq = nr[c] ** 2 + norm_x[w] - 2 * residual_dot
                    if after_sq < 1e-12 * max(nr[c] ** 2 + norm_x[w], 1.0):
                        after_sq = 0.0
                    after_norm = np.sqrt(max(after_sq, 0.0)) if counts[c] > 1 else 0.0
                    after_q = (cr[c] - cross) / after_norm if after_norm > 1e-10 else 0.0
                    after_b = (ow[c] - own) / after_norm if after_norm > 1e-10 else 0.0
                    qs[visible] = 0.5 * (before_q[c] - after_q)
                    bs[visible] = 0.5 * (before_b[c] - after_b)
                    # Exact-zero responses can otherwise acquire random signs
                    # from floating cancellation. Canonicalize only 1e-12 noise.
                    if abs(qs[visible]) < 1e-12:
                        qs[visible] = 0.0
                    if abs(bs[visible]) < 1e-12:
                        bs[visible] = 0.0
                    gq[visible], gb[visible] = before_q[c], before_b[c]
                    visible += 1
                mq, mb, mgq, mgb = 0.0, 0.0, 0.0, 0.0
                for c in range(visible):
                    mq += qs[c]; mb += bs[c]; mgq += gq[c]; mgb += gb[c]
                mq /= visible; mb /= visible; mgq /= visible; mgb /= visible
                vq, vb, vgq, vgb, aq, ab = 0.0, 0.0, 0.0, 0.0, 0.0, 0.0
                for c in range(visible):
                    vq += (qs[c] - mq) ** 2; vb += (bs[c] - mb) ** 2
                    vgq += (gq[c] - mgq) ** 2; vgb += (gb[c] - mgb) ** 2
                    aq += 1.0 if qs[c] * qs[0] > 0.0 else 0.0
                    ab += 1.0 if bs[c] * bs[0] > 0.0 else 0.0
                resp[event, 0] = mq; resp[event, 1] = mb
                resp[event, 2] = np.sqrt(vq / visible); resp[event, 3] = np.sqrt(vb / visible)
                resp[event, 4] = aq / visible; resp[event, 5] = ab / visible
                resp[event, 6] = visible / 3.0
                geom[event, 0] = cross; geom[event, 1] = own
                geom[event, 2] = mgq; geom[event, 3] = mgb
                geom[event, 4] = np.sqrt(vgq / visible); geom[event, 5] = np.sqrt(vgb / visible)
                geom[event, 6] = visible / 3.0
                event += 1
    return resp, geom


@njit(cache=True)
def _valid_layout(bp, bi, keys, n, off, du):
    for row in range(len(keys)):
        key = keys[row]
        u, v = key // n, key % n
        if key < 0 or key >= n*n or u == v:
            return False
        e = int(locate(bp, bi, u, v) >= 0)
        a, b = bp[u+1] - bp[u] - e, bp[v+1] - bp[v] - e
        if du[row] != a or off[row+1] - off[row] != a+b:
            return False
    return True


def distribution_stats(g, x, keys, n, off, du, subgraphs, prepared=None):
    """Return RESP7 and strong GEOM7 in base-event order, missing excluded.

    RESP: mean dq/db, std dq/db, same-strict-sign fractions dq/db, visibility.
    GEOM: witness cross/own cosine, visible context cosine mean cross/own,
          visible context cosine std cross/own, visibility.
    For chunking pass off_chunk - off_chunk[0], NOT global offsets.
    """
    p = prepare_contexts(g, x, subgraphs) if prepared is None else prepared
    keys, off, du = np.asarray(keys, np.int64), np.asarray(off, np.int64), np.asarray(du, np.int64)
    if len(off) != len(keys) + 1 or len(du) != len(keys) or off[0] != 0:
        raise ValueError('Invalid event offsets; chunk offsets must begin at zero')
    if n != p['n']:
        raise ValueError('Invalid graph size')
    ptr, ix = p['ptr'], p['ix']
    if not _valid_layout(ptr[0], ix[0], keys, n, off, du):
        raise ValueError('Invalid candidates or candidate-masked event layout')
    return _stats(ptr, ix, p['xp'], p['xi'], p['xv'], p['sums'], p['norm_sq'], p['norm_x'], p['h'], keys, n, off, du)
