# V35A Novelty Comparison (Pre-experiment)

This is a bounded prior-art screen, not a priority claim or a comprehensive systematic review.

## Gelato (KDD 2025)

Gelato combines topology/attribute similarity, an N-pair ranking objective, and graph-partition-based hard training-pair selection. It creates a strong prior-art overlap for ordinary listwise/N-pair training and for the general idea of training with harder link candidates. Accordingly A1 is a required generic ranking control, and A2 isolates model-score hardness. V35A's possible distinction is limited to weighting each fixed negative group by train-only similarity between a positive and its candidate negative over frozen R-HSPE/GRAPH/PBD descriptors; this is only a hypothesis pending the structural, shuffled-weight and GRAPH-only controls.

Primary source: https://arxiv.org/abs/2412.00261

## HeaRT (NeurIPS 2023 Datasets and Benchmarks)

HeaRT proposes heuristic-related, positive-tailored hard negatives for link-prediction evaluation. It is principally an evaluation protocol, not evidence that the same candidate-conditioned structural similarity weighting used in V35A is a new training objective. It does establish that heuristic- and structure-informed hard negatives are established in link prediction, increasing the need to distinguish training-time weighting from negative construction and evaluation-time ranking.

Primary source: https://papers.neurips.cc/paper_files/paper/2023/file/0be50b4590f1c5fdf4c8feddd63c4f67-Paper-Datasets_and_Benchmarks.pdf

## Closely related structural-hardness work

HORACE (Structure-Aware Hard Negative Mining for Heterogeneous Graph Contrastive Learning) measures negative hardness using graph-structural similarity (including PPR or Laplacian positional embeddings), then gives structurally harder negatives greater weight and synthesizes additional negatives. Its setting is heterogeneous-graph self-supervised contrastive learning, not supervised pairwise link prediction, and its exact structural metric and sample synthesis differ. Nevertheless, the broad mechanism “structural characteristics identify hard negatives and increase their contribution” is already present. Therefore V35A cannot claim that broad mechanism as novel. Any future claim would need to be narrower, directly supported by the V35A controls, and situated against HORACE and the broader hard-negative literature.

Primary source: https://arxiv.org/abs/2108.13886

## Current novelty position

`HIGH_OVERLAP_RISK` before observing results. If A3 wins only against BCE or generic listwise but not A2/A4/A5, that is not evidence for structure-conditioned weighting. If A3 robustly beats every predeclared comparator on the fresh confirmation set, that supports an empirical signal for this particular candidate-weighting construction; it still does not establish methodological novelty or priority. No performance result has yet been observed.
