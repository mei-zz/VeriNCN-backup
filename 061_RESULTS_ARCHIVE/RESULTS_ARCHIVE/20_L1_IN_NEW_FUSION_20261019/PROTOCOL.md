# Existing COUNT control in the retained L2+L3 host — 2026-10-19

Three requested child reviews agree: retain L2 as a scoped performance-effective semantic-context-guided structural fusion design, stop adding L2 gate variants, and spend the next minimal experiment on L1 attribution in this new host. User prefers practical gains rather than universal or statistically significant wins. This task is not another rank-token rescue algorithm.

## Scientific question

Experiment19 FULL−NO_R20epoch is +0.004912(3/3)Cora,−0.001463(0/3)PubMed,+0.006315(2/3)CiteSeer. R residual has useful component evidence, but removal also changes capacity and routing outputs. Does exact R-HSPE in the current semantic-conditioned L2+L3 host improve over a simple existing T/S-count branch?

Old V34A/experiment13 count findings remain preserved; those used a different host/coupling. This one new-host control answers an unmeasured interaction context, without changing token definitions, rank statistics, pooling or gates.

## Only one new arm

COUNT_NEW_FUSION: start from exact experiment17 CONTRAST_JOINT architecture/initialization/training recipe. Replace R75 by the already defined COUNT_CONTEXT75module:log1p(T),log1p(S),original train-fitted normalization,Linear2→6/ReLU→7/ReLU→1,zero output head,slot seed3100100+100seed. Retain all rich routing inputs,1523parameter gate,G/P and additiveL3definitions. All weights train jointly from matched original initialization; this does not freeze learned G/P/L3 weights.

Total declared added1781matches FULL. Original R has51structurally-active parameters vsCOUNT75; matched declared size is not equal effective function class. No dummy padding and no new capacity tuning.

Three datasets ×seeds0–2 =9new20epoch end-to-end fits. Reuse FULL_L1=experiment17/CONTRAST_JOINT and NO_R=experiment19/NO_R same-seed records. No reference retraining. Report FULL−COUNT,COUNT−NO_R,FULL−NO_R, all6metrics, per-seed deltas/wins. Final20primary,5secondary, no best-epoch selection. No new split,old test closed. Optimizer,batches,masking,QTHS25 and full20negative schedules identical to experiment17.

Retain any coherent dataset/metric-specific token benefit; do not require all graphs or significance. If count matches/wins, preserve R as representation/structural component, narrow rank-necessity claims and stop this exact token-rescue family; move to external comparison rather than repeated rank/head searches. Neither outcome automatically rewrites the manuscript or authorizes test.

## Runtime

10.16.126.245,mei_env,up to4workers with4GiB GPU admission and2GiB disk reserve. Existing shared RAM cache is reused; no big new features/datasets. New checkpoints/score files kept. Earlier completeL2weights are locally archived17/18; experiment19ablation weights remain server and local after retrieval. No cleanup needed for these9fits. Stop foreground monitoring after actual epochs are stable.

Program ends after9and report, no automatic later candidate, extra confirmation, external baseline or test. Next expected step: decide L1 claim scope, then proceed to necessary external comparisons and paper figures/tables.
