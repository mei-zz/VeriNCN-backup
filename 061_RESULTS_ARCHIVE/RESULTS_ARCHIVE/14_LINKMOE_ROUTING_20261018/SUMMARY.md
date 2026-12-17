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
| DSR_POSTHOC_BAL | 0.800006 ± 0.017056 |
| LM_GATE_S | 0.787320 ± 0.018526 |
| LM_GATE_W | 0.785942 ± 0.019142 |
| LM_GATE_S_BAL | 0.810077 ± 0.014239 |
| LM_GATE_W_BAL | 0.818216 ± 0.017057 |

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
| LM_GATE_W_BAL | 0.940672 ± 0.002101 |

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
| DSR_POSTHOC_BAL | 0.864352 ± 0.010441 |
| LM_GATE_S | 0.858378 ± 0.011116 |
| LM_GATE_W | 0.859543 ± 0.012117 |
| LM_GATE_S_BAL | 0.880153 ± 0.009181 |
| LM_GATE_W_BAL | 0.888015 ± 0.007750 |

## Paired seed contrasts

| Dataset | Family | A | B | Delta | Wins | 95% CI | exact p | Holm |
|---|---|---|---|---:|---:|---|---:|---:|
| cora | primary | DSR_JOINT | FIXED | -0.001835 | 4/10 | [-0.006423, +0.003108] | 0.4785 | 1.0000 |
| cora | primary | DSR_POSTHOC | FIXED | -0.002592 | 4/10 | [-0.011215, +0.006039] | 0.5840 | 1.0000 |
| cora | primary | LM_GATE_S | FIXED | -0.001836 | 4/10 | [-0.009662, +0.006431] | 0.6797 | 1.0000 |
| cora | primary | LM_GATE_W | FIXED | -0.003214 | 4/10 | [-0.011721, +0.005749] | 0.5117 | 1.0000 |
| cora | primary | LM_GATE_W | DSR_JOINT | -0.001379 | 5/10 | [-0.011692, +0.008110] | 0.7988 | 1.0000 |
| cora | primary | LM_GATE_W | DSR_POSTHOC | -0.000622 | 5/10 | [-0.003508, +0.002330] | 0.6973 | 1.0000 |
| cora | secondary | LM_GATE_W_BAL | DSR_JOINT | +0.030895 | 10/10 | [+0.019693, +0.042965] | 0.0020 | n/a |
| cora | secondary | LM_GATE_W_BAL | FIXED | +0.029060 | 10/10 | [+0.018283, +0.041133] | 0.0020 | n/a |
| cora | secondary | LM_GATE_W_BAL | DSR_POSTHOC | +0.031652 | 10/10 | [+0.021654, +0.041946] | 0.0020 | n/a |
| cora | secondary | LM_GATE_S_BAL | DSR_JOINT | +0.022757 | 9/10 | [+0.014811, +0.029541] | 0.0039 | n/a |
| cora | secondary | LM_GATE_S_BAL | FIXED | +0.020921 | 9/10 | [+0.012445, +0.029353] | 0.0039 | n/a |
| cora | secondary | DSR_POSTHOC_BAL | DSR_JOINT | +0.012685 | 10/10 | [+0.008661, +0.017066] | 0.0020 | n/a |
| cora | secondary | DSR_POSTHOC_BAL | FIXED | +0.010850 | 10/10 | [+0.006278, +0.016021] | 0.0020 | n/a |
| cora | secondary | LM_GATE_W_BAL | DSR_POSTHOC_BAL | +0.018210 | 9/10 | [+0.009982, +0.028370] | 0.0039 | n/a |
| pubmed | primary | DSR_JOINT | FIXED | +0.007920 | 10/10 | [+0.006122, +0.009683] | 0.0020 | 0.0352 |
| pubmed | primary | DSR_POSTHOC | FIXED | -0.001660 | 2/10 | [-0.003372, -0.000231] | 0.0723 | 0.8672 |
| pubmed | primary | LM_GATE_S | FIXED | -0.002435 | 2/10 | [-0.004702, -0.000583] | 0.0488 | 0.6348 |
| pubmed | primary | LM_GATE_W | FIXED | -0.001869 | 3/10 | [-0.003635, -0.000194] | 0.0723 | 0.8672 |
| pubmed | primary | LM_GATE_W | DSR_JOINT | -0.009789 | 0/10 | [-0.012577, -0.007066] | 0.0020 | 0.0352 |
| pubmed | primary | LM_GATE_W | DSR_POSTHOC | -0.000209 | 3/10 | [-0.001078, +0.000598] | 0.6562 | 1.0000 |
| pubmed | secondary | LM_GATE_W_BAL | DSR_JOINT | +0.004242 | 9/10 | [+0.002152, +0.006555] | 0.0059 | n/a |
| pubmed | secondary | LM_GATE_W_BAL | FIXED | +0.012162 | 10/10 | [+0.010100, +0.014393] | 0.0020 | n/a |
| pubmed | secondary | LM_GATE_W_BAL | DSR_POSTHOC | +0.013822 | 10/10 | [+0.011676, +0.015991] | 0.0020 | n/a |
| citeseer | primary | DSR_JOINT | FIXED | +0.031251 | 10/10 | [+0.026454, +0.035827] | 0.0020 | 0.0352 |
| citeseer | primary | DSR_POSTHOC | FIXED | -0.001597 | 1/10 | [-0.007481, +0.007097] | 0.8008 | 1.0000 |
| citeseer | primary | LM_GATE_S | FIXED | +0.001146 | 4/10 | [-0.005604, +0.010883] | 0.9316 | 1.0000 |
| citeseer | primary | LM_GATE_W | FIXED | +0.002310 | 3/10 | [-0.004913, +0.013140] | 0.9004 | 1.0000 |
| citeseer | primary | LM_GATE_W | DSR_JOINT | -0.028941 | 1/10 | [-0.036353, -0.019581] | 0.0039 | 0.0586 |
| citeseer | primary | LM_GATE_W | DSR_POSTHOC | +0.003907 | 9/10 | [+0.001928, +0.006290] | 0.0059 | 0.0820 |
| citeseer | secondary | LM_GATE_W_BAL | DSR_JOINT | -0.000469 | 6/10 | [-0.005264, +0.004314] | 0.8887 | n/a |
| citeseer | secondary | LM_GATE_W_BAL | FIXED | +0.030782 | 10/10 | [+0.024207, +0.037879] | 0.0020 | n/a |
| citeseer | secondary | LM_GATE_W_BAL | DSR_POSTHOC | +0.032379 | 10/10 | [+0.027593, +0.036855] | 0.0020 | n/a |
| citeseer | secondary | LM_GATE_S_BAL | DSR_JOINT | -0.008331 | 2/10 | [-0.012846, -0.003538] | 0.0176 | n/a |
| citeseer | secondary | LM_GATE_S_BAL | FIXED | +0.022920 | 10/10 | [+0.017734, +0.029212] | 0.0020 | n/a |
| citeseer | secondary | DSR_POSTHOC_BAL | DSR_JOINT | -0.024132 | 0/10 | [-0.029386, -0.018103] | 0.0020 | n/a |
| citeseer | secondary | DSR_POSTHOC_BAL | FIXED | +0.007119 | 9/10 | [+0.001609, +0.014708] | 0.0332 | n/a |
| citeseer | secondary | LM_GATE_W_BAL | DSR_POSTHOC_BAL | +0.023663 | 10/10 | [+0.020213, +0.027248] | 0.0020 | n/a |

## Query-level descriptive

| Dataset | A | B | Delta | W/T/L | 95% CI |
|---|---|---|---:|---:|---|
| cora | DSR_JOINT | FIXED | -0.001835 | 47/161/55 | [-0.008492, +0.005048] |
| cora | DSR_POSTHOC | FIXED | -0.002592 | 56/157/50 | [-0.009114, +0.003454] |
| cora | LM_GATE_S | FIXED | -0.001836 | 52/161/50 | [-0.007324, +0.003486] |
| cora | LM_GATE_W | FIXED | -0.003214 | 53/158/52 | [-0.009315, +0.002641] |
| cora | LM_GATE_W | DSR_JOINT | -0.001379 | 68/130/65 | [-0.012087, +0.008824] |
| cora | LM_GATE_W | DSR_POSTHOC | -0.000622 | 28/207/28 | [-0.003447, +0.002194] |
| cora | LM_GATE_W_BAL | DSR_JOINT | +0.030895 | 89/147/27 | [+0.019417, +0.042712] |
| cora | LM_GATE_W_BAL | FIXED | +0.029060 | 91/145/27 | [+0.019323, +0.039317] |
| cora | LM_GATE_W_BAL | DSR_POSTHOC | +0.031652 | 90/143/30 | [+0.021643, +0.041981] |
| cora | LM_GATE_S_BAL | DSR_JOINT | +0.022757 | 83/150/30 | [+0.013491, +0.032338] |
| cora | LM_GATE_S_BAL | FIXED | +0.020921 | 88/149/26 | [+0.013289, +0.028953] |
| cora | DSR_POSTHOC_BAL | DSR_JOINT | +0.012685 | 73/155/35 | [+0.005213, +0.020178] |
| cora | DSR_POSTHOC_BAL | FIXED | +0.010850 | 73/156/34 | [+0.005232, +0.016910] |
| cora | LM_GATE_W_BAL | DSR_POSTHOC_BAL | +0.018210 | 68/163/32 | [+0.009253, +0.027248] |
| pubmed | DSR_JOINT | FIXED | +0.007920 | 232/1861/123 | [+0.005244, +0.010721] |
| pubmed | DSR_POSTHOC | FIXED | -0.001660 | 183/1832/201 | [-0.003980, +0.000617] |
| pubmed | LM_GATE_S | FIXED | -0.002435 | 180/1826/210 | [-0.004762, -0.000158] |
| pubmed | LM_GATE_W | FIXED | -0.001869 | 186/1820/210 | [-0.004248, +0.000467] |
| pubmed | LM_GATE_W | DSR_JOINT | -0.009789 | 158/1775/283 | [-0.013092, -0.006530] |
| pubmed | LM_GATE_W | DSR_POSTHOC | -0.000209 | 41/2123/52 | [-0.000664, +0.000252] |
| pubmed | LM_GATE_W_BAL | DSR_JOINT | +0.004242 | 209/1874/133 | [+0.002089, +0.006436] |
| pubmed | LM_GATE_W_BAL | FIXED | +0.012162 | 303/1805/108 | [+0.009388, +0.015013] |
| pubmed | LM_GATE_W_BAL | DSR_POSTHOC | +0.013822 | 307/1807/102 | [+0.011178, +0.016599] |
| citeseer | DSR_JOINT | FIXED | +0.031251 | 60/141/26 | [+0.015993, +0.047126] |
| citeseer | DSR_POSTHOC | FIXED | -0.001597 | 31/172/24 | [-0.008425, +0.005514] |
| citeseer | LM_GATE_S | FIXED | +0.001146 | 32/173/22 | [-0.006185, +0.008354] |
| citeseer | LM_GATE_W | FIXED | +0.002310 | 34/171/22 | [-0.004180, +0.008933] |
| citeseer | LM_GATE_W | DSR_JOINT | -0.028941 | 28/138/61 | [-0.044727, -0.013846] |
| citeseer | LM_GATE_W | DSR_POSTHOC | +0.003907 | 28/182/17 | [+0.000592, +0.007618] |
| citeseer | LM_GATE_W_BAL | DSR_JOINT | -0.000469 | 39/148/40 | [-0.013396, +0.012411] |
| citeseer | LM_GATE_W_BAL | FIXED | +0.030782 | 61/146/20 | [+0.020380, +0.042068] |
| citeseer | LM_GATE_W_BAL | DSR_POSTHOC | +0.032379 | 56/151/20 | [+0.020828, +0.045443] |
| citeseer | LM_GATE_S_BAL | DSR_JOINT | -0.008331 | 35/145/47 | [-0.021419, +0.004307] |
| citeseer | LM_GATE_S_BAL | FIXED | +0.022920 | 56/149/22 | [+0.015014, +0.031713] |
| citeseer | DSR_POSTHOC_BAL | DSR_JOINT | -0.024132 | 28/142/57 | [-0.038664, -0.010598] |
| citeseer | DSR_POSTHOC_BAL | FIXED | +0.007119 | 52/150/25 | [+0.000957, +0.013242] |
| citeseer | LM_GATE_W_BAL | DSR_POSTHOC_BAL | +0.023663 | 51/149/27 | [+0.013333, +0.035230] |

## Gate weights (mean over seeds)

| Dataset | Arm | mean weights (R/G/P) | mean max | mean entropy |
|---|---|---|---:|---:|
| cora | GLOBAL | 0.0077/0.6794/0.3129 | 0.9721 | 0.1291 |
| cora | DSR_POSTHOC | 0.0038/0.6668/0.3294 | 0.9797 | 0.0748 |
| cora | DSR_POSTHOC_BAL | 0.0298/0.6596/0.3106 | 0.9579 | 0.1346 |
| cora | LM_GATE_S | 0.0006/0.6829/0.3165 | 0.9920 | 0.0285 |
| cora | LM_GATE_W | 0.0001/0.6734/0.3265 | 0.9968 | 0.0102 |
| cora | LM_GATE_S_BAL | 0.0302/0.6698/0.3000 | 0.9722 | 0.0813 |
| cora | LM_GATE_W_BAL | 0.0426/0.6590/0.2984 | 0.9849 | 0.0460 |
| pubmed | GLOBAL | 0.0001/0.3999/0.5999 | 0.9994 | 0.0054 |
| pubmed | DSR_POSTHOC | 0.0010/0.3880/0.6111 | 0.9950 | 0.0153 |
| pubmed | LM_GATE_S | 0.0007/0.3927/0.6066 | 0.9979 | 0.0066 |
| pubmed | LM_GATE_W | 0.0012/0.3836/0.6152 | 0.9969 | 0.0075 |
| pubmed | LM_GATE_W_BAL | 0.0362/0.3686/0.5952 | 0.9793 | 0.0528 |
| citeseer | GLOBAL | 0.0248/0.7702/0.2050 | 0.9227 | 0.2728 |
| citeseer | DSR_POSTHOC | 0.0198/0.8324/0.1478 | 0.9442 | 0.1849 |
| citeseer | DSR_POSTHOC_BAL | 0.0557/0.7369/0.2074 | 0.8478 | 0.4017 |
| citeseer | LM_GATE_S | 0.0088/0.7951/0.1961 | 0.9641 | 0.1092 |
| citeseer | LM_GATE_W | 0.0087/0.8709/0.1205 | 0.9806 | 0.0571 |
| citeseer | LM_GATE_S_BAL | 0.0328/0.7522/0.2150 | 0.9013 | 0.2535 |
| citeseer | LM_GATE_W_BAL | 0.0243/0.8013/0.1744 | 0.9222 | 0.1958 |

## Expert residual correlation (mean over seeds)

| Dataset | R-G | R-P | G-P |
|---|---:|---:|---:|
| cora | 0.899 | 0.665 | 0.757 |
| pubmed | 0.776 | 0.660 | 0.841 |
| citeseer | 0.968 | 0.793 | 0.760 |
