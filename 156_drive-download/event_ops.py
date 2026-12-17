import numpy as np
from numba import njit, prange

@njit(cache=True)
def locate(ptr, ix, u, v):
    lo, hi = ptr[u], ptr[u + 1]
    while lo < hi:
        mid = (lo + hi) // 2
        if ix[mid] < v: lo = mid + 1
        else: hi = mid
    return lo if lo < ptr[u + 1] and ix[lo] == v else -1

@njit(cache=True)
def dotnodes(ptr, ix, val, u, v):
    a, b, out = ptr[u], ptr[v], 0.0
    while a < ptr[u + 1] and b < ptr[v + 1]:
        if ix[a] == ix[b]: out += val[a] * val[b]; a += 1; b += 1
        elif ix[a] < ix[b]: a += 1
        else: b += 1
    return out

@njit(cache=True)
def dotrow(ptr, ix, val, u, y):
    out = 0.0
    for j in range(ptr[u], ptr[u + 1]): out += val[j] * y[ix[j]]
    return out

@njit(parallel=True, cache=True)
def edge_dot(ptr, ix, xptr, xix, xval, sums):
    h = np.empty(len(ix), np.float64)
    for i in prange(len(ptr) - 1):
        for e in range(ptr[i], ptr[i + 1]): h[e] = dotrow(xptr, xix, xval, ix[e], sums[i])
    return h

@njit(parallel=True, cache=True)
def sizes(ptr, ix, keys, n):
    du = np.empty(len(keys), np.int32); length = np.empty(len(keys), np.int64)
    for row in prange(len(keys)):
        u, v = keys[row] // n, keys[row] % n
        e = int(locate(ptr, ix, u, v) >= 0)
        du[row] = ptr[u + 1] - ptr[u] - e
        length[row] = du[row] + ptr[v + 1] - ptr[v] - e
    return du, length

@njit(parallel=True, cache=True)
def tokens_only(ptr, ix, xptr, xix, xval, sums, norm_sums, h, keys, n, off, du):
    """All endpoint-neighbor events; target edge is removed before every summary."""
    values = np.empty((off[-1], 8), np.float32)
    for row in prange(len(keys)):
        u, v = keys[row] // n, keys[row] % n
        uv, vu = locate(ptr, ix, u, v), locate(ptr, ix, v, u)
        present = uv >= 0; e = int(present)
        nxu = 1.0 if xptr[u + 1] > xptr[u] else 0.0
        nxv = 1.0 if xptr[v + 1] > xptr[v] else 0.0
        cos = dotnodes(xptr, xix, xval, u, v)
        a = dotrow(xptr, xix, xval, u, sums[u]); b = dotrow(xptr, xix, xval, v, sums[u])
        c = dotrow(xptr, xix, xval, u, sums[v]); d = dotrow(xptr, xix, xval, v, sums[v])
        nu = np.sqrt(max(norm_sums[u]**2 - 2*e*b + e*nxv, 0.0))
        nv = np.sqrt(max(norm_sums[v]**2 - 2*e*c + e*nxu, 0.0))
        for side in range(2):
            i = u if side == 0 else v; other = v if side == 0 else u
            removed = uv if side == 0 else vu
            other_removed = vu if side == 0 else uv
            count = du[row] if side == 0 else off[row + 1] - off[row] - du[row]
            norm = nu if side == 0 else nv
            cross_raw = b - e*nxv if side == 0 else c - e*nxu
            own_raw = a - e*cos if side == 0 else d - e*cos
            start = off[row] + (0 if side == 0 else du[row])
            other_start = off[row] + (du[row] if side == 0 else 0)
            for edge in range(ptr[i], ptr[i + 1]):
                w = ix[edge]
                if w == other: continue
                at = start + edge - ptr[i] - int(present and removed < edge)
                cross = dotnodes(xptr, xix, xval, other, w)
                own = dotnodes(xptr, xix, xval, i, w)
                nw = 1.0 if xptr[w + 1] > xptr[w] else 0.0
                hv = h[edge] - e*cross
                nn = np.sqrt(max(norm*norm + nw - 2*hv, 0.0)) if count > 1 else 0.0
                dq = 0.5*((cross_raw/norm if norm > 1e-12 else 0.0) - ((cross_raw-cross)/nn if nn > 1e-10 else 0.0))
                db = 0.5*((own_raw/norm if norm > 1e-12 else 0.0) - ((own_raw-own)/nn if nn > 1e-10 else 0.0))
                shared = locate(ptr, ix, other, w) >= 0
                values[at, 0] = dq; values[at, 1] = db
                values[at, 2] = np.log1p(count)
                values[at, 3] = np.log1p(ptr[w + 1] - ptr[w])
                values[at, 4] = 1.0 if shared else 0.0
                values[at, 5] = norm / count if count else 0.0
                values[at, 6] = cross; values[at, 7] = own
    return values
