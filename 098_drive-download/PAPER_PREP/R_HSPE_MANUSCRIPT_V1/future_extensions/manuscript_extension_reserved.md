# Rank-Aware Hyperedge-Pair Context Encoding for Hypergraph Link Prediction

*Pairwise graph links with training-derived hypergraph context*

# Abstract

Local structure is central to link prediction, but a shared-neighbor count does not specify how multiple incident hyperedges support a candidate pair. We present R-HSPE, a lightweight decoder module that encodes this candidate-local context. For each pair of endpoints, the module enumerates incident-hyperedge pairs through shared support nodes, preserving their multiplicity. Effective hyperedge cardinalities are mapped to ranks using an empirical cumulative distribution fitted only to training-visible hyperedges. A shared token encoder, mean and max pooling, and explicit token and support counts produce a zero-initialized scalar residual added to an existing predictor. The module introduces 75 trainable parameters. On citation graphs represented by training-derived raw-star hypergraphs, a frozen ten-epoch protocol yields paired test MRR improvements over NCNC of 0.025853 on Cora and 0.007137 on PubMed, with positive differences on all five seeds in each dataset. NCN also benefits under the same budget. These gains do not establish a causal contribution from size ranks: count and constant-set controls remain competitive in the standalone setting. Citeseer exhibits negative strong-backbone validation transfer. A separate, capacity-controlled five-epoch study finds an exploratory combination gain with projected topology on PubMed, but does not establish complementarity across datasets or beyond duplicated features. A constructive example separates the representation from an exact unweighted projection, while leaving weighted-projection recoverability unresolved. The evidence supports a compact, dataset-dependent structural plug-in rather than a universally superior backbone.

**Keywords:** pairwise link prediction; hypergraph context; candidate-conditioned decoding; cardinality ranks; residual integration.

# 1 Introduction

Link prediction asks whether an unobserved relation is likely to exist between two nodes. Its difficulty is partly structural: node attributes can be similar without an edge, and comparable endpoint degrees can conceal very different local connectivity. A practical predictor therefore needs to represent the context of the proposed relation, rather than relying exclusively on independently computed endpoint embeddings. The relevant context also depends on the task. A pattern that supports a missing citation link need not have the same meaning as a pattern that supports a social or biological relation. In this work, the prediction target is an ordinary two-node graph link. Hypergraphs provide a training-derived representation of the context used to score that link.

Classical local heuristics illustrate both the usefulness and compression of structural evidence. Common-neighbor scores count nodes adjacent to both endpoints; degree-weighted variants alter the contribution of each supporting node ([Adamic and Adar 2003](#ref-adamic2003); [Zhou et al. 2009](#ref-zhou2009)). Such scores are inexpensive and interpretable. They do not, however, describe every organization of the support around a candidate. Two pairs can receive the same count while participating in different collections of overlapping neighborhoods. Learning candidate-specific representations is an established response to this issue. Local-subgraph predictors learn from the neighborhood of a queried edge ([Zhang and Chen 2018](#ref-seal2018)). This precedent motivates a focused question: can a small, explicit representation of incident-hyperedge pairs improve an already capable decoder?

A hypergraph represents a relation through an incidence structure: a hyperedge can contain several nodes, and a node can belong to several hyperedges. Incidence allows a shared support node to connect to an endpoint through multiple hyperedges. Consequently, the number of shared nodes and the number of supporting hyperedge pairs can differ substantially. The support node contributes once to a count, but can contribute several times to a multiset of endpoint-side hyperedge pairs. The sizes of those hyperedges provide an additional description of the surrounding context. This distinction is representational, and does not by itself establish that the additional description improves prediction.

We study this context on training-derived raw-star hypergraphs. Each non-isolated node defines a hyperedge containing itself and its graph neighbors. The construction is fully determined by the observed training graph. It introduces no independent native hypergraph observations. Its role is to reorganize visible graph information into incidence context that can be queried by a decoder. This distinction matters when interpreting a comparison with a graph projection: an unweighted projection can lose multiplicity and incidence organization, while the original graph used to construct the stars remains available to the backbone. Claims about information loss must therefore identify the exact representation being compared.

Absolute cardinality is a second concern. A size value that is common in one training graph may lie in the upper tail of another. Directly feeding sizes into a decoder can make its inputs sensitive to the cardinality distribution. We use training-relative empirical ranks as a compact way to describe a size within the observed distribution. This design bounds the rank channels and preserves size ordering with ties. It does not guarantee robustness to changes in graph construction, effective masking, or the frequency of candidate contexts. Its empirical role must be assessed separately from its mathematical properties, especially because the available controls do not isolate size ranks as the cause of the observed gains.

R-HSPE constructs a multiset for each candidate link. It first identifies shared support nodes in the candidate-masked incidence projection, then enumerates all qualifying hyperedge pairs through each support. A token describes the sum, absolute difference, and product of the two size ranks. A shared affine map and rectified activation encode the tokens. Mean and max pooling summarize the multiset, and two explicit counts retain its total size and number of supports. A zero-initialized output layer adds a scalar correction to the backbone logit. The complete addition has only 75 trainable parameters; the initial prediction is exactly the backbone prediction.

The intended use is integration with strong link predictors. Replacing a mature backbone would combine changes in representation, capacity, optimization, and structural decoding. A residual module provides a narrower experimental comparison: the host architecture remains fixed, and the module is trained within the declared host protocol. We retain separate evidence for standalone use and for integration with NCN and NCNC. We also distinguish the frozen ten-epoch historical test study from a later five-epoch validation factorial. Those studies use different checkpoint budgets and numerical settings, so their absolute scores are not pooled or ranked together.

The empirical picture is positive but bounded. Under the frozen ten-epoch protocol, R-HSPE improves NCNC and NCN on Cora and PubMed across five paired seeds. A constant-input parameter control does not reproduce the NCNC gains. The standalone model nevertheless remains weaker than the longer-trained strong baselines in the benchmark artifact, and its count or constant-set controls remain competitive. Citeseer strong-backbone transfer is negative. The subsequent factorial preserves a PubMed lead but fails to distinguish it from duplicated GRAPH features, and does not meet the cross-dataset promotion condition. These findings support useful predictive integration without resolving a unique structural mechanism.

Our contribution is a specified candidate-local incidence representation and its lightweight integration into an existing pairwise predictor. Within that method, training-relative cardinality ranks and a zero-initialized residual provide explicit architectural choices. The accompanying empirical contribution establishes where the plug-in helps, where simpler controls remain sufficient, and where transfer fails. We further provide a constructive information-boundary analysis for an exact unweighted projection. These are aspects of one method candidate and its evaluation; they are not three independently validated algorithmic innovations.

# 2 Related work

## 2.1 Local graph structure and candidate-conditioned prediction

Common neighbors, Adamic--Adar, and resource-allocation scores summarize local pairwise structure with different degree weighting ([Adamic and Adar 2003](#ref-adamic2003); [Zhou et al. 2009](#ref-zhou2009)). Their relevance here is the choice of structural support and its compression. SEAL learns from a local subgraph around each candidate ([Zhang and Chen 2018](#ref-seal2018)), establishing that query-specific structure can be an input to a neural scorer. NCN pools common-neighbor representations after message passing, and NCNC addresses missing common-neighbor structure through completion ([Wang et al. 2024](#ref-ncnc2024)). Candidate conditioning and learned structural pooling are therefore established components. R-HSPE changes the aggregation unit to a multiset of incident-hyperedge pairs, while retaining an existing host predictor.

## 2.2 Hypergraph representations and prediction targets

HGNN uses incidence-based convolution for representation learning ([Feng et al. 2019](#ref-hgnn2019)). HNHN introduces vertex and hyperedge neurons together with adjustable normalization for hyperedge cardinality and vertex degree ([Dong et al. 2020](#ref-hnhn2020)). These works establish both incidence-based neural processing and the importance of cardinality in normalization. Their primary cited tasks concern node representation or classification; they should not be described as direct evaluations of the pairwise residual studied here. Predicting a new multi-node hyperedge is also a different task from predicting a graph edge with hypergraph context. Our experiments address the latter and do not establish performance on arbitrary native hyperedge prediction.

## 2.3 Incident context and higher-order motifs

CCLPH uses community-conditioned hypergraph similarity, including incident-hyperedge intersections and size terms for two-node candidates ([Nandini et al. 2026](#ref-cclph2026)). It is a close conceptual precedent: candidate-local hyperedge context and cardinality interactions cannot be claimed as new categories. Hypergraph Motif Representation Learning formalizes h-motif prediction and combines hypergraph and graph convolutions to model correlations among hyperedges ([Antelmi et al. 2025](#ref-motif2025)). This supports a broader precedent for learning higher-order incidence patterns, although the reported target differs from a two-node residual scorer. The present comparison concerns the frozen joint implementation; accessible descriptions do not establish priority for every ingredient.

## 2.4 Invariant encoders and small structural additions

Shared element encoders and invariant aggregation are established by Deep Sets ([Zaheer et al. 2017](#ref-deepsets2017)). R-HSPE uses a small affine/ReLU encoder with mean and max pooling; it introduces no new general theorem for set encoding. Cardinality ranks are likewise a concrete transformation, not evidence that the module is universally scale-invariant. The architectural distinction is the specified combination of candidate-local incident-pair tokens, training-only rank calibration, explicit counts, and residual decoding. A capacity control with constant input tests a limited alternative explanation, while duplicated active features provide a stronger comparison for combined modules. Table S3 records these novelty risks and the limits of the available comparisons.

# 3 Preliminaries and evaluation setting

Let $G_{\mathrm{tr}}=(V,A_{\mathrm{tr}})$ denote the undirected graph containing training-positive relations only. The evaluated target is a pair $(u,v)$ with $u\ne v$. We write a general hypergraph as $H=(V,\mathcal E)$ and its incidence matrix as $B$, where $B_{ic}=1$ if vertex $i$ belongs to hyperedge $e_c$. In the evaluated construction,

$$e_c=\{c\}\cup N_{G_{\mathrm{tr}}}(c),\qquad \mathcal E_{\mathrm{tr}}=\{e_c:\deg_{G_{\mathrm{tr}}}(c)>0\}.\qquad (1)$$

Each hyperedge has set-valued membership. Hyperedges remain indexed by their centers: equal member sets at different centers are preserved as distinct hyperedges. Isolated centers are inactive. Thus the family can contain duplicate sets, while each set itself contains no repeated member.

For a candidate that is a training-positive edge, form $G_{\mathrm{tr}}^{-(u,v)}$ by removing that relation. The effective stars at centers $u$ and $v$ each lose the opposite endpoint; other stars are unchanged. An effective singleton is inactive for pair enumeration. A validation candidate uses the visible training graph because the held-out positive is absent. Negative candidates are unmasked. This pair-local rule governs R-HSPE features. In the official host training loop, message-passing adjacency removes the current minibatch of training target edges. The cached residual features remove the queried edge individually, not every edge in that minibatch. These are distinct masking scopes and are preserved in the frozen implementation.

The unweighted two-section $P$ joins two distinct vertices when some active hyperedge contains both. Shared supports are

$$\mathcal S(u,v)=\{w\in V\setminus\{u,v\}:P^{-(u,v)}_{uw}=1,\ P^{-(u,v)}_{vw}=1\}.\qquad (2)$$

These supports are neighbors in the raw-star two-section, rather than necessarily original one-hop graph common neighbors. The superscript indicates candidate-local masking before projecting; it does not mean deleting only the projected edge. We distinguish $P$ from the original graph used by NCN/NCNC. Constructing this diagnostic projection does not replace the host's message graph with a clique expansion.

Each evaluation query consists of one positive link and 20 frozen negative candidates. If $p_i$ is the positive score and $n_{ij}$ a negative score, the evaluator uses midpoint tie handling:

$$\rho_i=1+\frac{1}{2}\left(\sum_j\mathbf 1[n_{ij}>p_i]+\sum_j\mathbf 1[n_{ij}\ge p_i]\right),\quad
\mathrm{MRR}=\frac{1}{Q}\sum_i\rho_i^{-1}.\qquad (3)$$

Hits@$k$ is the fraction with $\rho_i\le k$. The later factorial additionally reports binary cross-entropy (CE) and pooled ROC-AUC over its fixed candidate population. Lower CE and higher ranking/AUC metrics are favorable. Historical experiments already produced test metrics, which are reused only as stored scalar evidence. No sealed test inputs, score arrays, or checkpoints are opened or evaluated for this manuscript. The five-epoch factorial remains validation-only. This sampled-candidate evaluation is not all-node ranking.

# 4 Proposed method

## 4.1 Candidate-specific shared-support context

For each shared support $w$, collect the effective hyperedges connecting it to either endpoint:

$$I_u(w)=\{e\in\mathcal E^{-(u,v)}_{\mathrm{tr}}:u,w\in e,\ |e|>1\},\quad
I_v(w)=\{f\in\mathcal E^{-(u,v)}_{\mathrm{tr}}:v,w\in f,\ |f|>1\}.\qquad (4)$$

The incidence identity is used to enumerate context; it is not a learned hyperedge-ID embedding. In the cached implementation, incidence rows are intersected by center identity. Masking discards center $v$ from the $u$ side and center $u$ from the $v$ side when the queried training relation exists. Sizes at centers $u$ and $v$ are reduced by one before descriptors are evaluated. The construction and its local subtraction rule are checked against explicit reconstruction on sampled targets in the historical structure audit.

The support count $S=|\mathcal S(u,v)|$ only records how many vertices can connect the endpoints in the projection. A support with several incident stars on both sides contains additional enumerated context. For example, one support with two qualifying hyperedges on each side contributes four tokens, even though it contributes once to $S$. This example describes multiplicity in the representation; it does not assume that all four tokens carry distinct rank descriptors or predictive value.

![](figures/figure1.png){width="6.1in"}

**Figure 1. Candidate-local hyperedge-pair context.** One support $w$ contributes once to a support count but contributes all four pairs from two endpoint-side hyperedges on each side. Hyperedges are represented by incidence nodes, and distinct center identities preserve repeated context. The motif is schematic and is not a measured dataset instance. The candidate $u$--$v$ is absent from the visible graph.

## 4.2 Incident hyperedge-pair enumeration

The token index multiset is

$$\mathcal T(u,v)=\biguplus_{w\in\mathcal S(u,v)}\{(w,e,f):e\in I_u(w),\ f\in I_v(w)\},\quad
T=\sum_{w\in\mathcal S(u,v)}|I_u(w)|\,|I_v(w)|.\qquad (5)$$

Pairs are ordered by endpoint role during enumeration, but their descriptor will be symmetric in the two sizes. The code permits $e=f$ when the same effective hyperedge qualifies on both sides. It does not impose an additional distinct-hyperedge constraint. Tokens with equal descriptors remain repeated, including repetitions across support nodes. No top-$k$ selection or truncation is applied in the frozen constructor.

This multiset retains the distribution of qualifying rank pairs and their enumerated frequency, together with explicit counts. It does not preserve every incidence identity in the neural input. Different incident-pair arrangements can yield the same descriptor multiset, and distinct multisets can yield the same pooled representation. Accordingly, enumerating a richer context should not be confused with an injective encoding of the complete hypergraph.

## 4.3 Training-relative hyperedge size ranks

Let $M=|\mathcal E_{\mathrm{tr}}|$ and fit the empirical cumulative distribution once on the active, unmasked training stars:

$$F_{\mathrm{tr}}(s)=\frac{1}{M}\sum_{c:\deg_{G_{\mathrm{tr}}}(c)>0}\mathbf 1[|e_c|\le s].\qquad (6)$$

The sorted cardinality array is built from training degrees plus one. Its lookup uses a right-sided insertion point, so ties receive the upper empirical rank. A candidate uses its masked effective cardinalities $s_e^{\mathrm{eff}}$ and $s_f^{\mathrm{eff}}$:

$$r_e=F_{\mathrm{tr}}(s_e^{\mathrm{eff}}),\qquad r_f=F_{\mathrm{tr}}(s_f^{\mathrm{eff}}).\qquad (7)$$

The fitted distribution is not recomputed per candidate and is not fitted on validation or test observations. Masking can therefore move a queried effective size below its original training size; it can even produce rank zero when that size lies below all active training stars. This is the documented behavior, rather than a leave-one-target-out refit of the CDF.

The transformation maps cardinality onto $[0,1]$ and is nondecreasing, but is not strictly increasing when sizes are tied or queried between observed values. If one applies the same strictly increasing scalar transformation to both the reference sizes and a queried effective size, all comparison indicators in Equation (6) remain unchanged. This is a property of rank lookup. Changing a graph's density or construction can change the reference distribution, candidate multiplicities, and masked sizes together; rank lookup alone does not make the complete model invariant to those changes. The available evidence does not isolate a causal effect of replacing absolute log sizes with ranks.

## 4.4 Hyperedge-pair interaction encoding

The frozen descriptor is exactly

$$\mathbf t_{w,e,f}=[r_e+r_f,\ |r_e-r_f|,\ r_e r_f,\ 0,\ 0,\ 0]\in\mathbb R^6.\qquad (8)$$

The final three channels remain zero. No overlap coordinate, node attribute, motif label, or learned hyperedge identity is added. The first three coordinates are bounded by 2, 1, and 1, respectively. They encode symmetric rank interactions, and need not uniquely identify an unordered pair of underlying cardinalities because the empirical ranks themselves can collide.

Each token is passed through the same small encoder:

$$\mathbf h_{w,e,f}=\operatorname{ReLU}(W_e\mathbf t_{w,e,f}+\mathbf b_e),\quad
W_e\in\mathbb R^{8\times6},\quad \mathbf b_e\in\mathbb R^8.\qquad (9)$$

This is a single affine transformation with a rectified activation. It is intentionally a lightweight context mapper rather than a deep replacement backbone. The three zero channels retain the historical interface; weights on those channels are declared trainable parameters but receive no token-input gradient. Thus 75 declared parameters should not be equated with 75 independently active input-dependent degrees of freedom.

## 4.5 Token aggregation and residual prediction

For $T>0$, take coordinatewise mean and maximum:

$$\mathbf h_{\mathrm{mean}}=\frac{1}{T}\sum_{t\in\mathcal T(u,v)}\mathbf h_t,\qquad
\mathbf h_{\mathrm{max}}=\max_{t\in\mathcal T(u,v)}\mathbf h_t.\qquad (10)$$

Both pooled vectors are defined to be the eight-dimensional zero vector for an empty context. This matches the segmented pooling code, which explicitly clears empty maxima. Concatenate the pooled vectors and two scalar context counts:

$$\mathbf c(u,v)=[\mathbf h_{\mathrm{mean}};\mathbf h_{\mathrm{max}};\log(1+T);\log(1+S)]\in\mathbb R^{18}.\qquad (11)$$

Mean pooling retains relative frequencies of descriptors, whereas max pooling retains coordinatewise extreme encoded values. Neither records absolute multiset multiplicity on its own when identical elements are repeated uniformly; $T$ provides that information explicitly. The support count can differ even when total token counts agree. For a zero-token context, all features in Equation (11) are zero because qualifying support nodes are absent as well. After training, such a candidate can still receive the learned output bias.

The final score is

$$\Delta_R(u,v)=\mathbf a^\top\mathbf c(u,v)+b_R,\qquad
s(u,v)=s_{\mathrm{host}}(u,v)+\Delta_R(u,v).\qquad (12)$$

Initialize $\mathbf a=\mathbf0$ and $b_R=0$. The output is therefore exactly the host logit at initialization for every context. The encoder starts from its frozen constructor's standard affine initialization. The zero head makes the initial encoder gradient through the correction zero; once output weights change, the encoder can receive gradients. In the strong-backbone study, the host and residual are jointly trained from scratch with separate GNN and predictor Adam groups. The residual belongs to the predictor learning-rate group. A frozen method definition does not mean that the host weights are frozen during this integration study.

The parameter count is independently recomputed as $(6\times8+8)+(18\times1+1)=75$. The host's completion recursion remains inside the original NCNC predictor; the residual is added once at the external candidate score. This prevents recursively adding the correction for every completion query. Figure 2 summarizes the data flow.

![](figures/figure2.png){width="6.1in"}

**Figure 2. Frozen R-HSPE architecture.** Training-only preprocessing supplies candidate-masked incident pairs, effective sizes, and a fixed empirical CDF. The added trainable module comprises Linear(6,8), ReLU, mean/max pooling, and a zero-initialized Linear(18,1) head. Explicit token/support counts enter the head alongside pooled embeddings. The host and the added residual contribute to the final logit. Existing host computation, nontrainable preprocessing, and the added module are distinguished by color.

## 4.6 Permutation properties and computational cost

**Endpoint symmetry.** Swapping $u$ and $v$ maps each index $(w,e,f)$ to $(w,f,e)$. The sum, absolute difference, and product in Equation (8) are unchanged. The support and token counts are also unchanged. The mathematical residual is therefore symmetric, provided the same candidate mask is applied. The full score inherits this property only when the host itself is symmetric.

**Enumeration order.** Reordering supports, hyperedge identities, or tokens permutes the encoded vectors and leaves exact-arithmetic mean and max pooling unchanged. Relabeling vertices preserves the construction up to that permutation. Floating-point reduction order can introduce numerical differences in implementations; invariance of the mathematical formula is not a promise of bitwise equality under every backend. The later factorial uses a deterministic backend with an explicit repeatability audit.

**Cardinality and identity limits.** Center identity affects membership and multiplicity during enumeration, but is discarded by the descriptor. Duplicate hyperedges are therefore distinguishable only through how they alter the resulting multiset and counts. Pooling is not injective. The method captures a selected incidence summary, not all high-order structure.

**Cost.** For a queried candidate, the token encoder and pooling require work linear in $T$, with constant frozen input and hidden widths. Constructing $T$ entails incident-set intersections and the sum of products in Equation (5); it is not constant-time in neighborhood size. A naive incidence-Gram construction can generate pair contributions proportional to $\sum_c|e_c|^2$, before duplicate co-occurrences are consolidated. A sorted CDF costs $O(M\log M)$ to fit and $O(\log M)$ per size lookup. Cached descriptors require six floating-point values per token, plus candidate keys, offsets, and support counts. Encoding a batch can materialize eight values per token in addition to lookup buffers. Caching amortizes construction over epochs but increases storage, especially when negative schedules include many candidates. These costs are distinct from the 75-parameter count.

# 5 Experimental setup

## 5.1 Datasets and evidence populations

We use Cora, PubMed, and Citeseer citation graphs with frozen undirected splits. Table 1 reports repository-verified sizes, feature dimensions, positive-query populations, and active training stars. The approximately 85/5/10 positive split is separate from training seeds: changing a training seed does not create a new data split. The Planetoid preparation code uses an undirected RandomLinkSplit with 5% validation and 10% test, and the preserved arrays define the actual experiment. Cora's complete upstream raw-data recipe remains a reproduction documentation gap; the canonical input hashes and counts are preserved.

**Table 1. Dataset sizes and frozen candidate populations**

  -----------------------------------------------------------------------------------------
  Dataset    Nodes      Features   Train +    Valid +    Historical test +   Active stars
  ---------- ---------- ---------- ---------- ---------- ------------------- --------------
  Cora       2708       1433       4488       263        527                 2620

  PubMed     19717      500        37676      2216       4432                18291

  Citeseer   3327       3703       3870       227        455                 3047
  -----------------------------------------------------------------------------------------

Train/validation/test positives use the frozen approximately 85/5/10 split (seed 0). Each evaluation positive is grouped with 20 fixed negatives. Training uses one sampled negative per positive per epoch. Counts describe metadata; sealed candidate files are not opened.

The main evidence populations are (i) frozen standalone confirmation at ten epochs; (ii) the publication benchmark, with longer-trained strong anchors; (iii) paired strong-backbone integration at ten epochs; and (iv) a later common-protocol factorial at five epochs. These populations are reported separately. Validation has informed many prior architecture and candidate decisions. Consequently, validation-only follow-up results remain exploratory even with deterministic execution. No new training or scoring is performed for paper production.

## 5.2 Training and checkpoint protocols

The standalone setting augments the Raw-HG DCDLP baseline rather than using a predictor with no host. It uses the frozen ten-epoch schedule, QTHS25 training negatives, Adam with learning rate 0.001 and weight decay 0.0001, a 16-dimensional hidden representation, two graph-convolution layers, and batch size 4096. The term standalone is shorthand for this existing baseline plus residual; it does not denote a 75-parameter model in isolation.

For strong integration, the official NCN/NCNC host uses a 256-dimensional, one-layer pure-GCN encoder and a three-layer predictor. Dataset-specific settings are kept fixed. GNN/predictor learning rates are 0.0043/0.0024 for Cora, 0.0097/0.0020 for PubMed, and 0.0085/0.0078 for Citeseer; training batches are 1152, 2048, and 384. Adam uses its default zero weight decay. Host dropout, completion coefficients, and input masking remain unchanged. Full settings appear in Table S5. Training uses the official training-graph negative sampler, not the standalone QTHS25 sampler.

Within the historical ten-epoch study, five seeds are paired by base initialization, negative-sampling schedules, example permutations, and CUDA random-state traces. Every method is evaluated at the final checkpoint, rather than the best validation checkpoint. The separate standalone benchmark trains NCN/NCNC for 100 epochs and chooses the first best validation-MRR checkpoint. Its table is informative about competitiveness under declared budgets but is not an equal-compute causal comparison with ten-epoch standalone R-HSPE.

## 5.3 Controls and the common-protocol factorial

The ten-epoch NCNC comparison includes NULL75, a constant-input residual with the same declared parameter count. Its correction can learn an intercept but lacks candidate-dependent structural input. It is a useful limited control and does not match the active function class of a structural branch. The standalone confirmation includes a count-matched arm on Cora and a constant-set arm on PubMed. They were selected by earlier validation, and are not uniform cross-dataset interventions.

The five-epoch factorial trains fresh official NCNC under one common final-checkpoint protocol. B0 is pure NCNC. All other arms have two identically shaped 75-parameter slots: B0_CAP uses constant inputs; B1 uses R-HSPE and a constant; B2 uses a constant and GRAPH; B3 uses both active sources. GRAPH comprises projected common-neighbor count after log transformation and normalization by the smaller projected endpoint degree. It uses the raw-star unweighted projection, not an additional native observation. The matched slots preserve the R-HSPE architecture; GRAPH is inserted as a zero-padded singleton token. RR and GG duplicate active sources, while correspondence shuffles move a whole candidate representation, including R-HSPE counts.

Seeds 0--2 and the final fifth epoch define screening and fixed Citeseer transfer. MRR is the predeclared promotion metric: the combination must improve mean paired MRR over both single-source arms on both Cora and PubMed before independent seeds and train-derived inner validation are run. This condition fails, so those later experiments are not executed. Correspondence shuffles preserve scheduled occurrence marginals within strata. They are broad candidate permutations rather than conditional tests fixing the other source. Some strata can implicitly separate repeated positives from rare negatives, and low feature-change fractions weaken their mechanistic power.

## 5.4 Metrics, uncertainty, and reproducibility

Means and sample standard deviations are computed over seed results. Pairwise differences are formed within seeds before averaging; a positive MRR difference denotes improvement. We also report wins, without treating five positive seeds as proof of statistical significance or independent generalization across datasets. CE is computed on the fixed 1:20 candidate population in the factorial and therefore depends on that sampling prevalence. A CE improvement is not relabeled as a ranking improvement. Hits@20 can saturate because there are only 21 candidates per query.

The numerical registry connects every reported experimental value to its dataset, arm, protocol, seeds, checkpoint rule, source locator, and SHA-256 hash. Original per-arm scalar records are checked against frozen aggregates. Existing source and experiment artifacts are not modified. The factorial audit records deterministic repeatability for Cora and PubMed after a backend correction made before official screening. Earlier failed startup attempts remain archived and are not counted as independent repetitions. No subsequent architecture change is made to improve the Citeseer outcome.

# 6 Results and analysis

## 6.1 Standalone performance

Frozen standalone R-HSPE improves mean MRR over its own B0 host on all three datasets. On Cora and PubMed, the respective historical test means are 0.610054 and 0.856064; on Citeseer the mean is 0.527320. The corresponding B0 means are 0.465940, 0.843116, and 0.438572. Paired wins are five of five, four of five, and three of three, respectively. These results establish predictive gains over that particular host, not superiority over strong graph link predictors.

Table 2 places the result beside the strong standalone benchmark anchors. NCN and NCNC have larger training budgets and validation-selected checkpoints in this artifact. They outperform standalone R-HSPE, whose recorded ranks are fourth on Cora and PubMed and third on Citeseer. The benchmark therefore motivates plug-in integration rather than a standalone state-of-the-art claim. It does not show that the 75-parameter module alone competes with a full trained backbone.

**Table 2. Standalone benchmark anchors under their declared training budgets**

  Dataset    Method   n   Historical test MRR   Epochs / checkpoint
  ---------- -------- --- --------------------- ---------------------
  Cora       NCN      5   0.848105 ± 0.006706   100 / best valid
  Cora       NCNC     5   0.843495 ± 0.006660   100 / best valid
  Cora       R-HSPE   5   0.610054 ± 0.083963   10 / final
  PubMed     NCN      5   0.930320 ± 0.001863   100 / best valid
  PubMed     NCNC     5   0.937093 ± 0.001874   100 / best valid
  PubMed     R-HSPE   5   0.856064 ± 0.021902   10 / final
  Citeseer   NCN      5   0.869390 ± 0.007841   100 / best valid
  Citeseer   NCNC     5   0.885873 ± 0.004042   100 / best valid
  Citeseer   R-HSPE   3   0.527320 ± 0.071749   10 / final

V17.3; identical frozen candidate population, unequal training budgets. NCN/NCNC are not equal-compute comparisons with the 10-epoch standalone R-HSPE setting. Plug-in evidence is separately reported in Table 3.

## 6.2 Integration with strong backbones

Table 3 contains the primary matched-budget evidence. At the fixed tenth epoch, NCNC improves from 0.679237 to 0.705090 on Cora and from 0.898667 to 0.905804 on PubMed. Mean paired MRR differences are 0.025853 and 0.007137, respectively. Every one of the five paired seeds is positive in both datasets. Median paired gains are 0.034156 and 0.007611. The positive Cora effect is variable across seeds; reporting its mean without its paired distribution would conceal that variation.

**Table 3. Frozen strong-backbone plug-in results on the historical test split**

  ------------------------------------------------------------------------------------------------
  Dataset        Method          MRR                   Hits@10               Hits@20
  -------------- --------------- --------------------- --------------------- ---------------------
  Cora           NCNC            0.679237 ± 0.052239   0.897533 ± 0.048933   0.987097 ± 0.009620

  Cora           NCNC + R-HSPE   0.705090 ± 0.040646   0.909677 ± 0.041802   0.989374 ± 0.006920

  Cora           NCNC + NULL75   0.677102 ± 0.053210   0.898672 ± 0.050251   0.987476 ± 0.009159

  Cora           NCN             0.714230 ± 0.045021   0.938899 ± 0.035838   0.999241 ± 0.001697

  Cora           NCN + R-HSPE    0.731171 ± 0.040107   0.949526 ± 0.026855   0.999241 ± 0.001697

  PubMed         NCNC            0.898667 ± 0.015801   0.998917 ± 0.000294   1.000000 ± 0.000000

  PubMed         NCNC + R-HSPE   0.905804 ± 0.013693   0.998962 ± 0.000342   1.000000 ± 0.000000

  PubMed         NCNC + NULL75   0.898600 ± 0.017778   0.998782 ± 0.000303   1.000000 ± 0.000000

  PubMed         NCN             0.900870 ± 0.015410   0.999458 ± 0.000202   1.000000 ± 0.000000

  PubMed         NCN + R-HSPE    0.907232 ± 0.012258   0.999413 ± 0.000202   1.000000 ± 0.000000
  ------------------------------------------------------------------------------------------------

V17.4 Phase B; final epoch 10; seeds 0--4; mean ± sample SD; 20 negatives per query. Stored historical metrics only; no test data were accessed during writing.

The same module also improves NCN. Cora MRR rises from 0.714230 to 0.731171, and PubMed rises from 0.900870 to 0.907232, with five positive paired seeds in each case. This supports compatibility with both evaluated hosts under the declared ten-epoch schedule. It does not imply improvement under every budget, initialization, or dataset. Historical parameter-matched NULL75 does not reproduce the NCNC gains: the plug-in exceeds it by 0.027988 on Cora and 0.007204 on PubMed, again with five positive seeds. Because NULL75 only learns a candidate-independent correction, this contrast cannot fully exclude active-capacity or optimization effects.

![](figures/figure3.png){width="6.1in"}

**Figure 3. Protocol-separated paired effects.** Upper panels show historical V17.4 final-ten-epoch test MRR for NCNC and its R-HSPE plug-in, with five paired seeds on each positive dataset and a separate validation-only Citeseer panel. Lower panels show the independent PAPER-SPRINT-01 final-five-epoch validation comparison, with three paired seeds. Lines join matching seeds; the final column reports within-seed differences. Scores from the two protocols are never pooled. The lower plug-in arm includes an additional constant slot for capacity matching.

## 6.3 Structural ablations

The frozen standalone controls do not isolate cardinality as the cause of improvement. On Cora, the count-matched arm reaches MRR 0.624237 versus 0.610054 for R-HSPE, and R-HSPE loses on all five paired seeds. On PubMed, the constant-set control reaches 0.857205 versus 0.856064, with only two R-HSPE wins. Table 4 preserves these unfavorable comparisons. Competitive constant tokens can retain explicit count context, so their success is consistent with a substantial contribution from counts or context frequency.

**Table 4. Frozen R-HSPE versus context controls**

  Dataset   Standalone arm   Historical test MRR
  --------- ---------------- ---------------------
  Cora      B0               0.465940 ± 0.129872
  Cora      R-HSPE           0.610054 ± 0.083963
  Cora      Count matched    0.624237 ± 0.085967
  PubMed    B0               0.843116 ± 0.012572
  PubMed    R-HSPE           0.856064 ± 0.021902
  PubMed    Constant set     0.857205 ± 0.025185

V17.2; final epoch 10; seeds 0--4. The exact rank-based module loses to the Cora count-matched arm and is near the PubMed constant-set arm. These are not matched ablations of the NCNC plug-in. Rank-removal and count-removal ablations on NCNC: NOT_AVAILABLE.

The earlier pre-rank HSPE validation screen includes scalar counts, count-matched capacity, constant sets, and a global size-label shuffle (Table S2). Those results concern absolute log-size descriptors and must not be relabeled as exact ablations of frozen R-HSPE. A rank-removal or count-removal intervention within the jointly trained NCNC plug-in is unavailable. The empirical interpretation remains context-driven with an unresolved size contribution. This limitation narrows mechanism claims while leaving the measured strong-host gains intact.

## 6.4 Across-dataset behavior

Table 5 makes the transfer boundary explicit. Citeseer NCNC validation MRR decreases from 0.857418 to 0.830039 at the fixed tenth epoch, a mean paired change of −0.027379 and zero wins among three seeds. The validation gate stops the strong-backbone test, so no Citeseer test result exists for that plug-in study. Positive standalone Citeseer results do not resolve this failure: they use a different host and training regime.

**Table 5. Dataset-specific NCNC plug-in behavior**

  ------------------------------------------------------------------------------------------------------
  Dataset / split              NCNC MRR              \+ R-HSPE MRR         ΔMRR           Wins
  ---------------------------- --------------------- --------------------- -------------- --------------
  Cora / Historical test       0.679237 ± 0.052239   0.705090 ± 0.040646   +0.025853      5/5

  PubMed / Historical test     0.898667 ± 0.015801   0.905804 ± 0.013693   +0.007137      5/5

  Citeseer / Validation only   0.857418 ± 0.006765   0.830039 ± 0.014543   -0.027379      0/3
  ------------------------------------------------------------------------------------------------------

V17.4; final epoch 10. Citeseer is a validation failure; its strong-backbone test was not run. Rows do not share a common evaluation split.

Seeds: Cora and PubMed 0--4; Citeseer 0--2.

The five-epoch factorial also gives negative Citeseer transfer relative to pure NCNC: B0 reaches 0.834970, B1 reaches 0.812826, and the joint B3 reaches 0.814433. Thus the adverse outcome is not confined to the historical tenth-epoch endpoint. This observation is descriptive, because the factorial changes capacity matching and numerical execution as well as budget. Differences in cardinality distributions may influence rank-based contexts, but no controlled distribution intervention identifies the reason for Citeseer's failure.

## 6.5 Parameter and runtime analysis

The module adds 75 declared parameters, equivalent to approximately 0.0090% and 0.0127% of the Cora and PubMed NCNC parameter counts. Table 6 reports measured arm costs rather than hypothetical module-only timing. On PubMed, mean training time increases from 11.633 to 13.325 seconds, and historical test scoring from 2.630 to 3.733 seconds. Peak training allocation also rises because candidate tokens and pooling buffers occupy memory. Small parameter count does not imply negligible structural preprocessing or inference cost.

**Table 6. Measured strong-backbone arm cost**

  ---------------------------------------------------------------------------------------------
  Dataset     Arm             Added params   Train seconds   Scoring seconds   Train peak MiB
  ----------- --------------- -------------- --------------- ----------------- ----------------
  Cora        NCNC            0              1.801           0.455             141.561

  Cora        NCNC + R-HSPE   75             1.609           0.549             174.644

  PubMed      NCNC            0              11.633          2.630             542.853

  PubMed      NCNC + R-HSPE   75             13.325          3.733             857.021
  ---------------------------------------------------------------------------------------------

V17.4 Phase B on Tesla V100; mean across seeds 0--4; training and historical test scoring exclude preprocessing. Counts are total model allocations, not isolated plugin memory. Preprocessing breakdown appears in Table S4; no cache-only storage bytes or per-query latency measurement exists.

The recorded Cora plug-in training mean is slightly lower than the baseline mean; this is an arm-level hardware measurement and is not evidence that adding the module accelerates training. Cora scoring is slower with the plug-in. Table S4 reports train/validation cache construction metadata. For PubMed, the scheduled training cache contains millions of candidate pairs and tokens. Storage and construction depend on the negative schedule and query population; they should be reported separately from a model's weight count. No isolated per-query latency or cache-storage measurement is available in the frozen table artifacts.

## 6.6 Complementarity and mechanism boundaries

The common-protocol factorial finds an exploratory PubMed combination lead. B3 reaches validation MRR 0.887415, compared with 0.881739 for B1 and 0.882803 for B2. All three paired seeds favor B3 over each single source. However, duplicated GRAPH features reach 0.890701 and beat B3 on every seed. The gain over single sources therefore does not establish uniquely complementary information between R-HSPE and GRAPH.

On Cora, B3 reaches 0.690277 versus 0.690288 for B1. The mean difference is slightly negative, so the predeclared cross-dataset promotion condition fails. Independent seeds and train-derived inner validation are consequently not run. Citeseer additionally fails to exceed the GRAPH single-source arm. Full CE, MRR, Hits@10, Hits@20, and AUC values for all factorial arms are in Table S1. Some shuffles improve CE while reducing ranking metrics; these effects are reported as metric-dependent behavior, not as evidence of stronger structural prediction.

The resulting mechanism decision is unresolved. The PubMed lead is preserved, but active-duplication controls and transfer do not support a confirmed combined contribution. The later topology study separately replicates GRAPH and MULT predictive signals within its surrogate protocol; these signals do not establish novel hypergraph mechanisms. Relation-focused CHRI, FCI, RCP, ERDR, MERI, GSIR, RER, and CRM investigations did not yield a validated second innovation. Their history informs selection-bias and novelty assessment, and is not pooled into this method's performance table.

![](figures/figure4.png){width="6.1in"}

**Figure 4. Exact unweighted projection boundary.** Graph A is the four-cycle $u$--$a$--$v$--$b$--$u$; Graph B adds $a$--$b$. Both yield the same complete unweighted raw-star two-section, and the candidate $u$--$v$ is absent in both original graphs. They have equal support count but different R-HSPE token counts. The weighted incidence Gram matrices differ, so this example makes no weighted-projection separation claim.

**Proposition.** The frozen R-HSPE context is not a function of the exact unweighted raw-star two-section alone across all training graphs.

**Proof.** For Graph A in Figure 4, all four active stars have size three. For Graph B, the stars centered at $u$ and $v$ have size three and those at $a$ and $b$ have size four. Both unweighted two-sections are $K_4$. For candidate $(u,v)$, both graphs have supports $\{a,b\}$, but enumeration gives $T_A=8$ and $T_B=18$. Equation (11) therefore contains different $\log(1+T)$ values. A residual head selecting that coordinate distinguishes the contexts while the unweighted projection is identical. The construction is checked programmatically against the frozen incidence and rank descriptor routines. This proves the stated representation boundary. It does not prove that a trained module realizes a predictive advantage. Moreover, the weighted incidence Gram differs, and both star families are deterministic functions of their different original training graphs. No extra information beyond the full original graph is established.

# 7 Discussion and limitations

## 7.1 What the evidence supports

The strongest empirical statement is a matched ten-epoch plug-in improvement over two established hosts on two citation datasets. The effect is present in all paired seeds and survives a constant-input parameter control in the NCNC setting. This result gives R-HSPE a useful role as a small context correction. The method's internal interpretation is less certain. Counts and constant sets remain competitive in standalone experiments, and the combination with GRAPH is not distinguished from duplicated active features. Predictive utility and a uniquely identified mechanism should therefore be assessed separately.

Training-relative ranks provide a clear mathematical interface for cardinality. Their bounds and ordering properties are verified, but the experiments do not isolate a causal benefit from this choice. The module also includes token/support counts that can be recovered from simpler incidence statistics. A claim that rank interactions explain the gain would require matched interventions beyond those available. We do not infer such a claim from the success of the complete module.

## 7.2 Transfer and structural information

Citeseer is a material limitation. Both the historical strong-host validation and the fixed five-epoch follow-up show negative transfer. A rank transform fitted within each training graph does not ensure that the meaning of ranked size pairs transfers across datasets. Candidate support density, frequency of empty contexts, host optimization, and incidence multiplicity can all change alongside the cardinality distribution. The present results identify failure, not its causal explanation.

The theory example separates a selected incidence context from a particular lossy unweighted projection. It does not separate R-HSPE from all weighted projections, all graph-derived structural features, or a sufficiently expressive model operating on the original graph. Raw stars are derived from that graph, so the module supplies an inductive bias and explicit summary rather than additional independently observed relations. Native hypergraph datasets would be needed to assess a broader information-source claim, but no such experiment is reported here.

## 7.3 Protocol scope and selection bias

The research history contains several budgets, hosts, and checkpoint rules. Standalone ten-epoch confirmation, hundred-epoch validation-selected anchors, ten-epoch matched plug-ins, and five-epoch factorials answer different questions. Their absolute scores cannot be collapsed into one ranking. The sampled 20-negative evaluation also limits interpretation: it does not approximate unrestricted all-node retrieval automatically, and high Hits@20 values are partly a consequence of the small candidate set.

Repeated use of the same validation population for many candidate designs introduces selection bias. Fresh seeds improve the assessment of initialization sensitivity but do not create a new independent dataset or remove validation selection. The factorial's conditional replication stage was not triggered, so it provides no new inner-validation evidence for the joint method. Historical test outputs can be documented, but the test population is not reopened for paper decisions. This manuscript is a usable evidence-grounded draft, not a declaration of submission readiness.

## 7.4 Novelty and implementation limits

Candidate-conditioned structure, cardinality normalization, invariant pooling, and residual decoding each have substantial prior precedent. The candidate contribution is their frozen incident-pair construction and its documented integration. The focused comparison identifies no exact joint collision in inspected sources, but it is not an exhaustive proof of priority. Close hypergraph-pair similarity methods remain relevant, and partially accessible motif literature limits fine-grained exclusion claims. GRAPH is classical projected topology; the available CHRI/HDP/CRM investigations do not support additional independent innovations.

The representation is intentionally compressed. It discards hyperedge IDs after enumeration, excludes overlap channels, and uses non-injective pooling. Effective capacity is smaller than the declared parameter count suggests because three input channels are zero. Large candidate caches can dominate resource costs. Runtime measurements depend on the V100 implementation and scheduled candidates; they are not hardware-independent scaling guarantees. The full preprocessing recipe for the original Cora archive and an isolated cache-storage profile remain documentation gaps.

# 8 Conclusion

R-HSPE adds a specified candidate-local incident-hyperedge-pair representation to a pairwise link predictor through a small zero-initialized residual. Its frozen implementation uses training-only cardinality ranks, invariant pooling, and explicit context counts, with 75 additional parameters. Historical matched-budget results show positive paired gains with NCNC and NCN on Cora and PubMed. Competitive simpler controls and negative Citeseer transfer limit claims about cardinality mechanisms and generalization. A later factorial preserves a PubMed combination signal but does not establish complementarity beyond duplicated topology. The method is best understood as a compact, dataset-dependent structural plug-in with a precisely documented information boundary.

# Appendix A Supplementary evidence

## A.1 Complete five-epoch factorial

**Table S1. Unified factorial and all controls --- Cora classification and ranking**

  -----------------------------------------------------------------------------------
  Arm               CE                    MRR                   AUC
  ----------------- --------------------- --------------------- ---------------------
  B0                0.763033 ± 0.050849   0.679604 ± 0.020801   0.857301 ± 0.010328

  B0_CAP            0.757957 ± 0.058312   0.680173 ± 0.018139   0.858276 ± 0.011629

  B1                0.697540 ± 0.086601   0.690288 ± 0.013031   0.868222 ± 0.018209

  B2                0.734925 ± 0.069107   0.684694 ± 0.020866   0.861992 ± 0.013994

  B3                0.681256 ± 0.090639   0.690277 ± 0.020003   0.868810 ± 0.019341

  D_RR              0.655319 ± 0.098291   0.690042 ± 0.024025   0.871476 ± 0.024213

  D_GG              0.713736 ± 0.078499   0.685059 ± 0.018757   0.863431 ± 0.014919

  S_R               0.683106 ± 0.082998   0.684419 ± 0.015907   0.862842 ± 0.020952

  S_G               0.680692 ± 0.088382   0.687724 ± 0.012749   0.866611 ± 0.019211

  S_RG              0.682800 ± 0.080932   0.685262 ± 0.009581   0.858144 ± 0.022326
  -----------------------------------------------------------------------------------

PAPER-SPRINT-01; validation only; final epoch 5; seeds 0--2; mean ± sample SD. B0 is pure NCNC. All other arms have two matched 75-parameter slots; B1=R+constant, B2=constant+GRAPH, B3=R+GRAPH. RR/GG duplicate active sources; S_R/S_G/S_RG shuffle candidate correspondence.

**Table S1 (continued). Cora hit rates**

  Arm      Hits@10               Hits@20
  -------- --------------------- ---------------------
  B0       0.868188 ± 0.015830   0.972117 ± 0.017562
  B0_CAP   0.869455 ± 0.017969   0.972117 ± 0.017562
  B1       0.887199 ± 0.021952   0.975919 ± 0.017562
  B2       0.879594 ± 0.023232   0.974651 ± 0.015367
  B3       0.889734 ± 0.023128   0.975919 ± 0.017562
  D_RR     0.892269 ± 0.024445   0.975919 ± 0.017562
  D_GG     0.883397 ± 0.019512   0.974651 ± 0.015367
  S_R      0.885932 ± 0.030180   0.974651 ± 0.015367
  S_G      0.884664 ± 0.024148   0.975919 ± 0.017562
  S_RG     0.875792 ± 0.038464   0.972117 ± 0.017562

PAPER-SPRINT-01; validation only; final epoch 5; seeds 0--2; mean ± sample SD. B0 is pure NCNC. All other arms have two matched 75-parameter slots; B1=R+constant, B2=constant+GRAPH, B3=R+GRAPH. RR/GG duplicate active sources; S_R/S_G/S_RG shuffle candidate correspondence.

**Table S1. Unified factorial and all controls --- PubMed classification and ranking**

  -----------------------------------------------------------------------------------
  Arm               CE                    MRR                   AUC
  ----------------- --------------------- --------------------- ---------------------
  B0                0.214411 ± 0.038859   0.857295 ± 0.025374   0.978405 ± 0.004685

  B0_CAP            0.226141 ± 0.053423   0.857101 ± 0.028914   0.978380 ± 0.005007

  B1                0.195476 ± 0.025326   0.881739 ± 0.017297   0.982214 ± 0.002943

  B2                0.199733 ± 0.012475   0.882803 ± 0.015887   0.982255 ± 0.003015

  B3                0.196372 ± 0.020071   0.887415 ± 0.015308   0.982761 ± 0.002590

  D_RR              0.197245 ± 0.014839   0.882780 ± 0.015458   0.982308 ± 0.002741

  D_GG              0.195964 ± 0.018393   0.890701 ± 0.014307   0.983170 ± 0.002660

  S_R               0.163934 ± 0.015077   0.859302 ± 0.021263   0.978587 ± 0.003577

  S_G               0.170241 ± 0.008877   0.875207 ± 0.020145   0.980926 ± 0.003307

  S_RG              0.156319 ± 0.019888   0.825808 ± 0.030175   0.973080 ± 0.005413
  -----------------------------------------------------------------------------------

PAPER-SPRINT-01; validation only; final epoch 5; seeds 0--2; mean ± sample SD. B0 is pure NCNC. All other arms have two matched 75-parameter slots; B1=R+constant, B2=constant+GRAPH, B3=R+GRAPH. RR/GG duplicate active sources; S_R/S_G/S_RG shuffle candidate correspondence.

**Table S1 (continued). PubMed hit rates**

  Arm      Hits@10               Hits@20
  -------- --------------------- ---------------------
  B0       0.998646 ± 0.000451   1.000000 ± 0.000000
  B0_CAP   0.998345 ± 0.000261   1.000000 ± 0.000000
  B1       0.998496 ± 0.000689   1.000000 ± 0.000000
  B2       0.998496 ± 0.000521   1.000000 ± 0.000000
  B3       0.998345 ± 0.001042   1.000000 ± 0.000000
  D_RR     0.998045 ± 0.000521   1.000000 ± 0.000000
  D_GG     0.998345 ± 0.000689   1.000000 ± 0.000000
  S_R      0.997744 ± 0.000451   1.000000 ± 0.000000
  S_G      0.998045 ± 0.000939   1.000000 ± 0.000000
  S_RG     0.997593 ± 0.000261   1.000000 ± 0.000000

PAPER-SPRINT-01; validation only; final epoch 5; seeds 0--2; mean ± sample SD. B0 is pure NCNC. All other arms have two matched 75-parameter slots; B1=R+constant, B2=constant+GRAPH, B3=R+GRAPH. RR/GG duplicate active sources; S_R/S_G/S_RG shuffle candidate correspondence.

**Table S1. Unified factorial and all controls --- Citeseer classification and ranking**

  -----------------------------------------------------------------------------------
  Arm               CE                    MRR                   AUC
  ----------------- --------------------- --------------------- ---------------------
  B0                0.552782 ± 0.080433   0.834970 ± 0.008201   0.971830 ± 0.004469

  B0_CAP            0.571564 ± 0.061367   0.837426 ± 0.021307   0.971972 ± 0.005382

  B1                0.325343 ± 0.027457   0.812826 ± 0.006906   0.967661 ± 0.007602

  B2                0.367969 ± 0.008617   0.823021 ± 0.006619   0.969399 ± 0.005756

  B3                0.338018 ± 0.085255   0.814433 ± 0.019307   0.964769 ± 0.012146

  D_RR              0.346071 ± 0.096151   0.804023 ± 0.016954   0.961806 ± 0.014120

  D_GG              0.352080 ± 0.012339   0.817984 ± 0.010848   0.967897 ± 0.007866

  S_R               0.292110 ± 0.031004   0.718903 ± 0.008743   0.949938 ± 0.006223

  S_G               0.299500 ± 0.045232   0.717367 ± 0.051775   0.949297 ± 0.016129

  S_RG              0.312442 ± 0.032708   0.600404 ± 0.071166   0.926571 ± 0.019712
  -----------------------------------------------------------------------------------

PAPER-SPRINT-01; validation only; final epoch 5; seeds 0--2; mean ± sample SD. B0 is pure NCNC. All other arms have two matched 75-parameter slots; B1=R+constant, B2=constant+GRAPH, B3=R+GRAPH. RR/GG duplicate active sources; S_R/S_G/S_RG shuffle candidate correspondence.

**Table S1 (continued). Citeseer hit rates**

  Arm      Hits@10               Hits@20
  -------- --------------------- ---------------------
  B0       0.998532 ± 0.002543   1.000000 ± 0.000000
  B0_CAP   0.997063 ± 0.002543   1.000000 ± 0.000000
  B1       0.997063 ± 0.005087   1.000000 ± 0.000000
  B2       0.998532 ± 0.002543   1.000000 ± 0.000000
  B3       0.995595 ± 0.007630   1.000000 ± 0.000000
  D_RR     0.988253 ± 0.016678   1.000000 ± 0.000000
  D_GG     0.995595 ± 0.007630   1.000000 ± 0.000000
  S_R      0.994126 ± 0.010174   1.000000 ± 0.000000
  S_G      0.994126 ± 0.006729   1.000000 ± 0.000000
  S_RG     0.995595 ± 0.004405   1.000000 ± 0.000000

PAPER-SPRINT-01; validation only; final epoch 5; seeds 0--2; mean ± sample SD. B0 is pure NCNC. All other arms have two matched 75-parameter slots; B1=R+constant, B2=constant+GRAPH, B3=R+GRAPH. RR/GG duplicate active sources; S_R/S_G/S_RG shuffle candidate correspondence.

## A.2 Historical mechanism diagnostics

**Table S2. Historical pre-rank HSPE mechanism screen**

  Dataset   Arm                      Validation MRR
  --------- ------------------------ ---------------------
  Cora      B0_BASELINE              0.445436 ± 0.128229
  Cora      C0_COUNT_LINEAR          0.562830 ± 0.085968
  Cora      C1_COUNT_PARAM_MATCHED   0.602389 ± 0.078817
  Cora      C2_CONSTANT_SET          0.593654 ± 0.083951
  Cora      C3_GLOBAL_SIZE_SHUFFLE   0.624662 ± 0.072334
  Cora      H1_HSPE_REAL             0.574488 ± 0.056906
  PubMed    B0_BASELINE              0.850158 ± 0.010774
  PubMed    C0_COUNT_LINEAR          0.858215 ± 0.012414
  PubMed    C1_COUNT_PARAM_MATCHED   0.863089 ± 0.018349
  PubMed    C2_CONSTANT_SET          0.865765 ± 0.019460
  PubMed    C3_GLOBAL_SIZE_SHUFFLE   0.863113 ± 0.023673
  PubMed    H1_HSPE_REAL             0.863283 ± 0.019333

V17.1 Phase A; absolute log-size descriptors, not frozen R-HSPE. Seeds 0--4, final epoch 10. No causal decomposition is inferred from these diagnostics.

## A.3 Prior-art comparison and novelty risks

**Table S3. Novelty-risk comparison**

  ----------------------------------------------------------------------------------------------------------------------------------------------------------------------
  Component                Evidence / prior               Overlap                                    Claim boundary
  ------------------------ ------------------------------ ------------------------------------------ -------------------------------------------------------------------
  Local heuristics         Adamic--Adar; Zhou et al.      Shared support and degree weighting        Classic statistics; no first-use claim

  Candidate decoding       SEAL; NCN/NCNC                 Query-specific structural input            Candidate conditioning is established

  Incidence encoders       HGNN; HNHN                     Incidence and cardinality normalization    Different representation unit, not new incidence learning

  Hyperedge-pair context   CCLPH                          Incident intersections and size products   Close overlap; analytic community scorer

  Higher-order motifs      Antelmi et al.                 Hyperedge correlation patterns             Different prediction task; fine-grained overlap partly unresolved

  Invariant aggregation    Deep Sets                      Shared encoder and pooling                 Standard architectural ingredient

  Size ranks               Frozen R-HSPE implementation   Training ECDF on effective cardinalities   Distinct construction; causal gain unestablished

  Residual integration     Frozen strong-host adapter     Zero-initialized scalar addition           Implementation contribution within one method

  GRAPH/MULT/HDP           V27--V29 and sprint controls   Topology and multiplicity features         No validated additional innovation
  ----------------------------------------------------------------------------------------------------------------------------------------------------------------------

Primary references are verified in references.bib. The historical focused novelty matrix contains partially accessible sources. Absence of an exact collision in that scope is not an exhaustive priority proof.

## A.4 Preprocessing metadata

**Table S4. Feature preprocessing metadata**

  Dataset   Cache split   Unique pairs   Tokens    Build seconds
  --------- ------------- -------------- --------- ---------------------
  Cora      train         427025         600830    4.357382041867822
  Cora      valid         5523           12666     0.43939773505553603
  PubMed    train         3769128        7397361   34.30962851829827
  PubMed    valid         46534          323939    1.591807457152754

V17.4 feature-cache metadata; train cache contains all scheduled candidates. Times are recorded wall time for feature construction, not per-query scoring latency. NOT_REPORTED is retained where the metadata lacks a field.

## A.5 Frozen strong-backbone settings

**Table S5. Dataset-specific frozen strong-host settings**

  Setting             Cora     PubMed   Citeseer
  ------------------- -------- -------- ----------
  xdp                 0.7      0.3      0.4
  taildrop            0.3      0.0      0.0
  pt                  0.75     0.5      0.75
  pre_edp             0.4      0.0      0.0
  predictor_dropout   0.05     0.05     0.55
  gnn_dropout         0.05     0.1      0.75
  probscale           4.3      5.3      6.5
  proboffset          2.8      0.5      4.4
  alpha               1.0      0.3      0.4
  gnn_lr              0.0043   0.0097   0.0085
  predictor_lr        0.0024   0.002    0.0078
  batch               1152     2048     384
  twolayerlin         False    False    True

V17.4 official host settings; the five-epoch factorial retains these configurations and changes only its predeclared capacity/feature interfaces, budget, and deterministic numerical backend. Hidden width 256, one pure-GCN layer, three predictor layers, two Adam parameter groups, weight decay zero.

## A.6 Evidence provenance and unavailable interventions

All numerical tables are assembled from stored scalar experiment outputs and metadata. The accompanying source-to-claim registry records source hashes and locators for each experimental metric, including its seed population and checkpoint rule. The numerical audit recomputes aggregate means, sample standard deviations, and paired differences. The protocol labels distinguish historical test reporting from current validation-only investigation. New training, test candidate loading, and historical artifact modification are absent from manuscript production.

An exact NCNC plug-in ablation removing only ranks, one pooling operation, or the count channels is not available. The earlier size/global-shuffle diagnostics and later whole-candidate shuffles answer different questions. They are retained with their actual scope. Feature construction timing is recorded for cached candidate populations; isolated per-query latency and storage bytes are not reported. The future-extension document is kept outside evaluated results and does not add current method contributions.

# References {#references .unnumbered}

:::::::::::: {#refs .references .csl-bib-body .hanging-indent}
::: {#ref-adamic2003 .csl-entry}
Adamic, Lada A., and Eytan Adar. 2003. "Friends and Neighbors on the Web." *Social Networks* 25 (3): 211--30. <https://doi.org/10.1016/S0378-8733(03)00009-1>.
:::

::: {#ref-motif2025 .csl-entry}
Antelmi, Alessia, Gennaro Cordasco, Daniele De Vinco, Valerio Di Pasquale, Mirko Polato, and Carmine Spagnuolo. 2025. "Hypergraph Motif Representation Learning." *Proceedings of the 31st ACM SIGKDD Conference on Knowledge Discovery and Data Mining v.1*, 13--24. <https://doi.org/10.1145/3690624.3709274>.
:::

::: {#ref-hnhn2020 .csl-entry}
Dong, Yihe, Will Sawin, and Yoshua Bengio. 2020. "HNHN: Hypergraph Networks with Hyperedge Neurons." *Graph Representation Learning and Beyond Workshop at ICML*. <https://arxiv.org/abs/2006.12278>.
:::

::: {#ref-hgnn2019 .csl-entry}
Feng, Yifan, Haoxuan You, Zizhao Zhang, Rongrong Ji, and Yue Gao. 2019. "Hypergraph Neural Networks." *Proceedings of the AAAI Conference on Artificial Intelligence* 33: 3558--65. <https://doi.org/10.1609/aaai.v33i01.33013558>.
:::

::: {#ref-cclph2026 .csl-entry}
Nandini, Y. V., T. Jaya Lakshmi, Murali Krishna Enduri, and Bhaskar Biswas. 2026. "CCLPH: Community-Centric Approach to Link Prediction in Hyper Complex Networks." *Scientific Reports* 16: 20107. <https://doi.org/10.1038/s41598-026-45116-w>.
:::

::: {#ref-ncnc2024 .csl-entry}
Wang, Xiyuan, Haotong Yang, and Muhan Zhang. 2024. "Neural Common Neighbor with Completion for Link Prediction." *International Conference on Learning Representations*. <https://proceedings.iclr.cc/paper_files/paper/2024/hash/3efb4bdc6bfe13e1ff95b4407c37961d-Abstract-Conference.html>.
:::

::: {#ref-deepsets2017 .csl-entry}
Zaheer, Manzil, Satwik Kottur, Siamak Ravanbakhsh, Barnabas Póczos, Ruslan Salakhutdinov, and Alexander J. Smola. 2017. "Deep Sets." *Advances in Neural Information Processing Systems* 30. <https://proceedings.neurips.cc/paper_files/paper/2017/hash/f22e4747da1aa27e363d86d40ff442fe-Abstract.html>.
:::

::: {#ref-seal2018 .csl-entry}
Zhang, Muhan, and Yixin Chen. 2018. "Link Prediction Based on Graph Neural Networks." *Advances in Neural Information Processing Systems* 31. <https://proceedings.neurips.cc/paper_files/paper/2018/hash/53f0d7c537d99b3824f0f99d62ea2428-Abstract.html>.
:::

::: {#ref-zhou2009 .csl-entry}
Zhou, Tao, Linyuan Lü, and Yi-Cheng Zhang. 2009. "Predicting Missing Links via Local Information." *The European Physical Journal B* 71: 623--30. <https://doi.org/10.1140/epjb/e2009-00335-8>.
:::
::::::::::::


# Reserved extension appendix — not evaluated

**FUTURE_WORK / NOT_IMPLEMENTED / NO_EMPIRICAL_EVIDENCE**

## Innovation 2 placeholder

No validated method or result is claimed. See FUTURE_EXTENSION_PLAN.md.

## Innovation 3 placeholder

No validated method or result is claimed. See FUTURE_EXTENSION_PLAN.md.
