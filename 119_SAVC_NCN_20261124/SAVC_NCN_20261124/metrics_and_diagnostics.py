"""Comprehensive diversified link prediction metrics & intermediate structural diagnostics."""
from typing import Dict, Any, Optional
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
    """Compute optimistic/midpoint rank of each positive against a pool of negatives."""
    if len(pos_scores) == 0 or len(neg_scores) == 0:
        return np.ones(len(pos_scores), dtype=np.float64)
    neg_sorted = np.sort(neg_scores)
    n_neg = len(neg_sorted)
    # Number of negatives strictly greater than pos_score
    strict_gt = n_neg - np.searchsorted(neg_sorted, pos_scores, side="right")
    # Number of negatives equal to pos_score
    eq = np.searchsorted(neg_sorted, pos_scores, side="right") - np.searchsorted(neg_sorted, pos_scores, side="left")
    return 1.0 + strict_gt + 0.5 * eq


def evaluate_comprehensive(
    scores: np.ndarray,
    n_pos: int,
    cn_count: np.ndarray,
    deg_u: np.ndarray,
    deg_v: np.ndarray,
    diag: Optional[Dict[str, np.ndarray]] = None,
    init_scores: Optional[np.ndarray] = None,
) -> Dict[str, float]:
    """Compute multi-angle evaluation metrics:
    1. Standard pooled ranking (Hits@10/20/50/100, MRR, AP, AUC, pAUC@1%, pAUC@5%)
    2. Cold-Start (CN=0) & Warm (CN>0) stratified metrics
    3. CN-Matched & Degree-Quartile-Matched de-confounded metrics
    4. False-Positive Hub suppression & paired per-edge gain/loss diagnostics
    """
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

    # 1. Standard pooled metrics
    for k in (10, 20, 50, 100):
        out[f"hits{k}"] = float(np.mean(ranks <= k))
    out["mrr"] = float(np.mean(1.0 / ranks))
    out["ap"] = _safe_ap(y, scores)
    out["auc"] = _safe_auc(y, scores)
    out["pauc1"] = _safe_auc(y, scores, max_fpr=0.01)
    out["pauc5"] = _safe_auc(y, scores, max_fpr=0.05)

    # 2. Cold-start (CN=0) & Warm (CN>0) stratified metrics
    pos_cn0_mask = pos_cn == 0
    neg_cn0_mask = neg_cn == 0
    if pos_cn0_mask.sum() > 0:
        ranks_cn0 = ranks[pos_cn0_mask]
        for k in (10, 20, 50, 100):
            out[f"cn0_hits{k}"] = float(np.mean(ranks_cn0 <= k))
        out["cn0_mrr"] = float(np.mean(1.0 / ranks_cn0))
        out["pos_cn0_mean_rank"] = float(np.mean(ranks_cn0))
        out["pos_cn0_median_rank"] = float(np.median(ranks_cn0))
    else:
        for k in (10, 20, 50, 100):
            out[f"cn0_hits{k}"] = 0.0
        out["cn0_mrr"] = 0.0
        out["pos_cn0_mean_rank"] = 0.0
        out["pos_cn0_median_rank"] = 0.0

    # Within CN=0 pool (cold positives vs cold negatives)
    cn0_all_mask = cn_count == 0
    if (y & cn0_all_mask).sum() > 0 and (~y & cn0_all_mask).sum() > 0:
        y_cn0 = y[cn0_all_mask]
        s_cn0 = scores[cn0_all_mask]
        out["cn0_ap"] = _safe_ap(y_cn0, s_cn0)
        out["cn0_auc"] = _safe_auc(y_cn0, s_cn0)
        out["cn0_pauc1"] = _safe_auc(y_cn0, s_cn0, max_fpr=0.01)
    else:
        out["cn0_ap"] = 0.0
        out["cn0_auc"] = 0.0
        out["cn0_pauc1"] = 0.0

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

    # 3. CN-Matched reweighted metrics (Stage 0 D6 protocol: reweight negatives to match positive CN strata)
    pos_p0 = float(np.mean(pos_cn == 0))
    pos_p1 = 1.0 - pos_p0
    neg_n0 = max(int(np.sum(neg_cn == 0)), 1)
    neg_n1 = int(np.sum(neg_cn > 0))
    w = np.ones(len(scores), dtype=np.float64)
    if neg_n1 > 0:
        w_neg = np.where(neg_cn == 0, pos_p0 / neg_n0, pos_p1 / neg_n1)
        w_neg = w_neg * (len(neg_s) / np.sum(w_neg))
        w[n_pos:] = w_neg
    out["cn_matched_ap"] = _safe_ap(y, scores, sample_weight=w)
    try:
        out["cn_matched_auc"] = float(roc_auc_score(y, scores, sample_weight=w))
    except Exception:
        out["cn_matched_auc"] = out["auc"]

    # 4. Degree-Quartile-Matched evaluation (positives ranked against negatives in the same degree quartile)
    quartiles = np.quantile(deg_geom, [0.25, 0.5, 0.75])
    q_bins = np.digitize(deg_geom, quartiles)
    deg_ranks = np.ones(n_pos, dtype=np.float64)
    deg_aps = []
    for b in range(4):
        p_idx = np.where((q_bins[:n_pos] == b))[0]
        n_idx = np.where((q_bins[n_pos:] == b))[0]
        if len(p_idx) > 0 and len(n_idx) > 0:
            r_b = compute_ranks_against_negatives(pos_s[p_idx], neg_s[n_idx])
            # Scale threshold proportionally to sub-pool size so Hits@K is comparable
            scale_factor = len(neg_s) / max(len(n_idx), 1)
            deg_ranks[p_idx] = 1.0 + (r_b - 1.0) * scale_factor
            yb = np.concatenate([np.ones(len(p_idx), dtype=bool), np.zeros(len(n_idx), dtype=bool)])
            sb = np.concatenate([pos_s[p_idx], neg_s[n_idx]])
            deg_aps.append(_safe_ap(yb, sb))
    out["deg_matched_hits20"] = float(np.mean(deg_ranks <= 20))
    out["deg_matched_hits100"] = float(np.mean(deg_ranks <= 100))
    out["deg_matched_mrr"] = float(np.mean(1.0 / np.maximum(deg_ranks, 1.0)))
    out["deg_matched_ap"] = float(np.mean(deg_aps)) if deg_aps else out["ap"]

    # 5. False-Positive Hub Diagnostics (top-20 and top-100 highest-scoring negatives)
    neg_order = np.argsort(-neg_s)
    top20_neg = neg_order[: min(20, len(neg_s))]
    top100_neg = neg_order[: min(100, len(neg_s))]
    out["fp_top20_cn0_ratio"] = float(np.mean(neg_cn[top20_neg] == 0))
    out["fp_top100_cn0_ratio"] = float(np.mean(neg_cn[top100_neg] == 0))
    out["fp_top20_mean_deg_max"] = float(np.mean(deg_max[n_pos:][top20_neg]))
    out["fp_top100_mean_deg_max"] = float(np.mean(deg_max[n_pos:][top100_neg]))

    if diag is not None and "mass_L" in diag and "mass_R" in diag:
        m_tot = np.asarray(diag["mass_L"], dtype=np.float64) + np.asarray(diag["mass_R"], dtype=np.float64)
        m_asym = np.abs(np.asarray(diag["mass_L"], dtype=np.float64) - np.asarray(diag["mass_R"], dtype=np.float64)) / (m_tot + 1e-6)
        out["fp_top100_mean_virtual_mass"] = float(np.mean(m_tot[n_pos:][top100_neg]))
        out["fp_top100_mean_mass_asymmetry"] = float(np.mean(m_asym[n_pos:][top100_neg]))
        out["pos_cn0_mean_virtual_mass"] = float(np.mean(m_tot[:n_pos][pos_cn0_mask])) if pos_cn0_mask.sum() > 0 else 0.0
        if "norm_Zcons" in diag and "norm_Zasym" in diag:
            out["mean_norm_Zcons_pos"] = float(np.mean(diag["norm_Zcons"][:n_pos]))
            out["mean_norm_Zcons_neg"] = float(np.mean(diag["norm_Zcons"][n_pos:]))
            out["mean_norm_Zasym_pos"] = float(np.mean(diag["norm_Zasym"][:n_pos]))
            out["mean_norm_Zasym_neg"] = float(np.mean(diag["norm_Zasym"][n_pos:]))

    # 6. Paired edge-level gain/loss vs step-0 initial host score
    if init_scores is not None:
        init_scores = np.asarray(init_scores, dtype=np.float64)
        init_ranks = compute_ranks_against_negatives(init_scores[:n_pos], init_scores[n_pos:])
        for k in (20, 50, 100):
            now_hit = ranks <= k
            old_hit = init_ranks <= k
            gained = int(np.sum(now_hit & (~old_hit)))
            lost = int(np.sum((~now_hit) & old_hit))
            out[f"gained_hits{k}"] = gained
            out[f"lost_hits{k}"] = lost
            out[f"net_hits{k}"] = gained - lost

    return out
