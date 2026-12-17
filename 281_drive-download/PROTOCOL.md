# CLASSICAL_TEST_20261018 — CN / AA / RA test

Date: 2026-10-18. Status: authorized, deterministic, one pass.

## Scope

- Methods: CN (common neighbors), AA (Adamic–Adar), RA (resource allocation).
- Datasets: Cora, PubMed, CiteSeer; canonical test candidates (1 positive + 20 fixed negatives).
- Features: training adjacency only; no test labels in feature construction.
- One deterministic score per query; no seeds, training, tuning or calibration.
- Test set is reused; the original model test tables are unchanged.
- No new split, no candidate changes, no model selection.

## Procedure

1. Load the canonical test arrays and training edges with the frozen formal input loader.
2. Verify the test positive/negative hashes against the original formal test result.
3. Build the undirected training adjacency; compute CN, AA, RA exactly as in the archived validation implementation:
   - CN = A·A;
   - AA = A·diag(1/log(max(deg,2)))·A;
   - RA = A·diag(1/max(deg,1))·A.
4. Score the positive and 20 negative candidates; compute MRR, Hits@10, Hits@20, AUC, AP, and a raw-score logistic CE. The CE is not a calibrated probability; it is reported for consistency with the archived classical validation table and must be labeled as such.
5. Report all three methods on all three datasets; no result-dependent selection.

## Boundaries

- Deterministic heuristics have no optimization seeds; no SD across seeds.
- Test reuse: this is not a fresh blind holdout.
- The graph is the training-visible adjacency; no test-edge information is used for scores.
- The raw-score CE is not comparable to the calibrated logit CE of the learned models in a strict probabilistic sense.

## Stop conditions

- Test input hash mismatch or missing authorization marker: stop.
- Non-finite score: stop.
- No automatic extension to other heuristics or learned baselines.
