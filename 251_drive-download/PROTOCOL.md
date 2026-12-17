# L3 role-conditioned background contrast: frozen 200-epoch validation protocol

Status: predeclared before training. Workspace DCDLP-main. Date 2026-10-20.

## Question and interpretation

Does separating common-neighbor and exclusive-neighbor semantic evidence add useful information beyond the retained original L3 and an identically sized duplicate head? Increasing model complexity alone is insufficient. This is one candidate, not a search over role definitions or training budgets.

Original L3, R-HSPE and the retained fusion definitions remain unchanged in their original source files. New experiments train copies jointly; frozen definition does not mean frozen pretrained weights. Historical results are read-only.

## Exact features

Use unit-normalized raw attributes and the training-visible graph. For every candidate remove the candidate edge before constructing neighborhoods. C=Nu intersect Nv, U=Nu minus C, V=Nv minus C. Empty-set means are zero. Here m denotes an arithmetic mean, explicitly different from the original L3 normalized sum.

rawC = (xu+xv)^T mean(C)/2 when C nonempty, otherwise zero.

tC = rawC - [xu^T mean(Nu)+xv^T mean(Nv)]/2 when C nonempty, otherwise zero.

rawE = [xu^T mean(V)+xv^T mean(U)]/2.

tE = rawE - [xu^T mean(U)+xv^T mean(V)]/2.

ROLE uses [tC,tE]. RAW_ROLE uses [rawC,rawE]. Both are exactly endpoint symmetric. ROLE_SHUFFLE randomly reallocates the same neighbor union to sham C/U/V groups while preserving all three group sizes, and recomputes its own backgrounds. This is a fixed candidate-keyed label-free control, not a rewired host graph. The host and old L3 always use the real training graph. Actual change rates and common-neighbor coverage will be reported; an ineffective shuffle cannot establish the mechanism.

## Matrix and capacity

Cora, PubMed, CiteSeer; paired seeds 0/1/2; fixed final checkpoint 200 epochs, with 100 as a separately reported intermediate checkpoint. No new split, no test access. Arms:

- NO_SOC: retained system including original L3, no extra branch.
- CAPACITY: same system + duplicate original [cosine,L3] head.
- ROLE: same system + corrected role features.
- RAW_ROLE: same system + uncorrected role features.
- ROLE_SHUFFLE: same system + sham corrected features.

CAPACITY and three role arms have identical extra 2->8->1 ReLU heads (33 parameters), same zero-output initialization and optimizer groups/rates. No tuning. Baselines restore full model/Adam/Python/NumPy/CPU-CUDA RNG at epoch100 and continue to200; new role arms train from initialization to200. 45 total trajectories: 18 exact continuations and 27 new trajectories. Baseline smoke checks exercise epoch101; new-arm smoke checks exercise epoch1. Original checkpoint/result dependencies are retained.

The first100 negative sequences are checked against their original hashes. Epoch101-200 continue the same private RNG schedule and fixed training candidate pool; this is not fresh unrestricted resampling. All arms receive identical candidates per dataset/seed/epoch. Features and normalization use no validation labels; normalization is weighted by training occurrence frequency only.

## Reporting and stopping

Report all seeds and MRR, Hits@10/20, CE, AUC, AP; primary fixed200 validation MRR. Preserve secondary metric or dataset-specific gains with their scope rather than requiring universal wins. Report paired changes versus every control, number of seed wins, original100 vs200 progress, losses, last-batch gradient norms, negative hashes, fixed checkpoint scores, low-degree diagnostics and branch probes. Tail stability uses epochs150/160/170/180/190/200: one average and variation per seed, not six independent replicates.

Performance lead: at least one prespecified metric/dataset has positive mean change (negative for CE) and >=2/3 paired wins versus both NO_SOC and CAPACITY. Role mechanism remains unresolved unless corrected ROLE also beats RAW_ROLE and an effective ROLE_SHUFFLE on the corresponding evidence. Three seeds and reused validation cannot prove generalization or novelty. Fixed200 is primary; best-validation numbers are secondary, never substituted silently.

Stop on nonfinite loss/features, exactness/masking/swap failure, unmatched parameters or resource failure. No automatic variant, new split, test evaluation, figures or manuscript updates after this queue. Preserve negative results.

## Prior-art and historical boundaries

Common/exclusive partitions are established in NCN-diff and LPFormer. Semantic common-neighbor features also appear in Link Prediction Without Learning. Thus the proposed question concerns the practical incremental value of role-conditioned semantic background contrasts, not priority over the partition or dot products.

- https://github.com/GraphPKU/NeuralCommonNeighbor
- https://arxiv.org/abs/2310.11009
- https://github.com/simondelarue/link-prediction-without-learning

Historical V21/V22 encode hyperedge-source focal contributions, while this experiment partitions candidate graph neighbors and uses raw unit attributes. Prior failures remain valid and are not renamed as successes. WITNESS PubMed negative MRR and one-query Hits@10 signal are retained; this new candidate is not a rescue tuning sweep of WITNESS.

## Resources and provenance

Tesla V100 16GB, mei_env, at most five workers with VRAM admission, 20-thread feature preparation on the40CPU host, 3 BLAS threads per worker. Keep2GiB disk reserve. Only hash-verified duplicate old BUDDY checkpoint files were removed after confirming complete local copies; no dataset deleted. Source lock and workspace verification record local Git commit and remote source hashes; remote runtime has no .git. Detached controller writes status, logs, checkpoints, paired summaries automatically. Foreground stops after stable training is verified.
