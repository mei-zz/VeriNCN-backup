# Stable launch verification

Snapshot UTC: 2026-10-13T05:41:15.089180+00:00

Workspace: DCDLP-main; selected frozen hashes verified. New runner/protocol hashes match SOURCE_FREEZE.json.
Remote: /home/ubuntu/DCDLP-main; conda mei_env. Supervisor PID4156766 detached through nohup; four task process PIDs4157455,4157456,4157457,4157458 were verified live in the last process check. GPU sample3416MiB,61% utilization.

Local completed real-training results: 30/36 planned Cora/PubMed jobs. Each completed5epochs and produced validation metrics/scores. Six arms, three paired seeds per dataset. Fixed CiteSeer transfer can run only under the preregistered mean/wins/control gate; no new hypothesis generation is automatic.

Feature audit: Cora validation transport coverage92.395%, PubMed85.308%; changed transport among informative rows under conditional shuffle96.943%/99.411%; maximum marginal error below1e-8. These are feature diagnostics, not prediction gains.

Status at snapshot: RUNNING; no final innovation decision. All raw completed validation score files fetched locally. I1/I2 and prior manuscript unchanged; historical test members not read. Foreground monitoring stops under the user's explicit instruction. Remote supervisor continues; it will write runtime/SUMMARY.json and root FINAL_REPORT.md when screen finishes. A promising screen still needs fresh-split confirmation and external-source evidence; no automatic historical test evaluation.

Next action when requested: verify actual process terminal status, fetch results using ssh_io.py pull, inspect all36jobs, independently recompute validation metrics and paired contrasts, then review the preregistered gate. Do not infer completion from GPU utilization alone.
