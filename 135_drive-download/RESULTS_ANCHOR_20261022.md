# Anchored-head experiment — results and decision (2026-10-22)

CiteSeer fixed-100 validation, 3 seeds, epoch 100 fixed. 12 fits, 4 arms. Test never opened.
Raw: `logs/anchor_analysis.txt`. Protocol: `L3_ANCHOR_SET100_20261021/PROTOCOL.md`.

## Means

| Arm | MRR | AP | AUC | CE |
|---|---:|---:|---:|---:|
| M0 (no head) | 0.909283 | 0.842339 | 0.983027 | 0.194581 |
| ANCHOR_ONLY (old-L3 head design) | 0.914547 | **0.859740** | 0.981644 | 0.207352 |
| RESP_SET (set encoder only) | 0.915825 | 0.841449 | 0.983628 | **0.161032** |
| ANCHOR_SET (both) | **0.918445** | 0.848710 | **0.984209** | 0.176693 |

ANCHOR_ONLY reproduces the historical old-L3 arm exactly (MRR 0.914547, AP 0.859740), and M0/RESP_SET
reproduce the 40/41 arms exactly — the port is validated.

## Paired deltas (mean; wins/ties/losses over 3 seeds)

| Contrast | MRR | AP | AUC | CE |
|---|---|---|---|---|
| ANCHOR_SET − ANCHOR_ONLY | +0.003898 (2/1/0) | −0.011030 (0/0/3) | +0.002565 (2/0/1) | −0.030659 (better 3/3) |
| ANCHOR_SET − RESP_SET | +0.002620 (2/0/1) | +0.007261 (2/0/1) | +0.000581 (2/0/1) | +0.015662 (worse 3/3) |
| ANCHOR_SET − M0 | +0.009162 (3/0/0) | +0.006371 (3/0/0) | +0.001182 (2/0/1) | −0.017888 (better 2/3) |

## Decision (against the pre-registered rule)

The KEEP rule required contrasts 1 and 2 positive in ≥2/3 seeds **and no regression > 0.01**.
MRR clears both sign conditions (2/3 each), but AP vs ANCHOR_ONLY falls in 3/3 by −0.01103, exceeding the
regression guard. **Verdict: NOT KEEP — mixed / not promoted.**

## What this means

1. **The matched-contrast head is real and reproducible.** It beats M0 by +0.0053 MRR and +0.0174 AP
   (AP 3/3). This is the arm with the existing 10-seed test evidence.
2. **The response set encoder is not additive.** Added on top of the head it buys +0.0039 MRR but gives
   back −0.0110 AP in all three seeds. It shifts the ranking/precision operating point rather than
   adding information — exactly what a saturated candidate-feature space predicts.
3. **The composite is the best mean MRR/AUC**, but by a margin (0.004) that the 227-query bootstrap
   cannot resolve (see `ANALYSIS_citeseer_uncertainty.md`: CI half-width ≈ 0.014).
4. Three consecutive bets inside the same feature space (RESP_SET, anchor, composite) all land at the
   noise floor. **Stop searching this space.** The next innovation must change the training signal or
   the measurement, not the head.

## Paper consequence

- Method slot: the matched-contrast head (old L3) with its 10-seed test evidence; T1 strategy.
- RESP_SET and ANCHOR_SET become bounded ablations: "richer response encoders do not add over the
  matched contrast; they trade AP for CE/MRR."
- Do not claim RESP_SET as an improvement. Do not claim composite superiority.

## Next direction (queued, not yet run)

Hyperedge-native auxiliary supervision: use the star hypergraph's hyperedges as a masked-membership
prediction task (mask a member of a neighbor-set hyperedge and require the candidate encoder to recover
it), added to the existing BCE objective. This is the only axis that is (a) genuinely hypergraph-native,
(b) outside the saturated `{r, cos, deg, CN}` candidate space, and (c) aimed at the paper's weakest
claim (R-HSPE was null). Pilot: citation, 2 arms × 3 seeds × 100 epochs, kill if no MRR/AUC gain in ≥2/3.


## Post-hoc mechanism: degree stratification (exploratory)

Using `degree_stratified.py` on the 12 saved epoch-100 score files, queries split by
`min(deg_u, deg_v)` on the training graph (CiteSeer: 186 queries deg<4, 41 queries deg>=4).

| Arm | Bucket | n | MRR | Δ vs M0 (mean) | Per-seed Δ |
|---|---|---:|---:|---:|---|
| ANCHOR_ONLY | deg<4 | 186 | 0.903477 | +0.005977 | +0.0066, −0.0075, +0.0189 |
| ANCHOR_ONLY | deg>=4 | 41 | 0.964770 | +0.002033 | −0.0081, +0.0142, 0.0000 |
| RESP_SET | deg<4 | 186 | 0.905932 | +0.008432 | +0.0201, +0.0014, +0.0038 |
| RESP_SET | deg>=4 | 41 | 0.960705 | −0.002033 | −0.0122, +0.0142, −0.0081 |
| ANCHOR_SET | deg<4 | 186 | 0.910175 | **+0.012676** | +0.0145, +0.0071, +0.0164 |
| ANCHOR_SET | deg>=4 | 41 | 0.955962 | **−0.006775** | −0.0081, 0.0000, −0.0122 |

The composite's gain is concentrated entirely in low-degree queries (3/3 positive, +0.0127) and it is
negative for high-degree queries (0/3). This is post-hoc and exploratory — it must be replicated
out-of-sample before it can be claimed. The planned test is PubMed (2,216 queries), pre-registered.
