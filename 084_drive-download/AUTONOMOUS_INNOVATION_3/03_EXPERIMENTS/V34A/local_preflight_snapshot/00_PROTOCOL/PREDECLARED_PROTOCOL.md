# V34A predeclared protocol

**Version:** 1.1; amended and frozen before feature preflight/model fitting. **Scope:** validation-only structural necessity audit. The server snapshot is `/home/ubuntu/lchr_v2`; it matches the authorized DCDLP-main manifest and relevant frozen source hashes but does not include Git metadata. The specific pretraining clarification is preserved in `PROTOCOL_AMENDMENT_PRETRAINING.md`.

## Data access and partitions

The only source-array members opened from each NPZ are `x.npy` and `train.npy`. The archive member table is inspected only to verify those names; no historical validation or test member is read. Unique undirected edges from `train.npy` are deterministically partitioned per dataset into 80% inner training, 10% discovery validation, and the remaining 10% confirmation holdout using NumPy PCG64 with seed 3401 + dataset index. Split IDs and hashes are saved before model training. The training-visible graph uses inner-training positives only. Discovery and confirmation positives never enter message passing or feature construction.

Discovery and confirmation each use 20 sampled nonedge candidates per positive, generated once with fixed dataset/split seeds. Negatives exclude every known positive in the original `train.npy`; discovery and confirmation negative pools are reserved before training negative sampling. Training uses one fixed, seed-specific 1:1 nonedge set, sampled from the inner-training positives and reused across epochs; it excludes all known original training positives and all reserved evaluation negatives. The same negative IDs, batches, split and epoch budget are shared across paired arms. This deliberate fixed-negative schedule keeps each paired run deterministic and feasible for the 20-epoch budget audit.

## Frozen host and training

All arms use the official V17.4 NCNC host: one-layer 256-dimensional pure GCN and `incn1cn1` predictor, original dataset-specific NCNC configuration, two-group Adam learning rates, batch size, dropouts, edge masking and fixed final-epoch checkpoint. Every arm starts from the same host and predictor initialization for a given dataset/seed. Added residual heads are zero-initialized. Training negatives are injected into the unchanged official V17.3 `train` function through a deterministic sampler override; the function's batch target-edge masking remains unchanged. No validation-based checkpoint selection is performed.

## Frozen R-HSPE and controls

- **C0:** NCNC only.
- **C1:** exact frozen V17.1 R-HSPE candidate-specific rank-pair tokens, mean/max pooling, log token count and log support count, zero-initialized 75-parameter residual.
- **C2:** nominally capacity-matched count-only residual. Let `(z_T,z_S)` be training-standardized `log1p(token_count)` and `log1p(support_count)`. Encode the fixed basis `[z_T,z_S,z_T²,z_S²,z_T z_S,|z_T-z_S|]` with the same active 6→8 ReLU adapter and zero-initialized 18→1 head used by C3–C5 (75 parameters). The head summary duplicates the 8-dimensional hidden state and appends the two normalized raw counts. Every basis coordinate is a deterministic function of the two counts; no rank-pair descriptor is used. Basis normalization is fit only on inner-training candidates.
- **C3:** six predeclared classical graph features: sorted endpoint-degree sum/product, common-neighbor count, Adamic–Adar, resource allocation, and simple length-3 path count; train-only standardized 6→8 ReLU adapter and 18→1 head (75 parameters).
- **C4:** six exact weighted-projection features: S, T, maximum multiplicity product, log-multiplicity product sum, weighted RA, and weighted-degree sum; same 75-parameter adapter.
- **C5:** six degree-aware descriptors: sorted endpoint degrees, common-neighbor count, mean/max/std common-neighbor degree, and mean squared common-neighbor degree; same 75-parameter adapter.
- **C6:** independent graph-only reconstruction of C1's exact rank-pair token multiset from the original graph and target masking, without using the C1 feature cache; same 75-parameter R-HSPE slot. It is an equivalence diagnostic, not an independent-information claim.
- **C7:** stronger active nonlinear count-only branch: 2→16→8 ReLU encoder, duplicated hidden summary plus both count channels, and zero-initialized 18→1 head (203 parameters: 48 + 136 + 19).
- **C8:** frozen R-HSPE slot with all rank-token inputs set to zero while preserving token multiplicity and explicit counts; 75 declared parameters.

All scalar/vector feature normalizers are fitted only on inner-training candidates (inner-training positives plus seed-0 training negatives). R-HSPE rank ECDF is fitted only on active raw stars from the inner-training graph. Pair features are candidate-target-masked for inner-training positive edges. Held-out positives are absent from the visible graph, so no target edge is present to remove for evaluation candidates.

Capacity accounting uses active pathways, not only declared parameters. Frozen C1 has 75 declared / 51 active parameters because 24 weights multiply structurally zero rank-token input coordinates. C2 has the same 75-parameter 6→8→18→1 topology with six active count-derived inputs, subject to the observed per-dataset feature-variance audit. C7 has 203 active parameters and is the larger nonlinear count-only control. No parameters are added solely as unused padding.

## Pretraining audits and gates

Before fitting: verify the frozen source hashes; run exhaustive n=4 graph and deterministic random graph tests against brute-force edge-removal references; check endpoint symmetry, target masking, graph-only reconstruction, S/T identities, duplicate extraction consistency, parameter counts, identical host initialization, and identical paired candidate IDs. Feature design and contrasts are frozen before discovery labels are evaluated.

**Phase A:** C0–C8; Cora, PubMed, CiteSeer; seeds 0,1,2; 5 epochs; fixed final checkpoint. Primary metric is discovery MRR; secondary metrics are CE, Hits@10/20, ROC-AUC and AP. Promote to Phase B only if at least one dataset has positive mean C1−C2 and C1−C4 MRR differences and at least 2/3 paired wins against each. If C7 outperforms C2, C1−C7 remains a required explicit contrast.

**Phase B:** only after the Phase A decision is written and the confirmatory family is locked, run C0,C1,C2,C4,C5,C7 on all datasets, seeds 3–7, 5 epochs. The family is 15 paired contrasts (five contrasts × three datasets); use exact two-sided paired sign-flip tests, paired bootstrap percentile intervals, then Holm correction across all 15 p-values.

**Budget robustness:** irrespective of Phase B promotion, run C0,C1,C2,C4,C7 on discovery only, all datasets, seeds 0–2, 20 epochs, fixed final checkpoint. This is a separate optimization-budget robustness analysis, not another confirmation set.

No architecture search, rescue tuning, historical test access, test reevaluation, frozen-method edits, DSR edits, or V3.1 edits are allowed.
