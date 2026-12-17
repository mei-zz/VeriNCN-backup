# Candidate 1 Stage 0 Decision

**Workspace:** DCDLP-main  
**Scope:** label-blind review of `03_STAGE0/CANDIDATE1_ABSORPTION_PARTIAL.json` and its frozen protocol. No training, validation/test access, or historical-result review was performed for this addendum.

## Decision

**Do not advance Candidate 1 as Innovation 3 to Stage 1 under the current mission gate.** Close this proposal as a prospective I3 candidate. The Stage 0 data do not establish predictive value, and the narrow operator is a standard second-order interaction over existing scalar scores with high prior-art overlap. A separately authorized, explicitly non-novel decoder-capacity ablation could study it as an ordinary model variant; that would not reopen the I3 search or justify an innovation claim.

This decision is **not** a claim that the interaction is algebraically identical to frozen M3, nor that all such interactions cannot help prediction. It is a gate decision based on the weak empirical residual geometry, the in-sample nature of the available score population, and the absence of a defensible novelty boundary beyond a particular application of a familiar quadratic decoder.

## 1. Algebraic function-class expansion

For standardized expert outputs `z=(z_R,z_G,z_P)`, the proposed correction is

`q(z) = β_RG z_R z_G + β_RP z_R z_P + β_GP z_G z_P`.

This adds off-diagonal quadratic terms to M3’s context-conditioned additive mixture. As established in the prior theory audit, if expert scores can vary along a fixed-context, fixed-M3-score fiber, a nonzero cross-term can distinguish rows that M3’s frozen scalar output cannot. That is a conditional function-class distinction, not a proof that such fibers occur with useful mass in these datasets. It does not establish independent structural information or a new general decoder principle.

## 2. Empirical residual geometry

All nine reported products are nonconstant (`fraction |product| > 1e-3 = 1.0`), and the endpoint-swap errors are exactly zero for the three branch scores and router weights in all three datasets. However, the fixed degree-2 ridge surrogate of the six router-context coordinates plus M3 score explains almost all product variance:

| Dataset | `z_R z_G` residual variance / raw | `z_R z_P` residual variance / raw | `z_G z_P` residual variance / raw |
|---|---:|---:|---:|
| Cora | 2.826% | 1.061% | 0.896% |
| PubMed | 1.898% | 1.100% | 0.941% |
| CiteSeer | 1.098% | 0.142% | 0.135% |

These are residuals from a particular cross-fitted surrogate, not exact conditional-independence tests. The products retain measurable variance, but only a small fraction remains after this context/score approximation. The protocol’s JSON labels the result partial and reports train-only candidate keys. It also explicitly records that the frozen M3 checkpoint was trained using the same training graph/labels; therefore the five folds hold out rows only for the **surrogate**, not for the M3 model. This is in-sample representation geometry, even though the audit itself loaded no candidate labels. It cannot establish held-out identifiability.

The earlier ideation note proposed 10%/25% feasibility cutoffs, but the executed `CANDIDATE1_ABSORPTION_PROTOCOL.md` explicitly changed the sole hard kill condition to products being numerically constant. Thus the ratios above should **not** be retroactively reported as a preregistered formal gate failure. The candidate passes that narrow non-constancy check. The JSON does not report the fraction of candidates with residuals above a frozen nontriviality threshold, so the proposed 25% criterion is not assessable. Neither point supplies a reason to advance it: non-constancy is only feature availability, and the available residuals are both small and in-sample.

## 3. Prior-art boundary

The proposed operator is the three pairwise products of three existing scalar expert logits followed by a linear readout: a fixed, low-dimensional second-order/polynomial interaction. Factorization Machines are direct foundational prior art for pairwise feature products ([Rendle, ICDM 2010](https://doi.org/10.1109/ICDM.2010.127)); bilinear interaction decoders and the repository’s own degree–common-neighbor interaction further narrow any novelty claim. Frozen DSR already supplies candidate-conditioned mixture weights. The only defensible distinction currently identified is the **application** of cross-expert score products to frozen R/G/P residual experts in this particular pipeline. That is an implementation-specific hypothesis, not a sufficiently distinct I3 mechanism on its own.

## 4. Predictive evidence

**None.** The Stage 0 protocol loads no candidate labels, validation arrays, or test arrays and runs no optimization. It reports no CE, MRR, Hits, AUC, paired contrast, or confirmation result. Product variance, surrogate residuals, and exact swap symmetry are diagnostics only. They must not be described as gains, ranking signal, or mechanism support.

## Gate conclusion

The results do not show algebraic equivalence to M3, but they do show that the proposed terms are largely predictable from the existing context and score under the chosen surrogate on the inspected training population. Since this is not model-held-out evidence, and since the candidate remains a generic quadratic score interaction with substantial prior-art overlap, a Stage 1 run would primarily be a test of ordinary decoder capacity rather than a well-bounded third innovation. **Reject before Stage 1 under the current I3 mission gate; do not train or open validation/test for this candidate.**

### Basis files

- `03_STAGE0/CANDIDATE1_ABSORPTION_PARTIAL.json`
- `03_STAGE0/CANDIDATE1_ABSORPTION_PROTOCOL.md`
- `01_AGENTS/IDEATION_REPORTS/IDEA_PROPOSALS.md`
- `01_AGENTS/THEORY_REVIEWS/CANDIDATE_1_QUADRATIC_ROUTER_AUDIT.md`
- `00_STATE/FROZEN_METHODS.md`
