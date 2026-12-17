# Paper positioning — final (2026-10-22, after all experiments)

Supersedes earlier versions and the claim framing in `INNOVATION_POINTS.md` where they conflict.
Evidence: `FINAL_SYNTHESIS_20261022.md`, `RESULTS_ANCHOR_20261022.md`, `RESULTS_PUBMED_20261022.md`,
`ANALYSIS_citeseer_uncertainty.md`.

## Position

**The deletion-response set encoder's advantage is large and consistent on structurally plausible
negatives, and the official collab pool hides it because it is trivial.** On a CN>=1 hard-negative pool
(490,776 pairs, built from the training graph before scoring), RESP_SET improves Hits@50 from 0.00907
(host) to **0.03519 (3.9x relative)**, Hits@10 from 0.00232 to 0.01120, MRR from 0.00176 to 0.00492, and
AUC from 0.7223 to 0.7278 — 3/3 seeds, and both disjoint halves of the pool. Against the same-capacity
RAW_SET control it wins Hits@10 (3/3), MRR (3/3) and Hits@50 (2/3), but loses AUC (0/3).

The effect replicates under an independent pool construction (degree-matched, half CN>=2): Hits@50
+0.0846 (3.93x, 3/3). Training on 50/50 hard negatives is distribution specialisation, not a Pareto fix
(official Hits@50 −0.113) — but under that training the response encoder still beats the matched host by
2.0x Hits@50 and 2.9x MRR on the hard pool.

The official benchmark cannot see the effect: **99,940/100,000 of its negatives have CN=0** (43 CN=1,
17 CN>=2), so there every head merely reshuffles the top-50 (+0.0038 Hits@50, MRR −0.028). The citation
splits are also underpowered (MDE 0.026 MRR at 227 queries) and their pools are equally trivial
(CiteSeer: 12/4,540 CN>=1); a citation hard-negative evaluation is blocked by the precomputed
`valid_features.npz` feature file (see RESULTS_HARD_NEGATIVE point 3).

Evidence: `RESULTS_HARD_NEGATIVE_20261022.md`, `RESULTS_Q2_PROBE_20261022B.md`,
`RESULTS_ANCHOR_20261022.md`, `RESULTS_PUBMED_20261022.md`, `ANALYSIS_citeseer_uncertainty.md`.

## Claim ladder

| Level | Claim | Evidence |
|---|---|---|
| **Headline (frozen-checkpoint, 3 seeds)** | On 490k CN>=1 negatives: RESP−M0 Hits@50 **+0.0261 (3.9x, 3/3)**, Hits@10 +0.0089, MRR +0.0032, AUC +0.0055; split-half +0.0391 / +0.0517, both 3/3 | 3 seeds, frozen epoch-100 checkpoints, isolated hard-eval workspace |
| **Response-specific, top-K scoped** | RESP−RAW on hard pool: Hits@10 +0.0085 (3/3), MRR +0.0022 (3/3), Hits@50 +0.0092 (2/3), AUC −0.0037 (0/3) | Same scoring |
| **Benchmark diagnosis** | The official collab validation pool is 99.94% CN=0; its top-K metrics are saturated and the head effect there is a 11-50→51-100 reshuffle, not added discrimination | Hardness census + rank-bin decomposition |
| **Powered cross-network (official pool)** | RESP_SET > RAW_SET on Hits@10 (+0.0200, 3/3), Hits@50 (+0.0098, 2/3), AUC (+0.0044, 3/3); MRR −0.028 | 3 seeds × 100 epochs |
| **Test-validated (historical, 10 seeds)** | The 33p matched-contrast head beats D_COS by +0.0108/+0.0110/+0.0182 MRR at 5 ep and +0.0133/+0.0067/+0.0102 at 20 (Holm 0.041) | Archived formal test |
| **Methodological** | 227-query citation splits cannot resolve the response contrast (MDE 0.026 MRR / 0.006 AUC) | Paired per-query SD |
| **Regime specialisation (training)** | Hard-negative training raises the hard-pool Hits@50 ~16x for the host but lowers official Hits@50 by 0.113: specialisation, not a Pareto fix. Under identical hard training RESP_HN beats M0_HN by 2.0x Hits@50 / 2.9x MRR on the hard pool | 1-seed pilot, pre-registered kill rule |
| **Negative / bounded** | The official-pool MRR cost is real (−0.028); the head+set composite does not dominate; the degree gate does not generalize; the alpha-blend Pareto did not survive split-half tuning; hard-negative training is not Pareto | Multiple runs |
| **Not claimed** | Universal gains; AUC superiority over RAW; hypergraph-native benefit; causality; first-ness | — |

## Why this is coherent

1. The only difference between RESP_SET and RAW_SET is the two token channels (`Δq,Δb` vs raw cosines):
   same parameters, pooling, initialization, training, negatives. A 1-2 pp top-K gap is attributable to
   the response features, not capacity.
2. The citation null and collab positive are reconciled by resolution: the citation AUC effect has the
   same sign (3/3) but is ~3× below its MDE.
3. The MRR trade-off is disclosed and explained by the rank-bin analysis. Hits@50 was the pre-registered
   primary metric, so this is not post-hoc metric selection.

## Section plan

- **Method**: host (NCNC + DSR) + RESP_SET; the 33p matched contrast as compact baseline/prior.
- **Results**: collab primary table (M0/RESP/RAW), all seeds; citation test evidence for the head;
  MRR and rank-bin trade-off.
- **Analysis**: power/MDE table per benchmark; rank-bin decomposition; budget dependence.
- **Ablations**: composite, RAW control, degree gate (exploratory; fails on collab).
- **Limitations**: single host family; top-K-specific effect; MRR cost; 3 seeds on collab; no
  hyperedge-native evidence (R-HSPE null).

## Strategy

- Q2 is defensible **if** framed as a top-K retrieval effect with a resolution analysis and the MRR cost
  in the foreground. Q3 is the safe target.
- Do not open test for RESP_SET without a new bounded authorization; collab validation is the
  cross-network evidence.
- Next round (not this paper): change the training signal or evaluation protocol — hyperedge-level
  auxiliary supervision or hard-negative evaluation — pre-registered on a powered split.

## Correction history (kept for integrity)

- **2026-10-22 (second probe):** the official collab validation pool contains 99,940/100,000 CN=0
  negatives (43 CN=1, 17 CN>=2). Rank-bin decomposition shows the head pushes 4.8 pp of already-correct
  rank-11-50 positives out of the top-50 and pulls 22.2 pp of rank-51-100 positives in: a reshuffle, not
  added top-K discrimination. RESP_SET is worse (8.4 pp out vs 27.1 pp in). The alpha-blend Pareto point
  did not survive split-half tuning. Any claim of "improved top-K retrieval" is therefore on hold
  pending a CN>=1 hard-negative evaluation.

- The first collab RESP_SET number (Hits@50 0.191) was a broadcast bug and is quarantined; the fixed
  value is 0.631105.
- The degree-gate claim was dropped after collab failed to replicate it.
- The earlier "RESP_SET null on collab" reading was based on that bug; the corrected RAW-matched
  contrast is positive on top-K.
