# Saturation-aware audit paper plan (2026-10-22)

## Working title

**When Do Structural Modules Help Link Prediction? A Saturation-Aware,
Controlled Audit of Hypergraph/Deletion-Response Designs**

Alternative: *Random Negatives Are Too Easy: A Structure-Matched Audit of
Structural Link-Prediction Modules.*

## Thesis

Random-negative link-prediction evaluation is saturated: canonical validation
negatives have almost no common neighbours, while positives have many.  Under a
label-blind, CN/degree-matched hard-negative protocol the absolute scores and
the ranking of modules change.  A controlled 2x2 audit then shows that the
set-encoder component helps, but the input-specific comparison is
dataset-dependent: the matched raw-similarity set control clearly beats the
deletion-response encoder on CiteSeer hard/strata, while the deletion-response
encoder is slightly better on Cora random/hard.  Ranking-aware training is also
host/dataset-dependent rather than a universal improvement.

This is an **empirical/analysis** contribution.  The existing RESP_SET remains
the method slot with bounded claims; RA-RESP is retained as a scoped
AP/calibration variant, not the main method.

## Contributions

1. **Saturation diagnosis (3 datasets).**  Positives have mean CN 0.55/0.64/0.66
   on CiteSeer/Cora/PubMed, random validation negatives 0.0035/0.0089/0.0024.
   CiteSeer Hits@20 is 1.000 and 84.6% of positives rank first among 20 random
   negatives.  Random-negative MRR/AUC therefore has little headroom.
2. **Structure-matched hard-negative protocol.**  Negatives are sampled from
   training non-edges and matched per positive on CN count and endpoint-degree
   buckets; no model score or label enters the sampler.  We also provide a
   fixed difficulty-stratified pool (CN=0 / CN=1 / CN>=2) for per-stratum
   analysis.  All methods drop; heuristics and learned models are separated more
   clearly.
3. **Controlled 2x2 attribution.**  On a self-contained NCN-style host
   (CiteSeer/Cora, 3 seeds, 100 epochs), M0 vs RESP_SET vs RAW_SET on random,
   hard, and difficulty-stratified pools.  The set-encoder component helps on
   random pools; the input-specific comparison is dataset-dependent: RAW_SET
   beats RESP_SET on CiteSeer hard/strata (+0.0346/+0.0555, 3/3), while
   RESP_SET is slightly better on Cora random/hard and RAW_SET is only +0.0036
   on Cora strata (1/3).  The legacy CiteSeer 2x2 shows RESP_SET vs RAW_SET MRR
   +0.0005 (1/3) and AUC +0.0022 (3/3).  No universal input-specific advantage.
4. **Host/dataset dependence of ranking-aware training.**  RA-RESP r05 improves
   legacy CiteSeer MRR +0.0025 (4/5 seeds) but **hurts** legacy Cora MRR -0.0031
   (1/3).  r10 improves AP on both (CiteSeer +0.0109, Cora +0.0068) at a CE cost;
   MRR is neutral.  The ranking objective is not a universal method.
5. **Practical recommendations.**  Report matched-capacity controls, a
   plausible-negative pool, and per-stratum metrics; do not attribute full-system
   competitiveness to a module; report adverse results.

## Evidence tables to build

- T1: dataset/split sizes, positive vs random-negative vs hard-negative CN
  means/histograms, Hits@20 saturation.
- T2: heuristic CN/AA/RA on random/hard/strata (all 3 datasets).
- T3: controlled 2x2 random/hard metrics (M0, RESP_SET, RAW_SET) with paired
  bootstrap CIs (CiteSeer, Cora; 3 seeds).
- T4: legacy CiteSeer 2x2 (M0/RG/RAW_G/RESP_SET/RAW_SET) random validation.
- T5: RA-RESP legacy CiteSeer 5 seeds (b0/r05/r10) and Cora 3 seeds (b0/r05/r10).
- T6: difficulty-stratified metrics for learned arms (CN=0/1/2+).
- T7: per-query paired deltas and exact sign tests; report seed heterogeneity.

## Figures

1. CN distribution: positives vs random negatives vs hard negatives (3 panels).
2. Random-to-hard metric drop for M0/RESP_SET/RAW_SET and heuristics.
3. 2x2 factor plot: set vs graph, response vs raw input.
4. RA-RESP delta MRR/AP vs dataset/host (CiteSeer vs Cora; r05/r10), with CE
   trade-off annotated.
5. Difficulty strata: MRR/AP vs CN bucket for learned arms.

## Statistical protocol

- Per-query bootstrap (resample the 227/263 queries with replacement, keep the
  20 negatives) for CIs on MRR/AP/AUC/CE differences.
- Paired deltas across seeds; exact sign-flip tests (report p and the fact that
  3-5 seeds cannot reach p<0.05 except at 5/5).
- Holm correction within each table family; all adverse results retained.
- No test array is read.  The old 5/20 test numbers belong to the old 33-param
  L3 and are not reused.

## Limitations (must be in the paper)

- Validation-only; no test evidence for RESP_SET/RA-RESP.
- Hard pool is a diagnostic protocol, not an official benchmark; it is
  label-blind but still constructed from the training graph.
- Controlled host is a reimplementation; absolute numbers differ from the
  legacy host.  The legacy 2x2 is CiteSeer-only for the full four cells.
- PubMed learned results are incomplete (the clean-harness response head was
  unstable on PubMed); PubMed is used for saturation/heuristic evidence only.
- RA-RESP is a scoped variant; do not claim universal MRR or calibration gains.

## Next experiments (bounded)

1. Finish the controlled 2x2 grid with strata scores (running).
2. Add 5 seeds for the controlled CiteSeer/Cora 2x2 if time permits; otherwise
   report 3-seed descriptive CIs.
3. Compute all tables/CIs and write the manuscript around T1-T7.
4. If the target is Q2 rather than Q3, obtain explicit test authorization for a
   single bounded T2 test pass of the final RESP_SET model; do not open test
   before that.
