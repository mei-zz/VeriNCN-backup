# Innovation 3 Focused Ideation: Decoder and Missingness Mechanisms

Date: 2026-10-12  
Workspace: `DCDLP-main`  
Status: **proposal review only; no training or Stage 0 was run**  
Boundary: No historical test arrays, labels, predictions, checkpoints, or per-example test outputs were accessed. No historical files, frozen method, or result was edited.

## Executive decision

I do not recommend an immediate full experiment. Two decoder mechanisms are sufficiently specific for a **small, label-blind Stage 0 feasibility audit**, with the expert-interaction decoder ranked first because it targets a real limitation in M3's explicit fusion operator. Neither is a novelty claim: both have close prior art and must first survive an absorption/identifiability audit. A third direction, negative-label missingness correction, is scientifically important but is already a mature positive-unlabeled (PU) link-prediction family; only a label-free data-provenance audit is justified, not an I3 novelty experiment.

The previous blanket exclusion of decoder changes was too broad. The relevant question is whether a decoder adds a specific interaction that the frozen NCNC+DSR function does not already express on the available inputs, and whether that interaction is identifiable beyond the current controls.

## Frozen M3: what is already represented?

The frozen host is official NCNC, trained with the target-positive batch removed from message passing, plus the frozen R-HSPE, GRAPH, and PBD scalar residual experts and the DSR router. M3 has these relevant paths:

1. NCNC constructs candidate representations from endpoint embedding products (`h_u ⊙ h_v`) and common-neighbor embedding sums, passes their concatenation through a nonlinear predictor, and adds its NCNC common-neighbor completion path. The embeddings already arise from message passing over node attributes and graph structure. Thus attribute/topology interactions are already available inside a learned nonlinear predictor; “add a feature–structure product” alone is not a distinct mechanism.
2. DSR computes `s_M3 = s_NCNC + Σ_k α_k(c_uv) r_k(u,v)`, where `k ∈ {R,G,P}`, `α=softmax(router(c_uv))`, and `c_uv` contains R token/support counts, GRAPH P3/P4, and endpoint degree summaries. This is a candidate-dependent but **linear mixture of expert scalar scores**. It does not explicitly multiply the expert outputs together.
3. The original DCDLP source already contains a bilinear interaction between its degree and CN latent branches. A proposed interaction therefore must be explicit about the new object: expert-output synergy among frozen M3’s R/G/P residuals, not “the first interaction” in this codebase.

Sources: `HYPERGRAPH_RESEARCH/DSR_V32/scripts/run32.py`, `HYPERGRAPH_RESEARCH/PAPER_SPRINT_01/scripts/sprint01.py`, `HYPERGRAPH_RESEARCH/R_HSPE_STRONG_BACKBONE_V17_4/scripts/strong174.py`, `src/dcdlp/models/dcdlp.py`, and `src/dcdlp/models/branches.py`. The official NCN/NCNC design is described in the [ICLR 2024 paper](https://proceedings.iclr.cc/paper_files/paper/2024/file/3efb4bdc6bfe13e1ff95b4407c37961d-Paper-Conference.pdf).

## Candidate 1 — Second-order interaction decoder over M3 expert scores

**Question.** Does the *joint* evidence in two frozen structural experts carry link signal that the current context-conditioned convex sum cannot express or learn reliably?

For each candidate let `r=(r_R,r_G,r_P)` be the three current expert logits, standardized using means/scales estimated from train occurrences only. Define `z_k=tanh((r_k-μ_k)/σ_k)` and add the symmetric pairwise interaction correction

\[
q_{uv}=\beta_{RG}z_Rz_G+\beta_{RP}z_Rz_P+\beta_{GP}z_Gz_P,
\qquad s_{uv}=s^{M3}_{uv}+q_{uv}.
\]

For a controlled decoder family, compare this with same-budget diagonal recalibration `q_diag=Σ_k δ_k(z_k²−E_train[z_k²])` and affine recalibration `q_aff=Σ_k a_k z_k`. Each correction has exactly three coefficients; standardize and center on training occurrences only. Keep R-HSPE, GRAPH, PBD, NCNC, and router definitions frozen; only the stated decoder coefficients are trained in a later authorized phase.

**Operator difference from M3.** M3 can only add `Σα_k(c)r_k`: each expert contributes linearly for a candidate. The candidate adds explicit pairwise products between *expert outputs*. It is not a new graph statistic. The alleged increment is restricted to non-additive agreement/disagreement between already computed experts.

**Same-source identifiability and coverage.** Structural availability is 100% by construction whenever M3 evaluates a candidate, because all three expert slots return a scalar. Actual independent variation is **unknown**: R/G/P outputs may be correlated, collapsed, or predictable from DSR's context and current fused score. No report inspected here provides the required train-only per-candidate score covariance audit. Coverage alone does not establish signal.

**Strongest cheap falsifier; label-blind Stage 0.** Run frozen M3 inference only on predeclared train-derived discovery candidates; do not read labels. (i) Fit cross-fitted, label-free surrogates from existing router inputs and the current weighted residual to each product `z_i z_j`. (ii) Residualize each product on those inputs and current score. Stop if every residual product has less than 10% of its original variance, or if fewer than 25% of candidates lie in buckets with nontrivial residual variance. (iii) Shuffle one expert's candidate correspondence inside exact degree/context/M3-score strata; require that each relevant control change the interaction correction for at least 25% of eligible pairs while preserving its marginal distribution. (iv) Verify on a tiny synthetic score table that an AND-type target (`y = 1[z_R>0 and z_G>0]`) separates the cross-product decoder from affine and diagonal controls. This synthetic check establishes implementation expressivity only, not empirical benefit. The 10%/25% cutoffs are proposed feasibility thresholds, not measured facts or evidence of gain; freeze them before looking at the precheck output.

**If Stage 0 passes, preregistered model controls.** Compare frozen M3; M3+cross-products; M3+same-parameter diagonal terms; M3+affine recalibration; M3+cross-products with candidate-correspondence-shuffled expert scores; and M3+duplicate expert scores. Keep splits, optimizer budget, seeds, and negative groups paired. Use fresh train-derived discovery/confirmation splits only. Primary MRR; secondary CE/Hits@10/AUC. Promotion requires cross-products to beat affine, diagonal, shuffled-correspondence, and duplicate controls on confirmation—not just frozen M3.

**Coverage/runtime.** Coverage is structurally 100%; scoring cost is three products and additions per pair (`O(1)` beyond existing experts). The label-blind inference/surrogate audit is linear in the number of candidate rows and negligible relative to training. Runtime is not the limiting factor; identifiability is.

**Nearest prior art / risk.** Pairwise products are standard second-order interaction models (factorization machines; [Rendle, ICDM 2010](https://doi.org/10.1109/ICDM.2010.127)); the original DCDLP already has a degree×CN latent bilinear interaction; and frozen M3 itself is an MoE-style mixture. A 2026 decoder-comparison study finds encoder-dependent effects from symmetric off-diagonal bilinear capacity in typed knowledge graphs, supporting decoder capacity as a testable factor but not this exact homogeneous-graph claim ([Feng, 2026](https://link.springer.com/article/10.1007/s10791-026-10545-8)). Risk: high overlap with ordinary polynomial/FM decoders and prior branch-interaction work. **Stage 0: YES, narrowly worthwhile**, because it is cheap, label-blind, and resolves whether the interaction is already a function of M3's router context/current score. It is not a green light to train.

## Candidate 2 — Explicit feature–structure cross-stream decoder

**Question.** Does a dedicated cross-modal pair term help when node attributes and graph-only role evidence conflict, beyond NCNC's existing message-passed attributes and common-neighbor predictor?

In a later fresh split, build an attribute-only endpoint vector `a_i=f_A(x_i)` and a structure-only vector `g_i=f_S(A_masked, i)` (the latter must not consume `x`; no target edge may enter). Add the undirected symmetric bilinear cross-term

\[
q^{AS}_{uv}=\tfrac12\big(a_u^\top Wg_v+a_v^\top Wg_u\big),
\qquad s_{uv}=s^{M3}_{uv}+q^{AS}_{uv}.
\]

Use a low-rank `W=UVᵀ` with fixed rank before any confirmatory labels are exposed. This specifically tests cross-stream compatibility; it is not a generic “feature plus graph” concatenation or router.

**Operator difference from M3.** This enforces separately identifiable attribute and topology channels and makes their cross-pair product explicit. But it does **not** add new information: M3's NCNC GNN already propagates `X` over `A`, and the predictor's MLP jointly consumes endpoint products and common-neighbor embeddings. With adequate hidden width/channel mixing, NCNC can express many such interactions. Therefore the hypothesis is an optimization/inductive-bias claim, not a strict expressivity or information claim.

**Same-source identifiability and coverage.** Endpoint attributes are present for essentially every graph node in the current benchmark; graph structure is available for every endpoint, including isolates. So input coverage is near 100%, but structure-only embeddings may be degenerate for isolates/symmetric nodes, and the cross-score can be predictable from NCNC's existing mixed representation. No label-free residual-variation or rank audit is recorded; empirical identifiability is unestablished.

**Strongest cheap falsifier; label-blind Stage 0.** On new train-derived discovery candidates, build the two streams with target-edge masking. Without labels, measure nonzero and nonconstant cross-term coverage, then regress its values (cross-fitted by candidate folds) on M3's already available endpoint-product/common-neighbor summary, frozen M3 score, and the fixed DSR context. Stop if the cross-term is numerically degenerate or has less than 10% residual variance after this projection. Also require an endpoint-swap check and exact target-mask test on toy graphs. Passing still says only “not trivially reconstructed,” not “predictive.”

**Required later controls.** Frozen M3; same-capacity feature-only and structure-only residuals; symmetric cross-term; shuffled `a`↔`g` correspondence within degree/M3-score buckets; same-capacity ordinary concatenation/MLP decoder; and a frozen NCNC output recalibration. Use a train-derived inner validation and fresh confirmation split; no historical final test. Require the true correspondence to beat the shuffled and additive controls.

**Coverage/runtime.** Nominal pair coverage near 100% subject to nondegenerate graph-only states. For rank `r`, candidate scoring is `O(r)` after linear endpoint encoders; preprocessing is `O(|E|d)` for graph stream and `O(|V|d)` for feature stream. Training would be materially more expensive than Candidate 1 and would introduce two extra encoders.

**Nearest prior art / risk.** NCN/NCNC already fuse learned node features and pair structure. Structure–feature decoupling and dynamic fusion is explicit in SFDDGNN ([2025](https://doi.org/10.1016/j.knosys.2025.113883)); recent HSAGNN uses structural/attribute channels and a bilinear interaction module ([2026 publisher page](https://www.sciencedirect.com/science/article/pii/S0378437126008174)). These are close mechanism matches. **Stage 0: NO for I3 promotion; optional only as a short absorption audit** if the authors specifically need to establish whether M3's mixed representation reconstructs the cross-term. The prior-art overlap and M3's existing joint nonlinear predictor make a training sprint unjustified absent a strong label-free residual-variation result.

## Candidate 3 — Negative-label missingness and exposure audit (not a new structural innovation)

**Question.** Are sampled training “negatives” actually unlabeled pairs with non-negligible probability of being genuine links, or is the training objective estimating the wrong candidate distribution?

If an independently justified edge-observation propensity `e_uv=P(edge observed | edge exists, covariates)` is available, a PU risk can treat observed positives as positive and unobserved pairs as unlabeled. One canonical non-negative PU form is

\[
R_{nnPU}=\pi\,\mathbb E_{P}[\ell(s,1)]
 +\max\!\left(0,\mathbb E_{U}[w_{uv}\ell(s,0)]-\pi\,\mathbb E_{P}[w_{uv}\ell(s,0)]\right),
\]

where `π` is the target edge prior and `w_uv` corrects the known candidate/exposure sampling distribution. Neither `π` nor `e_uv` may be estimated from sealed validation/test labels. Without auditable exposure information, an estimated “false-negative probability” is only a heuristic pseudo-label.

**Difference from current training.** Current controlled runs use binary cross-entropy on observed training positives and sampled nonedges. The PAPER-SPRINT-01 protocol documents the official PyG negative sampler over the training adjacency and `heldout_label_filter=False`; therefore a split-held-out positive could in principle be sampled as a training negative. This is a protocol-level risk, not a collision rate established here: I did not inspect any held-out labels or arrays. Separately, the V35A report audited 56 known-positive collisions among 294,608 sampled negatives (0.019008%) under its documented known-positive universe. That rate does not identify latent unobserved positives. PU is a label/noise-model change, not a decoder or structural operator.

**Same-source identifiability / coverage.** Every sampled training negative is available for a provenance audit; the latent-positive rate is not identifiable from the current graph alone without assumptions or exposure logs. Thus empirical coverage of an “uncertain negative” subset is unknown, and high-scoring candidates cannot be assumed false negatives. Candidate selection on existing validation/test labels is prohibited.

**Strongest cheap falsifier; label-blind Stage 0.** First inspect sampler code/configuration and data provenance only: record the proposal distribution, rejection set, edge-observation process, and any known exposure logs. Stop if no defensible propensity or independent observation mechanism exists. A no-label code audit can establish sampler semantics, not latent false-negative prevalence. A later train-only pseudo-masking audit may hide a fixed subset of observed training edges and measure whether the risk recovers them versus BCE, but that is a robustness simulation—not evidence about true unknown positives.

**Required controls if the research question is reopened.** BCE under identical negative schedules; propensity-weighted BCE where propensities are known; nnPU with preregistered prior estimation; degree-matched pseudo-negative filtering; and a control with shuffled propensities. Evaluate on newly created train-only artificial missing-edge holdouts and a sealed train-derived confirmation; report sensitivity across declared missingness rates. No test labels or prior test outcomes.

**Coverage/runtime.** Training examples have 100% recorded provenance. Any filtered uncertain-negative subset may have low/unknown coverage; runtime of the risk is `O(1)` per sampled pair, while reliable propensity estimation may dominate cost.

**Nearest prior art / risk.** PULL directly formulates edge-incomplete graph link prediction as PU learning ([AAAI 2025 proceedings PDF](https://ojs.aaai.org/index.php/AAAI/article/download/33966/36121)); PU link prediction predates it ([Shi et al., 2022](https://www.mdpi.com/2227-7390/10/18/3345)). NCNC explicitly studies graph incompleteness and common-neighbor completion ([ICLR 2024 paper](https://proceedings.iclr.cc/paper_files/paper/2024/file/3efb4bdc6bfe13e1ff95b4407c37961d-Paper-Conference.pdf)). **Stage 0: YES only for a no-label provenance/sampler audit; NO for I3 model training** under current evidence. Treat any future work as a robustness/label-model study, not a third structural innovation.

## Candidate comparison and recommendation

| Candidate | New operator beyond M3 | Main absorption/identifiability risk | Coverage basis | Closest prior art | Stage 0? |
|---|---|---|---|---|---|
| Expert-score cross products | Adds `r_i r_j`; M3 currently linearly mixes scalar expert scores | Products may be reconstructible from DSR context and expert outputs; related to DCDLP's degree×CN interaction and standard second-order decoders | All three scores exist for each scored pair; nondegeneracy not audited | Factorization-machine / bilinear interaction; 2026 decoder-capacity study | **Yes**, label-blind variance/absorption audit only |
| Feature–structure cross stream | Separate `a_i` and `g_i`, then symmetric cross-pair bilinear score | NCNC already mixes attributes and graph through GNN + common-neighbor MLP; close prior work | Near-all node endpoints have both input modalities; graph stream can be degenerate | NCNC; SFDDGNN; HSAGNN | **Optional narrow audit**, not training candidate yet |
| PU/exposure-aware objective | Changes negative-label risk, not structure/decoder | Latent positives and observation propensity are unidentifiable from graph alone | Recorded negatives cover all sampled pairs; uncertain true-positive coverage unknown | PULL; PU link prediction; NCNC incompleteness work | **Yes** for sampler/provenance audit only; no I3 training |

### Recommendation

If the user authorizes one Stage 0, start with **Candidate 1's label-blind decoder absorption audit**, because it is a direct test of an explicit gap in the frozen DSR operator, has essentially complete computational coverage, and costs inference plus small CPU regressions only. The gate can reject it without labels or training. Do not call it novel: the decoder family has standard interaction-model prior art, and DCDLP already implements a different bilinear branch interaction.

Candidate 2 is largely represented in principle by NCNC's mixed nonlinear predictor and has close published analogues, so it is lower priority. Candidate 3 addresses a real threat to scientific interpretation, but absent independent exposure metadata it cannot identify latent false negatives and is not an I3 structure claim.

No result in this ideation establishes a gain, supports a novelty claim, changes frozen M1/M2, or authorizes training. The historical final test remains sealed.

## Existing evidence that constrains these directions

- DSR's fresh-split audit reports a PubMed gain over fixed/global fusion but fails its all-control gate; the shuffled-context comparison is unresolved, Cora does not establish a gain, and CiteSeer transfer is adverse. Candidate 1 therefore must beat a correspondence shuffle and a same-budget nonlinear context control, not only M3.
- V35A SCLR remains `EXPLORATORY / UNRESOLVED`; structural hardness did not robustly beat the shuffled-weight control. Its 56/294,608 known-positive collisions audit does not estimate latent false-negative prevalence.
- R-HSPE's raw-star construction is reconstructible from the graph under the stated protocol; it is frozen and supplies no verified independent higher-order source for a new decoder to exploit.
- Earlier search status and exclusions are summarized below; they constrain the structural streams but do not mathematically settle the untested decoder-output interaction in Candidate 1.

## Existing exclusions retained

This proposal does not revive older graph-statistic families: R1-07 neighbor-role transition, R2-01 block-cut, R3-01 non-backtracking, R4-01 matching, R4-03 boundary expansion, R4-07 neighbor alignment, R4-08 spectral bands, E1 path/cohesion/community, V4 CDPT, V5 T2WL-INC, and V6 complement/edge-space/topology-residual. See `AUTONOMOUS_LP_RESEARCH/STATE.json`, `IDEA_LEDGER.md`, `EXPERIMENT_LEDGER.md`, `BLACKLIST.md`, `AUTONOMOUS_MODEL_INNOVATION_V4/CDPT_FINAL_DECISION.md`, `AUTONOMOUS_MODEL_INNOVATION_V5/02_T2WL_COLLISION_AUDIT.md`, and `AUTONOMOUS_MODEL_INNOVATION_V6/HISTORY_BLACKLIST.md`.

