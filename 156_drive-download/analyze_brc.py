"""Zero-GPU analysis: bounded response correction (BRC) on archived CiteSeer scores.

BRC keeps the host order unless a candidate is within tau of the best host score
in its query, in which case the RESP_SET correction is allowed to reorder it.
This uses no labels: the gate is the host-score gap to the query maximum.
"""
import json, os
import numpy as np

BASE = r'E:\Z\后续实验结果_20261018'
PATHS = {
    'M0': '40_L3_RESPONSE_GRAPH100_20261021/results/M0/seed%d/validation_epoch100.npz',
    'RESP_SET': '40_L3_RESPONSE_GRAPH100_20261021/results/RESP_SET/seed%d/validation_epoch100.npz',
    'RAW_SET': '41_L3_RAW_SET_CONTROL100_20261021/results/RAW_SET/seed%d/validation_epoch100.npz',
}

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
    p = os.path.join(BASE, PATHS[arm] % seed)
    z = np.load(p)
    return z['positive'].astype(np.float64), z['negative'].astype(np.float64)

def brc_pair(host_pos, host_neg, full_pos, full_neg, tau):
    # per query: allow correction for candidates within tau of the query max host score
    q, k = host_neg.shape
    hp = np.empty_like(host_pos); hn = np.empty_like(host_neg)
    for i in range(q):
        hmax = max(host_pos[i], host_neg[i].max())
        use_pos = (hmax - host_pos[i]) <= tau
        use_neg = (hmax - host_neg[i]) <= tau
        hp[i] = full_pos[i] if use_pos else host_pos[i]
        hn[i] = np.where(use_neg, full_neg[i], host_neg[i])
    return hp, hn

def brc_query(host_pos, host_neg, full_pos, full_neg, tau):
    # per query: if top1-top2 host gap < tau, use full scores for the whole query
    q = len(host_pos); hp = host_pos.copy(); hn = host_neg.copy()
    for i in range(q):
        allh = np.r_[host_pos[i], host_neg[i]]
        s = np.sort(allh)[::-1]
        if s[0] - s[1] < tau:
            hp[i] = full_pos[i]; hn[i] = full_neg[i]
    return hp, hn

def main():
    taus = [0, 0.05, 0.1, 0.25, 0.5, 1, 2, 3, 5, 8, 10, 20, 1e9]
    out = {'pair': {}, 'query': {}, 'full': {}, 'base': {}}
    for seed in range(3):
        mp, mn = load('M0', seed); sp, sn = load('RESP_SET', seed)
        out['base']['seed%d' % seed] = metrics(mp, mn)
        out['full']['seed%d' % seed] = metrics(sp, sn)
        for tau in taus:
            hp, hn = brc_pair(mp, mn, sp, sn, tau)
            out['pair'].setdefault(str(tau), {})['seed%d' % seed] = metrics(hp, hn)
            hq, nq = brc_query(mp, mn, sp, sn, tau)
            out['query'].setdefault(str(tau), {})['seed%d' % seed] = metrics(hq, nq)
    # aggregate means and per-seed deltas vs M0
    summary = {'base': {}, 'full': {}, 'pair': {}, 'query': {}}
    for key in ['base', 'full']:
        summary[key] = {m: float(np.mean([out[key]['seed%d' % s][m] for s in range(3)]))
                        for m in out['base']['seed0']}
    for mode in ['pair', 'query']:
        for tau in taus:
            row = {m: float(np.mean([out[mode][str(tau)]['seed%d' % s][m] for s in range(3)]))
                   for m in out['base']['seed0']}
            row['delta_mrr'] = row['mrr'] - summary['base']['mrr']
            row['delta_ce'] = row['ce'] - summary['base']['ce']
            row['wins_mrr'] = int(sum(out[mode][str(tau)]['seed%d' % s]['mrr'] >
                                      out['base']['seed%d' % s]['mrr'] for s in range(3)))
            summary[mode][str(tau)] = row
    print(json.dumps(summary, indent=2))
    with open(os.path.join(os.path.dirname(__file__), 'BRC_ANALYSIS.json'), 'w') as f:
        json.dump({'summary': summary, 'per_seed': out}, f, indent=2)

if __name__ == '__main__':
    main()
