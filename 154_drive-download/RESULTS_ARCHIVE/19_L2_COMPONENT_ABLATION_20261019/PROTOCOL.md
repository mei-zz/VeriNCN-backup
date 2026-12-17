# Focused component ablations of retained L2 — 2026-10-19

User requests continued progress and practical performance-first retention. Retain CONTRAST_JOINT as the L2 semantic-context-guided structural fusion design: ten-seed20epoch validation gains over original are Cora+0.008494(9/10),PubMed+0.003042(8/10),CiteSeer−0.003214(2/10). General improvements need not be universal. Specific contrast correspondence remains bounded because sum/shuffle can match; do not claim a uniquely established routing principle.

Freeze the current model; this task explains component roles rather than continuing architecture search. Use existing split, cached training-derived features, original optimizer/batches/QTHS25/negative schedules and exact20epoch kernel from experiment17. No test. Preserve old sources, results and the user's preference against extra strict audits or fresh confirmation partitions.

## Four removals

- NO_R: remove learned R residual expert. Keep G/P; two-way gate outputs1523−17=1506parameters. Total added1689 vs retained full1781.
- NO_G: remove learned G residual expert. Keep R/P, same sizes.
- NO_P: remove learned P residual expert. Keep R/G, same sizes.
- NO_ADDITIVE_L3: remove the33parameter final additive L3 head, retain all R/G/P, gate1523; added1748. Exact same r still enters the gate. This isolates the additive role, not all use of neighborhood semantics.

Source-removal ablations remove residual channels only. Their raw statistics remain in the rich router context. Do not claim all R/GRAPH/path information has been eliminated or infer full I1 necessity from this study. No capacity pads: removal intentionally reduces parameter count. All retained components initialize exactly as the full reference; new two-output final gates start uniform/zero weights, original backbone/L3/branch definitions unchanged.

## Execution and reporting

Three datasets, seeds0–2, four ablations=36new end-to-end20epoch fits. Reuse seed-matched CONTRAST_JOINT reference records from experiment17, without retraining the full model. Primary fixed final20, secondary5, never choose best epoch. Report six metrics and per-seed FULL−ablation differences and wins. Negative values and unfavorable metrics remain visible. n3 is a focused component screen, not a mandatory significance hurdle; no new statistical-audit campaign.

Keep useful component and dataset-specific benefits even if every metric/data/control does not improve. A component's lack of gain may motivate later simplification, not erasure of historical positive system results. This program ends after36 and report; no automatic retuning, larger repetition batch, baseline or test.

Server10.16.126.245/mei_env, up to4GPUworkers with4GiB free at admission,2GiB disk reserve. Reuse shared /dev/shm/DCDLP_L2_JOINT_20261019_cache via experiment17/cache symlink; local archive17/cache is its verified backup. No new large caches. The previous84final weights were locally SHA256verified before deleting their remote duplicates, freeing327MB; datasets/old dependencies unchanged. Past seeds0–9 full L2 checkpoints are now local in archive17(seed0–2) and archive18(seed3–9). New ablation checkpoints stay remote until backed up.

Verify basic runnable parameter counts, uniform initial gate and endpoint symmetry; do not add stricter scientific success gates. Stable detached training is sufficient to end foreground monitoring. After results, proceed toward necessary external comparisons and later source-data figures/tables, with final test separately authorized if needed.
