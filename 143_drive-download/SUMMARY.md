# Link-MoE router swap — summary

Validation only. Delta is arm A minus arm B; positive favors A.

## Per-arm MRR (10 seeds)

### cora

| Arm | MRR mean ± SD |
|---|---:|
| HOST | 0.750178 ± 0.029902 |
| DSR_JOINT | 0.787320 ± 0.021165 |
| FIXED | 0.789156 ± 0.020736 |
| R_ONLY | 0.777931 ± 0.022009 |
| G_ONLY | 0.789342 ± 0.018687 |
| P_ONLY | 0.779600 ± 0.021928 |
| GLOBAL | 0.788705 ± 0.017180 |
| DSR_POSTHOC | 0.786564 ± 0.018116 |
| LM_GATE_S | 0.787320 ± 0.018526 |
| LM_GATE_W | 0.785942 ± 0.019142 |

### pubmed

| Arm | MRR mean ± SD |
|---|---:|
| HOST | 0.902309 ± 0.010264 |
| DSR_JOINT | 0.936430 ± 0.002669 |
| FIXED | 0.928510 ± 0.003441 |
| R_ONLY | 0.913960 ± 0.007398 |
| G_ONLY | 0.923032 ± 0.005478 |
| P_ONLY | 0.925683 ± 0.008009 |
| GLOBAL | 0.924602 ± 0.006627 |
| DSR_POSTHOC | 0.926850 ± 0.004537 |
| LM_GATE_S | 0.926075 ± 0.005650 |
| LM_GATE_W | 0.926641 ± 0.003833 |

### citeseer

| Arm | MRR mean ± SD |
|---|---:|
| HOST | 0.833074 ± 0.020573 |
| DSR_JOINT | 0.888483 ± 0.009069 |
| FIXED | 0.857232 ± 0.011818 |
| R_ONLY | 0.856410 ± 0.015033 |
| G_ONLY | 0.852856 ± 0.011251 |
| P_ONLY | 0.857014 ± 0.009213 |
| GLOBAL | 0.854686 ± 0.011195 |
| DSR_POSTHOC | 0.855635 ± 0.010386 |
| LM_GATE_S | 0.858378 ± 0.011116 |
| LM_GATE_W | 0.859543 ± 0.012117 |

## Paired seed contrasts

| Dataset | A | B | Delta | Wins | 95% CI | exact p | Holm |
|---|---|---|---:|---:|---|---:|---:|
| cora | DSR_JOINT | FIXED | -0.001835 | 4/10 | [-0.006423, +0.003108] | 0.4785 | 1.0000 |
| cora | DSR_POSTHOC | FIXED | -0.002592 | 4/10 | [-0.011215, +0.006039] | 0.5840 | 1.0000 |
| cora | LM_GATE_S | FIXED | -0.001836 | 4/10 | [-0.009662, +0.006431] | 0.6797 | 1.0000 |
| cora | LM_GATE_W | FIXED | -0.003214 | 4/10 | [-0.011721, +0.005749] | 0.5117 | 1.0000 |
| cora | LM_GATE_W | DSR_JOINT | -0.001379 | 5/10 | [-0.011692, +0.008110] | 0.7988 | 1.0000 |
| cora | LM_GATE_W | DSR_POSTHOC | -0.000622 | 5/10 | [-0.003508, +0.002330] | 0.6973 | 1.0000 |
| pubmed | DSR_JOINT | FIXED | +0.007920 | 10/10 | [+0.006122, +0.009683] | 0.0020 | 0.0352 |
| pubmed | DSR_POSTHOC | FIXED | -0.001660 | 2/10 | [-0.003372, -0.000231] | 0.0723 | 0.8672 |
| pubmed | LM_GATE_S | FIXED | -0.002435 | 2/10 | [-0.004702, -0.000583] | 0.0488 | 0.6348 |
| pubmed | LM_GATE_W | FIXED | -0.001869 | 3/10 | [-0.003635, -0.000194] | 0.0723 | 0.8672 |
| pubmed | LM_GATE_W | DSR_JOINT | -0.009789 | 0/10 | [-0.012577, -0.007066] | 0.0020 | 0.0352 |
| pubmed | LM_GATE_W | DSR_POSTHOC | -0.000209 | 3/10 | [-0.001078, +0.000598] | 0.6562 | 1.0000 |
| citeseer | DSR_JOINT | FIXED | +0.031251 | 10/10 | [+0.026454, +0.035827] | 0.0020 | 0.0352 |
| citeseer | DSR_POSTHOC | FIXED | -0.001597 | 1/10 | [-0.007481, +0.007097] | 0.8008 | 1.0000 |
| citeseer | LM_GATE_S | FIXED | +0.001146 | 4/10 | [-0.005604, +0.010883] | 0.9316 | 1.0000 |
| citeseer | LM_GATE_W | FIXED | +0.002310 | 3/10 | [-0.004913, +0.013140] | 0.9004 | 1.0000 |
| citeseer | LM_GATE_W | DSR_JOINT | -0.028941 | 1/10 | [-0.036353, -0.019581] | 0.0039 | 0.0586 |
| citeseer | LM_GATE_W | DSR_POSTHOC | +0.003907 | 9/10 | [+0.001928, +0.006290] | 0.0059 | 0.0820 |

## Query-level descriptive

| Dataset | A | B | Delta | W/T/L | 95% CI |
|---|---|---|---:|---:|---|
| cora | DSR_JOINT | FIXED | -0.001835 | 47/161/55 | [-0.008492, +0.005048] |
| cora | DSR_POSTHOC | FIXED | -0.002592 | 56/157/50 | [-0.009114, +0.003454] |
| cora | LM_GATE_S | FIXED | -0.001836 | 52/161/50 | [-0.007324, +0.003486] |
| cora | LM_GATE_W | FIXED | -0.003214 | 53/158/52 | [-0.009315, +0.002641] |
| cora | LM_GATE_W | DSR_JOINT | -0.001379 | 68/130/65 | [-0.012087, +0.008824] |
| cora | LM_GATE_W | DSR_POSTHOC | -0.000622 | 28/207/28 | [-0.003447, +0.002194] |
| pubmed | DSR_JOINT | FIXED | +0.007920 | 232/1861/123 | [+0.005244, +0.010721] |
| pubmed | DSR_POSTHOC | FIXED | -0.001660 | 183/1832/201 | [-0.003980, +0.000617] |
| pubmed | LM_GATE_S | FIXED | -0.002435 | 180/1826/210 | [-0.004762, -0.000158] |
| pubmed | LM_GATE_W | FIXED | -0.001869 | 186/1820/210 | [-0.004248, +0.000467] |
| pubmed | LM_GATE_W | DSR_JOINT | -0.009789 | 158/1775/283 | [-0.013092, -0.006530] |
| pubmed | LM_GATE_W | DSR_POSTHOC | -0.000209 | 41/2123/52 | [-0.000664, +0.000252] |
| citeseer | DSR_JOINT | FIXED | +0.031251 | 60/141/26 | [+0.015993, +0.047126] |
| citeseer | DSR_POSTHOC | FIXED | -0.001597 | 31/172/24 | [-0.008425, +0.005514] |
| citeseer | LM_GATE_S | FIXED | +0.001146 | 32/173/22 | [-0.006185, +0.008354] |
| citeseer | LM_GATE_W | FIXED | +0.002310 | 34/171/22 | [-0.004180, +0.008933] |
| citeseer | LM_GATE_W | DSR_JOINT | -0.028941 | 28/138/61 | [-0.044727, -0.013846] |
| citeseer | LM_GATE_W | DSR_POSTHOC | +0.003907 | 28/182/17 | [+0.000592, +0.007618] |

## Gate weights (mean over seeds)

| Dataset | Arm | mean weights (R/G/P) | mean max | mean entropy |
|---|---|---|---:|---:|
| cora | GLOBAL | 0.0077/0.6794/0.3129 | 0.9721 | 0.1291 |
| cora | DSR_POSTHOC | 0.0038/0.6668/0.3294 | 0.9797 | 0.0748 |
| cora | LM_GATE_S | 0.0006/0.6829/0.3165 | 0.9920 | 0.0285 |
| cora | LM_GATE_W | 0.0001/0.6734/0.3265 | 0.9968 | 0.0102 |
| pubmed | GLOBAL | 0.0001/0.3999/0.5999 | 0.9994 | 0.0054 |
| pubmed | DSR_POSTHOC | 0.0010/0.3880/0.6111 | 0.9950 | 0.0153 |
| pubmed | LM_GATE_S | 0.0007/0.3927/0.6066 | 0.9979 | 0.0066 |
| pubmed | LM_GATE_W | 0.0012/0.3836/0.6152 | 0.9969 | 0.0075 |
| citeseer | GLOBAL | 0.0248/0.7702/0.2050 | 0.9227 | 0.2728 |
| citeseer | DSR_POSTHOC | 0.0198/0.8324/0.1478 | 0.9442 | 0.1849 |
| citeseer | LM_GATE_S | 0.0088/0.7951/0.1961 | 0.9641 | 0.1092 |
| citeseer | LM_GATE_W | 0.0087/0.8709/0.1205 | 0.9806 | 0.0571 |

## Expert residual correlation (mean over seeds)

| Dataset | R-G | R-P | G-P |
|---|---:|---:|---:|
| cora | 0.899 | 0.665 | 0.757 |
| pubmed | 0.776 | 0.660 | 0.841 |
| citeseer | 0.968 | 0.793 | 0.760 |
