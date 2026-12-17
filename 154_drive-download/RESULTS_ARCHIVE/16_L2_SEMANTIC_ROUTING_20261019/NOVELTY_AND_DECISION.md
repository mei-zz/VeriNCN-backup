# Multiple-agent decision and literature audit — 2026-10-19

## Independent feedback

- l2_direction: hard support/null and score-product variants should stop. Favored source-level dropout to test expert co-adaptation; assessed gain as medium-to-low and overlap with ModDrop high. Warned ordinary gate changes do not establish independent algorithmic novelty.
- hypergraph_literature: favored existing L3 scalar conditioning of L2, with rich gate/shuffle/cosine/source controls. Emphasized native hyperedge-prediction tasks differ from raw-star graph link prediction; generic confidence-aware gating is already established.
- paper_experiment_priority: favored the same semantic-conditioning question after withdrawing an initial score-product suggestion when reminded that its family was already closed. Required uncentered q or q+b controls, same full20 checkpoint and fixed L3 additive term. Prioritized end-to-end integration only after this low-cost screen.

Main-agent choice: one bounded semantic-conditioning screen. Source dropout is deferred because it requires retraining experts and its gain would be hard to distinguish from generic multimodal regularization. No new topology statistic is introduced. This choice is a research hypothesis, not consensus that novelty or improvement is established.

## Primary literature consulted

- [Link-MoE, Mixture of Link Predictors on Graphs](https://arxiv.org/abs/2402.08583), NeurIPS2024: pairwise feature/structural conditioning of expert mixtures is prior art. Local gates are adaptations, not a reproduction of its full benchmark.
- [Discriminative Mixture-of-Experts on Graphs with Reliable Expert Fusion](https://proceedings.mlr.press/v306/deng26u.html), ICML2026: C²GMoE uses group-wise contrastive routing and confidence-aware expert fusion. Do not claim a first contrastive/semantic/confidence gate.
- [Hyper-SAGNN](https://arxiv.org/abs/1911.02613): variable-size hyperedge modeling and contextual/static representations. Compatibility-based higher-order learning has established antecedents; this experiment is pairwise graph link prediction, not that task.
- [Principled Hyperedge Prediction with Structural Spectral Features and Neural Networks](https://arxiv.org/abs/2106.04292), SNALS: higher-order local structure/spectral representation. It does not justify importing native-hypergraph claims into graph-derived stars.
- [Expressive Higher-Order Link Prediction through Hypergraph Symmetry Breaking](https://arxiv.org/abs/2402.11339): expressivity for higher-order links. Reconstructing the same static graph as stars does not create independent higher-order observations.
- [ModDrop](https://arxiv.org/abs/1501.00102): whole-modality dropout exists; source dropout alone is not a new principle.

This is a targeted source-grounded overlap check, not an exhaustive novelty clearance. The main agent verified the first-party/arXiv/PMLR records relevant to the selected direction. No claim of no-collision or priority is made.

## Defensible narrow claim to test

In an existing R/G/P residual host with an unchanged additive L3 head, specifically background-corrected endpoint/neighborhood compatibility may improve *which structural source is used*. Contrast with uncentered and summed context directly; a gain merely from adding any neighborhood information is a weaker but retainable practical result.

The scalar is already in the model through L3; no new graph information is claimed. Any incremental value reflects a different coupling/function class. Semantic gating generally is established, so even positive performance is insufficient to establish a fundamentally new routing algorithm.

## Paper convergence after a positive lead

1. Freeze new coupling, then compare end-to-end additive-only / routing-only / both, rich semantic controls, source duplication and correspondence shuffle.
2. Freeze the resulting final model before further external comparison. Existing BUDDY/LPFormer/classical results remain; SEALpilot is not an official baseline. Evaluate Neo-GNN/ELPH or an official SEAL need against target-paper requirements, not as an automatic endless queue.
3. Report all six ranking metrics, all seeds, candidate/masking provenance, parameters, preprocessing/training/cached inference, memory and cache cost.
4. Build final main/ablation/paired-effect/coverage/efficiency figures from frozen tables only after the final experiment matrix is settled. User still controls the transition to formal writing.
