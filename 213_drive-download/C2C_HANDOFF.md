# C2C HANDOFF

STATUS: STABLY_RUNNING
TASK: L3_TEN_CANDIDATES100_20261021
WORKSPACE: DCDLP-main
SERVER: 10.16.126.245
ENVIRONMENT: mei_env
WORKSPACE_VERIFICATION: LOCAL_GIT_REMOTE_PATH_SOURCE_HASHES_PASS
ALL_TEN_CANDIDATES: STARTED
EPOCHS: FIXED100_FROM_PAIRED_INITIALIZATION
NEW_FITS: 216
CANDIDATE_FITS: 90
SHUFFLE_FITS: 90
GENERIC_CONTROL_FITS: 36
REFERENCES: 18_EXISTING100
DATASETS: CORA_PUBMED_CITESEER
SEEDS: 0_1_2
ALL_TEN_INCLUDED_REGARDLESS_OF20RESULTS: YES
MODEL_OR_FEATURE_DEFINITIONS_CHANGED: NO
PREVIOUS20_MATRIX: COMPLETE216_OF216_ARCHIVED
CHECKPOINT_CONTINUATION: NO_PARENT20LACKS_OPTIMIZER_AND_RNG
CACHE_REUSE: HASH_VERIFIED84FILES_PARENT35_SYMLINKS
PREFLIGHT: PASS_SEVEN_REPRESENTATIVE_ACTUAL_GRADIENT_CHECKS
ORIGINAL_TOY_CHECKS: PARENT84PAIR_CHECKS_REUSED_UNCHANGED_FEATURE_CODE
TEST_OPENED: NO
NEW_SPLIT: NO
MANUSCRIPT_OR_FIGURES_MODIFIED: NO
NEXT_EXPECTED_STEP: FETCH_COMPLETE100MATRIX_AND_UNIFIED_REVIEW

User explicitly overrode20screen-only budget on2026-10-21. All ten candidates run100, not selected by20outcomes. Samehead/host/normalization/LR/schedule/masking,feature_ops byte-identical to35. Final100primary andall11prespecifiedvalidationpoints retained. No newtest authorization. The old100NO_SOC/CAP references have same100input/negative hashes;every newepoch verifiesreferencehash.

Atmost10smallgraphworkers,6PubMedworkers,VRAMadmission,3BLASthreads each. Currentstable snapshot shows10methodtypes already started andactualepochs beyond20;doesnotmeanall90candidatecohortsstartedsimultaneouslyorallcomplete. Mainforeground stops now;detachedcontroller handlesentire216andautomaticCSV/JSON/Markdownanalysis.

Old35all216modelweights/results/logs/scores archived locally;eachmodelSHA256verifiedagainbeforeonlyserverduplicateweightsremoved779370304bytes. Parent35cache remains active dependency;DO_NOT_DELETE while100running. Keepdatasets andallcurrentreferences.2GiBdiskreserve,estimatednewfinalmodel/scoresabout1GiB. Do not claim model-onlyweights permitAdamresume.

Runtime/home/ubuntu/DCDLP-main/L3_TEN_CANDIDATES100_20261021
ArchiveE:/Z/后续实验结果_20261018/36_L3_TEN_CANDIDATES100_20261021
ReadREADME_全部候选100轮.md,PROTOCOL.md,BUILD_AUDIT.json,SOURCE_FREEZE.json,CACHE_REFERENCE_MANIFEST.json,LAUNCH_STABILITY_CONFIRMED.json.
HelpersE:/Z/ten100_server.py status/fetch,ten100_snapshot.py.

Complete requiresSTATUSCOMPLETE216/216 andallfixed100checkpoints/scores. Review allten/allseeds,pairedvsCAP/shuffle/generic,positive-negativeCE,coverage/compute andpriorartbeforepaperclaim. Ten-candidate reusedvalidation selectionbias remains;positiveperformance doesnotprove novelty orcandidate-specificmechanism. Noautomatic200/newmethod/test/figures/manuscript.

Stable snapshot:
{
  "utc": "2026-10-20T17:19:29.263056+00:00",
  "status": {
    "state": "RUNNING",
    "completed": 0,
    "total": 216,
    "pending": 206,
    "active": [
      {
        "pid": 2755874,
        "dataset": "cora",
        "arm": "SIGNED_COORD",
        "seed": 0
      },
      {
        "pid": 2755886,
        "dataset": "cora",
        "arm": "NEIGHBOR_DOMINANCE",
        "seed": 0
      },
      {
        "pid": 2755897,
        "dataset": "cora",
        "arm": "DIRECTION_ENERGY_RANK",
        "seed": 0
      },
      {
        "pid": 2755910,
        "dataset": "cora",
        "arm": "IDENTITY_RESIDUAL_METRIC",
        "seed": 0
      },
      {
        "pid": 2755921,
        "dataset": "cora",
        "arm": "SEMANTIC_P3",
        "seed": 0
      },
      {
        "pid": 2755936,
        "dataset": "cora",
        "arm": "ENDPOINT_COV_EXCESS",
        "seed": 0
      },
      {
        "pid": 2755950,
        "dataset": "cora",
        "arm": "CROSS_BRANCH_EXCESS",
        "seed": 0
      },
      {
        "pid": 2755962,
        "dataset": "cora",
        "arm": "LOCAL_SPAN_RIDGE16",
        "seed": 0
      },
      {
        "pid": 2755976,
        "dataset": "cora",
        "arm": "LOO_INFLUENCE",
        "seed": 0
      },
      {
        "pid": 2755988,
        "dataset": "cora",
        "arm": "EGO_SUPPORT_ORGANIZATION",
        "seed": 0
      }
    ],
    "epochs": 100,
    "test_opened": false
  },
  "preflight": {
    "state": "PASS",
    "feature_toy_exactness_reused_from_parent": true,
    "gradient_smokes": 7,
    "epochs": 100,
    "candidates": 10,
    "test_opened": false
  },
  "started_candidates": [
    "CROSS_BRANCH_EXCESS",
    "DIRECTION_ENERGY_RANK",
    "EGO_SUPPORT_ORGANIZATION",
    "ENDPOINT_COV_EXCESS",
    "IDENTITY_RESIDUAL_METRIC",
    "LOCAL_SPAN_RIDGE16",
    "LOO_INFLUENCE",
    "NEIGHBOR_DOMINANCE",
    "SEMANTIC_P3",
    "SIGNED_COORD"
  ],
  "progress": [
    {
      "path": "results/cora/IDENTITY_RESIDUAL_METRIC/seed0/progress.json",
      "state": "TRAINING",
      "dataset": "cora",
      "arm": "IDENTITY_RESIDUAL_METRIC",
      "seed": 0,
      "epoch": 58,
      "epochs": 100,
      "loss": 0.32473469773928326,
      "test_opened": false
    },
    {
      "path": "results/cora/SIGNED_COORD/seed0/progress.json",
      "state": "TRAINING",
      "dataset": "cora",
      "arm": "SIGNED_COORD",
      "seed": 0,
      "epoch": 92,
      "epochs": 100,
      "loss": 0.26421905557314557,
      "test_opened": false
    },
    {
      "path": "results/cora/ENDPOINT_COV_EXCESS/seed0/progress.json",
      "state": "TRAINING",
      "dataset": "cora",
      "arm": "ENDPOINT_COV_EXCESS",
      "seed": 0,
      "epoch": 53,
      "epochs": 100,
      "loss": 0.3531629244486491,
      "test_opened": false
    },
    {
      "path": "results/cora/SEMANTIC_P3/seed0/progress.json",
      "state": "TRAINING",
      "dataset": "cora",
      "arm": "SEMANTIC_P3",
      "seed": 0,
      "epoch": 56,
      "epochs": 100,
      "loss": 0.33386282126108807,
      "test_opened": false
    },
    {
      "path": "results/cora/DIRECTION_ENERGY_RANK/seed0/progress.json",
      "state": "TRAINING",
      "dataset": "cora",
      "arm": "DIRECTION_ENERGY_RANK",
      "seed": 0,
      "epoch": 69,
      "epochs": 100,
      "loss": 0.31957462430000305,
      "test_opened": false
    },
    {
      "path": "results/cora/NEIGHBOR_DOMINANCE/seed0/progress.json",
      "state": "TRAINING",
      "dataset": "cora",
      "arm": "NEIGHBOR_DOMINANCE",
      "seed": 0,
      "epoch": 78,
      "epochs": 100,
      "loss": 0.31735700368881226,
      "test_opened": false
    },
    {
      "path": "results/cora/LOCAL_SPAN_RIDGE16/seed0/progress.json",
      "state": "TRAINING",
      "dataset": "cora",
      "arm": "LOCAL_SPAN_RIDGE16",
      "seed": 0,
      "epoch": 44,
      "epochs": 100,
      "loss": 0.40901535749435425,
      "test_opened": false
    },
    {
      "path": "results/cora/LOO_INFLUENCE/seed0/progress.json",
      "state": "TRAINING",
      "dataset": "cora",
      "arm": "LOO_INFLUENCE",
      "seed": 0,
      "epoch": 40,
      "epochs": 100,
      "loss": 0.40739408135414124,
      "test_opened": false
    },
    {
      "path": "results/cora/CROSS_BRANCH_EXCESS/seed0/progress.json",
      "state": "TRAINING",
      "dataset": "cora",
      "arm": "CROSS_BRANCH_EXCESS",
      "seed": 0,
      "epoch": 45,
      "epochs": 100,
      "loss": 0.3786132037639618,
      "test_opened": false
    },
    {
      "path": "results/cora/EGO_SUPPORT_ORGANIZATION/seed0/progress.json",
      "state": "TRAINING",
      "dataset": "cora",
      "arm": "EGO_SUPPORT_ORGANIZATION",
      "seed": 0,
      "epoch": 35,
      "epochs": 100,
      "loss": 0.43694454431533813,
      "test_opened": false
    }
  ],
  "gpu": "99, 7432, 8713"
}