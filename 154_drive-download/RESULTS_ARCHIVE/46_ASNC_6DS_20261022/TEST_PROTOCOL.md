# Pre-registered test protocol (NOT RUN)

**No test array is present in this snapshot by design**
(`DATASETS/README_DATASETS.md`: "没有 test 数组；test 评分需要单独、有限的授权").
This document fixes the test evaluation *before* any test number is seen.  It is
not executable until the user gives explicit bounded authorization and the
canonical test inputs are mounted.

## Authorization request

Authorize one single-shot evaluation of the 5% test split for the six datasets:
CiteSeer, Cora, PubMed, Amazon Photo, Coauthor CS, Amazon Computers.  The test
positives and candidate negatives must come from the canonical split used to
build `valid_pos`/`valid_neg`; they are not to be inspected or tuned on.

## Frozen choices (no test-time tuning)

- Hosts: M0 (seeds 0–4 citation, 0–2 large), GCN-IP (seeds 0–2), ELPH (seeds
  0–2, citation only), RA heuristic.
- Pools: random (uniform 20 negatives) + A_10_6_4, B_5_5_10, D_random2hop,
  built by the same label-blind procedure as validation.
- Methods:
  1. raw host score;
  2. ASNC with fixed thresholds (`p_hard ≥ 0.25`, `d ≥ 0.20`, 5 outer / 4
     inner folds, CDF/mean selected by inner CV, apply iff gain > 0);
  3. fixed SNC (CDF, diversity screen only) as the unsafe-coupling control;
  4. RA.
- Metrics: MRR (per-query AP), AUC, Hits@10/20, per-query bootstrap 95% CI
  (2,000 resamples), wins/losses.
- Report **all** dataset × host × pool cells.  No cell may be dropped, and no
  rerun may be triggered by the result.

## Procedure

1. Freeze this protocol and the code hashes (`asnc_auto.py`, pool builder,
   `ci_auto.py`).
2. Mount the canonical test positives/negatives read-only; do not print or
   inspect them before scoring.
3. Score test positives and candidate negatives with each host (existing
   checkpoints or retrain with the frozen seeds).
4. Build the A/B/D test pools label-blind from the test candidate set.
5. Run raw / ASNC / fixed-SNC / RA once.
6. Publish all cells with CIs, including failures.

## Decision rule

- **Support** if ASNC's mean ΔMRR > 0 with a 95% CI excluding 0 on at least the
  citation mixed pools, and no cell loses more than 0.01 MRR.
- **Refute** if ASNC loses on the citation mixed pools or if the gate applies
  and harms on Amazon/Coauthor.
- Either way, report the full table; no selective subset.

## Why this is the gating experiment

Validation gains are large and robust across hosts and reference banks, but the
test split was never opened.  A Q2/Q3 submission needs one honest test table.
The expected cost is small (post-processing only; host scores already exist or
can be regenerated in minutes), and the result is decisive.
