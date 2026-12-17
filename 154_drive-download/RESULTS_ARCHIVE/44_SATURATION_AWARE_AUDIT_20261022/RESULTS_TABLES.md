# Results tables (validation-only, 2026-10-22)

## T1. Negative saturation

| dataset | queries | pos CN mean | random-neg CN mean | hard-neg CN mean | random Hits@20 |
|---|---:|---:|---:|---:|---:|
| CiteSeer | 227 | 0.551 | 0.0035 | 0.550 | 1.000 |
| Cora | 263 | 0.639 | 0.0089 | 0.620 | 1.000 |
| PubMed | 2,216 | 0.664 | 0.0024 | 0.641 | 1.000 |

CiteSeer random pool: 84.6% of positives rank first among 20 random negatives;
Hits@10 = 0.997.  The random-negative MRR/AUC has almost no headroom.

## T2. Heuristic baselines (mean over queries; random / hard)

| dataset | score | random MRR | random AP | random AUC | hard MRR | hard AP | hard AUC |
|---|---|---:|---:|---:|---:|---:|---:|
| CiteSeer | CN | 0.4159 | 0.3868 | 0.7948 | 0.0915 | 0.0567 | 0.6091 |
| CiteSeer | AA | 0.4210 | 0.4138 | 0.7951 | 0.1990 | 0.0748 | 0.6558 |
| CiteSeer | RA | 0.4210 | 0.4171 | 0.7952 | 0.1964 | 0.0813 | 0.6610 |
| Cora | CN | 0.4665 | 0.4360 | 0.8149 | 0.0943 | 0.0575 | 0.5876 |
| Cora | AA | 0.4821 | 0.4743 | 0.8157 | 0.2111 | 0.0712 | 0.6374 |
| Cora | RA | 0.4821 | 0.4745 | 0.8157 | 0.2111 | 0.0750 | 0.6435 |
| PubMed | CN | 0.3687 | 0.3539 | 0.7782 | 0.0963 | 0.0602 | 0.5945 |
| PubMed | AA | 0.3703 | 0.3582 | 0.7783 | 0.1445 | 0.0607 | 0.5997 |
| PubMed | RA | 0.3705 | 0.3572 | 0.7783 | 0.1437 | 0.0623 | 0.6042 |

The hard pool is not trivially solvable by CN; AA/RA add signal, but all
heuristics remain far below learned hosts (e.g., CiteSeer M0 hard MRR 0.580).

## T3. Controlled 2×2, 3 seeds, 100 epochs (final a3 grid; mean)

Random canonical pool:

| dataset | arm | MRR | AP | AUC | CE |
|---|---|---|---:|---:|---:|---:|
| CiteSeer | M0 | 0.7896 | 0.7099 | 0.9439 | 0.1808 |
| CiteSeer | RESP_SET | 0.8156 | 0.7220 | 0.9432 | 0.1650 |
| CiteSeer | RAW_SET | **0.8244** | **0.7513** | **0.9478** | **0.1486** |
| Cora | M0 | 0.7818 | 0.7013 | 0.9332 | 0.1276 |
| Cora | RESP_SET | **0.7995** | 0.7126 | 0.9356 | 0.1305 |
| Cora | RAW_SET | 0.7961 | **0.7299** | 0.9333 | **0.1197** |

Structure-matched hard pool:

| dataset | arm | MRR | AP | AUC | CE |
|---|---|---|---:|---:|---:|---:|
| CiteSeer | M0 | 0.5847 | 0.1171 | 0.7459 | — |
| CiteSeer | RESP_SET | 0.5844 | 0.1201 | 0.7511 | — |
| CiteSeer | RAW_SET | **0.6190** | **0.1557** | **0.7764** | — |
| Cora | M0 | 0.5419 | 0.1093 | 0.7298 | — |
| Cora | RESP_SET | **0.5379** | 0.1107 | 0.7439 | — |
| Cora | RAW_SET | 0.5355 | **0.1166** | **0.7476** | — |

Paired deltas (mean; seed wins; a3):

| dataset | contrast | pool | MRR | AP | AUC |
|---|---|---|---:|---:|---:|
| CiteSeer | RESP_SET−M0 | random | +0.0260 (3/3) | +0.0121 (3/3) | −0.0007 (2/3) |
| CiteSeer | RESP_SET−M0 | hard | −0.0003 (1/3) | +0.0030 (2/3) | +0.0052 (2/3) |
| CiteSeer | RAW_SET−M0 | random | +0.0348 (3/3) | +0.0414 (3/3) | +0.0039 (3/3) |
| CiteSeer | RAW_SET−M0 | hard | +0.0343 (3/3) | +0.0386 (3/3) | +0.0305 (3/3) |
| CiteSeer | RAW_SET−RESP_SET | random | +0.0088 (2/3) | +0.0293 (3/3) | +0.0046 (2/3) |
| CiteSeer | RAW_SET−RESP_SET | hard | **+0.0346 (3/3)** | **+0.0356 (3/3)** | **+0.0253 (3/3)** |
| Cora | RESP_SET−M0 | random | +0.0177 (2/3) | +0.0113 (2/3) | +0.0024 (2/3) |
| Cora | RESP_SET−M0 | hard | −0.0040 (1/3) | +0.0014 (2/3) | +0.0141 (3/3) |
| Cora | RAW_SET−M0 | random | +0.0142 (2/3) | +0.0286 (3/3) | +0.0001 (1/3) |
| Cora | RAW_SET−M0 | hard | −0.0064 (2/3) | +0.0073 (2/3) | +0.0178 (3/3) |
| Cora | RAW_SET−RESP_SET | random | −0.0034 (0/3) | +0.0173 (3/3) | −0.0023 (0/3) |
| Cora | RAW_SET−RESP_SET | hard | −0.0024 (1/3) | +0.0059 (2/3) | +0.0037 (1/3) |

Per-query bootstrap CIs for the key hard/strata contrasts (CiteSeer):

- RAW_SET−RESP_SET hard MRR per seed: +0.0508 [0.0096, 0.0902],
  +0.0345 [−0.0080, 0.0789], +0.0185 [−0.0243, 0.0614]; 3/3 seed wins.
- RAW_SET−RESP_SET strata MRR per seed: +0.0518 [0.0224, 0.0814],
  +0.0749 [0.0496, 0.1013], +0.0398 [0.0103, 0.0693]; 3/3, all CIs exclude 0.

**Attribution (final):** the set-encoder component helps on random pools
(RESP_SET/RAW_SET vs M0).  The **input-specific** comparison is
dataset-dependent: RAW_SET clearly beats RESP_SET on CiteSeer hard/strata
(+0.0346/+0.0555, 3/3), but not on Cora (−0.0024/−0.0036, 0–1/3).  Neither the
response input nor the raw input is universally superior.  The robust
contribution is the saturation-aware protocol and the controlled attribution,
not a universal RESP_SET advantage.

## T3b. Difficulty-stratified pool (fixed 10 CN=0 / 6 CN=1 / 4 CN>=2; MRR)

| dataset | arm | CN=0 | CN=1 | CN>=2 |
|---|---|---:|---:|---:|
| CiteSeer | M0 | 0.8477 | 0.4533 | 0.3723 |
| CiteSeer | RESP_SET | 0.8639 | 0.4538 | 0.3738 |
| CiteSeer | RAW_SET | **0.8693** | **0.5092** | **0.4230** |
| Cora | M0 | 0.8403 | 0.5276 | 0.3454 |
| Cora | RESP_SET | 0.8476 | 0.5473 | 0.3550 |
| Cora | RAW_SET | **0.8557** | **0.5482** | **0.3603** |

Paired strata MRR: CiteSeer RAW_SET−RESP_SET +0.0555 (3/3, all per-query CIs
exclude 0); Cora +0.0036 (1/3).  The input-specific difference grows with
negative difficulty on CiteSeer but is negligible on Cora.

## T3c. Random-to-hard MRR drop (saturation effect)

| dataset | M0 | RESP_SET | RAW_SET |
|---|---:|---:|---:|
| CiteSeer | 0.7896 → 0.5847 (−0.205) | 0.8156 → 0.5844 (−0.231) | 0.8244 → 0.6190 (−0.205) |
| Cora | 0.7818 → 0.5419 (−0.240) | 0.7995 → 0.5379 (−0.262) | 0.7961 → 0.5355 (−0.261) |

Random-negative validation overstates all methods by 0.20–0.26 MRR; the hard
pool is where module differences (and the RAW_SET/RESP_SET reversal on
CiteSeer) become visible.

## T4. Legacy CiteSeer 2×2 (archived, 3 seeds, 227 queries, 20 neg/query)

| arm | MRR | AP | AUC | CE |
|---|---:|---:|---:|---:|
| M0 | 0.909283 | 0.842339 | 0.983027 | 0.194581 |
| RAW_SET | 0.915333 | 0.836119 | 0.981398 | 0.165797 |
| RESP_SET | **0.915825** | 0.841449 | **0.983628** | **0.161032** |
| Old 33-param L3 | 0.914547 | **0.859740** | — | — |

RESP_SET−M0: MRR +0.0065 (3/3), AUC +0.0006 (3/3), CE −0.0336 (3/3), AP −0.0009
(1/3).  RESP_SET−RAW_SET: AUC +0.0022 (3/3), MRR +0.0005 (1/3), AP +0.0053
(2/3).  The response-specific advantage is AUC-centric and not an MRR win.

## T5. RA-RESP (ranking-aware training)

Legacy CiteSeer, 100 epochs, 5 seeds (b0/r05) and 3 seeds (r10):

| arm | MRR | AP | AUC | CE |
|---|---:|---:|---:|---:|
| b0 (BCE) | 0.9109 | 0.8375 | 0.9826 | 0.1755 |
| r05 | 0.9133 | 0.8407 | 0.9822 | 0.1778 |
| r10 | 0.9155 | 0.8428 | 0.9838 | 0.2445 |

r05−b0: MRR +0.0025 (4/5), AP +0.0033 (2/5), AUC −0.0004 (2/5), CE +0.0022
(2/5 better).  r10−b0: MRR +0.0020 (2/3), AP +0.0109 (2/3), AUC +0.0010 (3/3),
CE +0.0388 (3/3 worse).

Legacy Cora, 3 seeds:

| arm | MRR | AP | AUC | CE |
|---|---:|---:|---:|---:|
| b0 | 0.8769 | 0.8031 | 0.9702 | 0.1961 |
| r05 | 0.8739 | 0.8064 | 0.9700 | 0.2132 |
| r10 | 0.8779 | 0.8099 | 0.9704 | 0.2087 |

r05−b0 Cora: MRR **−0.0031 (1/3)**, AP +0.0033 (2/3), CE +0.0170 (3/3 worse).
r10−b0 Cora: MRR +0.0009 (1/3), AP +0.0068 (3/3), CE +0.0126 (3/3 worse).

**Verdict:** ranking-aware training is host/dataset-dependent.  It is not a
universal MRR method; r10 is a scoped AP-oriented variant with a CE cost.
