# C2C HANDOFF — Actor external-source audit

STATUS: RUNNING_STABLE
WORKSPACE: DCDLP-main
PREVIOUS_TASK: PAPER_CONDITIONAL_R_20261017
PREVIOUS_COMPLETE: 36/36; full-token conditional promotion failed on all three datasets
CURRENT_TASK: PAPER_EXTERNAL_ACTOR_20261017
CONTROLLER_PID: 483034
ENVIRONMENT: /home/ubuntu/anaconda3/envs/mei_env
REMOTE_ROOT: /home/ubuntu/DCDLP-main
RUN_STATUS: PAPER_EXTERNAL_ACTOR_20261017/runtime/RUN_STATUS.json
EXPECTED_FORMAL_TRAINING: 15 trajectories; 5 frozen references x 3 paired optimizer seeds x 100 epochs
METHODS: NCNC / COS / COUNT203 / COUNT203+COS / official-source LPFormer
INPUT_SOURCE: Actor raw Geom-GCN graph; 7600 nodes,26659 unique undirected positives; 21327 train,2665 discovery,2667 sealed
PRIMARY: custom RA/COS-hard MRR at fixed100; uniform100 and fixed20 secondary
CHECKPOINT_SELECTION: same hard-development selection opportunity for all methods; explicitly exploratory
STABILITY_GPU: 11126 MiB, 99 %
LP_REAL_ACTOR_PREFLIGHT: PASS, one batch plus tiny dual-candidate forward/backward; not formal metrics
LP_OUTPUT_LAYOUT: dispatcher aliases LP/runtime/training/seed_N -> actor/seed_N; same files, no score changes
FAILED_JOBS_AT_STABILITY_CHECK: NONE
SOURCES_STILL_MATCH: YES
HISTORICAL_TEST_ACCESSED: NO
NEW_CONFIRMATION_SCORED: NO
OLD_I1_I2_SOURCE_MODIFIED: NO
NOVELTY_CLAIMED_FOR_COUNT_COS: NO
THREE_ESTABLISHED_INNOVATIONS: NO

This is an external robustness/positioning experiment after closing full-token rescue, not a new architecture. Do not tune or swap datasets to rescue the observed results. The controller emits final RESULT_INDEX.json/FINAL_REPORT.md under result/innovation_strengthening/PAPER_EXTERNAL_ACTOR_20261017. Inspect actual controller/process/results before any restart. Foreground stops after multi-epoch/resource verification, per user preference; no long-term monitor is scheduled.
