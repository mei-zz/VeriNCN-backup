# Frozen-reference external-source decision experiment — Actor

Locked 2026-10-17 before any Actor model fitting. This is one external utility/robustness audit, not a new algorithm or a rescue of full rank tokens. Conditional-R failed all three promotion gates; no full-R architecture variant is included here.

## Dataset and visibility

Official Geom-GCN film/Actor raw source: 7600 nodes, 932 keyword features, 26659 undirected unique nonself positives after canonicalization. Split seed20261017:21327 inner train,2665 discovery,2667 sealed. Only raw IDs/features/edges are used; node labels are ignored and official node-classification masks are not downloaded. Historical citation tests and new reserved confirmation remain unscored. Actor was selected for independent noncitation provenance and sparse manageable size, not observed model performance.

This is a custom random missing-link task, not an official Actor link benchmark or temporal forecast. Full node attributes are transductively visible. Sealed edges are excluded from message passing. The provider uses all known new-source positives only to filter evaluation negatives; training sampling and features see inner train only.

## Evaluation and fixed methods

For the same2665 discovery positives, choose one endpoint by fixed random seed as query anchor. Uniform20 uses distinct random allowed destinations. Custom hard20 ranks allowed nodes by mean average-tie percentile of train-only resource allocation A D^-1 A and raw-feature cosine; final exact ties use node ID. No learned model score or label-based selection. All methods use exactly the same candidates, including both populations. This is not official HeaRT replication or a new negative-sampling method. Unknown real links may remain among presumed negatives.

Five fixed methods, seeds0/1/2,100epochs: frozen NCNC(M0), NCNC+COS33, NCNC+COUNT203, NCNC+COUNT203+COS33, official-source LPFormer. Host uses the prior Cora NCNC recipe without tuning. LPFormer transfers the prior Cora HeaRT recipe with PPR epsilon preregistered1e-5 for resource bounds. Same100epochs is not equal FLOPs or wall time, and neither recipe is Actor-tuned. Retain the documented LPFormer global-inner-train PPR rather than falsely claiming per-target PPR masking.

All methods use the same100epoch uniform training-negative schedules, one per positive, excluding self and inner-train known edges only. Hard evaluation negatives are never used for training. COUNT is the already tested classical graph-derived T/S surrogate, not a new architecture. Count statistics use exact m=2A+A² and physically masked target adjustments, verified against literal raw-star enumeration; no Cartesian token materialization. Norms fit actual train occurrences only.

## Checkpoint and decision lock

Evaluate uniform and hard every5epochs with RNG snapshots restored. Primary: hard MRR at fixed100. Secondary: uniform100 and fixed20, CE/Hits10/Hits20/AUC. All five methods may also retain their hard-development-best checkpoint, explicitly exploratory and reported separately. No candidate selection from sealed data.

External positive screen requires COUNT_COS to exceed M0, COS-only and COUNT-only by mean hard-MRR>=.003 with at least2/3 paired optimizer wins per contrast, and nonnegative mean uniform differences. This is a practical screening rule on one graph, not inferential proof or novelty. A positive outcome only retains a simple useful reference; it does not establish three innovations. A failed gate ends this frozen external screen without changed features, loss, hyperparameters or replacement dataset.

## Execution

Data preparation30minute gate, host cache<2GiB, LP PPR<2GB, LP directory<5GB, global free disk>=5GiB. CPU preprocessing8threads per job; up to4 GPU training processes under memory reservations/live checks. CUDA OOM retries once with exclusive GPU and unchanged settings. Preserve all logs and failed attempts.15training jobs, plus two CPU preparations. No automatic confirmation, follow-on candidate search or manuscript edit. Background controller produces a final report; foreground exits after actual sustained multi-epoch progress and resource verification.

## Primary sources

- Actor definition/source: https://pytorch-geometric.readthedocs.io/en/latest/_modules/torch_geometric/datasets/actor.html
- Geom-GCN raw data: https://github.com/graphdml-uiuc-jlu/geom-gcn/tree/master/new_data/film
- Evaluation motivation only (not exact protocol): https://arxiv.org/abs/2306.10453

See DATA_PROTOCOL.md, common_inputs/MANIFEST.json, and SOURCE_FREEZE.json for exact provider and execution provenance.
