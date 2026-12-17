# Cora / PubMed RESP_SET coverage — 2026-10-22

## Task

User authorized the next missing-dataset experiment following review44. Frozen RESP_SET, M0 and capacity-matched RAW_SET; Cora/PubMed; seeds0–2;100 epochs;18 fits. Existing partitions and paired negative schedules. No test authorization or access, no new variants, no figures or manuscript changes.

## Server / retrieval

- Server10.16.126.245, task `/home/ubuntu/DCDLP-main/L3_RESP_SET_CORA_PUBMED100_20261022`.
- Interpreter `/home/ubuntu/anaconda3/envs/mei_env/bin/python`.
- `STATUS.json` is controller state; `ERROR.json` exists only on an unrecovered controller failure.
- `cora/results/{M0,RESP_SET,RAW_SET}/seed{0,1,2}/result.json`, likewise `pubmed/`, hold complete per-seed results and all100 negative hashes.
- `SUMMARY.json` is generated only after18 complete results. Primary epoch100. Preserve other epochs as learning-curve observations, not post-hoc best-checkpoint results.
- Retrieve all resultJSON, diagnostics, histories, parameter audits, raw validationNPZ, finalweights and logs when requested. Current local status is a launch snapshot, not a completion claim. Source snapshot and protocol are already local.

## Interpretation

Focus RESP_SET vs RAW_SET for response-specific information and vs M0 for incremental full-system utility. Reuse existing100-epoch NCNC/BUDDY/SOC references from archive28; do not retrain them automatically. Confirm input and evaluation hashes before merging. Current L3 has prior CiteSeer and collab validation signals and adverse collab ranking effects; do not replace those with the best dataset/arm in this batch. This is existing-split multi-seed coverage, not independent split confirmation or formal test evidence.

## Recovery

Controller automatically retries a first recognized OOM after draining to one worker, preserving the failed attempt and unchanged scientific settings. Other failures are recorded for diagnosis. Do not assume idle GPU means successful completion; require18 results plus controller completion. Stop foreground monitoring once stable, as requested.
