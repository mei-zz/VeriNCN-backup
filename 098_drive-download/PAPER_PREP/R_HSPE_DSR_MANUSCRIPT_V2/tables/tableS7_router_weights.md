**Table S7. Candidate-router weight distributions on validation candidates**

Each weight cell reports mean [5th, 95th percentile]; full means, SDs, medians, and quantiles are in `tableS7_router_weights.csv`. GRAPH low/high is the projected common-neighbor median split. These are descriptive routing behavior, not causal attribution. Counts pool the fixed validation candidates across seeds.

**Cora**

| Subgroup | n | αR mean [p05,p95] | αG mean [p05,p95] | αP mean [p05,p95] |
|---|---:|---:|---:|---:|
| R absent | 14595 | 0.349 [0.339,0.363] | 0.333 [0.318,0.351] | 0.318 [0.303,0.325] |
| R present | 1974 | 0.368 [0.346,0.421] | 0.317 [0.282,0.338] | 0.315 [0.296,0.326] |
| P3 = 0 | 15684 | 0.349 [0.339,0.364] | 0.333 [0.317,0.351] | 0.318 [0.303,0.325] |
| P3 > 0 | 885 | 0.383 [0.350,0.443] | 0.306 [0.267,0.327] | 0.311 [0.290,0.330] |
| GRAPH low | 14595 | 0.349 [0.339,0.363] | 0.333 [0.318,0.351] | 0.318 [0.303,0.325] |
| GRAPH high | 1974 | 0.368 [0.346,0.421] | 0.317 [0.282,0.338] | 0.315 [0.296,0.326] |

**Pubmed**

| Subgroup | n | αR mean [p05,p95] | αG mean [p05,p95] | αP mean [p05,p95] |
|---|---:|---:|---:|---:|
| R absent | 125613 | 0.316 [0.209,0.395] | 0.384 [0.309,0.501] | 0.300 [0.197,0.374] |
| R present | 13995 | 0.588 [0.313,0.986] | 0.217 [0.007,0.377] | 0.195 [0.006,0.330] |
| P3 = 0 | 133758 | 0.323 [0.210,0.404] | 0.379 [0.304,0.501] | 0.298 [0.197,0.373] |
| P3 > 0 | 5850 | 0.801 [0.479,0.994] | 0.103 [0.003,0.272] | 0.096 [0.003,0.252] |
| GRAPH low | 125613 | 0.316 [0.209,0.395] | 0.384 [0.309,0.501] | 0.300 [0.197,0.374] |
| GRAPH high | 13995 | 0.588 [0.313,0.986] | 0.217 [0.007,0.377] | 0.195 [0.006,0.330] |

Router collapse was false for A6 on Cora and PubMed. The A9 context shuffle changed 77.4% of Cora and 71.7% of PubMed validation feature rows.
