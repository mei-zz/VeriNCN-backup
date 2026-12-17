---
title: "Hyperedge-Pair Encoding, Structural Routing, and Context Contrast for Link Prediction"
author: "Anonymous authors"
date: ""
abstract: |
  Link prediction benefits from both local graph structure and node attributes, but structural evidence and semantic similarity can behave differently across candidate pairs. We present a residual framework that combines three compact modules with Neural Common Neighbor with Completion (NCNC). R-HSPE encodes candidate-specific pairs of incident hyperedges through symmetric rank descriptors and set pooling. Dynamic Structural Routing (DSR) combines hyperedge-pair, projected-neighborhood, and path-dispersion residuals. A neighborhood context-contrast residual compares each endpoint with the other endpoint's neighborhood relative to its own neighborhood affinity. This last module adds 33 parameters to DSR. On existing Cora, PubMed, and CiteSeer splits with ten paired optimizer seeds and a fixed five-epoch final checkpoint, the complete model achieves test MRRs of 0.7353, 0.9014, and 0.8854. Its improvements over DSR are 0.0462, 0.0322, and 0.0525, with positive differences for all ten seeds on each dataset. Matched semantic-head controls support the utility of the contrast beyond endpoint cosine, neighbor-mean similarity, uncentered cross matching, and shuffled correspondence. Isolated validation inference increases by approximately 2.3–5.1% relative to DSR. Performance remains configuration-dependent: a context-only NCNC variant is stronger on CiteSeer, and a 100-epoch LPFormer reference is stronger on Cora and PubMed. These results support a lightweight, explicit integration of structural and relative semantic evidence under the evaluated protocol.
keywords: "link prediction; candidate-specific encoding; hyperedge pairs; structural fusion; semantic context"
---

# 1. Introduction

Link prediction asks whether an unobserved relation is likely to connect two vertices. In attributed graphs, two sources of evidence are available: the observed topology around the endpoints and the attributes of the endpoints and their neighbors. Classical common-neighbor scores quantify shared local structure, while neural encoders combine message passing with pair-level representations [@adamic2003; @zhou2009; @seal2018]. NCNC strengthens this approach by completing common-neighbor representations and provides a useful host for studying small candidate-level additions [@ncnc2024].

Three practical questions motivate this work. First, a scalar overlap count compresses the organization of the incident contexts around a pair. A multiset representation can retain several size-pair interactions while keeping a fixed-width output. Second, the usefulness of different structural summaries can vary by candidate, motivating a compact fusion mechanism over complementary residual branches. Third, endpoint similarity alone does not describe how the endpoints relate to their local semantic environments. Two vertices may have similar attributes yet occupy different neighborhood contexts, or have moderately similar attributes whose cross-context compatibility is unusually strong relative to their own local affinities.

We address these questions through three specific modules. R-HSPE constructs incident-hyperedge pairs around shared supports in a training-derived raw-star hypergraph. A shared token map, mean/max pooling, and count channels produce a candidate-specific residual. DSR combines this branch with projected-neighborhood and path-dispersion branches through a small symmetric candidate-level router. The context-contrast residual uses normalized endpoint attributes and target-deleted neighbor aggregates. It subtracts self-context affinity from cross-context affinity, then learns a correction jointly with endpoint cosine. The host prediction remains in the final score, and zero-initialized residual heads start training from the same host function.

The contribution is a concrete model composition and its controlled evaluation. Hypergraph set encoding, mixtures of predictors, neighborhood aggregation, and bilinear comparisons have established precedents. Our scope is the specified candidate construction, expert interface, and local cross-versus-self contrast. In particular, Link-MoE already studies pair-conditioned mixtures [@linkmoe2024], and feature-heterophily work demonstrates the importance of separating ego and neighborhood information [@heterophily2024]. These connections motivate direct controls rather than a claim to originate those general principles.

Our contributions are:

1. **Candidate-specific hyperedge-pair encoding.** R-HSPE maps an incidence-derived multiset of symmetric size-rank pairs to a small structural residual, with explicit treatment of token multiplicity, shared supports, empty contexts, and target masking.
2. **Compact multi-source structural fusion.** DSR integrates R-HSPE, projected common-neighbor evidence, and path-branch dispersion in a jointly trained residual architecture. Its formulation preserves the host logit and exposes the three source weights for inspection.
3. **Relative neighborhood semantic correction.** A 33-parameter context-contrast head adds cross-versus-self semantic compatibility to the structural model. Ten-seed comparisons against matched cosine, mean-context, uncentered, self-affinity, and shuffled alternatives evaluate this design directly.

The complete model improves over DSR on all three evaluated datasets. The study also identifies limits that affect model choice: R-HSPE and DSR alone decrease CiteSeer MRR relative to NCNC; adding context contrast reverses that loss, while an NCNC-plus-context configuration remains stronger than the complete model there. We report these outcomes alongside the positive comparisons.

# 2. Related work

**Structural link prediction.** Common-neighbor, Adamic–Adar, and resource-allocation scores are classical local predictors [@adamic2003; @zhou2009]. SEAL learns from a labeled enclosing subgraph [@seal2018]. NCN/NCNC combine neighborhood structure with neural representations and completion [@ncnc2024]. R-HSPE is also candidate-conditioned, but uses a selected incidence-derived token multiset. Because the raw-star hypergraph is constructed from the original training graph, the module supplies a representation bias rather than independent native hypergraph observations.

**Hypergraph and set representations.** Hypergraph neural networks and incidence-based encoders process multi-vertex interactions [@hgnn2019; @hnhn2020]. Set encoders use shared transformations and permutation-invariant pooling [@deepsets2017], while motif-based methods study higher-order structural patterns [@motif2025]. R-HSPE uses these ingredients at the link-decoder interface. Its evaluated target is a pairwise edge, distinct from predicting a complete multi-vertex hyperlink [@beyondhyperlink2018].

**Adaptive prediction and semantic context.** Link-MoE combines multiple link predictors with pair-specific gating [@linkmoe2024]. LPFormer learns adaptive pairwise encodings through attention [@lpformer2024]. DSR uses three prescribed structural residuals over one host rather than multiple independently specified full predictors. For attributes, recent work on feature heterophily shows that ego and neighbor embeddings should not always be merged indiscriminately [@heterophily2024]. Our contrast explicitly compares cross-endpoint neighborhood compatibility with self-context affinity. Neighborhood means, cosine similarity, and bilinear difference products are standard components; the evaluated distinction is their fixed cross-minus-self residual and its integration with the structural model.

# 3. Problem setting and evaluation objects

{{PRELIMINARIES}}

# 4. Proposed method

Figure 2 summarizes the complete model. All three modules share the observed training graph, while the structural and semantic descriptors are cached after candidate-local target deletion. The graph host retains its original batch-level masking behavior.

{{FROZEN_METHODS}}

## 4.5. Neighborhood context contrast

Let $\bar{\mathbf x}_u=\mathbf x_u/\max(\|\mathbf x_u\|_2,10^{-12})$ be the normalized original attribute vector. For a candidate $(u,v)$, define $N_u^-=N_{G_{\mathrm{tr}}\setminus\{(u,v)\}}(u)$ and similarly $N_v^-$. The normalized neighbor context is
$$
\mathbf m_u=\frac{\sum_{w\in N_u^-}\bar{\mathbf x}_w}
 {\max\left(\left\|\sum_{w\in N_u^-}\bar{\mathbf x}_w\right\|_2,10^{-12}\right)}.
$$
An empty or zero-sum context gives the zero vector. This definition averages normalized input features up to a scale that cancels under the final normalization; it introduces no learned neighborhood aggregation parameters.

We compute direct cosine $c_{uv}=\bar{\mathbf x}_u^\top\bar{\mathbf x}_v$, cross-context affinity
$$
q_{uv}=\frac{\bar{\mathbf x}_u^\top\mathbf m_v+
                    \bar{\mathbf x}_v^\top\mathbf m_u}{2},
$$
and self-context affinity
$$
b_{uv}=\frac{\bar{\mathbf x}_u^\top\mathbf m_u+
                    \bar{\mathbf x}_v^\top\mathbf m_v}{2}.
$$
The proposed contrast is $r_{uv}=q_{uv}-b_{uv}$. It describes the cross-context match relative to the two endpoints' own local affinity. The network learns how this signed value contributes to prediction; the construction does not impose that a positive contrast alone implies a link.

Both $c_{uv}$ and $r_{uv}$ are symmetric in the endpoints. Expanding the difference gives
$$
r_{uv}=-\frac12(\bar{\mathbf x}_u-\bar{\mathbf x}_v)^\top
                     (\mathbf m_u-\mathbf m_v).
$$
This identity expresses the feature as a mixed endpoint/context difference product. It explains the deterministic operator and its connection to familiar bilinear feature comparisons, rather than proving a new expressivity class. If the endpoints have identical normalized attributes, $r_{uv}=0$; the direct-cosine coordinate remains available.

Standardize the two coordinates using the actual training-candidate occurrence schedule for the corresponding optimizer seed:
$$
\mathbf z_C(u,v)=\operatorname{standardize}_{\mathrm{tr}}([c_{uv},r_{uv}]),
\qquad
\Delta_C(u,v)=\mathbf w_2^\top\operatorname{ReLU}(W_1\mathbf z_C+\mathbf b_1)+b_2.
$$
The $2\to8\to1$ head has $2\cdot8+8+8+1=33$ trainable parameters. Its last layer starts at zero. All semantic-head controls use the same architecture and initialization. The complete score is
$$
s_{\mathrm{full}}(u,v)=s_{\mathrm{NCNC}}(u,v)+
\sum_{k\in\{R,G,P\}}\alpha_k(u,v)\Delta_k(u,v)+\Delta_C(u,v).
$$
The added semantic correction is outside the existing structural router. Neither the router definition nor its six-coordinate input changes.

![Overall residual architecture. The host logit, DSR-weighted structural residual, and context-contrast residual are added. Module definitions are fixed; their weights are jointly trained.](figures/png/Figure2.png)

## 4.6. Training and computation

We minimize the original balanced positive/negative binary cross-entropy objective with two Adam parameter groups for the graph encoder and predictor-side modules. No new ranking loss or negative-label purification is introduced. Target deletion is applied when constructing each auxiliary descriptor. Validation and test descriptors use the training-visible graph; their labels do not determine features, normalizers, shuffle buckets, or model dimensions.

The context calculation has a simple cache implementation. Compute $\mathbf s_u=\sum_{w\in N(u)}\bar{\mathbf x}_w$ once. For a present training target, subtract $\bar{\mathbf x}_v$ from $\mathbf s_u$ and $\bar{\mathbf x}_u$ from $\mathbf s_v$ before normalization. A degree-zero masked neighborhood is set exactly to zero. This avoids re-enumerating every neighborhood for each candidate. Preprocessing costs $O(|E_{\mathrm{tr}}|d)$ for the sums and $O(Kd)$ for $K$ candidate contexts; cached-head inference adds a constant-size neural operation per candidate. These costs exclude the pre-existing R-HSPE/GRAPH/PBD cache construction, which is reported separately.

**Algorithm 1: fixed-recipe training and scoring.**

1. Load the designated training graph, attributes, and fixed validation/test candidate definitions; keep test access closed during training.
2. Fit the training-star CDF and training-occurrence normalizers, and construct target-deleted R/G/P/router descriptors.
3. Construct normalized endpoint and neighbor contexts; cache $c,q,b,r$ without labels.
4. Initialize the common host, structural modules, router, and zero-output semantic head using the declared paired-seed rules.
5. Train for exactly five epochs using the shared pre-generated training-negative schedule and original batch masking.
6. Save the final checkpoint and validation outputs; do not choose a best epoch.
7. After all predeclared fits and integrity checks complete, score each final checkpoint once on the existing test candidates.
8. Aggregate every seed and dataset, including adverse comparisons. Do not alter a model from its test result.

# 5. Experimental setup

## 5.1. Datasets, splits, and training budgets

Table 1 describes the three citation graphs and the existing publication splits. Each query ranks one positive against 20 fixed negatives. We use the designated train/validation/test split without generating another partition. The benchmark has ten paired optimizer seeds, 0–9. Host models use the original dataset-specific NCNC settings and a fixed five-epoch final checkpoint. There is no checkpoint search or hyperparameter sweep in this formal experiment.

**Table 1. Dataset and fixed-protocol statistics.**

{{TABLE1}}

Training negatives are generated from training-visible relations only. The frozen five-epoch per-seed PyG schedules are shared between host arms, without filtering against validation or test positives. Occurrence-weighted normalizers use the candidates actually consumed by that seed. Unknown real edges can therefore occur among training negatives; no retrospective filter changes a run. The host's minibatch deletion and each auxiliary descriptor's individual target deletion remain different masking scopes.

The formal study contains 480 NCNC trajectories (16 arms, three datasets, ten seeds), 120 NCN-transfer trajectories (four arms), and 30 external-reference trajectories. It produces 510 test-score records: all 480 NCNC checkpoints and all 30 external checkpoints. NCN transfer is validation-only. Existing 20-epoch discovery results and historical R-HSPE component ablations have separate roles and are not pooled into the formal test table.

## 5.2. Models and matched controls

The main progression is NCNC, NCNC+R-HSPE, fixed equal R/G/P fusion, DSR, and the complete DSR+context model. We also evaluate NCNC+cosine; a nonlinear count-plus-cosine reference; R-HSPE+cosine/context; and NCNC+context without the structural modules. These controls expose cases in which a simple alternative is sufficient.

The semantic ablations retain the same 33-parameter head and use $[c,c]$ (cosine), $[c,\mathbf m_u^\top\mathbf m_v]$ (neighbor mean), $[c,q]$ (uncentered cross match), $[c,b]$ (self affinity), $[r,r]$ (no direct cosine), or $[c,\widetilde r]$ (shuffled contrast). Shuffle donors are selected without labels inside fixed masked-degree and cosine buckets. The permutation preserves unique-key feature marginals and bucket membership, but not occurrence-weighted training marginals. Its intervention is informative but does not isolate every possible nuisance factor.

All matched semantic heads have identical initial weights. The existing fixed-fusion model retains its original disconnected-capacity padding convention, and the nonlinear COUNT control has 203 parameters plus the 33-parameter cosine head. Nominal parameter equality or a larger count control is not treated as proof of equal active capacity. Table 2 separates the adapted external reference from matched host comparisons.

**Table 2. Comparison scope and budgets.**

{{TABLE2}}

The external reference uses the official LPFormer model and fixed HeaRT dataset configurations [@lpformer2024], trained for 100 epochs on the same training graph and evaluation candidates. Its negative schedule has the exact canonical five-epoch prefix, but its official global training PPR is retained while propagation targets are batch-masked. The 100-versus-five-epoch budget and PPR semantics differ from the host study. These results provide an explicit reference; they are not a reproduction of LPFormer's original public benchmark or a claim of equal-compute superiority.

## 5.3. Metrics and paired inference

MRR is primary; Hits@10, Hits@20, ROC-AUC, average precision (AP), and CE are secondary. Main tables give the mean and sample standard deviation across all ten seeds. The formal primary family consists of six contrasts on each dataset: full minus DSR, DSR+cosine, neighbor mean, uncentered cross matching, shuffled contrast, and R-HSPE+context minus R-HSPE+cosine. We report paired gains, seed wins, 95% percentile intervals from 10,000 paired bootstrap resamples, and exact two-sided sign-flip tests over all $2^{10}$ assignments. Holm correction covers these 18 tests. Statistical significance is supporting evidence, not the criterion that defines whether a practical module is retained.

These seeds vary optimization on fixed graphs and splits. They are not independent graph samples. The existing historical test has appeared in earlier paper iterations, so this authorized, protocol-frozen scoring batch is not a fresh blind holdout. No test-based model, epoch, feature, or dataset change was allowed. The complete list of arms was fixed before scoring, and every declared checkpoint was evaluated.

## 5.4. Efficiency and integrity

Experiments use a Tesla V100 16 GB server and the same conda environment. We record training/inference time, peak allocated GPU memory, process peak CPU RSS, parameter counts, cache sizes, and incremental context preprocessing. Training jobs run concurrently for throughput; their wall times are not isolated latency benchmarks. For isolated inference we use the fixed seed-0 validation checkpoint, one warmup and five measured trials per selected method, without concurrent GPU fits. No test pass is repeated for timing.

All 630 trajectories and final checkpoint hashes passed the pretest integrity check. Shared schedules and inputs were checked, and matched semantic heads had the same parameter count and initialization. Source hashes were frozen before training. The test batch scored all 510 declared checkpoints successfully. Paper tables and figures are generated from stored outputs and do not rerun models.

# 6. Main results

## 6.1. Overall comparison

Table 3 and Figure 3 summarize formal test MRR. The complete model reaches 0.735255 on Cora, 0.901430 on PubMed, and 0.885437 on CiteSeer. Relative to DSR, these are absolute gains of 0.046160, 0.032202, and 0.052503. Every dataset has ten positive paired differences. Relative to NCNC, the corresponding mean gains are 0.063999, 0.072074, and 0.041032.

**Table 3. Formal test MRR, mean ± sample SD over ten paired seeds. All host configurations use five epochs; LPFormer uses 100.**

{{TABLE3}}

The CiteSeer result changes the behavior of the structural model substantially. R-HSPE, fixed fusion, and DSR alone have means of 0.825316, 0.828867, and 0.832935, all below NCNC's 0.844403. The complete context-augmented model exceeds that baseline at 0.885437. However, NCNC+context achieves 0.889499, so the full structural composition is not the best context configuration on this dataset. The structural additions should therefore be viewed as dataset-dependent components.

The nonlinear COUNT+cosine reference reaches 0.716577, 0.892831, and 0.861321, below the complete model on all three datasets. This protects the practical comparison against a strong simple reference, but does not prove that every R-HSPE token coordinate is necessary. Compared with R-HSPE+context, full-model means increase by 0.005014, 0.007127, and 0.005607; these are descriptive package-level comparisons, not an isolated test of routing necessity.

LPFormer reaches 0.753097 on Cora and 0.906113 on PubMed, exceeding the complete model. On CiteSeer its mean is 0.852296. The different training budgets and masking/PPR semantics matter; we make no across-the-board state-of-the-art claim. The complete 17-method, six-metric records accompany this manuscript.

![Formal test-MRR comparisons. Points are ten-seed means and bars are sample SD; panel ranges differ. The context-only alternative and the 100-epoch LPFormer reference remain visible.](figures/png/Figure3.png)

## 6.2. Paired gains beyond semantic controls

The key comparison for the new module is against a matched semantic head rather than only against the lower-capacity DSR model. Full minus DSR+cosine gives mean test-MRR gains of 0.010823, 0.010959, and 0.018167, with 9/10, 10/10, and 10/10 positive seed differences. Against uncentered cross matching, the gains are 0.013103, 0.012351, and 0.023752. Against shuffled contrast, they are 0.021831, 0.013736, and 0.019832, each with 10/10 wins.

**Table 4. Primary paired test-MRR contrasts. Each cell gives mean difference and positive-seed count.**

{{TABLE4}}

All 18 predeclared comparisons have Holm-adjusted $p=0.035156$ under the specified exact sign-flip procedure. For full minus DSR, the paired-bootstrap intervals are [0.033491, 0.058919], [0.022161, 0.043269], and [0.049695, 0.055301]. The smallest observed seed counts belong to the R-HSPE-only cosine comparison on Cora (7/10); all seed-level values are retained. These tests support consistency across optimization seeds in this benchmark, while repeated benchmark use limits broader inference.

![Paired-seed improvements over DSR and DSR+cosine. Points show all ten differences; black diamonds and intervals show the paired means and 95% bootstrap intervals.](figures/png/Figure4.png)

## 6.3. Secondary metrics

The complete model's test CE is 0.662884, 0.179964, and 0.211177, lower than DSR's 0.681635, 0.204580, and 0.260806. Its AUCs are 0.913046, 0.984920, and 0.978887, and its APs are 0.585844, 0.813426, and 0.806282. Hits@10 reaches 0.938899, 0.998646, and 0.994945. Hits@20 is 0.997343 on Cora and 1.0 on the other datasets; this metric is close to saturation for a 21-candidate ranking task.

Ranking and probability quality do not improve against every alternative. For example, R-HSPE+context has lower Cora CE than the complete model, and the LPFormer reference has substantially lower Cora CE. LPFormer probabilities use a clipped-probability CE convention, whereas hosts use stable logit CE. These numerical conventions and unequal budgets are disclosed in the source tables. MRR gains are not presented as a standalone calibration result.

# 7. Ablation, transfer, and descriptive analyses

## 7.1. Context-contrast design

Table 5 holds the DSR host, 33-parameter head, initialization, training budget, and candidate populations fixed. The complete contrast exceeds the cosine-only, mean-context, cross-context, self-affinity, and shuffled alternatives in all three mean-MRR comparisons. The matched raw-cross comparison is particularly relevant: it tests the subtraction of self-context affinity while preserving direct cosine and the head architecture.

**Table 5. Semantic-head ablations on DSR; formal test MRR.**

{{TABLE5}}

Removing the direct-cosine coordinate produces a slight increase on PubMed, from 0.901430 to 0.901734, but lowers Cora to 0.731082 and CiteSeer to 0.863011. The endpoint-cosine channel is therefore not uniformly necessary under this recipe. This observation does not replace the predeclared complete model with a test-selected variant.

The shuffle control changes the contrast value for most candidate keys, and its performance loss supports the practical relevance of candidate correspondence. Because occurrence-weighted marginals are not exactly preserved, the comparison does not provide an unconfounded causal account of every component of the gain. The evidence is strongest as a matched-module utility result.

![Semantic-head ablations. Error bars are sample SD across ten paired optimizer seeds. The no-cosine PubMed result is retained.](figures/png/Figure5.png)

## 7.2. Structural components and prior necessity checks

Historical R-HSPE component ablations, evaluated on validation only, are retained in Supplementary Table S2. Removing the explicit token/support count channels decreases mean MRR by 0.003889 on Cora, 0.008123 on PubMed, and 0.002367 on CiteSeer. Zeroing rank descriptors produces mixed effects. Two named no-count paths (R2/R5) are implementation-equivalent and are not counted as independent corroboration. Previous weighted-projection and routing-context controls also did not establish uniform necessity of the full rank representation or candidate-level gating.

The present experiment adds a useful semantic correction without changing those historical conclusions. Full versus R-HSPE+context measures the extra structural-fusion package, whereas a fixed-fusion-plus-context control would be needed to isolate the router's conditional role within the new combined model. Such a comparison is not supplied here, and the paper does not infer that stronger mechanism from the observed package-level gain.

## 7.3. NCN host transfer

To test integration with a simpler host, we run NCN, NCN+R-HSPE, NCN+DSR, and NCN+DSR+context on the same validation candidates and ten seeds. Table 6 gives mean ± sample SD. The complete configuration improves NCN+DSR mean MRR from 0.673357 to 0.723504 on Cora, 0.891223 to 0.910096 on PubMed, and 0.844867 to 0.886285 on CiteSeer. This is host-transfer evidence on the designated splits, not another test study or independent graph replication.

**Table 6. NCN host generalization, validation MRR.**

{{TABLE6}}

## 7.4. Router behavior

Figure 6 uses saved seed-0 diagnostics on unique validation-candidate keys. The R-HSPE weight is nearly flat across context-contrast groups on Cora and increases toward the highest group on PubMed and CiteSeer. GRAPH and PBD share the remaining weight. These descriptive associations show how the existing router behaves after joint training with the semantic residual. The semantic contrast is not added to the router input, and the curves do not establish that the router depends causally on this scalar.

![Router weights by validation context-contrast quantile. The fixed seed-0 checkpoint and unique candidate keys are used; duplicate quantile boundaries are merged.](figures/png/Figure6.png)

# 8. Efficiency

The context residual adds 33 parameters to DSR. Total parameter counts are 830,553 on Cora, 591,705 on PubMed, and 1,477,977 on CiteSeer. These are declared counts, including fixed structural-model parameter conventions; equal counts do not imply equal active functional capacity. The new head is small relative to the host, but candidate caches and feature preprocessing still have costs.

**Table 7. Measured cost. Training time is the mean over ten concurrently executed trajectories; inference is isolated validation median over five trials for seed 0.**

{{TABLE7}}

Isolated validation inference increases from 0.179392 to 0.185061 seconds on Cora, 1.534494 to 1.570119 seconds on PubMed, and 0.152734 to 0.160470 seconds on CiteSeer when context contrast is added to DSR. These correspond to approximately 3.2%, 2.3%, and 5.1% overhead. The result supports a small incremental head cost in this implementation. It is not a claim of constant end-to-end preprocessing cost or universally lower latency than the external reference. Figure 7 reports the measured tradeoff within each dataset.

![Performance versus inference cost. Test-MRR means and sample SD use ten seeds; latency uses one warmup and five isolated validation trials for the fixed seed-0 checkpoint. Candidate counts differ across datasets.](figures/png/Figure7.png)

# 9. Discussion and limitations

**What the results support.** The context-contrast residual supplies a consistent increment to DSR on the three evaluated citation graphs, including gains over several equally sized semantic heads. It also transfers to NCN on validation. These results support the utility of the explicit local comparison and the feasibility of adding it to a strong structural link predictor with few trainable parameters.

**What remains dataset-dependent.** The complete model does not dominate every declared alternative. Context-only NCNC has the highest host-family mean MRR on CiteSeer, the no-direct-cosine variant is slightly higher on PubMed, and LPFormer is higher on Cora/PubMed under its longer budget. R-HSPE and DSR remain specific design contributions whose individual necessity is not established across all settings. The full model's improvement should not be used to retroactively convert their mixed historical controls into positive mechanism evidence.

**Information and novelty boundary.** The raw-star hypergraph is determined by the original graph, and the semantic contrast is a bilinear function of endpoint and neighborhood features. Neither contributes an independent external observation source. Candidate-conditioned routing has close prior work. The paper's method claims concern the specified encoding, source composition, and contrast residual, with empirical support for this implementation; they do not assert priority for hypergraph pooling, mixtures, homophily correction, or bilinear similarity in general.

**Benchmark and inference boundary.** The study uses three citation graphs, one designated split per graph, and a sampled 1:20 ranking population. Optimization seeds do not provide independent graph samples. Validation and historical test results have appeared in the broader development history; the new test batch was frozen but not fresh blind confirmation. The five-epoch host budget is short, and the external reference uses a different budget and PPR semantics. Consequently the comparison does not establish fully converged or equal-compute superiority across general link-prediction benchmarks.

**Implementation boundary.** Cached auxiliary features individually remove the queried target, while the host removes a positive minibatch. Shuffling preserves unique-key bucket marginals but changes occurrence-weighted statistics. Some legacy structural-control coordinates are inactive or padded. Efficiency measurements separate concurrent training from isolated inference and exclude repeated test timing. These details affect the precise interpretation and reproduction of the results.

# 10. Conclusion

We presented a residual link-prediction architecture combining R-HSPE, DSR, and neighborhood context contrast. The context module explicitly compares cross-endpoint neighborhood affinity with self-context affinity and adds a 33-parameter correction. Under the fixed publication protocol, the complete model improves DSR test MRR on Cora, PubMed, and CiteSeer for all ten paired seeds, with positive comparisons against matched semantic controls. A simpler context-only model remains preferable on CiteSeer and the longer-budget LPFormer reference leads on two datasets. The results provide an evidence-grounded account of a compact structural-semantic composition, its practical gains, and its remaining scope limits.

# Data and code availability

The draft is accompanied by the experiment protocol, source fingerprints, full per-seed metric tables, paired contrasts, plotting data, and executable plotting scripts. Raw citation data retain their original distribution and licensing terms. Public release packaging, dataset download citations, author identities, and target-journal declarations should be finalized before submission. No additional training or model test evaluation was performed to prepare this manuscript.

# Appendix A. Complete method and metric records

The companion source tables retain all 17 NCNC/reference configurations and every seed. Supplementary Table S1 gives all mean test metrics. Sample SD and medians for every metric, validation results, training resources, and all primary paired contrasts are available in the source CSVs. The NCN transfer table is validation-only. No observed outcome was removed from the source data to create the main narrative.

{{SUPPLEMENTARY_METRICS}}

# Appendix B. Historical R-HSPE component ablations

The following validation-only results predate the context module. They describe the frozen R-HSPE branch and are not post-context test ablations. R2 and R5 are equivalent implementations of the no-count path. The most consistent sensitivity is to explicit counts, while full-token necessity remains unresolved.

{{HISTORICAL_R_TABLE}}

# References
