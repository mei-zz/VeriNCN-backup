"""PACE input verification (CPU only, read-only).

Checks, before any stratified evaluation:
  1. lengths / dtypes / order of valid_pos, valid_neg, CORRECT_POOL_* arrays;
  2. CORRECT_POOL_pos_cn / _seen are aligned with valid_pos (recomputed from the
     training graph ptr/ix);
  3. CN distributions of official negatives and hard pool, plus their CN strata;
  4. score files reproduce the stored OGB metrics (proves row ordering of each npz);
  5. finiteness / duplication checks on all score arrays.

Writes verify_inputs.json next to this script. No files outside PACE_20261022 are touched.
"""
import json
import os
import sys
import time

import numpy as np

M = '/home/zhoulihui/DCDLP_MAIN'
C = f'{M}/PAPER_OGBL_COLLAB_20261019/cache'
OUT = f'{M}/PACE_20261022'

ARMS_OFF = {  # official 100k-negative pool
    'M0': f'{M}/L3_RESP_SET_COLLAB100_20261021/results/M0',
    'RESP_SET': f'{M}/L3_RESP_SET_COLLAB100_20261021/results/RESP_SET',
    'RAW_SET': f'{M}/L3_RESP_SET_COLLAB100_20261021/results/RAW_SET',
    'ANCHOR_ONLY': f'{M}/L3_COLLAB_ANCHOR_20261022/results/ANCHOR_ONLY',
}
ARMS_HARD = {  # 280,525 hard-negative pool
    'M0': f'{M}/HARD_EVAL4/L3_HARD_EVAL/results/M0',
    'RESP_SET': f'{M}/HARD_EVAL4/L3_HARD_EVAL/results/RESP_SET',
    'RAW_SET': f'{M}/HARD_EVAL4/L3_HARD_EVAL/results/RAW_SET',
}

rep = {}


def cn_of(u, v, deg, ptr, ix):
    if deg[u] == 0 or deg[v] == 0:
        return 0
    a = ix[ptr[u]:ptr[u + 1]]
    b = ix[ptr[v]:ptr[v + 1]]
    if len(a) > len(b):
        a, b = b, a
    return int(np.isin(a, b, assume_unique=True).sum())


def cn_batch(pairs, deg, ptr, ix):
    return np.fromiter((cn_of(int(u), int(v), deg, ptr, ix) for u, v in pairs),
                       np.int64, len(pairs))


def ranks_from_scores(pos, neg):
    o = np.sort(neg)
    left = np.searchsorted(o, pos, 'left')
    right = np.searchsorted(o, pos, 'right')
    return 1.0 + (len(neg) - right) + 0.5 * (right - left)


def metrics(pos, neg):
    r = ranks_from_scores(pos, neg)
    return dict(hits10=float((r <= 10).mean()), hits50=float((r <= 50).mean()),
                mrr=float((1.0 / r).mean()), auc=float(((len(neg) - r + 1) / len(neg)).mean()))


def main():
    t0 = time.time()
    x = np.load(f'{C}/x.npy', mmap_mode='r')
    n = len(x)
    ptr = np.load(f'{C}/ptr.npy')
    ix = np.load(f'{C}/ix.npy')
    deg = np.diff(ptr)
    train = np.load(f'{C}/train.npy')
    vpos = np.load(f'{C}/valid_pos.npy')
    vneg = np.load(f'{C}/valid_neg.npy')
    pool = np.load(f'{M}/CORRECT_POOL_20261022.npy')
    pos_cn = np.load(f'{M}/CORRECT_POOL_pos_cn.npy')
    seen = np.load(f'{M}/CORRECT_POOL_seen.npy')

    rep['shapes'] = dict(n=int(n), train=list(train.shape), valid_pos=list(vpos.shape),
                         valid_neg=list(vneg.shape), pool=list(pool.shape),
                         pos_cn=list(pos_cn.shape), seen=list(seen.shape),
                         pos_cn_dtype=str(pos_cn.dtype), seen_dtype=str(seen.dtype))
    assert len(pos_cn) == len(vpos) == len(seen) == 60084
    assert len(vneg) == 100000 and len(pool) == 280525
    assert np.all(np.diff(ptr) >= 0) and ptr[-1] == len(ix) and deg.min() >= 1

    # ---- 1. recompute positive CN (valid_pos order) ----
    t = time.time()
    cn_re = cn_batch(vpos, deg, ptr, ix)
    rep['pos_cn_recompute'] = dict(seconds=round(time.time() - t, 1),
                                   exact_match=int((cn_re == pos_cn).sum()),
                                   n=int(len(pos_cn)),
                                   max_abs_diff=int(np.abs(cn_re - pos_cn).max()))
    # ---- 2. recompute seen ----
    train_keys = np.minimum(train[:, 0], train[:, 1]) * n + np.maximum(train[:, 0], train[:, 1])
    train_keys.sort()
    pk = np.minimum(vpos[:, 0], vpos[:, 1]) * n + np.maximum(vpos[:, 0], vpos[:, 1])
    seen_re = np.isin(pk, train_keys)
    rep['seen_recompute'] = dict(exact_match=int((seen_re == seen).sum()), n=int(len(seen)),
                                 seen=int(seen_re.sum()), unseen=int((~seen_re).sum()))

    # ---- 3. CN distributions ----
    strata = {}
    for s_name, sm in (('seen', seen), ('unseen', ~seen)):
        for c_name, cm in (('cn0', cn_re == 0), ('cn1', cn_re == 1), ('cn2p', cn_re >= 2)):
            strata[f'{s_name}|{c_name}'] = int((sm & cm).sum())
    rep['strata_counts'] = strata
    rep['pos_cn_frac'] = {
        s: [round(float((cn_re[sm] == 0).mean()), 5),
            round(float((cn_re[sm] == 1).mean()), 5),
            round(float((cn_re[sm] >= 2).mean()), 5)] for s, sm in (('seen', seen), ('unseen', ~seen))}

    t = time.time()
    vneg_cn = cn_batch(vneg, deg, ptr, ix)
    rep['official_neg_cn'] = dict(
        seconds=round(time.time() - t, 1),
        frac=[round(float((vneg_cn == 0).mean()), 5), round(float((vneg_cn == 1).mean()), 5),
              round(float((vneg_cn >= 2).mean()), 5)],
        counts=[int((vneg_cn == 0).sum()), int((vneg_cn == 1).sum()), int((vneg_cn >= 2).sum())])
    t = time.time()
    pool_cn = cn_batch(pool, deg, ptr, ix)
    rep['hard_pool_cn'] = dict(
        seconds=round(time.time() - t, 1),
        frac=[round(float((pool_cn == 0).mean()), 5), round(float((pool_cn == 1).mean()), 5),
              round(float((pool_cn >= 2).mean()), 5)],
        counts=[int((pool_cn == 0).sum()), int((pool_cn == 1).sum()), int((pool_cn >= 2).sum())])

    # uniqueness / overlap guards
    off_keys = np.minimum(vneg[:, 0], vneg[:, 1]) * n + np.maximum(vneg[:, 0], vneg[:, 1])
    pool_keys = np.minimum(pool[:, 0], pool[:, 1]) * n + np.maximum(pool[:, 0], pool[:, 1])
    pk_keys = pk  # valid positives
    rep['pools'] = dict(
        official_unique=int(len(np.unique(off_keys))),
        hard_unique=int(len(np.unique(pool_keys))),
        official_in_train=int(np.isin(off_keys, train_keys).sum()),
        hard_in_train=int(np.isin(pool_keys, train_keys).sum()),
        hard_in_valid_pos=int(np.isin(pool_keys, pk_keys).sum()),
        official_in_valid_pos=int(np.isin(off_keys, pk_keys).sum()),
        official_overlap_hard=int(np.isin(off_keys, pool_keys).sum()))

    # ---- 4. score-file ordering checks ----
    # 4a. official pool: reproduce result.json epoch-100 metrics from the npz.
    ref = {}
    for arm, root in ARMS_OFF.items():
        for seed in range(3):
            z = np.load(f'{root}/seed{seed}/validation_epoch100.npz')
            p, q = z['positive'], z['negative']
            assert p.shape == (60084,) and q.shape == (100000,), (arm, seed, p.shape, q.shape)
            assert np.isfinite(p).all() and np.isfinite(q).all()
            m = metrics(p, q)
            ref[f'{arm}|seed{seed}'] = {k: round(v, 6) for k, v in m.items()}
    rep['official_metrics_from_npz'] = ref
    # stored result.json values
    stored = {}
    for arm, root in ARMS_OFF.items():
        for seed in range(3):
            rj = json.load(open(f'{root}/seed{seed}/result.json'))
            v = rj['validation']['100']
            stored[f'{arm}|seed{seed}'] = dict(hits10=round(v['hits10'], 6), hits50=round(v['hits50'], 6),
                                               mrr=round(v['global_pool_mrr'], 6), auc=round(v['auc'], 6))
    rep['official_metrics_from_result_json'] = stored
    diffs = {}
    for k in stored:
        diffs[k] = {kk: round(abs(stored[k][kk] - ref[k][kk]), 6) for kk in stored[k]}
    rep['official_metric_abs_diff'] = diffs

    # 4b. hard pool: reproduce hard_eval.json (H@10, H@50, global_pool_mrr, auc)
    hard_ref, hard_stored = {}, {}
    for arm, root in ARMS_HARD.items():
        for seed in range(3):
            z = np.load(f'{root}/seed{seed}/validation_epoch100.npz')
            p, q = z['positive'], z['negative']
            assert p.shape == (60084,) and q.shape == (280525,), (arm, seed, p.shape, q.shape)
            assert np.isfinite(p).all() and np.isfinite(q).all()
            m = metrics(p, q)
            hard_ref[f'{arm}|seed{seed}'] = {k: round(v, 6) for k, v in m.items()}
            rj = json.load(open(f'{root}/seed{seed}/hard_eval.json'))
            mm = rj['metric']
            hard_stored[f'{arm}|seed{seed}'] = dict(hits10=round(mm['hits10'], 6),
                                                    hits50=round(mm['hits50'], 6),
                                                    mrr=round(mm['global_pool_mrr'], 6),
                                                    auc=round(mm['auc'], 6))
    rep['hard_metrics_from_npz'] = hard_ref
    rep['hard_metrics_from_json'] = hard_stored
    rep['hard_metric_abs_diff'] = {k: {kk: round(abs(hard_stored[k][kk] - hard_ref[k][kk]), 6)
                                       for kk in hard_stored[k]} for k in hard_stored}

    # 4c. duplicate scores guard (identical float32 values can create ties)
    z = np.load(f'{ARMS_OFF["M0"]}/seed0/validation_epoch100.npz')
    rep['score_duplicates'] = dict(
        official_neg_unique=int(len(np.unique(z['negative']))),
        official_neg_n=int(len(z['negative'])),
        official_pos_unique=int(len(np.unique(z['positive']))))

    rep['elapsed_seconds'] = round(time.time() - t0, 1)
    with open(f'{OUT}/verify_inputs.json', 'w') as f:
        json.dump(rep, f, indent=2, sort_keys=True)
    print(json.dumps(rep, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
