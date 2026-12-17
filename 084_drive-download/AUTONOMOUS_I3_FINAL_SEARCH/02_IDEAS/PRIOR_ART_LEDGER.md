# Targeted prior-art ledger

This is a bounded review, not a global novelty/priority proof. Exact citations and the reviewer's inference are separated below.

| Family / nearby work | Verified source | Relevance to current search | Risk |
|---|---|---|---|
| SEAL enclosing-subgraph LP | [NeurIPS 2018](https://papers.nips.cc/paper_files/paper/2018/hash/53f0d7c537d99e57c5b1a3cbbfaec665-Abstract.html) | Candidate-local structural encoders; makes another generic pair subgraph descriptor difficult to distinguish. | High for generic local encoders |
| NCN/NCNC | [ICLR 2024](https://proceedings.iclr.cc/paper_files/paper/2024/file/9dd67d30e0edd53581363c1b49006e1d-Paper-Conference.pdf) | Current parent and explicit common-neighbor completion architecture. | Direct parent |
| MPLP | [NeurIPS 2024](https://proceedings.neurips.cc/paper_files/paper/2024/hash/85970f7bbc821852c1d17052b88c2451-Abstract-Conference.html) | Quasi-orthogonal message passing for joint structural features; overlaps proposed higher-order/path summaries. | High for scalar/count reparameterizations |
| Link-MoE | [NeurIPS 2024](https://proceedings.neurips.cc/paper_files/paper/2024/hash/2d2c839371bb4a4d48b764aa3c9e1e2d-Abstract-Conference.html) | Direct overlap for generic candidate-conditioned expert mixtures. | High for another router/gate |
| Positive-unlabeled LP (PULL) | [AAAI 2025](https://ojs.aaai.org/index.php/AAAI/article/view/33966) | Directly relevant to edge-incomplete / false-negative-aware training objectives. | High for generic PU loss |
| Open Your Eyes | [ICML 2025](https://proceedings.mlr.press/v267/wei25m.html) | Structural features injected into MPNN link prediction. | High for generic structural feature fusion |
| GPEN | [ICML 2025](https://proceedings.mlr.press/v267/wu25l.html) | Positional/structural encoding for scalable link prediction. | High for generic position encoding |
| CRAFT | [NeurIPS 2025](https://proceedings.neurips.cc/paper_files/paper/2025/hash/036912a83bdbb1fd792baf6532f102d8-Abstract-Conference.html) | Target-aware matching for temporal future link prediction; relevant if event-time data are acquired. | High for temporal matching |
| Sub-Graph Based Diffusion Model for LP | [LoG 2025](https://proceedings.mlr.press/v269/li25a.html) | Conditional likelihood over target-enclosing subgraphs. | High for generic pair-conditioned diffusion/generation |
| Degree-corrected LP evaluation | [ICML 2025, PMLR](https://proceedings.mlr.press/v267/aiyappa25a.html) | Shows benchmark degree bias is an important robustness issue; supports a paper audit, not a new score claim. | High for degree-null score novelty |
| D-PPR | [Physica A 2026](https://doi.org/10.1016/j.physa.2026.131815) | Personalized PageRank/spectral diffusion distance for pair prediction. | Very high for endpoint diffusion-distance variants |
| Direct hypergraph LP | [IEEE Access 2024](https://doi.org/10.1109/ACCESS.2024.3385320) | Direct pair prediction from hypergraphs already exists; source provenance/task must be distinct. | High for generic incidence encoder |

## Search boundary

The literature review additionally examined BUDDY/ELPH, Neo-GNN, NBFNet, LPFormer, graph kernels, higher-order structural learning and hypergraph completion; see `01_AGENTS/NOVELTY_REVIEWS/NOVELTY_REVIEW.md` for the linked source notes. The exact decoder/attribute–structure addendum, if it recommends a candidate, requires a candidate-specific refreshed search before implementation.
