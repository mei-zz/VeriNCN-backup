# Table 4. R-HSPE component ablations

Validation-only, 10 seeds per dataset. Paired deltas and wins are versus R0/full R-HSPE. R2 and R5 are code-equivalent count-ablation transforms with identical per-seed outcomes; they are one control, not independent replications. The source CSV preserves every recorded arm and per-seed value.

#### Cora

| Arm | MRR mean ± SD | Δ vs R0 | Wins | CE / AUC |
| --- | --- | --- | --- | --- |
| R0 full | 0.6833 ± 0.0165 | 0.0000 | 0/10 | 0.6693 / 0.8647 |
| R1 zero ranks | 0.6838 ± 0.0172 | 0.0005 | 6/10 | 0.6772 / 0.8642 |
| R2 count ablation | 0.6794 ± 0.0143 | -0.0039 | 2/10 | 0.6945 / 0.8633 |
| R3 mean-only | 0.6820 ± 0.0166 | -0.0013 | 2/10 | 0.6707 / 0.8646 |
| R4 max-only | 0.6837 ± 0.0165 | 0.0005 | 7/10 | 0.6681 / 0.8648 |
| R5 count ablation (duplicate) | 0.6794 ± 0.0143 | -0.0039 | 2/10 | 0.6945 / 0.8633 |
| R6 deduplicate tokens | 0.6840 ± 0.0141 | 0.0007 | 5/10 | 0.6737 / 0.8646 |
| R7 rank shuffle | 0.6836 ± 0.0157 | 0.0003 | 6/10 | 0.6692 / 0.8647 |
| R8 constant input | 0.6668 ± 0.0317 | -0.0165 | 1/10 | 0.7098 / 0.8499 |

#### PubMed

| Arm | MRR mean ± SD | Δ vs R0 | Wins | CE / AUC |
| --- | --- | --- | --- | --- |
| R0 full | 0.8676 ± 0.0284 | 0.0000 | 0/10 | 0.2069 / 0.9799 |
| R1 zero ranks | 0.8654 ± 0.0322 | -0.0023 | 3/10 | 0.2117 / 0.9792 |
| R2 count ablation | 0.8595 ± 0.0294 | -0.0081 | 1/10 | 0.2125 / 0.9789 |
| R3 mean-only | 0.8678 ± 0.0279 | 0.0002 | 5/10 | 0.2064 / 0.9798 |
| R4 max-only | 0.8688 ± 0.0273 | 0.0012 | 7/10 | 0.2022 / 0.9800 |
| R5 count ablation (duplicate) | 0.8595 ± 0.0294 | -0.0081 | 1/10 | 0.2125 / 0.9789 |
| R6 deduplicate tokens | 0.8671 ± 0.0285 | -0.0006 | 3/10 | 0.2025 / 0.9796 |
| R7 rank shuffle | 0.8681 ± 0.0279 | 0.0005 | 7/10 | 0.2066 / 0.9799 |
| R8 constant input | 0.8376 ± 0.0474 | -0.0301 | 0/10 | 0.2309 / 0.9748 |

#### CiteSeer

| Arm | MRR mean ± SD | Δ vs R0 | Wins | CE / AUC |
| --- | --- | --- | --- | --- |
| R0 full | 0.8258 ± 0.0129 | 0.0000 | 0/10 | 0.2659 / 0.9702 |
| R1 zero ranks | 0.8317 ± 0.0088 | 0.0059 | 8/10 | 0.2891 / 0.9712 |
| R2 count ablation | 0.8234 ± 0.0167 | -0.0024 | 4/10 | 0.2697 / 0.9701 |
| R3 mean-only | 0.8272 ± 0.0141 | 0.0014 | 6/10 | 0.2672 / 0.9702 |
| R4 max-only | 0.8266 ± 0.0119 | 0.0008 | 6/10 | 0.2660 / 0.9704 |
| R5 count ablation (duplicate) | 0.8234 ± 0.0167 | -0.0024 | 4/10 | 0.2697 / 0.9701 |
| R6 deduplicate tokens | 0.8290 ± 0.0132 | 0.0032 | 7/10 | 0.2683 / 0.9702 |
| R7 rank shuffle | 0.8268 ± 0.0129 | 0.0010 | 6/10 | 0.2655 / 0.9702 |
| R8 constant input | 0.8384 ± 0.0130 | 0.0126 | 8/10 | 0.3780 / 0.9720 |
