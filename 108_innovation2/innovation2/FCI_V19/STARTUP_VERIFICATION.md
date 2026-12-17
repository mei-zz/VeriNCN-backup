# FCI V19 startup verification

State: RUNNING, DETERMINISM_PRECHECK. Final efficacy results are pending.

Supervisor PID: 2111865. Six independent training processes (2111985–2111990) all reached FIRST_OPTIMIZER_STEP_OK.
Observed GPU utilization: 99%; GPU memory: 4302 MiB.
CPU/CUDA additive and single-cell centering sanity tests passed (maximum errors below 1e-6, tolerance 1e-5). Packed grouped reductions matched reference contrasts.

The detached supervisor checks exact checkpoint/validation-score hashes for FCI, DIRECT and SHUFFLE duplicates before starting the seven-arm Cora/PubMed 3-seed, 5-epoch validation screen. It then runs train-only probe and factor-identity diagnostics and writes the final report. No rescue tuning or follow-on experiment is scheduled.

Server log: /home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/FCI_V19/logs/supervisor.log
Server status: /home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/FCI_V19/RUN_STATUS.json
Final artifacts: /home/ubuntu/lchr_v2/result/innovation2/FCI_V19/
Raw per-seed results/checkpoints: /home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/FCI_V19/executions/

Local manifests are startup snapshots. Chat monitoring stops after verification, as requested.
