# C2C HANDOFF

STATUS: STABLY_RUNNING
TASK: L3_ROLE_BACKGROUND200_20261020
WORKSPACE: DCDLP-main
WORKSPACE_VERIFICATION: PASS_LOCAL_GIT_REMOTE_LAYOUT_SOURCE_HASHES
SERVER: 10.16.126.245
ENVIRONMENT: mei_env
EPOCHS: 200_FIXED_FINAL
DATASETS: cora / pubmed / citeseer
SEEDS: 0 / 1 / 2
ARMS: NO_SOC / CAPACITY / ROLE / RAW_ROLE / ROLE_SHUFFLE
TOTAL_TRAJECTORIES: 45
NEW_FROM_INITIALIZATION: 27
EXACT_100_TO_200_CONTINUATIONS: 18
PREFLIGHT: PASS_TOY_REAL_FEATURES_AND_SEVEN_ACTUAL_GRADIENT_CHECKS
GPU_AT_STABILITY_CHECK: 99_PERCENT
TEST_OPENED: NO
NEW_SPLIT: NO
HISTORICAL_METHOD_DEFINITIONS_MODIFIED: NO
MANUSCRIPT_OR_FIGURES_MODIFIED: NO
NEXT_EXPECTED_STEP: FETCH_WHEN_USER_REPORTS_COMPLETION

Controller detached; main session stops foreground monitoring after stable training. Snapshot is historical, not a completion guarantee. At stability snapshot Cora NO_SOC seed0 completed200; CAPACITY160, ROLE27, RAW_ROLE7, fifth worker starting. Read actual current STATUS.json on retrieval.

All arms final200, not a20epoch screen. Primary fixed200;100 separately;150/160/170/180/190/200 tail summaries average within seed. Preserve partial metric/dataset gains without presenting them as universal. Candidate role mechanism remains conditional on RAW_ROLE and effective shuffle controls; C-empty degeneracy into arithmetic-mean L3 prevents an unconditional role novelty claim.

Results path: /home/ubuntu/DCDLP-main/L3_ROLE_BACKGROUND200_20261020
Local archive: E:/Z/后续实验结果_20261018/33_L3_ROLE_BACKGROUND200_20261020
Helpers: E:/Z/role200_server.py status / fetch; E:/Z/role200_snapshot.py.

On completion verify45 result files, all200score files, paired schedule hashes and parameter audit. Report all seeds and metrics plus100→200; analyze final/tail gains and positive/negative C coverage, per-query C-group rank contributions and branch probes. Do not automatically start another variant, test, plot or manuscript revision.

Resource cleanup: hash-verified local backups of48 oldBUDDY weights allowed deletion of duplicate server copies only. Dataset/source/necessary18resume checkpoints retained. Disk-free after cleanup4.61GB, at stability4.51GB;controller keeps2GiB reserve. Source lock records remote runtime lacking.git. Startup import collision fixed before real fits, evidence preserved underinfrastructure_revisions.
