# BPI V31 final report

STATUS: EXECUTED
TASK: BPI_V31
WORKSPACE: DCDLP-main
STRUCTURAL_PRECHECK: FAIL
C4_NONZERO_FRACTION: {"cora": 0.0016295491580662683, "pubmed": 0.010873302389547876}
C4_CHANGE_RATE: {"cora": 0.0001810610175629187, "pubmed": 0.008445074780814852}
PARAMETER_MATCH: NOT_RUN; predeclared225 each arm
CORA_VS_GRAPH_DUP: NOT_RUN
PUBMED_VS_GRAPH_DUP: NOT_RUN
CORA_VS_PBD: NOT_RUN
PUBMED_VS_PBD: NOT_RUN
BPI_VS_REWIRED: NOT_RUN
REPLICATION: NOT_TRIGGERED
INNER_VALIDATION: NOT_TRIGGERED
PERFORMANCE_STATUS: STRUCTURAL_SIGNAL_TOO_SPARSE
MECHANISM_STATUS: NOT_TESTED
NOVELTY_STATUS: NOT_CONFIRMED
TEST_OPENED: NO
INNOVATION_1_MODIFIED: NO
NEXT_EXPECTED_STEP: RESEARCH_REVIEW

## Feasibility evidence

| Dataset | Validation scoring occurrences | C4 nonzero | C4 changed | Nonzero OR changed | Gate |
|---|---:|---:|---:|---:|---|
| cora | 5523 | 0.16295492% | 0.01810610% | 0.18106102% | FAIL (<5%) |
| pubmed | 46536 | 1.08733024% | 0.84450748% | 1.14320096% | FAIL (<5%) |

## Interpretation

The counterexample proves that C4 is not determined by P3, PBD, BCR or even the entire branch degree sequences. The observed candidate populations fail the predeclared coverage screen. This is a feasibility finding, not an estimate of predictive gain or a universal claim that interlocking has no value. Binary rewiring preserves every labeled branch degree but is a finite switch-chain control, not a uniformly mixed null ensemble. Full distributions, exact-degree-sequence distinguishability, control changes, runtime and RSS are retained in PRECHECK.json.

## Capacity

Phase A was not run because the structural gate failed. The declared V30B architecture contains three75parameter slots (225 added) per arm with paired initializations; no trained-capacity result is asserted.

## Prior art

K2,2/butterfly counting is established. Candidate-local masking and normalization do not by themselves establish originality. See NOVELTY_RISKS.md.


## Complete candidate audit

All train and validation candidate P3/PBD/BCR values and full branch-degree sequences (including isolated-neighbor zeros) were computed and persisted. Every PBD value agrees bitwise with the verified V30B cache. See STRUCTURAL_INFORMATION_AUDIT.json and per-candidate branch_summaries NPZ files.

## An upper bound on the feasibility gate

| Dataset | Validation P3>=4 | Observed nonzero OR changed C4 | Required |
|---|---:|---:|---:|
| cora | 1.21310882% | 0.18106102% | 5% |
| pubmed | 2.12738525% | 1.14320096% | 5% |

A K2,2 requires four distinct cross edges, thus P3>=4. Degree-preserving rewiring retains P3. The union of nonzero and changed C4 is necessarily a subset of P3>=4. Both dataset upper bounds already fall below5%; a longer switch chain cannot rescue this gate on these populations.

## Distribution and compute details

| Dataset / population | C4 variance (unique) | C4 max | Quantiles 0/50/90/95/99/100 (unique) | C4 change (unique) | Same-degree distinguishable (unique) | Feature seconds |
|---|---:|---:|---|---:|---:|---:|
| cora/train | 0.02394785 | 15 | [0.0, 0.0, 0.0, 0.0, 0.0, 15.0] | 0.05557627% | 0.01023773% | 7.735 |
| cora/valid | 0.00434074 | 4 | [0.0, 0.0, 0.0, 0.0, 0.0, 4.0] | 0.01810610% | 0.00000000% | 0.042 |
| pubmed/train | 417.65217898 | 2557 | [0.0, 0.0, 0.0, 0.0, 0.0, 2557.0] | 0.54406618% | 0.00163125% | 2.857 |
| pubmed/valid | 502.18739135 | 2335 | [0.0, 0.0, 0.0, 0.0, 1.0, 2335.0] | 0.84454377% | 0.00000000% | 0.381 |

Occurrence-weighted train statistics and runtime/RSS details are in FEATURE_DISTRIBUTIONS.json. The first Cora feature timing includes compilation. Peak preprocessing RSS across both datasets was about1.01GiB; existing path mmap bytes are separately disclosed. Mathematical distinguishability is proved even though no two observed validation candidates share the same exact full degree-sequence signature with differing C4.
