# Ranking analysis

| Dataset | Contrast | Mean DeltaCE | CE wins | Mean DeltaMRR | Mean DeltaHits10 | Mean DeltaAUC |
|---|---|---:|---:|---:|---:|---:|
| cora | CC_vs_Z | 0.002077314801 | 2/3 | 0.004318493434 | 3.700743415e-17 | 0.001481154853 |
| cora | CC_vs_RAW | -0.0002400168765 | 2/3 | 0.00417719163 | -0.001267427123 | 5.831128588e-05 |
| cora | CC_vs_DUP | -0.0005158100306 | 0/3 | 0.0006337135615 | 0 | -5.39740828e-05 |
| cora | CC_vs_AA | -0.0008880028093 | 1/3 | 0.0001459461536 | -0.001267427123 | -0.000129634181 |
| cora | AA_vs_RAW | 0.0006479859328 | 2/3 | 0.004031245476 | 0 | 0.0001879454669 |
| pubmed | CC_vs_Z | 0.006378933367 | 3/3 | 0.003049825308 | 0 | 0.0003594326298 |
| pubmed | CC_vs_RAW | 0.001303928378 | 3/3 | 6.807981763e-05 | 0 | 0.0001297789949 |
| pubmed | CC_vs_DUP | 0.003176973767 | 2/3 | -0.0002086327899 | -0.0001504211793 | 0.0001096068767 |
| pubmed | CC_vs_AA | 0.002958964414 | 2/3 | 0.001130101096 | 0 | -5.603460447e-06 |
| pubmed | AA_vs_RAW | -0.001655036037 | 2/3 | -0.001062021279 | 0 | 0.0001353824554 |

{
  "cora": "RANKING_IMPROVED",
  "pubmed": "RANKING_IMPROVED"
}

Ranking state compares CC against RAW; all effects are paired fixed-final5 validation metrics.
