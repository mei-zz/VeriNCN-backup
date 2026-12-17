# LOO enhanced-response screen — frozen before training

Task L3_LOO_TEN100_20261021. Ten **exploratory hypotheses**, not ten established innovations. Original L3 and old LOO definitions are retained; a new 33-parameter head is jointly trained from initialization. No historical result overwritten, no test, new split, plot or manuscript change.

## Candidate definitions

Let r=−(x_u−x_v)ᵀ(m_u−m_v)/2, with unit attributes and normalized neighbor sums, after deleting the target edge. For each endpoint-neighbor incidence w let Δ_w=r−r_without_w. Shared neighbors yield two distinct incidences. Empty sums normalize to zero. All features are endpoint symmetric.

|Candidate|Fixed two features|Dedicated control|
|---|---|---|
|SIGNED_REDUNDANCY|Squared positive/negative response mass divided by incidence count and corresponding response squared mass|Candidate correspondence shuffle within degree/cosine bins|
|SHARED_COMPENSATION|Mean sqrt of positive/negative products of the two responses to the same shared witness|Permute identities on one side among shared witnesses|
|DIRECTIONAL_LEVERAGE|Positive/negative response mass divided by total exact directional rotation upper bound|Candidate correspondence shuffle; geometry-only generic|
|MATCHED_REPLACEMENT|Positive/negative mean response when replacing one witness by a nonneighbor matching witness degree bucket and endpoint attribute cosine|Random reference from same degree pool|
|PROVENANCE_INFLUENCE|Positive/negative response averages weighted by witness own training-neighborhood coherence|Degree-bucket-permuted coherence; degree/coherence generic|
|CROSS_SELF_CANCELLATION|Cancellation fraction and cosine coupling of cross-semantic versus self-background deletion responses|Permute self-response pairing within each endpoint; raw-four generic|
|TAYLOR_REMAINDER|Mean absolute and response-aligned signed exact-minus-linear deletion response|Candidate correspondence shuffle; linear-only generic|
|ROLE_COALITION|Absolute nonadditive joint deletion response for shared versus exclusive proper groups|Same-size random groups|
|PAIR_SYNERGY|Mean positive/negative same-endpoint double-deletion interaction among top-four absolute responses|Random-four same-endpoint pairs|
|EGO_INFLUENCE|Mean and absolute endpoint difference of response edge autocorrelation within neighbor-induced graphs|Permute responses within each endpoint; raw-direction ego generic|

Δ linear for endpoint contribution κT/n is κ(t/n−T h/n³), κ=−1/2 for u and +1/2 for v. Same-endpoint pair/group interaction is r_after−r_before+sum(Δ); groups require 2≤size<endpoint degree. Cross-endpoint simultaneous deletion interaction is identically zero and was **rejected**. Role interaction takes absolute magnitude per endpoint before symmetric aggregation. EGO statistic is oriented-edge sum z_a z_b divided by oriented-edge sum z_a²; degree-weighted centered autocorrelation, not unmodified Moran I. The fixed top-four approximation and its random-four control both enumerate at most six pairs per endpoint.

Replacement: up to32 nonneighbor proposals in the witness log2(1+degree) bucket, ordered using fixed seed20261071; use nearest available degree bucket only when empty and report fallback. Rank proposals by absolute endpoint-cosine mismatch; retain eight matched and eight random references. For each candidate exclude both endpoints; use first admissible reference or zero if absent, report coverage. This is approximate attribute matching, not exact equality. All graph/features are training-visible only; reference pool, grouping, normalization and controls use no validation labels. Provenance permutation donors equal to target endpoints have target-edge-adjusted coherence. No adaptive architecture or label-informed feature design.

## Shared architecture, optimization and metrics

Three datasets Cora/PubMed/CiteSeer, paired seeds0,1,2, existing FINAL validation protocol. Reuse parent fixed100 negative schedules and input hashes. Original host/L3/LOO retained; every new arm adds exactly33 trainable parameters: 2→8→1 for two features, 4→4→2→1 for four-feature generic controls. Last layer zero, same head seed=training_seed+97; oldLOO and host initialization unchanged. Four raw semantic products use endpoint swap averaging and paired feature normalization. Invariant four-feature statistics use plain MLP. Normalization uses training candidate occurrence frequencies only. Added parameters over NCNC=1847. Equal extra capacity does not imply identical optimization trajectories or information content.

27 arms×3 datasets×3 seeds=243 new fits:90 candidate,90 dedicated-control,63 generic-control fits. Seven generics: LOO_DUP, RESPONSE_GENERIC, DEGREE_COHERENCE, GEOMETRY_GENERIC, TAYLOR_LINEAR, RAW_FOUR, OLD_EGO. Reuse27 matched-protocol oldLOO/original/CAPACITY reference records. Same100 epochs from initialization, fixed final checkpoint; no early selection/rescue tuning. Save validation metrics, scores and branch probes at5,10,20,…,100; model-only final weights are archival, not optimizer-resumable checkpoints. Report all seeds, MRR,Hits@10,Hits@20,CE,AUC,AP, positive/negative CE; fixed50–100 tail analyzed separately. All100 epochs are predeclared, not chosen by new validation maxima.

## Execution and stopping

Independent dense toy checks before preparation, exact legacy LOO agreement, endpoint swap, finite features, control-change/coverage diagnostics, fourteen two-step gradient smokes. V100 max5 workers, free-memory threshold4500MiB,7second start spacing,20CPU threads for preprocessing and3 per GPU worker. Preserve2GiB disk reserve. After a CUDA OOM: drain remaining workers, retry failed fit once from paired initialization at max3 concurrency; no model, training batch or optimizer change, retain failed log. Other worker errors stop queue. All243 complete before automatic unified summary. Completion/OOM status saved server-side. Foreground ends after observed stable training; no promise of ongoing foreground monitoring.

## Interpretation

Any scoped useful metric lead is retained as exploratory. Compare against oldLOO, LOO_DUP, response moments, dedicated controls and relevant generic controls, inspect tail and class CE, and report negative datasets too. Mechanism controls with little actual change lack power. A10candidate reused-validation screen entails selection bias; no blind-confirmation claim. Positive metrics cannot establish novelty, causality or universal improvement. No extra search starts after this task.
