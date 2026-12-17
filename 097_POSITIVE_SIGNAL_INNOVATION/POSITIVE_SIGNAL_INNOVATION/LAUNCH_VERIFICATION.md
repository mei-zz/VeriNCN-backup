# Stable server launch verification

State: RUNNING / SCREEN, not final. User requested foreground stop after stable server operation in 服务器实验须知.txt. Background supervisor continues after the session stops. Full research goal is not claimed complete.

Workspace: DCDLP-main. User authorized local Git + remote path + selected source hashes for this goal. Local commit 5da7af3d282f4378b128a0ef8fb7f2e3503a9c74. Remote /home/ubuntu/DCDLP-main has no .git. Frozen source SHA256s match; no version overwrite performed.

Environment confirmed from live child command lines: /home/ubuntu/anaconda3/envs/mei_env/bin/python. Supervisor PID4162440 live. Child PIDs4162958/4162959/4162960/4163046 live and executing PubMed seed0 MEAN/MAX/SHUFFLE/CAP. At the verification sample, 16/90 screening jobs completed, including real Cora A/B jobs. Actual /proc command lines and completed result.json files checked, not only a status file. GPU7274MiB and100% utilization at that sample. No long-term monitoring is promised.

Runner SHA256: 1df5d12527f7954c490cc4be3b562c70e5d4017fe7993da3aff36d2019455c74. SOURCE_FREEZE covers runner and diagnosis/hypothesis/control documents. Sanity PASS: endpoint swap exact, target deletion exact, coverage reference, zero-tie exclusion, A independent NumPy reference error1.397e-8. Real training records report5epochs,33extra head parameters and test_opened=false.

Feature audits PASS on both datasets. A standard deviation (validation) Cora .0426922, PubMed .0723205. B nonzero fraction Cora .192287, PubMed .163235. No degree-background fallback occurred in either train/validation population. Thus neither candidate is identically degenerate; this does not imply predictive gain.

Original SHUFFLE residual OT donor correlation on validation: Cora .251408, PubMed .464793. Global shuffle: Cora −.010093, PubMed .005319. This confirms substantial conditional structure remains after the original shuffle. First coordinate endpoint cosine remains intact in both. A/B shuffle additionally preserves all three training-occurrence weighted marginals by exact frequency-vector grouping. Candidate metrics are not used to alter definitions.

Next user retrieval: run transport.py pull and inspect actual live processes plus runtime/RUN_STATUS.json and SUMMARY.json. Never restart from GPU0 or a stale status alone. A screen failure yields bounded NO_GO; any lead remains PROVISIONAL until longer convergence, new seeds, fresh train-derived holdout and novelty audit. No test opened, no I1/I2 or manuscript changes. No A+B fitted.
