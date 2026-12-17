# LCN — Q2 candidate evidence package (2026-10-22)

Validation-only.  No test array was opened.  This is the first constructive
positive result strong enough for a Q2-focused paper after the saturation audit.

## One-paragraph result

Random-negative link-prediction pools are structurally homogeneous, so a
model's global score conflates link evidence with a stratum-specific
difficulty offset.  **Local Competition Normalization (LCN)** subtracts the
within-query, within-structural-bucket mean score, weighted by a label-free
candidate-set diversity gate.  It is zero-parameter, model-agnostic, and exactly
the identity on random and CN-matched hard pools at `tau=0.20`.  On five
mixed-difficulty candidate pools (including a natural 10 random + 10 two-hop
pool), across 3 datasets (CiteSeer/Cora/PubMed), 3 learned hosts (M0 / RESP_SET
/ RAW_SET), and 3-5 seeds, LCN improves MRR by **+0.06 to +0.34**, with AP and
AUC also improving; every model/pool cell wins in every seed, and per-query
bootstrap CIs exclude zero.  A bucket-label permutation control removes the
gain, and a mixed-negative training baseline destroys random MRR and is worse
than LCN on the natural pool.  This is a strong, simple, deployable method and
a new mixed-difficulty evaluation insight.

## Method

```
for each query with candidate set C:
    bucket each candidate by CN in {0,1,>=2} on the training graph
    d = 1 - max_b |C_b| / |C|
    lambda = d if d >= 0.20 else 0
    for each bucket b: s_j -= lambda * mean_{k in C_b} s_k
    rank by s'
```

- No labels, no training, no model parameters, O(|C|).
- If the pool is homogeneous (`d < tau`), LCN is exactly the identity; random
  and CN-matched hard pools are untouched.
- LCN is **not** a monotone per-query calibration: it subtracts a different
  offset per structural bucket, so it can change MRR/AP/AUC.  Temperature/global
  mean calibration cannot.

## Key numbers (tau=0.20; mean over seeds)

| dataset | host | pool | raw MRR | LCN MRR | ΔMRR | seed wins |
|---|---|---|---:|---:|---:|---:|
| CiteSeer | M0 | A 10/6/4 | 0.2660 | 0.5092 | +0.2432 | 5/5 |
| CiteSeer | M0 | D random+2hop | 0.3233 | 0.5328 | +0.2095 | 5/5 |
| CiteSeer | RAW_SET | A | 0.3237 | 0.5242 | +0.2005 | 5/5 |
| CiteSeer | RAW_SET | D | 0.3820 | 0.5655 | +0.1834 | 5/5 |
| Cora | M0 | A | 0.2753 | 0.4335 | +0.1583 | 5/5 |
| Cora | M0 | D | 0.3980 | 0.5137 | +0.1157 | 5/5 |
| Cora | RAW_SET | A | 0.2852 | 0.4374 | +0.1522 | 5/5 |
| Cora | RAW_SET | D | 0.4205 | 0.5293 | +0.1087 | 5/5 |
| PubMed | M0 | A | 0.3478 | 0.6054 | +0.2576 | 5/5 |
| PubMed | M0 | D | 0.4394 | 0.6213 | +0.1819 | 5/5 |
| CiteSeer | RESP_SET | A | 0.2767 | 0.5141 | +0.2374 | 3/3 |
| Cora | RESP_SET | A | 0.2841 | 0.4276 | +0.1436 | 3/3 |

Random and hard pools: ΔMRR = 0.0000, touched = 0.00 for every host/dataset.
Full tables, AP/AUC, CIs and all five pools are in `RESULTS_TABLES.md` and
`LCN_FINAL.json`.

## Controls

- **Bucket permutation**: LCN gain disappears when CN bucket labels are permuted
  within a query (CiteSeer M0 A raw 0.271 → LCN 0.526 → perm 0.270; Cora M0 A
  raw 0.277 → LCN 0.450 → perm 0.285).
- **No gate (`lambda=1`)**: hurts random pools (CiteSeer M0 0.790→0.495), so the
  diversity gate is essential.
- **Mixed-negative training**: training on the A composition raises A MRR to
  0.538/0.533 (CiteSeer/Cora) but collapses random MRR to 0.647/0.603 and is
  worse than LCN on the natural D pool (0.508 vs 0.533; 0.492 vs 0.514).
- **Heuristics**: LCN gives small gains for AA/RA and no within-bucket signal
  for CN; learned hosts benefit most because their bucket offsets are larger.
- **5 seeds** for M0/RAW_SET; RESP_SET 3 seeds; per-query bootstrap CIs exclude
  zero in all model/mixed-pool cells.

## Q2 assessment

- **Strengths:** very large, consistent effect; model-agnostic and zero-cost;
  exact no-harm on standard pools; strong controls; clear fixed-effects
  mechanism; 3 datasets and 3 hosts; natural mixed pool.
- **Weaknesses / risks:** the method is simple and post-hoc; Q2 novelty is
  moderate (hard-negative evaluation, calibration, and local normalization have
  prior art); mixed pools are constructed (label-blind) rather than an official
  benchmark; validation-only, no test; false negatives in mixed pools possible.
- **Positioning:** a Q2 empirical methods/evaluation paper:
  *"Local Competition Normalization for Link Prediction on Mixed-Difficulty
  Candidate Sets."*  The contribution is the candidate-set-conditioned,
  structural-diversity-gated normalization plus the mixed-difficulty evaluation
  insight, not a new GNN or SOTA claim.
- **Nearest prior art to cite/disclose:** HeaRT hard negatives (NeurIPS 2023),
  degree-bias audit (2024), LPShift (KDD 2025), IN-N-OUT calibration (2024),
  conformal link prediction (2023-2024), CascadER reranking (AKBC 2022),
  group/Mondrian calibration.  LCN is not the first calibration/reranking
  method; its delta is the structural-bucket, non-monotone local competition
  rule with a no-harm gate.

## Files

| File | Content |
|---|---|
| `LCN_METHOD.md` | formal method, no-harm argument, pseudo-code, protocol |
| `RESULTS_TABLES.md` | main table, CIs, controls, baselines, ablations |
| `LCN_FINAL.json` | per-seed metrics, tau sensitivity, bootstrap CIs |
| `MIXHN_BASELINE.json` | mixed-negative training baseline |
| `PAPER_PLAN.md` | manuscript plan, experiments, limitations, test plan |

## Next

1. Write the LCN manuscript around the mixed-difficulty protocol and the
   no-harm gate; use the 44 audit as motivation and the 2x2/RA-RESP as
   secondary analysis.
2. Prepare figures: CN saturation, raw vs within-bucket rank, LCN gain by
   pool/host, permutation and training baselines.
3. Test evidence: obtain explicit bounded authorization before opening any
   test array; otherwise submit validation-only with the stated boundary.
