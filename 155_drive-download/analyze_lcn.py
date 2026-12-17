"""Evaluate Local Competition Normalization (LCN) across pools and arms."""
import glob, json, os
import numpy as np
import scipy.sparse as sp

HERE = os.path.dirname(os.path.abspath(__file__))
SNAP = os.path.dirname(HERE)
DATA = os.path.join(SNAP, 'DATASETS', 'citation')
RUNS = os.path.join(HERE, 'resp_hn_runs')
OUT = os.path.join(HERE, 'LCN_ANALYSIS.json')


def load(ds):
    z = np.load(os.path.join(DATA, ds + '.npz'))
    return {k: z[k] for k in ('x', 'train', 'valid_pos', 'valid_neg')}


def graph(ds):
    a = load(ds); n = len(a['x']); tr = np.asarray(a['train'])
    g = sp.csr_matrix((np.ones(2 * len(tr), np.float32),
                       (np.r_[tr[:, 0], tr[:, 1]], np.r_[tr[:, 1], tr[:, 0]])), shape=(n, n))
    g.sum_duplicates(); g.data[:] = 1; g.sort_indices()
    deg = np.asarray(g.sum(1)).ravel().astype(np.float64)
    invlog = np.where(deg > 1, 1 / np.log(np.maximum(deg, 2)), 0.0)
    invdeg = np.where(deg > 0, 1 / np.maximum(deg, 1), 0.0)
    CN = (g @ g).tocsr(); AA = (g @ sp.diags(invlog) @ g).tocsr(); RA = (g @ sp.diags(invdeg) @ g).tocsr()
    return a, deg, CN, AA, RA


def vals(M, p):
    p = np.asarray(p).reshape(-1, 2)
    return np.asarray(M[p[:, 0], p[:, 1]]).ravel().astype(np.float64)


def metrics(pos, neg):
    ranks = 1 + (neg > pos[:, None]).sum(1) + 0.5 * (neg == pos[:, None]).sum(1)
    scores = np.r_[pos, neg.ravel()].astype(np.float64)
    labels = np.r_[np.ones(len(pos)), np.zeros(neg.size)]
    order = np.argsort(scores); sl = labels[order][::-1]; tp = np.cumsum(sl)
    ap = float((tp / np.arange(1, len(scores) + 1) * sl).sum() / labels.sum())
    srt = np.argsort(scores); rk = np.empty(len(scores)); rk[srt] = np.arange(1, len(scores) + 1)
    auc = float((rk[labels == 1].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * neg.size))
    return dict(mrr=float((1 / ranks).mean()), ap=ap, auc=auc,
                hits10=float((ranks <= 10).mean()), hits20=float((ranks <= 20).mean()))


def lcn(pos, neg, cn_pos, cn_neg, lam_mode='diversity', value_mode='mean', rng=None):
    q, k = neg.shape
    pp = pos.copy(); nn = neg.copy(); lams = []
    for i in range(q):
        s = np.r_[pos[i], neg[i]]; c = np.r_[cn_pos[i], cn_neg[i]]
        if rng is not None:
            c = rng.permutation(c)
        counts = []
        for b in [0, 1, 2]:
            m = (c >= 2) if b == 2 else (c == b); counts.append(int(m.sum()))
        d = 1.0 - max(counts) / len(c) if len(c) else 0.0
        lam = d if lam_mode == 'diversity' else (1.0 if lam_mode == 'full' else 0.0)
        lams.append(lam)
        if lam < 1e-8: continue
        for b in [0, 1, 2]:
            m = (c >= 2) if b == 2 else (c == b)
            if m.sum() < 2: continue
            mu = s[m].mean()
            if value_mode == 'mean': s[m] = s[m] - lam * mu
            elif value_mode == 'z': s[m] = (s[m] - mu) / (s[m].std() + 1e-8) * lam + s[m] * (1 - lam)
        pp[i] = s[0]; nn[i] = s[1:]
    return pp, nn, float(np.mean(lams))


def bootstrap_delta(pos, neg, pos2, neg2, n_boot=2000, seed=20261022):
    r1 = 1 / (1 + (neg > pos[:, None]).sum(1) + 0.5 * (neg == pos[:, None]).sum(1))
    r2 = 1 / (1 + (neg2 > pos2[:, None]).sum(1) + 0.5 * (neg2 == pos2[:, None]).sum(1))
    d = r2 - r1; rng = np.random.RandomState(seed); q = len(d); vals = []
    for _ in range(n_boot):
        ix = rng.randint(q, size=q); vals.append(float(d[ix].mean()))
    return dict(mean=float(d.mean()), ci=[float(np.quantile(vals, .025)), float(np.quantile(vals, .975))],
                wins=int((d > 0).sum()), losses=int((d < 0).sum()), n=q)


def pool_arrays(ds, a, deg, CN, AA, RA, pool, arm, seed):
    q = len(a['valid_pos']); vp = np.asarray(a['valid_pos']).reshape(-1, 2)
    if pool == 'random':
        neg_pairs = np.asarray(a['valid_neg']).reshape(-1, 2); pos_scores = None
    elif pool == 'hard':
        z = np.load(os.path.join(HERE, 'hard_pool_%s.npz' % ds), allow_pickle=True)
        neg_pairs = z['negative'].reshape(-1, 2); pos_scores = None
    else:
        z = np.load(os.path.join(HERE, 'mix_pool_%s_%s.npz' % (ds, pool)), allow_pickle=True)
        neg_pairs = z['negative'].reshape(-1, 2); pos_scores = None
    cn_pos = vals(CN, vp); cn_neg = vals(CN, neg_pairs).reshape(q, 20)
    if arm.startswith('HEUR_'):
        mat = {'HEUR_CN': CN, 'HEUR_AA': AA, 'HEUR_RA': RA}[arm]
        pp = vals(mat, vp); nn = vals(mat, neg_pairs).reshape(q, 20)
        return pp, nn, cn_pos, cn_neg
    zp = np.load(os.path.join(RUNS, ds, arm + '_mix', 'seed%d' % seed, 'scores.npz'))
    if pool == 'random':
        return zp['random_pos'].astype(np.float64), zp['random_neg'].astype(np.float64), cn_pos, cn_neg
    if pool == 'hard':
        return zp['hard_pos'].astype(np.float64), zp['hard_neg'].astype(np.float64), cn_pos, cn_neg
    return zp['mix_%s_pos' % pool].astype(np.float64), zp['mix_%s_neg' % pool].astype(np.float64), cn_pos, cn_neg


def main():
    out = {}
    pools = ['random', 'hard', 'A_10_6_4', 'B_5_5_10', 'C_15_3_2', 'D_random2hop', 'E_7_7_6']
    for ds in ['citeseer', 'cora', 'pubmed']:
        a, deg, CN, AA, RA = graph(ds)
        out[ds] = {}
        for arm in ['M0', 'RESP_SET', 'RAW_SET', 'HEUR_CN', 'HEUR_AA', 'HEUR_RA']:
            out[ds][arm] = {}
            for pool in pools:
                rows = []
                # heuristics and PubMed only have M0; skip missing gracefully
                seeds = [0, 1, 2] if arm != 'HEUR_CN' and arm != 'HEUR_AA' and arm != 'HEUR_RA' else [0]
                for seed in seeds:
                    try:
                        pos, neg, cp, cn = pool_arrays(ds, a, deg, CN, AA, RA, pool, arm, seed)
                    except Exception:
                        continue
                    raw = metrics(pos, neg)
                    pp, nn, lam = lcn(pos, neg, cp, cn)
                    adj = metrics(pp, nn)
                    ppf, nnf, _ = lcn(pos, neg, cp, cn, lam_mode='full')
                    full = metrics(ppf, nnf)
                    ppr, nnr, _ = lcn(pos, neg, cp, cn, rng=np.random.RandomState(20261022 + seed))
                    perm = metrics(ppr, nnr)
                    boot = bootstrap_delta(pos, neg, pp, nn, seed=20261022 + seed)
                    rows.append(dict(seed=seed, raw=raw, lcn=adj, full=full, perm=perm, lam=lam, boot=boot))
                if rows: out[ds][arm][pool] = rows
    with open(OUT, 'w') as f: json.dump(out, f, indent=2)
    # print summary
    for ds in out:
        print('\n==', ds, '==')
        for arm in ['M0', 'RESP_SET', 'RAW_SET', 'HEUR_CN', 'HEUR_AA', 'HEUR_RA']:
            if arm not in out[ds]: continue
            for pool in pools:
                if pool not in out[ds][arm]: continue
                rows = out[ds][arm][pool]
                raw = np.mean([r['raw']['mrr'] for r in rows]); adj = np.mean([r['lcn']['mrr'] for r in rows])
                print('%-7s %-14s raw %.4f lcn %.4f d %+.4f full %.4f perm %.4f lam %.2f' % (
                    arm, pool, raw, adj, adj - raw,
                    np.mean([r['full']['mrr'] for r in rows]), np.mean([r['perm']['mrr'] for r in rows]),
                    np.mean([r['lam'] for r in rows])))


if __name__ == '__main__':
    main()
