# Protocol: saturation-aware hard-negative audit

## Data and host

- Canonical citation inputs: `DATASETS/citation/{citeseer,cora,pubmed}.npz`
  with `x`, `train`, `valid_pos`, `valid_neg`; no test arrays.
- Legacy host: archived NCNC + R-HSPE + DSR with the exact 40-runner training
  loop; 40's negative schedule; 100 epochs; validation only.
- Controlled host: self-contained NCN-style 2-layer GCN + pair MLP
  (`experiments/resp_hn_harness.py`); shared across M0 / RESP_SET / RAW_SET;
  100 epochs; 3 optimizer seeds; same data/splits.

## Random-negative validation

The archived canonical validation pool: one query per positive, 20 fixed
negatives per query.  CiteSeer 227 queries, Cora 263, PubMed 2,216.  This pool
is the "random" pool in every table.

## Structure-matched hard-negative pool

For each dataset:

1. Build the undirected training graph and its common-neighbour matrix.
2. Sample candidate non-edges from the training-graph complement; exclude all
   training edges, validation positives, and validation negatives.
3. For each validation positive, sample 20 negatives matched on
   `(CN bucket, min endpoint degree bucket, degree-difference bucket)`; use the
   exact bucket when available, then a CN-only fallback, then random fallback.
4. No model score or label enters the sampler.  The pool is saved as
   `experiments/hard_pool_{ds}.npz` with positives, negatives, and metadata.

Observed CN means confirm the match: positive / random / hard =
0.551/0.0035/0.550 (CiteSeer), 0.639/0.0089/0.620 (Cora),
0.664/0.0024/0.641 (PubMed).

## Difficulty-stratified pool

To analyze where methods differ, a fixed pool is built with target counts per
query: 10 negatives with CN=0, 6 with CN=1, 4 with CN>=2, sampled from the same
training non-edge pool, with fallback filling.  The bucket labels are saved in
`experiments/strata_pool_{ds}.npz`.  Per-stratum MRR ranks the positive only
against the negatives in that bucket for queries where the bucket is non-empty;
AP/AUC are pooled descriptively over those queries.  The stratum assignment is
based on negative structure only, never on model scores.

## Metrics

- Per-query rank of the positive among its negatives; MRR = mean reciprocal rank.
- Hits@10 / Hits@20.
- Pooled AP and AUC over all positive/negative scores.
- CE (logistic loss) as a calibration-oriented secondary metric.
- Paired seed deltas and exact sign counts; per-query bootstrap CIs (resample
  queries with replacement, keep the 20 negatives) for paired MRR differences.
- All adverse results are retained.  Three to five optimizer seeds are
  optimization repeats, not independent graphs.

## Controls

- M0: same host, no response head.
- RESP_SET: response-deletion token set encoder (1,169 params).
- RAW_SET: same set architecture/parameters, raw cross/own cosine input instead
  of Δq/Δb.  This is the key matched-capacity control.
- RA-RESP: RESP_SET plus a pairwise positive-negative ranking term in training;
  rank weights 0.5 and 1.0 reported separately.
- Heuristics: CN, AA, RA on the same pools.

## Integrity

- No test array is read or scored.  The archive's test tables belong to the old
  33-parameter L3 and are not reused.
- Validation selection/exploration history is disclosed: the CiteSeer protocol
  was selected after earlier L3 exploration; the paper must report this as a
  limitation and use the hard/strata pools as an out-of-protocol check.
- The controlled host is a reimplementation; absolute numbers differ from the
  legacy host, so comparisons are within-host, not cross-host.
