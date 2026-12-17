"""Final LCN evaluation with a diversity gate threshold tau."""
import json, os
import numpy as np
import scipy.sparse as sp

HERE = os.path.dirname(os.path.abspath(__file__))
SNAP = os.path.dirname(HERE)
DATA = os.path.join(SNAP, 'DATASETS', 'citation')
RUNS = os.path.join(HERE, 'resp_hn_runs')
OUT = os.path.join(HERE, 'LCN_FINAL.json')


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
    CN = (g @ g).tocsr(); AA = (g @ sp.diags(invlog) @ g).tocsr()
    return a, deg, CN, AA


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
    return dict(mrr=float((1 / ranks).mean()), ap=ap, auc=auc)


def lcn(pos, neg, cp, cn, tau, rng=None):
    q, k = neg.shape; pp = pos.copy(); nn = neg.copy(); touched = 0; lams = []
    for i in range(q):
        s = np.r_[pos[i], neg[i]]; c = np.r_[cp[i], cn[i]]
        if rng is not None: c = rng.permutation(c)
        counts = [int(((c >= 2) if b == 2 else (c == b)).sum()) for b in [0, 1, 2]]
        d = 1.0 - max(counts) / len(c) if len(c) else 0.0
        lam = d if d >= tau else 0.0
        lams.append(lam)
        if lam < 1e-8: continue
        touched += 1
        for b in [0, 1, 2]:
            m = (c >= 2) if b == 2 else (c == b)
            if m.sum() < 2: continue
            s[m] = s[m] - lam * s[m].mean()
        pp[i] = s[0]; nn[i] = s[1:]
    return pp, nn, touched / q, float(np.mean(lams))


def boot_delta(pos, neg, pp, nn, n=2000, seed=20261022):
    r1 = 1 / (1 + (neg > pos[:, None]).sum(1) + 0.5 * (neg == pos[:, None]).sum(1))
    r2 = 1 / (1 + (nn > pp[:, None]).sum(1) + 0.5 * (nn == pp[:, None]).sum(1))
    d = r2 - r1; rng = np.random.RandomState(seed); q = len(d); vals = []
    for _ in range(n):
        ix = rng.randint(q, size=q); vals.append(float(d[ix].mean()))
    return dict(mean=float(d.mean()), ci=[float(np.quantile(vals, .025)), float(np.quantile(vals, .975))],
                wins=int((d > 0).sum()), n=q)


def get_pool(ds, a, pool, arm, seed):
    q = len(a['valid_pos']); vp = np.asarray(a['valid_pos']).reshape(-1, 2)
    if pool == 'random': neg_pairs = np.asarray(a['valid_neg']).reshape(-1, 2)
    elif pool == 'hard': neg_pairs = np.load(os.path.join(HERE, 'hard_pool_%s.npz' % ds), allow_pickle=True)['negative'].reshape(-1, 2)
    else: neg_pairs = np.load(os.path.join(HERE, 'mix_pool_%s_%s.npz' % (ds, pool)), allow_pickle=True)['negative'].reshape(-1, 2)
    if arm.startswith('HEUR_'):
        return None, None, vp, neg_pairs
    zp = np.load(os.path.join(RUNS, ds, arm + '_mix', 'seed%d' % seed, 'scores.npz'))
    if pool == 'random': return zp['random_pos'].astype(np.float64), zp['random_neg'].astype(np.float64), vp, neg_pairs
    if pool == 'hard': return zp['hard_pos'].astype(np.float64), zp['hard_neg'].astype(np.float64), vp, neg_pairs
    return zp['mix_%s_pos' % pool].astype(np.float64), zp['mix_%s_neg' % pool].astype(np.float64), vp, neg_pairs


def main():
    pools = ['random', 'hard', 'A_10_6_4', 'B_5_5_10', 'C_15_3_2', 'D_random2hop', 'E_7_7_6']
    taus = [0.0, 0.05, 0.1, 0.15, 0.2]
    out = {}
    for ds in ['citeseer', 'cora', 'pubmed']:
        a, deg, CN, AA = graph(ds); out[ds] = {}
        arms = ['M0', 'RESP_SET', 'RAW_SET', 'HEUR_AA']
        for arm in arms:
            out[ds][arm] = {}
            if arm.startswith('HEUR_'): seeds = [0]
            elif arm == 'RESP_SET': seeds = [0, 1, 2]
            else: seeds = [0, 1, 2, 3, 4]
            for pool in pools:
                rows = []
                for seed in seeds:
                    try:
                        pos, neg, vp, npairs = get_pool(ds, a, pool, arm, seed)
                    except Exception:
                        continue
                    if arm.startswith('HEUR_'):
                        pos = vals(AA, vp); neg = vals(AA, npairs).reshape(len(vp), 20)
                    cp = vals(CN, vp); cn = vals(CN, npairs).reshape(len(vp), 20)
                    raw = metrics(pos, neg)
                    for tau in taus:
                        pp, nn, touched, lam = lcn(pos, neg, cp, cn, tau)
                        m = metrics(pp, nn)
                        rows.append(dict(seed=seed, tau=tau, raw=raw, lcn=m, touched=touched, lam=lam,
                                         boot=boot_delta(pos, neg, pp, nn, seed=20261022 + seed) if tau == 0.15 else None))
                if rows: out[ds][arm][pool] = rows
    with open(OUT, 'w') as f: json.dump(out, f, indent=2)
    # summary at tau=0.15
    for ds in out:
        print('\n==', ds, '==')
        for arm in out[ds]:
            print('--', arm)
            for pool in pools:
                if pool not in out[ds][arm]: continue
                rows = [r for r in out[ds][arm][pool] if r['tau'] == 0.15]
                if not rows: continue
                raw = np.mean([r['raw']['mrr'] for r in rows]); adj = np.mean([r['lcn']['mrr'] for r in rows])
                ap = np.mean([r['lcn']['ap'] - r['raw']['ap'] for r in rows])
                auc = np.mean([r['lcn']['auc'] - r['raw']['auc'] for r in rows])
                print('%-10s raw %.4f lcn %.4f dMRR %+.4f dAP %+.3f dAUC %+.3f touched %.2f lam %.2f' % (
                    pool, raw, adj, adj - raw, ap, auc, np.mean([r['touched'] for r in rows]), np.mean([r['lam'] for r in rows])))


if __name__ == '__main__':
    main()
