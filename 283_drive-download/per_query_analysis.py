#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""No-rerun query-level analysis of frozen formal-test link-prediction scores.

Inputs (read-only; nothing outside paper_analysis/ is written):
  04_正式实验全量数据/逐次运行与模型评分/test/<dataset>/seed_<s>/<ARM>/scores.npz
      arrays: positive (Q,), negative (Q, 20)
  04_正式实验全量数据/全部1140条逐种子指标.csv            (510 test rows)
  04_正式实验全量数据/18项预声明配对对照统计.csv          (published contrasts)

Analyses:
  1. D_CONTEXT (full) minus B3 (DSR) and minus D_COS, query level, seeds 0-9.
     rank = 1 + 0.5*(#neg > pos + #neg >= pos);  MRR_query = 1/rank.
  2. B2 (fixed R/G/P fusion) minus B3 (DSR) from the 510 per-seed test rows
     (exploratory; not in the predeclared 18-test family).

Statistics are descriptive: 10,000-resample bootstrap over the Q unique queries
(all ten seed rows retained per query), per-seed percentages, consistency counts,
and an exact two-sided binomial sign summary. Seeds are optimizer repeats on a
fixed graph/split; queries share their 20 negatives. No graph-level inference.

Run:  python per_query_analysis.py
"""
import csv
import itertools
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FOLLOWUP = os.path.dirname(HERE)                       # 10_后续实验_20261017
ARCHIVE = os.path.dirname(FOLLOWUP)                    # 论文与实验完整总结_20261017
DATA = os.path.join(ARCHIVE, "04_正式实验全量数据")
TEST_DIR = os.path.join(DATA, "逐次运行与模型评分", "test")
PER_SEED_CSV = os.path.join(DATA, "全部1140条逐种子指标.csv")
PREDECLARED_CSV = os.path.join(DATA, "18项预声明配对对照统计.csv")
OUT_DIR = HERE

DATASETS = ["cora", "pubmed", "citeseer"]
SEEDS = list(range(10))
FULL, DSR, COS, FIXED = "D_CONTEXT", "B3", "D_COS", "B2"
CONTROLS = [(FULL, DSR), (FULL, COS)]
N_BOOT = 10000
RNG_SEED = 20261017
EPS = 1e-12


# ----------------------------------------------------------------------------- helpers
def scores_path(dataset, seed, arm):
    return os.path.join(TEST_DIR, dataset, "seed_%d" % seed, arm, "scores.npz")


def load_scores(dataset, seed, arm):
    path = scores_path(dataset, seed, arm)
    if not os.path.exists(path):
        raise IOError("missing score file: %s" % path)
    with np.load(path) as z:
        keys = set(z.files)
        if not {"positive", "negative"}.issubset(keys):
            raise ValueError("unexpected npz keys in %s: %s" % (path, sorted(keys)))
        pos = np.asarray(z["positive"], dtype=np.float64).ravel()
        neg = np.asarray(z["negative"], dtype=np.float64)
    if neg.ndim != 2 or neg.shape[1] != 20 or pos.shape[0] != neg.shape[0]:
        raise ValueError("unexpected shapes in %s: %s %s" % (path, pos.shape, neg.shape))
    if not (np.isfinite(pos).all() and np.isfinite(neg).all()):
        raise ValueError("non-finite scores in %s" % path)
    return pos, neg


def ranks_midpoint(pos, neg):
    """Paper's midpoint tie rule; exact float ties are counted as half ranks."""
    greater = (neg > pos[:, None]).sum(axis=1)
    greater_equal = (neg >= pos[:, None]).sum(axis=1)
    rank = 1.0 + 0.5 * (greater + greater_equal)
    if rank.min() < 1.0 or rank.max() > 21.0:
        raise ValueError("rank outside [1, 21]")
    return rank


def reciprocal_ranks(dataset, seed, arm):
    pos, neg = load_scores(dataset, seed, arm)
    return 1.0 / ranks_midpoint(pos, neg)


def bootstrap_mean_ci(values, seed_key):
    """Percentile 95% CI from N_BOOT resamples of the given independent units."""
    rng = np.random.default_rng(seed_key)
    values = np.asarray(values, dtype=np.float64)
    n = values.size
    out = np.empty(N_BOOT, dtype=np.float64)
    chunk = 1000
    for start in range(0, N_BOOT, chunk):
        stop = min(start + chunk, N_BOOT)
        idx = rng.integers(0, n, size=(stop - start, n))
        out[start:stop] = values[idx].mean(axis=1)
    return float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))


def exact_binomial_two_sided(k, n):
    """Exact two-sided binomial test, p=0.5, scipy binomtest-style definition."""
    if n == 0:
        return float("nan")
    log_fact = [math.lgamma(i + 1.0) for i in range(n + 1)]
    log_two = math.log(2.0)

    def log_pmf(j):
        return log_fact[n] - log_fact[j] - log_fact[n - j] - n * log_two

    observed = log_pmf(k)
    total = 0.0
    for j in range(n + 1):
        if log_pmf(j) <= observed + 1e-9:
            total += math.exp(log_pmf(j))
    return min(1.0, total)


def exact_signflip_p(diffs):
    """Exact two-sided paired sign-flip test over all 2^k sign assignments."""
    diffs = np.asarray(diffs, dtype=np.float64)
    signs = np.array(list(itertools.product([1.0, -1.0], repeat=diffs.size)))
    null = (signs * diffs).mean(axis=1)
    observed = diffs.mean()
    return float(np.mean(np.abs(null) >= abs(observed) - EPS))


def holm(pvalues):
    order = np.argsort(pvalues)
    m = len(pvalues)
    adjusted = np.empty(m, dtype=np.float64)
    running = 0.0
    for rank, idx in enumerate(order):
        value = (m - rank) * pvalues[idx]
        running = max(running, value)
        adjusted[idx] = min(1.0, running)
    return adjusted


def load_test_rows():
    with open(PER_SEED_CSV, encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["split"] == "test"]
    table = {}
    for row in rows:
        table[(row["dataset"], int(row["seed"]), row["arm"])] = float(row["mrr"])
    return rows, table


def load_predeclared():
    table = {}
    with open(PREDECLARED_CSV, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            table[(row["dataset"], row["candidate"], row["control"])] = float(
                row["mean_delta_mrr"])
    return table


def fmt(value, digits=6):
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return ""
    return ("%." + str(digits) + "f") % value


# ----------------------------------------------------------------------------- integrity
def check_integrity():
    print("== 1. Provenance and integrity ==")
    print("archive root : %s" % ARCHIVE)
    print("test scores  : %s" % TEST_DIR)
    print("per-seed csv : %s" % PER_SEED_CSV)
    print("predeclared  : %s" % PREDECLARED_CSV)
    print("python %s / numpy %s" % (sys.version.split()[0], np.__version__))
    rows, table = load_test_rows()
    print("test rows in CSV: %d (expected 510)" % len(rows))

    missing = []
    shapes = {}
    ties = 0
    for dataset in DATASETS:
        for seed in SEEDS:
            for arm in (FULL, DSR, COS, FIXED):
                path = scores_path(dataset, seed, arm)
                if not os.path.exists(path):
                    missing.append(path)
    print("required score files missing: %d" % len(missing))
    for path in missing:
        print("  MISSING %s" % path)
    if missing:
        raise SystemExit("cannot continue without all required score files")

    for dataset in DATASETS:
        q = None
        for seed in SEEDS:
            pos, neg = load_scores(dataset, seed, FULL)
            q = pos.size if q is None else q
            for arm in (FULL, DSR, COS, FIXED):
                pos, neg = load_scores(dataset, seed, arm)
                shapes.setdefault(dataset, set()).add((pos.size, neg.shape[1]))
                ties += int((neg == pos[:, None]).sum())
        print("%-9s Q=%4d  query-seed cells=%d  shapes=%s"
              % (dataset, q, q * len(SEEDS), sorted(shapes[dataset])))
    print("exact float32 score ties between a positive and its negatives: %d" % ties)

    # Candidate arrays are byte-hashed by the frozen scorer; one hash per dataset
    # across all 17 arms x 10 seeds establishes row-wise query alignment.
    for dataset in DATASETS:
        positive_hashes, negative_hashes = set(), set()
        for seed in SEEDS:
            seed_dir = os.path.join(TEST_DIR, dataset, "seed_%d" % seed)
            for arm in sorted(os.listdir(seed_dir)):
                with open(os.path.join(seed_dir, arm, "result.json"), encoding="utf-8") as f:
                    meta = json.load(f)
                positive_hashes.add(meta["test_positive_hash"])
                negative_hashes.add(meta["test_negative_hash"])
        print("%-9s unique positive-candidate hashes=%d, negative-candidate hashes=%d"
              % (dataset, len(positive_hashes), len(negative_hashes)))

    # Recompute every one of the 510 test MRRs from the npz arrays.
    max_dev = 0.0
    for row in rows:
        dataset, seed, arm = row["dataset"], int(row["seed"]), row["arm"]
        recomputed = float(reciprocal_ranks(dataset, seed, arm).mean())
        max_dev = max(max_dev, abs(recomputed - float(row["mrr"])))
    print("max |npz-recomputed MRR - CSV MRR| over all 510 test rows: %.3g" % max_dev)
    return table


# ----------------------------------------------------------------------------- analysis 1
def per_query_analysis(published):
    print("\n== 2. Query-level full minus control ==")
    rows_out = []
    md_rows = []
    for dataset in DATASETS:
        for candidate, control in CONTROLS:
            diff = np.stack([
                reciprocal_ranks(dataset, seed, candidate)
                - reciprocal_ranks(dataset, seed, control)
                for seed in SEEDS
            ])                                   # shape (10, Q)
            q_mean = diff.mean(axis=0)           # per-query mean over seeds
            pooled = diff.ravel()
            n_queries = diff.shape[1]

            mean_diff = float(pooled.mean())
            ci_low, ci_high = bootstrap_mean_ci(
                q_mean, [RNG_SEED, DATASETS.index(dataset), len(control)])
            n_improved = int((pooled > 0).sum())
            n_tied = int((pooled == 0).sum())
            n_worsened = int((pooled < 0).sum())
            pct_improved = 100.0 * n_improved / pooled.size
            pct_tied = 100.0 * n_tied / pooled.size
            pct_worsened = 100.0 * n_worsened / pooled.size
            gain_improved = float(diff[diff > 0].mean()) if n_improved else 0.0
            loss_worsened = float(diff[diff < 0].mean()) if n_worsened else 0.0
            net = float(diff.sum())
            share_improvers = float(diff[diff > 0].sum() / net) if net != 0 else float("nan")

            seed_means = diff.mean(axis=1)
            seed_improved = (diff > 0).mean(axis=1) * 100.0
            seeds_positive = int((seed_means > 0).sum())
            improved_all = int((diff > 0).all(axis=0).sum())
            worsened_all = int((diff < 0).all(axis=0).sum())

            sign_pos = int((q_mean > 0).sum())
            sign_neg = int((q_mean < 0).sum())
            sign_ties = int((q_mean == 0).sum())
            binom_p = exact_binomial_two_sided(sign_pos, sign_pos + sign_neg)

            published_delta = published.get((dataset, candidate, control))
            delta_check = (abs(mean_diff - published_delta)
                           if published_delta is not None else float("nan"))

            print("%s %s-%s: mean %+.6f  CI [%+.6f, %+.6f]  I/T/W %.1f/%.1f/%.1f%%"
                  % (dataset, candidate, control, mean_diff, ci_low, ci_high,
                     pct_improved, pct_tied, pct_worsened))
            print("   seeds with positive mean %d/10 (seed mean range %+.6f..%+.6f;"
                  " seed improved%% range %.1f..%.1f)"
                  % (seeds_positive, seed_means.min(), seed_means.max(),
                     seed_improved.min(), seed_improved.max()))
            print("   improved in all 10 seeds=%d, worsened in all 10=%d;"
                  " query sign +/%d -%d ties %d, exact binomial p=%.3g"
                  % (improved_all, worsened_all, sign_pos, sign_neg, sign_ties, binom_p))
            print("   mean gain per improved query %+.4f, mean loss per worsened %+.4f,"
                  " improvers account for %.1f%% of net gain"
                  % (gain_improved, loss_worsened, 100.0 * share_improvers))
            print("   published delta %+.6f, |difference| %.3g"
                  % (published_delta, delta_check))

            rows_out.append(dict(
                dataset=dataset, comparison="%s_minus_%s" % (candidate, control),
                control_arm=control, row_type="pooled", seed="", n_queries=n_queries,
                mrr_candidate="", mrr_control="",
                mean_diff=fmt(mean_diff, 9),
                pct_improved=fmt(pct_improved, 4), pct_tied=fmt(pct_tied, 4),
                pct_worsened=fmt(pct_worsened, 4),
                n_improved=n_improved, n_tied=n_tied, n_worsened=n_worsened,
                mean_gain_improved=fmt(gain_improved, 9),
                mean_loss_worsened=fmt(loss_worsened, 9),
                share_net_gain_from_improvers=fmt(share_improvers, 6),
                boot_ci_low=fmt(ci_low, 9), boot_ci_high=fmt(ci_high, 9),
                seeds_with_positive_mean=seeds_positive,
                seed_mean_diff_min=fmt(float(seed_means.min()), 9),
                seed_mean_diff_max=fmt(float(seed_means.max()), 9),
                seed_pct_improved_min=fmt(float(seed_improved.min()), 4),
                seed_pct_improved_max=fmt(float(seed_improved.max()), 4),
                queries_improved_all_seeds=improved_all,
                queries_worsened_all_seeds=worsened_all,
                sign_pos_queries=sign_pos, sign_neg_queries=sign_neg,
                sign_tie_queries=sign_ties, exact_binom_p=("%.6g" % binom_p),
                published_delta=fmt(published_delta, 12),
                published_abs_diff=("%.3g" % delta_check)))

            pooled_mrr_cand = float(np.mean([reciprocal_ranks(dataset, s, candidate).mean()
                                             for s in SEEDS]))
            pooled_mrr_ctrl = float(np.mean([reciprocal_ranks(dataset, s, control).mean()
                                             for s in SEEDS]))
            rows_out[-1]["mrr_candidate"] = fmt(pooled_mrr_cand, 9)
            rows_out[-1]["mrr_control"] = fmt(pooled_mrr_ctrl, 9)

            for seed in SEEDS:
                rows_out.append(dict(
                    dataset=dataset, comparison="%s_minus_%s" % (candidate, control),
                    control_arm=control, row_type="seed", seed=seed, n_queries=n_queries,
                    mrr_candidate=fmt(float(reciprocal_ranks(dataset, seed, candidate).mean()), 9),
                    mrr_control=fmt(float(reciprocal_ranks(dataset, seed, control).mean()), 9),
                    mean_diff=fmt(float(seed_means[seed]), 9),
                    pct_improved=fmt(float(seed_improved[seed]), 4),
                    pct_tied=fmt(100.0 * float((diff[seed] == 0).mean()), 4),
                    pct_worsened=fmt(100.0 * float((diff[seed] < 0).mean()), 4),
                    n_improved=int((diff[seed] > 0).sum()),
                    n_tied=int((diff[seed] == 0).sum()),
                    n_worsened=int((diff[seed] < 0).sum())))

            md_rows.append((dataset, control, mean_diff, pct_improved, pct_tied,
                            pct_worsened, ci_low, ci_high, seeds_positive,
                            seed_improved.min(), seed_improved.max(),
                            improved_all, worsened_all, sign_pos, sign_neg, binom_p,
                            gain_improved, loss_worsened, share_improvers))
    return rows_out, md_rows


# ----------------------------------------------------------------------------- analysis 2
def b2_vs_b3(table):
    print("\n== 3. Exploratory B2 (fixed R/G/P fusion) minus B3 (DSR) ==")
    rows_out = []
    summary = []
    deltas = {}
    for dataset in DATASETS:
        d = np.array([table[(dataset, s, FIXED)] - table[(dataset, s, DSR)]
                      for s in SEEDS])
        deltas[dataset] = d
        mean_diff = float(d.mean())
        wins = int((d > 0).sum())
        losses = int((d < 0).sum())
        ci_low, ci_high = bootstrap_mean_ci(
            d, [RNG_SEED, DATASETS.index(dataset), 99])
        p_value = exact_signflip_p(d)
        b2_mean = float(np.mean([table[(dataset, s, FIXED)] for s in SEEDS]))
        b3_mean = float(np.mean([table[(dataset, s, DSR)] for s in SEEDS]))
        print("%s: B2 %.6f B3 %.6f delta %+.6f wins %d/10 CI [%+.6f, %+.6f]"
              " exact sign-flip p=%.6f" % (dataset, b2_mean, b3_mean, mean_diff,
                                           wins, ci_low, ci_high, p_value))
        summary.append(dict(dataset=dataset, b2=b2_mean, b3=b3_mean,
                            delta=mean_diff, wins=wins, losses=losses,
                            ci_low=ci_low, ci_high=ci_high, p=p_value, deltas=d))

    adjusted = holm([s["p"] for s in summary])
    for idx, s in enumerate(summary):
        print("%s Holm across the three exploratory dataset tests: raw p=%.6f -> %.6f"
              % (s["dataset"], s["p"], adjusted[idx]))
        rows_out.append(dict(
            dataset=s["dataset"], contrast="B2_minus_B3", row_type="summary", seed="",
            mrr_B2=fmt(s["b2"], 9), mrr_B3=fmt(s["b3"], 9),
            delta_mrr=fmt(s["delta"], 9), wins_of_10=s["wins"], losses_of_10=s["losses"],
            boot_ci_low=fmt(s["ci_low"], 9), boot_ci_high=fmt(s["ci_high"], 9),
            exact_signflip_p=("%.6f" % s["p"]), holm_p_exploratory_3=("%.6f" % adjusted[idx]),
            family_status="exploratory; not in predeclared 18-test family",
            per_seed_deltas=";".join("%.6f" % x for x in s["deltas"])))
        for seed in SEEDS:
            rows_out.append(dict(
                dataset=s["dataset"], contrast="B2_minus_B3", row_type="seed", seed=seed,
                mrr_B2=fmt(table[(s["dataset"], seed, FIXED)], 9),
                mrr_B3=fmt(table[(s["dataset"], seed, DSR)], 9),
                delta_mrr=fmt(float(s["deltas"][seed]), 9),
                wins_of_10="", losses_of_10=""))
    return rows_out, summary


# ----------------------------------------------------------------------------- output
def write_csv(path, rows, columns):
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
    print("wrote %s (%d rows)" % (path, len(rows)))


def main():
    table = check_integrity()
    published = load_predeclared()
    per_query_rows, md_rows = per_query_analysis(published)

    columns = ["dataset", "comparison", "control_arm", "row_type", "seed", "n_queries",
               "mrr_candidate", "mrr_control", "mean_diff", "pct_improved", "pct_tied",
               "pct_worsened", "n_improved", "n_tied", "n_worsened",
               "mean_gain_improved", "mean_loss_worsened",
               "share_net_gain_from_improvers", "boot_ci_low", "boot_ci_high",
               "seeds_with_positive_mean", "seed_mean_diff_min", "seed_mean_diff_max",
               "seed_pct_improved_min", "seed_pct_improved_max",
               "queries_improved_all_seeds", "queries_worsened_all_seeds",
               "sign_pos_queries", "sign_neg_queries", "sign_tie_queries",
               "exact_binom_p", "published_delta", "published_abs_diff"]
    write_csv(os.path.join(OUT_DIR, "per_query_summary.csv"), per_query_rows, columns)

    b2_rows, b2_summary = b2_vs_b3(table)
    b2_columns = ["dataset", "contrast", "row_type", "seed", "mrr_B2", "mrr_B3",
                  "delta_mrr", "wins_of_10", "losses_of_10", "boot_ci_low",
                  "boot_ci_high", "exact_signflip_p", "holm_p_exploratory_3",
                  "family_status", "per_seed_deltas"]
    write_csv(os.path.join(OUT_DIR, "b2_vs_b3_summary.csv"), b2_rows, b2_columns)

    print("\n== 4. Markdown table rows (copy into PER_QUERY_STATS.md) ==")
    for (dataset, control, mean_diff, pct_i, pct_t, pct_w, ci_low, ci_high,
         seeds_pos, seed_min, seed_max, all_imp, all_wor, s_pos, s_neg, p_bin,
         gain_imp, loss_wor, share_imp) in md_rows:
        print("| %s | %s | %+.6f | [%+.6f, %+.6f] | %.1f / %.1f / %.1f | %d/10 |"
              " %.1f–%.1f | %d / %d | %d vs %d (p=%.2g) |"
              % (dataset, control, mean_diff, ci_low, ci_high, pct_i, pct_t, pct_w,
                 seeds_pos, seed_min, seed_max, all_imp, all_wor, s_pos, s_neg, p_bin))
    print("\nGain decomposition (improved vs worsened queries):")
    for (dataset, control, mean_diff, pct_i, pct_t, pct_w, ci_low, ci_high,
         seeds_pos, seed_min, seed_max, all_imp, all_wor, s_pos, s_neg, p_bin,
         gain_imp, loss_wor, share_imp) in md_rows:
        print("| %s | %s | %+.4f | %+.4f | %.1f%% |"
              % (dataset, control, gain_imp, loss_wor, 100.0 * share_imp))
    print("\nB2 vs B3 markdown rows:")
    for s in b2_summary:
        print("| %s | %.6f | %.6f | %+.6f | %d/10 | [%+.6f, %+.6f] | %.4f |"
              % (s["dataset"], s["b2"], s["b3"], s["delta"], s["wins"],
                 s["ci_low"], s["ci_high"], s["p"]))


if __name__ == "__main__":
    main()
