# V35A Final Report

STATUS: CONDITIONAL_PHASES_COMPLETE
WORKSPACE: DCDLP-main
TEST_OPENED: NO
INNOVATION_1_MODIFIED: NO
INNOVATION_2_MODIFIED: NO

## DISCOVERY

### cora

| Arm | MRR | CE | Hits@10 | Hits@20 | AUC |
|---|---:|---:|---:|---:|---:|
| A0 | 0.638889 | 0.708447 | 0.941220 | 1.000000 | 0.861535 |
| A1 | 0.686440 | 0.609964 | 0.965030 | 1.000000 | 0.911695 |
| A2 | 0.687447 | 0.594707 | 0.967262 | 1.000000 | 0.911999 |
| A3 | 0.684953 | 0.548612 | 0.965774 | 1.000000 | 0.911728 |
| A4 | 0.681011 | 0.601899 | 0.962798 | 1.000000 | 0.910954 |
| A5 | 0.684527 | 0.549278 | 0.965030 | 1.000000 | 0.911305 |
| A6 | 0.683478 | 0.551974 | 0.965774 | 1.000000 | 0.913110 |

Paired A3 contrasts:
- A3_vs_A0 MRR: mean 0.046064, wins 3/3, deltas 0.042495,0.076285,0.019413
- A3_vs_A1 MRR: mean -0.001487, wins 1/3, deltas 0.000984,-0.000379,-0.005065
- A3_vs_A2 MRR: mean -0.002494, wins 1/3, deltas -0.003446,0.000326,-0.004360
- A3_vs_A4 MRR: mean 0.003942, wins 3/3, deltas 0.003513,0.001989,0.006325
- A3_vs_A5 MRR: mean 0.000427, wins 2/3, deltas -0.001166,0.000720,0.001726
### pubmed

| Arm | MRR | CE | Hits@10 | Hits@20 | AUC |
|---|---:|---:|---:|---:|---:|
| A0 | 0.802718 | 0.277083 | 0.995487 | 1.000000 | 0.960007 |
| A1 | 0.840412 | 0.266569 | 0.997257 | 1.000000 | 0.966819 |
| A2 | 0.839621 | 0.247509 | 0.997257 | 1.000000 | 0.966849 |
| A3 | 0.842021 | 0.250400 | 0.998053 | 1.000000 | 0.966704 |
| A4 | 0.841351 | 0.248129 | 0.997345 | 1.000000 | 0.967116 |
| A5 | 0.841387 | 0.254531 | 0.997788 | 1.000000 | 0.966656 |
| A6 | 0.830548 | 0.253047 | 0.998230 | 1.000000 | 0.963879 |

Paired A3 contrasts:
- A3_vs_A0 MRR: mean 0.039302, wins 3/3, deltas 0.027461,0.035202,0.055244
- A3_vs_A1 MRR: mean 0.001609, wins 3/3, deltas 0.002845,0.001036,0.000946
- A3_vs_A2 MRR: mean 0.002399, wins 3/3, deltas 0.001156,0.002517,0.003525
- A3_vs_A4 MRR: mean 0.000670, wins 2/3, deltas 0.001717,0.000627,-0.000335
- A3_vs_A5 MRR: mean 0.000634, wins 3/3, deltas 0.000547,0.000427,0.000927
### citeseer

| Arm | MRR | CE | Hits@10 | Hits@20 | AUC |
|---|---:|---:|---:|---:|---:|
| A0 | 0.780029 | 0.390012 | 0.983635 | 1.000000 | 0.944393 |
| A1 | 0.794934 | 0.348522 | 0.985357 | 1.000000 | 0.950058 |
| A2 | 0.799909 | 0.348224 | 0.992248 | 1.000000 | 0.952496 |
| A3 | 0.800211 | 0.356431 | 0.987080 | 1.000000 | 0.952510 |
| A4 | 0.794434 | 0.378051 | 0.989664 | 1.000000 | 0.951253 |
| A5 | 0.797352 | 0.337528 | 0.990525 | 1.000000 | 0.952830 |
| A6 | 0.820304 | 0.443369 | 0.984496 | 0.999139 | 0.948124 |

Paired A3 contrasts:
- A3_vs_A0 MRR: mean 0.020182, wins 2/3, deltas 0.025351,-0.009085,0.044279
- A3_vs_A1 MRR: mean 0.005277, wins 2/3, deltas 0.015837,-0.017760,0.017753
- A3_vs_A2 MRR: mean 0.000302, wins 2/3, deltas 0.006309,-0.017653,0.012248
- A3_vs_A4 MRR: mean 0.005776, wins 2/3, deltas 0.007852,-0.008070,0.017547
- A3_vs_A5 MRR: mean 0.002859, wins 1/3, deltas -0.002153,-0.000309,0.011038
## CONFIRMATION

### cora

| Arm | MRR | CE | Hits@10 | Hits@20 | AUC |
|---|---:|---:|---:|---:|---:|
| A0 | 0.621867 | 0.642382 | 0.905333 | 1.000000 | 0.842046 |
| A1 | 0.724896 | 0.861269 | 0.974667 | 1.000000 | 0.926121 |
| A2 | 0.725443 | 0.859996 | 0.976000 | 1.000000 | 0.925902 |
| A3 | 0.723012 | 0.882168 | 0.976444 | 1.000000 | 0.926644 |
| A4 | 0.722724 | 0.974983 | 0.977333 | 1.000000 | 0.925505 |
| A5 | 0.724435 | 0.836703 | 0.976889 | 1.000000 | 0.926151 |
| A6 | 0.723106 | 0.873124 | 0.976000 | 1.000000 | 0.926037 |

Paired A3 contrasts:
- A3_vs_A0 MRR: mean 0.101146, wins 5/5, deltas 0.131427,0.112542,0.058043,0.076549,0.127167
- A3_vs_A1 MRR: mean -0.001884, wins 1/5, deltas -0.002481,0.002884,-0.000925,-0.004581,-0.004315
- A3_vs_A2 MRR: mean -0.002431, wins 2/5, deltas -0.007038,0.006581,0.002008,-0.007782,-0.005923
- A3_vs_A4 MRR: mean 0.000289, wins 1/5, deltas -0.001543,0.009432,-0.001099,-0.000015,-0.005332
- A3_vs_A5 MRR: mean -0.001422, wins 2/5, deltas -0.005317,0.006979,0.001628,-0.004442,-0.005961
### pubmed

| Arm | MRR | CE | Hits@10 | Hits@20 | AUC |
|---|---:|---:|---:|---:|---:|
| A0 | 0.721120 | 0.324930 | 0.988963 | 1.000000 | 0.926348 |
| A1 | 0.813614 | 0.272712 | 0.995596 | 1.000000 | 0.958330 |
| A2 | 0.817466 | 0.286384 | 0.996232 | 1.000000 | 0.960078 |
| A3 | 0.822782 | 0.285747 | 0.996285 | 1.000000 | 0.960566 |
| A4 | 0.818675 | 0.288398 | 0.996339 | 1.000000 | 0.960035 |
| A5 | 0.814969 | 0.299780 | 0.995808 | 0.999947 | 0.958873 |
| A6 | 0.804276 | 0.274715 | 0.996073 | 0.999947 | 0.954908 |

Paired A3 contrasts:
- A3_vs_A0 MRR: mean 0.101661, wins 5/5, deltas 0.038403,0.174377,0.138359,0.106567,0.050600
- A3_vs_A1 MRR: mean 0.009168, wins 4/5, deltas -0.001479,0.026704,0.002592,0.013802,0.004219
- A3_vs_A2 MRR: mean 0.005316, wins 4/5, deltas 0.001678,0.009858,0.003245,0.012548,-0.000750
- A3_vs_A4 MRR: mean 0.004106, wins 2/5, deltas -0.003015,0.024309,-0.000775,-0.002414,0.002426
- A3_vs_A5 MRR: mean 0.007813, wins 4/5, deltas 0.001359,0.026403,-0.000839,0.010954,0.001186
### citeseer

| Arm | MRR | CE | Hits@10 | Hits@20 | AUC |
|---|---:|---:|---:|---:|---:|
| A0 | 0.811770 | 0.280861 | 0.975711 | 0.999483 | 0.944799 |
| A1 | 0.820924 | 0.243559 | 0.971576 | 0.998966 | 0.944573 |
| A2 | 0.816517 | 0.235123 | 0.972093 | 0.997933 | 0.943551 |
| A3 | 0.815403 | 0.242023 | 0.970026 | 0.998450 | 0.942020 |
| A4 | 0.816415 | 0.234940 | 0.972610 | 0.998450 | 0.943537 |
| A5 | 0.818960 | 0.223689 | 0.969509 | 0.997933 | 0.940879 |
| A6 | 0.834801 | 0.325336 | 0.980879 | 0.999483 | 0.947948 |

Paired A3 contrasts:
- A3_vs_A0 MRR: mean 0.003634, wins 2/5, deltas 0.007229,-0.002858,0.017546,-0.002315,-0.001433
- A3_vs_A1 MRR: mean -0.005521, wins 2/5, deltas -0.016849,-0.016150,0.018442,0.007557,-0.020603
- A3_vs_A2 MRR: mean -0.001114, wins 2/5, deltas -0.012976,-0.006942,0.020401,0.011815,-0.017867
- A3_vs_A4 MRR: mean -0.001012, wins 2/5, deltas -0.013332,-0.009111,0.021009,0.015965,-0.019591
- A3_vs_A5 MRR: mean -0.003557, wins 2/5, deltas -0.010310,0.010742,0.012773,-0.023654,-0.007334

## Decision

PERFORMANCE_GAIN: EXPLORATORY
STRUCTURE_CONDITIONING_GAIN: UNRESOLVED
BEATS_GENERIC_LISTWISE: NO
BEATS_SCORE_HARDNESS: NO
NOVELTY_STATUS: HIGH_OVERLAP_RISK

Gelato (KDD 2025) already uses N-pair ranking loss and a partition-based hard-negative training sampler. V35A therefore treats ordinary ranking as a generic control and asks whether structure-conditioned weights add value beyond it. HeaRT (NeurIPS 2023) establishes heuristic-related hard negatives for evaluation; it does not by itself establish novelty for structure-weighted training. Structural hard-negative weighting has broad prior-art overlap; metric gains alone do not establish novelty.

The 5-epoch discovery checkpoint is fixed-final, with no validation checkpoint selection. Fresh confirmation results are generated only after the frozen discovery gate. The 20-epoch run is a separate robustness protocol. Paired per-seed metrics, exact sign-flip contrasts, scores, checkpoint hashes and loss traces are in the phase JSON and run folders.

## Sampling and leakage audit

Training negatives are generated from inner-training-visible graph information, exclude only inner-training positives, use a fixed canonical-pair hash partition separate from evaluation negatives, and are never drawn from evaluation candidate arrays. Evaluation negatives exclude all source TRAIN positives. No held-out labels are passed to feature builders, weighting functions, optimizers or gates. Training negatives can still include positives held out from inner training; this is an unavoidable false-negative risk when sampling only from the visible inner-training graph and is documented without label-based filtering. Target masking removes each queried positive from the structural feature graph; NCNC removes minibatch positive edges using the original official mask semantics.

## Novelty references

- Gelato: [Attribute-Enhanced Similarity Ranking for Sparse Link Prediction](https://arxiv.org/abs/2412.00261), KDD 2025. It explicitly introduces N-pair link prediction loss and partitioning-based hard negative sampling.
- HeaRT: [Evaluating Graph Neural Networks for Link Prediction: Current Pitfalls and New Benchmarking](https://papers.nips.cc/paper_files/paper/2023/hash/0be50b4590f1c5fdf4c8feddd63c4f67-Abstract-Datasets_and_Benchmarks.html), NeurIPS 2023 Datasets and Benchmarks Track. It proposes query-tailored heuristic-related hard negatives for evaluation.

No historical test inputs or labels were read. The V3.1 manuscript was read for context but was not modified.

## Resume audit

[
  {
    "phase": "DISCOVERY",
    "dataset": "cora",
    "seed": 0,
    "arm": "A0",
    "prior_runner_sha256": "9b3862b02b7b71344b85dc32ba55f0b39ca5ae458ccba1b69edbb204cd494519",
    "current_runner_sha256": "0bf7890504c1f3154b80bc66944a24b9abd7f0323f1460367e7ee081e9c20091",
    "train_negative_sha256": "c2aec6cc967d4e62b90ad6835bdbc4c4d63d553c7bd9599fb55f0ec6a4996c8c",
    "eval_hash": "d8122b770a8e66c04c70f16ac16c23075b1f983d62d92f0950d9e22c65a16032",
    "checkpoint_sha256": "5d1b8760b2e4f37a9114e2a2bfd6621af749bb5a4d0573f51e2d719a14ad634b",
    "score_sha256": "1f7839e6e1219750596930f4b61d5fc3915441f4eee1225ef954f7fd2e320a2d",
    "compatibility_reason": "Only the A4 NumPy-to-CUDA derangement index conversion changed after these completed A0-A3 runs; objective, host, splits, groups and update schedule for these arms are unchanged."
  },
  {
    "phase": "DISCOVERY",
    "dataset": "cora",
    "seed": 0,
    "arm": "A1",
    "prior_runner_sha256": "9b3862b02b7b71344b85dc32ba55f0b39ca5ae458ccba1b69edbb204cd494519",
    "current_runner_sha256": "0bf7890504c1f3154b80bc66944a24b9abd7f0323f1460367e7ee081e9c20091",
    "train_negative_sha256": "c2aec6cc967d4e62b90ad6835bdbc4c4d63d553c7bd9599fb55f0ec6a4996c8c",
    "eval_hash": "d8122b770a8e66c04c70f16ac16c23075b1f983d62d92f0950d9e22c65a16032",
    "checkpoint_sha256": "46b76243e2d947aa6ae20d2313de8fbc6f2191e8b02bdab7a3fb37342abc2d83",
    "score_sha256": "6faa8812c9d8285dd254dc0063488135b243ca9228e32f946a79f89be3c53f95",
    "compatibility_reason": "Only the A4 NumPy-to-CUDA derangement index conversion changed after these completed A0-A3 runs; objective, host, splits, groups and update schedule for these arms are unchanged."
  },
  {
    "phase": "DISCOVERY",
    "dataset": "cora",
    "seed": 0,
    "arm": "A2",
    "prior_runner_sha256": "9b3862b02b7b71344b85dc32ba55f0b39ca5ae458ccba1b69edbb204cd494519",
    "current_runner_sha256": "0bf7890504c1f3154b80bc66944a24b9abd7f0323f1460367e7ee081e9c20091",
    "train_negative_sha256": "c2aec6cc967d4e62b90ad6835bdbc4c4d63d553c7bd9599fb55f0ec6a4996c8c",
    "eval_hash": "d8122b770a8e66c04c70f16ac16c23075b1f983d62d92f0950d9e22c65a16032",
    "checkpoint_sha256": "23d7f36843413a1db617ec05e7b98b912a3b1f13bb94fa5760547359d14dce35",
    "score_sha256": "c4ac351fd0dcee1279d1a72d4ac87f894e06b551dd3b7cab8db819a1c0a6e34f",
    "compatibility_reason": "Only the A4 NumPy-to-CUDA derangement index conversion changed after these completed A0-A3 runs; objective, host, splits, groups and update schedule for these arms are unchanged."
  },
  {
    "phase": "DISCOVERY",
    "dataset": "cora",
    "seed": 0,
    "arm": "A3",
    "prior_runner_sha256": "9b3862b02b7b71344b85dc32ba55f0b39ca5ae458ccba1b69edbb204cd494519",
    "current_runner_sha256": "0bf7890504c1f3154b80bc66944a24b9abd7f0323f1460367e7ee081e9c20091",
    "train_negative_sha256": "c2aec6cc967d4e62b90ad6835bdbc4c4d63d553c7bd9599fb55f0ec6a4996c8c",
    "eval_hash": "d8122b770a8e66c04c70f16ac16c23075b1f983d62d92f0950d9e22c65a16032",
    "checkpoint_sha256": "976d2ba12c1c554f78749a1168fad7b038b33d3058f6a489d5a0eaac242288d1",
    "score_sha256": "98bf3e3935e8a6a9a210122f9c8f470f02c4484847626b0f62192de60f2b75b0",
    "compatibility_reason": "Only the A4 NumPy-to-CUDA derangement index conversion changed after these completed A0-A3 runs; objective, host, splits, groups and update schedule for these arms are unchanged."
  }
]
