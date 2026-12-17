# Novelty and prior-art audit

## Scope

This is a focused audit of nearest work, not a systematic review or legal priority search. Bibliographic details below were checked against primary proceedings/publisher records where available. It assesses technical overlap, not novelty as a legal conclusion.

## Innovation 1: R-HSPE

| Work | Verified scope/mechanism | Overlap and distinction |
|---|---|---|
| NHP: Neural Hypergraph Link Prediction, Naganand Yadati, Vikram Nitin, Madhav Nimishakavi, Prateek Yadav, Anand Louis, Partha P. Talukdar, CIKM 2020. [ACM proceedings record](https://www.sigweb.hosting.acm.org/toc/cikm20.html) | Neural link prediction on directed/undirected higher-order hyperlinks. | Directly establishes hypergraph link prediction as prior art. Its prediction target is a higher-order hyperlink; R-HSPE predicts a pairwise edge from candidate-local incident-hyperedge-pair tokens. |
| Neighborhood overlap-aware heterogeneous hypergraph neural network for link prediction, Yifan Lu et al., Pattern Recognition 144 (2023), 109818, DOI 10.1016/j.patcog.2023.109818. [Publisher record](https://www.sciencedirect.com/science/article/pii/S0031320323005162) | Heterogeneous hypergraph VAE plus neighborhood-overlap-aware graph encoding for link prediction. | Closely adjacent: hypergraph and overlapped-neighborhood signals are used for link prediction. R-HSPE uses local role-specific hyperedge pairs and a residual score head; it is not a new general assertion that hypergraphs help LP. |
| Hypergraph modeling and hypergraph multi-view attention neural network for link prediction, Lang Chai, Lilan Tu, Xianjia Wang, Qingqing Su, Pattern Recognition 149 (2024), 110292, DOI 10.1016/j.patcog.2024.110292. [Publisher record](https://www.sciencedirect.com/science/article/pii/S0031320324000438) | NSLR constructs hypergraphs from graph structure and HMANN learns node-/hyperedge-level high-order structure for pair link prediction. | Important direct task overlap. The construction and learned node/hyperedge attention differ from R-HSPE's candidate-local multiset residual, but hypergraph-derived structure for pair LP is not itself novel here. |
| Hypergraph Motif Representation Learning, Alessia Antelmi et al., KDD 2025, DOI 10.1145/3690624.3709274. [ACM record](https://doi.org/10.1145/3690624.3709274) | Combines hypergraph and graph convolutions to capture hyperedge correlations within h-motifs; predicts higher-order motifs. | Adjacent higher-order motif context, but a different target and architecture. |
| Deep Sets, Manzil Zaheer et al., NeurIPS 2017. [Official proceedings record](https://proceedings.neurips.cc/paper/2017/hash/f22e4747da1aa27e363d86d40ff442fe-Abstract.html) | Permutation-invariant set representation through shared element maps and invariant pooling. | R-HSPE uses a multiset and symmetric pooling; set invariance is established machinery, not a standalone novelty claim. |
| HNHN: Hypergraph Networks with Hyperedge Neurons, Yihe Dong, Will Sawin, Yoshua Bengio, ICML Graph Representation Learning and Beyond Workshop 2020. [arXiv record](https://arxiv.org/abs/2006.12278) | Hyperedge neuron propagation and cardinality-aware normalization. | Relevant to hyperedge size/cardinality representation; it does not establish R-HSPE's candidate-pair mechanism. |
| Simplicial closure and higher-order link prediction, Austin R. Benson et al., PNAS 2018. [PubMed record](https://pubmed.ncbi.nlm.nih.gov/30413619/) | Predicts closure of higher-order simplicial sets. | Distinct target from pairwise edge prediction; include to bound higher-order completion terminology. |

**I1 classification: IMPLEMENTATION_SPECIFIC.** R-HSPE is technically distinguishable as an exact local encoding recipe. The current evidence does not make the mechanism or its novelty clear enough for a broad principle/priority claim. The closest-substantive distinction is the candidate-specific, endpoint-role incidence multiset and its lightweight score residual, not “using a hypergraph” or “using cardinality”.

## Innovation 2: DSR

| Work | Verified scope/mechanism | Overlap and distinction |
|---|---|---|
| Mixture of Link Predictors on Graphs, Li Ma, Haoyu Han, Juanhui Li, Harry Shomer, Hui Liu, Xiaofeng Gao, Jiliang Tang, NeurIPS 2024. [Official proceedings](https://proceedings.neurips.cc/paper_files/paper/2024/hash/1d0bcb52067128f826c86db234280dce-Abstract-Conference.html) | Link-MoE uses multiple GNN experts and selects/mixes them for each node pair using pairwise information. | Direct, high overlap with the central idea of candidate-conditioned expert weighting for link prediction. DSR's six structural router coordinates, R/G/P experts, and additive residual are a specific instantiation, not a new general routing principle. |
| NCNC, Wang et al., ICLR 2024. [Official proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2024/file/3efb4bdc6bfe13e1ff95b4407c37961d-Paper-Conference.pdf) | Strong candidate-pair-centric structural link prediction backbone. | Candidate conditioning and pairwise structural state are not novel by themselves. DSR's distinction is its three residual sources and router interface. |
| Graph Mixture of Experts: Learning on Large-Scale Graphs with Explicit Diversity Modeling, NeurIPS 2023. [Official proceedings record](https://proceedings.neurips.cc/paper_files/paper/2023/hash/9f4064d145bad5e361206c3303bda7b8-Abstract-Conference.html) | Gating among graph experts across graph tasks including link prediction. | Additional evidence that graph expert gating is an established family. |

**I2 classification: HIGH_OVERLAP_RISK.** DSR is technically a distinct wiring/configuration, but the routing principle overlaps directly with Link-MoE and graph MoE. Its experimental evidence does not establish a new adaptive-fusion principle: final M3−M2 is not Holm-significant; repeated-GRAPH validation is close; independent historical validation did not reproduce an advantage; D7 is invalid.

## Answers to the required questions

- Is R-HSPE technically distinguishable? **Yes**, at the recipe/implementation level.
- Is DSR technically distinguishable? **Yes as a specific architecture configuration**, but its central candidate-conditioned mixture principle is not distinct from Link-MoE.
- Are the differences sufficiently substantive to justify separate method contributions? **I1 may be presented as a bounded representation contribution with uncertain novelty/significance. I2 should not be sold as a separate novel routing principle; present it as an evaluated fusion architecture and controlled comparison unless a future approved study establishes a distinct mechanism.**
- No priority or “first” claim is supported. Expand the related-work treatment before venue submission, especially hypergraph pair-link prediction and pair-conditioned mixtures.
