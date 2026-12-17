# Q2 paper plan — Local Competition Normalization (2026-10-22)

## Working title

**Local Competition Normalization: Difficulty-Aware Reranking for Link
Prediction on Mixed-Difficulty Candidate Sets**

Alternative: *Random Negatives Hide the Difficulty Bias: Local Competition
Normalization for Link Prediction.*

## Thesis

Random-negative link-prediction pools are structurally homogeneous: positives
and negatives have very different CN/degree profiles, but all random negatives
share the same (easy) stratum.  A learned score therefore mixes link evidence
with a stratum-specific difficulty offset.  In a mixed-difficulty candidate set
(a realistic shortlist containing random, common-neighbour, and two-hop
candidates), global ranking is biased by that offset.  LCN removes the offset
by within-query, within-structural-bucket centering, weighted by a label-free
diversity gate.  It is zero-parameter, model-agnostic, exactly neutral on
homogeneous pools, and yields large, consistent gains on mixed pools.

## Contributions

1. **Diagnosis and protocol.**  Quantify saturation on 3 citation datasets
   (positive CN 0.55–0.66 vs random-negative 0.002–0.009; Hits@20=1.0).  Build
   label-blind, CN/degree-matched hard and five mixed-difficulty candidate pools,
   including a natural 10 random + 10 two-hop pool; report paired query
   bootstrap CIs.
2. **Method.**  LCN: `s'_j = s_j - lambda * mean_{same CN bucket} s`, with
   `lambda = 1 - max_bucket_fraction` if it exceeds `tau=0.20`, else 0.  Prove
   the no-harm property on homogeneous pools; explain why monotone per-query
   calibration cannot change MRR/AP/AUC, while LCN can.
3. **Evidence.**  3 datasets × 3 learned hosts × 5 mixed pools; 5 seeds for
   M0/RAW_SET, 3 for RESP_SET; MRR +0.06 to +0.34, AP/AUC also improve; every
   model/pool cell wins in every seed; per-query CIs exclude 0; random/hard
   exact identity.
4. **Controls.**  Bucket-label permutation removes the gain; no-gate LCN hurts
   random; mixed-negative training collapses random MRR and is worse on the
   natural pool; heuristics gain only modestly (model-dependence disclosed).
5. **Integration.**  The 44 audit supplies the 2×2 attribution (set encoder
   helps; input-specific advantage is dataset-dependent), L1/L2 nulls, and the
   scoped RA-RESP AP/calibration result.

## Experiments in the paper

- Main: LCN on CiteSeer/Cora/PubMed, M0/RESP_SET/RAW_SET, pools random, hard,
  A–E/D; MRR/AP/AUC; 5/3 seeds; bootstrap CIs.
- Ablations: gate τ sensitivity, bucket definition (CN vs degree), no-gate,
  global-mean (monotone identity), permutation control, heuristic AA, mixed
  training baseline.
- Secondary: 2×2 attribution and RA-RESP from the 44 audit; external BUDDY/NCN
  references where available.
- Efficiency: LCN is O(|C|) per query, no training, no GPU.

## Figures

1. CN distribution: positives vs random vs hard (3 datasets).
2. Raw score by CN bucket and positive within-bucket rank: why global ranking is
   biased.
3. LCN gain by dataset/host/pool (bar/heatmap), with random/hard zero cells.
4. Permutation and mixed-training controls.
5. 2×2 attribution and RA-RESP scoped trade-off (secondary).

## Related work / novelty positioning

Nearest prior art: HeaRT hard-negative evaluation (NeurIPS 2023), degree-bias
audit (2024), LPShift (KDD 2025), IN-N-OUT calibration (2024), conformal link
prediction (2023–2024), CascadER reranking (AKBC 2022), group/Mondrian
calibration, local/query score normalization.  LCN is **not** the first
calibration or reranking method, and not a new GNN.  The defensible delta:
candidate-set-conditioned, structural-difficulty-bucket, non-monotone local
competition with a diversity gate and an exact no-harm property, evaluated on
mixed-difficulty candidate sets across datasets/hosts.

## Limitations (must appear)

- Validation-only; no test evidence yet.
- Mixed pools are label-blind diagnostic constructions, not an official
  benchmark; five compositions and the natural D pool are reported.
- False negatives in hard/two-hop pools cannot be fully excluded.
- The method is post-hoc; it does not improve standard random-negative
  evaluation (by design) and is neutral on homogeneous pools.
- Heuristic gains are small; the method benefits learned hosts with larger
  bucket offsets.
- No claim of SOTA or universal improvement.

## Test / next steps

1. Prepare a bounded test protocol; obtain explicit authorization before
   opening any test array.  If not authorized, submit validation-only with the
   boundary above.
2. Add a second host family if feasible (legacy NCNC checkpoint or BUDDY) on the
   mixed pools; the clean host already covers 3 architectures.
3. Write the manuscript around T1–T5 and the no-harm proposition.
4. Keep the 44 audit and RA-RESP as secondary analysis, not the headline.
