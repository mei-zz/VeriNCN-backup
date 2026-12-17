# L3 response-role coalition extension — completed

2026-10-22 closeout:24/24 complete; noOOM/failure/test. All1294 server files verified locally. PubMed meets the predeclared AP/AUC controls; Cora does not. Read FINAL_REPORT.md and C2C_CLOSEOUT.md for the current decision; the following launch details are historical.

User requested further L3 innovation for metric improvement and explicitly permits AP/AUC or other meaningful scoped gains instead of requiring universal ranking gains. This task implements one focused extension; no new candidate search loop, no test, no manuscript/figures.

## Method and decision

Read source/PROTOCOL.md and source/NOVELTY_RISKS.md. Four response-sign roles partition each endpoint's target-masked neighbors. Add event-associated signed exact q/b group-deletion remainders beyond the sum of single-event responses. Four arms COALITION / ROLE_RANDOM / ROLE_MEAN / FULL_EVENT have1201 parameters each, identical paired initialization,32 parameters more than the old head. Host and original first6-channel head initialization are preserved. This extends old ROLE_COALITION; do not pretend coalition/perturbation encoding itself is unprecedented.

Primary focus AP and AUC; retain MRR,Hits10,Hits20,CE and fixed low-degree analyses. New low-FPR metrics are meanTPR over FPR<=.01 and recall at FPR<=.01; these are exploratory discrimination summaries of the same validation scores. EXISTING_REFERENCE_EXTRA_METRICS.csv already computes them and descriptive precision/recall atK=#validation positives from36 existing reference score files, without training or accessing test.

## Launch / retrieval

Server10.16.126.245, project/home/ubuntu/DCDLP-main, mei_env.
Task `/home/ubuntu/DCDLP-main/L3_RESPONSE_ROLE_COALITION100_20261022`.
Cora/PubMed ×4 arms×3 seeds×100 epochs =24 new fits. Existing original RESP/RAW/M0 and external baselines reused.
Controller PID3393374 at initial launch. STATUS.json tracks live state. ERROR.json means a controller failure. Once complete, require24 result.json files plus COMPLETE status; no best-epoch selection.

Locations: `{dataset}/results/{arm}/seed{0,1,2}/result.json`, validation_epoch*.npz, subgroup_epoch*.json, finalweights, gradient/loss/negative traces. New analysis must compare all arms and report adverse metrics. Reuse stage45 baselines only after host/input/schedule hash alignment. The fixed final100 protocol is validation; all earlier test authorizations ended and do not cover this experiment.

## Feasibility already observed

The attributed-graph counterexample passes independent exact enumeration and target masking. It keeps original L3 event tokens identical (within numeric tolerance) while changing coalition remainders; it is not a theorem about the complete GNN host.

Nonzero-interaction candidate coverage: Cora train65.94%/valid67.57%; PubMed train50.70%/valid52.19%. The random-role control changes at least one event's interaction on Cora valid56.73% / PubMed valid48.23% of candidates. Unlike the discarded same-w permutation proposal (<.71% validation candidates with2 common witnesses), this extension has broad input variation. These coverage figures use features, not validation labels, and do not predict performance.

## Stopping boundary

Foreground session ends after real training progress and healthy GPU memory are confirmed. No long monitoring. Controller handles a first OOM by preserving attempt, draining, and restarting one worker with unchanged model/batch/optimization; no manual checkpoint or seed selection. On task completion retrieve and analyze when user asks. Do not automatically enlarge the experiment if controls fail.
