# ASNC — 6-dataset evidence package (2026-10-22)

**Status: validation-only. The 5% test split has not been opened.**  Every number
below is on validation positives with 20 candidate negatives per query.  This
package supersedes the LCN package in `45_LCN_Q2_20261022/`: local LCN is now an
ablation, and the final method is ASNC.

## One-paragraph result

Random-negative pools saturate and hide a structural calibration failure: a
model's score is not comparable across CN strata.  On mixed hard-negative pools
(A–E) this failure dominates ranking.  **ASNC** calibrates each candidate
against structurally matched known non-edges from disjoint calibration queries
(null-CDF or null-mean, selected by inner CV), with a pool-hardness screen, a
query-diversity screen, and a cross-fitted gain gate.  It is training-free and
model-agnostic.  Across 6 datasets, 3–5 seeds, and up to 5 hosts, it raises MRR by
**+0.14 to +0.52** on the biased citation/coauthor cells (bootstrap CIs exclude
0), and is **exactly the identity** on random/CN-matched pools and on Amazon
Photo/Amazon Computers.  It never decreased MRR in any of the 39 tested M0
cells or any tested learned-host cell.  Heuristic post-processing is outside the
main claim: `HEUR_ASNC.json` contains four small negative cells (max −0.015).
Fixed (ungated) calibration is unsafe: it drops Amazon Photo A from 0.814 to
0.642 and Coauthor-CS A from 0.480 to 0.438; the gate blocks both.

## Final method (one screen)

```
bucket candidates by CN on the training graph: {0, 1, >=2}
d = 1 - max_b |C_b|/|C|
if pool p_hard < 0.25 or d < 0.20: return raw scores
5 outer folds / 4 inner folds:
    inner CV compares no-op, null-mean, null-CDF
    choose the best; apply only if its mean gain > 0
null references: negative scores from calibration queries != the query
```

No host parameter is updated.  The gate uses calibration-query positives that
are disjoint from the transformed query; it is calibration-supervised, not
unsupervised.  The test label of the transformed query is never used.

## Key numbers (M0 host, mean over seeds)

| dataset | pool | raw MRR | ASNC MRR | Δ |
|---|---|---:|---:|---:|
| CiteSeer | A 10/6/4 | 0.2660 | 0.5719 | +0.3058 |
| CiteSeer | B 5/5/10 | 0.1882 | 0.6081 | +0.4199 |
| CiteSeer | D random+2hop | 0.3233 | 0.5694 | +0.2461 |
| Cora | A | 0.2753 | 0.5488 | +0.2736 |
| Cora | B | 0.1820 | 0.5682 | +0.3861 |
| PubMed | A | 0.3478 | 0.7317 | +0.3839 |
| PubMed | B | 0.2313 | 0.7524 | +0.5211 |
| Coauthor-CS | B | 0.3621 | 0.4393 | +0.0772 |
| Amazon Photo | A–E | 0.709–0.930 | identical | 0.0000 |
| Amazon Computers | A–E | 0.743–0.925 | identical | 0.0000 |

Random and CN-matched hard pools: **exactly 0.0000 for every dataset/host**.
Per-query bootstrap (CiteSeer A, seed 0): +0.3172 [+0.2653, +0.3747];
PubMed B seed 1: +0.5252 [+0.5081, +0.5434].  Full CIs in `TABLES.md` T6.

## Model-agnostic evidence (pool A)

| dataset | host | raw | ASNC | Δ |
|---|---|---:|---:|---:|
| CiteSeer | ELPH | 0.2983 | 0.6357 | +0.3373 |
| CiteSeer | GCN-IP | 0.1917 | 0.5043 | +0.3126 |
| Cora | ELPH | 0.2995 | 0.6220 | +0.3224 |
| Cora | GCN-IP | 0.2149 | 0.4699 | +0.2550 |
| PubMed | ELPH | 0.4416 | 0.7454 | +0.3038 |
| PubMed | GCN-IP | 0.2343 | 0.5546 | +0.3203 |

Amazon/Coauthor GCN and M0: identity.  RAW_SET/RESP_SET on citation A/D also
improve: CiteSeer RAW 0.324→0.616, RESP 0.277→0.599; Cora RAW 0.285→0.555,
RESP 0.284→0.542.  PubMed has M0/ELPH/GCN only (no RAW/RESP runs).  All rows are
in `TABLES.md` T2.

## Ablations

- **LCN** (local per-query mean) helps citation pools but less than null
  calibration, and it harms Amazon A (0.814→0.800) and Coauthor D (0.572→0.561).
  It is retained only as a diagnostic.
- **SGC** (global mean over candidates) is competitive on some mixed cells but
  catastrophic on random pools (CiteSeer 0.796→0.477; Coauthor 0.916→0.201),
  because it has no gate.
- **SNC-all** (CDF against all candidates, including positives) is worse than
  **SNC-neg** on most cells; using known non-edges as the reference matters.
- **Fixed SNC** (no gain gate) harms exactly the cells where ASNC is identity.
- **Null-statistic choice matters**: CDF wins A/D and ELPH; mean wins B and GCN.
  Inner CV selects the better one per fold; see `votes` in `TABLES.md` T1.
- **Gate sensitivity**: A/B are robust to the pool/diversity thresholds; pool C
  is borderline.  With `p_hard=0.30` or `d=0.25`, C becomes a no-op and its
  +0.193 (CiteSeer) / +0.168 (Cora) gain disappears.  The thresholds are fixed
  a priori, but C sits at the boundary; report this, do not hide it.
- **Matched-training baseline**: `MIX_HN_M0` (trained on mixed negatives)
  reaches CiteSeer random/A/B = .647/.538/.508 and Cora = .603/.533/.489, versus
  ASNC .796/.572/.608 and .776/.549/.568.  ASNC wins all three pools, but the
  A-pool margin over matched training is only +.034/+.025; the B margin is
  +.10/+.08, and matched training loses .15–.17 random MRR.

## External baselines (pool A, raw MRR)

| dataset | CN | AA | RA | GCN-IP | ELPH | M0+ASNC |
|---|---:|---:|---:|---:|---:|---:|
| CiteSeer | 0.117 | 0.174 | 0.182 | 0.192 | 0.298 | **0.572** |
| Cora | 0.135 | 0.198 | 0.213 | 0.215 | 0.300 | **0.549** |
| PubMed | 0.146 | 0.161 | 0.167 | 0.234 | 0.442 | **0.732** |
| Amazon Photo | 0.711 | 0.763 | 0.798 | 0.501 | — | 0.814 |
| Coauthor CS | 0.411 | 0.495 | **0.515** | 0.324 | — | 0.480 |
| Amazon Computers | 0.716 | 0.782 | 0.822 | 0.445 | — | 0.838 |

RA is a strong rival on Coauthor-CS A and on dense Amazon graphs; ASNC does not
claim SOTA there.  The claim is that calibration improves a host's own hard-mix
ranking, and that it is safe when it cannot validate.

## Robustness: references disjoint from evaluation negatives

Calibrate on a random half of each query's 20 negatives and evaluate on the
other half (`HOLDOUT_REFS.json`): CiteSeer A +0.283, B +0.383, D +0.240; Cora
A +0.242, B +0.372, D +0.134; PubMed A +0.315, B +0.464.

A stronger check uses a **separately constructed CN/degree-matched hard pool**
as the reference bank (`REFERENCE_TRANSFER.md`): CiteSeer A +0.297, B +0.416,
D +0.241; Cora A +0.271, B +0.396, D +0.135; PubMed A +0.388, B +0.517,
D +0.292.  Five reference negatives per calibration query are enough (5 vs 20
changes MRR by ≤0.010; max 0.0095).  The method does not need the evaluated negatives.

## Provenance

- Full host run metadata (metrics, configs) in `host_results/` (144
  `result.json` files; raw score arrays remain on the experiment server).
- Final result JSONs: `ASNC_AUTO_FINAL.json`, `ASNC_CI.json`,
  `ABLATE_FINAL.json`, `HEUR_FINAL.json`, `HEUR_ASNC.json`,
  `MECHANISM.json`, `HOLDOUT_REFS.json`, `TRANSFER_REFS.json`,
  `GATED_MEAN_VS_CDF.json`.
- Scripts: see `RUN_MANIFEST.md`; the final method is
  `experiments/asnc_auto.py`.
- Server path: `/home/ubuntu/research/PAPER_INNOVATION_SNAPSHOT-2/experiments/`.

## What is not claimed

1. No test-split number.  Test evaluation is pending explicit authorization.
2. No SOTA claim; RA wins some dense/coauthor cells.
3. No universal gain: Amazon Photo/Computers are exact no-ops.
4. No unsupervised gate: the gate uses calibration positives (cross-fitted).
5. A–E are stress-test pools; a standard-sampler table (uniform/OGB-style) is
   the next experiment in `PAPER_PLAN.md`.

## Verdict

Keep ASNC as the research direction, but it is **not Q2-ready today**: the
effect is conditional on mixed-stratum pools, pool C is gate-borderline, the
matched-training baseline narrows the A-pool margin to +.02–.03, and the test
table is sealed.  A Q3/workshop evaluation+post-processing paper is defensible
after the corrected claims; Q2 requires the authorized test table, a standard
sampler table, a matched-training comparison, and novelty positioning against
HeaRT / IN-N-OUT / group calibration.  A full draft is in `MANUSCRIPT_DRAFT.md`;
the frozen test protocol is in `TEST_PROTOCOL.md`.
