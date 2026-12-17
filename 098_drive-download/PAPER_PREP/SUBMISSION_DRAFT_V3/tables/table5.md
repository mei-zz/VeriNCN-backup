# Table 5. DSR routing and mechanism controls

Validation-only, 10 seeds per dataset. D2 is full DSR; all recorded equal/global routing, expert removals, shuffled/constant context, duplicate-source, and router-state controls are included. Paired deltas and wins use D2. Matching declared counts does not imply equal effective capacity. See the source CSV for per-seed MRR, CE, and AUC.

#### Cora

| Arm | MRR mean ± SD | Δ vs D2 | Wins | CE / AUC |
| --- | --- | --- | --- | --- |
| D2/full DSR | 0.6855 ± 0.0151 | 0.0000 | 0/10 | 0.6828 / 0.8634 |
| D0/equal weights | 0.6852 ± 0.0145 | -0.0003 | 5/10 | 0.6840 / 0.8633 |
| D1/global weights | 0.6853 ± 0.0145 | -0.0002 | 6/10 | 0.6835 / 0.8634 |
| without R | 0.6866 ± 0.0129 | 0.0010 | 4/10 | 0.6969 / 0.8613 |
| without G | 0.6846 ± 0.0140 | -0.0009 | 4/10 | 0.6888 / 0.8630 |
| without P | 0.6831 ± 0.0164 | -0.0024 | 3/10 | 0.6876 / 0.8630 |
| D6/shuffled context | 0.6857 ± 0.0150 | 0.0002 | 2/10 | 0.6829 / 0.8634 |
| D7/constant context | 0.6855 ± 0.0151 | 0.0000 | 0/10 | 0.6828 / 0.8634 |
| D8/duplicate GRAPH | 0.6841 ± 0.0172 | -0.0014 | 5/10 | 0.6886 / 0.8625 |
| D9/duplicate R | 0.6820 ± 0.0170 | -0.0036 | 4/10 | 0.6650 / 0.8653 |
| without R router input | 0.6859 ± 0.0147 | 0.0003 | 6/10 | 0.6831 / 0.8635 |
| without path router input | 0.6851 ± 0.0153 | -0.0004 | 2/10 | 0.6830 / 0.8633 |
| without degree router input | 0.6866 ± 0.0153 | 0.0010 | 5/10 | 0.6828 / 0.8634 |

#### PubMed

| Arm | MRR mean ± SD | Δ vs D2 | Wins | CE / AUC |
| --- | --- | --- | --- | --- |
| D2/full DSR | 0.8773 ± 0.0260 | 0.0000 | 0/10 | 0.2026 / 0.9809 |
| D0/equal weights | 0.8741 ± 0.0294 | -0.0032 | 3/10 | 0.2024 / 0.9804 |
| D1/global weights | 0.8736 ± 0.0285 | -0.0037 | 1/10 | 0.2029 / 0.9802 |
| without R | 0.8772 ± 0.0288 | -0.0001 | 6/10 | 0.2097 / 0.9806 |
| without G | 0.8763 ± 0.0266 | -0.0010 | 4/10 | 0.2021 / 0.9808 |
| without P | 0.8757 ± 0.0262 | -0.0016 | 1/10 | 0.2070 / 0.9807 |
| D6/shuffled context | 0.8763 ± 0.0266 | -0.0010 | 1/10 | 0.1992 / 0.9807 |
| D7/constant context | 0.8773 ± 0.0260 | 0.0000 | 0/10 | 0.2026 / 0.9809 |
| D8/duplicate GRAPH | 0.8772 ± 0.0266 | -0.0001 | 5/10 | 0.2039 / 0.9808 |
| D9/duplicate R | 0.8729 ± 0.0268 | -0.0044 | 1/10 | 0.2000 / 0.9804 |
| without R router input | 0.8750 ± 0.0278 | -0.0023 | 2/10 | 0.2107 / 0.9805 |
| without path router input | 0.8740 ± 0.0283 | -0.0033 | 0/10 | 0.2019 / 0.9805 |
| without degree router input | 0.8779 ± 0.0256 | 0.0006 | 6/10 | 0.1936 / 0.9811 |

#### CiteSeer

| Arm | MRR mean ± SD | Δ vs D2 | Wins | CE / AUC |
| --- | --- | --- | --- | --- |
| D2/full DSR | 0.8419 ± 0.0125 | 0.0000 | 0/10 | 0.2571 / 0.9725 |
| D0/equal weights | 0.8290 ± 0.0061 | -0.0129 | 1/10 | 0.2739 / 0.9710 |
| D1/global weights | 0.8282 ± 0.0070 | -0.0136 | 1/10 | 0.2703 / 0.9709 |
| without R | 0.8435 ± 0.0172 | 0.0017 | 6/10 | 0.2760 / 0.9739 |
| without G | 0.8377 ± 0.0120 | -0.0041 | 2/10 | 0.2628 / 0.9723 |
| without P | 0.8388 ± 0.0113 | -0.0031 | 3/10 | 0.2576 / 0.9725 |
| D6/shuffled context | 0.8400 ± 0.0137 | -0.0019 | 2/10 | 0.2566 / 0.9722 |
| D7/constant context | 0.8419 ± 0.0125 | 0.0000 | 0/10 | 0.2571 / 0.9725 |
| D8/duplicate GRAPH | 0.8442 ± 0.0099 | 0.0023 | 5/10 | 0.2680 / 0.9737 |
| D9/duplicate R | 0.8278 ± 0.0116 | -0.0140 | 1/10 | 0.2590 / 0.9702 |
| without R router input | 0.8401 ± 0.0145 | -0.0018 | 5/10 | 0.2618 / 0.9719 |
| without path router input | 0.8392 ± 0.0132 | -0.0027 | 4/10 | 0.2553 / 0.9726 |
| without degree router input | 0.8286 ± 0.0074 | -0.0132 | 0/10 | 0.2657 / 0.9706 |
