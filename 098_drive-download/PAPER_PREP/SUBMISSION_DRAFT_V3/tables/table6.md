# Table 6. Robustness and transfer

All results are validation-only.

### Panel A. NCN host generalization (10 seeds)

| Dataset | Method | MRR mean ± SD |
| --- | --- | --- |
| Cora | NCN | 0.6326 ± 0.0393 |
| Cora | NCN+R-HSPE | 0.6744 ± 0.0259 |
| PubMed | NCN | 0.8768 ± 0.0301 |
| PubMed | NCN+R-HSPE | 0.8874 ± 0.0222 |
| CiteSeer | NCN | 0.8479 ± 0.0156 |
| CiteSeer | NCN+R-HSPE | 0.8279 ± 0.0119 |

### Panel B. Train-derived inner-validation splits (3 seeds per split)

Each split and method is reported separately; split seed is not an optimization seed.

#### Cora

| Split | Method | MRR mean ± within-split SD | n |
| --- | --- | --- | --- |
| 320032 | M0 | 0.5900 ± 0.0196 | 3 |
| 320033 | M0 | 0.5740 ± 0.0434 | 3 |
| 320034 | M0 | 0.5769 ± 0.0355 | 3 |
| 320032 | M1 | 0.6726 ± 0.0095 | 3 |
| 320033 | M1 | 0.6514 ± 0.0064 | 3 |
| 320034 | M1 | 0.6468 ± 0.0052 | 3 |
| 320032 | M3 | 0.6753 ± 0.0104 | 3 |
| 320033 | M3 | 0.6507 ± 0.0036 | 3 |
| 320034 | M3 | 0.6462 ± 0.0042 | 3 |

#### PubMed

| Split | Method | MRR mean ± within-split SD | n |
| --- | --- | --- | --- |
| 320032 | M0 | 0.7006 ± 0.1023 | 3 |
| 320033 | M0 | 0.6839 ± 0.0925 | 3 |
| 320034 | M0 | 0.6876 ± 0.0931 | 3 |
| 320032 | M1 | 0.7512 ± 0.0537 | 3 |
| 320033 | M1 | 0.7497 ± 0.0536 | 3 |
| 320034 | M1 | 0.7468 ± 0.0550 | 3 |
| 320032 | M3 | 0.7675 ± 0.0459 | 3 |
| 320033 | M3 | 0.7636 ± 0.0444 | 3 |
| 320034 | M3 | 0.7637 ± 0.0486 | 3 |

#### CiteSeer

| Split | Method | MRR mean ± within-split SD | n |
| --- | --- | --- | --- |
| 320032 | M0 | 0.8478 ± 0.0061 | 3 |
| 320033 | M0 | 0.8059 ± 0.0063 | 3 |
| 320034 | M0 | 0.8172 ± 0.0022 | 3 |
| 320032 | M1 | 0.8171 ± 0.0155 | 3 |
| 320033 | M1 | 0.7934 ± 0.0111 | 3 |
| 320034 | M1 | 0.7993 ± 0.0069 | 3 |
| 320032 | M3 | 0.8089 ± 0.0209 | 3 |
| 320033 | M3 | 0.7924 ± 0.0035 | 3 |
| 320034 | M3 | 0.7886 ± 0.0088 | 3 |
