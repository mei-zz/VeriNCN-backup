# Reviewer-driven joint simplification completion

Date2026-10-18, workspaceDCDLP-main. User authorized the main agent to complete experiments driven by independent reviewer feedback. Three frozen reports and their post-review synthesis are archived in E:/Z/后续实验结果_20261018/11_REVIEWER_DRIVEN_COMPLETION_20261018/ .

## Scientific question and cells

All four cells retain NCNC, GRAPH/PBD experts and the frozen33-parameter context head.

|Cell|R expert|Fusion|Added declared parameters|Source|
|---|---|---|---:|---|
|A|frozenR-HSPE|frozenDSR router|341|existingBUDGET20 D_CONTEXT|
|B|75-parameter count MLP2→6→7→1|frozenDSR router|341|existingBUDGET20 COUNT_CONTEXT|
|C|frozenR-HSPE|fixed1/3|258|existingBUDGET20 FIXED_CONTEXT|
|D|same75-parameter count MLP|fixed1/3|258|newCOUNT_FIXED_CONTEXT|

Only D is newly trained. Original definitions and histories are not edited. This is an ablation, not a new innovation candidate. Per-factor declared counts match, but the originalR and count MLP have different effective function classes; no equal-effective-capacity claim.

## Fixed execution

- Existing canonical Cora/PubMed/CiteSeer split, seeds0–9, fixed20 final epochs, newfits30. Evaluate/save validation at5/20 for completeness, not checkpoint selection.
- Import the exact BUDGET20 COUNT_CONTEXT constructor, assert initial full state matches its frozen reference, then delete only the router and select fixed1/3 mode. All remaining host/expert/semantic states retain their existing initialization. Count-head final layer remains zero initialized.
- Rebuild optimizer with the exact original host/predictor learning rates. Same batch, target deletion, negative schedule and normalizers. Reuse the BUDGET20 first20 schedule, do not create negatives or a split.
- Per-epoch negative/permutation/CPU/CUDA RNG traces must match the existing count-routed reference. Losses and validation metrics are expected to differ. Sanity checks do not change weights or RNG.
- Save every result, all six metrics CE/MRR/Hits10/Hits20/AUC/AP, validation scores, parameters, timing and final checkpoints. Do not tune based on direction.

## Analysis declared before training

- Primary family is A−D validationMRR for three datasets, Holm3, ten paired optimizer seeds. Report means, wins, exact two-sided sign-flip and10,000 paired bootstrap percentile intervals. Seeds are not graph samples.
- Secondary descriptive contrasts A−B, A−C, B−D, C−D and interactionA−B−C+D. Keep metric deltas for all six measures; do not select the most favorable contrast or mint another significance claim.
- No predefined application equivalence margin. Non-significance does not establish equivalence/non-inferiority. A favorable joint interaction does not prove each mechanism independently necessary.
- Baselines A/B/C are the90 existing20epochvalidation trajectories. No historical test value enters training or configuration selection. TestOFF; this campaign has no new test authorization and requires none for its declared validation-only scope.

## Resource and failure bounds

Use mei_env, detached controller, up to4GPU workers with memory admission,2CPUthreads per fit,2GiB free-disk reserve and2hour wall cap. Existing source/cache/schedule hashes are verified. No new feature cache required. Failure stops execution, preserves evidence and permits implementation corrections without parameter rescue.
