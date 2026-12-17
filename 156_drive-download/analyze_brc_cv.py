"""Out-of-fold evaluation of Bounded Response Correction (BRC).

Queries are split into 5 folds.  tau is selected on the other folds by MRR and
applied to the held-out fold.  This removes the in-sample tau selection bias.
"""
import json, os
import numpy as np

BASE = r'E:\Z\后续实验结果_20261018'
PATHS = {
    'M0': '40_L3_RESPONSE_GRAPH100_20261021/results/M0/seed%d/validation_epoch100.npz',
    'RESP_SET': '40_L3_RESPONSE_GRAPH100_20261021/results/RESP_SET/seed%d/validation_epoch100.npz',
}
TAUS = [0.05, 0.1, 0.25, 0.5, 1, 1.5, 2, 3, 5, 8, 10, 20]

def metrics(pos, neg):
    ranks = 1 + (neg > pos[:, None]).sum(1) + 0.5 * (neg == pos[:, None]).sum(1)
    scores = np.r_[pos, neg.ravel()].astype(np.float64)
    labels = np.r_[np.ones(len(pos)), np.zeros(neg.size)]
    order = np.argsort(scores)
    sl = labels[order][::-1]
    tp = np.cumsum(sl)
    ap = float((tp / np.arange(1, len(scores) + 1) * sl).sum() / labels.sum())
    srt = np.argsort(scores); rk = np.empty(len(scores)); rk[srt] = np.arange(1, len(scores) + 1)
    auc = float((rk[labels == 1].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * neg.size))
    ce = float((np.logaddexp(0, scores) - labels * scores).mean())
    return dict(mrr=float((1.0 / ranks).mean()), ap=ap, auc=auc, ce=ce,
                hits10=float((ranks <= 10).mean()))

def load(arm, seed):
    z = np.load(os.path.join(BASE, PATHS[arm] % seed))
    return z['positive'].astype(np.float64), z['negative'].astype(np.float64)

def apply_query(host_pos, host_neg, full_pos, full_neg, tau, idx):
    hp = host_pos.copy(); hn = host_neg.copy()
    for i in idx:
        allh = np.r_[host_pos[i], host_neg[i]]
        s = np.sort(allh)[::-1]
        if s[0] - s[1] < tau:
            hp[i] = full_pos[i]; hn[i] = full_neg[i]
    return hp, hn

def apply_pair(host_pos, host_neg, full_pos, full_neg, tau, idx):
    hp = host_pos.copy(); hn = host_neg.copy()
    for i in idx:
        hmax = max(host_pos[i], host_neg[i].max())
        hp[i] = full_pos[i] if (hmax - host_pos[i]) <= tau else host_pos[i]
        hn[i] = np.where((hmax - host_neg[i]) <= tau, full_neg[i], host_neg[i])
    return hp, hn

def cv(mode, mp, mn, sp, sn, folds=5, seed=0):
    rng = np.random.RandomState(20261022 + seed)
    q = len(mp); order = rng.permutation(q)
    fold_ids = np.array_split(order, folds)
    hp = mp.copy(); hn = mn.copy()
    chosen = []
    for f in range(folds):
        test = fold_ids[f]
        train = np.concatenate([fold_ids[g] for g in range(folds) if g != f])
        best = None
        for tau in TAUS:
            if mode == 'query':
                a, b = apply_query(mp, mn, sp, sn, tau, train)
            else:
                a, b = apply_pair(mp, mn, sp, sn, tau, train)
            m = metrics(a[train], b[train])['mrr']
            if best is None or m > best[0]: best = (m, tau)
        tau = best[1]; chosen.append(tau)
        if mode == 'query':
            a, b = apply_query(mp, mn, sp, sn, tau, test)
        else:
            a, b = apply_pair(mp, mn, sp, sn, tau, test)
        hp[test] = a[test]; hn[test] = b[test]
    return metrics(hp, hn), chosen

def main():
    out = {}
    for seed in range(3):
        mp, mn = load('M0', seed); sp, sn = load('RESP_SET', seed)
        out['seed%d' % seed] = dict(
            base=metrics(mp, mn), full=metrics(sp, sn),
            query=cv('query', mp, mn, sp, sn, seed=seed),
            pair=cv('pair', mp, mn, sp, sn, seed=seed))
    summary = {}
    for key in ['base', 'full']:
        summary[key] = {m: float(np.mean([out['seed%d' % s][key][m] for s in range(3)]))
                        for m in out['seed0']['base']}
    for mode in ['query', 'pair']:
        summary[mode] = {}
        for m in out['seed0']['base']:
            summary[mode][m] = float(np.mean([out['seed%d' % s][mode][0][m] for s in range(3)]))
        summary[mode]['delta_mrr'] = summary[mode]['mrr'] - summary['base']['mrr']
        summary[mode]['delta_ce'] = summary[mode]['ce'] - summary['base']['ce']
        summary[mode]['wins_mrr'] = int(sum(out['seed%d' % s][mode][0]['mrr'] >
                                           out['seed%d' % s]['base']['mrr'] for s in range(3)))
        summary[mode]['taus'] = {s: out['seed%d' % s][mode][1] for s in range(3)}
    print(json.dumps({'summary': summary, 'per_seed': out}, indent=2))
    with open(os.path.join(os.path.dirname(__file__), 'BRC_CV.json'), 'w') as f:
        json.dump({'summary': summary, 'per_seed': out}, f, indent=2)

if __name__ == '__main__':
    main()
