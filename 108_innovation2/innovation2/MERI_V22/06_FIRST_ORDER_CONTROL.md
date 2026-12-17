# First-order control

FIRST token = (d_U+d_V)/2 = FF-(CF+FC)/2. Fixed symmetric combination, 16d tokens, mean/max 32d pooled branch, same shared phi and decoder as MERI. No second-order difference and no extra parameters. No coefficient tuning.


## Paired FIRST comparison

{
  "cora": {
    "ce": {
      "mean": -0.0002246294264846016,
      "median": -6.909369473662164e-05,
      "std": 0.000807553184886521,
      "wins": 1,
      "per_seed": [
        0.0004938430127833793,
        -6.909369473662164e-05,
        -0.0010986375975005624
      ]
    },
    "mrr": {
      "mean": -0.0006406774467611435,
      "median": -2.0891655872712356e-05,
      "std": 0.0010916431630440472,
      "wins": 0,
      "per_seed": [
        -2.0891655872712356e-05,
        0.0,
        -0.0019011406844107182
      ]
    },
    "hits10": {
      "mean": 0.0,
      "median": 0.0,
      "std": 0.0,
      "wins": 0,
      "per_seed": [
        0.0,
        0.0,
        0.0
      ]
    },
    "hits20": {
      "mean": 0.0,
      "median": 0.0,
      "std": 0.0,
      "wins": 0,
      "per_seed": [
        0.0,
        0.0,
        0.0
      ]
    },
    "auc": {
      "mean": -3.421571320479563e-05,
      "median": -5.7829374430662384e-05,
      "std": 4.664780897758843e-05,
      "wins": 1,
      "per_seed": [
        1.951741387040684e-05,
        -5.7829374430662384e-05,
        -6.433517905413133e-05
      ]
    }
  },
  "pubmed": {
    "ce": {
      "mean": -0.00034267040164745005,
      "median": -0.0008603928368430269,
      "std": 0.0013166194785595403,
      "wins": 1,
      "per_seed": [
        -0.0013217346508665323,
        0.0011541162827672091,
        -0.0008603928368430269
      ]
    },
    "mrr": {
      "mean": -0.0004246321935851653,
      "median": -0.0010650976580579563,
      "std": 0.0016660452374738792,
      "wins": 1,
      "per_seed": [
        -0.0016754054208927283,
        0.0014666064981951887,
        -0.0010650976580579563
      ]
    },
    "hits10": {
      "mean": 0.0,
      "median": 0.0,
      "std": 0.0,
      "wins": 0,
      "per_seed": [
        0.0,
        0.0,
        0.0
      ]
    },
    "hits20": {
      "mean": 0.0,
      "median": 0.0,
      "std": 0.0,
      "wins": 0,
      "per_seed": [
        0.0,
        0.0,
        0.0
      ]
    },
    "auc": {
      "mean": -1.7541783962774875e-05,
      "median": -2.6075945861570027e-05,
      "std": 5.386535664029274e-05,
      "wins": 1,
      "per_seed": [
        -2.6075945861570027e-05,
        -6.663060902667439e-05,
        4.0081202999919796e-05
      ]
    }
  }
}

Mixed-effect necessity requires positive mean CE gain over FIRST on both datasets.
