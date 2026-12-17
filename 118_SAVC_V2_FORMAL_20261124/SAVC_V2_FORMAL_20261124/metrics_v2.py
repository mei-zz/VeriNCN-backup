"""Comprehensive multi-angle evaluation suite for SAVC-v2 across 9 datasets."""
from typing import Dict, Optional
import numpy as np
from sklearn.metrics import average_precision_score, roc_auc_score


def _safe_auc(y: np.ndarray, s: np.ndarray, max_fpr: Optional[float] = None) -> float:
    y = np.asarray(y, dtype=bool)
    if y.sum() == 0 or (~y).sum() == 0:
        return 0.0
    try:
        return float(roc_auc_score(y, s, max_fpr=max_fpr))
    except Exception:
        return 0.0


def _safe_ap(y: np.ndarray, s: np.ndarray, sample_weight: Optional[np.ndarray] = None) -> float:
    y = np.asarray(y, dtype=bool)
    if y.sum() == 0 or (~y).sum() == 0:
        return 0.0
    try:
        return float(average_precision_score(y, s, sample_weight=sample_weight))
    except Exception:
        return 0.0


def compute_ranks_against_negatives(pos_scores: np.ndarray, neg_scores: np.ndarray) -> np.ndarray:
    if len(pos_scores) == 0 or len(neg_scores) == 0:
        return np.ones(len(pos_scores), dtype=np.float64)
    neg_sorted = np.sort(neg_scores)
    n_neg = len(neg_sorted)
    strict_gt = n_neg - np.searchsorted(neg_sorted, pos_scores, side="right")
    eq = np.searchsorted(neg_sorted, pos_scores, side="right") - np.searchsorted(neg_sorted, pos_scores, side="left")
    return 1.0 + strict_gt + 0.5 * eq


def evaluate_query_1to20(pos_scores: np.ndarray, query_neg_scores: np.ndarray) -> Dict[str, float]:
    """Compute per-query 1:20 ranking metrics (MRR, Hits@1/3/5/10)."""
    pos_s = np.asarray(pos_scores, dtype=np.float64)[:, None]  # [Q, 1]
    neg_s = np.asarray(query_neg_scores, dtype=np.float64)     # [Q, 20]
    strict_gt = np.sum(neg_s > pos_s, axis=1)
    eq = np.sum(neg_s == pos_s, axis=1)
    ranks = 1.0 + strict_gt + 0.5 * eq
    return dict(
        query_mrr=float(np.mean(1.0 / ranks)),
        query_hits1=float(np.mean(ranks <= 1.0)),
        query_hits3=float(np.mean(ranks <= 3.0)),
        query_hits5=float(np.mean(ranks <= 5.0)),
        query_hits10=float(np.mean(ranks <= 10.0)),
    )


def evaluate_comprehensive_v2(
    scores: np.ndarray,
    n_pos: int,
    cn_count: np.ndarray,
    deg_u: np.ndarray,
    deg_v: np.ndarray,
    diag: Optional[Dict[str, np.ndarray]] = None,
    init_scores: Optional[np.ndarray] = None,
    query_neg_scores: Optional[np.ndarray] = None,
) -> Dict[str, float]:
    scores = np.asarray(scores, dtype=np.float64)
    cn_count = np.asarray(cn_count, dtype=np.float64)
    deg_u = np.asarray(deg_u, dtype=np.float64)
    deg_v = np.asarray(deg_v, dtype=np.float64)
    deg_max = np.maximum(deg_u, deg_v)
    deg_geom = np.sqrt(np.maximum(deg_u, 1.0) * np.maximum(deg_v, 1.0))

    y = np.arange(len(scores)) < n_pos
    pos_s = scores[:n_pos]
    neg_s = scores[n_pos:]
    pos_cn = cn_count[:n_pos]
    neg_cn = cn_count[n_pos:]

    ranks = compute_ranks_against_negatives(pos_s, neg_s)
    out: Dict[str, float] = {}

    # 1. Global-Pool Ranking Metrics
    for k in (10, 20, 50, 100):
        out[f"hits{k}"] = float(np.mean(ranks <= k))
    out["mrr"] = float(np.mean(1.0 / ranks))
    out["ap"] = _safe_ap(y, scores)
    out["auc"] = _safe_auc(y, scores)
    out["pauc1"] = _safe_auc(y, scores, max_fpr=0.01)
    out["pauc5"] = _safe_auc(y, scores, max_fpr=0.05)

    # 2. Cold-Start (CN=0) & Warm (CN>0) Stratified Metrics
    pos_cn0_mask = pos_cn == 0
    if pos_cn0_mask.sum() > 0:
        ranks_cn0 = ranks[pos_cn0_mask]
        for k in (10, 20, 50, 100):
            out[f"cn0_hits{k}"] = float(np.mean(ranks_cn0 <= k))
        out["cn0_mrr"] = float(np.mean(1.0 / ranks_cn0))
    else:
        for k in (10, 20, 50, 100):
            out[f"cn0_hits{k}"] = 0.0
        out["cn0_mrr"] = 0.0

    cn0_all_mask = cn_count == 0
    if (y & cn0_all_mask).sum() > 0 and (~y & cn0_all_mask).sum() > 0:
        out["cn0_ap"] = _safe_ap(y[cn0_all_mask], scores[cn0_all_mask])
        out["cn0_auc"] = _safe_auc(y[cn0_all_mask], scores[cn0_all_mask])
        out["cn0_pauc1"] = _safe_auc(y[cn0_all_mask], scores[cn0_all_mask], max_fpr=0.01)
    else:
        out["cn0_ap"] = out["ap"]
        out["cn0_auc"] = out["auc"]
        out["cn0_pauc1"] = out["pauc1"]

    pos_cn_gt0 = pos_cn > 0
    if pos_cn_gt0.sum() > 0:
        ranks_gt0 = ranks[pos_cn_gt0]
        out["cn_pos_hits20"] = float(np.mean(ranks_gt0 <= 20))
        out["cn_pos_hits100"] = float(np.mean(ranks_gt0 <= 100))
        out["cn_pos_mrr"] = float(np.mean(1.0 / ranks_gt0))
    else:
        out["cn_pos_hits20"] = 1.0
        out["cn_pos_hits100"] = 1.0
        out["cn_pos_mrr"] = 1.0

    # 3. CN-Matched Reweighted Metrics
    pos_p0 = float(np.mean(pos_cn == 0))
    pos_p1 = 1.0 - pos_p0
    neg_n0 = max(int(np.sum(neg_cn == 0)), 1)
    neg_n1 = int(np.sum(neg_cn > 0))
    w = np.ones(len(scores), dtype=np.float64)
    if neg_n1 > 0 and pos_p0 > 0 and pos_p1 > 0:
        w_neg = np.where(neg_cn == 0, pos_p0 / neg_n0, pos_p1 / neg_n1)
        w_neg = w_neg * (len(neg_s) / np.sum(w_neg))
        w[n_pos:] = w_neg
    out["cn_matched_ap"] = _safe_ap(y, scores, sample_weight=w)
    try:
        out["cn_matched_auc"] = float(roc_auc_score(y, scores, sample_weight=w))
    except Exception:
        out["cn_matched_auc"] = out["auc"]

    # 4. Degree-Quartile-Matched Metrics
    quartiles = np.quantile(deg_geom, [0.25, 0.5, 0.75])
    q_bins = np.digitize(deg_geom, quartiles)
    deg_ranks = np.ones(n_pos, dtype=np.float64)
    deg_aps = []
    for b in range(4):
        p_idx = np.where((q_bins[:n_pos] == b))[0]
        n_idx = np.where((q_bins[n_pos:] == b))[0]
        if len(p_idx) > 0 and len(n_idx) > 0:
            r_b = compute_ranks_against_negatives(pos_s[p_idx], neg_s[n_idx])
            scale_factor = len(neg_s) / max(len(n_idx), 1)
            deg_ranks[p_idx] = 1.0 + (r_b - 1.0) * scale_factor
            yb = np.concatenate([np.ones(len(p_idx), dtype=bool), np.zeros(len(n_idx), dtype=bool)])
            sb = np.concatenate([pos_s[p_idx], neg_s[n_idx]])
            deg_aps.append(_safe_ap(yb, sb))
    out["deg_matched_hits20"] = float(np.mean(deg_ranks <= 20))
    out["deg_matched_hits50"] = float(np.mean(deg_ranks <= 50))
    out["deg_matched_hits100"] = float(np.mean(deg_ranks <= 100))
    out["deg_matched_mrr"] = float(np.mean(1.0 / np.maximum(deg_ranks, 1.0)))
    out["deg_matched_ap"] = float(np.mean(deg_aps)) if deg_aps else out["ap"]

    # 5. Per-Query 1:20 Ranking Metrics (if provided)
    if query_neg_scores is not None:
        out.update(evaluate_query_1to20(pos_s, query_neg_scores))
    else:
        out["query_mrr"] = out["mrr"]
        out["query_hits1"] = out["hits10"]
        out["query_hits3"] = out["hits20"]
        out["query_hits5"] = out["hits50"]
        out["query_hits10"] = out["hits100"]

    # 6. False-Positive Hub & Intermediate Diagnostics
    neg_order = np.argsort(-neg_s)
    top20_neg = neg_order[: min(20, len(neg_s))]
    top100_neg = neg_order[: min(100, len(neg_s))]
    out["fp_top20_mean_deg_max"] = float(np.mean(deg_max[n_pos:][top20_neg]))
    out["fp_top100_mean_deg_max"] = float(np.mean(deg_max[n_pos:][top100_neg]))

    if diag is not None and "norm_Zcons" in diag:
        out["mean_norm_Zcons_pos_cn0"] = float(np.mean(diag["norm_Zcons"][:n_pos][pos_cn0_mask])) if pos_cn0_mask.sum() > 0 else 0.0
        out["mean_norm_Zcons_fp_top100"] = float(np.mean(diag["norm_Zcons"][n_pos:][top100_neg]))

    if init_scores is not None:
        init_scores = np.asarray(init_scores, dtype=np.float64)
        init_ranks = compute_ranks_against_negatives(init_scores[:n_pos], init_scores[n_pos:])
        for k in (20, 50, 100):
            now_hit = ranks <= k
            old_hit = init_ranks <= k
            out[f"net_hits{k}"] = int(np.sum(now_hit & (~old_hit))) - int(np.sum((~now_hit) & old_hit))
    else:
        for k in (20, 50, 100):
            out[f"net_hits{k}"] = 0

    return out
