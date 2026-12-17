# Independent Novelty Review: Candidate-Specific Link Prediction Directions

**Workspace:** DCDLP-main  
**Review scope:** bounded prior-art scan, emphasizing primary 2025–2026 sources  
**Purpose:** identify remaining high-value research directions and delimit novelty risk for Innovation 3 (I3).  
**Data boundary:** read text ledgers/reviews and public literature only. No historical test arrays, labels, predictions, or metrics were opened. No training was run.

## Executive assessment

The project’s negative-result and prior-art ledgers describe a broad pre-training search already closed at an identifiability gate. They record failures or non-promotion for support-partitioned tokens, exclusive-branch path packing, cross-support incidence concordance, PBD/BCR/BPI path features, graphlet/motif features, source-consistency variants, and generic candidate routing. V34A also found the frozen R-HSPE token arrays exactly reconstructible from the candidate-masked graph projection on all nine cached dataset/split populations; its independent confirmation did not support a robust advantage beyond the weighted-projection control. These are bounded findings, not proofs that every related operator is impossible.

The current literature scan does **not** identify a defensible, ready-to-train third contribution. The best next step for strengthening the existing paper is a degree-aware robustness evaluation of the frozen methods, not a new operator claim. A candidate-conditioned diffusion score and a native-hypergraph predictor remain useful adjacent comparisons only if the data/task changes; both now have direct recent prior art. The distinctions below separate source-verified facts from my inference about the project.

## Project constraints verified from the ledgers

- `FINAL_SEARCH_DECISION.md` states no I3 candidate passed all of exact distinction, real validation coverage, a powered structure-destruction control, and plausible novelty. It also records no I3 training and no historical test access.
- `NEGATIVE_RESULTS.md` and `IDEA_PRIORITY_QUEUE.md` close V30A/B/C and V31 path/motif variants, the I3-A support partition, I3-E1 exclusive-branch matching, and I3-E2 cross-support incidence concordance. Do not reopen these by changing names or path lengths.
- The same records state that I1 raw-star features are graph-derived and exactly reconstructible from the masked weighted projection; there is no independent native-hyperedge observation source in the evaluated citation-graph setup.
- The records mark I2 candidate routing as already evaluated and identify Link-MoE as direct routing prior art. V35A listwise/structure-conditioned ranking remains exploratory and did not establish a third mechanism.

These summaries were read as reports. I did not inspect experiment-level test material.

## Candidate directions and prior-art boundary

### 1. Degree-neutral robustness and a degree-null structural residual

**Possible question.** Do frozen NCNC/R-HSPE/DSR gains persist when candidate construction and ranking metrics remove the implicit endpoint-degree separation in ordinary positive-edge versus random-nonedge evaluation? If a score operator is needed for diagnosis, define the candidate score as a train-only, degree-conditional residual, for example

\[
r(u,v)=s_{\mathrm{obs}}(u,v)-\mathbb{E}_{G'\sim\mathcal{N}_{\mathrm{deg}}}[s_{G'}(u,v)],
\]

where rewires preserve the visible graph’s degree sequence and all candidate-target edges remain masked. A variance-standardized version should only be considered if its calibration is fit using train-visible information. This should first be treated as an evaluation/control analysis, not as a novel predictor.

**Verified prior art.** Aiyappa et al. (ICML 2025) show that common edge-sampling LP benchmarks introduce high-degree bias, that a degree-only null predictor can be nearly optimal under that setup, and propose a degree-corrected benchmark. Their result directly challenges treating random-negative MRR/AUC gains as evidence of a new structural mechanism. [PMLR primary paper](https://proceedings.mlr.press/v267/aiyappa25a.html). In a domain-specific but broad PPI study, Pu et al. (PNAS 2025) analyze degree bias in training/evaluation, provide weighted/stratified evaluation and degree-balanced undersampling. [PNAS primary article](https://doi.org/10.1073/pnas.2416646122).

Degree-penalized common-neighbor scores and degree-corrected stochastic block-model link prediction predate these benchmark papers, so “subtract a degree effect” or “degree-corrected CN” is not itself a novelty claim. Examples include CNDP (2020) and a degree-corrected SBM LP method (2014): [CNDP](https://doi.org/10.1016/j.physa.2019.122950), [DCSBM LP](https://doi.org/10.1016/j.physa.2013.08.061).

**Inference / novelty risk.** This direction has the highest direct value for the current paper because it can reveal whether existing gains survive a better-posed target distribution. The residual formula above is a proposed diagnostic formulation, not a verified published operator and not a claim of originality. Given prior degree correction, configuration-model nulls, and degree-balanced evaluation, novelty risk is **high**. Its contribution would most plausibly be a robust empirical audit of the frozen methods.

**Minimum falsifiers.** Compare against (i) preferential-attachment / endpoint-degree-only scores, (ii) degree-matched positive-negative candidates and degree-stratified metrics, and (iii) degree-preserving graph rewires that destroy the proposed residual while preserving degrees. Use fresh train-derived splits; fit any calibration/residual model without validation/test labels. If the frozen models’ ordering survives only under random negatives, narrow the paper claim accordingly.

### 2. Candidate-pair personalized diffusion as an external comparator

**Possible question.** Does a global diffusion similarity supply complementary information beyond NCNC’s local common-neighbor/path statistics and frozen R-HSPE/DSR on fresh, degree-aware splits? Candidate score could be a symmetric pairwise distance/similarity between the endpoints’ masked-graph diffusion profiles. Test as a frozen external baseline or a small predeclared diagnostic, not as an acronym-first I3 claim.

**Verified prior art.** Wang, Deng, and Zhang’s D-PPR defines endpoints through personalized PageRank signals and compares their signals with a graph-Laplacian spectral diffusion distance; the work evaluates link-prediction performance against local heuristics, path/random-walk methods, embeddings, and GCN. It appeared in *Physica A* 699 (2026), article 131815. [Publisher record](https://doi.org/10.1016/j.physa.2026.131815); [open preprint](https://arxiv.org/abs/2511.17569). The 2025 LoG paper “Sub-Graph Based Diffusion Model for Link Prediction” formulates pairwise LP as conditional likelihood estimation over a target-enclosing subgraph, making generic candidate-local diffusion/context modeling another close overlap. [PMLR primary paper](https://proceedings.mlr.press/v269/li25a.html).

PPR/RWR, Katz, local-path scores, and PPR-based propagation are older established baselines; the 2026 D-PPR paper itself positions its score relative to these families. The project has already tested short-path summaries (P3/P4, PBD/BCR/BPI), generic enclosing-subgraph representations are covered by SEAL/ELPH/BUDDY, and candidate-conditioned adaptive source weighting overlaps DSR/Link-MoE.

**Inference / novelty risk.** D-PPR is a near-direct overlap for “diffusion distance between candidate endpoints.” Merely adding PPR, heat diffusion, walk length, or a learnable mixture would likely be incremental. Novelty risk is **very high**. The value here is a meaningful, recent comparator for the paper, especially if evaluated with degree-corrected negatives—not a strong I3 candidate.

**Minimum falsifiers.** First compare frozen D-PPR/PPR/RWR/Katz/Local-Path against NCNC, R-HSPE, and DSR on identical fresh splits. A fusion claim requires a parameter-matched control and a shuffled/candidate-independent fusion control. If D-PPR adds no gain over the diffusion-only baseline or its gain disappears against degree-only and matched-negative controls, stop the branch.

### 3. Prediction from native hypergraphs, only after changing the input source/task

**Possible question.** On data that actually preserve observed group events as hyperedges, can a predictor use the identity/incidence of original events to predict a withheld pair-membership or missing multiway event? This is scientifically distinct from applying another “hypergraph” transform to Cora/PubMed/CiteSeer’s pairwise citation edges.

**Verified prior art.** Direct pairwise link prediction from hypergraphs without graph transformation is already addressed by Sharma et al. (IEEE Access 2024), which adapts graph LP techniques to hypergraph data. [IEEE primary record](https://doi.org/10.1109/ACCESS.2024.3385320). Hyperlink completion has further direct overlap: HP2PH (published 2025; preferential weighted hypergraph random walk with restart and a two-head member predictor) [Springer primary article](https://doi.org/10.1007/s40747-025-02118-x); a generative temporal hyperedge-copying model evaluates hypergraph link prediction (He, Chodrow & Mucha, *Physical Review E* 112, 024305, 2025) [APS primary article](https://doi.org/10.1103/4lkd-mtzq). Recent hypercentrality-weighted shared-neighbor LP is also explicit in CLPH (2026) [Springer primary article](https://doi.org/10.1007/s42979-025-04697-5). For higher-arity inductive knowledge hypergraphs, HYPER is an ICLR 2026 paper that generalizes to unseen entities and relation types [ICLR primary page](https://proceedings.iclr.cc/paper_files/paper/2026/hash/cdf80d651420b47da80f789f2631b1b5-Abstract-Conference.html).

**Inference / novelty risk.** On the current pairwise citation graph benchmark, this direction fails its data premise: graph-derived stars are reconstructible from the pairwise projection, so a new incidence encoder cannot claim independent observed higher-order information. On genuine hypergraphs, “use incidence”, “hypergraph random walk”, “hypercentrality-weighted overlap”, “temporal hyperedge copying”, and “higher-arity completion” all have recent direct prior art. Novelty risk is **high**, and the contribution would require a more precise target/data distinction than simply calling an encoder hypergraph-native.

**Minimum falsifiers.** Require documented original hyperedge provenance and a temporally or structurally valid withheld-event split. Compare against projection-based pairwise LP, direct hypergraph pair scores, HP2PH/HCM-style hyperlink methods as task-appropriate, plus degree/size and duplicate-incidence controls. If no original group-event record exists, do not run this direction on the current corpus.

## Priority matrix

| Direction | Direct relevance to DCDLP | Prior-art overlap | Data/protocol fit | Recommendation |
|---|---:|---:|---:|---|
| Degree-neutral evaluation / degree-null residual diagnostic | High | High for a new score; medium for the evaluation audit | High, with fresh train-derived matched splits | **Best next paper-strengthening step; not a new innovation claim.** |
| D-PPR-style candidate diffusion | Medium-high | Very high, including a 2026 direct pairwise score | High on graphs, but needs careful scaling and degree controls | Add as external comparator only; do not promote as I3 absent a new theorem/mechanism. |
| Native-hypergraph prediction | Low for current citation graphs; potentially high on new genuine group-event data | High, with 2024–2026 direct methods | Poor on current input; requires a different dataset/task | Defer until independent native hyperedges are available and the task is reframed. |

## Recommendation to the parent research review

Do not assert that a novel I3 operator has been found. Treat the existing bounded search as a valid stop. If one follow-up is allowed to strengthen the present paper, pre-register a fresh, train-derived **degree-neutral robustness audit** of frozen NCNC, R-HSPE, and DSR, including the degree-only null, degree-matched sampling/evaluation, and a degree-preserving structure control. This is a validation contribution, not a third algorithm. Keep D-PPR as a strong recent external comparator if resources allow. Do not pursue native-hypergraph modeling on the present citation-graph data.

## Source-verification notes

- Bibliographic facts and abstract-level claims above are linked to proceedings, publisher, or author-deposited primary pages where available.
- “Best next step,” “high/very high overlap risk,” and whether a proposed residual has a distinct contribution are reviewer inferences, not claims made by those papers.
- The scan is targeted rather than systematic. It checks the recent 2025–2026 anchors requested and the project’s own prior-art/negative-result ledgers; it cannot establish global novelty or priority.

