---
title: "Structural Residual Fusion with Neighborhood Context Contrast for Link Prediction"
author: "Anonymous authors"
date: ""
abstract: |
  Link prediction benefits from both local graph structure and node attributes, but structural evidence and semantic similarity can behave differently across candidate pairs. We present a residual framework that combines three compact modules with Neural Common Neighbor with Completion (NCNC). R-HSPE encodes candidate-specific pairs of incident hyperedges through symmetric rank descriptors and set pooling. Dynamic Structural Routing (DSR) combines hyperedge-pair, projected-neighborhood, and path-dispersion residuals. A neighborhood context-contrast residual compares each endpoint with the other endpoint's neighborhood relative to its own neighborhood affinity. This last module adds 33 parameters to DSR. On existing Cora, PubMed, and CiteSeer splits with ten paired optimizer seeds and a fixed five-epoch final checkpoint, the complete model achieves test MRRs of 0.7353, 0.9014, and 0.8854. Its improvements over DSR are 0.0462, 0.0322, and 0.0525, with positive differences for all ten seeds on each dataset. A separately authorized 20-epoch test pass raises these MRRs to 0.8152, 0.9414, and 0.9120; the complete model remains positive against DSR on all three (+0.0178, +0.0091, +0.0268; Cora not Holm-significant) and above the matched cosine head on all three datasets (+0.0133, +0.0067, +0.0102), and it exceeds the 100-epoch LPFormer reference on all three test sets. Deterministic CN/AA/RA test references are far below the learned model. The 20-epoch negatives are a fixed-candidate-pool extension and the test set is reused, so these are budget-sensitivity results rather than a fresh blind holdout. Matched semantic-head controls support the utility of the contrast beyond endpoint cosine, neighbor-mean similarity, uncentered cross matching, and shuffled correspondence. Isolated validation inference increases by approximately 2.3–5.1% relative to DSR. At five epochs, a context-only NCNC variant is stronger on CiteSeer and the 100-epoch LPFormer reference is stronger on Cora and PubMed; under the 20-epoch test pass the complete model is higher than both on all three. A further 120 validation-only control runs do not establish an advantage for the full hyperedge-pair encoder over a count replacement or for candidate-dependent routing over simpler fusion. A 210-run, 20-epoch validation extension over the same frozen candidate pool raises every arm's mean but preserves the complete model's advantage over DSR; in that validation extension the contrast-specific advantage over a matched cosine head is strongest on Cora and PubMed and weaker on CiteSeer, while the separately authorized 20-epoch test pass is significant on all three. Capacity-matched 20-epoch routing controls do not establish a routing-specific advantage. The strongest evidence supports the neighborhood context contrast within the evaluated residual framework, with the 20-epoch test providing its strongest evidence, under a test protocol whose budget dependence and reuse we report explicitly.
keywords: "link prediction; candidate-specific encoding; hyperedge pairs; structural fusion; semantic context"
---

# 1. Introduction

Link prediction asks whether an unobserved relation is likely to connect two vertices. In attributed graphs, two sources of evidence are available: the observed topology around the endpoints and the attributes of the endpoints and their neighbors. Classical common-neighbor scores quantify shared local structure, while neural encoders combine message passing with pair-level representations [@adamic2003; @zhou2009; @seal2018]. NCNC strengthens this approach by completing common-neighbor representations and provides a useful host for studying small candidate-level additions [@ncnc2024].

Three practical questions motivate this work. First, a scalar overlap count compresses the organization of the incident contexts around a pair. A multiset representation can retain several size-pair interactions while keeping a fixed-width output. Second, the usefulness of different structural summaries can vary by candidate, motivating an explicit comparison of candidate-dependent and simpler fusion mechanisms. Third, endpoint similarity alone does not describe how the endpoints relate to their local semantic environments. Two vertices may have similar attributes yet occupy different neighborhood contexts, or have moderately similar attributes whose cross-context compatibility is unusually strong relative to their own local affinities.

We address these questions through three specific modules. R-HSPE constructs incident-hyperedge pairs around shared supports in a training-derived raw-star hypergraph. A shared token map, mean/max pooling, and count channels produce a candidate-specific residual. DSR combines this branch with projected-neighborhood and path-dispersion branches through a small symmetric candidate-level router. The context-contrast residual uses normalized endpoint attributes and target-deleted neighbor aggregates. It subtracts self-context affinity from cross-context affinity, then learns a correction jointly with endpoint cosine. The host prediction remains in the final score, and zero-initialized residual heads start training from the same host function.

The contribution is a concrete model composition and its controlled evaluation. Hypergraph set encoding, mixtures of predictors, neighborhood aggregation, and bilinear comparisons have established precedents. Our scope is the specified candidate construction, expert interface, and local cross-versus-self contrast. In particular, Link-MoE already studies pair-conditioned mixtures [@linkmoe2024], and feature-heterophily work demonstrates the importance of separating ego and neighborhood information [@heterophily2024]. These connections motivate direct controls rather than a claim to originate those general principles.

Our contributions are:

1. **Candidate-specific hyperedge-pair encoding.** R-HSPE maps an incidence-derived multiset of symmetric size-rank pairs to a small structural residual, with explicit treatment of token multiplicity, shared supports, empty contexts, and target masking.
2. **Compact multi-source structural fusion.** DSR integrates R-HSPE, projected common-neighbor evidence, and path-branch dispersion in a jointly trained residual architecture. Its formulation preserves the host logit and exposes the three source weights for inspection.
3. **Relative neighborhood semantic correction.** A 33-parameter context-contrast head adds cross-versus-self semantic compatibility to the structural model. Ten-seed comparisons against matched cosine, mean-context, uncentered, self-affinity, and shuffled alternatives evaluate this design directly.

The complete model improves over DSR on all three evaluated datasets. An additional 120 validation-only fits show that neither the full hyperedge-pair representation nor candidate-dependent routing consistently outperforms the specified simpler replacements within this complete model. We distinguish these architectural designs from the stronger incremental evidence for context contrast. The study also identifies limits that affect model choice: R-HSPE and DSR alone decrease CiteSeer MRR relative to NCNC; adding context contrast reverses that loss, while an NCNC-plus-context configuration remains stronger than the complete model there. We report these outcomes alongside the positive comparisons.

# 2. Related work

**Structural link prediction.** Common-neighbor, Adamic–Adar, and resource-allocation scores are classical local predictors [@adamic2003; @zhou2009]. SEAL learns from a labeled enclosing subgraph [@seal2018]. NCN/NCNC combine neighborhood structure with neural representations and completion [@ncnc2024]. R-HSPE is also candidate-conditioned, but uses a selected incidence-derived token multiset. Because the raw-star hypergraph is constructed from the original training graph, the module supplies a representation bias rather than independent native hypergraph observations.

**Hypergraph and set representations.** Hypergraph neural networks and incidence-based encoders process multi-vertex interactions [@hgnn2019; @hnhn2020]. Set encoders use shared transformations and permutation-invariant pooling [@deepsets2017], while motif-based methods study higher-order structural patterns [@motif2025]. R-HSPE uses these ingredients at the link-decoder interface. Its evaluated target is a pairwise edge, distinct from predicting a complete multi-vertex hyperlink [@beyondhyperlink2018].

**Adaptive prediction and semantic context.** Link-MoE combines multiple link predictors with pair-specific gating [@linkmoe2024]. LPFormer learns adaptive pairwise encodings through attention [@lpformer2024]. DSR uses three prescribed structural residuals over one host rather than multiple independently specified full predictors. For attributes, recent work on feature heterophily shows that ego and neighbor embeddings should not always be merged indiscriminately [@heterophily2024]. Our contrast explicitly compares cross-endpoint neighborhood compatibility with self-context affinity. Neighborhood means, cosine similarity, and bilinear difference products are standard components; the evaluated distinction is their fixed cross-minus-self residual and its integration with the structural model.

# 3. Problem setting and evaluation objects

Let $G_{\mathrm{tr}}=(V,A_{\mathrm{tr}})$ be the undirected graph containing only training-positive relations for a split. The evaluated object is an unordered candidate pair $(u,v)$ with $u\ne v$. The prediction task ranks one positive query among that query's 20 fixed negative candidates. It is therefore sampled-candidate ranking, not all-node ranking.

The hypergraph used by R-HSPE is a training-visible raw-star construction. For every training-graph vertex $c$ with nonzero degree, define
$$
e_c=\{c\}\cup N_{G_{\mathrm{tr}}}(c), \qquad
\mathcal E_{\mathrm{tr}}=\{e_c:\deg_{G_{\mathrm{tr}}}(c)>0\}.
$$
Hyperedges retain their center identities, so equal member sets from different centers remain distinct. Each set has unique members. For a training-positive candidate $(u,v)$, its relation is removed before candidate-local structural features are formed; the effective stars centered at $u$ and $v$ lose the opposite endpoint, while other stars are unchanged. Validation candidates are absent from the training graph and use the visible training structure. In the host training loop, message-passing adjacency removes the current minibatch of target edges; the cached R-HSPE residual feature removes the queried edge individually. These are distinct masking scopes in the frozen implementation.

The unweighted two-section $P$ connects two vertices if an active raw-star hyperedge contains both. Candidate-specific projection statistics used by the GRAPH branch are computed after target masking. This diagnostic projection does not replace NCNC's host message graph.

For query $i$, let $p_i$ be the positive score and $n_{ij}$ the score of its $j$th negative. Midpoint tie handling gives rank
$$
\rho_i=1+\frac{1}{2}\left(\sum_j \mathbf 1[n_{ij}>p_i]+\sum_j\mathbf 1[n_{ij}\ge p_i]\right).
$$
MRR is $Q^{-1}\sum_i\rho_i^{-1}$; Hits@$k$ is the fraction of queries with $\rho_i\le k$. Binary cross-entropy (CE), pooled ROC-AUC, and average precision (AP) are also reported on the frozen 1:20 candidate population. CE and AP depend on this sampled class prevalence, and Hits@20 can approach saturation with 21 candidates.

# 4. Proposed method

Figure 2 summarizes the complete model. All three modules share the observed training graph, while the structural and semantic descriptors are cached after candidate-local target deletion. The graph host retains its original batch-level masking behavior.

## 4.1. Candidate-specific hyperedge-pair context

For a candidate pair $(u,v)$, let $\mathcal E^{-(u,v)}_{\mathrm{tr}}$ denote the training hyperedge family after the candidate-local masking rule. The shared supports in the target-masked projection are
$$
\mathcal S(u,v)=\{w\in V:w\ne u,\;w\ne v,\;P^{-(u,v)}_{uw}=1,\;P^{-(u,v)}_{vw}=1\}.
$$
For each support, collect effective incident hyperedges by endpoint role:
$$
I_u(w)=\{e\in\mathcal E^{-(u,v)}_{\mathrm{tr}}:u,w\in e,\;|e|>1\},\quad
I_v(w)=\{f\in\mathcal E^{-(u,v)}_{\mathrm{tr}}:v,w\in f,\;|f|>1\}.
$$
R-HSPE enumerates the multiset
$$
\mathcal T(u,v)=\biguplus_{w\in\mathcal S(u,v)}
 \{(w,e,f):e\in I_u(w), f\in I_v(w)\},\qquad
T(u,v)=\sum_{w\in\mathcal S(u,v)} |I_u(w)|\,|I_v(w)|.
$$
This is a multiset: repeated descriptors are retained, and the same effective hyperedge may occupy both endpoint roles ($e=f$). Hyperedge identities determine incidence membership during enumeration but are not embedded as learned IDs. Consequently, R-HSPE preserves selected descriptor multiplicities, not a lossless encoding of the full hypergraph.





![Candidate-local R-HSPE incidence schematic. One shared support and two incident hyperedges per endpoint contribute four pair tokens; other members are omitted.](figures/png/Figure1.png)

## 4.2. Training-relative ranks and token encoder

Fit one empirical CDF to active training-star cardinalities:
$$
F_{\mathrm{tr}}(s)=\frac{1}{M}\sum_{c:\deg(c)>0}\mathbf 1[|e_c|\le s],\qquad
M=|\mathcal E_{\mathrm{tr}}|.
$$
The frozen implementation uses a right-sided lookup, so ties take the upper empirical rank. This CDF is fitted on training data only and is not refitted per target. For effective masked sizes, set $r_e=F_{\mathrm{tr}}(|e|_{\mathrm{eff}})$ and $r_f=F_{\mathrm{tr}}(|f|_{\mathrm{eff}})$. The symmetric six-vector is
$$
\mathbf t_{w,e,f}=[r_e+r_f,\ |r_e-r_f|,\ r_e r_f,\ 0,\ 0,\ 0]\in\mathbb R^6.
$$
A shared affine map and ReLU produce
$$
\mathbf h_{w,e,f}=\operatorname{ReLU}(W_e\mathbf t_{w,e,f}+\mathbf b_e),
\qquad W_e\in\mathbb R^{8\times 6},\quad \mathbf b_e\in\mathbb R^8.
$$
For a nonempty token multiset, define coordinatewise mean and maximum pools $\mathbf h_{\mathrm{mean}}$ and $\mathbf h_{\max}$. If $T=0$, both are zero. The fixed-width context is
$$
\mathbf z_R(u,v)=[\mathbf h_{\mathrm{mean}};\mathbf h_{\max};
                 \log(1+T);\log(1+|\mathcal S(u,v)|)]\in\mathbb R^{18}.
$$
A zero-initialized linear head produces $\Delta_R(u,v)=\mathbf w_R^\top\mathbf z_R+b_R$. The token map has $6\cdot8+8=56$ declared parameters and the head has $18+1=19$, for 75 declared parameters. The last three token-input channels are identically zero; their weights are declared but structurally inactive. R-HSPE predicts a candidate-specific correction and is not a standalone replacement for NCNC.

Swapping endpoints interchanges the two ranks within every token, but the sum, absolute difference, product, support count, and token count remain unchanged. Reordering supports or tokens leaves the mathematical mean/max summary unchanged. Floating-point reduction order need not be bitwise invariant on every backend.

## 4.3. Structural experts

DSR uses the frozen R-HSPE residual together with two 75-parameter structural residual slots.

The GRAPH expert uses two target-masked quantities in the raw-star unweighted two-section:
$$
\mathbf g(u,v)=\left[\log(1+\mathrm{CN}_P(u,v)),
\frac{\mathrm{CN}_P(u,v)}{\max(\min(d_u^P,d_v^P),1)}\right],
$$
where $\mathrm{CN}_P$ is the number of shared neighbors in $P$ and $d_u^P,d_v^P$ are projected degrees. This is a classic projected common-neighbor signal expressed on the chosen hypergraph projection, not evidence of a novel topological statistic.

For the PBD expert, enumerate legal simple length-three paths $u\to a\to b\to v$ in the candidate-masked visible graph; all four vertices must be distinct. Let $c_u[a]$ count paths by first branch and $c_v[b]$ by last branch, and let $P_3=\sum_a c_u[a]=\sum_b c_v[b]$. Define
$$
D_u=\frac{P_3^2}{\sum_a c_u[a]^2},\qquad
D_v=\frac{P_3^2}{\sum_b c_v[b]^2},
$$
with $D_u=D_v=0$ when $P_3=0$. Its symmetric feature is
$$
\mathbf p(u,v)=\left[\log\left(1+\frac{D_u+D_v}{2}\right),
                      \log(1+|D_u-D_v|)\right].
$$
The effective branch count is an inverse-Simpson/Hill order-2 quantity [@hill1973]; we do not claim that statistic by itself as a new algorithm.

Each expert maps its fixed input through the same 75-parameter slot interface: Linear(6,8), ReLU, mean/max positions, and Linear(18,1), with unused channels zero-padded for G and P. These branches have equal declared size, not necessarily equal effective function capacity. Some declared inputs and control-arm parameters are disconnected or constant by design. Therefore nominal parameter equality is not a full capacity equivalence.

## 4.4. Candidate-level routing

DSR forms the symmetric candidate state
$$
\mathbf c_{uv}=[
\log(1+T_{uv}),\log(1+S_{uv}),\log(1+P_3),\log(1+P_4),
\log(1+d_u+d_v),\log(1+|d_u-d_v|)]\in\mathbb R^6,
$$
For $\ell\in\{3,4\}$, define the exact path count
$$
P_\ell(u,v)=\left|\left\{(x_0,\ldots,x_\ell):\begin{array}{l}
x_0=u,\quad x_\ell=v,\\
(x_{j-1},x_j)\in A_{\mathrm{tr}}^{-(u,v)}\quad\text{for }1\le j\le\ell,\\
x_0,\ldots,x_\ell\text{ are pairwise distinct}
\end{array}\right\}\right|.
$$
Thus $P_3$ and $P_4$ count exact target-masked simple paths of lengths three and four; $d_u,d_v$ are endpoint degrees in that graph. Candidate-positive target relations are removed before these structural descriptors are computed. The state is standardized from the training-candidate occurrence schedule only.

A Linear(6,8)-ReLU-Linear(8,3)-softmax router with 83 declared parameters returns
$$
\boldsymbol\alpha_{uv}=\operatorname{softmax}(g_\phi(\mathbf c_{uv})),\qquad
\alpha_R+\alpha_G+\alpha_P=1.
$$
The three expert outputs are combined with these soft weights; there is no discrete expert selection. The final score is
$$
s(u,v)=s_{\mathrm{NCNC}}(u,v)+
\alpha_R(u,v)\Delta_R(u,v)+
\alpha_G(u,v)\Delta_G(u,v)+
\alpha_P(u,v)\Delta_P(u,v).
$$
The host score is not routed. Its model parameters are jointly trained during integration; “retained host path” does not mean frozen host weights. The three experts add 225 declared parameters and the router 83, or 308 declared added parameters. Zero initialization of the expert heads and router output makes the initial residual zero and initial routing uniform.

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

| Dataset | Nodes | Attributes | Train edges | Validation queries | Test queries | Negatives/query |
| --- | --- | --- | --- | --- | --- | --- |
| Cora | 2708 | 1433 | 4488 | 263 | 527 | 20 |
| PubMed | 19717 | 500 | 37676 | 2216 | 4432 | 20 |
| CiteSeer | 3327 | 3703 | 3870 | 227 | 455 | 20 |

Training negatives are generated from training-visible relations only. The frozen five-epoch per-seed PyG schedules are shared between host arms, without filtering against validation or test positives. Occurrence-weighted normalizers use the candidates actually consumed by that seed. Unknown real edges can therefore occur among training negatives; no retrospective filter changes a run. The host's minibatch deletion and each auxiliary descriptor's individual target deletion remain different masking scopes.

The formal study contains 480 NCNC trajectories (16 arms, three datasets, ten seeds), 120 NCN-transfer trajectories (four arms), and 30 external-reference trajectories. It produces 510 test-score records: all 480 NCNC checkpoints and all 30 external checkpoints. NCN transfer is validation-only. Existing 20-epoch discovery results and historical R-HSPE component ablations have separate roles and are not pooled into the formal test table.


We additionally ran 120 validation-only mechanism controls: four replacements on each dataset with the same ten seeds and five-epoch final-checkpoint recipe. The complete model references its 30 existing validation trajectories. These controls were added after the formal test study; they are follow-up evidence on the existing split and do not contribute new test results. The formal and mechanism studies comprise 750 training trajectories; the 20-epoch budget study adds 210 validation-only trajectories, and the capacity-matched routing follow-up adds 60 more, for 1020 total. The original test-score count is 510; the separately authorized 20-epoch test pass adds 270 scores, for 780 checkpoint test-score records; a separate deterministic pass adds nine CN/AA/RA test references.

We also ran 210 validation-only 20-epoch trajectories: seven arms, ten seeds, three datasets, on the same canonical split. The first five epochs reuse the frozen five-epoch negative schedule bitwise; epochs 6–20 resample from the union of those frozen negatives, so every candidate is already covered by the frozen feature caches. This is a fixed-candidate-population budget extension, not native 20-epoch resampling. All 210 runs passed initialization, first-five schedule and trace audits, and their epoch-5 validation metrics reproduce the frozen references exactly. The study adds no test scores; together with the 120 mechanism controls and the 60 capacity-matched routing runs below, it brings the follow-up validation total to 390 trajectories. A further 60 validation-only capacity-matched routing runs (two arms, ten seeds, three datasets) use the same 20-epoch schedules and reference the same full-model results; they add no test scores.

A second authorized test pass scored the 270 predeclared 20-epoch checkpoints (nine arms × three datasets × ten seeds) on the canonical test candidates. All checkpoints were scored once; no outcome-based selection, retraining or tuning was performed. The 20-epoch test results are reported separately from the frozen five-epoch table.

Host training uses the official NCNC GCN configuration: hidden width 256, depth 1, batch size 1152/2048/384 for Cora/PubMed/CiteSeer, GNN learning rates 0.0043/0.0097/0.0085, predictor learning rates 0.0024/0.0020/0.0078, and the dataset-specific dropout settings in the frozen code. Residual and semantic heads use the smaller widths specified above and the predictor learning rate; all residual heads are zero-initialized. Hosts use exactly five epochs in the formal test table and 20 epochs in the budget extension, with the fixed final checkpoint. No weight decay, learning-rate schedule, early stopping, or checkpoint selection is used.

## 5.2. Models and matched controls

The main progression is NCNC, NCNC+R-HSPE, fixed equal R/G/P fusion, DSR, and the complete DSR+context model. We also evaluate NCNC+cosine; a nonlinear count-plus-cosine reference; R-HSPE+cosine/context; and NCNC+context without the structural modules. These controls expose cases in which a simple alternative is sufficient.

The semantic ablations retain the same 33-parameter head and use $[c,c]$ (cosine), $[c,\mathbf m_u^\top\mathbf m_v]$ (neighbor mean), $[c,q]$ (uncentered cross match), $[c,b]$ (self affinity), $[r,r]$ (no direct cosine), or $[c,\widetilde r]$ (shuffled contrast). Shuffle donors are selected without labels inside fixed masked-degree and cosine buckets. The permutation preserves unique-key feature marginals and bucket membership, but not occurrence-weighted training marginals. Its intervention is informative but does not isolate every possible nuisance factor.

All matched semantic heads have identical initial weights. The existing fixed-fusion model retains its original disconnected-capacity padding convention, and the nonlinear COUNT control has 203 parameters plus the 33-parameter cosine head. Nominal parameter equality or a larger count control is not treated as proof of equal active capacity. Table 2 separates the adapted external reference from matched host comparisons.

**Table 2. Comparison scope and budgets.**

| Family | Budget | Shared evaluation | Training difference |
| --- | --- | --- | --- |
| NCNC and residual models | 5 epochs, 10 seeds | Canonical candidates | Original host settings; shared negatives |
| Semantic-head controls | 5 epochs, 10 seeds | Same as complete model | Matched 33-parameter heads |
| COUNT + cosine | 5 epochs, 10 seeds | Same candidates | 236 added parameters; stronger simple reference |
| NCN transfer | 5 epochs, 10 seeds | Validation only | Frozen NCN base predictor |
| LPFormer reference | 100 epochs, 10 seeds | Same canonical test candidates | Official global PPR; adapted negatives/masking |

The external reference uses the official LPFormer model and fixed HeaRT dataset configurations [@lpformer2024], trained for 100 epochs on the same training graph and evaluation candidates. Its negative schedule has the exact canonical five-epoch prefix, but its official global training PPR is retained while propagation targets are batch-masked. The 100-versus-five-epoch budget and PPR semantics differ from the host study. At five epochs LPFormer is higher on Cora and PubMed; under the separately authorized 20-epoch test pass, the complete model is higher on all three test sets. These results provide an explicit reference; they are not a reproduction of LPFormer's original public benchmark or a claim of equal-compute superiority.

LPFormer is the only learned external test reference; deterministic CN/AA/RA are included as classical test references. NCN results in the archived evidence are validation-only; V17.3 NCN/NCNC results use 100 epochs and validation-selected checkpoints. We do not pool NCN or V17.3 into Table 3. No SEAL, BUDDY/ELPH, Neo-GNN, GCN, GAE, or GraphSAGE baseline was trained under the same 1:20 protocol.

The follow-up controls leave the context head in place. Count replacement changes only the R-HSPE expert to a 75-parameter MLP with widths 2–6–7–1, using training-occurrence-standardized log token and support counts; the router retains its original count inputs. Fixed fusion uses equal weights, global fusion learns three candidate-independent softmax logits, and router shuffle moves whole router contexts within pre-existing degree/GRAPH/path-count strata without labels. The experts and semantic inputs remain paired with their original candidates. These controls add 341, 258, 261, and 341 declared parameters to NCNC, respectively, versus 341 for the complete model. No disconnected padding is added to the new fixed/global controls. The 75-parameter count MLP and R-HSPE have different effective function classes; only the router-shuffle comparison preserves the complete routing architecture and parameter count.

## 5.3. Metrics and paired inference

MRR is primary; Hits@10, Hits@20, ROC-AUC, average precision (AP), and CE are secondary. Main tables give the mean and sample standard deviation across all ten seeds. The formal primary family consists of six contrasts on each dataset: full minus DSR, DSR+cosine, neighbor mean, uncentered cross matching, shuffled contrast, and R-HSPE+context minus R-HSPE+cosine. We report paired gains, seed wins, 95% percentile intervals from 10,000 paired bootstrap resamples, and exact two-sided sign-flip tests over all $2^{10}$ assignments. Holm correction covers these 18 tests. Statistical significance is supporting evidence, not the criterion that defines whether a practical module is retained.

With ten seeds, the exact two-sided sign-flip test has a smallest attainable p-value of 0.00195; after Holm correction over 18 tests the common adjusted value is 0.035156. Equality of adjusted p-values therefore reflects the discrete resolution of the test, not identical evidence across contrasts.

These seeds vary optimization on fixed graphs and splits. They are not independent graph samples. The existing historical test has appeared in earlier paper iterations, so this authorized, protocol-frozen scoring batch is not a fresh blind holdout. No test-based model, epoch, feature, or dataset change was allowed. The complete list of arms was fixed before scoring, and every declared checkpoint was evaluated.

The follow-up mechanism family reports 12 paired MRR contrasts, full minus each of four controls on each dataset, with a separate Holm correction across these 12 tests. This family is not pooled with the 18 predeclared semantic comparisons. Non-significance is not interpreted as equivalence.

## 5.4. Efficiency and integrity

Experiments use a Tesla V100 16 GB server and the same conda environment. We record training/inference time, peak allocated GPU memory, process peak CPU RSS, parameter counts, cache sizes, and incremental context preprocessing. Training jobs run concurrently for throughput; their wall times are not isolated latency benchmarks. For isolated inference we use the fixed seed-0 validation checkpoint, one warmup and five measured trials per selected method, without concurrent GPU fits. No test pass is repeated for timing.

All 630 formal trajectories and final checkpoint hashes passed the pretest integrity check. Shared schedules and inputs were checked, and matched semantic heads had the same parameter count and initialization. Source hashes were frozen before training. The original test batch scored all 510 declared checkpoints successfully; a second authorized batch scored all 270 predeclared 20-epoch checkpoints with no outcome-based selection; a separate deterministic pass scored CN/AA/RA from the training adjacency. The 120 mechanism, 210 budget and 60 capacity follow-ups passed their own source, schedule, initialization and trace audits. Paper tables and figures are generated from stored outputs and do not rerun models.

# 6. Main results

## 6.1. Overall comparison

Table 3 and Figure 3 summarize formal test MRR. The complete model reaches 0.735255 on Cora, 0.901430 on PubMed, and 0.885437 on CiteSeer. Relative to DSR, these are absolute gains of 0.046160, 0.032202, and 0.052503. Every dataset has ten positive paired differences. Relative to NCNC, the corresponding mean gains are 0.063999, 0.072074, and 0.041032.

**Table 3. Formal test MRR for five-epoch host configurations, mean ± sample SD over ten paired seeds.**

| Method | Cora | PubMed | CiteSeer |
| --- | --- | --- | --- |
| NCNC | 0.671256 ± 0.022055 | 0.829356 ± 0.044357 | 0.844403 ± 0.008647 |
| NCNC + R-HSPE | 0.689313 ± 0.012548 | 0.859280 ± 0.028990 | 0.825316 ± 0.018694 |
| Fixed R/G/P fusion | 0.689022 ± 0.011111 | 0.864744 ± 0.029777 | 0.828867 ± 0.012059 |
| DSR | 0.689095 ± 0.010537 | 0.869229 ± 0.026399 | 0.832935 ± 0.013144 |
| Complete model | 0.735255 ± 0.021726 | 0.901430 ± 0.009371 | 0.885437 ± 0.012896 |
| NCNC + cosine | 0.707766 ± 0.026394 | 0.861126 ± 0.024878 | 0.868962 ± 0.009062 |
| COUNT + cosine | 0.716577 ± 0.013643 | 0.892831 ± 0.013133 | 0.861321 ± 0.016013 |
| R-HSPE + cosine | 0.723072 ± 0.013779 | 0.881314 ± 0.017137 | 0.864067 ± 0.016258 |
| R-HSPE + context | 0.730241 ± 0.017431 | 0.894303 ± 0.011607 | 0.879830 ± 0.013741 |
| DSR + cosine | 0.724432 ± 0.013929 | 0.890472 ± 0.013758 | 0.867270 ± 0.014550 |
| NCNC + context | 0.725640 ± 0.018230 | 0.881745 ± 0.012148 | 0.889499 ± 0.012617 |

The CiteSeer result changes the behavior of the structural model substantially. R-HSPE, fixed fusion, and DSR alone have means of 0.825316, 0.828867, and 0.832935, all below NCNC's 0.844403. The complete context-augmented model exceeds that baseline at 0.885437. However, NCNC+context achieves 0.889499, so the full structural composition is not the best context configuration on this dataset. The structural additions should therefore be viewed as dataset-dependent components.

The nonlinear COUNT+cosine reference reaches 0.716577, 0.892831, and 0.861321, below the complete model on all three datasets. This protects the practical comparison against a strong simple reference, but does not prove that every R-HSPE token coordinate is necessary. Compared with R-HSPE+context, full-model means increase by 0.005014, 0.007127, and 0.005607; these are descriptive package-level comparisons, not an isolated test of routing necessity.

LPFormer is kept separate because its budget and PPR/CE conventions differ from the host tables. At five epochs its 100-epoch-trained reference reaches 0.753097 on Cora, 0.906113 on PubMed, and 0.852296 on CiteSeer; it exceeds the five-epoch complete model on Cora and PubMed, while the complete model is higher on CiteSeer. Under the separate 20-epoch test pass, the complete model reaches 0.815154/0.941374/0.912040 and is higher than LPFormer on all three test sets. The budgets (20 versus 100 epochs), PPR/masking and CE conventions still differ, so this is not an equal-compute claim. The complete 16-host-plus-one-external, six-metric records accompany this manuscript.

**Table 3b. External reference, formal test MRR (100 epochs, ten seeds).**

| Method | Cora | PubMed | CiteSeer |
| --- | --- | --- | --- |
| LPFormer (100 epochs) | 0.753097 ± 0.064712 | 0.906113 ± 0.002872 | 0.852296 ± 0.005970 |

**Table 3c. 20-epoch test MRR, mean ± sample SD over ten seeds. One authorized second pass; all 270 predeclared checkpoints scored.**

| Method | Cora | PubMed | CiteSeer |
| --- | --- | --- | --- |
| NCNC | 0.761709 ± 0.026491 | 0.919626 ± 0.005105 | 0.870309 ± 0.008854 |
| DSR | 0.797309 ± 0.019526 | 0.932277 ± 0.003230 | 0.885248 ± 0.010608 |
| Complete model | **0.815154 ± 0.012952** | **0.941374 ± 0.001241** | **0.912040 ± 0.003467** |
| DSR + cosine | 0.801901 ± 0.013815 | 0.934631 ± 0.002482 | 0.901878 ± 0.006191 |
| NCNC + context | 0.809449 ± 0.012272 | 0.931447 ± 0.001934 | 0.897992 ± 0.013715 |
| Fixed fusion + context | 0.813497 ± 0.014624 | 0.940205 ± 0.001508 | 0.903911 ± 0.007756 |
| Count replacement + context | 0.815383 ± 0.012471 | 0.941045 ± 0.002108 | 0.910855 ± 0.006325 |
| Router shuffle + context | 0.811020 ± 0.013866 | 0.940691 ± 0.001579 | 0.912212 ± 0.003849 |
| Global-cap router + context | 0.815153 ± 0.014005 | 0.939141 ± 0.002725 | 0.902262 ± 0.004981 |

At 20 epochs, the complete model improves over its five-epoch test MRR by +0.079899/+0.039944/+0.026603 (10/10; Holm 0.029297). The 20-epoch table is a separately authorized second test pass over 270 predeclared checkpoints; it is not a fresh blind holdout. The complete model is higher than LPFormer on all three test sets, but the LPFormer row uses 100 epochs and different PPR/masking conventions. Count replacement is essentially equal to the complete model; capacity-matched router controls do not show a significant routing advantage. Paired contrasts are in Table 4b.

**Table 3d. Deterministic classical test references (training adjacency only; no seeds).**

| Dataset | Method | MRR | CE (raw score) | Hits@10 | Hits@20 | AUC | AP |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Cora | CN | 0.468820 | 0.688991 | 0.430740 | 1.000000 | 0.711960 | 0.374196 |
| Cora | AA | 0.481154 | 0.687723 | 0.430740 | 1.000000 | 0.712705 | 0.432324 |
| Cora | RA | 0.480205 | 0.690621 | 0.430740 | 1.000000 | 0.712735 | 0.433910 |
| PubMed | CN | 0.344143 | 0.688077 | 0.281588 | 1.000000 | 0.639863 | 0.293207 |
| PubMed | AA | 0.345482 | 0.689857 | 0.281588 | 1.000000 | 0.639903 | 0.301281 |
| PubMed | RA | 0.345369 | 0.692230 | 0.281588 | 1.000000 | 0.639898 | 0.299784 |
| CiteSeer | CN | 0.401002 | 0.686955 | 0.342857 | 1.000000 | 0.670465 | 0.349175 |
| CiteSeer | AA | 0.402467 | 0.688038 | 0.342857 | 1.000000 | 0.670606 | 0.365277 |
| CiteSeer | RA | 0.402467 | 0.691134 | 0.342857 | 1.000000 | 0.670595 | 0.363772 |

CN/AA/RA are deterministic and have no optimization-seed SD; their CE is a raw-score logistic loss, not a calibrated probability. They are far below the 20-epoch complete model (0.815154/0.941374/0.912040) and provide a simple external reference on the canonical test candidates. The test labels are used only in the metric step; the scores use the training adjacency only.

![Formal test-MRR comparisons. Points are ten-seed means and bars are sample SD; panel ranges differ. The context-only alternative and the 100-epoch LPFormer reference remain visible.](figures/png/Figure3.png)

## 6.2. Paired gains beyond semantic controls

The key comparison for the new module is against a matched semantic head rather than only against the lower-capacity DSR model. Full minus DSR+cosine gives mean test-MRR gains of 0.010823, 0.010959, and 0.018167, with 9/10, 10/10, and 10/10 positive seed differences. Against uncentered cross matching, the gains are 0.013103, 0.012351, and 0.023752. Against shuffled contrast, they are 0.021831, 0.013736, and 0.019832, each with 10/10 wins.

**Table 4. Primary paired test-MRR contrasts. Each cell gives mean difference and positive-seed count.**

| Contrast | Cora | PubMed | CiteSeer |
| --- | --- | --- | --- |
| Complete model minus DSR | +0.046160 (10/10) | +0.032202 (10/10) | +0.052503 (10/10) |
| Complete model minus DSR + cosine | +0.010823 (9/10) | +0.010959 (10/10) | +0.018167 (10/10) |
| Complete model minus Neighbor mean | +0.021609 (10/10) | +0.019036 (10/10) | +0.029924 (10/10) |
| Complete model minus Uncentered cross | +0.013103 (8/10) | +0.012351 (10/10) | +0.023752 (10/10) |
| Complete model minus Shuffled contrast | +0.021831 (10/10) | +0.013736 (10/10) | +0.019832 (10/10) |
| R-HSPE + context minus R-HSPE + cosine | +0.007169 (7/10) | +0.012989 (10/10) | +0.015763 (10/10) |

All 18 predeclared comparisons have Holm-adjusted $p=0.035156$ under the specified exact sign-flip procedure. For full minus DSR, the paired-bootstrap intervals are [0.033491, 0.058919], [0.022161, 0.043269], and [0.049695, 0.055301]. The smallest observed seed counts belong to the R-HSPE-only cosine comparison on Cora (7/10); all seed-level values are retained. These tests support consistency across optimization seeds in this benchmark, while repeated benchmark use limits broader inference.

Query-level analysis of the stored score arrays (the positive and ordered 20 negatives are identical across all arms; query-wise MRR recomputation reproduces the published per-seed values exactly) shows that the full−DSR gain is not a uniform small shift. Improved/tied/worsened query–seed cells are 25.0/71.9/3.1% on Cora, 9.9/88.5/1.6% on PubMed, and 17.8/76.7/5.5% on CiteSeer; improvers outnumber worseners 8.0:1, 6.2:1, and 3.5:1. For full−D_COS, the corresponding fractions are 15.1/77.9/7.0%, 5.1/92.7/2.2%, and 10.1/84.6/5.3%; CiteSeer has the weakest breadth (82 versus 56 query signs, descriptive binomial p=0.033). These are descriptive query-level summaries; queries share the 20 negatives and seeds are optimization repeats.

![Paired-seed improvements over DSR and DSR+cosine. Points show all ten differences; black diamonds and intervals show the paired means and 95% bootstrap intervals.](figures/png/Figure4.png)

At 20 epochs, the separately authorized test pass gives full minus DSR +0.017844 (9/10; Holm 0.0547), +0.009097 (10/10; Holm 0.0410), and +0.026791 (10/10; Holm 0.0410) on Cora/PubMed/CiteSeer. Full minus D_COS is +0.013252 (10/10; Holm 0.0410), +0.006743 (10/10; Holm 0.0410), and +0.010162 (10/10; Holm 0.0410). The contrast-specific gain is therefore significant on all three test datasets at 20 epochs; the DSR gain is not Holm-significant on Cora. Full minus count replacement is effectively zero, and full minus fixed-fusion or the capacity-matched routers is not consistently significant. Full minus N_CONTEXT is significant on PubMed and CiteSeer (10/10; Holm 0.0410) but not Cora.

**Table 4b. Complete model minus controls, 20-epoch test MRR. Each cell gives mean difference (positive-seed count; Holm p over 21 tests).**

| Control | Cora | PubMed | CiteSeer |
| --- | --- | --- | --- |
| DSR | +0.017844 (9/10; 0.0547) | +0.009097 (10/10; 0.0410) | +0.026791 (10/10; 0.0410) |
| DSR + cosine | +0.013252 (10/10; 0.0410) | +0.006743 (10/10; 0.0410) | +0.010162 (10/10; 0.0410) |
| NCNC + context | +0.005704 (8/10; 1.0) | +0.009927 (10/10; 0.0410) | +0.014048 (10/10; 0.0410) |
| Fixed fusion + context | +0.001656 (5/10; 1.0) | +0.001169 (8/10; 0.195) | +0.008129 (9/10; 0.0547) |
| Count replacement + context | −0.000229 (4/10; 1.0) | +0.000329 (6/10; 1.0) | +0.001185 (6/10; 1.0) |
| Router shuffle + context | +0.004134 (8/10; 0.734) | +0.000683 (9/10; 0.195) | −0.000172 (5/10; 1.0) |
| Global-cap router + context | +0.000001 (5/10; 1.0) | +0.002233 (9/10; 0.0645) | +0.009778 (9/10; 0.0547) |

## 6.3. Secondary metrics

The complete model's five-epoch test CE is 0.662884, 0.179964, and 0.211177, lower than DSR's 0.681635, 0.204580, and 0.260806. Its AUCs are 0.913046, 0.984920, and 0.978887, and its APs are 0.585844, 0.813426, and 0.806282. Hits@10 reaches 0.938899, 0.998646, and 0.994945. Hits@20 is 0.997343 on Cora and 1.0 on the other datasets; this metric is close to saturation for a 21-candidate ranking task. At 20 epochs the complete model's test CE is 0.322084/0.109368/0.165783, lower than its five-epoch CE on all three; AUC is 0.961624/0.991693/0.983712 and AP is 0.691927/0.891280/0.871323. LPFormer's 100-epoch Cora CE is lower (0.244758) under its clipped-probability convention; MRR and CE are not interchangeable.

Ranking and probability quality do not improve against every alternative. For example, R-HSPE+context has lower five-epoch Cora CE than the complete model, and the LPFormer reference has substantially lower Cora CE. LPFormer probabilities use a clipped-probability CE convention, whereas hosts use stable logit CE. These numerical conventions and unequal budgets are disclosed in the source tables. MRR gains are not presented as a standalone calibration result.

# 7. Ablation, transfer, and descriptive analyses

## 7.1. Context-contrast design

Table 5 holds the DSR host, 33-parameter head, initialization, training budget, and candidate populations fixed. The complete contrast exceeds the cosine-only, mean-context, cross-context, self-affinity, and shuffled alternatives in all three mean-MRR comparisons. The matched raw-cross comparison is particularly relevant: it tests the subtraction of self-context affinity while preserving direct cosine and the head architecture.

**Table 5. Semantic-head ablations on DSR; formal test MRR.**

| Semantic head | Cora | PubMed | CiteSeer |
| --- | --- | --- | --- |
| Complete model | 0.735255 | 0.901430 | 0.885437 |
| DSR + cosine | 0.724432 | 0.890472 | 0.867270 |
| Neighbor mean | 0.713646 | 0.882395 | 0.855513 |
| Uncentered cross | 0.722152 | 0.889080 | 0.861685 |
| Self affinity | 0.707532 | 0.883912 | 0.869438 |
| Shuffled contrast | 0.713424 | 0.887694 | 0.865605 |
| No endpoint cosine | 0.731082 | 0.901734 | 0.863011 |

Removing the direct-cosine coordinate produces a slight increase on PubMed, from 0.901430 to 0.901734, but lowers Cora to 0.731082 and CiteSeer to 0.863011. The endpoint-cosine channel is therefore not uniformly necessary under this recipe. This observation does not replace the predeclared complete model with a test-selected variant.

The shuffle control changes the contrast value for most candidate keys, and its performance loss supports the practical relevance of candidate correspondence. Because occurrence-weighted marginals are not exactly preserved, the comparison does not provide an unconfounded causal account of every component of the gain. The evidence is strongest as a matched-module utility result.

![Semantic-head ablations. Error bars are sample SD across ten paired optimizer seeds. The no-cosine PubMed result is retained.](figures/png/Figure5.png)

## 7.2. Structural components and prior necessity checks

Historical R-HSPE component ablations, evaluated on validation only, are retained in Supplementary Table S2. Removing the explicit token/support count channels decreases mean MRR by 0.003889 on Cora, 0.008123 on PubMed, and 0.002367 on CiteSeer. Zeroing rank descriptors produces mixed effects. Two named no-count paths (R2/R5) are implementation-equivalent and are not counted as independent corroboration. Previous weighted-projection and routing-context controls also did not establish uniform necessity of the full rank representation or candidate-level gating.

The follow-up controls directly test these choices within the complete context-augmented model (Table 8). The count replacement reaches MRRs of 0.736415, 0.910306, and 0.895682, compared with 0.734278, 0.907353, and 0.886435 for the full model. It therefore has a higher mean on all three datasets. This outcome does not support an incremental ranking advantage from the full token representation conditional on the retained count information. The count replacement has a different active function class, so this comparison does not demonstrate that the graph contains no useful token-level information. At 20 epochs the count replacement remains essentially equal to the full model: 0.819037/0.943680/0.917742 versus 0.822200/0.944141/0.917796, with all paired Holm p-values equal to 1.0. The negative conclusion is therefore not a five-epoch artifact.

**Table 8. Follow-up mechanism controls, validation MRR (mean ± sample SD, ten paired optimizer seeds). All models retain the context head. The full-model validation records are reused; the four controls are newly trained. These values must not be compared directly with test MRR in Table 3.**

| Configuration | Cora | PubMed | CiteSeer |
| --- | ---: | ---: | ---: |
| Complete model | 0.734278 ± 0.023438 | 0.907353 ± 0.008617 | 0.886435 ± 0.014568 |
| Count-replacement + routing + context | 0.736415 ± 0.026317 | 0.910306 ± 0.010956 | 0.895682 ± 0.013216 |
| Fixed fusion + context | 0.735894 ± 0.023877 | 0.907196 ± 0.008942 | 0.890725 ± 0.010065 |
| Global fusion + context | 0.735548 ± 0.023385 | 0.906558 ± 0.009669 | 0.887662 ± 0.012298 |
| Shuffled router context + context | 0.734479 ± 0.023768 | 0.906601 ± 0.009539 | 0.888140 ± 0.015331 |

Candidate-dependent routing is also not consistently better than simpler fusion. Full minus fixed fusion is −0.001616 on Cora, +0.000157 on PubMed, and −0.004290 on CiteSeer, with 3/10, 4/10, and 2/10 positive paired differences. Full minus global fusion is −0.001270, +0.000795, and −0.001227; full minus shuffled routing is −0.000201, +0.000752, and −0.001705. All 12 follow-up MRR comparisons have Holm-adjusted p-values above 0.05. The PubMed mean advantages are small and do not establish stable routing necessity.

The shuffle changes 77.68%, 71.56%, and 68.49% of unique validation-candidate router contexts on Cora, PubMed, and CiteSeer, respectively. Its weak performance effect cannot be attributed to a wholly unchanged input. However, the strata preserve some structural relationships, and the intervention is not removal of every source of routing information. Fixed and global fusion have fewer active parameters than the complete router; their competitive results identify practical simplifications rather than a capacity-matched causal decomposition. Supplementary Table S3 retains all six metrics for every control: the count replacement has higher MRR but higher CE on all three datasets, so the outcome is metric-dependent. At 20 epochs, fixed fusion remains close to the full model (0.817324/0.941841/0.909034); the full model is higher on PubMed and CiteSeer (Holm 0.0293) but not on Cora (Holm 0.283). The routing advantage is small and budget-dependent; it does not support a strong routing-necessity claim.

An exploratory per-seed test of B2 fixed fusion versus B3 DSR gives Cora −0.000073 (5/10, exact p=0.875), PubMed −0.004485 (1/10, p=0.0117; Holm across the three datasets 0.035), and CiteSeer −0.004068 (2/10, p=0.205). This null-to-slightly-favoring-DSR result provides no evidence that the learned router improves over equal-weight fusion at test. B2 retains its original padding convention, so it is not a capacity-matched ablation.

To test whether the small routing advantage is capacity-driven, we ran two 20-epoch capacity-matched controls on the same fixed candidate pool. ROUTER_SHUFFLE_CONTEXT keeps the full 83-parameter router and moves only its candidate context inside the existing label-free strata; GLOBAL_CAP_CONTEXT keeps the same 83-parameter router but feeds it a zero context, giving a candidate-independent global fusion with equal declared capacity. On validation, full minus ROUTER_SHUFFLE_CONTEXT is +0.003251 (7/10, Holm 0.102), +0.001062 (7/10, Holm 0.199), and +0.002442 (6/10, Holm 0.223) on Cora/PubMed/CiteSeer; full minus GLOBAL_CAP_CONTEXT is +0.003700 (7/10, Holm 0.223), +0.002563 (8/10, Holm 0.059), and +0.008103 (9/10, Holm 0.059). On the 20-epoch test pass, full minus ROUTER_SHUFFLE_CONTEXT is +0.004134 (8/10, Holm 0.734), +0.000683 (9/10, Holm 0.195), and −0.000172 (5/10, Holm 1.0); full minus GLOBAL_CAP_CONTEXT is +0.000001 (5/10, Holm 1.0), +0.002233 (9/10, Holm 0.0645), and +0.009778 (9/10, Holm 0.0547). No capacity-matched routing contrast is Holm-significant on either split. ROUTER_SHUFFLE_CONTEXT itself improves from 5 to 20 epochs by +0.084470/+0.036478/+0.027213 on validation (all 10/10). We therefore treat DSR as a concrete fusion architecture, not a demonstrated candidate-dependent routing mechanism.

## 7.3. NCN host transfer

To test integration with a simpler host, we run NCN, NCN+R-HSPE, NCN+DSR, and NCN+DSR+context on the same validation candidates and ten seeds. Table 6 gives mean ± sample SD. The complete configuration improves NCN+DSR mean MRR from 0.673357 to 0.723504 on Cora, 0.891223 to 0.910096 on PubMed, and 0.844867 to 0.886285 on CiteSeer. This is host-transfer evidence on the designated splits, not another test study or independent graph replication.

**Table 6. NCN host generalization, validation MRR.**

| NCN configuration | Cora | PubMed | CiteSeer |
| --- | --- | --- | --- |
| NCN | 0.632595 ± 0.039345 | 0.876803 ± 0.030088 | 0.847877 ± 0.015573 |
| NCN + R-HSPE | 0.671618 ± 0.028843 | 0.887073 ± 0.022501 | 0.832038 ± 0.012087 |
| NCN + DSR | 0.673357 ± 0.033970 | 0.891223 ± 0.022446 | 0.844867 ± 0.012335 |
| NCN + DSR + context | 0.723504 ± 0.039114 | 0.910096 ± 0.011284 | 0.886285 ± 0.006154 |

## 7.4. Router behavior

Figure 6 uses saved seed-0 diagnostics on unique validation-candidate keys. The R-HSPE weight is nearly flat across context-contrast groups on Cora and increases toward the highest group on PubMed and CiteSeer. GRAPH and PBD share the remaining weight. These descriptive associations show how the existing router behaves after joint training with the semantic residual. The semantic contrast is not added to the router input. These weight curves describe the learned allocation; the follow-up controls in Table 8 provide no consistent performance advantage attributable to that allocation.

![Router weights by validation context-contrast quantile. The fixed seed-0 checkpoint and unique candidate keys are used; duplicate quantile boundaries are merged.](figures/png/Figure6.png)

## 7.5. Training-budget sensitivity

The formal test table uses a fixed five-epoch final checkpoint. To test whether its conclusions are budget-dependent, we ran 210 validation-only 20-epoch trajectories on the same canonical split (seven arms, ten seeds, three datasets), plus a separately authorized one-pass test scoring of the 270 predeclared 20-epoch checkpoints. The first five epochs use the frozen five-epoch negative schedule bitwise; epochs 6–20 resample from the union of those frozen negatives, so every candidate is already in the frozen feature caches. This is a fixed-candidate-population extension, not native 20-epoch resampling. All runs passed initialization, first-five schedule and trace audits, and epoch-5 validation matches the frozen references exactly.

**Table 9. Five- versus 20-epoch validation MRR (ten paired seeds; fixed candidate pool).**

| Dataset | Arm | MRR5 | MRR20 | Δ | Wins |
| --- | --- | ---: | ---: | ---: | ---: |
| Cora | NCNC | 0.666612 | 0.753131 | +0.086519 | 10/10 |
| Cora | DSR | 0.685538 | 0.787320 | +0.101782 | 10/10 |
| Cora | Complete | 0.734278 | 0.822200 | +0.087922 | 10/10 |
| Cora | DSR + cosine | 0.726138 | 0.809041 | +0.082903 | 10/10 |
| Cora | NCNC + context | 0.727216 | 0.805078 | +0.077862 | 10/10 |
| Cora | Fixed fusion + context | 0.735894 | 0.817324 | +0.081430 | 10/10 |
| Cora | Count replacement + context | 0.736415 | 0.819037 | +0.082623 | 10/10 |
| PubMed | NCNC | 0.837805 | 0.924381 | +0.086576 | 10/10 |
| PubMed | DSR | 0.877305 | 0.936430 | +0.059126 | 10/10 |
| PubMed | Complete | 0.907353 | 0.944141 | +0.036788 | 10/10 |
| PubMed | DSR + cosine | 0.898744 | 0.938906 | +0.040162 | 10/10 |
| PubMed | NCNC + context | 0.887997 | 0.933472 | +0.045475 | 10/10 |
| PubMed | Fixed fusion + context | 0.907196 | 0.941841 | +0.034646 | 10/10 |
| PubMed | Count replacement + context | 0.910306 | 0.943680 | +0.033373 | 10/10 |
| CiteSeer | NCNC | 0.840362 | 0.869716 | +0.029353 | 10/10 |
| CiteSeer | DSR | 0.841874 | 0.888483 | +0.046609 | 10/10 |
| CiteSeer | Complete | 0.886435 | 0.917796 | +0.031361 | 10/10 |
| CiteSeer | DSR + cosine | 0.857629 | 0.906459 | +0.048831 | 10/10 |
| CiteSeer | NCNC + context | 0.887986 | 0.891166 | +0.003180 | 4/10 |
| CiteSeer | Fixed fusion + context | 0.890725 | 0.909034 | +0.018309 | 10/10 |
| CiteSeer | Count replacement + context | 0.895682 | 0.917742 | +0.022060 | 9/10 |

All arms except N_CONTEXT on CiteSeer improve substantially from 5 to 20 epochs; even there the mean change is only +0.0032 with 4/10 wins. The five-epoch budget is far from convergence. The complete model reaches 0.822200/0.944141/0.917796 at 20 epochs. Its advantage over DSR remains +0.034880/+0.007711/+0.029313 (10/10 on each dataset; Holm-adjusted p = 0.029297). The advantage over the matched cosine head is +0.013159 (10/10; Holm 0.029297), +0.005235 (9/10; Holm 0.029297), and +0.011337 (8/10; Holm 0.082031). The CiteSeer contrast is positive but no longer Holm-significant at 20 epochs. The count replacement is essentially equal to the full model (+0.003163/+0.000461/+0.000054; all Holm p = 1.0), and fixed fusion is close (+0.004877/+0.002300/+0.008762; Cora Holm 0.283203, PubMed and CiteSeer Holm 0.029297). The context-only NCNC variant is lower than the full model on all three datasets at 20 epochs, including a +0.026630 CiteSeer gap (10/10; Holm 0.029297), reversing the five-epoch CiteSeer comparison.

**Table 9b. Complete model at 20 epochs minus controls (validation MRR, ten paired seeds).**

| Dataset | vs DSR | vs DSR + cosine | vs fixed fusion + context | vs count replacement + context |
| --- | ---: | ---: | ---: | ---: |
| Cora | +0.034880 (10/10) | +0.013159 (10/10) | +0.004877 (7/10) | +0.003163 (6/10) |
| PubMed | +0.007711 (10/10) | +0.005235 (9/10) | +0.002300 (10/10) | +0.000461 (7/10) |
| CiteSeer | +0.029313 (10/10) | +0.011337 (8/10) | +0.008762 (10/10) | +0.000054 (5/10) |

**Table 9c. Capacity-matched routing controls at 20 epochs (validation MRR, ten paired seeds).**

| Dataset | vs ROUTER_SHUFFLE_CONTEXT (341 params) | vs GLOBAL_CAP_CONTEXT (341 params) |
| --- | ---: | ---: |
| Cora | +0.003251 (7/10; Holm 0.102) | +0.003700 (7/10; Holm 0.223) |
| PubMed | +0.001062 (7/10; Holm 0.199) | +0.002563 (8/10; Holm 0.059) |
| CiteSeer | +0.002442 (6/10; Holm 0.223) | +0.008103 (9/10; Holm 0.059) |

No capacity-matched routing contrast is Holm-significant. The full model's small advantage over fixed fusion is therefore not reproduced as a stable candidate-routing effect when the router's 83-parameter capacity is matched. This is validation-only and uses the same fixed candidate pool.

The LPFormer validation checkpoints provide a budget-matched external reference. At epochs 5/20/100, LPFormer reaches 0.783069/0.791500/0.763510 on Cora, 0.904802/0.910968/0.912732 on PubMed, and 0.822818/0.850035/0.842956 on CiteSeer. The complete model at 20 epochs reaches 0.822200/0.944141/0.917796. This is a validation-only comparison with different PPR, masking and CE conventions; the formal LPFormer test reference remains the 100-epoch test row in Table 3b. The 20-epoch test comparison is in Table 3c, where the complete model is above LPFormer on all three test sets. It shows that the complete model's 20-epoch advantage is not confined to the NCNC family. We do not select LPFormer's epoch-20 checkpoint as a best result.

The 20-epoch study includes a validation-only budget analysis and a separately authorized test pass; both use the frozen candidate pool. The 20-epoch test pass (Tables 3c and 4b) raises the complete model over its five-epoch test MRR by +0.0799/+0.0399/+0.0266 and makes the context-contrast comparison against D_COS significant on all three test datasets. It is a reuse of the original test candidates, not a fresh blind holdout. A native 20-epoch resampling with rebuilt feature caches remains future work.

# 8. Efficiency

The context residual adds 33 parameters to DSR. Total parameter counts are 830,553 on Cora, 591,705 on PubMed, and 1,477,977 on CiteSeer. These are declared counts, including fixed structural-model parameter conventions; equal counts do not imply equal active functional capacity. The new head is small relative to the host, but candidate caches and feature preprocessing still have costs.

**Table 7. Measured cost. Training time is the mean over ten concurrently executed trajectories; inference is isolated validation median over five trials for seed 0.**

| Dataset | Method | Epochs | Parameters | Train (s) | Val infer (s) | Peak GPU (MiB) |
| --- | --- | --- | --- | --- | --- | --- |
| Cora | NCNC | 5 | 830212 | 1.593 | 0.1355 | 191.0 |
| Cora | DSR | 5 | 830520 | 1.850 | 0.1794 | 234.5 |
| Cora | Complete model | 5 | 830553 | 2.075 | 0.1851 | 238.5 |
| Cora | LPFormer (100 epochs) | 100 | 1664541 | 232.273 | 0.5162 | 479.9 |
| PubMed | NCNC | 5 | 591364 | 15.321 | 1.1108 | 589.0 |
| PubMed | DSR | 5 | 591672 | 23.249 | 1.5345 | 1033.4 |
| PubMed | Complete model | 5 | 591705 | 23.890 | 1.5701 | 1062.6 |
| PubMed | LPFormer (100 epochs) | 100 | 1050373 | 368.263 | 1.4808 | 2024.6 |
| CiteSeer | NCNC | 5 | 1477636 | 4.119 | 0.1129 | 248.3 |
| CiteSeer | DSR | 5 | 1477944 | 4.954 | 0.1527 | 281.2 |
| CiteSeer | Complete model | 5 | 1477977 | 5.711 | 0.1605 | 284.1 |
| CiteSeer | LPFormer (100 epochs) | 100 | 2690821 | 30.310 | 0.1129 | 369.4 |

Isolated validation inference increases from 0.179392 to 0.185061 seconds on Cora, 1.534494 to 1.570119 seconds on PubMed, and 0.152734 to 0.160470 seconds on CiteSeer when context contrast is added to DSR. These correspond to approximately 3.2%, 2.3%, and 5.1% overhead. The result supports a small incremental head cost in this implementation. It is not a claim of constant end-to-end preprocessing cost or universally lower latency than the external reference. Figure 7 reports the measured tradeoff within each dataset.

![Performance versus inference cost. Test-MRR means and sample SD use ten seeds; latency uses one warmup and five isolated validation trials for the fixed seed-0 checkpoint. Candidate counts differ across datasets.](figures/png/Figure7.png)

# 9. Discussion and limitations

**What the results support.** The context-contrast residual supplies a positive increment to DSR in the five-epoch test and at 20 epochs (Cora is not Holm-significant at 20), including gains over several equally sized semantic heads. It also transfers to NCN on validation. These results support the utility of the explicit local comparison and the feasibility of adding it to a strong structural link predictor with few trainable parameters. The specificity relative to a matched cosine head is significant on all three test datasets at 20 epochs (+0.0133/+0.0067/+0.0102; 10/10 on each, Holm 0.0410), and the 20-epoch complete model is also above the 100-epoch LPFormer reference on all three test sets. The latter comparison differs in budget and PPR/masking conventions and is not an equal-compute claim.

**What remains dataset-dependent.** The complete model does not dominate every declared alternative. At five epochs, context-only NCNC has the highest host-family mean MRR on CiteSeer, the no-direct-cosine variant is slightly higher on PubMed, and LPFormer is higher on Cora/PubMed. At 20 epochs the complete model is above N_CONTEXT on all three test sets (significant on PubMed/CiteSeer, not Cora) and above LPFormer on all three. The new controls sharpen the mechanism boundary: replacing the R-HSPE branch by counts is essentially equal at 20 epochs, while fixed/global/shuffled routing is competitive with the full router. Capacity-matched shuffled-context and zero-context routers leave the full model without a significant routing advantage. R-HSPE and DSR remain explicitly specified encoding and fusion designs; the current evidence does not establish their superiority to these simplified alternatives.

**Budget dependence.** The five-epoch test table is a short-budget protocol. The separately authorized 20-epoch test pass raises the complete model from 0.735255/0.901430/0.885437 to 0.815154/0.941374/0.912040 (+0.0799/+0.0399/+0.0266; 10/10, Holm 0.0293). At 20 epochs, the complete model remains above DSR on all three (although Cora is not Holm-significant), and the contrast-specific advantage over D_COS is significant on all three. The count replacement is essentially equal, and the capacity-matched routers do not show a routing-specific advantage. These results should not be read as a converged-budget ranking: the 20-epoch negatives are a fixed-candidate-pool extension, the test set is reused, and both budgets are reported separately.

**Information and novelty boundary.** The raw-star hypergraph is determined by the original graph, and the semantic contrast is a bilinear function of endpoint and neighborhood features. Neither contributes an independent external observation source. Candidate-conditioned routing has close prior work. The paper's method claims concern the specified encoding, source composition, and contrast residual, with empirical support for this implementation; they do not assert priority for hypergraph pooling, mixtures, homophily correction, or bilinear similarity in general.

**Benchmark and inference boundary.** The study uses three citation graphs, one designated split per graph, and a sampled 1:20 ranking population. Optimization seeds do not provide independent graph samples. Validation and historical test results have appeared in the broader development history; the new test batch was frozen but not fresh blind confirmation. The five-epoch host budget is short, and the external reference uses a different budget and PPR semantics. The separately authorized 20-epoch test pass reuses the original test candidates and the fixed-candidate-pool negative schedule; it is not a fresh blind holdout. LPFormer and deterministic CN/AA/RA are protocol-clean external test references; NCN results are validation-only, and no SEAL/BUDDY/ELPH/Neo-GNN or GCN/GAE baseline was trained under the same 1:20 protocol. Consequently the comparison does not establish fully converged or equal-compute superiority across general link-prediction benchmarks.

**Implementation boundary.** Cached auxiliary features individually remove the queried target, while the host removes a positive minibatch. Shuffling preserves unique-key bucket marginals but changes occurrence-weighted statistics. Some legacy structural-control coordinates are inactive or padded. Efficiency measurements separate concurrent training from isolated inference and exclude repeated test timing. These details affect the precise interpretation and reproduction of the results.

# 10. Conclusion

We presented a residual link-prediction architecture combining R-HSPE, DSR, and neighborhood context contrast. The context module explicitly compares cross-endpoint neighborhood affinity with self-context affinity and adds a 33-parameter correction. Under the fixed five-epoch publication protocol, the complete model improves DSR test MRR on Cora, PubMed, and CiteSeer for all ten paired seeds. A separately authorized 20-epoch test pass raises the complete model to 0.815154/0.941374/0.912040 (+0.0799/+0.0399/+0.0266 over five epochs; 10/10; Holm 0.0293). At 20 epochs the complete model remains above DSR on all three (Cora not Holm-significant), is above the matched cosine head on all three (10/10; Holm 0.0410), and is above the 100-epoch LPFormer reference on all three test sets under different budget and PPR/masking conventions. Count replacement is essentially equal, and capacity-matched routing controls do not establish a routing-specific advantage. The strongest empirical conclusion is the utility of neighborhood context contrast across the evaluated hosts and semantic controls, reported under both a frozen five-epoch test table and a separately authorized, reused 20-epoch test pass with an explicit fixed-candidate-pool limitation.

# Data and code availability

The draft is accompanied by the experiment protocol, source fingerprints, full per-seed metric tables, paired contrasts, plotting data, and executable plotting scripts. The 20-epoch test pass is accompanied by its authorization, checkpoint manifest, per-checkpoint scores, and paired contrasts. Raw citation data retain their original distribution and licensing terms. Public release packaging, dataset download citations, author identities, and target-journal declarations should be finalized before submission. No additional training was performed to prepare this manuscript; the 20-epoch test pass is a separately authorized reuse of the original test candidates and is reported separately from the frozen five-epoch table.

# Appendix A. Complete method and metric records

The companion source tables retain all 17 NCNC/reference configurations and every seed. Supplementary Table S1 gives all mean test metrics. Sample SD and medians for every metric, validation results, training resources, and all primary paired contrasts are available in the source CSVs. The NCN transfer table is validation-only. No observed outcome was removed from the source data to create the main narrative.

## Supplementary Table S11. Cora mean test metrics

| Method | MRR | CE | Hits10 | Hits20 | AUC | AP |
| --- | --- | --- | --- | --- | --- | --- |
| NCNC | 0.671256 | 0.711683 | 0.867552 | 0.972106 | 0.851854 | 0.511232 |
| NCNC + R-HSPE | 0.689313 | 0.667857 | 0.896395 | 0.975712 | 0.874236 | 0.513556 |
| Fixed R/G/P fusion | 0.689022 | 0.682906 | 0.891841 | 0.975142 | 0.870291 | 0.524987 |
| DSR | 0.689095 | 0.681635 | 0.892410 | 0.975142 | 0.870644 | 0.524529 |
| Complete model | 0.735255 | 0.662884 | 0.938899 | 0.997343 | 0.913046 | 0.585844 |
| DSR + cosine | 0.724432 | 0.664973 | 0.922391 | 0.987097 | 0.897698 | 0.570932 |
| Uncentered cross | 0.722152 | 0.660720 | 0.918406 | 0.989374 | 0.895990 | 0.576735 |
| Neighbor mean | 0.713646 | 0.663192 | 0.910816 | 0.981784 | 0.885557 | 0.561889 |
| No endpoint cosine | 0.731082 | 0.661471 | 0.940228 | 0.997913 | 0.914511 | 0.581908 |
| Self affinity | 0.707532 | 0.673758 | 0.907021 | 0.984061 | 0.882469 | 0.549009 |
| Shuffled contrast | 0.713424 | 0.673015 | 0.914042 | 0.988994 | 0.888950 | 0.554376 |
| LPFormer (100 epochs) | 0.753097 | 0.244758 | 0.940417 | 0.996015 | 0.916200 | 0.648646 |
| NCNC + context | 0.725640 | 0.691720 | 0.927894 | 0.997154 | 0.903814 | 0.593935 |
| NCNC + cosine | 0.707766 | 0.694385 | 0.903605 | 0.985958 | 0.882735 | 0.562415 |
| COUNT + cosine | 0.716577 | 0.655198 | 0.923909 | 0.986717 | 0.897277 | 0.542537 |
| R-HSPE + context | 0.730241 | 0.650717 | 0.943074 | 0.997533 | 0.914222 | 0.572273 |
| R-HSPE + cosine | 0.723072 | 0.653209 | 0.929222 | 0.987476 | 0.900542 | 0.558377 |

## Supplementary Table S12. PubMed mean test metrics

| Method | MRR | CE | Hits10 | Hits20 | AUC | AP |
| --- | --- | --- | --- | --- | --- | --- |
| NCNC | 0.829356 | 0.224725 | 0.997947 | 1.000000 | 0.973603 | 0.678500 |
| NCNC + R-HSPE | 0.859280 | 0.209858 | 0.998172 | 0.999977 | 0.978442 | 0.728195 |
| Fixed R/G/P fusion | 0.864744 | 0.204565 | 0.997924 | 1.000000 | 0.979016 | 0.754880 |
| DSR | 0.869229 | 0.204580 | 0.998127 | 1.000000 | 0.979647 | 0.753413 |
| Complete model | 0.901430 | 0.179964 | 0.998646 | 1.000000 | 0.984920 | 0.813426 |
| DSR + cosine | 0.890472 | 0.182733 | 0.998511 | 1.000000 | 0.983265 | 0.794797 |
| Uncentered cross | 0.889080 | 0.186399 | 0.998195 | 0.999977 | 0.982812 | 0.791030 |
| Neighbor mean | 0.882395 | 0.197928 | 0.998218 | 1.000000 | 0.981864 | 0.778632 |
| No endpoint cosine | 0.901734 | 0.176631 | 0.998759 | 0.999932 | 0.984958 | 0.814891 |
| Self affinity | 0.883912 | 0.192260 | 0.998330 | 1.000000 | 0.981986 | 0.780301 |
| Shuffled contrast | 0.887694 | 0.190562 | 0.998218 | 1.000000 | 0.982617 | 0.788175 |
| LPFormer (100 epochs) | 0.906113 | 0.358037 | 0.999255 | 1.000000 | 0.985409 | 0.830130 |
| NCNC + context | 0.881745 | 0.195710 | 0.998601 | 1.000000 | 0.981822 | 0.784641 |
| NCNC + cosine | 0.861126 | 0.206988 | 0.998172 | 0.999955 | 0.978453 | 0.746737 |
| COUNT + cosine | 0.892831 | 0.182476 | 0.998375 | 1.000000 | 0.983541 | 0.794792 |
| R-HSPE + context | 0.894303 | 0.184194 | 0.998601 | 0.999955 | 0.983925 | 0.799479 |
| R-HSPE + cosine | 0.881314 | 0.187782 | 0.998511 | 0.999977 | 0.982030 | 0.774970 |

## Supplementary Table S13. CiteSeer mean test metrics

| Method | MRR | CE | Hits10 | Hits20 | AUC | AP |
| --- | --- | --- | --- | --- | --- | --- |
| NCNC | 0.844403 | 0.383876 | 0.989451 | 0.999780 | 0.966910 | 0.754568 |
| NCNC + R-HSPE | 0.825316 | 0.269377 | 0.991868 | 0.999780 | 0.964680 | 0.677853 |
| Fixed R/G/P fusion | 0.828867 | 0.277874 | 0.991209 | 0.999780 | 0.965431 | 0.697573 |
| DSR | 0.832935 | 0.260806 | 0.992088 | 1.000000 | 0.967190 | 0.687544 |
| Complete model | 0.885437 | 0.211177 | 0.994945 | 1.000000 | 0.978887 | 0.806282 |
| DSR + cosine | 0.867270 | 0.219713 | 0.989011 | 1.000000 | 0.971784 | 0.778919 |
| Uncentered cross | 0.861685 | 0.213856 | 0.987253 | 0.999780 | 0.969056 | 0.775423 |
| Neighbor mean | 0.855513 | 0.227129 | 0.988791 | 1.000000 | 0.969844 | 0.754052 |
| No endpoint cosine | 0.863011 | 0.243176 | 0.990989 | 1.000000 | 0.972775 | 0.762824 |
| Self affinity | 0.869438 | 0.223432 | 0.995604 | 1.000000 | 0.977654 | 0.764616 |
| Shuffled contrast | 0.865605 | 0.235193 | 0.993187 | 1.000000 | 0.973605 | 0.763529 |
| LPFormer (100 epochs) | 0.852296 | 0.142580 | 0.972527 | 0.998462 | 0.956044 | 0.788481 |
| NCNC + context | 0.889499 | 0.253001 | 0.994725 | 1.000000 | 0.978848 | 0.839384 |
| NCNC + cosine | 0.868962 | 0.281372 | 0.989890 | 1.000000 | 0.971374 | 0.784733 |
| COUNT + cosine | 0.861321 | 0.232600 | 0.987033 | 1.000000 | 0.969723 | 0.761061 |
| R-HSPE + context | 0.879830 | 0.212647 | 0.995604 | 1.000000 | 0.978006 | 0.805240 |
| R-HSPE + cosine | 0.864067 | 0.222135 | 0.988571 | 1.000000 | 0.970042 | 0.774709 |

# Appendix B. Historical R-HSPE component ablations

The following validation-only results predate the context module. They describe the frozen R-HSPE branch and are not post-context test ablations. R2 and R5 are equivalent implementations of the no-count path. The most consistent sensitivity is to explicit counts, while full-token necessity remains unresolved.

| Dataset | Component | Validation MRR | Delta vs full R | Wins/10 |
| --- | --- | --- | --- | --- |
| Cora | R0/full R-HSPE | 0.683275 | +0.000000 | 0 |
| Cora | R1 | 0.683791 | +0.000515 | 6 |
| Cora | R2 | 0.679386 | -0.003889 | 2 |
| Cora | R3 | 0.682015 | -0.001260 | 2 |
| Cora | R4 | 0.683750 | +0.000475 | 7 |
| Cora | R5 | 0.679386 | -0.003889 | 2 |
| Cora | R6 | 0.683991 | +0.000716 | 5 |
| Cora | R7 | 0.683617 | +0.000342 | 6 |
| Cora | R8 | 0.666821 | -0.016454 | 1 |
| PubMed | R0/full R-HSPE | 0.867636 | +0.000000 | 0 |
| PubMed | R1 | 0.865359 | -0.002277 | 3 |
| PubMed | R2 | 0.859513 | -0.008123 | 1 |
| PubMed | R3 | 0.867792 | +0.000156 | 5 |
| PubMed | R4 | 0.868823 | +0.001187 | 7 |
| PubMed | R5 | 0.859513 | -0.008123 | 1 |
| PubMed | R6 | 0.867082 | -0.000554 | 3 |
| PubMed | R7 | 0.868131 | +0.000495 | 7 |
| PubMed | R8 | 0.837583 | -0.030053 | 0 |
| CiteSeer | R0/full R-HSPE | 0.825795 | +0.000000 | 0 |
| CiteSeer | R1 | 0.831717 | +0.005922 | 8 |
| CiteSeer | R2 | 0.823428 | -0.002367 | 4 |
| CiteSeer | R3 | 0.827177 | +0.001383 | 6 |
| CiteSeer | R4 | 0.826587 | +0.000792 | 6 |
| CiteSeer | R5 | 0.823428 | -0.002367 | 4 |
| CiteSeer | R6 | 0.829014 | +0.003219 | 7 |
| CiteSeer | R7 | 0.826769 | +0.000974 | 6 |
| CiteSeer | R8 | 0.838395 | +0.012601 | 8 |

# Appendix C. Follow-up mechanism controls

## Supplementary Table S3. Validation metric means

All ten seeds are included. CE is lower-is-better; other metrics are higher-is-better. This table contains no new test results.

| Dataset | Configuration | MRR | CE | Hits@10 | Hits@20 | AUC | AP |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| cora | Complete model | 0.734278 | 0.663550 | 0.936882 | 0.996198 | 0.908618 | 0.566659 |
| cora | Count-replacement + routing + context | 0.736415 | 0.675633 | 0.931939 | 0.995817 | 0.906556 | 0.582330 |
| cora | Fixed fusion + context | 0.735894 | 0.664765 | 0.937262 | 0.996198 | 0.908537 | 0.569368 |
| cora | Global fusion + context | 0.735548 | 0.664560 | 0.937262 | 0.996198 | 0.908568 | 0.568878 |
| cora | Shuffled router context + context | 0.734479 | 0.663611 | 0.937262 | 0.996198 | 0.908600 | 0.566493 |
| pubmed | Complete model | 0.907353 | 0.178557 | 0.998330 | 1.000000 | 0.985763 | 0.818807 |
| pubmed | Count-replacement + routing + context | 0.910306 | 0.180524 | 0.998375 | 1.000000 | 0.985910 | 0.833014 |
| pubmed | Fixed fusion + context | 0.907196 | 0.181198 | 0.998556 | 1.000000 | 0.985791 | 0.826676 |
| pubmed | Global fusion + context | 0.906558 | 0.179362 | 0.998330 | 1.000000 | 0.985741 | 0.824360 |
| pubmed | Shuffled router context + context | 0.906601 | 0.180368 | 0.998285 | 1.000000 | 0.985713 | 0.817765 |
| citeseer | Complete model | 0.886435 | 0.211635 | 0.991189 | 1.000000 | 0.978038 | 0.801329 |
| citeseer | Count-replacement + routing + context | 0.895682 | 0.220380 | 0.996035 | 1.000000 | 0.980411 | 0.805314 |
| citeseer | Fixed fusion + context | 0.890725 | 0.216393 | 0.993392 | 1.000000 | 0.979156 | 0.810692 |
| citeseer | Global fusion + context | 0.887662 | 0.215983 | 0.992952 | 1.000000 | 0.978660 | 0.807732 |
| citeseer | Shuffled router context + context | 0.888140 | 0.210943 | 0.992511 | 1.000000 | 0.978019 | 0.801074 |

# References
