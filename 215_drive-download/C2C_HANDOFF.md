# Launch handoff

STATUS: RUNNING_STABLE
TASK: RESP_SET_CORA_PUBMED100_COVERAGE
WORKSPACE: DCDLP-main
WORKSPACE_VERIFICATION: PASS
SERVER: 10.16.126.245
ENVIRONMENT: mei_env
TASK_DIRECTORY: /home/ubuntu/DCDLP-main/L3_RESP_SET_CORA_PUBMED100_20261022
CONTROLLER_PID: 3344734

DATASETS: Cora, PubMed
ARMS: M0, RESP_SET, RAW_SET
SEEDS: 0,1,2
EPOCHS: 100
TOTAL_NEW_FITS: 18
MAX_CONCURRENT_WORKERS: 4
PARAMETER_MATCH: PASS
FROZEN_TOKEN_IMPLEMENTATION_COMPARISON: PASS
ALL_100_NEGATIVE_HASHES: PASS_FOR_EACH_DATASET_AND_SEED
ALL_SIX_ARM_DATASET_SMOKES: PASS

Observed stable launch snapshot: four real training workers; Cora RESP_SET seed0 epoch64, RAW_SET seed0 epoch33; PubMed RESP_SET seed0 epoch5, RAW_SET seed0 epoch1. GPU99%,7278MiB used and8867MiB free in adjacent resource snapshot. No failures or OOM recorded. These are progress snapshots, not final metrics or completed-fit claims. Controller automatically advances the remaining queue and writes SUMMARY.json after all18 results exist.

M0/RESP_SET/RAW_SET parameters: Cora831960/833129/833129; PubMed593112/594281/594281. Host initialization hashes agree within dataset; RESP_SET/RAW_SET head hashes agree. Frozen set Head reused directly. No scientific model or training-budget changes introduced.

TRAINING_RUNNING: YES
TEST_OPENED: NO
NEW_SPLIT: NO
INNOVATION_1_MODIFIED: NO
INNOVATION_2_MODIFIED: NO
FIGURES_CREATED: NO
MANUSCRIPT_MODIFIED: NO
FOREGROUND_MONITORING: STOP_AFTER_STABLE_LAUNCH
NEXT_EXPECTED_STEP: USER_REQUESTS_COMPLETED_RESULT_RETRIEVAL

See PROTOCOL.md, README_FIRST.md, WORKSPACE_AND_SOURCE_AUDIT.json, PARAMETER_MATCH.json, per-dataset smoke/READY snapshots. Preserve earlier CiteSeer/collab and adverse results. Do not treat this new validation coverage as a new test evaluation or independent split evidence.
