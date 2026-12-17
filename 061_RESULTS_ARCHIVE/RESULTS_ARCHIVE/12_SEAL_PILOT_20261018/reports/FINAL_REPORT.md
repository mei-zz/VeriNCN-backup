# SEAL validation baseline (20 epochs)

Canonical training graph; frozen canonical validation candidates; target edge removed per candidate; no test.

| Dataset | SEAL MRR | CE | Hits@10 | Hits@20 | AUC | AP |
|---|---:|---:|---:|---:|---:|---:|
| cora | 0.718989 ± 0.006824 | 0.214199 | 0.873764 | 0.979087 | 0.864601 | 0.643320 |
| pubmed | 0.886676 ± 0.002932 | 0.182535 | 0.997924 | 1.000000 | 0.979413 | 0.805179 |
| citeseer | 0.658587 ± 0.007895 | 0.285769 | 0.810132 | 0.973128 | 0.812355 | 0.601768 |

## BUDGET20 20-epoch validation reference (MRR)

| Dataset | NCNC | DSR | Complete | D_COS | COUNT_CONTEXT | FIXED_CONTEXT |
|---|---:|---:|---:|---:|---:|---:|
| cora | 0.753131 | 0.787320 | 0.822200 | 0.809041 | 0.819037 | 0.817324 |
| pubmed | 0.924381 | 0.936430 | 0.944141 | 0.938906 | 0.943680 | 0.941841 |
| citeseer | 0.869716 | 0.888483 | 0.917796 | 0.906459 | 0.917742 | 0.909034 |

## SEAL minus BUDGET20 reference (validation MRR; descriptive)

| Dataset | Control | Delta | Wins | 95% CI | p | Holm |
|---|---|---:|---:|---|---:|---:|
| cora | B0 | -0.034142 | 2/10 | [-0.051961, -0.015854] | 0.0117 | 0.0352 |
| cora | B3 | -0.068331 | 0/10 | [-0.080917, -0.055667] | 0.0020 | 0.0352 |
| cora | D_CONTEXT | -0.103211 | 0/10 | [-0.113912, -0.092067] | 0.0020 | 0.0352 |
| cora | D_COS | -0.090052 | 0/10 | [-0.100202, -0.079834] | 0.0020 | 0.0352 |
| cora | COUNT_CONTEXT | -0.100048 | 0/10 | [-0.106993, -0.093349] | 0.0020 | 0.0352 |
| cora | FIXED_CONTEXT | -0.098334 | 0/10 | [-0.107764, -0.089148] | 0.0020 | 0.0352 |
| pubmed | B0 | -0.037706 | 0/10 | [-0.041412, -0.033610] | 0.0020 | 0.0352 |
| pubmed | B3 | -0.049755 | 0/10 | [-0.051944, -0.047334] | 0.0020 | 0.0352 |
| pubmed | D_CONTEXT | -0.057465 | 0/10 | [-0.059253, -0.055528] | 0.0020 | 0.0352 |
| pubmed | D_COS | -0.052231 | 0/10 | [-0.054390, -0.049555] | 0.0020 | 0.0352 |
| pubmed | COUNT_CONTEXT | -0.057004 | 0/10 | [-0.058928, -0.054997] | 0.0020 | 0.0352 |
| pubmed | FIXED_CONTEXT | -0.055166 | 0/10 | [-0.056867, -0.053260] | 0.0020 | 0.0352 |
| citeseer | B0 | -0.211128 | 0/10 | [-0.219403, -0.202867] | 0.0020 | 0.0352 |
| citeseer | B3 | -0.229896 | 0/10 | [-0.235350, -0.224796] | 0.0020 | 0.0352 |
| citeseer | D_CONTEXT | -0.259209 | 0/10 | [-0.265496, -0.253381] | 0.0020 | 0.0352 |
| citeseer | D_COS | -0.247872 | 0/10 | [-0.256056, -0.239650] | 0.0020 | 0.0352 |
| citeseer | COUNT_CONTEXT | -0.259155 | 0/10 | [-0.265919, -0.252624] | 0.0020 | 0.0352 |
| citeseer | FIXED_CONTEXT | -0.250447 | 0/10 | [-0.256296, -0.245393] | 0.0020 | 0.0352 |

## Boundaries

- Validation only; no test access.
- Dynamic SEAL subgraphs, no cache; 2-hop DRNL with max_dist=10, max_nodes_per_hop=100.
- Training negatives use the BUDGET20 fixed-candidate-pool schedules (20 epochs).
- Seeds are optimization repeats on one graph/split; not independent graph samples.
- The vendored SEAL code is old; a Python 3.11 `random.sample(set)` compatibility shim is used.
- SEAL is an external architecture reference; do not merge its validation numbers into test tables.
