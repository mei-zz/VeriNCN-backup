# C2C HANDOFF — SOC external long100



STATUS: RUNNING_STABLE

TASK: SOC_EXTERNAL_LONG100_20261020

WORKSPACE: DCDLP-main

WORKSPACE_VERIFICATION: PASS

VERIFICATION_METHOD: LOCAL_GIT_AND_REMOTE_PATH_SOURCE_HASHES

REMOTE_GIT: ABSENT_RUNTIME_DEPLOYMENT_DISCLOSED

SERVER: 10.16.126.245

ENVIRONMENT: mei_env

DATASETS: Cora / PubMed / CiteSeer / ogbl-collab

ARMS: SOC / NCNC / BUDDY

SEEDS: 0,1,2 paired

TOTAL_FITS: 36

EPOCHS: 100

PRIMARY_CHECKPOINT: fixed100

SECONDARY: same-grid best-validation; never replace fixed100 silently

BUDDY_COLLAB: author README dedicated recipe, not previous generic default

PREFLIGHT: 154 moment checks + six real gradient smokes PASS

GPU_SNAPSHOT: 100, 6998, 9147

STATE_SNAPSHOT: {"state": "RUNNING", "completed": 0, "total": 36, "pending": 32, "active": [{"pid": 2135133, "dataset": "collab", "arm": "SOC", "seed": 0}, {"pid": 2135260, "dataset": "collab", "arm": "NCNC", "seed": 0}, {"pid": 2135446, "dataset": "cora", "arm": "SOC", "seed": 0}, {"pid": 2135575, "dataset": "cora", "arm": "NCNC", "seed": 0}], "free_gpu_mib": 9147, "test_opened": false}

OLD_RESULTS_MODIFIED: NO

NEW_SPLIT: NO

TEST_OPENED: NO

FIGURES_GENERATED: NO

MANUSCRIPT_MODIFIED: NO

NEXT_EXPECTED_STEP: USER_REQUESTS_RESULTS_RETRIEVAL



Foreground monitoring ends here per user instruction. This is a verified launch handoff, not a claim that training is already complete or that SOC is a confirmed innovation. Retrieve all36 runs before scientific decision.



Read README_运行与取结果.md, PROTOCOL.md, SOURCE_FREEZE.json and STABILITY_SNAPSHOT.json in this archive. Retrieval helper E:/Z/long100_server.py status/fetch.
