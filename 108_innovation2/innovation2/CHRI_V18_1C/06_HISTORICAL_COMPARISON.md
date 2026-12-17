# Historical comparison: V18 vs V18.1 reproduction vs V18.1C

All rows are validation-only means across seeds 0, 1, 2. CE lower is better; MRR higher is better.
V18.1 reproduction values are the single reproduction-attempt outputs, not a completed Phase-A optimization run.
V18.1 has no NULL replay (`—`). Canonical A0/A1/A2/A3 correspond to Z/RAW/SHUFFLE/NULL.

## Cora

| Arm | V18 CE / MRR | V18.1 reproduction CE / MRR | V18.1C CE / MRR |
|---|---:|---:|---:|
| A0 (Z) | 0.346674 / 0.730551 | 0.346674 / 0.730551 | 0.346406 / 0.732104 |
| A1 (RAW) | 0.345053 / 0.731636 | 0.345053 / 0.731636 | 0.344088 / 0.732246 |
| A2 (SHUFFLE) | 0.346146 / 0.732728 | 0.346146 / 0.732728 | 0.345651 / 0.732962 |
| A3 (NULL) | 0.345859 / 0.731133 | — | 0.345926 / 0.730816 |

## Pubmed

| Arm | V18 CE / MRR | V18.1 reproduction CE / MRR | V18.1C CE / MRR |
|---|---:|---:|---:|
| A0 (Z) | 0.132767 / 0.917665 | 0.133373 / 0.917665 | 0.134019 / 0.917533 |
| A1 (RAW) | 0.130095 / 0.920919 | 0.129817 / 0.920743 | 0.128944 / 0.920515 |
| A2 (SHUFFLE) | 0.133508 / 0.918305 | 0.133127 / 0.918084 | 0.132904 / 0.918156 |
| A3 (NULL) | 0.132174 / 0.917706 | — | 0.131860 / 0.917689 |

Historical V18 remains unchanged as prior evidence. V18.1 reports `V18_1_REPRODUCTION_MISMATCH` and its Phase-A optimization variants were not run. V18.1C starts a fresh canonical validation-only baseline with deterministic segment reductions; it does not claim numerical reproduction of the old atomic-reduction trajectories.
