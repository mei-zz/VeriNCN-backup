"""PACE: provenance x CN x degree-matched evaluation of ogbl-collab validation.

CPU only, read-only on all existing experiment directories. Everything is written to
/home/zhoulihui/DCDLP_MAIN/PACE_20261022.

Design
------
Positives: the 60,084 ogbl-collab validation positives.
Strata: provenance (seen = also a training edge / unseen) x positive training-graph CN
        (0 / 1 / >=2).  pos_cn and seen are the provided CORRECT_POOL arrays, verified
        element-exact against a recomputation from cache/ptr.npy + ix.npy.
Negatives:
        CN=0  -> official 100,000-negative pool (99,940 of which are CN=0).
        CN=1  -> unique pairs of the 280,525 hard pool with training-graph CN=1.
        CN>=2 -> unique pairs of the 280,525 hard pool with training-graph CN>=2.
Degree bins:
        deciles of log1p(training-graph degree), degree = diff(ptr).  Degree is integer,
        so 3 of the 9 cut points coincide and 8 non-empty bins are realised; this is
        recorded in the output rather than splitting equal degrees arbitrarily.
        Each pair is canonicalised to (lower-degree endpoint, higher-degree endpoint);
        the joint 8x8 endpoint-bin distribution is the matching target.
Matching:
        per stratum, per cell, sample min(target_cell, available_cell) negatives without
        replacement.  Cells with available < target keep all their negatives and receive
        inverse-propensity weight target/available.  This yields a matched pool whose
        weighted joint degree-bin distribution equals the positive distribution.  A
        strict (weight 1) version of the same subsample and the full unmatched pool are
        reported as controls.
Metrics:
        Hits@10, Hits@50, MRR, AUC, all per query against the shared pool, with the OGB
        tie convention rank = 1 + #{neg > pos} + 0.5 #{neg == pos} (weighted sums for
        the IPW pool).  AUC_i = (W - rank_i + 1) / W.
Inference:
        paired per-query bootstrap (10,000 resamples, fixed seed) on seed-averaged
        per-query metric differences; seed-level sign counts; cross-stratum contrasts
        from independent within-stratum bootstrap draws.

Deterministic: RNG seeds are fixed; no GPU, no training, no test data.
"""
import csv
import json
import os
import time

import numpy as np

M = '/home/zhoulihui/DCDLP_MAIN'
C = f'{M}/PAPER_OGBL_COLLAB_20261019/cache'
OUT = f'{M}/PACE_20261022'
R_BOOT = 10000
BOOT_SEED = 20261022
FIXED_SEEDS = (0, 1, 2)
METRICS = ('hits10', 'hits50', 'mrr', 'auc')
PAIRS = ('RESP_SET-M0', 'RAW_SET-M0', 'ANCHOR_ONLY-M0')

ARMS_OFF = {
    'M0': f'{M}/L3_RESP_SET_COLLAB100_20261021/results/M0',
    'RESP_SET': f'{M}/L3_RESP_SET_COLLAB100_20261021/results/RESP_SET',
    'RAW_SET': f'{M}/L3_RESP_SET_COLLAB100_20261021/results/RAW_SET',
    'ANCHOR_ONLY': f'{M}/L3_COLLAB_ANCHOR_20261022/results/ANCHOR_ONLY',
}
ARMS_HARD = {
    'M0': f'{M}/HARD_EVAL4/L3_HARD_EVAL/results/M0',
    'RESP_SET': f'{M}/HARD_EVAL4/L3_HARD_EVAL/results/RESP_SET',
    'RAW_SET': f'{M}/HARD_EVAL4/L3_HARD_EVAL/results/RAW_SET',
}
STRATA = (
    ('unseen', 'cn0'), ('unseen', 'cn1'), ('unseen', 'cn2p'),
    ('seen', 'cn0'), ('seen', 'cn1'), ('seen', 'cn2p'),
)
POOLS = ('unmatched', 'unmatched_size', 'matched', 'matched_strict')
BOOT_POOLS = ('unmatched', 'unmatched_size', 'matched')
POOL_SEED = {'unmatched': 0, 'unmatched_size': 1, 'matched': 2, 'matched_strict': 3}


def py(o):
    if isinstance(o, dict):
        return {str(k): py(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [py(v) for v in o]
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    return o


def cn_of(u, v, deg, ptr, ix):
    if deg[u] == 0 or deg[v] == 0:
        return 0
    a = ix[ptr[u]:ptr[u + 1]]
    b = ix[ptr[v]:ptr[v + 1]]
    if len(a) > len(b):
        a, b = b, a
    return int(np.isin(a, b, assume_unique=True).sum()) if len(a) else 0


def cn_batch(pairs, deg, ptr, ix):
    return np.fromiter((cn_of(int(u), int(v), deg, ptr, ix) for u, v in pairs),
                       np.int64, len(pairs))


def weighted_metrics(pos, neg, w):
    """Per-query Hits@10, Hits@50, MRR, AUC for one shared negative pool."""
    order = np.argsort(neg, kind='mergesort')
    ss = neg[order]
    ww = w[order]
    cw = np.concatenate(([0.0], np.cumsum(ww)))
    W = float(cw[-1])
    left = np.searchsorted(ss, pos, 'left')
    right = np.searchsorted(ss, pos, 'right')
    W_lt = cw[left]
    W_le = cw[right]
    W_eq = W_le - W_lt
    W_gt = W - W_le
    rank = 1.0 + W_gt + 0.5 * W_eq
    return np.stack([(rank <= 10).astype(np.float32),
                     (rank <= 50).astype(np.float32),
                     (1.0 / rank).astype(np.float32),
                     ((W - rank + 1.0) / W).astype(np.float32)])


def wmean_var(x, w):
    W = float(np.sum(w))
    m = float(np.sum(w * x) / W)
    v = float(np.sum(w * (x - m) ** 2) / W)
    return m, v


def smd(pos_vals, neg_vals, w):
    mp, vp = wmean_var(pos_vals, np.ones_like(pos_vals))
    mn, vn = wmean_var(neg_vals, w)
    den = np.sqrt((vp + vn) / 2.0)
    return float((mn - mp) / den) if den > 0 else 0.0


def boot_draws(D, seed, chunk=100):
    """Bootstrap means of rows of D (n_vectors x n_queries); same indices for all rows."""
    n = D.shape[1]
    rng = np.random.default_rng(seed)
    out = np.empty((D.shape[0], R_BOOT), np.float32)
    for s in range(0, R_BOOT, chunk):
        m = min(chunk, R_BOOT - s)
        idx = rng.integers(0, n, size=(m, n), dtype=np.int32)
        out[:, s:s + m] = D[:, idx].mean(axis=2)
    return out


def order_of(values, models):
    return ' > '.join(sorted(models, key=lambda a: (-values[a], a)))


def metric_order_flips(orders):
    uniq = []
    for o in orders.values():
        if o not in uniq:
            uniq.append(o)
    return len(uniq) - 1, uniq


def main():
    t0 = time.time()
    x = np.load(f'{C}/x.npy', mmap_mode='r')
    n = len(x)
    ptr = np.load(f'{C}/ptr.npy')
    ix = np.load(f'{C}/ix.npy')
    deg = np.diff(ptr).astype(np.int64)
    vpos = np.load(f'{C}/valid_pos.npy')
    vneg = np.load(f'{C}/valid_neg.npy')
    pool = np.load(f'{M}/CORRECT_POOL_20261022.npy')
    pos_cn = np.load(f'{M}/CORRECT_POOL_pos_cn.npy')
    seen = np.load(f'{M}/CORRECT_POOL_seen.npy')

    assert n == 235868 and len(vpos) == 60084 and len(vneg) == 100000 and len(pool) == 280525
    assert len(pos_cn) == len(seen) == 60084 and deg.min() >= 1
    assert ptr[-1] == len(ix)

    # ---------------- degree deciles ----------------
    logdeg = np.log1p(deg.astype(np.float64))
    q = np.quantile(logdeg, np.linspace(0, 1, 11))
    edges = np.unique(q[1:-1])
    NB = len(edges) + 1

    def binof(d):
        return np.searchsorted(edges, np.log1p(np.asarray(d, np.float64)), side='right')

    node_bin = binof(deg)
    bin_ranges = [(int(deg[node_bin == b].min()), int(deg[node_bin == b].max())) for b in range(NB)]
    bin_sizes = np.bincount(node_bin, minlength=NB)

    def canon(pairs):
        d0, d1 = deg[pairs[:, 0]], deg[pairs[:, 1]]
        swap = (d0 > d1) | ((d0 == d1) & (pairs[:, 0] > pairs[:, 1]))
        lo = np.where(swap, pairs[:, 1], pairs[:, 0])
        hi = np.where(swap, pairs[:, 0], pairs[:, 1])
        return lo, hi

    def cells_of(pairs):
        lo, hi = canon(pairs)
        return binof(deg[lo]) * NB + binof(deg[hi])

    # ---------------- CN of negatives (cached in PACE dir) ----------------
    cpath, ppath = f'{OUT}/vneg_cn.npy', f'{OUT}/pool_cn.npy'
    if os.path.exists(cpath) and os.path.exists(ppath):
        vneg_cn = np.load(cpath)
        pool_cn = np.load(ppath)
    else:
        vneg_cn = cn_batch(vneg, deg, ptr, ix)
        pool_cn = cn_batch(pool, deg, ptr, ix)
        np.save(cpath, vneg_cn)
        np.save(ppath, pool_cn)
    assert len(vneg_cn) == len(vneg) and len(pool_cn) == len(pool)
    assert pos_cn.min() >= 0

    # ---------------- candidate negative pools ----------------
    # CN=0: official negatives, exclude the 8 training edges and CN>=1 rows.
    train = np.load(f'{C}/train.npy')
    train_keys = np.minimum(train[:, 0], train[:, 1]) * n + np.maximum(train[:, 0], train[:, 1])
    vk = np.minimum(vneg[:, 0], vneg[:, 1]) * n + np.maximum(vneg[:, 0], vneg[:, 1])
    off_ok = (vneg_cn == 0) & ~np.isin(vk, train_keys)
    cand_rows = {'cn0': np.flatnonzero(off_ok)}
    cand_src = {'cn0': 'official'}
    # CN>=1: hard pool, deduplicated by unordered pair (4,252 duplicate rows; within-group
    # score spread <= 9.6e-6, so the first representative is used).
    keys = np.minimum(pool[:, 0], pool[:, 1]) * n + np.maximum(pool[:, 0], pool[:, 1])
    _, first = np.unique(keys, return_index=True)
    uniq_rows = np.sort(first)
    cand_rows['cn1'] = uniq_rows[pool_cn[uniq_rows] == 1]
    cand_rows['cn2p'] = uniq_rows[pool_cn[uniq_rows] >= 2]
    cand_src['cn1'] = cand_src['cn2p'] = 'hard_unique'
    cand_pairs = {k: (vneg[r] if k == 'cn0' else pool[r]) for k, r in cand_rows.items()}
    cand_cells = {k: cells_of(v) for k, v in cand_pairs.items()}
    cand_cell_idx = {}
    for k, cc in cand_cells.items():
        d = {}
        for c in np.unique(cc):
            d[int(c)] = np.flatnonzero(cc == c)
        cand_cell_idx[k] = d
    cand_ldeg = {k: logdeg[canon(v)[0]] for k, v in cand_pairs.items()}
    cand_hdeg = {k: logdeg[canon(v)[1]] for k, v in cand_pairs.items()}

    # ---------------- scores ----------------
    OFF, HARD = {}, {}
    for arm, root in ARMS_OFF.items():
        for s in FIXED_SEEDS:
            z = np.load(f'{root}/seed{s}/validation_epoch100.npz')
            OFF.setdefault(arm, {})[s] = (z['positive'], z['negative'])
    for arm, root in ARMS_HARD.items():
        for s in FIXED_SEEDS:
            z = np.load(f'{root}/seed{s}/validation_epoch100.npz')
            HARD.setdefault(arm, {})[s] = (z['positive'], z['negative'])
    for arm in ('M0', 'RESP_SET', 'RAW_SET', 'ANCHOR_ONLY'):
        for s in FIXED_SEEDS:
            assert OFF[arm][s][0].shape == (60084,) and OFF[arm][s][1].shape == (100000,)
    for arm in ('M0', 'RESP_SET', 'RAW_SET'):
        for s in FIXED_SEEDS:
            assert HARD[arm][s][0].shape == (60084,) and HARD[arm][s][1].shape == (280525,)

    # sanity: unweighted official metrics reproduce stored values (tie convention/order)
    sanity = {}
    for arm in ARMS_OFF:
        vals = []
        for s in FIXED_SEEDS:
            p, ng = OFF[arm][s]
            pm = weighted_metrics(p, ng, np.ones(len(ng), np.float32)).mean(1)
            vals.append(pm)
        sanity[arm] = {m: round(float(np.mean([v[i] for v in vals])), 6)
                       for i, m in enumerate(METRICS)}

    # ---------------- strata ----------------
    prov = {'seen': seen, 'unseen': ~seen}
    cnm = {'cn0': pos_cn == 0, 'cn1': pos_cn == 1, 'cn2p': pos_cn >= 2}
    strata_masks = {(a, b): prov[a] & cnm[b] for a in ('unseen', 'seen') for b in ('cn0', 'cn1', 'cn2p')}

    matching = {}
    values = {}       # (stratum, pool, arm, metric) -> [seed float]
    perq = {}         # (stratum, pool, arm, seed) -> (4, n_pos) float32
    strat_meta = {}

    for si, (pv, cn) in enumerate(STRATA):
        name = f'{pv}|{cn}'
        mask = strata_masks[(pv, cn)]
        pidx = np.flatnonzero(mask)
        p_pairs = vpos[pidx]
        p_lo, p_hi = canon(p_pairs)
        p_ldeg, p_hdeg = logdeg[p_lo], logdeg[p_hi]
        p_cells = binof(deg[p_lo]) * NB + binof(deg[p_hi])
        targets = np.bincount(p_cells, minlength=NB * NB)
        npos = len(pidx)
        ckey = cn
        ccell = cand_cell_idx[ckey]
        csize = len(cand_rows[ckey])
        # Negative budget: 1:1 with the stratum's positives.  A size-matched random
        # subsample of the same size is evaluated as the control, so Hits@k/MRR/AUC
        # differences are not driven by pool size.
        N_budget = npos

        # match: per degree-cell allocation N_budget * target_share.  Cells with fewer
        # candidates than their allocation keep all candidates and get IPW weights.
        rng = np.random.default_rng(BOOT_SEED + 17 * si)
        sel_list, wt_list = [], []
        under_cells, under_mass, distinct_mass = 0, 0.0, 0.0
        for c in range(NB * NB):
            tc = int(targets[c])
            if tc == 0:
                continue
            t = N_budget * tc / npos
            av = ccell.get(c, np.empty(0, np.int64))
            if len(av) == 0:
                under_cells += 1
                under_mass += t
                continue
            k = int(min(max(round(t), 1), len(av)))
            pick = av if k == len(av) else rng.choice(av, k, replace=False)
            sel_list.append(pick)
            wt_list.append(np.full(k, t / k))
            distinct_mass += min(t, len(av))
            if t > len(av):
                under_cells += 1
                under_mass += t - len(av)
        sel = np.concatenate(sel_list) if sel_list else np.empty(0, np.int64)
        wt = np.concatenate(wt_list) if wt_list else np.empty(0, np.float64)
        o = np.argsort(sel, kind='stable')
        sel, wt = sel[o], wt[o]
        assert len(np.unique(sel)) == len(sel)
        W = float(wt.sum())
        ess = float(W * W / np.sum(wt * wt))
        cell_sel = cand_cells[ckey][sel]
        neg_cell_mass = np.bincount(cell_sel, weights=wt, minlength=NB * NB)
        tvd = float(0.5 * np.abs(neg_cell_mass / W - targets / npos).sum())

        # sensitivity: same procedure with 16 log-degree bins (tests whether residual
        # imbalance is a bin-resolution artefact; for CN=0 it is not).
        edges16 = np.unique(np.quantile(logdeg, np.linspace(0, 1, 17))[1:-1])
        nb16 = len(edges16) + 1
        b16 = lambda d: np.searchsorted(edges16, np.log1p(np.asarray(d, np.float64)), 'right')
        clo_c, chi_c = canon(cand_pairs[ckey])
        pcell16 = b16(deg[p_lo]) * nb16 + b16(deg[p_hi])
        ccell16_all = b16(deg[clo_c]) * nb16 + b16(deg[chi_c])
        t16 = np.bincount(pcell16, minlength=nb16 * nb16)
        cidx16 = {int(v): np.flatnonzero(ccell16_all == v) for v in np.unique(ccell16_all)}
        rng16 = np.random.default_rng(BOOT_SEED + 17 * si + 1)
        sel16, wt16, unc16 = [], [], 0.0
        for c in range(nb16 * nb16):
            tc = int(t16[c])
            if tc == 0:
                continue
            tt = N_budget * tc / npos
            av = cidx16.get(c, np.empty(0, np.int64))
            if len(av) == 0:
                unc16 += tt
                continue
            k = int(min(max(round(tt), 1), len(av)))
            pick = av if k == len(av) else rng16.choice(av, k, replace=False)
            sel16.append(pick)
            wt16.append(np.full(k, tt / k))
            if tt > len(av):
                unc16 += tt - len(av)
        sel16 = np.concatenate(sel16) if sel16 else np.empty(0, np.int64)
        wt16 = np.concatenate(wt16) if wt16 else np.empty(0, np.float64)
        smd16_lo = smd(p_ldeg, logdeg[clo_c][sel16], wt16)
        smd16_hi = smd(p_hdeg, logdeg[chi_c][sel16], wt16)
        ess16 = float(wt16.sum() ** 2 / np.sum(wt16 * wt16))

        matching[name] = dict(
            provenance=pv, cn=cn, n_pos=int(npos), candidate_pool=cand_src[ckey],
            n_candidates=int(csize), negative_budget=int(N_budget),
            n_selected=int(len(sel)), weighted_negatives=W,
            ess=ess, max_weight=float(wt.max()), min_weight=float(wt.min()),
            distinct_negative_mass_frac=float(distinct_mass / N_budget),
            underfilled_cells=int(under_cells), underfilled_target_mass_frac=float(under_mass / N_budget),
            target_cells=int((targets > 0).sum()),
            available_cells=int(sum(1 for c in range(NB * NB) if targets[c] > 0 and len(ccell.get(c, [])) > 0)),
            tvd_cell_distribution=tvd,
            smd_low_before=smd(p_ldeg, cand_ldeg[ckey], np.ones(csize)),
            smd_high_before=smd(p_hdeg, cand_hdeg[ckey], np.ones(csize)),
            smd_low_after=smd(p_ldeg, cand_ldeg[ckey][sel], wt),
            smd_high_after=smd(p_hdeg, cand_hdeg[ckey][sel], wt),
            smd_pass=bool(abs(smd(p_ldeg, cand_ldeg[ckey][sel], wt)) < 0.1 and
                          abs(smd(p_hdeg, cand_hdeg[ckey][sel], wt)) < 0.1),
            fine16_bins=int(nb16), fine16_smd_low=smd16_lo, fine16_smd_high=smd16_hi,
            fine16_smd_pass=bool(abs(smd16_lo) < 0.1 and abs(smd16_hi) < 0.1),
            fine16_ess=ess16, fine16_underfilled_mass_frac=float(unc16 / N_budget),
            degree_edges=[float(e) for e in edges], degree_bin_ranges=bin_ranges,
        )
        size_idx = np.sort(np.random.default_rng(BOOT_SEED + 31 * si).choice(
            csize, size=N_budget, replace=False))
        pools = {
            'unmatched': (np.arange(csize), np.ones(csize, np.float64)),
            'unmatched_size': (size_idx, np.ones(len(size_idx), np.float64)),
            'matched': (sel, wt),
            'matched_strict': (sel, np.ones(len(sel), np.float64)),
        }
        pc = cand_cells[ckey]
        for pool_name, (rows, w) in pools.items():
            neg_cell = pc[rows]
            matching[name][f'{pool_name}_n_neg'] = int(len(rows))
            matching[name][f'{pool_name}_weighted_n'] = float(w.sum())
            if pool_name != 'unmatched':
                mass = np.bincount(neg_cell, weights=w, minlength=NB * NB)
                matching[name][f'{pool_name}_tvd'] = float(
                    0.5 * np.abs(mass / w.sum() - targets / npos).sum())
        arms_here = [a for a in ('M0', 'RESP_SET', 'RAW_SET') if a in OFF] + \
                    (['ANCHOR_ONLY'] if ckey == 'cn0' else [])
        for arm in arms_here:
            for s in FIXED_SEEDS:
                if ckey == 'cn0':
                    ps = OFF[arm][s][0][pidx]
                    ns_all = OFF[arm][s][1]
                else:
                    ps = HARD[arm][s][0][pidx]
                    ns_all = HARD[arm][s][1]
                for pool_name, (rows, w) in pools.items():
                    ns = ns_all[cand_rows[ckey][rows]]
                    pq = weighted_metrics(ps, ns, w)
                    vals = pq.mean(1)
                    for i, m in enumerate(METRICS):
                        values.setdefault((name, pool_name, arm, m), []).append(float(vals[i]))
                    perq[(name, pool_name, arm, s)] = pq
        strat_meta[name] = dict(n_pos=int(npos), provenance=pv, cn=cn,
                                arms=arms_here,
                                cell_targets={str(int(c)): int(targets[c])
                                              for c in np.flatnonzero(targets)})
        print(f'[{time.time() - t0:6.1f}s] {name:14s} n={npos:6d} '
              f'uncov={matching[name]["underfilled_target_mass_frac"]:.4f} SMD after='
              f'{matching[name]["smd_low_after"]:+.3f}/{matching[name]["smd_high_after"]:+.3f} '
              f'(fine16 {matching[name]["fine16_smd_low"]:+.3f}/{matching[name]["fine16_smd_high"]:+.3f}) '
              f'ESS={ess:.0f}/{W:.0f}', flush=True)

    # ---------------- aggregation ----------------
    agg = {}
    for pool_name in POOLS:
        for arm in ('M0', 'RESP_SET', 'RAW_SET', 'ANCHOR_ONLY'):
            avail = [st for st in values if st[1] == pool_name and st[2] == arm]
            if not avail:
                continue
            for m in METRICS:
                per = {st[0]: float(np.mean(values[(st[0], pool_name, arm, m)]))
                       for st in avail}
                un = [v for k, v in per.items() if k.startswith('unseen')]
                sn = [v for k, v in per.items() if k.startswith('seen')]
                wu = [strat_meta[k]['n_pos'] for k in per if k.startswith('unseen')]
                ws = [strat_meta[k]['n_pos'] for k in per if k.startswith('seen')]
                agg[(pool_name, arm, m)] = dict(
                    macro_unseen=float(np.mean(un)) if len(un) == 3 else None,
                    micro_unseen=float(np.average(un, weights=wu)) if len(un) == 3 else None,
                    macro_seen=float(np.mean(sn)) if len(sn) == 3 else None,
                    micro_seen=float(np.average(sn, weights=ws)) if len(sn) == 3 else None,
                    macro_unseen_available=float(np.mean(un)),
                    micro_unseen_available=float(np.average(un, weights=wu)),
                    n_unseen_strata=len(un), n_seen_strata=len(sn),
                    macro_all=float(np.mean(list(per.values()))),
                    micro_all=float(np.average(list(per.values()),
                                               weights=[strat_meta[k]['n_pos'] for k in per])),
                    by_stratum=per)

    # ---------------- bootstrap per stratum/pool ----------------
    draws = {}
    diffs = {}
    for si, (pv, cn) in enumerate(STRATA):
        name = f'{pv}|{cn}'
        arms_here = strat_meta[name]['arms']
        for pool_name in BOOT_POOLS:
            A = {}
            for arm in arms_here:
                qs = np.stack([perq[(name, pool_name, arm, s)] for s in FIXED_SEEDS]).mean(0)
                A[arm] = qs
            vectors, labels = [], []
            for pair in PAIRS:
                hi, base = pair.split('-')[0], pair.split('-')[1]
                if hi not in A:
                    continue
                for mi, m in enumerate(METRICS):
                    vectors.append(A[hi][mi] - A[base][mi])
                    labels.append((pair, m))
            if not vectors:
                continue
            D = np.stack(vectors).astype(np.float32)
            dr = boot_draws(D, BOOT_SEED + 101 * si + POOL_SEED[pool_name])
            draws[(name, pool_name)] = (labels, dr)
            for k, (pair, m) in enumerate(labels):
                hi = pair.split('-')[0]
                dmean = float(D[k].mean())
                lo, hiq = np.percentile(dr[k], [2.5, 97.5])
                seed_d = [float(np.mean(perq[(name, pool_name, hi, s)][METRICS.index(m)] -
                                        perq[(name, pool_name, 'M0', s)][METRICS.index(m)]))
                          for s in FIXED_SEEDS]
                diffs[(name, pool_name, pair, m)] = dict(
                    mean_delta=dmean, ci_lo=float(lo), ci_hi=float(hiq),
                    seed_deltas=seed_d, positive_seeds=int(sum(d > 0 for d in seed_d)),
                    negative_seeds=int(sum(d < 0 for d in seed_d)),
                    zero_seeds=int(sum(d == 0 for d in seed_d)))
        print(f'[{time.time() - t0:6.1f}s] bootstrap done {name}', flush=True)

    # ---------------- cross-stratum contrasts (independent bootstrap draws) ----------------
    cross = {}
    for pool_name in POOLS:
        for i in range(len(STRATA)):
            for j in range(i + 1, len(STRATA)):
                a = f'{STRATA[i][0]}|{STRATA[i][1]}'
                b = f'{STRATA[j][0]}|{STRATA[j][1]}'
                if (a, pool_name) not in draws or (b, pool_name) not in draws:
                    continue
                la, da = draws[(a, pool_name)]
                lb, db = draws[(b, pool_name)]
                common = [(k, x) for k, x in enumerate(la) if x in lb]
                for ka, lab in common:
                    kb = lb.index(lab)
                    dd = da[ka] - db[kb]
                    diff = float(dd.mean())
                    lo, hi = np.percentile(dd, [2.5, 97.5])
                    da0, db0 = diffs[(a, pool_name, lab[0], lab[1])], diffs[(b, pool_name, lab[0], lab[1])]
                    nonoverlap = bool(da0['ci_hi'] < db0['ci_lo'] or db0['ci_hi'] < da0['ci_lo'])
                    cross[(a, b, pool_name, lab[0], lab[1])] = dict(
                        delta_a=da0['mean_delta'], delta_b=db0['mean_delta'],
                        diff=diff, ci_lo=float(lo), ci_hi=float(hi),
                        sign_a=int(np.sign(round(da0['mean_delta'], 12))),
                        sign_b=int(np.sign(round(db0['mean_delta'], 12))),
                        sign_flip=bool(np.sign(round(da0['mean_delta'], 12)) !=
                                       np.sign(round(db0['mean_delta'], 12))),
                        nonoverlap_ci=nonoverlap,
                        diff_excludes_zero=bool(lo > 0 or hi < 0),
                        boot_p=float(min(1.0, 2 * min((dd <= 0).mean(), (dd >= 0).mean()))))

    # ---------------- cross-pool contrasts (same queries, paired bootstrap) ----------------
    cross_pool = {}
    for si, (pv, cn) in enumerate(STRATA):
        name = f'{pv}|{cn}'
        arms_here = strat_meta[name]['arms']
        for ri, ref_name in enumerate(('unmatched_size', 'unmatched')):
            vectors, labels = [], []
            for pi, pair in enumerate(PAIRS):
                hi = pair.split('-')[0]
                if hi not in arms_here:
                    continue
                for mi, m in enumerate(METRICS):
                    qm = np.mean([perq[(name, 'matched', hi, s)][mi] -
                                  perq[(name, 'matched', 'M0', s)][mi] for s in FIXED_SEEDS], axis=0)
                    qr = np.mean([perq[(name, ref_name, hi, s)][mi] -
                                  perq[(name, ref_name, 'M0', s)][mi] for s in FIXED_SEEDS], axis=0)
                    vectors.append(qm - qr)
                    labels.append((pair, m))
            if not vectors:
                continue
            D = np.stack(vectors).astype(np.float32)
            dr = boot_draws(D, BOOT_SEED + 401 * si + 13 * ri)
            for k, (pair, m) in enumerate(labels):
                dm = diffs[(name, 'matched', pair, m)]
                drf = diffs[(name, ref_name, pair, m)]
                lo, hiq = np.percentile(dr[k], [2.5, 97.5])
                cross_pool[(name, ref_name, pair, m)] = dict(
                    delta_matched=dm['mean_delta'], delta_ref=drf['mean_delta'],
                    diff=float(dm['mean_delta'] - drf['mean_delta']),
                    ci_lo=float(lo), ci_hi=float(hiq),
                    sign_flip=bool(np.sign(round(dm['mean_delta'], 12)) !=
                                   np.sign(round(drf['mean_delta'], 12))),
                    nonoverlap_ci=bool(dm['ci_hi'] < drf['ci_lo'] or drf['ci_hi'] < dm['ci_lo']),
                    diff_excludes_zero=bool(lo > 0 or hiq < 0),
                    boot_p=float(min(1.0, 2 * min((dr[k] <= 0).mean(), (dr[k] >= 0).mean()))))

    # ---------------- ranking tables ----------------
    rank_rows = []
    order_by = {}
    for (pv, cn) in STRATA:
        name = f'{pv}|{cn}'
        models = strat_meta[name]['arms']
        for pool_name in POOLS:
            vals = {m: {mt: float(np.mean(values[(name, pool_name, m, mt)]))
                        for mt in METRICS} for m in models}
            orders = {mt: order_of({m: vals[m][mt] for m in models}, models) for mt in METRICS}
            order_by[(name, pool_name)] = orders
            flips, uniq = metric_order_flips(orders)
            rank_rows.append(dict(stratum=name, pool=pool_name,
                                  n_pos=strat_meta[name]['n_pos'],
                                  values=vals, orders=orders,
                                  orders_by_metric=uniq, metric_order_flips=flips))

    # order flips vs the same-size random control and vs the full published pool
    order_flips = []
    for (pv, cn) in STRATA:
        name = f'{pv}|{cn}'
        for ref in ('unmatched_size', 'unmatched'):
            for pool_name in ('matched', 'matched_strict'):
                a = order_by[(name, ref)]['hits50'].split(' > ')
                b = order_by[(name, pool_name)]['hits50'].split(' > ')
                common = [m for m in a if m in b]
                a2 = [m for m in a if m in common]
                b2 = [m for m in b if m in common]
                if a2 != b2:
                    order_flips.append(dict(stratum=name, pool=pool_name, metric='hits50',
                                            reference=ref,
                                            reference_order=' > '.join(a2),
                                            pool_order=' > '.join(b2)))
    # order flips across CN within provenance/pool
    for pv in ('unseen', 'seen'):
        for pool_name in POOLS:
            common_models = ['M0', 'RESP_SET', 'RAW_SET']
            os_ = {cn: [m for m in order_by[(f'{pv}|{cn}', pool_name)]['hits50'].split(' > ')
                        if m in common_models] for cn in ('cn0', 'cn1', 'cn2p')}
            for cn in ('cn1', 'cn2p'):
                if os_[cn] != os_['cn0']:
                    order_flips.append(dict(stratum=f'{pv}|{cn}', pool=pool_name, metric='hits50',
                                            reference=f'{pv}|cn0',
                                            reference_order=' > '.join(os_['cn0']),
                                            pool_order=' > '.join(os_[cn])))

    # ---------------- write outputs ----------------
    meta = dict(
        generated_by='PACE_20261022/pace_analysis.py', date='2026-10-22',
        n_nodes=int(n), n_train_edges=int(len(train)), n_valid_pos=60084,
        seeds=list(FIXED_SEEDS), bootstrap_resamples=R_BOOT, bootstrap_seed=BOOT_SEED,
        metrics=list(METRICS), degree_bins_requested=10, degree_bins_realised=int(NB),
        degree_log_quantiles=[float(v) for v in q], degree_edges=[float(v) for v in edges],
        degree_bin_sizes=bin_sizes.tolist(), degree_bin_ranges=bin_ranges,
        candidate_pool_sizes={k: int(len(v)) for k, v in cand_rows.items()},
        official_cn_counts=[int((vneg_cn == 0).sum()), int((vneg_cn == 1).sum()),
                            int((vneg_cn >= 2).sum())],
        hard_unique_pairs=int(len(uniq_rows)), hard_rows=int(len(pool)),
        hard_unique_cn_counts=[int((pool_cn[uniq_rows] == 1).sum()),
                               int((pool_cn[uniq_rows] >= 2).sum())],
        official_train_edge_negatives=int(np.isin(vk, train_keys).sum()),
        official_cn0_excluded_train_edges=int(((vneg_cn == 0) & np.isin(vk, train_keys)).sum()),
        sanity_official_metrics_from_full_pool=sanity,
        test_opened=False, gpu_used=False,
    )
    result = dict(meta=meta, strata={k: v for k, v in strat_meta.items()},
                  matching=matching, metrics={f'{a}|{b}|{c}|{d}': v
                                              for (a, b, c, d), v in values.items()},
                  aggregate={f'{a}|{b}|{c}': v for (a, b, c), v in agg.items()},
                  differences={f'{a}|{b}|{c}|{d}': v for (a, b, c, d), v in diffs.items()},
                  cross_stratum={f'{a}~{b}|{c}|{d}|{e}': v for (a, b, c, d, e), v in cross.items()},
                  cross_pool={f'{a}~{b}|{c}|{d}': v for (a, b, c, d), v in cross_pool.items()},
                  ranking=rank_rows, order_flips=order_flips)
    with open(f'{OUT}/pace_results.json', 'w') as f:
        json.dump(py(result), f, indent=1, sort_keys=True)

    with open(f'{OUT}/pace_stratum_metrics.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['stratum', 'pool', 'model', 'metric', 'seed0', 'seed1', 'seed2', 'mean'])
        for (name, pool_name, arm, m), v in sorted(values.items()):
            w.writerow([name, pool_name, arm, m] + [f'{x:.8f}' for x in v] + [f'{np.mean(v):.8f}'])
    with open(f'{OUT}/pace_aggregate.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['pool', 'model', 'metric', 'macro_unseen', 'micro_unseen',
                    'macro_seen', 'micro_seen', 'macro_all'])
        for (pool_name, arm, m), v in sorted(agg.items()):
            fmt = lambda z: '' if z is None else f'{z:.8f}'
            w.writerow([pool_name, arm, m, fmt(v['macro_unseen']), fmt(v['micro_unseen']),
                        fmt(v['macro_seen']), fmt(v['micro_seen']), f'{v["macro_all"]:.8f}'])
    with open(f'{OUT}/pace_differences.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['stratum', 'pool', 'pair', 'metric', 'mean_delta', 'ci_lo', 'ci_hi',
                    'seed0', 'seed1', 'seed2', 'pos_seeds', 'neg_seeds', 'zero_seeds'])
        for (name, pool_name, pair, m), v in sorted(diffs.items()):
            w.writerow([name, pool_name, pair, m, f'{v["mean_delta"]:.8f}', f'{v["ci_lo"]:.8f}',
                        f'{v["ci_hi"]:.8f}'] + [f'{x:.8f}' for x in v['seed_deltas']] +
                       [v['positive_seeds'], v['negative_seeds'], v['zero_seeds']])
    with open(f'{OUT}/pace_cross_stratum.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['stratum_a', 'stratum_b', 'pool', 'pair', 'metric', 'delta_a', 'delta_b',
                    'diff', 'ci_lo', 'ci_hi', 'sign_flip', 'nonoverlap_ci', 'diff_excludes_zero', 'boot_p'])
        for (a, b, pool_name, pair, m), v in sorted(cross.items()):
            w.writerow([a, b, pool_name, pair, m, f'{v["delta_a"]:.8f}', f'{v["delta_b"]:.8f}',
                        f'{v["diff"]:.8f}', f'{v["ci_lo"]:.8f}', f'{v["ci_hi"]:.8f}',
                        int(v['sign_flip']), int(v['nonoverlap_ci']), int(v['diff_excludes_zero']),
                        f'{v["boot_p"]:.5f}'])
    with open(f'{OUT}/pace_cross_pool.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['stratum', 'reference_pool', 'pair', 'metric', 'delta_matched', 'delta_ref',
                    'diff', 'ci_lo', 'ci_hi', 'sign_flip', 'nonoverlap_ci',
                    'diff_excludes_zero', 'boot_p'])
        for (name, ref_name, pair, m), v in sorted(cross_pool.items()):
            w.writerow([name, ref_name, pair, m, f'{v["delta_matched"]:.8f}', f'{v["delta_ref"]:.8f}',
                        f'{v["diff"]:.8f}', f'{v["ci_lo"]:.8f}', f'{v["ci_hi"]:.8f}',
                        int(v['sign_flip']), int(v['nonoverlap_ci']), int(v['diff_excludes_zero']),
                        f'{v["boot_p"]:.5f}'])
    with open(f'{OUT}/pace_matching.csv', 'w', newline='') as f:
        w = csv.writer(f)
        cols = ['stratum', 'n_pos', 'candidate_pool', 'n_candidates', 'negative_budget',
                'n_selected', 'weighted_negatives', 'ess', 'max_weight',
                'distinct_negative_mass_frac', 'underfilled_cells',
                'underfilled_target_mass_frac', 'tvd_cell_distribution',
                'smd_low_before', 'smd_high_before', 'smd_low_after', 'smd_high_after', 'smd_pass',
                'fine16_smd_low', 'fine16_smd_high', 'fine16_smd_pass', 'fine16_ess',
                'fine16_underfilled_mass_frac']
        w.writerow(cols)
        for name, v in sorted(matching.items()):
            w.writerow([name] + [v[c] if not isinstance(v[c], float) else f'{v[c]:.6f}'
                                 for c in cols[1:]])
    with open(f'{OUT}/pace_ranking_flips.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['stratum', 'pool', 'n_pos', 'metric', 'order', 'values'])
        for r in rank_rows:
            for m in METRICS:
                w.writerow([r['stratum'], r['pool'], r['n_pos'], m, r['orders'][m],
                            '; '.join(f'{k}={r["values"][k][m]:.6f}' for k in r['values'])])

    print(f'[{time.time() - t0:6.1f}s] wrote results to {OUT}', flush=True)
    print('model orders H@50 (matched):')
    for (pv, cn) in STRATA:
        print(' ', f'{pv}|{cn}', order_by[(f'{pv}|{cn}', 'matched')]['hits50'])
    print('degree bins:', bin_ranges)
    print('matching SMD after:',
          {k: (round(v['smd_low_after'], 3), round(v['smd_high_after'], 3)) for k, v in matching.items()})
    print('cross-pool sign flips with non-overlapping CI (H@50):')
    for (name, ref_name, pair, m), v in sorted(cross_pool.items()):
        if m == 'hits50' and v['sign_flip'] and v['nonoverlap_ci']:
            print(f'  {name:14s} {pair:18s} size={v["delta_ref"]:+.5f} matched={v["delta_matched"]:+.5f} '
                  f'diff={v["diff"]:+.5f} [{v["ci_lo"]:+.5f},{v["ci_hi"]:+.5f}]')


if __name__ == '__main__':
    main()
