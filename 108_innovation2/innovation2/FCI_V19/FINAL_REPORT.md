# FCI V19 structural validation

FINAL_STATUS: FCI_REJECTED_NO_GAIN
REASON: FCI does not consistently beat RAW and Z on both datasets.

## Algebraic sanity and exact deterministic duplicates

{
  "state": "PASS",
  "checks": [
    {
      "device": "cpu",
      "additive_max_abs": 7.450580596923828e-07,
      "injection_centering_max_abs": 7.152557373046875e-07,
      "injected_cell_recovered_max_abs": 4.0978193283081055e-07,
      "tolerance": 1e-05,
      "pass": true,
      "packed_vs_reference_max_abs": 0.0
    },
    {
      "device": "cuda",
      "additive_max_abs": 7.450580596923828e-07,
      "injection_centering_max_abs": 7.711350917816162e-07,
      "injected_cell_recovered_max_abs": 4.76837158203125e-07,
      "tolerance": 1e-05,
      "pass": true,
      "packed_vs_reference_max_abs": 3.5762786865234375e-07
    }
  ]
}
{
  "state": "PASS",
  "pairs": [
    {
      "variant": "FCI",
      "checkpoint_hashes": [
        "b184e5bc5a1ba5288044cb410db02a271bfb52294448274dcac4f11f11a14b4a",
        "b184e5bc5a1ba5288044cb410db02a271bfb52294448274dcac4f11f11a14b4a"
      ],
      "score_hashes": [
        "aa64c74247152aadf655deae47e331d44c65c9cc880ce0a7c63603a676409fa7",
        "aa64c74247152aadf655deae47e331d44c65c9cc880ce0a7c63603a676409fa7"
      ],
      "training_trace_equal": true,
      "pass": true
    },
    {
      "variant": "DIRECT",
      "checkpoint_hashes": [
        "09598edf9b2735af2ea21d05105d3d4ee18cd5d3730a83a2359646fd15bba1f9",
        "09598edf9b2735af2ea21d05105d3d4ee18cd5d3730a83a2359646fd15bba1f9"
      ],
      "score_hashes": [
        "9c183ea1aeeb9852e572043852a65e4cdfccfe51c4b7d53b0c4e5ab2e40d3c4d",
        "9c183ea1aeeb9852e572043852a65e4cdfccfe51c4b7d53b0c4e5ab2e40d3c4d"
      ],
      "training_trace_equal": true,
      "pass": true
    },
    {
      "variant": "SHUFFLE",
      "checkpoint_hashes": [
        "dda0f1c727c06affe5fb6023d2c1f276d076d6086481b1aadda787921e450ba7",
        "dda0f1c727c06affe5fb6023d2c1f276d076d6086481b1aadda787921e450ba7"
      ],
      "score_hashes": [
        "0f2675cd3e5db921b0dc3f2f553a6712f913e340e3c2e56a0d48e855d7463d3c",
        "0f2675cd3e5db921b0dc3f2f553a6712f913e340e3c2e56a0d48e855d7463d3c"
      ],
      "training_trace_equal": true,
      "pass": true
    }
  ],
  "cached_feature_hashes_unchanged": true,
  "test_accessed": false
}

## Paired validation effects

| Dataset | FCI vs | Mean DeltaCE | Median DeltaCE | CE wins | Mean DeltaMRR |
|---|---|---:|---:|---:|---:|
| cora | FCI_vs_Z | 0.003637990866 | 0.005108051628 | 2/3 | -0.004832102319 |
| cora | FCI_vs_RAW | 0.001320659189 | 0.002823750347 | 2/3 | -0.004973404123 |
| cora | FCI_vs_DIRECT | 0.001113688562 | 0.0009987298259 | 3/3 | -0.0004118364385 |
| cora | FCI_vs_SHUFFLE | 0.0002647209876 | 0.0002614130631 | 3/3 | -0.0001348672451 |
| cora | FCI_vs_FCI_U | 0.0002051092187 | 0.0002147917178 | 3/3 | -6.337135615e-05 |
| cora | FCI_vs_FCI_V | -6.415244689e-05 | 5.991757516e-05 | 2/3 | -0.0004939715966 |
| pubmed | FCI_vs_Z | 0.00319015253 | -0.0004075569486 | 1/3 | 0.003742303708 |
| pubmed | FCI_vs_RAW | -0.00188485246 | -0.002315529095 | 1/3 | 0.0007605582177 |
| pubmed | FCI_vs_DIRECT | -0.001517937034 | -0.0004811798023 | 1/3 | 0.0001880715554 |
| pubmed | FCI_vs_SHUFFLE | -0.0008891780432 | -0.0005362826191 | 1/3 | -0.001556361016 |
| pubmed | FCI_vs_FCI_U | -0.001376541156 | -0.0006664925308 | 1/3 | -0.0004455983247 |
| pubmed | FCI_vs_FCI_V | -0.001228704542 | -0.0005816649684 | 1/3 | 0.000327589328 |

## Candidate validity and mechanism diagnostics

{
  "state": "COMPLETE",
  "datasets": {
    "cora": [
      {
        "seed": 0,
        "train": {
          "population": "all epoch1 positive and negative train candidates",
          "count": 6912,
          "fraction_m_lt2": 0.04861111111111111,
          "fraction_n_lt2": 0.0546875,
          "contrast_valid_fraction": 0.9045138888888888
        },
        "validation": {
          "population_candidates": 5523,
          "fraction_m_lt2": 0.033134166214014125,
          "fraction_n_lt2": 0.035669020459894986,
          "contrast_valid_fraction": 0.9319210573963426
        }
      },
      {
        "seed": 1,
        "train": {
          "population": "all epoch1 positive and negative train candidates",
          "count": 6912,
          "fraction_m_lt2": 0.047309027777777776,
          "fraction_n_lt2": 0.05570023148148148,
          "contrast_valid_fraction": 0.9042245370370371
        },
        "validation": {
          "population_candidates": 5523,
          "fraction_m_lt2": 0.033134166214014125,
          "fraction_n_lt2": 0.035669020459894986,
          "contrast_valid_fraction": 0.9319210573963426
        }
      },
      {
        "seed": 2,
        "train": {
          "population": "all epoch1 positive and negative train candidates",
          "count": 6912,
          "fraction_m_lt2": 0.04528356481481482,
          "fraction_n_lt2": 0.05063657407407408,
          "contrast_valid_fraction": 0.9111689814814815
        },
        "validation": {
          "population_candidates": 5523,
          "fraction_m_lt2": 0.033134166214014125,
          "fraction_n_lt2": 0.035669020459894986,
          "contrast_valid_fraction": 0.9319210573963426
        }
      }
    ],
    "pubmed": [
      {
        "seed": 0,
        "train": {
          "population": "all epoch1 positive and negative train candidates",
          "count": 73728,
          "fraction_m_lt2": 0.09343804253472222,
          "fraction_n_lt2": 0.0941433376736111,
          "contrast_valid_fraction": 0.8149685329861112
        },
        "validation": {
          "population_candidates": 46536,
          "fraction_m_lt2": 0.0751246346914217,
          "fraction_n_lt2": 0.07536101083032491,
          "contrast_valid_fraction": 0.8548865394533265
        }
      },
      {
        "seed": 1,
        "train": {
          "population": "all epoch1 positive and negative train candidates",
          "count": 73728,
          "fraction_m_lt2": 0.09392632378472222,
          "fraction_n_lt2": 0.094970703125,
          "contrast_valid_fraction": 0.81396484375
        },
        "validation": {
          "population_candidates": 46536,
          "fraction_m_lt2": 0.0751246346914217,
          "fraction_n_lt2": 0.07536101083032491,
          "contrast_valid_fraction": 0.8548865394533265
        }
      },
      {
        "seed": 2,
        "train": {
          "population": "all epoch1 positive and negative train candidates",
          "count": 73728,
          "fraction_m_lt2": 0.09318033854166667,
          "fraction_n_lt2": 0.09437391493055555,
          "contrast_valid_fraction": 0.8150363498263888
        },
        "validation": {
          "population_candidates": 46536,
          "fraction_m_lt2": 0.0751246346914217,
          "fraction_n_lt2": 0.07536101083032491,
          "contrast_valid_fraction": 0.8548865394533265
        }
      }
    ]
  }
}
09_FCI_DIAGNOSTICS.json contains per-seed token/factor/contrast norm distributions, aligned true-vs-shuffle MAD/cosine/norm ratio, and train-only linear-probe validation R2/MSE/cosine. Diagnostics never change training or method selection.

{
  "cora": [
    {
      "state": "COMPLETE",
      "R2": 0.13855696400728135,
      "MSE": 0.0001516029937770004,
      "cosine_mean": 0.33875066015760036,
      "train_tokens": 50000,
      "validation_tokens": 100000,
      "fit": "train-only ordinary least squares Linear(r)->c with intercept",
      "sampling": "first 50000 valid train tokens and first 100000 valid validation tokens in fixed canonical candidate order",
      "feedback_to_training": false
    },
    {
      "state": "COMPLETE",
      "R2": 0.12935207094147383,
      "MSE": 0.00014071536996741564,
      "cosine_mean": 0.3596643078764726,
      "train_tokens": 50000,
      "validation_tokens": 100000,
      "fit": "train-only ordinary least squares Linear(r)->c with intercept",
      "sampling": "first 50000 valid train tokens and first 100000 valid validation tokens in fixed canonical candidate order",
      "feedback_to_training": false
    },
    {
      "state": "COMPLETE",
      "R2": 0.21304850518097296,
      "MSE": 0.002737364635574413,
      "cosine_mean": 0.4102509230035352,
      "train_tokens": 50000,
      "validation_tokens": 100000,
      "fit": "train-only ordinary least squares Linear(r)->c with intercept",
      "sampling": "first 50000 valid train tokens and first 100000 valid validation tokens in fixed canonical candidate order",
      "feedback_to_training": false
    }
  ],
  "pubmed": [
    {
      "state": "COMPLETE",
      "R2": 0.2743258861201051,
      "MSE": 0.004553449360454604,
      "cosine_mean": 0.4957867703365445,
      "train_tokens": 50000,
      "validation_tokens": 100000,
      "fit": "train-only ordinary least squares Linear(r)->c with intercept",
      "sampling": "first 50000 valid train tokens and first 100000 valid validation tokens in fixed canonical candidate order",
      "feedback_to_training": false
    },
    {
      "state": "COMPLETE",
      "R2": 0.17836829081834504,
      "MSE": 0.0006931891409753343,
      "cosine_mean": 0.417989350769303,
      "train_tokens": 50000,
      "validation_tokens": 100000,
      "fit": "train-only ordinary least squares Linear(r)->c with intercept",
      "sampling": "first 50000 valid train tokens and first 100000 valid validation tokens in fixed canonical candidate order",
      "feedback_to_training": false
    },
    {
      "state": "COMPLETE",
      "R2": 0.3586320110054435,
      "MSE": 0.01030650392348988,
      "cosine_mean": 0.5198824461653292,
      "train_tokens": 50000,
      "validation_tokens": 100000,
      "fit": "train-only ordinary least squares Linear(r)->c with intercept",
      "sampling": "first 50000 valid train tokens and first 100000 valid validation tokens in fixed canonical candidate order",
      "feedback_to_training": false
    }
  ]
}

## Capacity and factor identity

FCI, DIRECT, SHUFFLE and one-sided arms have equal trainable parameter counts and identical initialization streams. RAW pooling uses the exact original phi tensors. Shuffle preserves the token multiset and counts and is aligned back to original token identity for field diagnostics.

## Ranking and decision

{
  "cora": {
    "gates": {
      "RAW_mean_CE": true,
      "RAW_seed_wins": true,
      "DIRECT_mean_CE": true,
      "SHUFFLE_mean_CE": true,
      "Z_mean_CE": true
    },
    "ranking": "RANKING_DEGRADED"
  },
  "pubmed": {
    "gates": {
      "RAW_mean_CE": false,
      "RAW_seed_wins": false,
      "DIRECT_mean_CE": false,
      "SHUFFLE_mean_CE": false,
      "Z_mean_CE": true
    },
    "ranking": "RANKING_IMPROVED"
  }
}

## Conclusion

FCI_REJECTED_NO_GAIN. FCI does not consistently beat RAW and Z on both datasets.

TEST_OPENED: NO
INNOVATION_1_MODIFIED: NO
HISTORICAL_CHRI_MODIFIED: NO
CITESEER_RUN: NO
No novelty or causal-interaction claim is made. The task ends at the preregistered five-epoch three-seed structural screen.
