# L2 support-constrained residual fusion V1 — frozen screening protocol

Date: 2026-10-19. Workspace: DCDLP-main. User selects continued L2 strengthening, superseding the handoff's recommendation to stop experiments. Historical methods, L1/L3 definitions and prior results remain unchanged. This is a newly versioned L2 extension, not a claim that old DSR routing has been vindicated.

## Scientific hypothesis

A structural residual should not be forced into a candidate when its actual source witness is absent. Softmax over only R/G/P cannot assign all structural weight to zero. Test whether support-constrained routing with an explicit zero residual improves a frozen NCNC+L3 host over both strong ordinary gating and unconstrained zero-expert gating.

For candidate-masked graph, masks are mR=1[T>0], mG=1[S>0] (the actual projected-G common support), mP=1[P3>0]. R/G masks are empirically identical by construction, so this is not three independent support indicators. Missing shared support can itself be predictive negative evidence; suppression is a hypothesis, not an axiom of optimal prediction.

Given gate logits aR,aG,aP,a0, alpha_j=m_j exp(a_j)/(exp(a0)+sum_k m_k exp(a_k)); alpha0 is the remaining probability. Predict frozen NCNC logit + frozen L3 residual + sum_j alpha_j frozen expert_j. When all masks are zero, the prediction equals that same frozen NCNC+L3 component exactly, without a structure-dependent offset. This component was co-trained in the full model; it is not the independently trained N_CONTEXT model.

## Arms: identical frozen full20 checkpoint per seed

- ORIGINAL_FULL: unchanged D_CONTEXT20 score (replay verified), no fitted parameters.
- FROZEN_HOST_L3: same checkpoint minus structural fusion; not a separately trained host.
- FIXED_FULL: equal R/G/P over same frozen experts + host/L3.
- LM3_BAL: rich Link-MoE-style ordinary three-way gate, balanced BCE.
- LM4_NULL: same rich gate, four outputs including zero residual, no support mask.
- LM4_SUPPORT: main candidate, four-way gate with actual hard support constraints.
- LM4_SHUFFLE: exact same gate, mask-vector correspondence shuffled within target-masked endpoint-degree buckets; no labels. Report actual change rate and low-power limits.
- LM4_DUP_G: same four-way gate and inputs; repeat G residual in the three real slots. This removes source diversity, not rich gate input information.

All four-output arms have exactly equal trainable gate capacity and paired initialization; LM3 has17 fewer parameters and is an explicit lower-output comparison. Do not use dormant padding to claim effective matching. The frozen checkpoint's unused original router stays unused, not trained. R/G/P225 and L333 are frozen. Only the new gates train.

Gate architecture copied from the earlier strongest rich gate: endpoint-summary10→16→16 and structural12→16→16; concatenate32→16→3/4. All outputs initially zero. No new features, data or architecture sweep. This is an adapted gate comparison, not the official Link-MoE benchmark.

## Populations and fitting

Use LINKMOE_ROUTING_20261018/cache existing gate population and existing 90/10 monitor mask. No new graph split or holdout. No evaluation negatives used as training negatives. This is post-hoc fitting on historical training inputs; the backbone saw monitor labels during its old training. Do not call monitor independence or cross-fitting established.

Fit normalization on gate-training rows only. Balanced BCE(pos)+BCE(neg), Adam1e-3/weight_decay0, paired positive/negative batch2048, same permutations all arms, max300 gate epochs, patience30 on existing gate-monitor BCE, min improvement1e-6. This reuses the documented balanced-gate recipe, without test-based selection. Frozen base was trained20epochs on fixed-pool schedule. Gate epochs are not backbone epochs and total budgets are not claimed equal to the original jointly trained router.

Evaluate canonical validation: all Cora/PubMed/CiteSeer, existing one-positive/20-negative populations. MRR primary, CE/Hits10/Hits20/AUC/AP secondary. Historical final test never loaded/scored.

## Bounded sequential plan and decisions

Phase A: seeds0,1,2, all3datasets, five fitted gates=45 small gate fits over9 frozen checkpoints. A lead qualifies if on at least one dataset SUPPORT−LM3 MRR≥0.001 with≥2/3 wins, SUPPORT−NULL positive with≥2/3 wins, and mean SUPPORT−SHUFFLE and SUPPORT−ORIGINAL_FULL positive. This is a feasibility/effect gate, not significance with three seeds.

If qualified, freeze exactly this candidate and run seeds3–9 for all three datasets:105 additional small gate fits over21 frozen checkpoints. Report those seven seeds separately and all10; do not call this an independent split or blind confirmation. Otherwise stop afterPhaseA, retain all signals and adverse results; no rescue variants or new automatic candidate.

Predeclare15 primary MRR contrasts: SUPPORT minus ORIGINAL_FULL/LM3/NULL/SHUFFLE/DUP_G, across3datasets. Report paired per-seed means/wins,95% bootstrap CI, exact sign-flip and Holm15; report secondary metrics without selectively promoting their pvalues. Adaptive phase selection is disclosed.

An L2 performance lead is retained where gains are practically useful and consistent. Stronger support-specific interpretation additionally needs gains over same-capacity NULL and effective SHUFFLE, rather than only over old DSR. Null-only gains belong to generic abstention, not unique structural conditioning. No priority/novelty claim based on performance.

## Runtime and stop

mei_env, at most2 concurrent workers,2torch threads each, existing cached features read-only, no large new feature caches. Preserve at least2GiB disk reserve, stop launch on worker errors. Keep learned gates, per-seed metrics and validation score arrays. Once detached execution is demonstrably stable, stop this foreground session. No long monitoring; user asks for retrieval later.
