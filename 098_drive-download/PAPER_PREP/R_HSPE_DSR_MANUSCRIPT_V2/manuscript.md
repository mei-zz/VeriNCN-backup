# Dynamic Structural Routing with Hyperedge-Pair Context for Link Prediction

*Working title; title selection remains open*

# Abstract

Local structural features are usually combined with fixed rules, even when their usefulness may differ by candidate. We study two related components for pairwise link prediction. R-HSPE encodes a candidate's incident-hyperedge-pair context with training-derived cardinality ranks and a small residual head. Dynamic Structural Routing (DSR) adds a candidate-conditioned softmax over three structural residual experts: R-HSPE, projected GRAPH statistics, and a path-branch descriptor. Only the residual experts are routed; the NCNC backbone remains unchanged. In the frozen ten-epoch historical protocol, R-HSPE improves NCNC MRR by 0.025853 on Cora and 0.007137 on PubMed, with positive paired differences on all five seeds for each dataset. In the separate validation-only V32 five-epoch protocol, DSR improves PubMed MRR over a fixed equal-weight R/G/P blend by 0.004410 on new seeds 3--7 (4/5 wins). The executed repeated-GRAPH control is a different arm: DSR's PubMed difference is −0.001378 (2/5), so the fixed-mixture result is not a replicated gain over repeated GRAPH. Cora evidence is weak; Citeseer shows a small transfer signal against NCNC (+0.006629, 2/3). These results support DSR as a provisional integration architecture with dataset-dependent performance, while its mechanism, effective-capacity advantage, and novelty remain unresolved.

**Keywords:** pairwise link prediction; hypergraph context; candidate-conditioned decoding; structural mixture; validation controls.

# 1 Introduction

Link prediction systems often rely on shared-neighbor counts and other fixed local summaries. Such statistics are useful, but compress away how supporting incidence is arranged around a candidate. Separately, predictors commonly combine structural sources with fixed weights even though their usefulness may vary from pair to pair. These two limitations motivate the evaluated method components in this manuscript.

**Problem 1: shared-neighbor counts omit incidence organization.** A support vertex can connect to each endpoint through multiple incident hyperedges. Counting the support once does not encode the multiplicity or size context of those endpoint-side hyperedge pairs. We address this representation gap with R-HSPE, which encodes a candidate-local multiset of incident-hyperedge pairs, calibrates cardinality with a training-only empirical rank, and adds a zero-initialized scalar residual. Raw-star hyperedges are derived from the visible training graph; this is a different structural representation of existing graph information, not an additional observed hypergraph source.

**Problem 2: fixed fusion cannot condition structural contributions on the candidate.** A candidate may have dense projected support, informative path branches, rich R-HSPE tokens, or sparse context. A fixed additive fusion applies the same structural mixture to all pairs. DSR uses a small symmetric state computed from target-masked training-visible structure to produce candidate-specific soft mixture weights over R-HSPE, projected GRAPH, and path-based residuals. The router may assign different weights to different candidates; the results do not establish that any candidate requires a particular source or that the weights are causal explanations.

We separate the frozen ten-epoch historical R-HSPE plug-in evidence from the V32 five-epoch validation-only DSR study. Their checkpoint budgets and purposes differ, so scores are not pooled. Earlier matched evaluations show positive R-HSPE integration with NCN and NCNC on Cora and PubMed. A separate common-protocol factorial did not distinguish the R-HSPE/GRAPH combination from a duplicated-graph control. V32 then tested candidate routing with fixed-mixture, global-mixture, repeated-source, shuffled-context, and zero-context controls. Its corrected arm mapping matters: the independent PubMed +0.00441 result is against fixed equal-weight R/G/P (A4); the actual repeated-GRAPH arm is A7, against which those independent seeds yield −0.00138 MRR (2/5 wins).

We make three contributions:

1.  We introduce R-HSPE, a lightweight candidate-specific incident-hyperedge-pair representation using training-relative cardinality ranks, invariant pooling, explicit counts, and residual integration.
2.  We introduce DSR, a candidate-adaptive soft-routing architecture over hyperedge-pair, projected-graph, and path-based structural residuals.
3.  We report controlled validation, independent-seed, inner-split, transfer, and negative-control evidence that separates measured predictive gains from stronger controls and mechanism claims.

The clearest DSR result is a replicated PubMed MRR improvement over a fixed equal-weight multi-source blend. DSR does not show a replicated PubMed improvement over the executed triple-GRAPH routed control. Its Cora results are small; the Citeseer validation signal is exploratory. We present DSR as a provisional architecture-level integration contribution with dataset-dependent evidence, not as a fully proven routing mechanism, universal method, or state-of-the-art claim.

# 2 Related work

## 2.1 Local graph structure and candidate-conditioned prediction

Common neighbors, Adamic--Adar, and resource-allocation scores summarize local pairwise structure with different degree weighting ([Adamic and Adar 2003](#ref-adamic2003); [Zhou et al. 2009](#ref-zhou2009)). Their relevance here is the choice of structural support and its compression. SEAL learns from a local subgraph around each candidate ([Zhang and Chen 2018](#ref-seal2018)), establishing that query-specific structure can be an input to a neural scorer. NCN pools common-neighbor representations after message passing, and NCNC addresses missing common-neighbor structure through completion ([Wang et al. 2024](#ref-ncnc2024)). Candidate conditioning and learned structural pooling are therefore established components. R-HSPE changes the aggregation unit to a multiset of incident-hyperedge pairs, while retaining an existing host predictor.

## 2.2 Hypergraph representations and prediction targets

HGNN uses incidence-based convolution for representation learning ([Feng et al. 2019](#ref-hgnn2019)). HNHN introduces vertex and hyperedge neurons together with adjustable normalization for hyperedge cardinality and vertex degree ([Dong et al. 2020](#ref-hnhn2020)). These works establish both incidence-based neural processing and the importance of cardinality in normalization. Their primary cited tasks concern node representation or classification; they should not be described as direct evaluations of the pairwise residual studied here. Predicting a new multi-node hyperedge is also a different task from predicting a graph edge with hypergraph context. Our experiments address the latter and do not establish performance on arbitrary native hyperedge prediction.

## 2.3 Incident context and higher-order motifs

CCLPH uses community-conditioned hypergraph similarity, including incident-hyperedge intersections and size terms for two-node candidates ([Nandini et al. 2026](#ref-cclph2026)). It is a close conceptual precedent: candidate-local hyperedge context and cardinality interactions cannot be claimed as new categories. Hypergraph Motif Representation Learning formalizes h-motif prediction and combines hypergraph and graph convolutions to model correlations among hyperedges ([Antelmi et al. 2025](#ref-motif2025)). This supports a broader precedent for learning higher-order incidence patterns, although the reported target differs from a two-node residual scorer. The present comparison concerns the frozen joint implementation; accessible descriptions do not establish priority for every ingredient.

## 2.4 Invariant encoders and small structural additions

Shared element encoders and invariant aggregation are established by Deep Sets ([Zaheer et al. 2017](#ref-deepsets2017)). R-HSPE uses a small affine/ReLU encoder with mean and max pooling; it introduces no new general theorem for set encoding. Cardinality ranks are likewise a concrete transformation, not evidence that the module is universally scale-invariant. The architectural distinction is the specified combination of candidate-local incident-pair tokens, training-only rank calibration, explicit counts, and residual decoding. A capacity control with constant input tests a limited alternative explanation, while duplicated active features provide a stronger comparison for combined modules. Table S3 records these novelty risks and the limits of the available comparisons.

## 2.5 Mixture-of-experts and gated integration

Softmax gating over expert outputs is an established mixture-of-experts design. Early work trained separate expert networks and input-dependent mixture coefficients; later formulations made both gating and experts explicit components of a probabilistic architecture ([Jacobs et al. 1991](#ref-jacobs1991); [Jordan and Jacobs 1994](#ref-jordan1994)). DSR does not claim the general gating operation, softmax mixture, or expert abstraction as novel. It applies this established pattern to three specified structural residuals using a compact candidate state and evaluates it with fixed-mixture, global-gate, repeated-GRAPH, shuffled-context, and zero-context controls. Predictive differences do not alone establish that candidate-conditioned routing caused the gain.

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

## 4.7 Dynamic Structural Routing

DSR augments the NCNC host with three candidate-specific residual experts. The host score is retained unchanged; only the structural residuals are mixed. In V32, each expert has 75 declared parameters and the router has 83, for 308 added parameters in A6.

### 4.7.1 Structural experts

Let $\Delta_R(u,v)$ be the unchanged R-HSPE residual from Sections 4.1--4.5. The GRAPH branch uses two candidate-masked features from the unweighted two-section $P$: $\mathbf g(u,v)=[\log(1+CN_P(u,v)), CN_P(u,v)/\max(\min(d_u^P,d_v^P),1)]$, where $CN_P$ is the shared-neighbor count in the raw-star projection and $d_u^P,d_v^P$ are endpoint degrees in that same target-masked projection. A learned 75-parameter adapter maps this vector to $\Delta_G(u,v)$.

The path expert uses the fixed V30B path-branch dispersion (PBD) descriptor. On the candidate-masked training-visible graph, enumerate every valid simple three-hop path $u\to a\to b\to v$ with all four vertices distinct. Let $c_u[a]$ count paths by first branch and $c_v[b]$ count them by last branch. Define $P_3=\sum_a c_u[a]=\sum_b c_v[b]$, $D_u=P_3^2/\sum_a c_u[a]^2$, and $D_v=P_3^2/\sum_b c_v[b]^2$, with both zero when $P_3=0$. The symmetric feature is $\mathbf p(u,v)=[\log(1+(D_u+D_v)/2),\log(1+|D_u-D_v|)]$. A 75-parameter adapter maps it to $\Delta_P(u,v)$. The effective branch count is an inverse-Simpson/Hill order-2 quantity, an established concentration/diversity statistic ([Hill 1973](#ref-hill1973)); we do not claim that statistic alone as a new algorithm.

For G and P, the two standardized scalar inputs populate the first two positions of a six-dimensional zero vector. A shared 6-to-8 affine/ReLU encoder supplies the same embedding to mean and max positions; two count positions are zero and an 18-to-1 residual head completes the 75-parameter slot. The R expert uses frozen R-HSPE token encoding and pooling.

### 4.7.2 Candidate structural state

For each pair construct the symmetric six-coordinate state $$\mathbf c_{uv}=[\log(1+T_{uv}),\log(1+S_{uv}),\log(1+P_3),\log(1+P_4),\log(1+d_u+d_v),\log(1+|d_u-d_v|)]\in\mathbb R^6,\qquad (12)$$ where $T_{uv}$ and $S_{uv}$ are R-HSPE token/support counts, $P_3$ and $P_4$ are exact static three- and four-hop path counts, and $d_u,d_v$ are degrees in the candidate-masked training-visible graph. A training-positive target edge is removed before these candidate features are computed. Validation candidates use only the visible training graph. Each coordinate is standardized using that seed's actual training-candidate occurrence schedule; validation labels are not router inputs.

### 4.7.3 Candidate-adaptive router

The router $g_\phi$ is a two-layer MLP, $6\to8\to3$, with ReLU then softmax. It has $(6\cdot8+8)+(8\cdot3+3)=83$ parameters. For candidate $(u,v)$, $$\boldsymbol\alpha_{uv}=\operatorname{softmax}(g_\phi(\mathbf c_{uv})),\quad \alpha_R+\alpha_G+\alpha_P=1,\qquad (13)$$ so the output is a continuous mixture, not a discrete expert choice.

### 4.7.4 Routed residual score

The final logit is $$s(u,v)=s_{\mathrm{NCNC}}(u,v)+\alpha_R(u,v)\Delta_R(u,v)+\alpha_G(u,v)\Delta_G(u,v)+\alpha_P(u,v)\Delta_P(u,v).\qquad (14)$$ The NCNC backbone is not routed, gated, or replaced. All three expert outputs are combined by their candidate-specific softmax weights.

### 4.7.5 Initialization, symmetry, and masking

The final router layer is zero-initialized, giving initial weights $(1/3,1/3,1/3)$. Each expert residual head is zero-initialized. The V32 audit confirms that the initial complete score equals NCNC exactly. All router features are endpoint-symmetric and target-masked; the router and complete score passed endpoint-swap checks. Normalization uses training occurrences only. The frozen R-HSPE definition and historical results are unchanged.

### 4.7.6 Parameter count and computation

A6 adds 225 expert parameters and 83 router parameters (308 total). Comparison arms A4--A10 also carry 308 *declared* parameters, but A4 has an 83-parameter disconnected pad and A5 has 80 disconnected pad parameters in addition to three global logits. Their nominal parameter counts are not effective-capacity matches. The GRAPH branch computes candidate-local projected common-neighbor features. PBD enumerates valid simple three-hop paths; uncached work scales with the number of enumerated paths. V32 caches candidate features for training. The final evidence bundle does not isolate path-cache construction time or per-candidate inference latency. Job-level runtime and peak GPU memory appear in Table S8.

![](figures/figure5.png){width="6.5in"}

**Figure 5. Dynamic Structural Routing.** Candidate-masked, training-visible structure supplies fixed R-HSPE, GRAPH, and PBD features to three learned residual experts. A symmetric six-value candidate state drives an 83-parameter router and softmax weights that sum to one. Their weighted residual is added to the unchanged NCNC host score; no discrete expert is selected.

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

## 5.5 V32 DSR validation protocol and controls

V32 used a common five-epoch, final-checkpoint validation protocol on Cora and PubMed. Phase A used paired seeds 0--2 for A0--A10. Phase B used new seeds 3--7 on A4, A5, A6, A7, A9, and the strongest selected single expert for each dataset (A1 for Cora, A3 for PubMed). It reused the same validation candidates, so Phase B changes initialization and training randomness rather than the graph or validation population. Citeseer transfer used seeds 0--2 on A0, A1, A2, A4, A6, A7. One PubMed inner validation split derived from original training positives used seeds 0--2 on A4, A6, A7, A9. Every checkpoint is the final epoch; no best-validation checkpoint was selected.

A0 is NCNC; A1--A3 add one R, GRAPH, or PBD expert. A4 is an equal 1/3 R/G/P blend; A5 learns three global mixture logits; A6 is the candidate router; A7 routes among three independently initialized GRAPH experts; A8 routes among three R-HSPE experts; A9 uses a stratified candidate-context correspondence shuffle; A10 receives a zero router state. A4/A5 are nominally parameter-matched with disconnected pads; their pads received no gradients, so the match is not effective-capacity equality.

Validation MRR is primary. CE, Hits@10, Hits@20, and AUC are secondary. Paired differences are recomputed within seeds; "wins" count positive MRR differences. These are descriptive small-sample estimates, not significance tests. All V32 phases are validation-only; no test graph, labels, or candidates were opened. Full per-seed results are retained in `audit_sources/DSR_V32/` and `tables/dsr_per_seed_contrasts.csv`.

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

## 6.7 Dynamic Structural Routing (V32)

Table 7 separates the fixed equal-weight mixture (A4), global mixture (A5), true repeated-GRAPH routed control (A7), and context-shuffle control (A9). Phase B uses new seeds 3--7 but reuses the Phase A validation populations. This arm mapping changes the headline interpretation: PubMed A6 exceeds A4 by +0.004410 MRR on 4/5 seeds but is below A7 by −0.001378 MRR on 2/5. Thus +0.00441 is a replicated gain over fixed equal-weight fusion, not over repeated GRAPH.

On Cora, Phase B differences are +0.000463 (2/5) against A4 and +0.001905 (3/5) against A7; this is small and mixed evidence. Against the global mixture A5, PubMed Phase B gives +0.004413 (4/5), but A5's nominal parameter count includes 80 disconnected parameters. A6 exceeds shuffled-context A9 on PubMed by +0.001186 (5/5), while Cora is essentially tied (+0.000005, 3/5). These controls add context but do not prove causality.

**Table 7. Dynamic structural routing and matched validation controls**

  ------------------------------------------------------------------------------------------------------------------------------------------------------------------------
  Dataset   Phase                         A6 MRR mean ± SD       Δ vs A4 fixed mixture      Δ vs A7 repeated GRAPH      Δ vs A5 global mixture             Δ vs A9 shuffle
  --------- ------------------------ --------------------- --------------------------- --------------------------- --------------------------- ---------------------------
  Cora      Phase A, seeds 0-2         0.688932 ± 0.014257   +0.000321 ± 0.002070; 2/3   -0.001379 ± 0.003796; 1/3   +0.000062 ± 0.002026; 1/3   +0.000000 ± 0.000000; 0/3

  Pubmed    Phase A, seeds 0-2         0.889506 ± 0.013766   +0.002551 ± 0.003324; 2/3   +0.001726 ± 0.002709; 2/3   +0.003630 ± 0.002296; 3/3   +0.000949 ± 0.000967; 3/3

  Cora      Phase B, new seeds 3-7     0.685310 ± 0.019786   +0.000463 ± 0.002371; 2/5   +0.001905 ± 0.004068; 3/5   +0.000461 ± 0.002278; 2/5   +0.000005 ± 0.001345; 3/5

  Pubmed    Phase B, new seeds 3-7     0.866148 ± 0.033138   +0.004410 ± 0.004541; 4/5   -0.001378 ± 0.003107; 2/5   +0.004413 ± 0.003497; 4/5   +0.001186 ± 0.000802; 5/5
  ------------------------------------------------------------------------------------------------------------------------------------------------------------------------

ΔMRR is paired A6 minus comparator. A4 is fixed equal-weight R/G/P; A5 learns candidate-independent global weights; A7 routes among three independently initialized GRAPH experts; A9 shuffles candidate context. A4/A5 declared parameter counts include disconnected pads. Means and sample SDs are seed-level; all rows are validation-only.

The PubMed inner split yields A6−A4 +0.001324 (2/3), A6−A7 +0.001616 (3/3), and A6−A9 +0.000315 (2/3). This single train-derived split is exploratory. Citeseer validation transfer gives A6−NCNC +0.006629 MRR (SD 0.015091; 2/3), with per-seed differences −0.010675, +0.017063, and +0.013497. In V32, A6 is +0.027821 MRR above R-only A1, while A1 is −0.021192 below NCNC on average. Relative to the earlier V17.4 negative Citeseer result (−0.027379, 0/3 under a different protocol), V32 may partially mitigate the observed pattern; it does not solve Citeseer transfer or establish stable transfer.

A6 router collapse was false on Cora and PubMed. Router weights vary across R-token and P3 subgroups, with a stronger R allocation in positive-context groups on PubMed. These retrospective strata describe routing behavior; they do not identify causal expert specialization. Table S7 reports their means and quantiles. The A9 shuffle changed 77.40% of Cora and 71.70% of PubMed validation context rows; this describes how often features changed, not causal-control power by itself.

The corrected V32 evidence supports a provisional PubMed predictive signal against fixed equal-weight fusion. The positive contrast does not reproduce against the executed triple-GRAPH routed control, leaving the routing mechanism exploratory. Nominal parameter equality also leaves effective-capacity and optimization explanations open.

# 7 Discussion and limitations

## 7.1 What the evidence supports

The strongest historical R-HSPE evidence is a matched ten-epoch plug-in improvement over NCN and NCNC on Cora and PubMed, with positive paired differences across five seeds per dataset. This supports a useful structural residual under the stated V17.4 protocol. It does not isolate cardinality ranks as the cause, and standalone count/constant-set controls remain competitive.

DSR adds an adaptive integration architecture over R-HSPE, GRAPH, and path residuals. Its clearest independent-seed result is a PubMed MRR gain over the fixed equal-weight R/G/P control. The executed A7 repeated-GRAPH comparison differs: +0.001726 in Phase A (2/3) but −0.001378 in Phase B (2/5). The +0.004410 result is therefore not described as repeated-GRAPH replication. DSR is performance-supported against fixed fusion; superiority over active duplicated GRAPH and the mechanism remain exploratory.

The router is noncollapsed and assigns context-dependent weights, but those weights are not causal explanations. A4/A5 nominal capacity includes disconnected parameters, and candidate routing changes the function class as well as its inputs. Effective-capacity and optimization explanations remain open.

## 7.2 Transfer and structural information

Citeseer is a material limitation. Both the historical strong-host validation and the fixed five-epoch follow-up show negative transfer. A rank transform fitted within each training graph does not ensure that the meaning of ranked size pairs transfers across datasets. Candidate support density, frequency of empty contexts, host optimization, and incidence multiplicity can all change alongside the cardinality distribution. The present results identify failure, not its causal explanation.

DSR gives a small positive Citeseer validation difference over NCNC on 2/3 seeds, but mixed outcomes and the earlier protocol-specific adverse result preclude a stable transfer claim. This is a preliminary signal, not evidence that routing solves negative transfer.

The theory example separates a selected incidence context from a particular lossy unweighted projection. It does not separate R-HSPE from all weighted projections, all graph-derived structural features, or a sufficiently expressive model operating on the original graph. Raw stars are derived from that graph, so the module supplies an inductive bias and explicit summary rather than additional independently observed relations. Native hypergraph datasets would be needed to assess a broader information-source claim, but no such experiment is reported here.

## 7.3 Protocol scope and selection bias

The research history contains several budgets, hosts, and checkpoint rules. Standalone ten-epoch confirmation, hundred-epoch validation-selected anchors, ten-epoch matched plug-ins, and five-epoch factorials answer different questions. Their absolute scores cannot be collapsed into one ranking. The sampled 20-negative evaluation also limits interpretation: it does not approximate unrestricted all-node retrieval automatically, and high Hits@20 values are partly a consequence of the small candidate set.

V32 seeds 3--7 use the same validation candidates as Phase A. They assess new initializations and training paths, not a fresh graph. The inner split is derived from training positives and covers one dataset/split.

Repeated use of the same validation population for many candidate designs introduces selection bias. Fresh seeds improve the assessment of initialization sensitivity but do not create a new independent dataset or remove validation selection. The factorial's conditional replication stage was not triggered, so it provides no new inner-validation evidence for the joint method. Historical test outputs can be documented, but the test population is not reopened for paper decisions. This manuscript is a usable evidence-grounded draft, not a declaration of submission readiness.

## 7.4 Novelty and implementation limits

Mixture-of-experts and softmax gating are established methods ([Jacobs et al. 1991](#ref-jacobs1991); [Jordan and Jacobs 1994](#ref-jordan1994)); candidate-conditioned structure, cardinality normalization, invariant pooling, and residual decoding also have substantial precedent. PBD's effective branch count is the inverse-Simpson/Hill order-2 statistic ([Hill 1973](#ref-hill1973)), not a new diversity measure. The candidate contribution is their frozen incident-pair construction and its documented integration. The focused comparison identifies no exact joint collision in inspected sources, but it is not an exhaustive proof of priority. Close hypergraph-pair similarity methods remain relevant, and partially accessible motif literature limits fine-grained exclusion claims. GRAPH is classical projected topology; the available CHRI/HDP/CRM investigations do not support additional independent innovations.

The representation is intentionally compressed. It discards hyperedge IDs after enumeration, excludes overlap channels, and uses non-injective pooling. Effective capacity is smaller than the declared parameter count suggests because three input channels are zero. Large candidate caches can dominate resource costs. Runtime measurements depend on the V100 implementation and scheduled candidates; they are not hardware-independent scaling guarantees. The full preprocessing recipe for the original Cora archive and an isolated cache-storage profile remain documentation gaps.

## 7.5 Manuscript contribution status

**Innovation 1 --- R-HSPE: FROZEN.** Implementation, historical results, and claim boundary were not changed by V32 or this manuscript update.

**Innovation 2 --- DSR: PROVISIONAL / PERFORMANCE-SUPPORTED.** The PubMed gain over fixed equal-weight fusion reproduces on seeds 3--7; the actual repeated-GRAPH contrast does not.

**Mechanism 2: PARTIALLY RESOLVED / EXPLORATORY.** Router diagnostics show noncollapsed, context-varying behavior, but capacity, duplicated-source, validation reuse, and function-class concerns remain.

**Innovation 3: NOT YET DEFINED.** It is outside the current contribution list.

# 8 Conclusion

This manuscript presents two related components for pairwise link prediction. R-HSPE is a frozen candidate-local incident-hyperedge-pair residual whose historical ten-epoch NCN/NCNC plug-in results improve MRR on Cora and PubMed under the matched V17.4 protocol. DSR adds a candidate-conditioned softmax mixture over R-HSPE, projected GRAPH, and PBD residuals while leaving NCNC unchanged. V32 supports an independent PubMed MRR gain over a fixed equal-weight blend, but the gain does not reproduce against the executed repeated-GRAPH routed control. Cora evidence is weak, Citeseer transfer is a small validation signal, and router weights are not causal explanations. We present DSR as a provisional integration contribution with dataset-dependent evidence, not a fully validated mechanism or a novelty claim inferred from performance. R-HSPE remains frozen; Innovation 3 is future work and is not included in the contributions.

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

## A.7 DSR full validation metrics

Table S6 lists CE, MRR, Hits@10, Hits@20, and AUC means and sample SDs for all completed V32 arms/phases. Exact per-seed scores and paired contrasts are retained in the accompanying CSV files.

**Table S6 (Phase A: Cora/PubMed, seeds 0--2). Mean ± sample SD.**

  --------------------------------------------------------------------------------------------------------------------------------
  Dataset   Arm                         CE                   MRR               Hits@10               Hits@20                   AUC
  --------- -------- --------------------- --------------------- --------------------- --------------------- ---------------------
  Cora      A0         0.763033 ± 0.050849   0.679604 ± 0.020801   0.868188 ± 0.015830   0.972117 ± 0.017562   0.857301 ± 0.010328

  Cora      A1         0.696909 ± 0.085874   0.690926 ± 0.013834   0.885932 ± 0.020120   0.975919 ± 0.017562   0.868100 ± 0.018094

  Cora      A2         0.738098 ± 0.064631   0.683760 ± 0.021226   0.879594 ± 0.023232   0.974651 ± 0.015367   0.861302 ± 0.013149

  Cora      A3         0.727273 ± 0.077188   0.683405 ± 0.006001   0.877060 ± 0.028027   0.972117 ± 0.017562   0.861140 ± 0.016130

  Cora      A4         0.720661 ± 0.074891   0.688611 ± 0.016320   0.885932 ± 0.020120   0.974651 ± 0.015367   0.864553 ± 0.014624

  Cora      A5         0.719338 ± 0.076318   0.688870 ± 0.016270   0.884664 ± 0.021621   0.974651 ± 0.015367   0.864815 ± 0.014875

  Cora      A6         0.718587 ± 0.076011   0.688932 ± 0.014257   0.884664 ± 0.021621   0.974651 ± 0.015367   0.864916 ± 0.014939

  Cora      A7         0.731519 ± 0.065277   0.690312 ± 0.016828   0.883397 ± 0.019512   0.974651 ± 0.015367   0.862961 ± 0.012162

  Cora      A8         0.686791 ± 0.101916   0.688514 ± 0.015379   0.891001 ± 0.025317   0.975919 ± 0.017562   0.869970 ± 0.021278

  Cora      A9         0.718304 ± 0.076462   0.688932 ± 0.014257   0.884664 ± 0.021621   0.974651 ± 0.015367   0.864979 ± 0.015037

  Cora      A10        0.719153 ± 0.076347   0.689546 ± 0.015229   0.884664 ± 0.021621   0.974651 ± 0.015367   0.864855 ± 0.014876

  Pubmed    A0         0.214411 ± 0.038859   0.857295 ± 0.025374   0.998646 ± 0.000451   1.000000 ± 0.000000   0.978405 ± 0.004685

  Pubmed    A1         0.207501 ± 0.022805   0.880146 ± 0.015748   0.998195 ± 0.000782   1.000000 ± 0.000000   0.981969 ± 0.002758

  Pubmed    A2         0.197967 ± 0.036106   0.883024 ± 0.016215   0.998646 ± 0.000903   1.000000 ± 0.000000   0.982276 ± 0.003069

  Pubmed    A3         0.202785 ± 0.029052   0.886258 ± 0.020140   0.998345 ± 0.000689   1.000000 ± 0.000000   0.982164 ± 0.003657

  Pubmed    A4         0.208563 ± 0.027503   0.886955 ± 0.016755   0.998195 ± 0.000451   1.000000 ± 0.000000   0.982776 ± 0.003087

  Pubmed    A5         0.207449 ± 0.027031   0.885876 ± 0.015448   0.998045 ± 0.000521   1.000000 ± 0.000000   0.982683 ± 0.003046

  Pubmed    A6         0.193517 ± 0.018749   0.889506 ± 0.013766   0.998345 ± 0.000689   1.000000 ± 0.000000   0.982964 ± 0.002752

  Pubmed    A7         0.192392 ± 0.026957   0.887780 ± 0.016336   0.998646 ± 0.000903   1.000000 ± 0.000000   0.982846 ± 0.003092

  Pubmed    A8         0.193456 ± 0.016782   0.885743 ± 0.016679   0.998646 ± 0.000903   1.000000 ± 0.000000   0.982571 ± 0.002754

  Pubmed    A9         0.199054 ± 0.021923   0.888557 ± 0.013286   0.998345 ± 0.000521   1.000000 ± 0.000000   0.982894 ± 0.002760

  Pubmed    A10        0.205009 ± 0.017979   0.885862 ± 0.016430   0.998195 ± 0.000451   1.000000 ± 0.000000   0.982610 ± 0.002980
  --------------------------------------------------------------------------------------------------------------------------------

**Table S6 (Phase B: Cora/PubMed, seeds 3--7). Mean ± sample SD.**

  --------------------------------------------------------------------------------------------------------------------------------
  Dataset   Arm                         CE                   MRR               Hits@10               Hits@20                   AUC
  --------- -------- --------------------- --------------------- --------------------- --------------------- ---------------------
  Cora      A4         0.675012 ± 0.058471   0.684848 ± 0.017904   0.885171 ± 0.027993   0.968821 ± 0.006802   0.864557 ± 0.016347

  Cora      A5         0.674903 ± 0.058425   0.684850 ± 0.017981   0.885171 ± 0.027993   0.968821 ± 0.006802   0.864586 ± 0.016343

  Cora      A6         0.674064 ± 0.058448   0.685310 ± 0.019786   0.885171 ± 0.027993   0.968821 ± 0.006802   0.864509 ± 0.016349

  Cora      A7         0.677023 ± 0.057418   0.683406 ± 0.021062   0.884411 ± 0.026425   0.968821 ± 0.006802   0.864277 ± 0.016388

  Cora      A9         0.674084 ± 0.058443   0.685306 ± 0.018729   0.884411 ± 0.028782   0.968821 ± 0.006802   0.864522 ± 0.016352

  Cora      A1         0.662308 ± 0.059067   0.681939 ± 0.019288   0.888213 ± 0.026425   0.968821 ± 0.006802   0.865001 ± 0.016233

  Pubmed    A4         0.204818 ± 0.025486   0.861738 ± 0.037401   0.997924 ± 0.001039   1.000000 ± 0.000000   0.978133 ± 0.007036

  Pubmed    A5         0.205690 ± 0.026356   0.861735 ± 0.036398   0.998014 ± 0.000936   1.000000 ± 0.000000   0.977846 ± 0.007237

  Pubmed    A6         0.212679 ± 0.037380   0.866148 ± 0.033138   0.997563 ± 0.001177   1.000000 ± 0.000000   0.978747 ± 0.006528

  Pubmed    A7         0.213770 ± 0.032307   0.867526 ± 0.034493   0.997924 ± 0.001039   1.000000 ± 0.000000   0.978829 ± 0.006801

  Pubmed    A9         0.208174 ± 0.030504   0.864962 ± 0.033611   0.997744 ± 0.000957   1.000000 ± 0.000000   0.978689 ± 0.006595

  Pubmed    A3         0.219992 ± 0.032592   0.853133 ± 0.046391   0.997744 ± 0.001058   1.000000 ± 0.000000   0.976151 ± 0.008993
  --------------------------------------------------------------------------------------------------------------------------------

**Table S6 (Citeseer transfer, seeds 0--2). Mean ± sample SD.**

  ---------------------------------------------------------------------------------------------------------------------------------
  Dataset    Arm                         CE                   MRR               Hits@10               Hits@20                   AUC
  ---------- -------- --------------------- --------------------- --------------------- --------------------- ---------------------
  Citeseer   A0         0.552782 ± 0.080433   0.834970 ± 0.008201   0.998532 ± 0.002543   1.000000 ± 0.000000   0.971830 ± 0.004469

  Citeseer   A1         0.330504 ± 0.034569   0.813778 ± 0.008815   0.998532 ± 0.002543   1.000000 ± 0.000000   0.967664 ± 0.007412

  Citeseer   A2         0.377093 ± 0.007159   0.823836 ± 0.006784   0.998532 ± 0.002543   1.000000 ± 0.000000   0.969355 ± 0.005480

  Citeseer   A4         0.353498 ± 0.027636   0.825815 ± 0.004743   0.998532 ± 0.002543   1.000000 ± 0.000000   0.968867 ± 0.006049

  Citeseer   A6         0.314245 ± 0.031265   0.841599 ± 0.020973   0.995595 ± 0.007630   1.000000 ± 0.000000   0.970439 ± 0.010735

  Citeseer   A7         0.340899 ± 0.018499   0.843285 ± 0.014264   0.997063 ± 0.002543   1.000000 ± 0.000000   0.973190 ± 0.006429
  ---------------------------------------------------------------------------------------------------------------------------------

**Table S6 (PubMed inner validation, seeds 0--2). Mean ± sample SD.**

  --------------------------------------------------------------------------------------------------------------------------------
  Dataset   Arm                         CE                   MRR               Hits@10               Hits@20                   AUC
  --------- -------- --------------------- --------------------- --------------------- --------------------- ---------------------
  Pubmed    A4         0.474034 ± 0.073081   0.810590 ± 0.035347   0.994250 ± 0.003534   0.999823 ± 0.000306   0.950174 ± 0.015906

  Pubmed    A6         0.457340 ± 0.068673   0.811914 ± 0.032981   0.993896 ± 0.003229   0.999912 ± 0.000153   0.950610 ± 0.014836

  Pubmed    A7         0.454295 ± 0.068077   0.810298 ± 0.032791   0.993896 ± 0.003687   0.999912 ± 0.000153   0.949877 ± 0.015562

  Pubmed    A9         0.469269 ± 0.082396   0.811599 ± 0.031907   0.993984 ± 0.003297   0.999912 ± 0.000153   0.950314 ± 0.014891
  --------------------------------------------------------------------------------------------------------------------------------

## A.8 Router behavior diagnostics

**Table S7. Candidate-router weight distributions on validation candidates**

Each weight cell reports mean \[5th, 95th percentile\]; full means, SDs, medians, and quantiles are in `tableS7_router_weights.csv`. GRAPH low/high is the projected common-neighbor median split. These are descriptive routing behavior, not causal attribution. Counts pool the fixed validation candidates across seeds.

**Cora**

  ---------------------------------------------------------------------------------------------------------------------
  Subgroup                  n   $\alpha_R$ mean \[p05,p95\]   $\alpha_G$ mean \[p05,p95\]   $\alpha_P$ mean \[p05,p95\]
  ------------ -------------- ----------------------------- ----------------------------- -----------------------------
  R absent              14595         0.349 \[0.339,0.363\]         0.333 \[0.318,0.351\]         0.318 \[0.303,0.325\]

  R present              1974         0.368 \[0.346,0.421\]         0.317 \[0.282,0.338\]         0.315 \[0.296,0.326\]

  P3 = 0                15684         0.349 \[0.339,0.364\]         0.333 \[0.317,0.351\]         0.318 \[0.303,0.325\]

  P3 \> 0                 885         0.383 \[0.350,0.443\]         0.306 \[0.267,0.327\]         0.311 \[0.290,0.330\]

  GRAPH low             14595         0.349 \[0.339,0.363\]         0.333 \[0.318,0.351\]         0.318 \[0.303,0.325\]

  GRAPH high             1974         0.368 \[0.346,0.421\]         0.317 \[0.282,0.338\]         0.315 \[0.296,0.326\]
  ---------------------------------------------------------------------------------------------------------------------

**Pubmed**

  ---------------------------------------------------------------------------------------------------------------------
  Subgroup                  n   $\alpha_R$ mean \[p05,p95\]   $\alpha_G$ mean \[p05,p95\]   $\alpha_P$ mean \[p05,p95\]
  ------------ -------------- ----------------------------- ----------------------------- -----------------------------
  R absent             125613         0.316 \[0.209,0.395\]         0.384 \[0.309,0.501\]         0.300 \[0.197,0.374\]

  R present             13995         0.588 \[0.313,0.986\]         0.217 \[0.007,0.377\]         0.195 \[0.006,0.330\]

  P3 = 0               133758         0.323 \[0.210,0.404\]         0.379 \[0.304,0.501\]         0.298 \[0.197,0.373\]

  P3 \> 0                5850         0.801 \[0.479,0.994\]         0.103 \[0.003,0.272\]         0.096 \[0.003,0.252\]

  GRAPH low            125613         0.316 \[0.209,0.395\]         0.384 \[0.309,0.501\]         0.300 \[0.197,0.374\]

  GRAPH high            13995         0.588 \[0.313,0.986\]         0.217 \[0.007,0.377\]         0.195 \[0.006,0.330\]
  ---------------------------------------------------------------------------------------------------------------------

Router collapse was false for A6 on Cora and PubMed. The A9 context shuffle changed 77.4% of Cora and 71.7% of PubMed validation feature rows.

# References {#references .unnumbered}

::::::::::::::: {#refs .references .csl-bib-body .hanging-indent}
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

::: {#ref-hill1973 .csl-entry}
Hill, M. O. 1973. "Diversity and Evenness: A Unifying Notation and Its Consequences." *Ecology* 54 (2): 427--32. <https://doi.org/10.2307/1934352>.
:::

::: {#ref-jacobs1991 .csl-entry}
Jacobs, Robert A., Michael I. Jordan, Steven J. Nowlan, and Geoffrey E. Hinton. 1991. "Adaptive Mixtures of Local Experts." *Neural Computation* 3 (1): 79--87. <https://doi.org/10.1162/neco.1991.3.1.79>.
:::

::: {#ref-jordan1994 .csl-entry}
Jordan, Michael I., and Robert A. Jacobs. 1994. "Hierarchical Mixtures of Experts and the EM Algorithm." *Neural Computation* 6 (2): 181--214. <https://doi.org/10.1162/neco.1994.6.2.181>.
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
:::::::::::::::
