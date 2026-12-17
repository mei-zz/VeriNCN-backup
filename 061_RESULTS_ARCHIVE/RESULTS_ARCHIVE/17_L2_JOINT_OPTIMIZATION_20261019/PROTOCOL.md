# L2 joint metric optimization V1 — 2026-10-19

User authorizes performance-oriented L2 development. Workspace DCDLP-main, server10.16.126.245, mei_env. Existing split and original20epoch negative schedules, no historical test access. Preserve all old model definitions and results; this is a new version.

## Why this experiment

Experiment16 posthoc contrast gate retained a Cora lead but degraded CiteSeer vs the jointly trained full model. Train backbone, R/G/P experts, new gate and unchanged-definition L3 together to determine whether the performance lead survives co-adaptation and whether CiteSeer transfer improves. No promise of gain or new routing principle.

## Four fixed arms

RICH_JOINT: rich endpoint10 plus repeated cosine, structural12. CONTRAST_JOINT: replace the extra coordinate with exact frozen-feature r=q−b. SUM_JOINT: same extra coordinate q+b. SHUFFLE_JOINT: r shuffled within candidate-masked degree/S/P3/direct-cosine buckets, without labels.

All gates11→16→16 and12→16→16, concatenate32→16→3 softmax;1523trainable gate parameters, identical initialization. G_RICH's repeated cosine deliberately matches declared width, not new information dimension. No dormant capacity pads. Original R/G/P225 and L333 definitions unchanged; all weights now train jointly from matched original initialization rather than fitting gates on frozen experts. New added1781parameters versus original341. No hard support, null expert, new loss or learning-rate sweep.

Gate norm: weighted training mean/std using original5epoch per-seed occurrence frequency, consistent with frozen base auxiliary normalization. All full training-key and validation-key gate features are prepared using training-visible inputs only; no validation labels fit transforms. Main/shuffled r share the same unshuffled training scale. Directly read the existing semantic cache instead of reimplementing q. q averages both cross endpoint-neighbor terms. All cached auxiliary features preserve their original per-candidate target deletion.

## Training and evaluation

Three datasets Cora/PubMed/CiteSeer, seeds0–2, four arms:36new end-to-end fits. Use actual original scope['train'] with its host batch-edge deletion, original Adam learning rates/batch sizes, QTHS25 semantics and prepared20epoch schedules. First5schedule entries must equal frozen5epoch arrays. Gate construction and sanity checks restore training RNG. No posthoc training-pool monitor is used; every model trains from original supervised training inputs.

Fixed final20epoch validation is primary. Epoch5 is separately reported auxiliary budget evidence; no best-epoch selection. Six metrics MRR primary, CE/Hits10/Hits20/AUC/AP secondary. Original D_CONTEXT20 seed-matched validation records reused as reference, not retrained. New arms have greater gate capacity; mechanism attribution depends on their direct matched comparisons, not historical original alone.

Verify identical initial full state and all20epochs' negative/permutation/CPU/CUDA RNG hashes across new arms. Function/data differ deliberately. Per-seed full results, scores, final20weights saved. Twelve primary MRR comparisons:contrast minus original/rich/sum/shuffle over3datasets, with exact paired sign-flip and Holm12. n3 is a practical screen, not a reliable significance gate. Epoch5 belongs to a separately reported secondary family.

## Performance decisions

Retain positive, coherent performance leads rather than requiring every comparison significant. A practical continuation candidate should improve original and rich meanMRR by at least0.001 on≥one dataset with≥2/3seed wins, while CiteSeer direction and other datasets are explicitly reported. Whether to retain a narrower dataset-dependent improvement is a later scientific/user decision. Only rich improvement does not establish contrast-specific semantics; require comparison with sum and a changed shuffle. No test-based choice or architecture rescue.

This batch ends after36fits and a report; no automatic next candidate, broad parameter search, seed expansion, external model or test. If favorable, freeze the best-supported single design before larger ablations/external experiments. All comparisons/arms, including negative ones, remain.

## Resource plan

Three CPU preparation workers reuse training graph and old context/structure caches to fill endpoint/heuristic features for all cached keys (about0.43M/3.77M/0.38M train keys). Compressed derived cache only, no new datasets. At most4GPU training workers,2torch and4numba threads each, require≥4GiB free GPU at worker admission. Reserve2GiB filesystem space; after cache preparation require170MiB additional free for this batch's checkpoints. No old cache/dataset/weights deletion. Resource admission failure stops with a clear status rather than silently pruning files.

Use a detached controller. Verify actual training epochs and no errors, then stop foreground monitoring. Full collection later uses server.py fetch. No original archive or manuscript rewriting during training.
