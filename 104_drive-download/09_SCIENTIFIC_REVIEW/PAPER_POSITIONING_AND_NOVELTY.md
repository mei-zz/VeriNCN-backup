# Scientific Review and Paper Positioning

## Separate decisions

- DSR full model vs fixed equal fusion: **MIXED**.
- DSR vs fixed fusion: **EXPLORATORY**.
- DSR vs global learned fusion: **EXPLORATORY**.
- Context necessity (F2 vs F3): **UNRESOLVED**.
- Expert complementarity (F2 vs F4): **UNRESOLVED**.
- Novelty: **HIGH_OVERLAP_RISK**.
- Overall all-control promotion gate: **NOT PASSED**.

## Defensible interpretation

The study is confirmation evidence on three source graphs and twelve re-partitions of each source's existing training edges. Split resampling supports sensitivity to the partition process but does not substitute for new graph samples. Ten optimization seeds estimate paired training variability conditional on each partition.

The router weights and branch contribution magnitudes are observational model diagnostics. A high alpha on an expert does not establish a causal mechanism. The strongest mechanism evidence is a reproducible F2 advantage over the relevant controlled arm with the planned paired uncertainty procedure.

## Relationship to Link-MoE

Link-MoE (Ma et al., NeurIPS 2024) already uses pair-dependent gating over link predictors/GNN experts with structural information. DSR may be described precisely as a residual NCNC fusion of frozen R-HSPE, GRAPH and PBD experts using its specified six-coordinate candidate context and shared V32 recipe. Do not claim candidate-conditioned mixture gating itself is novel. The exact relation and observed mechanism results should be explicit in any paper.

## Paper recommendation

Retain DSR as an independent contribution only if F2 clears the preregistered comparisons against the fixed/global/shuffled/repeated-GRAPH controls with the stated uncertainty. Otherwise downgrade it to an auxiliary engineering component and center the paper on the evidence that survives for R-HSPE. Do not rewrite V3.1 automatically.

## Next scientific direction if routing does not confirm

Stop DSR mechanism variants. Prioritize independent-graph transfer and carefully matched comparisons for the frozen R-HSPE contribution, with source graphs whose split protocol and candidate generation are preregistered and whose test labels remain inaccessible until the complete plan is locked. No new experiment is initiated here.
