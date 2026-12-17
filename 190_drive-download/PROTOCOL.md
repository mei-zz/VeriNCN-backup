# L3 observation-loss reliability diagnostic — fixed protocol

Date2026-10-22. User authorized the research direction and experiments. This first phase is frozen-checkpoint inference, not new training. No claim that robustness or a new algorithm has already been established.

## Scientific question and target

Can the frozen semantic response family preserve useful link discrimination when the available training-neighborhood structure is incomplete, beyond a strong ordinary semantic-context control?

User's requested1% improvement is recorded as **>=0.01 absolute improvement** on a0–1 metric (one percentage point), with relative differences also reportable. It is an objective, not a promised outcome. Do not scan metrics or severity ranges until one exceeds it.

Primary: trapezoidal AP integral over missing fractions0,.1,.2,.3 divided by.3, averaged over three perturbation seeds within each model seed. Secondary: empirical ROC recall atFPR<=.01 at30% deletion, likewise average perturbations before pairing model seeds. Targets evaluated against fixed same-capacity ordinary REMAINDER_COS; also report strong M0 and NCNC differences. If only secondary meets target, label it secondary, not primary success. No universal dataset/metric/significance gate added.

## Fixed populations and checkpoints

Cora/PubMed, canonical existing validation candidates (one positive plus20 negatives), unchanged node attributes and labels. Six fixed model versions NCNC, M0, RESP_SET, COALITION, MEMBER_K, REMAINDER_COS; model seeds0,1,2; each exact final100-epoch checkpoint, no best-epoch selection. Clean scores have already been saved in stages28/45/46/48. No model can inherit another variant's scores.

Graph masks:0% once;10/20/30% each under perturbation seeds0,1,2. Seed20261093+dataset_index*1009+perturb_seed determines a permutation of unique canonical train edges. Remove the first floor(rate*E) edges, preserving both directions together. Masks nested over severity and identical across all models and model seeds. Ten unique views per dataset. Total36 model-seed jobs,360 distinct view evaluations. Gate replay/check evaluations are duplicate correctness checks, not new independent observations.

This is **inference-time observation loss after training on the original observed train graph**. Original training weights and aggregate normalizers are retained. It is not a model trained from scratch on an unknown incomplete graph, natural out-of-distribution evidence, label corruption, or proof of missing-edge repair.

## Fair feature rebuilding

Each graph view rebuilds GCN/NCNC adjacency and embeddings, frozen R-HSPE rank tokens/support, projected GRAPH, exact P3/P4 and PBD, legacy6-field context, rich23-field router conditions, L3 events and roles/J/K/cosine. Original validation candidates absent from every train subset. No use of removed-edge identities as features, no access to test.

Freeze original training rank ECDF and all original per-model-seed normalization. R-HSPE default builder would silently refit ECDF; use its feature_piece with original clean active-star ECDF explicitly. Never use original full graph's local caches for a deleted view. Only validation unique candidates need rebuilding. Original train caches are read by the clean architecture factory but never re-used as validation features or refitted for missing views.

PureGCN and NCNC do not cache across graph calls; use a new SparseTensor and recompute GCN embedding for every view. Strict checkpoint loading, matching input hashes and no parameter changes are mandatory.

## Correctness gates

Zero-deletion rebuilt tokens/GRAPH/PBD/router/events/J/K/cosine must match original arrays within2e−6. Original checkpoint scoring and rebuilt zero-deletion scoring must match saved per-candidate logits within2e−5, all six versions and both datasets seed0. Check every subsequent model seed too. This tolerance covers float32 replay only; it cannot be loosened to hide structural/cache errors.

Thirty-percent view must decode finite arrays of original cardinality, with exact candidate order. Checkpoint state tensor hash unchanged after all views. Original target masking remains; heldout candidates never enter view graph. Metric toy tests cover ties, fixed-threshold transfer, shape refusal and ROC conventions.

## Metrics and interpretation

Report all historical CE/MRR/Hits10/Hits20/AUC/AP plus Hits1, meanrank, trapezoidal PRarea, P@K(K=positive count with expected tie handling), ROC recall at1%/5%FPR, ROC meanTPR over[0,.01], PR-envelope recall atprecision>=.90, Brier/ECE15, prediction/rank flips.

Separately fit each checkpoint's clean-negative empirical1%FPR threshold once, using score>threshold conservatively, then apply it unchanged to all missing views. Report resulting FPR, recall and balanced accuracy. ROC/PR envelopes can use each view's labels only for descriptive scoring; they are not deployed-threshold guarantees. Brier/ECE describe sampled1:20 prevalence, not real-world probabilities. Do not claim reliability merely by rejecting most candidates or predicting a constant.

Fixed cohorts use original clean min endpoint degree<4 and complement. Report actual new isolated-node fractions and empty-event coverage. A lower clean model dropping less does not by itself establish robustness; show absolute missing-view performance, curve area and clean differences together.

Pair by3 model seeds. The3 perturbation seeds are repeated measurements inside a fitted model, not nine independent training replicates. All results, negative contrasts and severity points retained. No per-dataset/seed best-version mosaic.

## Runtime and bounded continuation

Server10.16.126.245, project/home/ubuntu/DCDLP-main, mei_env. Shared valid-only feature views, up to2 CPU builders (6 fork workers/8 numba threads each), up to3 GPU workers with startup memory admission. Root disk reserve5GiB before launch,3GiB while running. A first evaluation OOM preserves the attempt and retries at one GPU worker, unchanged model/candidates; other failures surfaced. No source/history overwrite. Restored six NCNC100 checkpoints from verified local archives only because prior authorized cleanup removed duplicate server weights.

Stop foreground after zero-view correctness gates and actual shared-cache/GPU queue progress are verified, per user preference. Completion summary automatically computes primary/secondary paired differences and1pp target status; no automatic unreviewed training or metric-driven rescue.

If diagnosis reveals a scientifically useful gap, the single next training hypothesis is role-conditioned response-distribution encoding across a few visible contexts. Compare identical-view-budget generic augmentation/consistency and ordinary geometry plus response correspondence controls. That new architecture and training settings are not yet frozen here and must not be implied to have run. Do not equate generic graph augmentation with a new L3 mechanism; CORE/RGIB/PREM-SEAL are nearest prior art described in DESIGN_AND_NOVELTY_REVIEW.md.

No historical test access, no fresh split, no manuscript edits or figures.
