"""Validation-only metrics for paired, fixed candidate populations.

Scores are uncalibrated logits. Every positive has exactly 20 negatives.
AP, PR area, calibration and threshold metrics describe this sampled 1:20
population, not real-world class prevalence. Recall at precision .90 is an
exploratory PR-curve envelope, NOT a deployable precision guarantee. Never
re-fit the clean threshold on corrupted-graph scores.

Usage: threshold = fit_clean_threshold(clean_positive, clean_negative)
       compute_metrics(pos, neg, fixed_threshold=threshold,
                       clean_reference=(clean_positive, clean_negative))
All outputs are JSON-safe built-in scalars/dictionaries; no score files read.
"""
import numpy as np
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.metrics import precision_recall_curve, roc_curve, auc


def validate_scores(positive, negative):
    p = np.asarray(positive, dtype=np.float64)
    n = np.asarray(negative, dtype=np.float64)
    if p.ndim != 1 or p.size == 0:
        raise ValueError('positive must be nonempty 1D')
    if n.shape != (p.size, 20):
        raise ValueError('negative must have exact shape (N,20)')
    if not np.isfinite(p).all() or not np.isfinite(n).all():
        raise ValueError('scores must be finite')
    return p, n


def midranks(positive, negative):
    """Historical convention: 1 + greater negatives + .5*tied negatives."""
    p, n = validate_scores(positive, negative)
    return 1. + ((n >= p[:, None]).sum(1) +
                 (n > p[:, None]).sum(1)) / 2.


def fit_clean_threshold(positive, negative, max_fpr=0.01):
    """Conservative empirical clean-negative FPR; prediction is score > t.

    At most floor(max_fpr * number_negatives) clean negatives exceed t.
    Ties at the boundary are all rejected. Positive scores are not used to
    choose t. The returned threshold must be reused unchanged after corruption.
    """
    _, n = validate_scores(positive, negative)
    if not 0 <= max_fpr < 1:
        raise ValueError('max_fpr must be in [0,1)')
    a = n.ravel()
    allowed = int(np.floor(float(max_fpr) * a.size))
    t = float(np.partition(a, a.size - allowed - 1)[a.size - allowed - 1])
    return dict(threshold=t, decision='score > threshold',
                max_fpr=float(max_fpr), clean_negative_count=int(a.size),
                clean_empirical_fpr=float(np.mean(a > t)),
                provenance='clean negatives only; fixed across corruption rates')


def precision_at_k_expected_ties(scores, labels, k):
    """Expected P@K under uniformly random ordering within boundary ties."""
    scores = np.asarray(scores, dtype=np.float64)
    labels = np.asarray(labels, dtype=np.float64)
    if scores.ndim != 1 or labels.shape != scores.shape or not 1 <= k <= len(scores):
        raise ValueError('P@K expects matching 1D arrays and valid K')
    boundary = np.partition(scores, scores.size - k)[scores.size - k]
    above = scores > boundary
    tied = scores == boundary
    slots = k - int(above.sum())
    return float((labels[above].sum() + slots * labels[tied].mean()) / k)


def _sigmoid(logits):
    # Stable for arbitrary finite logits, including +/-1000.
    z = np.exp(-np.abs(logits))
    return np.where(logits >= 0, 1. / (1. + z), z / (1. + z))


def compute_metrics(positive, negative, fixed_threshold=None,
                    clean_reference=None):
    """Return historical six metrics plus ranking/reliability diagnostics.

    If fixed_threshold is omitted, clean_reference is required and its negative
    scores alone determine the threshold. If both are supplied, the reference
    is used only for paired rank/score-change diagnostics. Reference ordering
    must be the same candidate ordering (the caller must verify key hashes).
    """
    p, n = validate_scores(positive, negative)
    if clean_reference is not None:
        cp, cn = validate_scores(*clean_reference)
        if cp.shape != p.shape:
            raise ValueError('clean and corrupted candidate counts differ')
    elif fixed_threshold is None:
        raise ValueError('supply fixed_threshold or a clean_reference')
    if fixed_threshold is None:
        fixed_threshold = fit_clean_threshold(cp, cn)
    threshold_info = (dict(fixed_threshold) if isinstance(fixed_threshold, dict)
                      else dict(threshold=float(fixed_threshold),
                                decision='score > threshold',
                                provenance='caller-supplied frozen clean threshold'))
    threshold = float(threshold_info['threshold'])
    if not np.isfinite(threshold):
        raise ValueError('fixed threshold must be finite')
    score = np.concatenate([p, n.ravel()])
    label = np.concatenate([np.ones(p.size), np.zeros(n.size)])
    rank = midranks(p, n)
    probability = _sigmoid(score)
    precision, recall, _ = precision_recall_curve(label, score)
    roc_fpr, roc_tpr, _ = roc_curve(label, score, drop_intermediate=False)
    # Match stage46/48 exactly: trapezoidal ROC integral, including the
    # linearly interpolated endpoint at .01, normalized by .01.
    alpha = .01
    j = np.searchsorted(roc_fpr, alpha, side='right')
    roc_x = np.r_[roc_fpr[:j], alpha]
    roc_y = np.r_[roc_tpr[:j], np.interp(alpha, roc_fpr, roc_tpr)]
    mean_tpr = float(np.trapz(roc_y, roc_x) / alpha)
    feasible = recall[precision >= .90]
    # Last PR point (recall=0, precision=1) means no feasible nonzero recall=0.
    recall90 = float(feasible.max()) if feasible.size else 0.
    ece = 0.
    # Include probability 1 in final bin; exactly .0 belongs to first bin.
    bins = np.minimum((probability * 15).astype(np.int64), 14)
    for b in range(15):
        mask = bins == b
        if mask.any():
            ece += float(mask.mean() * abs(probability[mask].mean() - label[mask].mean()))
    tpr = float(np.mean(p > threshold))
    fpr = float(np.mean(n > threshold))
    out = dict(
        mrr=float((1. / rank).mean()),
        hits1=float(np.mean(rank <= 1)), hits10=float(np.mean(rank <= 10)),
        hits20=float(np.mean(rank <= 20)), meanrank=float(rank.mean()),
        ce=float((np.logaddexp(0, score) - label * score).mean()),
        auc=float(roc_auc_score(label, score)),
        ap=float(average_precision_score(label, score)),
        pr_auc_trapezoid=float(auc(recall, precision)),
        recall_at_precision90_exploratory=recall90,
        recall_at_fpr001_exploratory=float(np.max(roc_tpr[roc_fpr <= .01])),
        recall_at_fpr005_exploratory=float(np.max(roc_tpr[roc_fpr <= .05])),
        mean_tpr_fpr_le_001=mean_tpr,
        precision_at_k_positive_count=precision_at_k_expected_ties(score, label, p.size),
        precision_at_k=int(p.size),
        fixed_clean_threshold_recall=tpr, fixed_clean_threshold_fpr=fpr,
        fixed_clean_threshold_balanced_accuracy=float((tpr + 1. - fpr) / 2.),
        brier=float(np.mean((probability - label) ** 2)), ece15=float(ece),
        threshold=threshold_info,
        population=dict(positives=int(p.size), negatives=int(n.size),
                        negatives_per_query=20, sampled_prevalence=float(1. / 21)),
        semantics=dict(
            score='uncalibrated logit; Brier/ECE apply sigmoid, no posthoc calibration',
            ap='average precision, distinct from trapezoidal PR area',
            rank='historical midrank; Hits uses midrank cutoff, not expected tied Hits',
            precision_at_k='K=N positives; expected uniform boundary-tie ordering',
            recall_at_precision90='exploratory same-population PR envelope, not threshold transfer',
            recall_at_fpr001='exploratory ROC envelope at FPR <= .01; threshold not frozen',
            recall_at_fpr005='exploratory ROC envelope at FPR <= .05; threshold not frozen',
            mean_tpr_fpr_le_001='ROC trapezoidal integral from 0 to .01, divided by .01; stage46/48 convention',
            calibration='sampled 1:20 population only; 15 equal probability-width bins',
            query_flip='paired midrank changes, not necessarily pairwise order changes'))
    if clean_reference is not None:
        cr = midranks(cp, cn)
        out.update(query_rank_flip_fraction=float(np.mean(rank != cr)),
                   query_rank_improved_fraction=float(np.mean(rank < cr)),
                   query_rank_worsened_fraction=float(np.mean(rank > cr)),
                   query_top1_flip_fraction=float(np.mean((rank <= 1) != (cr <= 1))),
                   query_positive_score_mae=float(np.mean(np.abs(p - cp))),
                   query_midrank_mae=float(np.mean(np.abs(rank - cr))))
    return out


# Descriptive alias for callers using the conventional metrics(...) spelling.
metrics = compute_metrics
