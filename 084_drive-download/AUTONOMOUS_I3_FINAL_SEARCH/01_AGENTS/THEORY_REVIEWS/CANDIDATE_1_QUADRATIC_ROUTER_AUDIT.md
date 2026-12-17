# Candidate 1 Audit — Quadratic Interaction of Frozen M3 Expert Scores

**Status:** method/feasibility audit only; no training or prediction experiment run.  
**Frozen model:** M3 = NCNC host plus R/G/P scalar experts and a six-input softmax router.  
**Historical test arrays/labels/predictions:** not opened or used.

## Finding

The distinction is **exact at the model-function level**, conditional on a fixed router context and M3 score, for any nonzero cross-term coefficient and any finite softmax weights, provided the expert-score tuple can vary on that conditional fiber. It is **not established empirically** that such variation occurs with useful mass in held-out candidate rows: the expert outputs may be nearly determined by the router context/current score, collapsed, or highly correlated. Candidate 1 is therefore a valid algebraic decoder hypothesis, not yet a validated innovation or an automatic training go.

M3 has score

`S(c,r,h) = h + α(c)ᵀr`, with `α(c)=softmax(g(c))`, `r=(r_R,r_G,r_P)`, and host score `h=s_NCNC`.

The proposed addition is `q(r)=Σ_{i<j} β_ij z_i z_j`, `z_i=tanh((r_i−μ_i)/σ_i)`, with training-occurrence-only `μ_i` and positive `σ_i`. At fixed context `c`, the router weights are fixed. A nonzero pair coefficient cannot, over the full expert-score input domain, be represented by the current affine convex mixture plus a fixed host score: the mixture is constant on a two-dimensional affine fiber, while the product changes on that fiber. Since a nondegenerate softmax has all `α_i>0`, this holds for any active pair coefficient.

### Exact two-row witness

Choose any active pair `(i,j)` with `β_ij≠0`, keep context and host `h` fixed, and define two expert-logit rows:

- Row A: `r_k=μ_k` for all k, so `z=(0,0,0)` and `S_A=h+αᵀμ`.
- Row B: `r_i=μ_i+t`, `r_j=μ_j−(α_i/α_j)t`, and `r_k=μ_k` otherwise, for any finite `t≠0`.

Then `αᵀr_B=αᵀr_A`, so `S_B=S_A` exactly, while

`q_B−q_A = β_ij tanh(t/σ_i) tanh(−α_i t/(α_j σ_j)) ≠ 0`.

All other cross terms vanish because the third standardized score is zero. This gives the same router context and M3 score but different proposed corrections. The expert scores required are finite because `σ_i,σ_j>0`; the tanh outputs lie in `(-1,1)`. This proves strict function-class enlargement relative to the frozen convex score. It does **not** prove that such paired rows occur in Cora/PubMed/CiteSeer or improve ranking. On finite real-valued candidate rows, exact `(c,S_M3)` collisions may be absent; a cross-fitted surrogate estimates empirical absorption under its chosen function class and is not an exact conditional-independence test.

## Symmetry, masking, and control validity

The formula is symmetric in the undirected candidate endpoints if every branch logit `r_R,r_G,r_P` and router context `c` is itself endpoint-symmetric, as the frozen implementation specifies. Node relabeling leaves the score unchanged when the frozen graph encoder/branches are permutation-equivariant and pair readout is symmetric; the new decoder introduces no node IDs. Use target-masked training-visible graph inputs for every scored pair, although R/G/P are already candidate-masked upstream. Check finite transforms, positive train-only scales, endpoint swap equality and the toy witness above.

For a later supervised comparison, keep the entire M3 checkpoint frozen and train only the three `β` values. Compare at equal three-parameter budget:

1. M3 unchanged;
2. M3 plus off-diagonal products;
3. M3 plus centered diagonal terms `Σδ_i(z_i²−E_train[z_i²])`;
4. M3 plus affine recalibration `Σa_i z_i`;
5. M3 plus a predeclared candidate-correspondence-shuffled correction;
6. a duplicate-score/capacity control if it can be defined without changing the M3 score path.

The diagonal and affine controls are important: a gain over M3 alone could reflect generic scalar recalibration or extra nonlinear capacity. A shuffle must preserve the correction marginal while breaking its candidate correspondence; it must not silently alter training labels or the frozen host. The proposal's **exact** degree/context/M3-score shuffle strata are generally unusable because continuous context and score values will mostly be unique. Replace them with fixed coarse bins or nearest-neighbor matched strata defined from label-free train-only scales, report the eligible fraction, and do not describe that approximate control as exact conditional matching.

There is also a stacking issue for a future fit: if the frozen M3 checkpoint was trained on the same positive/negative target pairs used to fit `β`, its expert outputs are in-sample and can leak target-specific fit into the decoder. A clean predictive experiment needs out-of-target M3 scores for decoder fitting—e.g. a disjoint decoder-fit partition scored by a base M3 trained only on a separate inner-train partition, with a fresh confirmation partition; or cross-fitted base-M3 predictions. Keeping the **architecture** frozen is compatible with refitting the base weights under this split. Keeping the old full-training checkpoint frozen is not enough to make fresh inner splits out-of-sample.

## Label-blind Stage 0 without target reuse

A new split carved out of the old M3 training-positive pool is **not** a safe Stage 0 candidate pool: the original checkpoint already trained on those positive targets, and may also have trained on some sampled nonedges. Reusing those scores risks in-sample absorption diagnostics.

A bounded, no-label Stage 0 is possible only on candidate pairs known to be outside M3's complete training-target schedule:

1. Freeze the exact archived M3 checkpoint, training-positive pair IDs, all scheduled/drawn training-negative pair IDs, router-context scalers, and expert-score scalers. Do not read labels for the audit population.
2. Use only a pre-existing **non-test, model-held-out** candidate-key pool (the original validation candidate IDs are eligible only if their key set is verified disjoint from every M3 training target). Immediately union positive/negative key sources if separate and discard class membership; never load validation labels, metrics, or historical test artifacts. If disjointness cannot be verified from train and validation **keys alone**, stop. Because this pool has been inspected in prior work, the result is only a score-geometry diagnostic, not fresh confirmation.
3. Run frozen inference, collecting `r`, `c`, `α(c)`, host score `h`, and `S_M3`. Candidate target edges must be absent from the inference graph; assert target masking and verify candidate IDs do not occur in the model's train-positive or train-negative pair schedule.
4. Apply only frozen train-occurrence `μ,σ`; do not refit the M3 model. Hash-partition candidate IDs into folds. For each product `z_i z_j`, fit a predeclared, label-free cross-fitted surrogate using `(c,S_M3)` as primary predictors. Also run a stricter absorption sensitivity using `(c,h,d)`, where `h=s_NCNC` and `d=αᵀr=S_M3−h`; this checks whether products are merely a nonlinear recalibration of the routed residual/host decomposition. Report held-out residual variance divided by raw variance, cross-fitted R², and the fraction of rows with residual magnitude above a frozen numerical threshold for both conditioning sets. Do not select surrogate family, bandwidth, bins, or thresholds using link labels.
5. Keep the proposed screening cutoffs explicit: stop if every product retains <10% of raw variance after conditioning, or if <25% of candidate rows have nontrivial residual variation. Also report sensitivity to one fixed linear/spline surrogate pair because an estimated residual is model-class-dependent; passing is not proof of predictive value.
6. For the correspondence diagnostic, permute cross-fitted residual corrections only within fixed coarse `(c,S_M3)` strata, preserving the residual marginal inside each stratum and leaving the original `S_M3` as the base score. Require ≥25% of eligible rows to change correction; report the eligible denominator. Exact conditioning on continuous values is usually impossible. Do not tune strata after seeing the result.
7. A synthetic AND-type label-free score-table unit test can verify the implementation distinction, but it is an algebraic test only and says nothing about the real graph distribution.

If the project requires a **fresh train-derived** discovery split rather than a legacy held-out validation-key diagnostic, there is no way to obtain clean frozen-M3 logits for that split without changing the old model's training exposure. A new inner-train M3 fit or cross-fitting is required. That would be a later authorized training protocol, not this Stage 0. Do not touch the historical test candidate set to make the disjointness check easier.

## Feasibility and interpretation

Scoring cost for `q` is three products and additions per pair, `O(1)` beyond frozen M3 inference; fitting three small surrogates is negligible relative to inference. Structural availability is 100% only in the narrow sense that M3 emits three scalar branch scores for each scored pair. **Identifiability coverage is unknown** until the held-out score audit. A zero or tiny residual can make the new decoder functionally redundant on the observed support even though the global function-class distinction is exact. The stricter `(c,h,d)` residual tests a narrower claim than recoverability from the current scalar `S_M3` alone.

This is a standard second-order/polynomial interaction over expert outputs, with high prior-art overlap (factorization machines and bilinear decoders); the original DCDLP also uses a degree×CN bilinear interaction. Any eventual claim should be an empirical decoder-specific inductive bias, not a new graph statistic, independent structural information source, or general routing principle.

**Recommendation:** permit only the label-blind, held-out score-geometry Stage 0 if its candidate keys can be proven outside M3's training targets without reading test artifacts. Do not start a fit from the current evidence. If no such candidate pool exists, restrict Stage 0 to the synthetic algebraic witness and defer empirical identifiability until an authorized cross-fitted M3 protocol.

## Source references

- `AUTONOMOUS_I3_FINAL_SEARCH/01_AGENTS/IDEATION_REPORTS/IDEA_PROPOSALS.md` — Candidate 1 definition and proposed Stage 0 gates.
- `PAPER_PREP/R_HSPE_DSR_MANUSCRIPT_V2/DSR_METHOD_SOURCE_AUDIT.md` — authoritative M3 expert, context, softmax and score definitions.
- `HYPERGRAPH_RESEARCH/DSR_V32/scripts/run32.py` — target-masked context, train/validation separation, fixed negative schedule and model-scoring protocol.

## Provenance note

During this audit, a broad repository text search incidentally surfaced stored test-metric lines from the manuscript. No test arrays, labels, predictions, or per-example test outputs were opened; those metrics were not used in this analysis. The incident was reported to the coordinating agent. This addendum uses only the proposal text and M3 source/method definitions.



