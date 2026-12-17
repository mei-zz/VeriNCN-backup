# ASNC — Adaptive Structural Null Calibration

Validation-only work note.  No test array has been opened.

## Problem

Link-prediction scores are not comparable across structural strata.  A candidate
with many common neighbours (CN) tends to receive a different score scale than a
CN=0 candidate, even when the model is otherwise well trained.  On random-negative
pools almost every negative is CN=0, so this miscalibration is invisible.  On
mixed hard-negative pools (A–E), positives and negatives occupy different CN
strata, and a model can rank a structurally easy negative above a structurally
hard positive.  The failure is a *calibration* failure, not a representation
failure: the same host ranks the positive correctly inside its own stratum.

## Method

For a query with candidate set `C = {positive} ∪ negatives`:

1. Compute CN on the training graph (validation/test edges absent).
2. Bucket each candidate: `b ∈ {0, 1, ≥2}`.
3. Let `d = 1 - max_b |C_b| / |C|` (candidate diversity).
4. Reject the query if `d < 0.20`; reject the pool if the fraction of candidates
   with `CN ≥ 1` is below `0.25` (random-negative screen).
5. On the remaining queries, evaluate three zero-retraining transforms by
   cross-fitted inner CV (4 inner folds inside each of 5 outer folds):
   - **no-op** (raw score);
   - **null-mean**: subtract the per-bucket mean of reference negatives taken
     from *other* calibration queries;
   - **null-CDF**: map each score to its mid-percentile in the per-bucket
     distribution of reference negatives from other calibration queries.
6. Choose the transform with the largest mean inner-CV MRR gain.  If the best
   gain is ≤ 0, leave the held-out fold untouched.  Otherwise fit the chosen
   transform on the outer calibration folds and apply it to the held-out fold.
   (Per-fold decisions are pooled in the reported `applied`/`votes` columns.)

The references are known non-edges (candidate negatives) and carry no positive
labels.  The only labels used are the positives of calibration queries that are
disjoint from the query being transformed; this is the same cross-fitting
discipline as a held-out calibration set.  Nothing is trained, and no host
parameter is updated.

## Why the gate is not optional

Unconditional structural calibration is unsafe.  On Amazon Photo the host already
places 92% of positives in the `CN ≥ 2` bucket and ranks them well; applying the
CDF anyway raises lower-bucket negatives above those positives and drops MRR from
0.814 to 0.642.  On Coauthor CS the same fixed transform drops 0.480 to 0.438.
The CV gate turns both cases into exact identity and preserves the raw scores.
On CiteSeer/Cora/PubMed the gate validates and the transform yields +0.17 to
+0.50 MRR.  This conditional behaviour is the method's safety property, not a
post-hoc exclusion.

## Relation to LCN

Local Competition Normalization (per-query bucket-mean subtraction) is the
local, label-free special case of the same structural null idea.  It was the
starting point of this work and is retained as an ablation (`LCN` column in
T3).  On Coauthor-CS pool A it is the only transform that helps (+0.023 MRR),
but it harms Amazon Photo A (0.814 → 0.800) and Coauthor-CS D (0.572 → 0.561),
and its per-query mean is estimated from only ~21 candidates.  The final method
therefore calibrates against cross-query null references rather than the query's
own candidate mean; LCN is reported as a diagnostic, not as the selected
transform.

## What the gate is and is not

The gate is **calibration-supervised**, not unsupervised: it uses the known
positives of calibration queries that are disjoint from the query being
transformed.  It answers "does this transform improve held-out calibration
queries?" and is therefore a model-selection step, not a label-free detector.
The pool/diversity screens are label-free; the inner-CV gain is not.  The method
never uses the held-out query's label, and no host parameter is updated.

The no-harm property is empirical, established on the random pool, the
CN-matched hard pool, and the four hosts/datasets where calibration does not
validate.  It is not a theorem.

## Hyperparameters

- Buckets: CN 0 / 1 / ≥2 (fixed a priori; 2/3/4-bucket variants are reported in
  the ablation).
- Pool screen: `p_hard ≥ 0.25`.
- Query screen: `d ≥ 0.20`.
- Outer folds: 5; inner folds: 4; decision threshold on mean gain: 0.
- No dataset-specific tuning.

## Scope

The method is a post-processor.  It requires the candidate lists (standard in
link-prediction evaluation) and a set of known non-edges for the structural
reference.  It does not create evidence that the host lacks; it removes a
structural offset that prevents existing evidence from being compared across
strata.
