# Ranking analysis

| Dataset | Contrast | Mean DeltaCE | Median | Wins | Mean DeltaMRR |
|---|---|---:|---:|---:|---:|
| cora | RCP_vs_Z | 0.003120661753 | 0.004849678009 | 2/3 | 0.003252934574 |
| cora | RCP_vs_RAW | 0.0008033300758 | 0.002565376728 | 2/3 | 0.003111632769 |
| cora | RCP_vs_RANDOM | -0.001499149378 | -0.001446722656 | 1/3 | -0.000150103382 |
| cora | RCP_vs_SINGLE | 0.0003567511083 | 0.00138078477 | 2/3 | -0.00110064207 |
| cora | RCP_vs_ABS | -6.570789769e-05 | 0.001945222787 | 2/3 | 0.0008336667557 |
| pubmed | RCP_vs_Z | 0.003420418412 | 0.001551687644 | 2/3 | 0.003841454123 |
| pubmed | RCP_vs_RAW | -0.001654586578 | -0.0003562845017 | 1/3 | 0.0008597086327 |
| pubmed | RCP_vs_RANDOM | -0.0009171156269 | -0.0001521790137 | 1/3 | -9.651649995e-05 |
| pubmed | RCP_vs_SINGLE | -0.001405780625 | 9.429743007e-05 | 2/3 | -0.0002233238583 |
| pubmed | RCP_vs_ABS | 0.00138750338 | 0.001216004565 | 2/3 | -0.0002629891168 |

Positive DeltaMRR indicates an RCP gain. Ranking states compare against RAW per dataset.
