STATUS: EXECUTED
TASK: RELREUSE_V24_SHARED_DUP_MECHANISM_DISSECTION
CANONICAL_PROTOCOL: CHRI_DETERMINISTIC_CANONICAL_PROTOCOL_V1
DECODER_CLASS: CLASS_A_LINEAR_COLLAPSIBLE
FINAL_STATUS: None
SURVIVING_STRUCTURE: NONE
REASON: Evidence only, awaiting user classification as explicitly requested: algebraic equivalence passes but mapped float32 training trajectories differ, no structural mechanism survives, and generic capacity does not explain both datasets. No scientific status added to the original list.
| Dataset | Contrast | Mean DeltaCE | CE wins | Mean DeltaMRR |
|---|---|---:|---:|---:|
| cora | SHARED_vs_RAW | 0.004218121534 | 2/3 | 0.005441052399 |
| cora | SUM_vs_SHARED | -9.199379623e-05 | 1/3 | 0 |
| cora | COLLAPSED_vs_SHARED | -0.003888477462 | 1/3 | -0.003384363841 |
| cora | DECWIDE_vs_SHARED | -0.001075786011 | 1/3 | 0.000347352433 |
| cora | TWO_vs_SHARED | -0.015052257 | 1/3 | -0.01387094002 |
| cora | TWO_vs_DECWIDE | -0.01397647098 | 1/3 | -0.01421829246 |
| cora | TWO_vs_RAW | -0.01083413546 | 1/3 | -0.008429887624 |
| cora | TWO_vs_TIED | -0.001864119487 | 0/3 | 9.153640332e-05 |
| cora | DEPTH_vs_SHARED | -0.01610145814 | 0/3 | -0.002811132326 |
| cora | DEPTH_vs_DECWIDE | -0.01502567213 | 0/3 | -0.003158484759 |
| cora | DEPTH_vs_RAW | -0.01188333661 | 0/3 | 0.002629920073 |
| cora | DEPTH_vs_NOREUSE | -0.002801321788 | 1/3 | -0.003570896763 |
| pubmed | SHARED_vs_RAW | 0.001814125408 | 2/3 | 0.001344639533 |
| pubmed | SUM_vs_SHARED | -0.002091999884 | 1/3 | -0.000363693166 |
| pubmed | COLLAPSED_vs_SHARED | -0.001754351356 | 0/3 | -0.000806609155 |
| pubmed | DECWIDE_vs_SHARED | -0.01064459161 | 0/3 | -0.001934409854 |
| pubmed | TWO_vs_SHARED | -0.009154494106 | 0/3 | -0.003430713223 |
| pubmed | TWO_vs_DECWIDE | 0.001490097504 | 2/3 | -0.001496303369 |
| pubmed | TWO_vs_RAW | -0.007340368698 | 0/3 | -0.00208607369 |
| pubmed | TWO_vs_TIED | 0.001996023594 | 3/3 | -0.0001008180047 |
| pubmed | DEPTH_vs_SHARED | -0.006568587721 | 0/3 | 0.0004066781594 |
| pubmed | DEPTH_vs_DECWIDE | 0.00407600389 | 2/3 | 0.002341088013 |
| pubmed | DEPTH_vs_RAW | -0.004754462312 | 0/3 | 0.001751317692 |
| pubmed | DEPTH_vs_NOREUSE | 0.004856509233 | 2/3 | 0.002859543518 |
TEST_OPENED: NO
INNOVATION_1_MODIFIED: NO
HISTORICAL_RESULTS_MODIFIED: NO
PRIMARY_ARTIFACT: result/innovation2/RELREUSE_V24/FINAL_REPORT.md
NEXT: Return evidence and STOP. No novelty claim, rescue or test.

{
  "decoder_class": "CLASS_A_LINEAR_COLLAPSIBLE",
  "SUM_applicable": true,
  "mapped_preflight_numerical_equivalence": "PASS",
  "full_run_bit_identity": false,
  "SUM_agreement": {
    "cora": [
      {
        "seed": 0,
        "mapped_weights_bit_identical": false,
        "scores_bit_identical": false,
        "raw_trajectory_hash_equal": false,
        "metrics_equal": false,
        "delta_CE": 0.0001987449486473558,
        "delta_MRR": 0.0,
        "scores_numeric_difference": {
          "positive": {
            "mean_abs": 0.002475902670994401,
            "max_abs": 0.008736252784729004,
            "pearson": 0.9999993294030507,
            "left_std": 1.7029794454574585,
            "right_std": 1.701525330543518
          },
          "negative": {
            "mean_abs": 0.002113680588081479,
            "max_abs": 0.019617080688476562,
            "pearson": 0.9999989181058527,
            "left_std": 1.1321247816085815,
            "right_std": 1.1310293674468994
          }
        },
        "mapped_trajectory_bit_identical": false
      },
      {
        "seed": 1,
        "mapped_weights_bit_identical": false,
        "scores_bit_identical": false,
        "raw_trajectory_hash_equal": false,
        "metrics_equal": false,
        "delta_CE": -0.00015341851536271323,
        "delta_MRR": 0.0,
        "scores_numeric_difference": {
          "positive": {
            "mean_abs": 0.0012007461627945304,
            "max_abs": 0.007046937942504883,
            "pearson": 0.9999998203968963,
            "left_std": 1.8118104934692383,
            "right_std": 1.8128962516784668
          },
          "negative": {
            "mean_abs": 0.002779540605843067,
            "max_abs": 0.010973453521728516,
            "pearson": 0.99999931204521,
            "left_std": 2.2550268173217773,
            "right_std": 2.254838466644287
          }
        },
        "mapped_trajectory_bit_identical": false
      },
      {
        "seed": 2,
        "mapped_weights_bit_identical": false,
        "scores_bit_identical": false,
        "raw_trajectory_hash_equal": false,
        "metrics_equal": false,
        "delta_CE": -0.0003213078219840293,
        "delta_MRR": 0.0,
        "scores_numeric_difference": {
          "positive": {
            "mean_abs": 0.0031590901780873537,
            "max_abs": 0.010151147842407227,
            "pearson": 0.9999985603492241,
            "left_std": 2.1259658336639404,
            "right_std": 2.1276049613952637
          },
          "negative": {
            "mean_abs": 0.001899738679639995,
            "max_abs": 0.022592544555664062,
            "pearson": 0.9999990551572193,
            "left_std": 1.7925338745117188,
            "right_std": 1.7915468215942383
          }
        },
        "mapped_trajectory_bit_identical": false
      }
    ],
    "pubmed": [
      {
        "seed": 0,
        "mapped_weights_bit_identical": false,
        "scores_bit_identical": false,
        "raw_trajectory_hash_equal": false,
        "metrics_equal": false,
        "delta_CE": -0.005662204973806165,
        "delta_MRR": -0.0013552394757267994,
        "scores_numeric_difference": {
          "positive": {
            "mean_abs": 0.08848363906145096,
            "max_abs": 0.3794584274291992,
            "pearson": 0.9990425361085941,
            "left_std": 1.8579813241958618,
            "right_std": 1.8921599388122559
          },
          "negative": {
            "mean_abs": 0.15919917821884155,
            "max_abs": 0.5657587051391602,
            "pearson": 0.998674020316181,
            "left_std": 3.0715813636779785,
            "right_std": 2.981973886489868
          }
        },
        "mapped_trajectory_bit_identical": false
      },
      {
        "seed": 1,
        "mapped_weights_bit_identical": false,
        "scores_bit_identical": false,
        "raw_trajectory_hash_equal": false,
        "metrics_equal": false,
        "delta_CE": 0.0001956608786051195,
        "delta_MRR": 0.00019680104292019163,
        "scores_numeric_difference": {
          "positive": {
            "mean_abs": 0.024367185309529305,
            "max_abs": 0.1069183349609375,
            "pearson": 0.9999109041176146,
            "left_std": 1.8633403778076172,
            "right_std": 1.8695919513702393
          },
          "negative": {
            "mean_abs": 0.049390941858291626,
            "max_abs": 0.2433032989501953,
            "pearson": 0.9998685632583093,
            "left_std": 2.8673269748687744,
            "right_std": 2.8917291164398193
          }
        },
        "mapped_trajectory_bit_identical": false
      },
      {
        "seed": 2,
        "mapped_weights_bit_identical": false,
        "scores_bit_identical": false,
        "raw_trajectory_hash_equal": false,
        "metrics_equal": false,
        "delta_CE": -0.0008094555559257366,
        "delta_MRR": 6.735893468756693e-05,
        "scores_numeric_difference": {
          "positive": {
            "mean_abs": 0.027995016425848007,
            "max_abs": 0.1683821678161621,
            "pearson": 0.999834241311363,
            "left_std": 1.879392147064209,
            "right_std": 1.8831640481948853
          },
          "negative": {
            "mean_abs": 0.04743170365691185,
            "max_abs": 0.32578277587890625,
            "pearson": 0.9998564551941674,
            "left_std": 2.7805299758911133,
            "right_std": 2.794909954071045
          }
        },
        "mapped_trajectory_bit_identical": false
      }
    ]
  },
  "structural_gates": {
    "cora": {
      "TWO": {
        "SHARED_mean": false,
        "SHARED_wins": false,
        "DECWIDE": false,
        "RAW": false
      },
      "DEPTH": {
        "SHARED_mean": false,
        "SHARED_wins": false,
        "DECWIDE": false,
        "RAW": false,
        "NOREUSE": false
      }
    },
    "pubmed": {
      "TWO": {
        "SHARED_mean": false,
        "SHARED_wins": false,
        "DECWIDE": true,
        "RAW": false
      },
      "DEPTH": {
        "SHARED_mean": false,
        "SHARED_wins": false,
        "DECWIDE": true,
        "RAW": false,
        "NOREUSE": true
      }
    }
  },
  "generic_capacity_both_datasets": false,
  "surviving_structure": "NONE",
  "independent_paths_both_datasets": false,
  "optimizer_dynamics_explanation": "SUPPORTED only if mapped full runs agree and SHARED beats COLLAPSED both; otherwise UNRESOLVED; algebraic redundancy alone is not dynamics identity",
  "test_opened": false,
  "structural_selection": {
    "TWO": {
      "worst_dataset_mean_delta_CE": -0.015052256995194968,
      "both_dataset_mean_delta_CE": -0.012103375550778016,
      "both_dataset_mean_delta_MRR": -0.008650826622969787,
      "parameter_count": 30525
    },
    "DEPTH": {
      "worst_dataset_mean_delta_CE": -0.016101458144815433,
      "both_dataset_mean_delta_CE": -0.011335022932723354,
      "both_dataset_mean_delta_MRR": -0.0012022270834777988,
      "parameter_count": 30562
    }
  },
  "preferred_structure": "NONE",
  "classification_pending_user": true,
  "overparameterization_effect": "UNRESOLVED",
  "ranking_nonnegative_vs_SHARED": {
    "TWO": false,
    "DEPTH": false
  }
}
