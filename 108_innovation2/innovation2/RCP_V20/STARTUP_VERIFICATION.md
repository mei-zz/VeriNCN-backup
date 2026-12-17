# RCP V20 startup verification

State: RUNNING, DETERMINISM_PRECHECK. Final results are pending.

All six independent PubMed seed 0 duplicate runs (RCP, RANDOM, ABS; two runs each) reached FIRST_OPTIMIZER_STEP_OK. GPU utilization observed at 99%, with about 3.8 GiB allocated. Host memory had over 110 GiB available.

The detached supervisor will require exact checkpoint, score-vector and training-trace duplicate matches, then launch the Cora/PubMed three-seed, five-epoch Phase A and diagnostics. No test, Phase B or Citeseer run is scheduled.

Supervisor: /home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/RCP_V20/logs/supervisor.log
Status: /home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/RCP_V20/RUN_STATUS.json
Final artifacts: /home/ubuntu/lchr_v2/result/innovation2/RCP_V20/
Raw results and checkpoints: /home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/RCP_V20/executions/

The linear scorer gets no gradient through hard argsort indices; gradients flow through selected relation tokens. This is recorded in the run manifest and report.

Local status files are startup snapshots. Chat monitoring stops after startup verification as requested.
