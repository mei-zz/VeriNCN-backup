# Prior-art comparison: Link-MoE and frozen DSR

## Verified source

Ma et al., “Mixture of Link Predictors on Graphs,” *Advances in Neural Information Processing Systems 37* (NeurIPS 2024), official paper and proceedings record:

- [NeurIPS paper PDF](https://proceedings.neurips.cc/paper_files/paper/2024/file/1d0bcb52067128f826c86db234280dce-Paper-Conference.pdf)
- [NeurIPS proceedings page](https://proceedings.neurips.cc/paper_files/paper/2024/hash/1d0bcb52067128f826c86db234280dce-Abstract-Conference.html)

The paper describes a link-prediction mixture in which a gate assigns normalized, pair-dependent weights to link-prediction experts. Its gate uses pair features and structural heuristics; the implementation combines a feature branch with a heuristic branch and a softmax output. The paper's displayed heuristic inputs include local CN/AA/RA and global shortest-path/Katz/PPR signals. The output is the weighted sum of expert scores followed by sigmoid.

## Method overlap

| Property | Link-MoE | Frozen DSR in this experiment |
|---|---|---|
| Task | Graph link prediction | Graph link prediction |
| Routing unit | Candidate node pair | Candidate node pair |
| Gate | Learned pair-conditioned softmax gate | Frozen V32 candidate-conditioned softmax router |
| Gate evidence | Pair feature product plus structural heuristics | Six symmetric, target-masked context coordinates: R-token count, support, P3, P4, endpoint degree sum and degree imbalance |
| Experts | Flexible link predictors/GNN predictors | R-HSPE, GRAPH and PBD residual branches; F4 substitutes three separately parameterized GRAPH branches |
| Aggregation | Weighted expert prediction, then sigmoid | Weighted structural residual added to the NCNC score |
| Mechanism question addressed here | Pair-adaptive selection across predictors | Whether this particular frozen R/G/P router adds value over fixed/global/shuffled/repeated-GRAPH controls |

## Novelty boundary

The broad claim “candidate-dependent gating/mixture of link-prediction experts is new” is not defensible after Link-MoE. The residual NCNC coupling, frozen expert choices and six-coordinate context are implementation-specific distinctions. They could support a narrower architecture contribution only if this experiment establishes a robust, controlled gain and the literature audit is expanded to the eventual target venue.

Even a positive result here would not prove priority, a new general routing mechanism, or causal interpretation of router weights. A result that fails F1/F3/F4 specifically cannot support global-weight superiority, context necessity, or R/G/P complementarity, respectively. The performance result and the novelty judgment remain separate.

## Sources

Ma, L., Han, H., Li, J., Shomer, H., Liu, H., Gao, X., & Tang, J. (2024). *Mixture of Link Predictors on Graphs*. Advances in Neural Information Processing Systems 37. DOI: [10.52202/079017-0511](https://doi.org/10.52202/079017-0511).
