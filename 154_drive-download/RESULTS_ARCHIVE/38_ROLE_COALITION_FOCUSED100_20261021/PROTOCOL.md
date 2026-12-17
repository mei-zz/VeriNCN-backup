# ROLE_COALITION focused nonadditivity controls

User requests convergence, paper-usable focused ablation/cost and cross-dataset external comparison; reuse all existing runs. Workspace DCDLP-main, server10.16.126.245,mei_env. Historical full ROLE definition is frozen. No new test, graph split, architecture search, plot or manuscript edit.

## Existing evidence reused

Reuse task37 Cora/PubMed/CiteSeer seeds0/1/2 full ROLE_COALITION, ROLE_RANDOM, LOO_DUP, RESPONSE_GENERIC, DEGREE_COHERENCE, GEOMETRY_GENERIC, RAW_FOUR, and references LOO_INFLUENCE/NO_SOC/CAPACITY. Reuse task28 NCNC/BUDDY100 records with identical input hashes. Other external/model/test/20epoch records may be listed as coverage but are not merged into this fixed100 validation table. No FULL or external retraining. Count90 mechanism/general/reference plus18 external records reused.

## Only missing controls:18 fits

For each candidate-masked graph and endpoint, the frozen shared/exclusive roles and proper-group eligibility2≤size<degree remain identical.

Write Δ_w=r−r_without_w. FULL feature is endpoint-average |r_without_G−r+Σ_GΔ_w| for each of two roles.

- ROLE_ADD_ONLY: endpoint-average |Σ_GΔ_w| for each role. This removes the joint group-deletion term, retaining role-conditioned single-neighbor response aggregation and exact same group-eligibility pattern. Absolute aggregation remains; "additive" describes the response sum, not a globally linear neural model.
- ROLE_SIZE_ONLY: endpoint-average log(1+|G|) for each eligible role,0 otherwise. This preserves the occurrence/size shortcut without semantic deletion responses.

Same old L3+LOO backbone; same33parameter2→8→1 extra head, same seed+97 initialization, same total1847 extra parameters over NCNC, training-frequency normalization, LR/optimizer/batch/100negative schedules, existing final-validation candidates. All model weights train jointly from matched initialization. Three datasets×three seeds×two controls=18 new100epoch fits. Full ROLE primary metrics fixed before this task; no use of any new test. Fixed100 endpoint and5/10/20/…/100 diagnostics; report50–100six-point per-seed means as descriptive tail, not six independent replicates. MRR,AP,AUC,CE,Hits@10,Hits@20 retained; 20validation negatives per positive. Scope-specific useful gains retained even if not universal.

## Exactness and cost

A lean shared implementation computes oldLOO, frozen FULL_ROLE and two new features on the exact same training/validation candidate universe. Check FULL against all task37 cached values to2e−6, oldLOO to2e−5, finite outputs and exact endpoint swap. Equal parameter count/host/new-head initialization checked against task37 FULL before every fit; three two-step gradient smokes before queue. This checks newly implemented controls, not repeated training validation of old methods.

CPU cost: same fixed complete validation population,8threads,5 paired repetitions alternating oldLOO-only computation and oldLOO+FULL_ROLE; exclude JIT/graph-loading time, retain each repetition and candidate count. This is the role marginal feature cost, unlike task37 all-ten preprocessing time. Report benchmark scope; do not extrapolate to different graph populations without measurement. Extra GPU head: fixed8192pairbatch,20warmup calls,200timed calls with synchronize,33params and8featurebytes per pair. Head benchmark does not measure entire host end-to-end inference. New head matches all control capacities. Timing does not involve labels or predictions on test.

## Execution and decision

Max5workers,freeGPU>4500MiB,7secstagger;20CPUpreprocessing,3CPUtraining.2GiB disk reserve. OOMonce: drain workers, retry failed task from paired init with max3 concurrency, preserve failed logs, no model/batch/LR change. No other automatic rescue. Save all18 outcomes, then compare frozen FULL vs both newcontrols and existing matchedcontrols across three datasets and six metrics. If additive/size controls match or exceed FULL, retain performance evidence with a narrower explanation; do not claim nonadditivity necessary. If FULL retains useful incremental AP/MRR beyond these controls in a defined setting, preserve that scoped contribution. No universal-wins gate or mandatory new split. Completion stops for user research review; foreground ends after detached queue verified stable.
