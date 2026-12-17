# BCR source notes

The finite concentration expression sum n_i(n_i−1)/[N(N−1)] is an established distinct-pair coincidence statistic. Its historical source is [E. H. Simpson, Measurement of Diversity, Nature163:688 (1949), DOI10.1038/163688a0](https://www.nature.com/articles/163688a0). Publisher metadata was verified; full text access at the publisher was unavailable in this session.

The same formula is reproduced as Equation2 in the primary author manuscript [A. Tiffeau-Mayer, Unbiased estimation of sampling variance for Simpson's diversity index, arXiv2310.03439v3](https://arxiv.org/html/2310.03439). This manuscript studies sampling variance of ecological coincidence estimators; it does not propose the V30C link-prediction construction.

Our application interprets all valid simple paths as a finite population: two uniformly chosen distinct paths collide at an endpoint branch with probability C. No stochastic unbiasedness claim about link prediction follows. Mapping between this collision statistic and V30B's effective branch count is derived and checked in ALGEBRA_AUDIT.md.

Given exact P3, the symmetric two-dimensional BCR and old PBD descriptors reconstruct one another. A measured BCR/PBD performance difference therefore does not establish new information relative to the joint(P3,PBD) descriptor. It can reflect scaling, parameterization or model accessibility. Conditional variation beyond GRAPH/P3 alone remains an empirical precheck, and is not a proof of new graph information or originality.

No claim of a novel mathematical statistic is made. V30B's path-diversity and link-prediction prior-art review remains relevant.
