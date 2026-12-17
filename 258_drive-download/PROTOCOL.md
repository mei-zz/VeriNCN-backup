# SOC external long-budget comparison — frozen 2026-10-20

Workspace: DCDLP-main. Task: SOC_EXTERNAL_LONG100_20261020.

## Question and finite experiment matrix

Does the retained full model with the frozen second-order semantic contrast (SOC) supplement have useful competitive performance against external NCNC and BUDDY when all are trained for a sufficiently long, fixed budget?

Four existing datasets: Cora, PubMed, CiteSeer, ogbl-collab. Three paired optimization seeds: 0,1,2. Three arms: SOC, NCNC, BUDDY. **36 new fits, 100 epochs each**, trained from initialization. No tuning sweep, fresh split, test evaluation, automatic expansion, figure production, or manuscript update.

Three seeds retain continuity with the previous collab screening and bound turnaround. Report all seeds and sample SD. This is not the ten-repeat leaderboard reproduction recommended in the upstream repositories, nor evidence from independent graph splits. A larger repetition count can be considered later; it is not silently added to this task.

## Literature basis for the budget

- NCNC official README gives `--epochs 100 --runs 10` for Cora, CiteSeer, PubMed, and collab: https://github.com/GraphPKU/NeuralCommonNeighbor/blob/main/README.md . Paper: Neural Common Neighbor with Completion for Link Prediction, ICLR 2024, https://arxiv.org/abs/2302.00890 .
- BUDDY official runner has default `--epochs 100`; its README gives dataset-specific commands and recommends `--reps 10` for leaderboard reproduction: https://github.com/melifluos/subgraph-sketching/blob/main/src/runners/run.py and https://github.com/melifluos/subgraph-sketching . Paper: Graph Neural Networks for Link Prediction with Subgraph Sketching, ICLR 2023, https://arxiv.org/abs/2209.15486 .
- These are concrete official recipes, not a universal rule that 100 epochs guarantees convergence or publishability. Learning curves and last-epoch behavior will be examined.

## Frozen methods and official-baseline settings

SOC is the retained NCNC + R-HSPE + semantic-guided R/G/P fusion + original L3 system with the same 33-parameter SOC supplement as experiment27. SOC inputs are exact candidate-deleted projection variances of unit raw attributes; s=0.5*(cross_u+cross_v-self_u-self_v), s_norm=s/(1e-8+0.5*sum_four_variances). A train-normalized 2→8→1 ReLU head has zero-initialized output. Existing I1/I2/original-L3 definitions and old sources/results are unchanged. Only a new version is trained.

For citation data, use the retained CONTRAST_JOINT host and the frozen B0 NCNC host with original dataset-specific author NCNC settings. For collab, use the existing 64-dimensional NCNC host; both SOC and NCNC retain batch8192 and the same optimizer recipe. NCNC's author collab command uses batch65536; this common memory-compatible adaptation must be disclosed.

BUDDY uses the pinned author class (commit3562d94a07d1166faa0949030824bf75ad9bb2c4). Citation settings follow the official default commands: hidden1024, batch1024, Adam1e-4, feature/label/sign dropout0.5, hash2 hops; PubMed uses3 hops and feature dropout0.2. **Collab now uses the author README's dedicated recipe**: Adam0.02, feature dropout0.05, label dropout0.1, add_normed_features=True, other defaults unchanged. This change is literature-based and declared before any new scores. It is a separate version from experiment23's generic-default BUDDY.

The common collab graph remains the complete designated training graph, unweighted and duplicate-collapsed for message passing. The author's year2007 filter and validation-edge-as-input option are not applied, because every compared method must use the same training-visible graph. All comparisons are common-protocol adaptations, not claimed official published-score reproduction or equal-FLOP comparisons.

## Training populations and masking

- Citation: use the existing official project split and training candidate universe. Epochs1–20 use the exact BUDGET20 schedules. Epochs21–100 follow the already published-in-project BUDDY100 recipe: uniform with-replacement draws from the canonical unique first-five-training-epoch negative population, RandomState(20261018 + seed*997 + dataset_index*1000003). Generate the exact same arrays for all three methods. This is resampling within a fixed candidate universe, **not 100 epochs of fresh native graph-wide negative sampling**. NCNC and SOC keep the same batch-positive target masking; BUDDY's sketches and one-hop features use exact candidate-local target deletion. Masking differences between model families are disclosed, not described as bitwise identical neighborhoods.
- Collab: same seed-specific training-positive occurrences and fixed uniform training-nonedge negative arrays as experiment23/27, reused for100 epochs in all three arms. No evaluation negatives are used as training source; held-out labels are not consulted to filter or design features. Accidental latent false negatives remain a known negative-sampling limitation.
- Candidate-specific SOC excludes the opposite endpoint from each neighborhood exactly, with no neighbor sampling or random feature projection. Feature normalization uses training occurrences only. Citation dimensionality3703 is handled with smaller algebraically identical GPU blocks, not dimension reduction.
- Train, validation arrays and negative-sequence hashes are saved. No test file is read, no old test metrics are used to select settings, and no new partition is created.

## Metrics, checkpoints, and intermediate evidence

Primary comparison: **fixed final epoch100** for all models. Citation primary MRR against the frozen20-negatives-per-query population; collab primary official strict Hits@50 against100000 shared negatives. These MRR definitions are not interchangeable across dataset families.

Validation at epochs5,10,20,30,40,50,60,70,80,90,100. Save all raw positive/negative scores, not just the best result. Secondary best-validation summary selects the same primary metric over this exact grid for every model, with earliest tie; report it separately from fixed100, never hide adverse final epochs. No test evaluation of these checkpoints is included.

Citation metrics: MRR, Hits@10/20, CE, AUC, AP. Collab adds Hits@50/100 and shared-pool MRR. Keep per-seed metrics, mean/sample-SD, all paired differences and wins. No requirement for all datasets or metrics to win. Declare useful scoped gains separately from SOC-specific mechanism evidence or originality.

Save epoch20/50/100 model, optimizer, and RNG recovery checkpoints and best-validation weights. Save per-epoch loss, optimizer steps, learning rates, timing, negative hashes, RNG hashes; cache exact SOC moments and training normalization; save low-degree/other-degree validation metrics and fixed-prefix SOC additive-output probes. These are diagnostics for later research, not additional selection metrics or new innovation claims.

## Resources and stop boundary

Run on10.16.126.245 in mei_env. Verify local Git identity and remote project layout/source hashes; remote deployment has no .git, which is explicitly disclosed. Reuse validated datasets and feature caches. Estimated extra persistent storage under3GiB; initial free8.0GiB, keep2GiB reserve. No deletion needed. Up to4 workers, at most2 collab jobs at once, stagger admission and inspect free VRAM. Use3 BLAS threads/worker on40 CPUs; exact feature preparation is GPU accelerated. No parameter or precision change merely to improve utilization.

Stop foreground monitoring once feature/preflight checks pass and detached real training is demonstrably advancing without error. The finite controller finishes all36 jobs and writes numeric summaries; it does not create another method, run test, or draw figures. User will request retrieval after completion.

## Retention and interpretation

Retain a scoped performance lead if relevant primary or secondary gains against an external model are useful and reasonably consistent across paired seeds. Report adverse metrics, long-budget reversals, and stronger-baseline failures. External superiority of the full SOC system does not alone establish that the33-parameter SOC component caused the gain. Previous controls remain available for attribution and do not automatically veto retention.
