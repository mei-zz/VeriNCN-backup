# BPI V31 prior-art risk audit

NOVELTY_STATUS: NOT_CONFIRMED

The statistic C4 is exactly a binary bipartite K2,2 / butterfly count. This primitive is established; the degree-sequence counterexample proves information beyond degree summaries, not originality of the statistic or a hypergraph-specific information source.

- Sanei-Mehri et al., *Butterfly Counting in Bipartite Networks*, KDD 2018. [Official proceedings listing](https://www.kdd.org/kdd2018/accepted-papers/view/butterfly-counting-in-bipartite-networks), [author manuscript](https://arxiv.org/abs/1801.00338). The paper studies the complete2×2 biclique as a cohesive bipartite motif. Direct statistic-level prior art.
- Wang et al., *Accelerated butterfly counting with vertex priority on bipartite graphs*. [Publisher article](https://link.springer.com/article/10.1007/s00778-022-00746-0). Additional direct prior art for exact butterfly enumeration.
- *Speeding up Switch Markov Chains for Sampling Bipartite Graphs with Given Degree Sequence*, RANDOM 2018. [Official proceedings](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.APPROX-RANDOM.2018.36). Binary row/column-sum-preserving switches are established. A finite switch chain does not demonstrate mixing to a uniform null.

The proposed application counts these motifs in a candidate-masked cross-neighborhood graph and applies two fixed normalizations. Those choices require a broader task-specific priority audit before any originality claim. This bounded audit establishes substantial prior-art risk; it does not certify that no prior link-prediction method used the identical construction.

BPI is fully determined by the masked projected graph. Extra information beyond P3/PBD/BCR is weaker than information beyond the complete graph or a hypergraph-specific contribution. Performance and mechanism must be assessed separately from novelty.

Rewired controls operate on role-labeled binary cross-neighborhood matrices, preserving node IDs, forbidding underlying self-edges and retaining every branch degree. When the two neighborhoods overlap, this is a role-level null and need not correspond to a globally consistent rewiring of one undirected graph. No uniformity, global-graph realizability or full decorrelation claim is made.
