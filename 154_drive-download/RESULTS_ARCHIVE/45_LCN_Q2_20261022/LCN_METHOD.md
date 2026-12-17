# Local Competition Normalization (LCN) — method note (2026-10-22)

## Problem

Standard link-prediction evaluation ranks a positive against random non-edges.
Those negatives are structurally trivial: on CiteSeer/Cora/PubMed, positives
have mean common-neighbour count 0.55/0.64/0.66 while random negatives have
0.0035/0.0089/0.0024.  In a **mixed-difficulty candidate set** (e.g., a shortlist
containing random, common-neighbour, and two-hop candidates), a model's global
score is not comparable across structural strata: a candidate's score mixes
link evidence with a stratum-specific difficulty offset.  A monotone per-query
calibration (temperature, global mean/quantile normalization) cannot change
MRR/AP/AUC because it preserves the within-query order.

## Method

For a query with candidate set `C` (positives and negatives treated identically):

1. Assign each candidate `j` a structural difficulty bucket
   `b_j = min(CN_j, 2) in {0,1,2}` (CN computed on the training graph; degree
   buckets are an alternative).
2. Compute the structural diversity of the candidate set
   `d = 1 - max_b |C_b| / |C|`.
3. Apply a diversity gate with fixed threshold `tau = 0.20`:
   `lambda = d if d >= tau else 0`.
4. For each non-empty bucket, subtract its mean score:
   `s'_j = s_j - lambda * mean_{k in C_{b_j}} s_k`.
5. Rank candidates by `s'_j` descending.

No labels, no model parameters, no training, and no validation-tuned quantity.
`tau = 0.20` is fixed a priori; the sensitivity grid (0.05-0.25) is reported.  At this threshold, every random/hard query has `d < tau`, so LCN is the exact identity on those pools.

### No-harm property

- If all candidates fall in one bucket (random-negative pool, CN-matched hard
  pool), `d = 0`, `lambda = 0`, and LCN is the identity transformation; ranks,
  MRR, AP, AUC are unchanged.
- If the pool has low structural diversity (`d < tau`), LCN is exactly identity.
- LCN only changes ranking when the candidate set contains at least two
  sufficiently populated difficulty strata.

### Why it can change ranking

Per-query monotone calibration is rank-preserving.  LCN is **not** monotone:
it subtracts a different offset from each structural bucket, so the relative
order across buckets can change.  This is a within-query fixed-effects
normalization: under an additive model
`s_j = f(link evidence) + g(bucket_j) + noise`, LCN removes `g(bucket_j)` and
ranks by the residual link evidence.

### Algorithm

```
for each query q:
    counts[b] = number of candidates in bucket b
    d = 1 - max(counts)/len(candidates)
    lam = d if d >= 0.20 else 0
    for b in {0,1,2}:
        if counts[b] >= 2:
            s[candidates in b] -= lam * mean(s[candidates in b])
    rank by s
```

Complexity O(|C|) per query; no GPU; applicable to any scorer.

## Experimental protocol

- Pools: canonical random validation; CN/degree-matched hard pool; five fixed
  mixed-difficulty pools (A: 10/6/4, B: 5/5/10, C: 15/3/2, E: 7/7/6, and a
  natural D: 10 random + 10 two-hop).  Pool construction is label-blind and
  excludes training edges and validation pairs.
- Hosts: controlled NCN-style M0, RESP_SET (deletion-response set head),
  RAW_SET (matched raw-cosine set head); AA heuristic.  3 seeds, 100 epochs.
- Metrics: MRR, AP, AUC; per-query bootstrap CIs; seed wins.
- Controls: bucket-label permutation (same bucket sizes, random assignment),
  no gate (`lambda=1`), global mean (monotone, no effect), threshold
  sensitivity, and training on mixed negatives.
- No test array is read.

## Evidence (validation-only)

- 3 datasets, 3 learned hosts, 5 mixed pools: MRR gains +0.06 to +0.34 (5 seeds
  for M0/RAW_SET, 3 for RESP_SET); AP and AUC also improve; every model/pool
  cell wins in every seed, and per-query bootstrap CIs exclude 0.
- Random and CN-matched hard pools: exactly unchanged at `tau=0.20`
  (`touched 0.00`; 5 seeds for M0/RAW_SET, 3 for RESP_SET).
- Natural D pool (random + two-hop): model MRR +0.10 to +0.21.
- Bucket permutation control: the gain disappears when bucket labels are
  permuted; see results table.
- Mixed-negative training baseline: training on the A composition raises A MRR
  to 0.538/0.533 (CiteSeer/Cora) but collapses random MRR to 0.647/0.603 and is
  worse than LCN on the natural D pool (0.508 vs 0.533; 0.492 vs 0.514).  LCN is
  a no-harm alternative, not a proxy for mixed training.

## Boundaries

- LCN is a post-hoc reranking rule, not a new GNN or a new representation.
- It improves mixed-difficulty candidate sets; it does not improve standard
  random-negative evaluation.
- The mixed pools are diagnostic/protocol constructions, not an official
  benchmark; report multiple compositions and the natural D pool.
- Validation-only; no test evidence.  False negatives in hard/two-hop pools
  are possible; pools exclude known validation pairs but cannot exclude unknown
  future links.
- Do not claim first calibration/reranking method; prior art includes
  temperature scaling, conformal link prediction, hard-negative evaluation
  (HeaRT), and degree-bias audits.  The defensible delta is the
  candidate-set-conditioned, structural-diversity-gated local competition rule
  and its no-harm property on homogeneous pools.
