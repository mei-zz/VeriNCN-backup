STATUS: EXECUTED
TASK: DSR_ROUTING_FRESH_SPLIT_CONFIRMATION
WORKSPACE: DCDLP-main
I1_MODIFIED: NO
I2_MODIFIED: NO
HISTORICAL_TEST_ACCESSED: NO

EXPERIMENTS_COMPLETED: 1800 / 1800
SPLITS: 12 train-derived partitions per dataset; three datasets
SEEDS: 10 paired optimizer seeds per split
CONTROL_DISPATCH_AUDIT: PASS (F0→A4, F1→A5, F2→A6, F3→A9, F4→A7; 308 nominal parameters each)
PRETRAINING_GATES: PASS (36 dataset/split audits)
TRAINING_LOCK: 61571a97302298ecbed05844f122ed681fd33fbaad68ac1312b1a14f4e9e79e1
CONFIRMATION_LOCK: 3c32613684dcbfd92bb36a82bae21f08000544ad53f1e572fbf8656027ec679d
F2_VS_F0: EXPLORATORY; see split-clustered estimates and Holm family
F2_VS_F1: EXPLORATORY
F2_VS_F3: UNRESOLVED
F2_VS_F4: UNRESOLVED
CORA_RESULTS: FINAL_REPORT.md and MASTER_EXPERIMENT_LEDGER.csv
PUBMED_RESULTS: FINAL_REPORT.md and MASTER_EXPERIMENT_LEDGER.csv
CITESEER_RESULTS: FINAL_REPORT.md and MASTER_EXPERIMENT_LEDGER.csv
SPLIT_STABILITY: 12 split means per contrast; exact sign-flip; 10,000 hierarchical bootstrap draws; Holm family of 12
ROUTER_CONTEXT_MECHANISM: UNRESOLVED; weight-feature associations are descriptive, not causal
EXPERT_COMPLEMENTARITY: UNRESOLVED
LINK_MOE_OVERLAP: HIGH_OVERLAP_RISK; Link-MoE (Ma et al., NeurIPS 2024) already uses pair-dependent gating over link-prediction experts
DSR_FINAL_STATUS: MIXED; all-control gate NOT PASSED
RECOMMENDED_PAPER_POSITIONING: Use DSR as an auxiliary structural-fusion component; do not claim routing necessity or expert complementarity where gates fail.
P0_ISSUES: None identified in locked experiment integrity checks.
P1_ISSUES: Nominal parameter counts match but reachable capacity differs (F0: 157 connected / 151 disconnected; F1: 160 connected / 148 disconnected; F2: 240 connected / 68 disconnected; F3: 240 connected / 68 disconnected; F4: 206 connected / 102 disconnected); PBD dispersion is sparse; three source graphs with repeated partitions do not establish independent-graph generalization; general gating novelty overlaps Link-MoE.
NEXT_EXPECTED_STEP: FINAL_I1_I2_RESEARCH_DECISION
