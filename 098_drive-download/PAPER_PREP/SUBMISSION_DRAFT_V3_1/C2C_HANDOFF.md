# C2C handoff — PAPER_V3_P0_REMEDIATION_01

STATUS: EXECUTED_WITH_DOCUMENT_RUNTIME_BLOCKER  
TASK: PAPER_V3_P0_REMEDIATION_01  
WORKSPACE: DCDLP-main  
WORKSPACE_VERIFICATION: PASS  
VERIFICATION_METHOD: LOCAL_GIT_ROOT_AND_REMOTE_PATH  

I1_MODIFIED: NO  
I2_MODIFIED: NO  
NEW_TRAINING: NO  
TEST_REEVALUATED: NO  
RAW_TEST_ARRAYS_READ_FOR_REMEDIATION: NO  

D7_ROOT_CAUSE: B10/A10 was dispatched with candidate-dependent router context because the wrapper checked literal variant D7 while the worker used B10.  
D7_INVALID_CONTROL_REMOVED: YES — excluded from V3.1 Table 5/Figure 5 and all constant-context mechanism claims; historical artifacts preserved.  
OTHER_CONTROL_DISPATCH_ISSUES: NONE FOUND in M0–M3/R0–R8/D0–D12 source/runtime audit.  
CORE_VALIDATION_RECORDS: 750 unique; manifest and checkpoint/metrics/input checks passed in the recorded audit.  
LEDGER_PROVENANCE_NOTE: 36 append-only rows retain earlier campaign hash; corresponding run manifests and protocol-preserving patch audit disclose later runner; see CONTROL_DISPATCH_AUDIT.md.  
MAIN_RESULTS_UNCHANGED: YES  

I1_CLAIMS_REVISED: Dataset-specific R-HSPE gain retained for Cora/PubMed; CiteSeer loss retained; count-channel sensitivity is descriptive, not causal.  
I2_CLAIMS_REVISED: DSR remains a specific residual-routing architecture; PubMed M3−M2 is suggestive, not Holm-significant; routing mechanism and candidate-context necessity remain unresolved; Link-MoE overlap acknowledged.  

FIGURES_UPDATED: Figure 5 only; D7 excluded; PDF/SVG/600-dpi PNG regenerated.  
TABLES_UPDATED: Table 5 only; 36 valid rows retained, 12 arms per dataset.  
NUMERICAL_AUDIT: PASS for preserved M0–M3 and retained ablation source rows; D7 excluded deterministically.  
CLAIM_AUDIT: PASS; no D7 mechanism claim remains in main manuscript; negative transfer preserved.  
PDF_BUILD: PASS — bundled Tectonic; 17-page PDF; BibTeX resolved; no LaTeX/layout/missing-glyph/reference warnings in the final log.  
DOCUMENT_RENDER_QA: PDF PASS — rendered pages and reviewed figures/tables/captions; DOCX BLOCKED by missing Codex workspace dependency-loader/runtime.  

P0_REMAINING: NONE KNOWN  
P1_REMAINING: append-only campaign-hash discrepancy; no valid constant-context result; unresolved routing mechanism; repeated-GRAPH near-ties; validation reuse; fixed-split/three-dataset scope; prior-art and baseline comparability risks.  
P2_REMAINING: DOCX generation/render QA; venue formatting; some systems metrics unavailable.  

SUBMISSION_STATUS: NOT_YET_READY_FOR_VENUE_SPECIFIC_REVIEW  
NEXT_EXPECTED_STEP: ENABLE_APPROVED_DOCUMENT_RUNTIME_AND_COMPLETE_RENDER_REVIEW  
