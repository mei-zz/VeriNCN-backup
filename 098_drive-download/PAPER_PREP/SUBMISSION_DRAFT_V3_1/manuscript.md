---
title: "Candidate-Specific Hyperedge-Pair Residuals and Structural Routing for Link Prediction"
author: "Anonymous authors"
date: ""
abstract: |
  Link prediction systems often use common-neighbor evidence, local subgraphs, or learned node representations, while a target pair can also be described by how its endpoints share incident hyperedges and by which structural source is most useful for that pair. We study two frozen additions to a strong Neural Common Neighbor with Completion (NCNC) predictor. R-HSPE forms a candidate-local multiset of incident-hyperedge pairs around shared supports. A shared encoder maps rank-pair tokens, mean and max pooling summarize the multiset, and explicit token and support counts enter a zero-initialized residual head. Dynamic Structural Routing (DSR) combines three small residual branches—R-HSPE, a projected common-neighbor descriptor, and path-branch dispersion—using a soft candidate-level router. We evaluate a single five-epoch, final-checkpoint protocol on Cora, PubMed, and CiteSeer with ten paired seeds and a single already-authorized test pass. Relative to NCNC, the R-HSPE model improves test MRR by 0.0181 on Cora and 0.0299 on PubMed but decreases it by 0.0191 on CiteSeer. DSR reaches 0.8692 MRR on PubMed, following the progression 0.8294 (NCNC), 0.8593 (NCNC+R-HSPE), 0.8647 (fixed equal fusion), and 0.8692 (DSR). Its PubMed advantage over fixed fusion is positive but does not survive Holm correction (adjusted p=0.0586); it has no measurable increment on Cora and does not recover the CiteSeer loss. The results support dataset-dependent utility for R-HSPE and a suggestive, not confirmatory, PubMed result for adaptive fusion. Joint count-channel ablations show the most consistent component sensitivity, while rank and pooling mechanisms remain unresolved. The experiments do not establish a new general routing principle, causal structural mechanisms, or cross-dataset complementarity.
keywords: "link prediction; hypergraphs; candidate-specific features; residual models; structural routing"
---

# 1. Introduction

Predicting whether two vertices will form a link is a central problem in network analysis. Strong link predictors combine learned node representations with local evidence around the candidate pair. Neural Common Neighbor with Completion (NCNC), for example, enriches common-neighbor prediction with learned representations and a completion mechanism [@ncnc2024]. This design is effective, but it leaves a practical question: can a small candidate-local structural residual provide information that is useful beyond the host score, and can the contribution of several structural sources vary by candidate?

We investigate two frozen modules in the same NCNC host. The first, R-HSPE, represents a candidate pair by a multiset of pairs of incident hyperedges meeting at shared supports. Its token descriptors use training-relative ranks of effective hyperedge sizes. A shared set encoder pools these tokens and predicts a small residual added to the host logit. The second, Dynamic Structural Routing (DSR), places three residual branches—R-HSPE, a projected common-neighbor descriptor, and path-branch dispersion—under a learned soft router conditioned on candidate-level structural statistics. The host score remains in the final predictor.

The final benchmark uses the same five-epoch final-checkpoint protocol, ten paired seeds, and three datasets for all four main methods. The PubMed test-MRR sequence is 0.8294 for NCNC, 0.8593 for NCNC+R-HSPE, 0.8647 for the fixed equal R/G/P fusion, and 0.8692 for DSR. This sequence is useful evidence of a progressive empirical pattern, but its last step is not a statistically conclusive gain: the DSR-minus-fixed-fusion contrast has 9/10 positive paired seeds and a positive paired bootstrap interval, yet its Holm-adjusted p-value is 0.0586. On Cora DSR and fixed fusion are indistinguishable at this scale; on CiteSeer all augmented methods underperform NCNC.

Our contributions are therefore bounded. First, we specify and evaluate a frozen candidate-specific hyperedge-pair residual (R-HSPE), a compact representation that differs from a scalar count by retaining a pooled multiset of rank-pair interactions. Second, we implement DSR as a specific soft mixture of three learned structural residuals over NCNC. Candidate-level expert mixing already has direct precedent in Link-MoE [@linkmoe2024], so we present DSR as an evaluated architecture instance, not as the first candidate-adaptive mixture. Third, we provide a controlled empirical account that separates the common-protocol test comparison from validation-only ablations, repeated-feature controls, split robustness, and efficiency measurements. These experiments support gains over NCNC on two datasets, identify a negative transfer case, and do not establish that DSR supplies a reliable increment over fixed fusion.

# 2. Related work

## 2.1 Link prediction and candidate-local evidence

Classical local methods score a pair through common-neighbor overlap or degree-weighted variants such as Adamic–Adar and resource allocation [@adamic2003; @zhou2009]. Neural link predictors combine graph encoders with pair-level features. SEAL labels and processes an enclosing subgraph around a candidate pair [@seal2018], while NCN/NCNC use common-neighbor structure and neural completion [@ncnc2024]. R-HSPE is also candidate-conditioned, but its input is a selected incidence-derived multiset from a raw-star hypergraph. This distinction does not imply that the representation is strictly more informative than every subgraph or projected-graph encoding.

## 2.2 Hypergraph representations

Hypergraph neural networks propagate over vertex–hyperedge incidence structures [@hgnn2019; @hnhn2020], and hypergraph motif representation learning uses higher-order structural patterns [@motif2025]. Set encoders provide permutation-invariant aggregation through shared transformations and symmetric pooling [@deepsets2017]. R-HSPE uses these established ingredients in a narrow decoder-side construction: raw-star incidence, candidate-local endpoint masking, size-rank pair descriptors, mean/max pooling, and a scalar residual. Its novelty is not established by the use of hyperedges, ranks, or invariant pooling individually. Hyperlink prediction also differs in its target: predicting a multi-vertex hyperlink is not identical to predicting an ordinary pairwise edge [@beyondhyperlink2018]. Recent hypergraph-based pair-link prediction is adjacent work, but its task and protocol are not directly comparable to ours [@cclph2026].

## 2.3 Mixture models and structural routing

Mixtures of experts and gated combinations are longstanding model families [@jacobs1991; @jordan1994]. Link-MoE combines multiple GNN link predictors and selects experts from candidate-pair information [@linkmoe2024]. DSR instead adds R-HSPE, projected-graph and path-dispersion residuals to an NCNC host, with a six-coordinate symmetric structural router. This is a specific composition and evaluation; it does not introduce candidate-adaptive routing for link prediction as a general principle, nor establish priority over Link-MoE.

# 3. Preliminaries and task protocol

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

## 4.1 Candidate-specific hyperedge-pair context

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


![Schematic candidate-local incidence motif.](figures/Figure1.png)

**Figure 1. Candidate-local hyperedge-pair context.** One shared support contributes once to the support count but contributes all cross-products of qualifying endpoint-role hyperedges. The drawing is schematic, not a measured graph instance. The candidate edge is absent. The frozen multiset permits the same effective hyperedge in both roles and retains repeated descriptors.

## 4.2 Training-relative ranks and token encoder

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

## 4.3 Structural experts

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

## 4.4 Candidate-level routing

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


![Overall R-HSPE and DSR architecture.](figures/Figure2.png)

**Figure 2. R-HSPE and DSR architecture.** Candidate-masked, training-visible structure supplies the R-HSPE, GRAPH, and PBD branches. The symmetric six-value state drives the learned soft router. The weighted residual is added to the NCNC host score, which is not itself routed. All boxes labeled by declared parameter count use the frozen implementation; nominal equality does not imply equal effective capacity.

# 5. Experimental setup

## 5.1 Datasets and common protocol

Table 1 lists the frozen undirected split sizes and evaluation populations. Main test comparisons use Cora, PubMed, and CiteSeer, paired seeds 0–9, five training epochs, and the final epoch checkpoint. Each evaluation query has one positive and 20 fixed negatives. Training and validation results use the same frozen data protocol; seeds change the optimization and sampling randomness, not the train/validation/test split. The exact frozen dataset files and ledgers are retained with hashes in the project experiment bundle.

The strong host is NCNC with a 256-dimensional one-layer pure-GCN encoder and a three-layer predictor. Dataset learning rates for the graph encoder/predictor are 0.0043/0.0024 on Cora, 0.0097/0.0020 on PubMed, and 0.0085/0.0078 on CiteSeer; batch sizes are 1152, 2048, and 384, respectively. Adam uses the frozen host defaults with zero weight decay, and the official training-graph negative sampler is retained. M0 denotes NCNC, M1 NCNC+R-HSPE, M2 the equal-weight R/G/P fusion, and M3 candidate-adaptive DSR(R/G/P). R-HSPE and DSR definitions, data construction, host family, dataset split, and fixed five-epoch schedule are held constant across the main comparison. M1/M2/M3 train the host jointly with their added branches; the NCNC scoring path remains as the additive base score.

## 5.2 Metrics and inference

MRR is the primary metric. CE, Hits@10, Hits@20, ROC-AUC, and AP are secondary. Main results report means and sample standard deviations over ten paired seeds, median MRR, paired wins against M0, and all stored per-seed scores. Paired differences are formed within seed. The final report's 12 predeclared MRR contrasts use two-sided exact sign-flip tests over $2^{10}$ assignments, 10,000 paired bootstrap resamples, and Holm correction across the 12 contrasts. We reproduce the frozen results; no test scores are recomputed for this manuscript. A positive nominal interval is not called significant when its adjusted p-value exceeds 0.05.

## 5.3 Validation-only studies

Tables 4–6 report validation-only evidence. R-HSPE component ablations use ten seeds per dataset; the full R-HSPE arm is the reference. DSR routing and repeated-feature controls use ten seeds per dataset; D2 is the full-router reference. Historical V32 phase-A/B diagnostics and the three train-derived inner-validation splits are also validation-only. Reusing validation candidates over many earlier research iterations creates selection bias, so these results are treated as exploratory diagnostics rather than independent confirmation.

The robustness/transfer table includes the NCN host generalization comparison and three train-derived inner-validation splits per dataset, with three training seeds per split. These results do not access the test labels and do not replace the primary test table. External methods without a verified protocol-compatible implementation are listed as unavailable; we do not invent scores or compare incompatible published results.

## 5.4 Efficiency

Table 7 reports frozen-run training wall time and mean peak GPU allocation for the main methods. Parameter counts are the model totals from the same runner. Validation-inference timing used five warmup passes and five measured passes for seed 0. The final results bundle does not report test-inference time, isolated preprocessing time, or peak training CPU RAM; these fields remain not reported (NR). These omissions prevent a full systems-level cost comparison.

# 6. Results

## 6.1 Main test results

Table 3 contains all ten-seed test results. On Cora, M1 reaches 0.6893 MRR versus 0.6713 for M0 (+0.0181; 9/10 paired wins; Holm-adjusted $p=0.0352$). M2 and M3 each gain approximately 0.0178 over M0, also 9/10 wins. M3 does not improve over M2 (paired difference +0.000073; 5/10 wins; adjusted $p=0.875$).

On PubMed, M1, M2, and M3 improve over M0 by +0.0299, +0.0354, and +0.0399, respectively, each with 10/10 wins and Holm-adjusted $p\le0.0235$. The key progression is 0.8294 → 0.8593 → 0.8647 → 0.8692. The DSR-vs-fixed-fusion paired difference is +0.004485, with 9/10 wins and a 95% paired bootstrap interval [0.001841, 0.007184], but its Holm-adjusted $p=0.058594$. We therefore describe this as suggestive, not statistically significant under the predeclared familywise correction.

CiteSeer is an adverse transfer result. M1, M2, and M3 score 0.8253, 0.8289, and 0.8329 MRR against 0.8444 for M0. The DSR loss is −0.0115 (2/10 wins; Holm-adjusted $p=0.0938$); fixed fusion's loss is −0.0155 (1/10 wins; adjusted $p=0.0352$). This dataset prevents a blanket claim that either addition reliably improves link prediction.

![Main test MRR on the common five-epoch final-checkpoint protocol. Points show mean across ten paired seeds; error bars show sample standard deviation.](figures/Figure3.png)

**Figure 3. Main test results.** Final-checkpoint MRR means and seed dispersion for M0–M3 on Cora, PubMed, and CiteSeer. Test metrics are the single stored, authorized final pass and were not recomputed for this paper. See Table 3 for all metrics and per-seed values.

## 6.2 Paired seed improvements

The paired-seed distributions show whether mean gains are carried consistently across training randomness. R-HSPE improves over NCNC on 9/10 Cora seeds and all PubMed seeds, but only 2/10 CiteSeer seeds. The DSR-minus-fixed-fusion gains are near zero on Cora (5/10 positive), positive on PubMed (9/10), and mixed on CiteSeer (8/10 positive but with an interval crossing zero). This pattern reinforces the dataset-specific interpretation. It does not increase the effective number of independent datasets beyond three.

![Paired seed MRR differences for R-HSPE versus NCNC and DSR versus fixed equal fusion.](figures/Figure4.png)

**Figure 4. Paired-seed improvement distributions.** Boxplots summarize the stored ten-seed paired MRR differences for M1−M0 and M3−M2; points show individual seeds and green triangles mark the means. Horizontal zero indicates no difference. Small sample size and the fixed split limit generalization inference.

## 6.3 Component and router ablations

R-HSPE component ablations (Table 4) are validation-only diagnostics reused during development. They do not provide confirmatory causal evidence. R2 and R5 implement the same joint zeroing of token and support counts and have identical per-seed outcomes, so they are one effective control. This count intervention lowers mean validation MRR on Cora, PubMed, and CiteSeer (−0.0039, −0.0081, and −0.0024); rank removal is nearly neutral on Cora, lowers PubMed, and improves CiteSeer, while pooling interventions are smaller and variable. Among the tested components, the count-channel intervention has the most consistent impact. Because it removes both counts together and reuses validation candidates, it does not identify the causal effect of either count separately. The constant-input R8 control also varies by dataset, reducing MRR on Cora and PubMed but increasing it on CiteSeer.

DSR ablations (Table 5) compare the full candidate router (D2) with equal weights (D0), global weights (D1), one-zeroed-branch contribution controls (D3–D5), shuffled router context (D6), repeated-GRAPH and repeated-R-HSPE branches (D8–D9), and router-state ablations (D10–D12). On validation, full DSR and repeated GRAPH are nearly tied on Cora and PubMed and the repeated-GRAPH arm is higher on CiteSeer: its MRR differences from DSR are −0.0014, −0.0001, and +0.0023, with 5/10 paired wins on each dataset. Historical V32 new-seed validation did not reproduce a positive candidate-router advantage over repeated GRAPH. These reused validation controls do not establish a robust routing mechanism. Declared parameter counts match in several comparisons, but disconnected pads mean equal nominal counts do not guarantee equal active capacity.

Validation router weights vary with candidate context (Figure 6), particularly across R-HSPE token-count bins on PubMed. These are descriptive outputs of a jointly trained router, not causal feature-importance estimates. Link-MoE already establishes candidate-pair-conditioned expert selection for link prediction [@linkmoe2024]. DSR differs in its particular residual experts and NCNC host integration; these experiments evaluate that instance without establishing a new routing principle or priority.

![Validation-only paired MRR differences across R-HSPE and DSR ablation controls.](figures/Figure5.png)

**Figure 5. Validation-only ablation results.** Each cell shows the paired mean validation-MRR difference for a named ablation or control relative to R0 (R-HSPE panel) or D2 (DSR panel), across Cora, PubMed, and CiteSeer. Positive values mean the named arm exceeds its reference. Values are descriptive, based on ten paired seeds, with no inferential annotations. Tables 4–5 give the retained arms and per-seed data.

![Router weights by dataset and candidate context.](figures/Figure6.png)

**Figure 6. Structural router weights.** Left: distribution of candidate-level router weights for the three experts by dataset. Right: mean weight across R-HSPE token-count bins, with the number of candidate-seed rows shown in the source table. This is descriptive validation evidence and does not identify causal feature importance.

## 6.4 Robustness and host transfer

The validation-only NCN host generalization results show gains for R-HSPE on Cora and PubMed but a loss on CiteSeer. In three independent train-derived inner-validation splits, full DSR improves MRR over NCNC on Cora and PubMed, while CiteSeer remains negative in all three splits. Because these splits use only three seeds each and have been examined during development, we treat them as directional robustness evidence rather than independent confirmation. Table 6 includes every dataset and split.

The repeated-GRAPH control and negative CiteSeer transfer are decisive limitations, not outliers to be omitted. Further evaluation on independently specified datasets and splits is needed before claiming generalization.

## 6.5 Efficiency and model size

Figure 7 and Table 7 report test MRR against frozen-run training time and model size. M3 adds 308 declared parameters relative to its NCNC host (M2 uses the same total as M3). The added branches have negligible parameter overhead relative to the backbone, but candidate feature construction is not free. Mean training time varies by dataset: for example, PubMed M0 is 10.89 seconds per frozen run and M3 is 10.95 seconds; CiteSeer M3 is slower than M0 (3.63 versus 2.99 seconds). Peak GPU allocation also rises modestly. Since isolated preprocessing time and test inference latency are not reported, the available evidence supports a small model-size increment but not a complete end-to-end efficiency claim.

![Final test MRR versus training wall time with parameter counts.](figures/Figure7.png)

**Figure 7. Performance and recorded training cost.** Mean final test MRR versus mean training wall time; annotations give model parameter counts. Each point summarizes the ten-seed common protocol. Preprocessing and test-inference latency were not isolated, so the figure is not a complete deployment-cost comparison.

# 7. Discussion and limitations

The strongest result is the frozen R-HSPE integration's positive test-MRR difference from NCNC on Cora and PubMed under this protocol. The corresponding CiteSeer reduction is substantial and must be treated as a transfer failure for this dataset. The final benchmark therefore supports conditional utility, not uniform improvement. DSR retains a suggestive PubMed margin over fixed equal fusion, but the margin is small, not Holm-significant, absent on Cora, and accompanied by negative CiteSeer transfer.

The evidence does not identify which individual R-HSPE component causes its test-MRR gains. The joint token/support-count ablation is the most consistent validation intervention, but it removes both channels together and uses repeatedly examined candidates; rank and pooling interventions do not show a stable directional effect. These results support the specified candidate-local architecture, not a causal claim about rank or cardinality alone. The routing mechanism also remains unresolved: repeated GRAPH nearly ties DSR on Cora and PubMed validation, is higher on CiteSeer, and the historical independent-seed comparison did not reproduce a positive candidate-router advantage.

The current novelty audit identifies conceptual overlap with invariant set encoders, hypergraph incidence models, cardinality-aware hypergraph methods, structural link predictors, and candidate-level expert mixtures. Link-MoE is a particularly direct prior-art risk for DSR's routing principle. R-HSPE's precise frozen recipe may be a useful engineering contribution, but priority and novelty require a broader systematic literature review and independent expert assessment. We make no “first” claim.

Several methodological limitations constrain submission readiness:

1. The final test set was opened once in the completed experiment. This manuscript does not access test files or rerun evaluation, but the work is no longer a prospective blind benchmark.
2. The fixed graph splits and sampled 1:20 negatives mean results do not estimate all-candidate ranking or generalization to new graphs.
3. Only three datasets are included, and CiteSeer shows negative transfer for all augmented variants.
4. Many validation experiments were run during iterative development. Validation ablations and inner splits are exploratory and exposed to selection bias.
5. The ten optimization seeds share the same dataset split; they quantify optimization variability, not independent split-level or dataset-level uncertainty.
6. DSR controls match declared parameter counts in several comparisons, but inactive channels and disconnected pads prevent strict equality of trainable functional capacity.
7. Test inference latency, isolated preprocessing seconds, and peak training CPU memory are unavailable.
8. The complete upstream data-preparation recipe for Cora and venue-specific formatting have not been independently reconstructed here.
9. The literature audit is focused on the nearest verified sources; it does not establish exhaustive priority.

# 8. Conclusion

We presented a frozen candidate-specific hyperedge-pair residual and a soft multi-source structural fusion model over NCNC. Under one common five-epoch protocol, R-HSPE improves test MRR over NCNC on Cora and PubMed but not CiteSeer. DSR attains the highest PubMed mean MRR in the tested progression, yet its advantage over fixed equal fusion does not pass Holm correction, it adds no detectable Cora increment, and it fails to remove the CiteSeer loss. The resulting contribution is a carefully bounded architecture and empirical evaluation, with promising dataset-specific evidence and unresolved novelty and mechanism questions—not a claim of universal gains or a proven new routing principle.



















# Tables

## Table 1. Dataset and common-protocol statistics

Frozen undirected splits. Each evaluation query has 20 fixed negatives; the main test protocol uses paired seeds 0–9, five epochs, and the final checkpoint.

| Dataset | Nodes | Train positives | Validation / test queries | Evaluation / training protocol |
| --- | --- | --- | --- | --- |
| Cora | 2708 | 4488 | 263 / 527 | 20 negatives; seeds 0–9; 5 epochs |
| PubMed | 19717 | 37676 | 2216 / 4432 | 20 negatives; seeds 0–9; 5 epochs |
| CiteSeer | 3327 | 3870 | 227 / 455 | 20 negatives; seeds 0–9; 5 epochs |

## Table 2. External baseline comparability

NR means no protocol-compatible final test score is available. The source CSV also retains internal CN/AA/RA and NCN validation-only anchors; those are not compared to Table 3 test scores.

| Method | Comparable test result | Status |
| --- | --- | --- |
| SEAL | NR | Not run under the common protocol |
| BUDDY | NR | Not run under the common protocol |
| Neo-GNN | NR | Not run under the common protocol |
| LPFormer | NR | Not run under the common protocol |

## Table 3. Final M0–M3 test results

Ten paired seeds; mean and sample SD. Full per-seed values for every metric are in table3_main_results.csv.

### Panel A. Primary metric: MRR

| Dataset | Method | MRR mean ± SD | Median | Δ vs M0 | Wins |
| --- | --- | --- | --- | --- | --- |
| Cora | M0 | 0.6713 ± 0.0221 | 0.6720 | 0.0000 | 0/10 |
| Cora | M1 | 0.6893 ± 0.0125 | 0.6841 | 0.0181 | 9/10 |
| Cora | M2 | 0.6890 ± 0.0111 | 0.6874 | 0.0178 | 9/10 |
| Cora | M3 | 0.6891 ± 0.0105 | 0.6867 | 0.0178 | 9/10 |
| PubMed | M0 | 0.8294 ± 0.0444 | 0.8425 | 0.0000 | 0/10 |
| PubMed | M1 | 0.8593 ± 0.0290 | 0.8695 | 0.0299 | 10/10 |
| PubMed | M2 | 0.8647 ± 0.0298 | 0.8750 | 0.0354 | 10/10 |
| PubMed | M3 | 0.8692 ± 0.0264 | 0.8802 | 0.0399 | 10/10 |
| CiteSeer | M0 | 0.8444 ± 0.0086 | 0.8457 | 0.0000 | 0/10 |
| CiteSeer | M1 | 0.8253 ± 0.0187 | 0.8332 | -0.0191 | 2/10 |
| CiteSeer | M2 | 0.8289 ± 0.0121 | 0.8344 | -0.0155 | 1/10 |
| CiteSeer | M3 | 0.8329 ± 0.0131 | 0.8360 | -0.0115 | 2/10 |

### Panel B. Secondary metrics

#### Cora

| Method | CE | Hits@10 | Hits@20 | ROC-AUC | AP |
| --- | --- | --- | --- | --- | --- |
| M0 | 0.7117 | 0.8676 | 0.9721 | 0.8519 | 0.5112 |
| M1 | 0.6679 | 0.8964 | 0.9757 | 0.8742 | 0.5136 |
| M2 | 0.6829 | 0.8918 | 0.9751 | 0.8703 | 0.5250 |
| M3 | 0.6816 | 0.8924 | 0.9751 | 0.8706 | 0.5245 |

#### PubMed

| Method | CE | Hits@10 | Hits@20 | ROC-AUC | AP |
| --- | --- | --- | --- | --- | --- |
| M0 | 0.2247 | 0.9979 | 1.0000 | 0.9736 | 0.6785 |
| M1 | 0.2099 | 0.9982 | 1.0000 | 0.9784 | 0.7282 |
| M2 | 0.2046 | 0.9979 | 1.0000 | 0.9790 | 0.7549 |
| M3 | 0.2046 | 0.9981 | 1.0000 | 0.9796 | 0.7534 |

#### CiteSeer

| Method | CE | Hits@10 | Hits@20 | ROC-AUC | AP |
| --- | --- | --- | --- | --- | --- |
| M0 | 0.3839 | 0.9895 | 0.9998 | 0.9669 | 0.7546 |
| M1 | 0.2694 | 0.9919 | 0.9998 | 0.9647 | 0.6779 |
| M2 | 0.2779 | 0.9912 | 0.9998 | 0.9654 | 0.6976 |
| M3 | 0.2608 | 0.9921 | 1.0000 | 0.9672 | 0.6875 |

## Table 4. R-HSPE component ablations

Validation-only, 10 seeds per dataset. Paired deltas and wins are versus R0/full R-HSPE. R2 and R5 are code-equivalent count-ablation transforms with identical per-seed outcomes; they are one control, not independent replications. The source CSV preserves every recorded arm and per-seed value.

#### Cora

| Arm | MRR mean ± SD | Δ vs R0 | Wins | CE / AUC |
| --- | --- | --- | --- | --- |
| R0 full | 0.6833 ± 0.0165 | 0.0000 | 0/10 | 0.6693 / 0.8647 |
| R1 zero ranks | 0.6838 ± 0.0172 | 0.0005 | 6/10 | 0.6772 / 0.8642 |
| R2 count ablation | 0.6794 ± 0.0143 | -0.0039 | 2/10 | 0.6945 / 0.8633 |
| R3 mean-only | 0.6820 ± 0.0166 | -0.0013 | 2/10 | 0.6707 / 0.8646 |
| R4 max-only | 0.6837 ± 0.0165 | 0.0005 | 7/10 | 0.6681 / 0.8648 |
| R5 count ablation (duplicate) | 0.6794 ± 0.0143 | -0.0039 | 2/10 | 0.6945 / 0.8633 |
| R6 deduplicate tokens | 0.6840 ± 0.0141 | 0.0007 | 5/10 | 0.6737 / 0.8646 |
| R7 rank shuffle | 0.6836 ± 0.0157 | 0.0003 | 6/10 | 0.6692 / 0.8647 |
| R8 constant input | 0.6668 ± 0.0317 | -0.0165 | 1/10 | 0.7098 / 0.8499 |

#### PubMed

| Arm | MRR mean ± SD | Δ vs R0 | Wins | CE / AUC |
| --- | --- | --- | --- | --- |
| R0 full | 0.8676 ± 0.0284 | 0.0000 | 0/10 | 0.2069 / 0.9799 |
| R1 zero ranks | 0.8654 ± 0.0322 | -0.0023 | 3/10 | 0.2117 / 0.9792 |
| R2 count ablation | 0.8595 ± 0.0294 | -0.0081 | 1/10 | 0.2125 / 0.9789 |
| R3 mean-only | 0.8678 ± 0.0279 | 0.0002 | 5/10 | 0.2064 / 0.9798 |
| R4 max-only | 0.8688 ± 0.0273 | 0.0012 | 7/10 | 0.2022 / 0.9800 |
| R5 count ablation (duplicate) | 0.8595 ± 0.0294 | -0.0081 | 1/10 | 0.2125 / 0.9789 |
| R6 deduplicate tokens | 0.8671 ± 0.0285 | -0.0006 | 3/10 | 0.2025 / 0.9796 |
| R7 rank shuffle | 0.8681 ± 0.0279 | 0.0005 | 7/10 | 0.2066 / 0.9799 |
| R8 constant input | 0.8376 ± 0.0474 | -0.0301 | 0/10 | 0.2309 / 0.9748 |

#### CiteSeer

| Arm | MRR mean ± SD | Δ vs R0 | Wins | CE / AUC |
| --- | --- | --- | --- | --- |
| R0 full | 0.8258 ± 0.0129 | 0.0000 | 0/10 | 0.2659 / 0.9702 |
| R1 zero ranks | 0.8317 ± 0.0088 | 0.0059 | 8/10 | 0.2891 / 0.9712 |
| R2 count ablation | 0.8234 ± 0.0167 | -0.0024 | 4/10 | 0.2697 / 0.9701 |
| R3 mean-only | 0.8272 ± 0.0141 | 0.0014 | 6/10 | 0.2672 / 0.9702 |
| R4 max-only | 0.8266 ± 0.0119 | 0.0008 | 6/10 | 0.2660 / 0.9704 |
| R5 count ablation (duplicate) | 0.8234 ± 0.0167 | -0.0024 | 4/10 | 0.2697 / 0.9701 |
| R6 deduplicate tokens | 0.8290 ± 0.0132 | 0.0032 | 7/10 | 0.2683 / 0.9702 |
| R7 rank shuffle | 0.8268 ± 0.0129 | 0.0010 | 6/10 | 0.2655 / 0.9702 |
| R8 constant input | 0.8384 ± 0.0130 | 0.0126 | 8/10 | 0.3780 / 0.9720 |

## Table 5. DSR routing and mechanism controls

Validation-only, 10 seeds per dataset. D2 is full DSR. Retained controls cover equal/global fusion, branch-contribution masks, shuffled router context, repeated sources, and router-state ablations. Paired deltas and wins use D2. Equal declared parameter counts do not imply equal active capacity. See the source CSV for per-seed MRR, CE, and AUC.

#### Cora

| Arm | MRR mean ± SD | Δ vs D2 | Wins | CE / AUC |
| --- | --- | --- | --- | --- |
| D2/full DSR | 0.6855 ± 0.0151 | 0.0000 | 0/10 | 0.6828 / 0.8634 |
| D0/equal weights | 0.6852 ± 0.0145 | -0.0003 | 5/10 | 0.6840 / 0.8633 |
| D1/global weights | 0.6853 ± 0.0145 | -0.0002 | 6/10 | 0.6835 / 0.8634 |
| without R | 0.6866 ± 0.0129 | 0.0010 | 4/10 | 0.6969 / 0.8613 |
| without G | 0.6846 ± 0.0140 | -0.0009 | 4/10 | 0.6888 / 0.8630 |
| without P | 0.6831 ± 0.0164 | -0.0024 | 3/10 | 0.6876 / 0.8630 |
| D6/shuffled context | 0.6857 ± 0.0150 | 0.0002 | 2/10 | 0.6829 / 0.8634 |
| D8/duplicate GRAPH | 0.6841 ± 0.0172 | -0.0014 | 5/10 | 0.6886 / 0.8625 |
| D9/duplicate R | 0.6820 ± 0.0170 | -0.0036 | 4/10 | 0.6650 / 0.8653 |
| without R router input | 0.6859 ± 0.0147 | 0.0003 | 6/10 | 0.6831 / 0.8635 |
| without path router input | 0.6851 ± 0.0153 | -0.0004 | 2/10 | 0.6830 / 0.8633 |
| without degree router input | 0.6866 ± 0.0153 | 0.0010 | 5/10 | 0.6828 / 0.8634 |

#### PubMed

| Arm | MRR mean ± SD | Δ vs D2 | Wins | CE / AUC |
| --- | --- | --- | --- | --- |
| D2/full DSR | 0.8773 ± 0.0260 | 0.0000 | 0/10 | 0.2026 / 0.9809 |
| D0/equal weights | 0.8741 ± 0.0294 | -0.0032 | 3/10 | 0.2024 / 0.9804 |
| D1/global weights | 0.8736 ± 0.0285 | -0.0037 | 1/10 | 0.2029 / 0.9802 |
| without R | 0.8772 ± 0.0288 | -0.0001 | 6/10 | 0.2097 / 0.9806 |
| without G | 0.8763 ± 0.0266 | -0.0010 | 4/10 | 0.2021 / 0.9808 |
| without P | 0.8757 ± 0.0262 | -0.0016 | 1/10 | 0.2070 / 0.9807 |
| D6/shuffled context | 0.8763 ± 0.0266 | -0.0010 | 1/10 | 0.1992 / 0.9807 |
| D8/duplicate GRAPH | 0.8772 ± 0.0266 | -0.0001 | 5/10 | 0.2039 / 0.9808 |
| D9/duplicate R | 0.8729 ± 0.0268 | -0.0044 | 1/10 | 0.2000 / 0.9804 |
| without R router input | 0.8750 ± 0.0278 | -0.0023 | 2/10 | 0.2107 / 0.9805 |
| without path router input | 0.8740 ± 0.0283 | -0.0033 | 0/10 | 0.2019 / 0.9805 |
| without degree router input | 0.8779 ± 0.0256 | 0.0006 | 6/10 | 0.1936 / 0.9811 |

#### CiteSeer

| Arm | MRR mean ± SD | Δ vs D2 | Wins | CE / AUC |
| --- | --- | --- | --- | --- |
| D2/full DSR | 0.8419 ± 0.0125 | 0.0000 | 0/10 | 0.2571 / 0.9725 |
| D0/equal weights | 0.8290 ± 0.0061 | -0.0129 | 1/10 | 0.2739 / 0.9710 |
| D1/global weights | 0.8282 ± 0.0070 | -0.0136 | 1/10 | 0.2703 / 0.9709 |
| without R | 0.8435 ± 0.0172 | 0.0017 | 6/10 | 0.2760 / 0.9739 |
| without G | 0.8377 ± 0.0120 | -0.0041 | 2/10 | 0.2628 / 0.9723 |
| without P | 0.8388 ± 0.0113 | -0.0031 | 3/10 | 0.2576 / 0.9725 |
| D6/shuffled context | 0.8400 ± 0.0137 | -0.0019 | 2/10 | 0.2566 / 0.9722 |
| D8/duplicate GRAPH | 0.8442 ± 0.0099 | 0.0023 | 5/10 | 0.2680 / 0.9737 |
| D9/duplicate R | 0.8278 ± 0.0116 | -0.0140 | 1/10 | 0.2590 / 0.9702 |
| without R router input | 0.8401 ± 0.0145 | -0.0018 | 5/10 | 0.2618 / 0.9719 |
| without path router input | 0.8392 ± 0.0132 | -0.0027 | 4/10 | 0.2553 / 0.9726 |
| without degree router input | 0.8286 ± 0.0074 | -0.0132 | 0/10 | 0.2657 / 0.9706 |

## Table 6. Robustness and transfer

All results are validation-only.

### Panel A. NCN host generalization (10 seeds)

| Dataset | Method | MRR mean ± SD |
| --- | --- | --- |
| Cora | NCN | 0.6326 ± 0.0393 |
| Cora | NCN+R-HSPE | 0.6744 ± 0.0259 |
| PubMed | NCN | 0.8768 ± 0.0301 |
| PubMed | NCN+R-HSPE | 0.8874 ± 0.0222 |
| CiteSeer | NCN | 0.8479 ± 0.0156 |
| CiteSeer | NCN+R-HSPE | 0.8279 ± 0.0119 |

### Panel B. Train-derived inner-validation splits (3 seeds per split)

Each split and method is reported separately; split seed is not an optimization seed.

#### Cora

| Split | Method | MRR mean ± within-split SD | n |
| --- | --- | --- | --- |
| 320032 | M0 | 0.5900 ± 0.0196 | 3 |
| 320033 | M0 | 0.5740 ± 0.0434 | 3 |
| 320034 | M0 | 0.5769 ± 0.0355 | 3 |
| 320032 | M1 | 0.6726 ± 0.0095 | 3 |
| 320033 | M1 | 0.6514 ± 0.0064 | 3 |
| 320034 | M1 | 0.6468 ± 0.0052 | 3 |
| 320032 | M3 | 0.6753 ± 0.0104 | 3 |
| 320033 | M3 | 0.6507 ± 0.0036 | 3 |
| 320034 | M3 | 0.6462 ± 0.0042 | 3 |

#### PubMed

| Split | Method | MRR mean ± within-split SD | n |
| --- | --- | --- | --- |
| 320032 | M0 | 0.7006 ± 0.1023 | 3 |
| 320033 | M0 | 0.6839 ± 0.0925 | 3 |
| 320034 | M0 | 0.6876 ± 0.0931 | 3 |
| 320032 | M1 | 0.7512 ± 0.0537 | 3 |
| 320033 | M1 | 0.7497 ± 0.0536 | 3 |
| 320034 | M1 | 0.7468 ± 0.0550 | 3 |
| 320032 | M3 | 0.7675 ± 0.0459 | 3 |
| 320033 | M3 | 0.7636 ± 0.0444 | 3 |
| 320034 | M3 | 0.7637 ± 0.0486 | 3 |

#### CiteSeer

| Split | Method | MRR mean ± within-split SD | n |
| --- | --- | --- | --- |
| 320032 | M0 | 0.8478 ± 0.0061 | 3 |
| 320033 | M0 | 0.8059 ± 0.0063 | 3 |
| 320034 | M0 | 0.8172 ± 0.0022 | 3 |
| 320032 | M1 | 0.8171 ± 0.0155 | 3 |
| 320033 | M1 | 0.7934 ± 0.0111 | 3 |
| 320034 | M1 | 0.7993 ± 0.0069 | 3 |
| 320032 | M3 | 0.8089 ± 0.0209 | 3 |
| 320033 | M3 | 0.7924 ± 0.0035 | 3 |
| 320034 | M3 | 0.7886 ± 0.0088 | 3 |

## Table 7. Efficiency and model size

Frozen-run training time and peak GPU memory are summarized over 10 seeds. Validation inference is the median of five measured seed-0 passes after five warmups. NR means the frozen runner did not persist that measurement. Training-process CPU peak memory and isolated preprocessing/test-inference time remain NR.

### Panel A. Model size and measured runtime

#### Cora

| Method | Parameters | Added | Train s mean ± SD | GPU peak MB | Val. inference s |
| --- | --- | --- | --- | --- | --- |
| M0 | 830218 | 0 | 1.450±0.137 | 232.1 | 0.1325 |
| M1 | 830293 | 75 | 1.252±0.147 | 237.7 | 0.1560 |
| M2 | 830526 | 308 | 1.386±0.140 | 238.0 | 0.1749 |
| M3 | 830526 | 308 | 1.345±0.156 | 238.1 | 0.1807 |

#### PubMed

| Method | Parameters | Added | Train s mean ± SD | GPU peak MB | Val. inference s |
| --- | --- | --- | --- | --- | --- |
| M0 | 591370 | 0 | 10.887±0.874 | 1014.9 | 1.1607 |
| M1 | 591445 | 75 | 11.338±1.045 | 1052.8 | 1.2905 |
| M2 | 591678 | 308 | 10.753±0.724 | 1053.3 | 1.4290 |
| M3 | 591678 | 308 | 10.946±0.522 | 1053.5 | 1.5092 |

#### CiteSeer

| Method | Parameters | Added | Train s mean ± SD | GPU peak MB | Val. inference s |
| --- | --- | --- | --- | --- | --- |
| M0 | 1477642 | 0 | 2.993±0.284 | 280.4 | 0.1163 |
| M1 | 1477717 | 75 | 3.041±0.335 | 283.8 | 0.1355 |
| M2 | 1477950 | 308 | 3.483±0.446 | 283.9 | 0.1506 |
| M3 | 1477950 | 308 | 3.631±0.401 | 283.9 | 0.1564 |

### Panel B. Feature caches and validation-process memory

Cache sizes are shared preprocessing artifacts per dataset. RSS is the peak validation-process resident set for seed 0; it is not the training CPU-memory peak.

| Dataset | R-HSPE cache (MiB) | GRAPH/PBD cache (MiB) | Router-state cache (MiB) | Validation RSS (GiB) |
| --- | --- | --- | --- | --- |
| Cora | 11.95 | 2.23 | 3.99 | 1.43 |
| PubMed | 121.09 | 22.22 | 37.76 | 1.88 |
| CiteSeer | 10.04 | 1.88 | 3.16 | 1.81 |

Per-seed runtimes, individual timing trials, and all original fields: table7_efficiency.csv.

# References
