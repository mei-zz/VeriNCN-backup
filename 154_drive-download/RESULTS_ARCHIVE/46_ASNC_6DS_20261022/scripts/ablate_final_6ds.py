"""Unified ablations for the final calibration method on all datasets/arms.

Methods
  raw          : host scores, no calibration
  lcn          : per-query local CN-bucket mean subtraction, lambda = diversity, no gate
  sgc          : cross-fitted global per-CN-bucket mean offsets
  snc_all      : CDF percentile vs all candidates (positives + negatives) of other queries
  snc_neg      : CDF percentile vs known non-edges of other queries (fixed SNC)
  asnc         : snc_neg + pool gate (p_hard>=.25) + inner-CV gain gate (final)
No test arrays are opened.
"""
import os, json, numpy as np, scipy.sparse as sp

HERE = os.path.dirname(os.path.abspath(__file__)); SNAP = os.path.dirname(HERE)
DATA = os.path.join(SNAP, 'DATASETS', 'citation'); RUNS = os.path.join(HERE, 'resp_hn_runs'); EXT = os.path.join(HERE, 'external_runs')
DSETS = ['citeseer', 'cora', 'pubmed', 'amazon_photo', 'coauthor_cs', 'amazon_computers']
POOLS = ['random', 'hard', 'A_10_6_4', 'B_5_5_10', 'D_random2hop']
BUCKETS = [0, 1, 2]


def load(ds):
    z = np.load(os.path.join(DATA, ds + '.npz'))
    return {k: z[k] for k in ('x', 'train', 'valid_pos', 'valid_neg')}


def graph(ds):
    a = load(ds); n = len(a['x']); tr = np.asarray(a['train'])
    g = sp.csr_matrix((np.ones(2 * len(tr), np.float32),
                       (np.r_[tr[:, 0], tr[:, 1]], np.r_[tr[:, 1], tr[:, 0]])), shape=(n, n))
    g.sum_duplicates(); g.data[:] = 1; g.sort_indices()
    return a, (g @ g).tocsr()


def vals(M, p):
    p = np.asarray(p).reshape(-1, 2)
    return np.asarray(M[p[:, 0], p[:, 1]]).ravel().astype(np.float64)


def pq(pos, neg):
    q, k = neg.shape; mrr = []; auc = []
    for i in range(q):
        r = 1 + (neg[i] > pos[i]).sum() + 0.5 * (neg[i] == pos[i]).sum()
        mrr.append(1.0 / r)
        auc.append(((neg[i] < pos[i]).sum() + 0.5 * (neg[i] == pos[i]).sum()) / k)
    return dict(mrr=float(np.mean(mrr)), ap=float(np.mean(mrr)), auc=float(np.mean(auc)))


def buckets(c):
    return np.minimum(c.astype(int), 2)


def diversity(c):
    cnt = [int(((c >= 2) if b == 2 else (c == b)).sum()) for b in BUCKETS]
    return 1 - max(cnt) / len(c)


def local_lcn(pos, neg, cp, cn):
    pp = pos.copy(); nn = neg.copy()
    for i in range(len(pos)):
        s = np.r_[pos[i], neg[i]]; c = np.r_[cp[i], cn[i]]; lam = diversity(c)
        if lam < 1e-8: continue
        for b in BUCKETS:
            m = (c >= 2) if b == 2 else (c == b)
            if m.sum() < 2: continue
            s[m] = s[m] - lam * s[m].mean()
        pp[i] = s[0]; nn[i] = s[1:]
    return pp, nn


def refs_from(pos, neg, cp, cn, idx, use_neg_only):
    sc = []; cc = []
    for i in idx:
        s = np.r_[pos[i], neg[i]]; c = np.r_[cp[i], cn[i]]
        if use_neg_only: s = s[1:]; c = c[1:]
        sc.append(s); cc.append(buckets(c))
    sc = np.concatenate(sc); cc = np.concatenate(cc)
    return {b: np.sort(sc[cc == b]) for b in BUCKETS if (cc == b).any()}


def cdf_u(s, c, refs):
    u = np.empty_like(s, dtype=np.float64)
    for b in BUCKETS:
        m = (c >= 2) if b == 2 else (c == b)
        if not m.any(): continue
        arr = refs.get(b)
        x = s[m]
        if arr is None or len(arr) == 0:
            u[m] = x; continue
        lo = np.searchsorted(arr, x, 'left'); hi = np.searchsorted(arr, x, 'right')
        u[m] = (lo + hi) / 2 / len(arr)
    return u


def crossfit_cdf(pos, neg, cp, cn, use_neg_only=True):
    q = neg.shape[0]
    pp = pos.copy(); nn = neg.copy(); fold = np.arange(q) % 5
    for f in range(5):
        cal = np.where(fold != f)[0]; te = np.where(fold == f)[0]
        refs = refs_from(pos, neg, cp, cn, cal, use_neg_only)
        for i in te:
            c = np.r_[cp[i], cn[i]]
            if diversity(c) < 0.2: continue
            s = np.r_[pos[i], neg[i]]
            u = cdf_u(s, buckets(c), refs); pp[i] = u[0]; nn[i] = u[1:]
    return pp, nn


def crossfit_means(pos, neg, cp, cn):
    q, k = neg.shape; pp = pos.copy(); nn = neg.copy(); fold = np.arange(q) % 5
    for f in range(5):
        cal = np.where(fold != f)[0]
        acc = {b: [] for b in BUCKETS}
        for i in cal:
            s = np.r_[pos[i], neg[i]]; c = buckets(np.r_[cp[i], cn[i]])
            for b in BUCKETS:
                m = (c >= 2) if b == 2 else (c == b)
                acc[b].extend(s[m].tolist())
        off = {b: (float(np.mean(v)) if v else 0.0) for b, v in acc.items()}
        for i in np.where(fold == f)[0]:
            s = np.r_[pos[i], neg[i]]; c = buckets(np.r_[cp[i], cn[i]])
            for b in BUCKETS:
                m = (c >= 2) if b == 2 else (c == b)
                s[m] = s[m] - off[b]
            pp[i] = s[0]; nn[i] = s[1:]
    return pp, nn


def asnc(pos, neg, cp, cn, thr=0.0):
    q, k = neg.shape; pp = pos.copy(); nn = neg.copy()
    ph = float((np.r_[cp, cn.ravel()] >= 1).mean()); applied = 0
    if ph < 0.25: return pq(pos, neg), ph, 0.0
    outer = np.arange(q) % 5
    for f in range(5):
        cal = np.where(outer != f)[0]; te = np.where(outer == f)[0]
        inner = np.arange(len(cal)) % 4; gains = []
        for g in range(4):
            itr = cal[np.where(inner != g)[0]]; ite = cal[np.where(inner == g)[0]]
            refs = refs_from(pos, neg, cp, cn, itr, True)
            tp = pos.copy(); tn = neg.copy()
            for i in ite:
                c = np.r_[cp[i], cn[i]]
                if diversity(c) < 0.2: continue
                s = np.r_[pos[i], neg[i]]; u = cdf_u(s, buckets(c), refs); tp[i] = u[0]; tn[i] = u[1:]
            gains.append(pq(tp[ite], tn[ite])['mrr'] - pq(pos[ite], neg[ite])['mrr'])
        if np.mean(gains) > thr:
            refs = refs_from(pos, neg, cp, cn, cal, True)
            for i in te:
                c = np.r_[cp[i], cn[i]]
                if diversity(c) < 0.2: continue
                s = np.r_[pos[i], neg[i]]; u = cdf_u(s, buckets(c), refs); pp[i] = u[0]; nn[i] = u[1:]
            applied += 1
    return pq(pp, nn), ph, applied / 5


def arms_for(ds):
    citation = ds in ('citeseer', 'cora', 'pubmed')
    sub = 'M0_mix' if os.path.isdir(os.path.join(RUNS, ds, 'M0_mix')) else 'M0_mix6'
    out = [('M0', os.path.join(RUNS, ds, sub), [0, 1, 2, 3, 4])]
    if citation:
        for arm, sub, seeds in [('RAW_SET', 'RAW_SET_mix', [0, 1, 2, 3, 4]), ('RESP_SET', 'RESP_SET_mix', [0, 1, 2])]:
            d = os.path.join(RUNS, ds, sub)
            if os.path.isdir(d): out.append((arm, d, seeds))
        for arm in ['ELPH', 'GCN_DOT']:
            d = os.path.join(EXT, ds, arm)
            if os.path.isdir(d): out.append((arm, d, [0, 1, 2]))
    return out


def pool_arrays(z, ds, pool):
    if pool == 'random': return z.get('random_pos'), z.get('random_neg')
    if pool == 'hard': return z.get('hard_pos'), z.get('hard_neg')
    return z.get('mix_%s_pos' % pool), z.get('mix_%s_neg' % pool)


def main():
    out = []
    for ds in DSETS:
        try: a, CN = graph(ds)
        except Exception as e:
            print('ERR graph', ds, e); continue
        vp = np.asarray(a['valid_pos']).reshape(-1, 2); cp = vals(CN, vp)
        for arm, rdir, seeds in arms_for(ds):
            for pool in POOLS:
                if arm != 'M0' and pool not in ('A_10_6_4', 'D_random2hop'): continue
                npth = os.path.join(HERE, 'mix_pool_%s_%s.npz' % (ds, pool)) if pool.startswith(('A_', 'B_', 'C_', 'D_', 'E_')) else os.path.join(HERE, 'hard_pool_%s.npz' % ds)
                if pool != 'random' and not os.path.exists(npth): continue
                rows = []
                for seed in seeds:
                    spth = os.path.join(rdir, 'seed%d' % seed, 'scores.npz')
                    if not os.path.exists(spth): continue
                    z = np.load(spth); pos, neg = pool_arrays(z, ds, pool)
                    if pos is None or neg is None: continue
                    pos = pos.astype(np.float64); neg = neg.astype(np.float64).reshape(len(vp), 20)
                    if pool == 'random': cn = vals(CN, np.asarray(a['valid_neg']).reshape(-1, 2)).reshape(len(vp), 20)
                    elif pool == 'hard': cn = vals(CN, np.load(npth, allow_pickle=True)['negative'].reshape(-1, 2)).reshape(len(vp), 20)
                    else: cn = vals(CN, np.load(npth, allow_pickle=True)['negative'].reshape(-1, 2)).reshape(len(vp), 20)
                    rec = {'seed': seed, 'raw': pq(pos, neg)}
                    pp, nn = local_lcn(pos, neg, cp, cn); rec['lcn'] = pq(pp, nn)
                    pp, nn = crossfit_means(pos, neg, cp, cn); rec['sgc'] = pq(pp, nn)
                    pp, nn = crossfit_cdf(pos, neg, cp, cn, False); rec['snc_all'] = pq(pp, nn)
                    pp, nn = crossfit_cdf(pos, neg, cp, cn, True); rec['snc_neg'] = pq(pp, nn)
                    m, ph, ap = asnc(pos, neg, cp, cn); rec['asnc'] = m; rec['pool_phard'] = ph; rec['applied'] = ap
                    rows.append(rec)
                if not rows: continue
                keys = ['raw', 'lcn', 'sgc', 'snc_all', 'snc_neg', 'asnc']
                agg = {k: float(np.mean([r[k]['mrr'] for r in rows])) for k in keys}
                agg_auc = {k: float(np.mean([r[k]['auc'] for r in rows])) for k in keys}
                wins = {k: int(sum(r[k]['mrr'] > r['raw']['mrr'] + 1e-12 for r in rows)) for k in keys if k != 'raw'}
                rec = dict(dataset=ds, arm=arm, pool=pool, n=len(rows),
                           mrr=agg, auc=agg_auc, wins=wins,
                           applied=float(np.mean([r['applied'] for r in rows])),
                           pool_phard=float(rows[0]['pool_phard']))
                out.append(rec)
                json.dump(out, open(os.path.join(HERE, 'ABLATE_FINAL.json'), 'w'), indent=2)
                print('%-17s %-9s %-12s n=%d ph=%.2f | raw %.4f lcn %.4f sgc %.4f sncall %.4f sncneg %.4f asnc %.4f (app %.2f) wins %s' % (
                    ds, arm, pool, len(rows), rec['pool_phard'], agg['raw'], agg['lcn'], agg['sgc'],
                    agg['snc_all'], agg['snc_neg'], agg['asnc'], rec['applied'], wins), flush=True)
    json.dump(out, open(os.path.join(HERE, 'ABLATE_FINAL.json'), 'w'), indent=2)


if __name__ == '__main__':
    main()
