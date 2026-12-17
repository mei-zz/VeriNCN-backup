# RCP V20 Relation Concentration Pyramid

FINAL_STATUS: RCP_REJECTED_NO_GAIN
REASON: RCP does not satisfy both-dataset RAW CE mean/win and Z gates.

## Determinism and validation contrasts

{
  "state": "PASS",
  "pairs": [
    {
      "arm": "RCP",
      "checkpoint_hashes": [
        "30000ae8abc2ecc519d85e22e8c61835f7f3ae2f343eb9cb6f42127662a1657b",
        "30000ae8abc2ecc519d85e22e8c61835f7f3ae2f343eb9cb6f42127662a1657b"
      ],
      "score_hashes": [
        "158f26e9450072b2dfdb1a719ca238855d67db90a37af28fe3d75fd3231f5ede",
        "158f26e9450072b2dfdb1a719ca238855d67db90a37af28fe3d75fd3231f5ede"
      ],
      "trace_equal": true,
      "pass": true
    },
    {
      "arm": "RANDOM",
      "checkpoint_hashes": [
        "0d665b763f69d70c7887ca5d5b8101163ea59ca9b75906769064b1e3119d330d",
        "0d665b763f69d70c7887ca5d5b8101163ea59ca9b75906769064b1e3119d330d"
      ],
      "score_hashes": [
        "22754b8f398fc0a7865e1ea8f8e9ec617b37fa5cbe51032ea107d9aaf2c18dd3",
        "22754b8f398fc0a7865e1ea8f8e9ec617b37fa5cbe51032ea107d9aaf2c18dd3"
      ],
      "trace_equal": true,
      "pass": true
    },
    {
      "arm": "ABS",
      "checkpoint_hashes": [
        "937b562b20b7fe4ede40ffa78b7c3a044e74b6d81621880e3957bbe5ad6e118b",
        "937b562b20b7fe4ede40ffa78b7c3a044e74b6d81621880e3957bbe5ad6e118b"
      ],
      "score_hashes": [
        "ebef6a0c1854e6fe18671188ab507000a90a1fd737e04168a266680198f5e76d",
        "ebef6a0c1854e6fe18671188ab507000a90a1fd737e04168a266680198f5e76d"
      ],
      "trace_equal": true,
      "pass": true
    }
  ],
  "cached_feature_hashes_unchanged": true,
  "test_accessed": false
}
| Dataset | Contrast | Mean DeltaCE | Median | Wins | Mean DeltaMRR |
|---|---|---:|---:|---:|---:|
| cora | RCP_vs_Z | 0.003120661753 | 0.004849678009 | 2/3 | 0.003252934574 |
| cora | RCP_vs_RAW | 0.0008033300758 | 0.002565376728 | 2/3 | 0.003111632769 |
| cora | RCP_vs_RANDOM | -0.001499149378 | -0.001446722656 | 1/3 | -0.000150103382 |
| cora | RCP_vs_SINGLE | 0.0003567511083 | 0.00138078477 | 2/3 | -0.00110064207 |
| cora | RCP_vs_ABS | -6.570789769e-05 | 0.001945222787 | 2/3 | 0.0008336667557 |
| pubmed | RCP_vs_Z | 0.003420418412 | 0.001551687644 | 2/3 | 0.003841454123 |
| pubmed | RCP_vs_RAW | -0.001654586578 | -0.0003562845017 | 1/3 | 0.0008597086327 |
| pubmed | RCP_vs_RANDOM | -0.0009171156269 | -0.0001521790137 | 1/3 | -9.651649995e-05 |
| pubmed | RCP_vs_SINGLE | -0.001405780625 | 9.429743007e-05 | 2/3 | -0.0002233238583 |
| pubmed | RCP_vs_ABS | 0.00138750338 | 0.001216004565 | 2/3 | -0.0002629891168 |

## Scale validity

{
  "cora": {
    "train": [
      {
        "candidate_count": 6912,
        "N_zero_fraction": 0.0954861111111111,
        "collapse_fractions": {
          "k10_eq_k25": 0.13295717592592593,
          "k25_eq_k50": 0.0954861111111111,
          "k50_eq_k100": 0.0954861111111111
        },
        "distinct_k_values": {
          "1": 0.0954861111111111,
          "2": 0.0,
          "3": 0.03747106481481482,
          "4": 0.8670428240740741
        },
        "N_quantiles": [
          0.0,
          8.0,
          15.0,
          30.0,
          135.0,
          3150.0
        ]
      },
      {
        "candidate_count": 6912,
        "N_zero_fraction": 0.09577546296296297,
        "collapse_fractions": {
          "k10_eq_k25": 0.12962962962962962,
          "k25_eq_k50": 0.09577546296296297,
          "k50_eq_k100": 0.09577546296296297
        },
        "distinct_k_values": {
          "1": 0.09577546296296297,
          "2": 0.0,
          "3": 0.033854166666666664,
          "4": 0.8703703703703703
        },
        "N_quantiles": [
          0.0,
          8.0,
          15.0,
          30.0,
          135.0,
          3150.0
        ]
      },
      {
        "candidate_count": 6912,
        "N_zero_fraction": 0.08883101851851852,
        "collapse_fractions": {
          "k10_eq_k25": 0.1271701388888889,
          "k25_eq_k50": 0.08883101851851852,
          "k50_eq_k100": 0.08883101851851852
        },
        "distinct_k_values": {
          "1": 0.08883101851851852,
          "2": 0.0,
          "3": 0.03833912037037037,
          "4": 0.8728298611111112
        },
        "N_quantiles": [
          0.0,
          8.0,
          15.0,
          30.0,
          135.0,
          3150.0
        ]
      }
    ],
    "validation": [
      {
        "candidate_count": 5523,
        "N_zero_fraction": 0.06807894260365743,
        "collapse_fractions": {
          "k10_eq_k25": 0.11678435632808257,
          "k25_eq_k50": 0.06807894260365743,
          "k50_eq_k100": 0.06807894260365743
        },
        "distinct_k_values": {
          "1": 0.06807894260365743,
          "2": 0.0,
          "3": 0.048705413724425134,
          "4": 0.8832156436719174
        },
        "N_quantiles": [
          0.0,
          8.0,
          12.0,
          20.0,
          48.0,
          3775.0
        ]
      },
      {
        "candidate_count": 5523,
        "N_zero_fraction": 0.06807894260365743,
        "collapse_fractions": {
          "k10_eq_k25": 0.11678435632808257,
          "k25_eq_k50": 0.06807894260365743,
          "k50_eq_k100": 0.06807894260365743
        },
        "distinct_k_values": {
          "1": 0.06807894260365743,
          "2": 0.0,
          "3": 0.048705413724425134,
          "4": 0.8832156436719174
        },
        "N_quantiles": [
          0.0,
          8.0,
          12.0,
          20.0,
          48.0,
          3775.0
        ]
      },
      {
        "candidate_count": 5523,
        "N_zero_fraction": 0.06807894260365743,
        "collapse_fractions": {
          "k10_eq_k25": 0.11678435632808257,
          "k25_eq_k50": 0.06807894260365743,
          "k50_eq_k100": 0.06807894260365743
        },
        "distinct_k_values": {
          "1": 0.06807894260365743,
          "2": 0.0,
          "3": 0.048705413724425134,
          "4": 0.8832156436719174
        },
        "N_quantiles": [
          0.0,
          8.0,
          12.0,
          20.0,
          48.0,
          3775.0
        ]
      }
    ]
  },
  "pubmed": {
    "train": [
      {
        "candidate_count": 73728,
        "N_zero_fraction": 0.1850314670138889,
        "collapse_fractions": {
          "k10_eq_k25": 0.2853325737847222,
          "k25_eq_k50": 0.1850314670138889,
          "k50_eq_k100": 0.1850314670138889
        },
        "distinct_k_values": {
          "1": 0.1850314670138889,
          "2": 0.0,
          "3": 0.10030110677083333,
          "4": 0.7146674262152778
        },
        "N_quantiles": [
          0.0,
          4.0,
          18.0,
          75.0,
          522.0,
          16720.0
        ]
      },
      {
        "candidate_count": 73728,
        "N_zero_fraction": 0.18603515625,
        "collapse_fractions": {
          "k10_eq_k25": 0.2864583333333333,
          "k25_eq_k50": 0.18603515625,
          "k50_eq_k100": 0.18603515625
        },
        "distinct_k_values": {
          "1": 0.18603515625,
          "2": 0.0,
          "3": 0.10042317708333333,
          "4": 0.7135416666666666
        },
        "N_quantiles": [
          0.0,
          4.0,
          18.0,
          74.0,
          522.0,
          16720.0
        ]
      },
      {
        "candidate_count": 73728,
        "N_zero_fraction": 0.1849636501736111,
        "collapse_fractions": {
          "k10_eq_k25": 0.2861192491319444,
          "k25_eq_k50": 0.1849636501736111,
          "k50_eq_k100": 0.1849636501736111
        },
        "distinct_k_values": {
          "1": 0.1849636501736111,
          "2": 0.0,
          "3": 0.10115559895833333,
          "4": 0.7138807508680556
        },
        "N_quantiles": [
          0.0,
          4.0,
          18.0,
          75.0,
          525.0,
          16720.0
        ]
      }
    ],
    "validation": [
      {
        "candidate_count": 46536,
        "N_zero_fraction": 0.14511346054667354,
        "collapse_fractions": {
          "k10_eq_k25": 0.3348160563864535,
          "k25_eq_k50": 0.14511346054667354,
          "k50_eq_k100": 0.14511346054667354
        },
        "distinct_k_values": {
          "1": 0.14511346054667354,
          "2": 0.0,
          "3": 0.18970259583977994,
          "4": 0.6651839436135465
        },
        "N_quantiles": [
          0.0,
          4.0,
          8.0,
          24.0,
          108.0,
          9792.0
        ]
      },
      {
        "candidate_count": 46536,
        "N_zero_fraction": 0.14511346054667354,
        "collapse_fractions": {
          "k10_eq_k25": 0.3348160563864535,
          "k25_eq_k50": 0.14511346054667354,
          "k50_eq_k100": 0.14511346054667354
        },
        "distinct_k_values": {
          "1": 0.14511346054667354,
          "2": 0.0,
          "3": 0.18970259583977994,
          "4": 0.6651839436135465
        },
        "N_quantiles": [
          0.0,
          4.0,
          8.0,
          24.0,
          108.0,
          9792.0
        ]
      },
      {
        "candidate_count": 46536,
        "N_zero_fraction": 0.14511346054667354,
        "collapse_fractions": {
          "k10_eq_k25": 0.3348160563864535,
          "k25_eq_k50": 0.14511346054667354,
          "k50_eq_k100": 0.14511346054667354
        },
        "distinct_k_values": {
          "1": 0.14511346054667354,
          "2": 0.0,
          "3": 0.18970259583977994,
          "4": 0.6651839436135465
        },
        "N_quantiles": [
          0.0,
          4.0,
          8.0,
          24.0,
          108.0,
          9792.0
        ]
      }
    ]
  }
}

## Concentration and ranking diagnostics

{
  "cora": [
    {
      "spearman_mean": 0.9305568957370886,
      "top10_overlap_mean": 0.7685832455240623,
      "top25_overlap_mean": 0.866816732538437
    },
    {
      "spearman_mean": -0.5088260245727347,
      "top10_overlap_mean": 0.04358959430568167,
      "top25_overlap_mean": 0.09704850510589103
    },
    {
      "spearman_mean": -0.9625977242224586,
      "top10_overlap_mean": 0.002914319020788809,
      "top25_overlap_mean": 0.0033676575351337347
    }
  ],
  "pubmed": [
    {
      "spearman_mean": 0.839930928575227,
      "top10_overlap_mean": 0.7622019048857578,
      "top25_overlap_mean": 0.8092647331338576
    },
    {
      "spearman_mean": 0.3768339898312235,
      "top10_overlap_mean": 0.212826521381486,
      "top25_overlap_mean": 0.3641999354372495
    },
    {
      "spearman_mean": -0.38457222163480814,
      "top10_overlap_mean": 0.044520103016334675,
      "top25_overlap_mean": 0.11741821902599402
    }
  ]
}

RCP uses hard argsort indices. Gradients pass to selected relation tokens, but ordinary PyTorch argsort provides no gradient to the linear scorer parameters. No soft sorting is used. This limits interpretation of “learned ranking”; the scorer remains at its initialization during task training.

## Controls and interpretation

RCP_REJECTED_NO_GAIN. RCP does not satisfy both-dataset RAW CE mean/win and Z gates.
RANDOM preserves each candidate token multiset and token count. SINGLE retains T25 only. ABS sorts by token L2 norm. RAW-WIDE is NOT_RUN (optional).

TEST_OPENED: NO
PHASE_B: NOT_RUN
CITESEER: NOT_RUN
INNOVATION_1_MODIFIED: NO
HISTORICAL_EXPERIMENTS_MODIFIED: NO
