# Next-stage host/readout results

## Host (mean over available seeds, validation H100)

| Dataset | 20 ep | 100 ep | 200 ep |
|---|---:|---:|---:|
| Cora | 0.8539 | 0.9064 | 0.9070 |
| Citeseer | 0.9216 | 0.9531 | 0.9560 |
| Pubmed | 0.7320 | 0.8270 | 0.8370 |

## Readout on NCNC200 (mean seeds available)

| Dataset | none | summary | mlp | unary | real | shuffled |
|---|---:|---:|---:|---:|---:|---:|
| Cora | 0.9070 | 0.9184 | 0.9222 | 0.9089 | 0.9108 | 0.9083 |
| Citeseer | 0.9560 | 0.9538 | 0.9560 | 0.9575 | 0.9604 | 0.9590 |
| Pubmed | 0.8296 | 0.8269 | 0.8260 | 0.8317 | 0.8299 | 0.8306 |

## Hard-negative readout (Cora/Citeseer, 3 seeds)

| Dataset | unary | real | shuffled |
|---|---:|---:|---:|
| Cora | 0.9096 | 0.9083 | 0.9083 |
| Citeseer | 0.9626 | 0.9656 | 0.9626 |

## Seed0 Host x Readout interaction (H100)

| Dataset | weak gain | strong gain | delta interaction |
|---|---:|---:|---:|
| Cora | 0.0323 | 0.0057 | -0.0266 |
| Citeseer | 0.0308 | 0.0022 | -0.0286 |
| Pubmed | 0.0681 | 0.0002 | -0.0679 |