# PubMed replication — pre-registered degree-stratified test (2026-10-22)

## Origin of the hypothesis (declared before running)

On CiteSeer (exploratory, `RESULTS_ANCHOR_20261022.md`), the anchored composite's MRR gain was
concentrated in low-degree queries: Δ vs M0 = +0.0127 for `min(deg_u,deg_v) < 4` (n=186, 3/3 seeds)
and −0.0068 for `deg >= 4` (n=41, 0/3). This is a post-hoc split, so it cannot be claimed until it
replicates on an independent dataset.

## Design

- Dataset: PubMed canonical split (2,216 validation positives; ~10× CiteSeer's power).
- Arms: `M0`, `ANCHOR_ONLY`, `RESP_SET`, `ANCHOR_SET`; 3 seeds; 100 epochs; fixed epoch 100.
- Same code path, initialization, negative schedule and event construction as the CiteSeer run.
- Stratification: `min(deg_u, deg_v)` on the training graph, threshold 4 (same as the exploratory split).

## Pre-registered hypotheses and decision rule

- **H1 (replication)**: `ANCHOR_SET − M0` MRR > 0 in the `deg<4` subset in ≥2/3 seeds.
- **H2 (specificity)**: the `deg>=4` subset does not show the same positive effect (mean ≤ 0 or
  fewer than 2/3 seeds positive).
- **Decision**: if H1 and H2 both hold, report the conditional low-degree calibration claim with the
  CiteSeer exploratory result as the discovery and PubMed as the replication. If H1 fails, drop the
  degree-conditioned claim entirely and report the composite as a null result.

Absolute overall MRR, AUC, AP, CE are secondary and will be reported for every arm and seed.

**H3 (deployment rule, secondary)**: a degree gate that uses `ANCHOR_SET` scores when
`min(deg_u,deg_v) < 4` and `M0` scores otherwise. This is computed post hoc from the saved per-query
scores of the two arms; it adds no parameters and no training. It is a secondary, clearly labelled
derived rule, not a pre-registered primary. If it improves overall MRR over M0 in ≥2/3 seeds on PubMed,
it becomes a candidate method for the next round; otherwise it is not reported as a method.

## Forbidden

- Changing the degree threshold, arms, seeds, epochs, or negatives after seeing results.
- Promoting any epoch other than 100.
- Re-running with different settings to obtain a positive sign.
- Any test access.

## Cost

9 fits (4 arms × 3 seeds, minus cached M0/RESP if reproduced), ~5 min/fit on the current GPU load.
