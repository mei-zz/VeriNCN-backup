def make_graph_tokens(adj, degree, sizes_ecdf, u, v, target_mask):
    # Independent graph-only reconstruction from m(x,w)=2A[x,w]+A^2[x,w].
    nu = set(adj[u]); nv = set(adj[v])
    if target_mask:
        nu.discard(v); nv.discard(u)
    def weighted_map(x, nx, other):
        counts = defaultdict(int)
        for c in nx:
            for w in adj[c]:
                if w != x and w != other: counts[w] += 1
        for w in nx:
            if w != x and w != other: counts[w] += 2
        return counts
    mu_map = weighted_map(u, nu, v); mv_map = weighted_map(v, nv, u)
    shared = sorted(set(mu_map).intersection(mv_map))
    effective_du, effective_dv = len(nu), len(nv)
    tokens = []
    for w in shared:
        cu = set()
        if effective_du > 0 and w in nu: cu.add(u)
        if degree[w] > 0 and u in adj[w]: cu.add(w)
        cu.update(nu.intersection(adj[w]))
        cv = set()
        if effective_dv > 0 and w in nv: cv.add(v)
        if degree[w] > 0 and v in adj[w]: cv.add(w)
        cv.update(nv.intersection(adj[w]))
        if target_mask:
            cu.discard(v); cv.discard(u)
        if len(cu) != mu_map[w] or len(cv) != mv_map[w]:
            raise RuntimeError(f'Graph-only center multiplicity mismatch for {(u,v,w)}')
        ue = sorted(cu); ve = sorted(cv)
        us = [int(degree[c]) + 1 - int(target_mask and c in (u, v)) for c in ue]
        vs = [int(degree[c]) + 1 - int(target_mask and c in (u, v)) for c in ve]
        us = [x for x in us if x > 1]; vs = [x for x in vs if x > 1]
        for a in us:
            ra = np.searchsorted(sizes_ecdf, a, side='right') / max(1, len(sizes_ecdf))
            for b in vs:
                rb = np.searchsorted(sizes_ecdf, b, side='right') / max(1, len(sizes_ecdf))
                tokens.append((ra+rb, abs(ra-rb), ra*rb, 0., 0., 0.))
    return np.asarray(tokens, dtype=np.float32).reshape(-1, 6), shared, mu_map, mv_map
