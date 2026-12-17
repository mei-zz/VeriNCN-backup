# DSR Routing — Fresh Split Confirmation Final Report

STATUS: EXECUTED  
WORKSPACE: DCDLP-main  
TRAINING FITS: 1800 / 1800  
FRESH SPLITS: 12 train-derived partitions per dataset (36 dataset/split audits total)  
OPTIMIZER SEEDS: 10 paired within each split  
EPOCHS / CHECKPOINT: 5 / fixed final epoch  
HISTORICAL TEST ACCESSED: NO  
R-HSPE / DSR / NCNC MODIFIED: NO / NO / NO

## Executive decision

- DSR full-model performance vs fixed equal R/G/P fusion: **MIXED**.
- Candidate-conditioned routing vs fixed fusion (F2−F0): **EXPLORATORY**.
- Candidate-conditioned routing vs global learned weights (F2−F1): **EXPLORATORY**.
- Candidate-context necessity vs shuffled context (F2−F3): **UNRESOLVED**.
- Expert complementarity vs repeated GRAPH experts (F2−F4): **UNRESOLVED**.
- Overall all-control promotion gate: **NOT PASSED**.
- Novelty: **HIGH_OVERLAP_RISK** for general candidate-conditioned link-predictor gating; no priority claim is made. See Link-MoE comparison below.

These confirmatory inferences are conditional on the source graph and the 12 random partitions per dataset. The ten optimizer seeds are paired training replicates nested within a split, not independent graphs.

## Primary confirmation MRR contrasts

Positive Δ means F2/DSR is higher. Each p-value is an exact two-sided sign-flip over the 12 split means; Holm correction covers all 12 dataset-by-control contrasts. The 95% interval resamples split IDs outside and paired optimizer seeds inside (10,000 draws).

| Dataset | F2−control | Mean ΔMRR | Split wins | Hierarchical 95% CI | Exact p | Holm p | Preregistered contrast gate |
|---|---|---:|---:|---:|---:|---:|---|
| cora | F0 | -0.000033 | 6/12 | [-0.000882, +0.000847] | 0.94092 | 1 | NO |
| cora | F1 | -0.000281 | 5/12 | [-0.000952, +0.000348] | 0.43848 | 1 | NO |
| cora | F3 | +0.000197 | 6/12 | [-0.000224, +0.000653] | 0.39062 | 1 | NO |
| cora | F4 | +0.000489 | 8/12 | [-0.001967, +0.002965] | 0.71777 | 1 | NO |
| pubmed | F0 | +0.005258 | 12/12 | [+0.004396, +0.006056] | 0.00048828 | 0.0058594 | PASS |
| pubmed | F1 | +0.005147 | 12/12 | [+0.004331, +0.005843] | 0.00048828 | 0.0058594 | PASS |
| pubmed | F3 | +0.000542 | 9/12 | [+0.000154, +0.000952] | 0.026367 | 0.18457 | NO |
| pubmed | F4 | +0.005901 | 12/12 | [+0.004647, +0.007202] | 0.00048828 | 0.0058594 | PASS |
| citeseer | F0 | -0.088731 | 0/12 | [-0.109417, -0.065469] | 0.00048828 | 0.0058594 | NO |
| citeseer | F1 | -0.087643 | 0/12 | [-0.108756, -0.063756] | 0.00048828 | 0.0058594 | NO |
| citeseer | F3 | -0.000439 | 5/12 | [-0.003818, +0.002956] | 0.81885 | 1 | NO |
| citeseer | F4 | -0.004259 | 5/12 | [-0.014314, +0.006350] | 0.4541 | 1 | NO |

Strict gate: mean ΔMRR ≥ 0.002, at least 10/12 split wins, interval lower bound >0 and Holm p<0.05. The aggregate routing claim requires passing on at least two datasets for each critical control; dataset-level estimates are all shown.

## Full metrics and paired results

`arm_metric_summary.csv` contains Discovery and Confirmation CE, MRR, Hits@10, Hits@20, AUC and AP by arm. Means are reported both over 120 split/optimizer-seed runs and as equally weighted means of the 12 split means. AP is recalculated from saved positive/negative score vectors because the frozen evaluator did not emit AP. `paired_seed_contrasts.csv` provides every paired seed value, and `split_contrasts.csv` summarizes within-split pairing. CE contrast is oriented as control CE−F2 CE so positive favors F2.

Confirmation metrics below are descriptive mean ± SD across 120 runs per arm; the SD combines split and optimizer variation and is not a graph-level confidence interval.

| Dataset | Arm | CE | MRR | Hits@10 | Hits@20 | AUC | AP |
|---|---|---:|---:|---:|---:|---:|---:|
| cora | F0 | 0.711750 ± 0.015571 | 0.634729 ± 0.023234 | 0.857407 ± 0.017113 | 0.985926 ± 0.005997 | 0.837299 ± 0.013854 | 0.465676 ± 0.025914 |
| cora | F1 | 0.711474 ± 0.015581 | 0.634977 ± 0.023105 | 0.857593 ± 0.016957 | 0.985926 ± 0.005997 | 0.837415 ± 0.013846 | 0.465469 ± 0.026000 |
| cora | F2 | 0.710657 ± 0.015585 | 0.634696 ± 0.022625 | 0.857963 ± 0.016884 | 0.985926 ± 0.005997 | 0.837492 ± 0.013839 | 0.463649 ± 0.025925 |
| cora | F3 | 0.710693 ± 0.015590 | 0.634500 ± 0.022597 | 0.857963 ± 0.016884 | 0.985926 ± 0.005997 | 0.837479 ± 0.013840 | 0.463285 ± 0.025853 |
| cora | F4 | 0.712894 ± 0.015485 | 0.634207 ± 0.024267 | 0.856111 ± 0.015517 | 0.986111 ± 0.005913 | 0.835817 ± 0.013893 | 0.461348 ± 0.025971 |
| pubmed | F0 | 0.212225 ± 0.026186 | 0.859513 ± 0.009621 | 0.997789 ± 0.000944 | 1.000000 ± 0.000000 | 0.977472 ± 0.001825 | 0.746584 ± 0.017120 |
| pubmed | F1 | 0.214834 ± 0.025185 | 0.859625 ± 0.009625 | 0.997811 ± 0.000857 | 1.000000 ± 0.000000 | 0.977515 ± 0.001816 | 0.745210 ± 0.016787 |
| pubmed | F2 | 0.214116 ± 0.023150 | 0.864772 ± 0.009294 | 0.997877 ± 0.000910 | 1.000000 ± 0.000000 | 0.978233 ± 0.001687 | 0.751082 ± 0.014626 |
| pubmed | F3 | 0.215413 ± 0.020814 | 0.864230 ± 0.008986 | 0.997877 ± 0.000961 | 1.000000 ± 0.000000 | 0.978221 ± 0.001667 | 0.750180 ± 0.014384 |
| pubmed | F4 | 0.226930 ± 0.034099 | 0.858871 ± 0.009112 | 0.997745 ± 0.000933 | 1.000000 ± 0.000000 | 0.977180 ± 0.001708 | 0.744072 ± 0.014823 |
| citeseer | F0 | 0.524004 ± 0.033292 | 0.765757 ± 0.019798 | 0.973945 ± 0.010723 | 0.999354 ± 0.001544 | 0.940742 ± 0.008111 | 0.620367 ± 0.030401 |
| citeseer | F1 | 0.517045 ± 0.029067 | 0.764669 ± 0.019221 | 0.973084 ± 0.009907 | 0.999354 ± 0.001544 | 0.939715 ± 0.008252 | 0.616200 ± 0.030552 |
| citeseer | F2 | 0.494029 ± 0.019844 | 0.677026 ± 0.044054 | 0.959733 ± 0.016798 | 0.999139 ± 0.001223 | 0.907271 ± 0.023250 | 0.517348 ± 0.037431 |
| citeseer | F3 | 0.494725 ± 0.019812 | 0.677465 ± 0.045773 | 0.959518 ± 0.017705 | 0.999139 ± 0.001223 | 0.907401 ± 0.023537 | 0.518221 ± 0.037308 |
| citeseer | F4 | 0.505045 ± 0.024305 | 0.681285 ± 0.045085 | 0.966624 ± 0.009263 | 0.999354 ± 0.001124 | 0.912248 ± 0.019466 | 0.522254 ± 0.038184 |

## Fresh-split and source audit

All 36 dataset/split pretraining gates passed across the 12 new partitions. Source hashes, train-only candidate construction, target masking, endpoint symmetry, exact P3 checks, train-occurrence normalization, branch identities, parameter counts and A9 intervention power are in `00_PROTOCOL`, `01_SOURCE_AUDIT`, and `03_EXPERIMENTS/pretraining_gates`. The split pools partition only the original training-positive population. They share one source graph; they are not independent graph datasets. Original historical validation/test fields were never loaded; confirmation is the task-created seal formed from the reserved portion of original training positives.

PBD coverage is sparse on these candidate pools: cora: train PBD-nonzero mean 2.223% (range 2.166%–2.393%), discovery mean 3.712%; pubmed: train PBD-nonzero mean 1.335% (range 1.313%–1.347%), discovery mean 3.211%; citeseer: train PBD-nonzero mean 0.862% (range 0.824%–0.900%), discovery mean 2.098%. This limits how often the P expert can receive nonzero dispersion input; it is reported without redesigning the frozen expert.

Nominal added parameters are 308 for every arm. Per-fit changed-scalar and frozen-wire reachability counts are in `06_STATISTICS/PARAMETER_ACTIVITY_AUDIT.json`; the structural connected/disconnected values are input-graph reachability, not an assertion of causal usage.

The nominal match does not imply equal active capacity: F0: 157 connected / 151 disconnected; F1: 160 connected / 148 disconnected; F2: 240 connected / 68 disconnected; F3: 240 connected / 68 disconnected; F4: 206 connected / 102 disconnected. The disconnected padding coordinates are intentionally unreadable and their gradients are audited separately. This is a limitation of the capacity-matched controls and is retained in the interpretation.

## Router and expert diagnostics

See `05_ROUTER_DIAGNOSTICS/router_run_summary.csv`, `ROUTER_CONTEXT_ASSOCIATIONS.csv`, and the per-checkpoint `route_contributions.npz` arrays. Router alpha variation, entropy, expert concentration, candidate-feature associations and contribution magnitudes are descriptive. They are not causal evidence. F2−F3 MRR is the preregistered intervention comparison; F2−F4 tests whether the R/G/P result is beyond repeated GRAPH experts.

## Training-negative false-negative audit

`FALSE_NEGATIVE_SENSITIVITY.csv` intersects the exact inner-train-only negative schedules used during training with held-out discovery/confirmation positives, after the training lock. These counts are retrospective sensitivity evidence only: no negative was filtered and no run was changed. Reported rates measure sampled negative occurrences and distinct held-out positives encountered.

## Interpretation, paper and next direction

The frozen DSR router is a candidate-conditioned softmax mixture over structural experts. This family has substantial prior-art overlap: Link-MoE (Ma et al., NeurIPS 2024) uses a per-pair gate over link-prediction/GNN experts informed by pair features and structural heuristics ([official NeurIPS record](https://proceedings.neurips.cc/paper_files/paper/2024/hash/1d0bcb52067128f826c86db234280dce-Abstract-Conference.html)). DSR's exact expert definitions, frozen R-HSPE/PBD features, residual host coupling and training recipe may be an implementation-specific distinction; performance alone cannot establish a distinct gating mechanism or priority.

If the strict controls do not all replicate, present DSR as an auxiliary structural-fusion component, state which particular comparison survives, and avoid claims of routing necessity or expert complementarity where their gates fail. Given V34A's lack of robust R-HSPE structural-necessity evidence and V35A's exploratory/unresolved outcome, stop open-ended innovation-2 searches. The highest-value next scientific direction is to strengthen the paper's evidence boundary and transfer story for frozen R-HSPE/DSR on a genuinely independent graph/hypergraph source under a protocol fixed before labels are exposed, rather than add another correlated statistic. This recommendation does not start an experiment.

## Integrity

Training lock: `61571a97302298ecbed05844f122ed681fd33fbaad68ac1312b1a14f4e9e79e1`.  
Confirmation scoring manifest: `3c32613684dcbfd92bb36a82bae21f08000544ad53f1e572fbf8656027ec679d`.  
Historical test: untouched. Checkpoints are final epoch only; no validation-driven model selection or tuning occurred.
