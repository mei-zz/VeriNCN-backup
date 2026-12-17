"""Per-query paired bootstrap for CiteSeer fixed-100 arms (epoch 100)."""
import numpy as np, json, os

BASE40 = r"E:/Z/后续实验结果_20261018/40_L3_RESPONSE_GRAPH100_20261021/results"
BASE41 = r"E:/Z/后续实验结果_20261018/41_L3_RAW_SET_CONTROL100_20261021/results"
ARMS = {
    'M0': (BASE40, 'M0'),
    'RG': (BASE40, 'RG'),
    'RESP_SET': (BASE40, 'RESP_SET'),
    'RAW_G': (BASE40, 'RAW_G'),
    'RAW_SET': (BASE41, 'RAW_SET'),
}
SEEDS = [0, 1, 2]


def load(arm, seed):
    base, name = ARMS[arm]
    z = np.load(os.path.join(base, name, 'seed%d' % seed, 'validation_epoch100.npz'))
    return z['positive'], z['negative']


def per_query(pos, neg):
    """pos (Q,), neg (Q,N). Returns per-query mrr, auc, ap, ce components."""
    pos = pos.reshape(-1, 1)
    worse = (neg >= pos).sum(1)
    equal = (neg == pos).sum(1)
    better = (neg > pos).sum(1)
    rank = 1 + (worse + better) / 2.0
    mrr = 1.0 / rank
    auc = (neg < pos).mean(1) + 0.5 * equal / neg.shape[1]
    # AP per query: precision at the positive rank among all 1+N items
    ap = 1.0 / rank
    return mrr, auc, ap, rank


def metric_dict(pos, neg):
    mrr, auc, ap, rank = per_query(pos, neg)
    return dict(mrr=float(mrr.mean()), auc=float(auc.mean()), ap=float(ap.mean()),
                hits10=float((rank <= 10).mean()))


def paired(arm_a, arm_b, metric, n_boot=20000, seed=20261022):
    rng = np.random.default_rng(seed)
    deltas = []
    for s in SEEDS:
        pa, na = load(arm_a, s)
        pb, nb = load(arm_b, s)
        ma = dict(zip(['mrr', 'auc', 'ap', 'hits10'], [None] * 4))
        if metric == 'auc':
            va = per_query(pa, na)[1]; vb = per_query(pb, nb)[1]
        elif metric == 'mrr':
            va = per_query(pa, na)[0]; vb = per_query(pb, nb)[0]
        elif metric == 'ap':
            va = per_query(pa, na)[2]; vb = per_query(pb, nb)[2]
        else:
            va = (per_query(pa, na)[3] <= 10).astype(float); vb = (per_query(pb, nb)[3] <= 10).astype(float)
        deltas.append(va - vb)
    D = np.vstack(deltas)  # seeds x queries
    boot = np.empty(n_boot)
    Q = D.shape[1]
    for i in range(n_boot):
        idx = rng.integers(0, Q, Q)
        boot[i] = D[:, idx].mean()
    lo, hi = np.percentile(boot, [2.5, 97.5])
    per_seed = [float(d.mean()) for d in D]
    return dict(mean=float(D.mean()), ci=[float(lo), float(hi)], per_seed=per_seed,
                p_sign=float(min((boot <= 0).mean(), (boot >= 0).mean()) * 2))


if __name__ == '__main__':
    print('ARM MEANS (epoch100, per-query mean)')
    for a in ARMS:
        ms = [metric_dict(*load(a, s)) for s in SEEDS]
        print(a.ljust(10), {k: round(float(np.mean([m[k] for m in ms])), 6) for k in ms[0]})
    print('\nPAIRED BOOTSTRAP (query-level, seeds stacked; 20k resamples)')
    for a, b in [('RESP_SET', 'RAW_SET'), ('RESP_SET', 'M0'), ('RESP_SET', 'RG'), ('RAW_SET', 'M0')]:
        for m in ['mrr', 'auc', 'ap', 'hits10']:
            r = paired(a, b, m)
            print(f"{a}-{b} {m}: mean={r['mean']:+.6f} CI=[{r['ci'][0]:+.6f},{r['ci'][1]:+.6f}] "
                  f"per-seed={[round(x,6) for x in r['per_seed']]} p2={r['p_sign']:.4f}")
