# SCESC: feasibility-first C2C protocol

Task L3_SCESC_COLLAB_20261019,workspaceDCDLP-main. Stages: REVIEW -> FROZEN_NULL -> FEATURE_PRECHECK -> MINIMAL_TRAIN_IF_PASS -> RESEARCH_REVIEW -> C2C_HANDOFF. No test, no new graph split, no historical changes, figures or manuscript.

## Review and hypothesis

OriginalL3 r=q-b=-.5*(xu-xv).(mu_observed-mv_observed). Adaptive-lambda9fits failed at20epochs:Hits50.626778 vsoriginal.634229; shuffle.631177,ordinaryMLP.623716. Lambda really varied but harmed discrimination/calibration. Preserve originalL3. SCESC is a new additive feature, not an overwritten old formula or a lambda rescue.

Notation m_i=normalized sum of normalized training-node features over target-deleted neighbors; NULL mu_i=average of normalized sums of random reference neighborhoods. Do NOT renormalize the final average mu_i. Excess=r+.5*(xu-xv).(NULLmu_u-NULLmu_v),correction delta=excess-r. Endpoint symmetry required.

## Frozen reference model

Only original unweighted simple TRAIN adjacency and observed node attributes; use existing ogbl-collab train/validation arrays and negative schedules. For every candidate(u,v),delete its undirected edge if present. Anchor i's reference vertices exclude i,other endpoint,and ALL actual neighbors after deletion. Distinct vertices within each reference neighborhood; no sample-with-replacement. Zero-degree anchor has empty reference and NULLmu=0 exactly.

Match the EXACT count in each joint stratum of (neighbor log2-degree bin,anchor-to-neighbor cosine bin width.05 on[-1,1]). Degree matching is in declared dyadic BINS, not exact numeric degrees; cosine matching is in declared bins, not equality of every cosine. Degree of reference/observed neighbor is evaluated in the same masked train graph; endpoints are excluded, so other degrees equal original train degrees.

For each anchor/degreebin build a fixed uniformly sampled eligible nonneighbor proposal reservoir of size min(eligible_count,max(512,min(8192,16*largest required cosine-bin count))). Split its members by actual anchor cosine. Reservoir seed fixed20261021+anchor/degree codes; masks/eligibility applied BEFORE reservoir sampling. Then16 independent without-replacement draws per matched stratum. Two independent8draw banks provide expectation-noise diagnostics; final NULLmu averages16 normalized aggregates. This is a finite proposal-bank conditional null, not an exact analytic expectation over every possible graph rewiring.

If eligible reservoir is too small in any stratum, mark endpoint unsupported; do not merge bins, use replacements, use labels, or tune proposal limits after seeing results. Features for unsupported pairs are marked missing in diagnostics; they cannot be silently imputed as a new signal. Minimum sample coverage gate below determines whether full preparation is justified.

Randomness derives from anchor identity,bin and fixed study seed,not candidate labels. Freshly rebuilding G-minus-target must give identical target-masked features with the same fixed seeds. Node IDs are used only to make repeatable draws,not as learned inputs.

## Predeclared feature precheck

Use2048unique training candidate keys drawn from existing cached TRAIN population (actual train+seed0 negatives) and2048unique validation candidate keys; sampling uses no labels. No heldout target outcomes in references, scaling or strata design. Save sampled keys/features and matching failures. Separate toy checks cover fresh graph rebuild,target removal,endpoint swap,zero degree and exact joint-bin count/uniqueness for all draws.

Require:
- Toy/bookkeeping PASS; exact target deletion and endpoint symmetry.
- Supported reference pairs >=95% in BOTH sampled train and validation populations. Report degree-specific support; no algorithm fallback to pass this gate.
- Correction std>1e-6 on supported training pairs, and correlation between two8draw-bank corrections >=.5, with nonzero bank std. A noise-dominated reference isn't promoted as estimated expectation.
- Not numerically equal to r,cosine,or a predeclared simple feature span. Fit label-free linear regressions predicting delta from standardized[cosine,r,logdu,logdv,logsumdeg,logabsdiffdeg,logCN] and from those plus the four original inner products. Flag near-numerical redundancy only if validationR2>=.9999 and residual/std(delta)<=.01. This is a practical degeneracy screen,not proof of novelty or irreducibility from the original graph.

No threshold changes/resampling rescue. If a gate fails,writeNO_GO and stop WITHOUT neural training; retain all diagnostics. Feature-only stage can complete the request with a scientifically explainedNO_GO.

## Minimal training plan, only if all feasibility gates pass

OriginalL3 reference seeds0–2 exact20epoch outputs reused. Four matched added33parameter residual heads (12newfits):
- SCESC: oldL3 retained, supplementary [standardized r,standardized excess] head2->8ReLU->1.
- CAPACITY: same extra33head on [cosine,r],no new background.
- SHUFFLED_BACKGROUND: same33head on [r,excess using fixed coordinate-permuted NULL backgrounds]. One fixed nonidentity coordinate permutation applied to BOTH NULLmu vectors; preserves norms and candidate-local target masking but breaks background-coordinate correspondence. Report change rate and limitations: it is coordinate/background alignment control,not a node-correspondence shuffle. If it is ineffective,mechanism unresolved/no promotion.
- FOUR_DOT_MLP: oldL3 retained,additional ordinary4->4ReLU->2ReLU->1=33params on four original inner products xu.mu,xv.mv,xu.mv,xv.mu. No conditional null.

All original host/R/G/P/router and additiveL3 definitions kept; new weights train jointly from paired original initialization. Total39961 vsreference39928. Fixed train20epochs,seeds0/1/2,final20primary,5secondary,original LR/sampler/batch8192/evaluation. Same officialfull100000negative pool. Hits50primary,Hits10/global_poolMRR/CE/AUC/AP secondary; lowdegree min endpointdegree<4 fixed subgroup retains fullnegative pool.

Train-only standardization. Report all seeds and contrasts. MechanismGO requires positive meanHits50 and>=2/3wins against original,CAPACITY,FOUR_DOT and an effectiveSHUFFLE; lowdegree findings secondary. Useful secondary performance may be retained as exploratory,not renamed a confirmed null mechanism. Fail controls -> NO_GO, no tuning/extension. Prior-art/novelty NOT_CONFIRMED.

This protocol's only pretraining adjustments allowed are implementation-error fixes without changing the null/gates/hypothesis. Record them in C2C history.
