# Independent-reference transfer and reference budget

Question: does ASNC need the evaluated candidate pool's negatives as its null
reference?

Setup: evaluate on the mixed pools A/B/D (20 negatives per query) and calibrate
with references from the **separately built CN/degree-matched hard pool**
(20 negatives per query, constructed independently of A–E).  References come
from other calibration queries exactly as in the main method.  Budget = number
of reference negatives used per calibration query; the hard pool is randomly
permuted per query before truncation.  5 outer / 4 inner folds, M0 host, 5 seeds.
No test arrays.

| dataset | pool | raw | refs=5 | refs=10 | refs=20 |
|---|---|---:|---:|---:|---:|
| CiteSeer | A 10/6/4 | 0.2660 | 0.5628 | 0.5659 | 0.5635 |
| CiteSeer | B 5/5/10 | 0.1882 | 0.6042 | 0.6047 | 0.6042 |
| CiteSeer | D random+2hop | 0.3233 | 0.5599 | 0.5603 | 0.5645 |
| Cora | A | 0.2753 | 0.5368 | 0.5431 | 0.5463 |
| Cora | B | 0.1820 | 0.5787 | 0.5795 | 0.5777 |
| Cora | D | 0.3980 | 0.5287 | 0.5279 | 0.5326 |
| PubMed | A | 0.3478 | 0.7350 | 0.7350 | 0.7354 |
| PubMed | B | 0.2313 | 0.7495 | 0.7494 | 0.7485 |
| PubMed | D | 0.4394 | 0.7297 | 0.7302 | 0.7309 |

## Findings

1. **Gains transfer.** The independent hard-pool references reproduce the
   in-pool gains: +0.13 to +0.52 MRR, with every cell positive.
2. **Budget is negligible.** Five reference negatives per calibration query are
   enough; 5 → 20 changes MRR by ≤0.010 (max 0.0095) in every cell.  The method does not
   need a large null bank.
3. **Not the evaluated negatives.** Because the reference pool and the
   evaluation pool are different samples of known non-edges, the gains are not
   an artifact of reusing the candidate negatives.

Combined with the half-split check (`HOLDOUT_REFS.json`), this addresses the
strongest reviewer objection to the calibration protocol.  A fully independent
deployment sampler (CN-stratified non-edges from the training graph) is a
straightforward substitute for the hard pool and is the recommended production
variant.
