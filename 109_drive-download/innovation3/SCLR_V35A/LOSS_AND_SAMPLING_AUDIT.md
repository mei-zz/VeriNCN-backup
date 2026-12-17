# V35A Loss and Sampling Audit

## Frozen protocol boundary

- Workspace: DCDLP-main; local Git commit `5da7af3d282f4378b128a0ef8fb7f2e3503a9c74`.
- Frozen R-HSPE (75 parameters) and DSR R/G/P experts plus router are loaded from source snapshots and hash-checked. Historical method files and result folders are read-only.
- The V34A loader opens only the `x.npy` and `train.npy` ZIP members. It never reads historical validation or test arrays. Inner 80/10/10 discovery/confirmation edges are made only from source `train` positives.
- Every saved status/result includes `test_opened: false`; no test inference path is used.

## Groups and masking

Each inner-training positive receives eight fixed, unique endpoint-corruption negatives. Candidate pairs are canonicalized as unordered pairs. Their Blake2b key parity allocates odd keys to the training negative pool and even keys to the evaluation pool. Training negatives exclude inner-training positives only; discovery/confirmation negatives exclude the entire source training-positive pool and are mutually disjoint. Training and evaluation negative groups are explicitly checked for intersection.

This preserves the task's train-visible-only training sampler. A withheld source training positive can therefore still be sampled as a training negative. This residual false-negative risk is reported and is not filtered using discovery or confirmation labels.

The NCNC graph mask follows the official minibatch rule: remove the minibatch's positive edges from the adjacency before computing node states. Frozen R-HSPE candidate features additionally remove each queried positive edge using its target mask. Structural descriptors are constructed from the inner-training graph only. Feature groups and updates are shared across A0–A6.

## Loss definitions

For a positive score `s+` and its eight negative scores `s-j`:

- A0 uses the official equal-class BCE form: mean `softplus(-s+)` plus mean `softplus(s-)`.
- A1 uses `logsumexp([s+, s-1, ..., s-8]) - s+`.
- A2 uses detached dynamic weights `1 + sigmoid(s-j - s+)`, normalized to mean one per group, inside the listwise denominator.
- A3 uses fixed RBF similarities between the positive and each negative, measured over train-standardized frozen R-HSPE, GRAPH and PBD descriptors. The bandwidth is fitted only on inner-training positive descriptors. Weights are clipped to 0.05 and normalized to group mean one.
- A4 cyclically deranges each A3 weight vector within its own eight-negative group. This preserves the exact per-group weight marginal and breaks the negative-to-weight correspondence.
- A5 uses the same RBF construction over the frozen GRAPH descriptor only.
- A6 uses M1 (NCNC + R-HSPE) with the same A3 structural weights.

All arms use the same fixed positive/negative groups, paired seed, minibatch order, optimizer family, learning rates, five epochs and final-epoch evaluation. A0–A5 have identical M3 structure and 308 added trainable parameters; A6 has 75 added parameters by design as M1.

## Prechecks and limitations

Before training, the runner checks: source hashes; train/evaluation sampler disjointness; candidate endpoint-swap canonicalization; exact P3 equality against the independent path counter; brute-force simple-path toy cases; target-edge masking; finite/nonconstant A3 weights; and Pearson/Spearman association between initial A3 structural weights and normalized A2 score-hardness weights on the first 128 seed-0 training groups per dataset.

The score-hardness association audit is descriptive: it uses a freshly initialized model in evaluation mode. A2 itself recomputes detached score-hardness weights during training. Weights only prioritize unobserved pairs; they cannot determine whether an unobserved edge is truly negative. The discovery and confirmation populations are train-derived, not independent external datasets.
