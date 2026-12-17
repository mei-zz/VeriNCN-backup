# Next Experiment Proposal: DSR_ROUTING_FRESH_SPLIT_CONFIRMATION

## Status and hypothesis

**Proposed only; not started.** Test whether frozen DSR's learned candidate-conditioned R/G/P routing adds predictive value beyond fixed fusion, global weights, shuffled router context, and repeated GRAPH on newly generated train-derived graph partitions.

Hypothesis: across newly generated graph partitions from source-train positives, frozen DSR M3 has higher validation MRR than each of M2, D1, D6, and D8 because it uses the correct candidate-to-structure correspondence. A positive result supports an empirical routing contribution only; it does not establish novelty or priority over Link-MoE.

## Frozen arms

Keep existing implementations unchanged:

- M0: NCNC.
- M1: NCNC + frozen R-HSPE.
- M2: fixed R/G/P fusion.
- D1: learned global source weights.
- D6: DSR with candidate router context shuffled across candidates.
- D8: repeated-GRAPH control.
- M3: full frozen DSR.

M0/M1 show progression. Critical controls are M2, D1, D6, D8. No feature, architecture, threshold, or loss tuning.

## Preregistered protocol

- Datasets: Cora, PubMed, CiteSeer.
- Create 12 fixed random 80/10/10 edge partitions per dataset from source train positives only, split seeds 91001–91012. Do not open or reuse original validation/test labels or historical test artifacts.
- Build message-passing graphs from each partition's inner-train positives only. Mask each target pair from candidate-specific graph features.
- Freeze train/discovery/confirmation candidate pools and all split hashes before fitting. Training groups use inner-train positives only. Negative eligibility excludes all known source-train positives to prevent known-positive collisions, but no discovery/confirmation candidate or label is used as a training example or sampled negative.
- Run all seven arms at optimizer seeds 0, 1, 2 on identical split graphs, batches, candidate groups, negative draws, initialization conventions, and optimizer budgets. Five epochs; final checkpoint only; no best-checkpoint selection.
- Average the three optimizer seeds inside each partition. The 12 partitions reuse the same source positives and graph, so they are partition-sensitivity replicates, not 12 independent graphs or datasets. Any interval or test is conditional on this dataset and partition generator; do not use it to claim external-graph generalization.
- Primary metric: validation MRR. Secondary: CE, Hits@10, Hits@20, AUC.
- Report all 12 partition-paired contrasts per dataset and control, per-partition values, means, medians, wins, and uncertainty from a paired bootstrap that resamples target positive pairs within partition and partitions as a sensitivity layer. Report exact sign-flip results only as conditional robustness summaries, with Holm correction across the 12 dataset-by-control primary comparisons; clearly state that overlapping training graphs limit inferential independence.
- Seal the confirmation candidate pool until protocol and code hashes are frozen. Discovery can only trigger the preregistered gate; no architecture adjustment followed by a claim that the same confirmation is fresh.

## GPU and compute plan

Use the existing Tesla V100 16 GB server and mei_env. One training process at a time, four CPU threads, deterministic split-specific caches, and a disk check before launch. Total: 3 datasets × 12 splits × 3 optimization seeds × 7 arms = 756 fits. V35A took about 1,366.6 seconds for 168 five-epoch fits, approximately 8.1 seconds per fit; rough training estimate is 1.7 GPU-hours for 756 fits, plus preprocessing and audit. Reserve 2–3 hours, not a guaranteed runtime. V35A peak memory was about 1.8 GiB; verify with a short non-scored smoke run and check free space/GPU before full launch. Do not change the protocol to increase concurrency.

## Go/no-go

GO for a bounded empirical routing claim only if on at least two of three datasets M3 exceeds each of M2, D1, D6, D8 by at least 0.002 mean split-level MRR, wins at least 10/12 partitions for every contrast, has a paired-bootstrap 95% interval wholly above zero, and remains Holm significant at 0.05 under the conditional partition analysis. On the remaining dataset, M3 must not trail M2 by more than 0.002 MRR.

If the gate fails, conclude routing necessity is not established under this protocol, preserve all results, and stop. No rescue tuning, extra candidate generation, or follow-up training is included.

## Strongest falsification and limits

The strongest falsifier is M3 being indistinguishable from or worse than M2, D1, D6, or D8 across fresh splits—especially if shuffled context or repeated GRAPH matches it. That would show current evidence does not isolate necessary candidate-conditioned routing. If the gate passes, compare novelty carefully against direct prior art including [Link-MoE (NeurIPS 2024)](https://proceedings.neurips.cc/paper_files/paper/2024/hash/1d0bcb52067128f826c86db234280dce-Abstract-Conference.html); scope the claim to the tested setting.

## Authorization boundary

No split generation, training, or server job was started during closeout. This proposal requires separate authorization before execution.

