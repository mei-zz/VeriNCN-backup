# Candidate 1 Stage 0 — frozen-router interaction absorption audit

**Purpose:** a label-blind, kill-only feasibility probe for pairwise products of the frozen DSR expert logits. This is not predictive evaluation, candidate selection by labels, or evidence of an I3 gain.

## Frozen candidate

For the frozen DSR branches (R,G,P), compute each raw scalar residual logit (r_k(u,v)). Standardize each logit across unique, training-visible candidate keys and apply `tanh`:

\[
z_k=\tanh((r_k-\mu_k)/\sigma_k),\qquad
q=[z_Rz_G,z_Rz_P,z_Gz_P].
\]

The proposed residual is a three-parameter linear term (\beta^Tq). The frozen DSR score is the NCNC host score plus the candidate-context softmax-weighted sum of (r_R,r_G,r_P). No architecture or historical model is changed.

## Population and artifacts

- Datasets: Cora, PubMed, CiteSeer.
- Checkpoint: fixed final-epoch seed-0 full DSR (`B6` in the paper campaign; underlying frozen runner arm `A6`).
- Query population: unique keys from each dataset's existing **training-only** feature cache. No validation/test key or label is loaded.
- Structural and router inputs: cached training features/context only, both constructed from the training-visible graph with per-candidate masking under the frozen V32 protocol.
- The existing checkpoint was trained on the same training graph and includes training labels in its optimization history. Therefore this is an in-sample *representation-geometry diagnostic*. Its outputs are used only to measure algebraic support/absorption, never predictive performance.
- Input loader reads only `x` and `train` from the sealed dataset archive. It returns no validation or test fields. No result/metric files, validation score arrays, or test artifacts are opened.

## Analysis frozen before execution

1. Extract the three frozen branch logits, six-dimensional router context, router weights, NCNC host score, and M3 score in inference mode.
2. Verify finite values and endpoint-swap invariance on a deterministic sample.
3. Report each product's standard deviation, distinct-value fraction, pairwise correlations, and its relation to context and M3 score.
4. For each product, estimate an out-of-fold residual after a fixed degree-2 polynomial ridge surrogate of the six context values plus the M3 score. Folds are assigned deterministically from candidate keys; all scaling and regression fitting are fold-local. This is a label-free absorption diagnostic, not a conditional-independence test.
5. Report raw variance, out-of-fold residual MSE/variance, and fold-level values. No threshold is used to claim performance or novelty. The only hard numerical kill condition is that all three products are constant to numerical precision on every dataset; otherwise the report proceeds to scientific review.

## Decision boundary

- A constant/degenerate product family kills this parameterization before training.
- Nonconstant products and nonzero residuals establish only that the proposed features are available and not reconstructed by this particular fixed surrogate.
- A pass does **not** establish label relevance, out-of-sample benefit, mechanism support, or novelty. It can only justify considering a separately preregistered fresh train-derived Stage 1.
- Prior-art risk remains high because explicit pairwise products are standard second-order interactions (including polynomial and factorization-machine decoders) and the project already contains other bilinear interactions.

## Access restrictions

No training; no validation or test access; no historical test metrics; no changes to I1, I2, checkpoints, cached features, or prior outputs. New files and logs belong only in this task directory.
