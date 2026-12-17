"""Read-only saturation / headroom analysis of archived CiteSeer validation scores."""
import json, os, glob
import numpy as np

BASE = r'E:\Z\后续实验结果_20261018'
ARMS = {
    'M0': '40_L3_RESPONSE_GRAPH100_20261021/results/M0',
    'RG': '40_L3_RESPONSE_GRAPH100_20261021/results/RG',
    'RAW_G': '40_L3_RESPONSE_GRAPH100_20261021/results/RAW_G',
    'RESP_SET': '40_L3_RESPONSE_GRAPH100_20261021/results/RESP_SET',
    'RAW_SET': '41_L3_RAW_SET_CONTROL100_20261021/results/RAW_SET',
}

def metrics(pos, neg):
    scores = np.r_[pos, neg.ravel()].astype(np.float64)
    labels = np.r_[np.ones(len(pos)), np.zeros(neg.size)]
    order = np.argsort(scores)
    ranks = np.empty(len(scores), dtype=np.float64)
    ranks[order] = np.arange(1, len(scores) + 1)
    # positive-vs-own-20 ranking
    per_query_rank = 1 + (neg > pos[:, None]).sum(1) + 0.5 * (neg == pos[:, None]).sum(1)
    mrr = float(np.mean(1.0 / per_query_rank))
    # global average precision
    sorted_labels = labels[order][::-1]
    tp = np.cumsum(sorted_labels)
    prec = tp / np.arange(1, len(scores) + 1)
    ap = float((prec * sorted_labels).sum() / labels.sum())
    # auc via rank
    n_pos, n_neg = len(pos), neg.size
    auc = float((ranks[labels == 1].sum() - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg))
    ce = float((np.logaddexp(0, scores) - labels * scores).mean())
    pos_ce = float((np.logaddexp(0, pos) - pos).mean())
    neg_ce = float(np.logaddexp(0, neg).mean())
    hits10 = float((per_query_rank <= 10).mean())
    hits5 = float((per_query_rank <= 5).mean())
    return dict(mrr=mrr, ap=ap, auc=auc, ce=ce, pos_ce=pos_ce, neg_ce=neg_ce,
                hits5=hits5, hits10=hits10, mean_rank=float(per_query_rank.mean()))

def load(arm, seed):
    d = os.path.join(BASE, ARMS[arm], 'seed%d' % seed)
    z = np.load(os.path.join(d, 'validation_epoch100.npz'))
    return z['positive'].astype(np.float64), z['negative'].astype(np.float64)

def main():
    out = {'metrics': {}, 'per_seed': {}, 'diagnostics': {}}
    all_scores = {}
    for arm in ARMS:
        for seed in range(3):
            p = os.path.join(BASE, ARMS[arm], 'seed%d' % seed, 'validation_epoch100.npz')
            if not os.path.exists(p):
                continue
            pos, neg = load(arm, seed)
            m = metrics(pos, neg)
            out['metrics'].setdefault(arm, []).append(m)
            all_scores[(arm, seed)] = (pos, neg)
    for arm, rows in out['metrics'].items():
        out['per_seed'][arm] = rows
        out['diagnostics'][arm] = {k: float(np.mean([r[k] for r in rows])) for k in rows[0]}
        out['diagnostics'][arm]['_sd'] = {k: float(np.std([r[k] for r in rows], ddof=1)) for k in rows[0]}

    # Query-level saturation and headroom, seed 0, all arms.
    pos, neg = all_scores[('M0', 0)]
    margins = pos - neg.max(1)
    ranks = 1 + (neg > pos[:, None]).sum(1) + 0.5 * (neg == pos[:, None]).sum(1)
    n = len(pos)
    out['saturation'] = dict(
        queries=n,
        hits10=float((ranks <= 10).mean()),
        hits5=float((ranks <= 5).mean()),
        hits1=float((ranks <= 1).mean()),
        rank_counts={str(int(r)): int((ranks == r).sum()) for r in sorted(set(ranks.tolist()))},
        margin_quantiles={str(q): float(np.quantile(margins, q)) for q in [0, .01, .05, .1, .25, .5, .75, .9, .99, 1]},
        margin_negative_fraction=float((margins < 0).mean()),
        oracle_mrr=1.0,
        oracle_gain_if_top1=float(1.0 - np.mean(1.0 / ranks)),
        queries_within_0_5=float((margins < 0.5).mean()),
        queries_within_1=float((margins < 1.0).mean()),
        queries_within_2=float((margins < 2.0).mean()),
        queries_within_5=float((margins < 5.0).mean()),
    )
    # Paired query deltas and correlation with host margin.
    for a, b in [('RESP_SET', 'M0'), ('RESP_SET', 'RAW_SET'), ('RAW_SET', 'M0'),
                 ('RESP_SET', 'RAW_G'), ('RESP_SET', 'RG')]:
        if (a, 0) not in all_scores or (b, 0) not in all_scores:
            continue
        pa, na = all_scores[(a, 0)]
        pb, nb = all_scores[(b, 0)]
        ra = 1 + (na > pa[:, None]).sum(1) + 0.5 * (na == pa[:, None]).sum(1)
        rb = 1 + (nb > pb[:, None]).sum(1) + 0.5 * (nb == pb[:, None]).sum(1)
        d = 1.0 / ra - 1.0 / rb
        m = pb - nb.max(1)
        out['diagnostics'].setdefault('paired_seed0', {})['%s-%s' % (a, b)] = dict(
            mean_mrr_delta=float(d.mean()), wins=int((d > 0).sum()), losses=int((d < 0).sum()),
            corr_delta_margin=float(np.corrcoef(d, m)[0, 1]),
            mean_delta_margin_lt0=float(d[m < 0].mean()) if (m < 0).any() else None,
            mean_delta_margin_ge0=float(d[m >= 0].mean()) if (m >= 0).any() else None,
            n_margin_lt0=int((m < 0).sum()),
        )
    # How much of RESP_SET's gain survives if only near-tie queries are allowed to change?
    # Simulate a bounded rerank: use RESP_SET score only if |host margin| < tau, else host.
    # This is an oracle selection of tau (descriptive, not a proposed method).
    p_m0, n_m0 = all_scores[('M0', 0)]
    p_set, n_set = all_scores[('RESP_SET', 0)]
    host_margin = p_m0 - n_m0.max(1)
    bounded = {}
    for tau in [0, .01, .05, .1, .25, .5, 1, 2, 5, 10, 1e9]:
        # per query, keep M0 order unless host margin within tau, then use SET score
        use_set = np.abs(host_margin) <= tau
        p = np.where(use_set, p_set, p_m0)
        n = np.where(use_set[:, None], n_set, n_m0)
        r = 1 + (n > p[:, None]).sum(1) + 0.5 * (n == p[:, None]).sum(1)
        bounded[str(tau)] = dict(mrr=float((1.0 / r).mean()), changed=int(use_set.sum()))
    out['bounded_rerank_seed0'] = bounded
    with open(os.path.join(os.path.dirname(__file__), 'SATURATION_ANALYSIS.json'), 'w') as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2)[:12000])

if __name__ == '__main__':
    main()
