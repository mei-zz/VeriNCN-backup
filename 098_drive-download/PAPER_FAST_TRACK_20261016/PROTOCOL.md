# PAPER FAST TRACK — locked screening campaign, 2026-10-16

Goal: quickly test the scientific and computational gaps identified by the three-agent review. No historical method or result is overwritten. This is a discovery screen, not three established innovations.

Workspace: DCDLP-main, local Git HEAD 5da7af3d282f4378b128a0ef8fb7f2e3503a9c74; remote /home/ubuntu/DCDLP-main. Frozen source hashes matched locally/remotely. Environment: mei_env, V100 16GB, 40 CPU threads, 125GiB RAM. Disk reserve: 5GiB. Credentials used for authentication only.

## Inputs and evaluation lock

Only historical source `x` and `train` arrays are read. Undirected unique source positives are randomly divided into 80% inner train / 10% discovery / remainder sealed confirmation with seed20261016 + dataset index. No original validation or test arrays are loaded. Common inputs contain exactly x, train, valid_pos, valid_neg. Confirmation is generated but not scored by this campaign.

Training uses exactly one uniform sampled nonedge per positive per epoch, excluding self edges and inner-train positives only. Shared 20-epoch schedules are fixed before fitting, seed17000+optimizer_seed+1000*dataset_index. Discovery negatives exclude known source-train positives, but unknown links cannot be filtered without unavailable labels. Uniform negatives are random unordered pairs (not all-node or HeaRT hard-negative ranking). All compared models see identical evaluation candidates and train-negative schedules.

Datasets Cora/PubMed/CiteSeer, optimizer seeds0/1/2, fixed20epochs. Metrics at epochs5/20: midpoint-tie MRR primary, pooled candidate BCE, Hits10/20, AUC. Never select a best epoch from this screen. Same graph resplits are not independent graph replication. Validation reuse and source-graph limits must be disclosed.

## Experiments

1. **Exact implicit pooling**: enumerate/chunk/unique-weighted/range implementations, float64/32 outputs and parameter gradients, repeated/max-tied/empty/ReLU-kink cases, endpoint swaps and full-candidate aggregation. Profile fixed synthetic scales and true masked training/discovery rank lists. No graph test data. Sorting/construction costs included or separately reported. This stage measures kernels/candidate encoders, not automatically NCNC end-to-end speed. Do not promote if real inputs lose to the fastest strong control.
2. **Semantic binding feasibility**: fixed q_w=cos(xu,xw)cos(xv,xw). Same-support multiplicity-aware binding permutation preserves marginal values without labels. Gate fixed before feature inspection: changed joint moment on >=5% of sampled train AND discovery candidates. **All three datasets failed; JOINT/MARGINAL/ATTR_SUPPORT/BIND_SHUFFLE training is NOT_RUN. No gate relaxation or alternate q search.**
3. **Nearest-method and frozen-reference screen**: NCNC(M0), NCNC+frozen R-HSPE(M1), frozen DSR(M3), H=NCNC+R-HSPE+ordinary COS, and official LPFormer. 5 arms x 3 datasets x 3 seeds =45 twenty-epoch trajectories. H is a conventional engineering reference, not a new innovation. Frozen architectures and published host hyperparameters unchanged; new inputs/schedules and train-occurrence scalers define a new campaign. No claim of historical trajectory equivalence.

## LPFormer comparison scope

Official master commit3ca80aba3bd1ba4903ec5c042608e4a034110c9f. Retain official dataset HeaRT architecture defaults, 5/20-epoch screen vs official100epochs. Record PPR preprocessing cost and parameter/resource differences. Same epoch count is not equal compute or full convergence. A sparse-zero indexing compatibility subclass is verified against coordinate lookup; upstream model source remains unchanged.

Important training-recipe difference: batch target edges are removed from train propagation/pair adjacency, while official global PPR is computed on full inner train and is NOT recomputed per batch. Thus LPFormer training PPR is not individually target-masked. Discovery edges are absent from every train-visible graph/PPR. Report this as a common evaluation population with official-recipe differences, not an identical-masking mechanism comparison. No SOTA or conclusive method superiority from this fixed-budget screen.

## Execution and stopping

Detached controller schedules CPU preparation and up to4 GPU workers. Conservative reservations: LPFormer4GiB, host2GiB; maximum planned reservation12GiB and live free-memory checks. CPU preparations use8 threads; GPU workers2 CPU threads each. Performance microbenchmarks run before concurrent training. Concurrent job wall times are throughput observations, not isolated-method latency comparisons.

Complete checkpoints/JSONs are resumable. CUDA-OOM retries once with exclusive GPU scheduling and unchanged model/config/data; attempted logs are retained. Other failures are preserved, not interpreted as negative scientific evidence. No auto-rescue variants and no automatic sealed-confirmation scoring. Controller creates final result index and descriptive summaries when all scheduled work ends. Foreground stops after actual progress/log/resource verification as requested.
