# RESP_SET cross-network validation on ogbl-collab

Task `L3_RESP_SET_COLLAB100_20261021`, workspace `DCDLP-main`. This is the next bounded validation step for the frozen RESP_SET L3 candidate. No architecture search, new graph split, historical test access, manuscript editing, or plots.

## Frozen arms and budget

- Dataset: official `ogbl-collab` train/validation split only.
- Arms: `M0` = frozen NCNC + existing R/G/P semantic fusion and its DSR gate, with the old additive 33-parameter L3 score head disabled while the original scalar `r` remains in the gate; `RESP_SET` = same host plus the frozen 1,169-parameter deletion-response set head; `RAW_SET` = same head, pooling, parameter count and initialization, replacing only `[Δq, Δb]` with `[cross cosine, own cosine]`.
- Seeds 0,1,2; 100 epochs; fixed epoch 100 primary, with 20 and 50 epoch validation checkpoints as diagnostics. Nine new fits. No validation-selected checkpoint.
- Paired initialization, optimizer groups, learning rates, training negatives, candidate population, masking, and graph host follow the existing `PAPER_OGBL_COLLAB_20261019` protocol. External NCNC/BUDDY/SOC 100-epoch validation results are reused from `SOC_EXTERNAL_LONG100_20261020` when hashes agree; no baseline retraining.

## Features

For each candidate and each target-masked endpoint neighbor event, the six RESP_SET token fields are `[Δq, Δb, log1p(masked endpoint degree), log1p(witness degree), common-neighbor flag, endpoint coherence]`. `RAW_SET` swaps the first two for `[endpoint-cross cosine, endpoint-own cosine]`. The set encoder and readout are identical. All candidate events are exact and uncapped. The token event cache is volatile `/dev/shm` storage; datasets, scripts, weights, and result files remain on disk.

Normalization uses only training-positive and paired fixed training-negative occurrences for each seed. Validation labels are not used for feature construction or normalization. Every candidate edge is removed from the neighbor summary when it occurs in the training graph. Test data are neither opened nor deserialized.

## Metrics and reporting

Primary: official validation Hits@50 against the official 100,000-negative pool. Secondary: Hits@10/20/100, global-pool MRR, AP, AUC and CE. Report every seed and all three arms. `global_pool_mrr` is distinct from citation 1:20 MRR. The old SOC100 external result is a system-level comparator, not an attribution control; only M0/RESP_SET/RAW_SET contrasts isolate the new L3 addition.

## Resource and stopping rule

V100 16GB, one training worker to avoid duplicating a roughly 3.8GB event tensor and the full-graph NCNC allocation. Feature preparation uses 32 Numba threads and writes exact event features to shared memory, retaining at least 4GB there. Server disk remains above 2GB. The detached controller starts only after toy exactness, three full-batch smoke gradients, finite loss, equal parameter counts, and peak-memory gate pass. After first training progress is verified, the interactive session ends; the detached controller continues and records status/logs.
