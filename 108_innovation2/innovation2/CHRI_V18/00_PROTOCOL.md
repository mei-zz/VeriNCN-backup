# V18 CHRI — preregistered conditional-information validation

Workspace: DCDLP-main. Server checkout: the existing, source-audited `/home/ubuntu/lchr_v2`.
Innovation 1: FINAL_FROZEN; 75 parameters; CONTEXT_DRIVEN; size causal claim NOT_SUPPORTED.
Execution mode: falsification first, stage gated, test sealed. No architecture search or rescue.

## Frozen competing information

The existing seed-paired NCNC V17.4 C0 fixed-final-10 checkpoint is loaded and **all its parameters are frozen**. No NCNC learning rate, architecture, neighborhood rule, or checkpoint is retuned. A0 is that frozen predictor's validation score, reported as a reference anchor; it is not presented as a newly trained five-epoch NCNC baseline.

B is its logit plus the complete 256-dimensional input to the root `predictor.lin` decoder. Recursive completion calls are unchanged; a forward pre-hook retains the final root representation. The official NCNC source is unchanged. Its candidate-conditioned common-neighbor and completion representation supplies C: **C absorbed by B_NCNC**. A separate reliable LPFormer adapter was not identified in this project.

Every active training-visible raw star is a hyperedge. Fixed seed-18018 Gaussian projection maps node attributes to 16 dimensions. Projection normalization uses training-incident nodes only. Each hyperedge descriptor contains mean and max projected member attributes and log1p(size): 33 dimensions. The SAME learned shared MLP(33,32,16)+ReLU is used for both endpoints. P_u/P_v are independent mean/max pools of their incident sets, 32 dimensions each. No relation interaction is used to form P.

Z has 321 dimensions: [NCNC logit, NCNC structural representation, P_u, P_v]. B normalization is fitted on the seed's epoch-1 training candidate population only.

## Target removal and leakage

The training target (u,v) is removed before incident membership and hyperedge descriptors are passed to the latent encoder. In a raw-star graph this removes center-v from Eu, center-u from Ev, removes v from star-u and u from star-v, and drops a resulting singleton star. Cached unmasked descriptors are replaced by the exact masked descriptor **before** the shared encoder; stale unmasked latents are never reused. An independent reconstruction oracle validates the descriptor/membership transformation, including degree-one nodes.

Other shared stars supported entirely by training edges remain valid context. Eu∩Ev may contain such centers; the removed target's star-memberships do not remain. Validation/test positives do not enter the training graph. The frozen NCNC training representation uses its canonical minibatch-target masking; the hypergraph view removes the individual queried target. This distinction is recorded, and neither representation sees its queried training target.

Test arrays are never loaded during Phase A/B, matching, or diagnostics. Historical frozen metadata can be read to confirm Innovation 1; V18 test score computation requires an explicit persisted unseal artifact after all mandatory gates.

## Frozen generic relation operator

For all e∈Eu,f∈Ev, M_ef = MLP(48,32,16)([z_e+z_f, abs(z_e-z_f), z_e*z_f]). R_CAT is mean/max pooling of M_ef, 32 dimensions. B/C/R-HSPE never enter this operator. All cross-set pairs are used; record chunks limit memory without truncating pairs. This standard generic operator probes a phenomenon and is not itself claimed as novel.

A1: Z. A2: Z+true R. A3: Z+matched training-donor R. A4: Z+null relation branch with the same parameters as A2. A1/A2/A3/A4 use the same MLP(353,64,32,1) downstream decoder; A1's extra 32 input slots are zero. Decoder correction is initialized at zero. A4 feeds zero compatibility inputs through the same trainable relation MLP; this supplies a learned constant branch. A2 versus A1 adds only the relation encoder's trainable capacity; A4 directly controls that capacity.

## Matching, training and metrics

Matching is fitted without labels on epoch-1 training candidates, using the seed-shared initial P encoder, then frozen. Standardized NCNC structural features are projected by train-only PCA8; standardized P_u/P_v by PCA4; standardized NCNC logit is retained. Block dimensions are scaled by sqrt(8) and 2. kNN searches 40 neighbors and retains 32 after excluding every identical canonical candidate key. Each training/validation candidate draws one donor uniformly from those local training neighbors. Validation/test candidates are queries only, never donors or normalization/PCA fitting samples.

This is an approximate conditional shuffle. Per-seed projected/full-Z distances, learned-R mean/std/quantile shifts, and changed-candidate fractions are reported. Exact preservation of conditional marginals is not claimed. The formal permutation diagnostic refits the SAME matching rule on the final q1 training Z, retaining train-only donors.

Each seed receives the same official PyG train-only negative sequence and the same preregistered CUDA permutation for all arms. As in the official adapter, the floor iterator drops a final incomplete optimizer batch. Frozen NCNC representations are cached in float32 for each masked batch. The auxiliary predictors use the canonical dataset predictor learning rate (Cora .0024, PubMed .002, Citeseer .0078), Adam, weight_decay=0, and the official balanced sum of positive/negative log-sigmoid losses. Microbatches accumulate the exact same optimizer minibatch loss before one optimizer step. No dropout or extra stochastic augmentation is added to the auxiliary branch. Checkpoints are fixed-final, never selected by validation peaks.

Primary metric: ordinary binary CE over the original 1-positive/20-negative heldout candidate population. Balanced CE is also reported. Delta_CE=CE(control)-CE(true); positive is improvement. Secondary: frozen evaluator MRR, Hits@10, Hits@20, ROC-AUC. Finite-model Delta_CE is operational predictive evidence, not exact conditional mutual information.

## Stage gates

Phase A: Cora and PubMed, seeds 0,1,2, five auxiliary-training epochs. Both datasets must have mean Delta_CE(true−Z)>0, at least 2/3 CE wins, mean Delta_MRR>0, mean CE advantage over shuffle, and mean CE advantage over null. Any failure stops the direction; a one-dataset pass is logged as CHRI_TRANSFER_WEAK. No rescue.

Phase B: same arms and definitions, seeds 0…4, ten auxiliary-training epochs. Cora requires mean and median Delta_CE>0 and ≥4/5 wins; PubMed requires mean and median>0 and ≥3/5 wins. Both require positive mean Delta_MRR and mean CE advantage over shuffle and null. Failure stops without test.

Diagnostics after Phase B: 500 matched conditional permutations per seed/dataset, observed Delta_CE, null mean/std and empirical p-value (support evidence only). Heuristic-matched diagnostic uses target-masked log degree, incident counts, incident overlap, size mean/std, CN/AA/RA and length-3 support. Training-only normalization is used. For each validation query, take the closest of its original 20 negatives, retain the 25% of queries with smallest distances, and report paired CE and MRR using one negative/query plus imbalance diagnostics. The main split is unchanged. If both mean CE and MRR effects are ≤1e-4 in either dataset, mark CHRI_HEURISTIC_CONFOUND and stop.

## Module and orthogonality after phenomenon confirmation only

The Phase-B A2 shared hyperedge encoder and relation encoder weights are frozen for the module audit. Each M arm uses these SAME weights; the raw R operator is not strengthened. M0: Z; M1: raw R correction; M2: residualized R; M3: residualization+conditional-null penalty; M4: matched shuffled R. All run five paired seeds/ten epochs from matched decoder initialization. The standard Z head is 321→64→32→1; the relation correction head is 32→32→1. The nuisance predictor is 321→32→32. M1/M2/M3/M4 have the same nuisance and correction parameter inventory; M1/M4's nuisance loss has no path into their prediction, so these extra nuisance parameters do not increase predictive capacity. Frozen feature encoders receive no nuisance gradients.

m(Z) fits stopgrad(R) with mean-square loss. Residual R_delta=R-stopgrad(m(Z)). M3 adds mean-square conditional-null correction with lambda_nuis=lambda_null=1. No validation sweep or loss-scale retuning. CRIB is selected only if M3 exceeds M1 in mean CE and MRR on BOTH datasets; otherwise select raw R only as a phenomenon probe.

O0 reuses M0. O2 reuses the selected M1/M3. O1/O3 use the SAME selected frozen encoders and pretrained, frozen 75-parameter R-HSPE residual from the existing V17.4 C1 checkpoint; no R-HSPE weight, feature rule, or parameter definition is updated. Their Z/correction heads run matched five-seed ten-epoch training. O3 must exceed O1 in mean CE and MRR on both datasets. Failure gives CHRI_SUPPORTED_BUT_NOT_COMPLEMENTARY_TO_I1, no test.

Citeseer is considered only after these dual-dataset final validation gates. Its initial transfer audit uses identical A1…A4, three seeds and ten epochs, ≥2/3 CE wins plus positive mean/median CE, mean MRR, true-vs-shuffle CE and true-vs-null CE. If it passes, the frozen-design module and orthogonality audit runs for the same three seeds/ten epochs. Citeseer test is allowed only if the globally selected method also passes the local CE/MRR and complementarity gates; a CRIB selection is never changed because of Citeseer.

## Test unseal and stopping

After CHRI_PHENOMENON_CONFIRMED and I2_COMPLEMENT_TO_I1=YES, freeze the exact configuration, source hashes and final-10 checkpoints before loading test arrays. Cora/PubMed test arms: T0 Z, T1 Z+frozen R-HSPE, T2 selected I2, T3 I1+I2, T4 shuffled R. Five paired seeds; no further training. Require positive mean CE and MRR for T2−T0, T3−T1 and T2−T4 in both datasets for final confirmation. Citeseer is reported separately and cannot invalidate or rescue the primary two-dataset claim. If raw relation alone succeeds, final status includes MODULE_INNOVATION_NOT_ESTABLISHED.

All skipped artifacts explicitly say NOT_RUN with the gating reason. Execution errors stop the supervisor and its own child processes. Completed reports are copied to result/innovation2/CHRI_V18. No Innovation 3 is started. The interactive session ends after real training and detached supervision are verified; it does not monitor the full experiment.
