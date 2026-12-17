STATUS: EXECUTED
TASK: PAPER_V3_REVIEWER_AUDIT_01
WORKSPACE: DCDLP-main
WORKSPACE_VERIFICATION: PASS
VERIFICATION_METHOD: LOCAL_GIT_AND_REMOTE_PATH
GIT_ROOT: E:/我的资料库/Documents/Downloads/DCDLP-main
GIT_COMMIT: 5da7af3d282f4378b128a0ef8fb7f2e3503a9c74
GIT_REMOTE: https://github.com/mei-zz/z.git

I1_FROZEN: YES
I2_FROZEN: YES
NEW_TRAINING: NO
TEST_REEVALUATED: NO
EXPERIMENTS_MODIFIED: NO

D7_ROOT_CAUSE: Campaign wrapper checks CURRENT_VARIANT == D7 for zero context, but final protocol runs alias B10/A10; B10 therefore uses candidate-dependent stored context. Exact source and 30 paired validation artifact comparisons confirm the defect.
D7_STATUS: IMPLEMENTATION_DEFECT

I1_FINAL_EVIDENCE: PARTIALLY_SUPPORTED — final test gains vs NCNC on Cora and PubMed; negative CiteSeer transfer; component mechanisms remain exploratory and noncausal.
I2_ARCHITECTURE_EVIDENCE: PARTIALLY_SUPPORTED — complete DSR improves over NCNC on Cora and PubMed; negative CiteSeer transfer.
I2_ROUTING_EVIDENCE: UNRESOLVED — PubMed M3−M2 is suggestive but Holm p=.058594; D8 nearly ties in validation; historical independent repeated-G comparison fails; D7 invalid.

NOVELTY_RISK_I1: IMPLEMENTATION_SPECIFIC; adjacent hypergraph link-prediction work limits broad novelty claims.
NOVELTY_RISK_I2: HIGH_OVERLAP_RISK with Link-MoE/pair-conditioned graph mixtures.

STATISTICAL_AUDIT: PASS
NUMERICAL_AUDIT: PASS — stored values, source CSVs, and all eight table-provenance hashes match. D7's invalid intervention is recorded separately as P0.

P0_ISSUES: D7 constant-context control was not implemented under the B10 alias; V3 Table 5 and Figure 5 must not treat it as a valid control.
P1_ISSUES: I1/I2 mechanism and novelty claims require limits; negative CiteSeer transfer; no protocol-compatible final results for four strong external baselines; fixed splits and reused validation restrict generalization.
P2_ISSUES: Figure 7 labels overlap slightly; venue-specific formatting remains.

EXTERNAL_BASELINE_RISK: SUBMISSION_RISK for broad comparative/SOTA framing; acceptable for a narrowly stated matched NCNC study.
MAIN_REVIEWER_OBJECTIONS: D7 invalid; I2 routing overlaps Link-MoE and is not established by confirmatory tests; dataset transfer is heterogeneous and external comparison is limited.
MANUSCRIPT_REVISION_REQUIRED: YES
SUBMISSION_READINESS: BLOCKED_BY_P0
NEXT_EXPECTED_STEP: PAPER_V3_TARGETED_REVISION

Deliverables: SOURCE_VERIFICATION.md; DSR_D7_ROOT_CAUSE_AUDIT.md; I1_MECHANISM_AND_CLAIM_AUDIT.md; I2_MECHANISM_AND_CLAIM_AUDIT.md; STATISTICAL_REVIEW.json; NUMERICAL_CLAIM_AUDIT.md; NOVELTY_AND_PRIOR_ART_AUDIT.md; EXTERNAL_BASELINE_RISK.md; REVIEWER_A_REPORT.md; REVIEWER_B_REPORT.md; REVIEWER_C_REPORT.md; FIGURE_TABLE_QA.md; FINAL_CONTRIBUTION_EVIDENCE_MATRIX.md; SUBMISSION_REVISION_PLAN.md; FINAL_AUDIT_REPORT.md; scripts/; D7_ARTIFACT_AUDIT.json.
