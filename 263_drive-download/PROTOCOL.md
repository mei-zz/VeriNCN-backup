# L2 end-to-end fixed-configuration seed extension — 2026-10-19

User requests retrieval and continued progress. Completed experiment17 has useful performance signals, so continue the exact four frozen configurations with optimizer seeds3–9; do not change architecture, normalization, learning rate, sampler, loss or checkpoint.

## Existing evidence and bounded goal

Experiment17 completed36fits:three datasets × seeds0–2 × rich/contrast/sum/shuffle. At final20, CONTRAST minus original/rich MRR is +0.009628/+0.002980 onCora and +0.003393/+0.001410 onPubMed, each3/3wins. CiteSeer vs original is essentially flat,+0.000027,1/3wins. Contrast does not consistently beat shuffle; mechanism remains unresolved.

Retain these practical signals without declaring a unique contrast-routing innovation. This extension asks whether the performance directions persist across more optimizer seeds of the same designated graph/split. It is not a new split, independent graph replication or blind holdout. Seeds0–2 motivated continuation and remain included transparently.

## Exact continuation

Use the unmodified L2_JOINT_OPTIMIZATION_20261019/runner.py kernel. New wrapper only changes task output directory and permits seeds3–9. Reuse the byte-verified gate cache from experiment17 and all original shared features/schedules. All other recipe details are frozen by experiment17/PROTOCOL.md.

New84fits:3datasets ×7seeds ×4arms,20epochs each. Combine original36 with these84 for120total fits over10seeds. Save epoch5 secondary scores and fixed final20primary scores/weights; never choose the best epoch. RICH_JOINT,CONTRAST_JOINT,SUM_JOINT,SHUFFLE_JOINT all retained. Compare original D_CONTEXT validation for each seed without retraining that reference.

Report all six metrics and paired deltas/wins. Primary12MRR comparisons at20:contrast minus original/rich/sum/shuffle over3datasets, exact sign-flip and Holm12. Epoch5 separate secondary family. Also report descriptive new-seed3–9 directions so original selection seeds do not hide reversal. Check identical initial states and20negative/permutation/CPU-CUDA RNG traces across new arms within each seed. No claim that10optimizer repeats establish graph-level generalization.

Keep any coherent practical improvement from a predefined arm. Do not hide a better ordinary/sum/shuffle control, relabel generic gate capacity as novelty, or claim semantic correspondence ifshuffle matches. A final model choice requires review of all datasets, especially CiteSeer. No new parameter variant in this batch.

## Storage and compute

Server10.16.126.245,mei_env. Before this batch, all36experiment17final checkpoints and nine cache/manifest files were copied locally and SHA256verified. Only those36redundant remote checkpoint files were deleted, all old metadata/validation scores preserved. Derived155.7MBcompressed cache moved to /dev/shm/DCDLP_L2_JOINT_20261019_cache and verified; experiment17/cache and newtask/cache are symlinks to it. Datasets, historical dependencies and other checkpoints were not deleted.

Cache RAM storage is volatile: local canonical backup is E:/Z/后续实验结果_20261018/17_L2_JOINT_OPTIMIZATION_20261019/cache. If server reboots, restore its nine files to the same /dev/shm target and verify the backup manifest before resuming. Do not silently regenerate different arrays. Old seed0–2 final weights are local-only in experiment17/results; restore them for later authorized scoring if necessary.

At most4workers,2torch/4numba threads,4GiB GPU admission threshold,2GiB filesystem reserve. No new cache duplication. Require370MiB beyond reserve before admission of this batch; stop clearly if resources fail. New checkpoints remain until results retrieval/verified backup. Never delete unbacked weights to make room.

Detached controller runs only these84fits then summarizes all120 and stops. No automatic ablations, external baselines, more seeds or test. Confirm training is stable, stop foreground monitoring. Historical final test remains closed; no new test permission is implied.
