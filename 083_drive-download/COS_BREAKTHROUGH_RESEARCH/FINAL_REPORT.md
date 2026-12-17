# COS convergence screen — final report

## Status

All 48 planned training trajectories completed: 2 datasets × 3 seeds × 8 arms, 20 epochs each. No training process remains (server RUN_STATUS says complete; poll showed zero runner processes and GPU at 0%). Test access is explicitly false in the run status and each result record. This is validation-only evidence.

## Protocol and integrity

M3 and the seven 33-parameter controls used paired dataset/seed blocks. All six dataset×seed blocks passed: common train/validation input hashes; common backbone initialization; identical negative/permutation/RNG traces across arms; matched adapter initial hashes and 33 extra parameters. COS_RAW differs only in standardization as specified. Epoch 20 is the fixed final checkpoint; early-stop values are exploratory diagnostics. Full raw per-arm results and epoch snapshots are retained under `runtime/training/`; aggregate audit is `runtime/POSTRUN_AUDIT.json`.

## Final checkpoint validation metrics (epoch 20; mean ± sample SD over seeds 0–2)

| Dataset | Arm | MRR | CE | Hits@10 | Hits@20 | AUC |
|---|---|---:|---:|---:|---:|---:|
| cora | M3 | 0.78522 ± 0.01568 | 0.34511 ± 0.06347 | 0.97972 ± 0.00220 | 1.00000 ± 0.00000 | 0.95171 ± 0.00490 |
| cora | COS | 0.80644 ± 0.01969 | 0.38207 ± 0.07856 | 0.98226 ± 0.00220 | 1.00000 ± 0.00000 | 0.95266 ± 0.00859 |
| cora | ZERO | 0.78714 ± 0.01401 | 0.36540 ± 0.07414 | 0.97972 ± 0.00220 | 1.00000 ± 0.00000 | 0.95090 ± 0.00580 |
| cora | RANDOM | 0.78665 ± 0.01289 | 0.36924 ± 0.07549 | 0.97972 ± 0.00220 | 1.00000 ± 0.00000 | 0.95130 ± 0.00528 |
| cora | SHUFFLE | 0.78557 ± 0.01622 | 0.35701 ± 0.03584 | 0.97972 ± 0.00220 | 1.00000 ± 0.00000 | 0.95037 ± 0.00606 |
| cora | COND_SHUFFLE | 0.77664 ± 0.02342 | 0.35211 ± 0.03940 | 0.97845 ± 0.00439 | 0.99873 ± 0.00220 | 0.94781 ± 0.00836 |
| cora | NODE_SHUFFLE | 0.78942 ± 0.01536 | 0.38102 ± 0.06424 | 0.97845 ± 0.00220 | 1.00000 ± 0.00000 | 0.95086 ± 0.00573 |
| cora | COS_RAW | 0.79321 ± 0.02130 | 0.33047 ± 0.04580 | 0.97972 ± 0.00220 | 1.00000 ± 0.00000 | 0.95121 ± 0.00576 |
| pubmed | M3 | 0.93959 ± 0.00089 | 0.11953 ± 0.00621 | 0.99910 ± 0.00000 | 1.00000 ± 0.00000 | 0.99091 ± 0.00025 |
| pubmed | COS | 0.93954 ± 0.00273 | 0.11309 ± 0.01443 | 0.99880 ± 0.00026 | 1.00000 ± 0.00000 | 0.99135 ± 0.00028 |
| pubmed | ZERO | 0.93859 ± 0.00127 | 0.12331 ± 0.01339 | 0.99910 ± 0.00000 | 1.00000 ± 0.00000 | 0.99086 ± 0.00013 |
| pubmed | RANDOM | 0.93889 ± 0.00106 | 0.12658 ± 0.00879 | 0.99880 ± 0.00026 | 1.00000 ± 0.00000 | 0.99078 ± 0.00018 |
| pubmed | SHUFFLE | 0.93834 ± 0.00148 | 0.12142 ± 0.00710 | 0.99880 ± 0.00052 | 1.00000 ± 0.00000 | 0.99086 ± 0.00018 |
| pubmed | COND_SHUFFLE | 0.91484 ± 0.00162 | 0.10974 ± 0.00311 | 0.99774 ± 0.00000 | 1.00000 ± 0.00000 | 0.98755 ± 0.00022 |
| pubmed | NODE_SHUFFLE | 0.93836 ± 0.00091 | 0.12144 ± 0.00977 | 0.99880 ± 0.00052 | 1.00000 ± 0.00000 | 0.99080 ± 0.00022 |
| pubmed | COS_RAW | 0.94009 ± 0.00329 | 0.11328 ± 0.00730 | 0.99895 ± 0.00026 | 1.00000 ± 0.00000 | 0.99122 ± 0.00051 |

## COS paired MRR contrasts at epoch 20

| Dataset | Control | Seed deltas (0, 1, 2) | Mean delta | Wins |
|---|---|---|---:|---:|
| cora | M3 | +0.00993, +0.02295, +0.03081 | +0.02123 | 3/3 |
| cora | ZERO | +0.00726, +0.02295, +0.02771 | +0.01931 | 3/3 |
| cora | RANDOM | +0.01153, +0.02556, +0.02230 | +0.01980 | 3/3 |
| cora | SHUFFLE | +0.01868, +0.02593, +0.01802 | +0.02088 | 3/3 |
| cora | COND_SHUFFLE | +0.03386, +0.02639, +0.02915 | +0.02980 | 3/3 |
| cora | NODE_SHUFFLE | +0.00880, +0.01935, +0.02293 | +0.01703 | 3/3 |
| cora | COS_RAW | +0.00727, +0.00849, +0.02394 | +0.01323 | 3/3 |
| pubmed | M3 | -0.00204, +0.00197, -0.00009 | -0.00005 | 1/3 |
| pubmed | ZERO | -0.00065, +0.00300, +0.00050 | +0.00095 | 2/3 |
| pubmed | RANDOM | -0.00128, +0.00299, +0.00023 | +0.00065 | 2/3 |
| pubmed | SHUFFLE | -0.00113, +0.00458, +0.00014 | +0.00120 | 2/3 |
| pubmed | COND_SHUFFLE | +0.02021, +0.02683, +0.02705 | +0.02470 | 3/3 |
| pubmed | NODE_SHUFFLE | -0.00169, +0.00437, +0.00085 | +0.00117 | 2/3 |
| pubmed | COS_RAW | +0.00021, +0.00040, -0.00228 | -0.00056 | 2/3 |

## Interpretation

- **Cora:** standardized COS ends at MRR 0.80645 ± 0.01969, versus 0.78522 ± 0.01568 for M3. It also exceeds each of the matched ZERO, RANDOM, global SHUFFLE, conditional shuffle, node-identity shuffle, and raw-cosine controls in all three paired seeds at epoch 20. This is a positive validation signal on this dataset and schedule.
- **PubMed:** COS ends at 0.93954 ± 0.00273 versus M3 at 0.93959 ± 0.00089 (one of three paired seeds higher). Its small positive mean against matched controls does not establish a meaningful advantage; raw COS is slightly higher. The epoch-5 COS signal does not persist as an advantage at epoch 20.
- COS benefit is therefore dataset- and training-horizon-dependent, not a cross-dataset replicated gain. Three seeds and validation data support screening conclusions only. Do not promote novelty or treat subgroup diagnostics as causal evidence.
- Retrospective diagnosis (`ERROR_AND_INFORMATION_ANALYSIS.md`) finds gains are concentrated in some M3-missed / weak-structural-support groups, while already rank-1 examples and zero-cosine positives can regress. This is post-hoc association on the canonical validation split, not independent confirmation.
- The current experiment tests an ordinary endpoint-cosine residual signal; raw cosine itself is established and conventional. It does not establish a new method or mechanism. The next research decision should be based on a preregistered fresh train-derived split and a precise mechanism hypothesis; do not reuse this validation set as blind confirmation.

## Limitations

The separate 20-epoch schedule exposed a small first-five-epoch metric drift versus the earlier 5-epoch run despite matched feature/input hashes, initialization and sampler traces. That drift is recorded in `runtime/RESUME_AUDIT.json`; results are valid for the current internally paired screen, but not bitwise continuation-equivalent to the historical run. `diagnose.py` was executed remotely in `mei_env` against available sealed inputs and its outputs were retrieved. No independent fresh-split confirmation was run.
