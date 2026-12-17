# CHRI V18 — Innovation 2

STATE: COMPLETE
FINAL_INNOVATION_2_STATUS: CHRI_KILL
REASON: CHRI_TRANSFER_WEAK: strict dual-dataset Phase A gate failed; no rescue or test.

## Definitions

Z = [frozen NCNC logit and 256d root decoder representation, P_u, P_v]. C is absorbed by the NCNC candidate-conditioned representation. Each P is mean/max pooling of the SAME shared two-layer hyperedge encoder, independently applied to its target-masked incident hyperedge set.

R_CAT = mean/max pooling of MLP([z_e+z_f, |z_e-z_f|, z_e*z_f]) over all pairs e in Eu, f in Ev. B/C never enter this encoder; no interaction pairs are truncated. This is a generic prior-art-style phenomenon probe.

The backbone is frozen at its existing seed-paired V17.4 fixed-final-10 checkpoint. Phase A/B epochs count auxiliary-predictor learning (5/10), not additional NCNC tuning. All arms share that same backbone, canonical candidates, training negatives, permutations, optimizer batches, and decoder initialization.

PRIMARY: ordinary binary log loss over the frozen 1:20 validation candidate population. Delta_CE = CE(control)-CE(true). Positive is improvement. This is finite-model predictive evidence, not exact conditional mutual information.

## 1. CHRI hypothesis

CHRI_KILL. CHRI_TRANSFER_WEAK: strict dual-dataset Phase A gate failed; no rescue or test.

## 2–4. Exact controls, relation, and measured gains

| Stage | Dataset | Contrast | Delta CE mean | Delta MRR mean | CE wins |
|---|---|---|---:|---:|---:|
| A | cora | true_vs_Z | 0.001620743771 | 0.001084908262 | 3/3 |
| A | cora | true_vs_shuffle | 0.001093210827 | -0.001092679842 | 3/3 |
| A | cora | true_vs_null | 0.0008062171318 | 0.0005030439916 | 2/3 |
| A | pubmed | true_vs_Z | 0.002672529639 | 0.00325391783 | 1/3 |
| A | pubmed | true_vs_shuffle | 0.003413044134 | 0.002613708035 | 3/3 |
| A | pubmed | true_vs_null | 0.002079033301 | 0.003212721895 | 1/3 |

## 5. True versus matched shuffle

See the paired contrasts above and per-seed learned-R marginal diagnostics. Matching uses only training donors and unlabeled training-fitted Z normalization/PCA. The finite-neighbor approximation does not guarantee exact conditional marginals.

## 6. Degree/motif matched diagnostic

{'state': 'NOT_RUN', 'reason': 'CHRI_TRANSFER_WEAK: strict dual-dataset Phase A gate failed; no rescue or test.', 'prerequisite_final_decision': 'CHRI_KILL'}

## 7. CRIB versus generic relation

NOT_RUN.

## 8. Complementarity with FINAL_FROZEN R-HSPE

I2_COMPLEMENT_TO_I1: NOT_RUN

## 9. Citeseer

NOT_RUN. CHRI_TRANSFER_WEAK: strict dual-dataset Phase A gate failed; no rescue or test.

## 10. Innovation 2 status

CHRI_KILL

## Test

NOT_RUN: CHRI_TRANSFER_WEAK: strict dual-dataset Phase A gate failed; no rescue or test.

## Conditional relation support diagnostic

NOT_RUN: CHRI_TRANSFER_WEAK: strict dual-dataset Phase A gate failed; no rescue or test.

Innovation 1 remains FINAL_FROZEN (75 parameters; CONTEXT_DRIVEN; size causal claim NOT_SUPPORTED). Innovation 3 is not started.
