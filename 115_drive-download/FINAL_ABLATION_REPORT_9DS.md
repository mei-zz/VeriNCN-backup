# VeriNCN Stage-4 独立 Test 集全量消融报告（9 数据集）

- 生成时间：2026-12-10 14:10:32
- 已完成：**279 / 279** 次独立消融（3 seeds × 7 阶梯 × 9 图 + 3 seeds × 5 子项 × 6 图）
- 输出目录：`/content/drive/MyDrive/Z-VeriNCN备份/Z/VeriNCN/experiments/FINAL_TEST_EVAL_202612/stage4_ablations_test_9ds`
- 协议：复用 27 个已定型宿主检查点（零宿主重训）；固定 `testresdeg=32` 测试采样 RNG；`ogbl_collab` 主表开启 `use_valedges_as_input=True`，其余 8 图 `False`。
- 指标：`Test Pure Prim` 为各自主指标（8 图 `HITS100`，`ogbl_collab` `HITS50`）的 3-seed 均值 ± SD。

## 1. Suite A：9 图累加阶梯消融

### Cora (`HITS100`)

| Stage | Method | Test Pure Prim | Test Bal Prim | H20 | MRR | qMRR | Deg-M H20 | FP20 Deg | s/ep | VRAM(MiB) | Δ vs prev |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S0 NCNC + margin | `ncnc_margin` | 90.12±1.52 | 90.12±1.52 | 70.14 | 26.40 | 26.40 | 68.78 | 9.1 | 0.74 | 176 | — |
| S1 +SALC(clean) | `ladder_salc_clean` | 89.99±1.72 | 90.18±1.42 | 69.19 | 26.37 | 26.37 | 68.15 | 9.4 | 0.75 | 183 | -0.13 |
| S2 +TVD | `ladder_salc_tvd_clean` | 90.50±0.90 | 91.10±1.39 | 69.38 | 24.39 | 24.39 | 65.34 | 8.1 | 0.75 | 207 | +0.51 |
| S3 +VETU | `ladder_salc_tvd_vetu_clean` | 90.72±1.15 | 90.94±1.36 | 68.43 | 24.92 | 24.92 | 62.91 | 7.4 | 0.76 | 235 | +0.22 |
| S4 VeriNCN | `verincn_clean_bce` | 90.44±1.00 | 90.97±1.31 | 68.56 | 23.59 | 23.59 | 64.80 | 9.8 | 0.70 | 240 | -0.28 |
| S5 VeriNCN-H | `verincn_h_clean_bce` | 90.03±1.56 | 90.03±1.69 | 64.17 | 21.45 | 21.45 | 57.35 | 9.6 | 0.67 | 248 | -0.41 |
| C  channel-shuffled | `ctrl_shuffled_clean` | 90.25±1.64 | 90.31±1.69 | 66.22 | 22.69 | 22.69 | 60.39 | 9.1 | 0.82 | 250 | +0.22 |

### Citeseer (`HITS100`)

| Stage | Method | Test Pure Prim | Test Bal Prim | H20 | MRR | qMRR | Deg-M H20 | FP20 Deg | s/ep | VRAM(MiB) | Δ vs prev |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S0 NCNC + margin | `ncnc_margin` | 93.37±1.93 | 93.41±1.88 | 77.00 | 35.33 | 35.33 | 77.00 | 4.8 | 1.45 | 219 | — |
| S1 +SALC(clean) | `ladder_salc_clean` | 93.37±1.93 | 93.37±1.93 | 77.29 | 35.12 | 35.12 | 77.11 | 4.4 | 1.44 | 222 | +0.00 |
| S2 +TVD | `ladder_salc_tvd_clean` | 94.14±1.37 | 94.43±1.26 | 77.29 | 34.77 | 34.77 | 72.34 | 6.1 | 1.47 | 230 | +0.77 |
| S3 +VETU | `ladder_salc_tvd_vetu_clean` | 94.29±1.54 | 94.47±1.32 | 78.72 | 27.92 | 27.92 | 72.53 | 5.9 | 1.51 | 240 | +0.15 |
| S4 VeriNCN | `verincn_clean_bce` | 94.47±1.27 | 93.81±2.22 | 77.99 | 37.35 | 37.35 | 73.96 | 6.6 | 1.55 | 241 | +0.18 |
| S5 VeriNCN-H | `verincn_h_clean_bce` | 94.40±1.16 | 93.37±1.98 | 77.11 | 35.19 | 35.19 | 70.26 | 6.5 | 1.56 | 244 | -0.07 |
| C  channel-shuffled | `ctrl_shuffled_clean` | 94.21±1.36 | 93.37±1.98 | 76.23 | 38.21 | 38.21 | 75.93 | 4.9 | 1.63 | 245 | -0.18 |

### Pubmed (`HITS100`)

| Stage | Method | Test Pure Prim | Test Bal Prim | H20 | MRR | qMRR | Deg-M H20 | FP20 Deg | s/ep | VRAM(MiB) | Δ vs prev |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S0 NCNC + margin | `ncnc_margin` | 83.06±1.76 | 83.06±1.76 | 55.12 | 17.35 | 17.35 | 36.90 | 15.8 | 5.06 | 642 | — |
| S1 +SALC(clean) | `ladder_salc_clean` | 82.89±1.92 | 83.00±1.73 | 54.22 | 16.34 | 16.34 | 36.38 | 16.4 | 4.85 | 685 | -0.17 |
| S2 +TVD | `ladder_salc_tvd_clean` | 84.36±1.59 | 84.30±1.69 | 57.01 | 21.56 | 21.56 | 39.97 | 17.6 | 4.96 | 726 | +1.47 |
| S3 +VETU | `ladder_salc_tvd_vetu_clean` | 83.91±1.79 | 84.24±1.77 | 57.86 | 20.30 | 20.30 | 39.41 | 17.6 | 5.09 | 777 | -0.45 |
| S4 VeriNCN | `verincn_clean_bce` | 85.16±1.59 | 85.11±1.78 | 60.89 | 28.46 | 28.46 | 43.35 | 16.3 | 5.17 | 785 | +1.25 |
| S5 VeriNCN-H | `verincn_h_clean_bce` | 85.07±1.85 | 84.94±1.76 | 62.03 | 30.04 | 30.04 | 43.56 | 15.7 | 5.11 | 799 | -0.09 |
| C  channel-shuffled | `ctrl_shuffled_clean` | 84.82±1.86 | 84.54±1.70 | 58.73 | 26.56 | 26.56 | 39.07 | 15.6 | 5.16 | 803 | -0.24 |

### Amazon_Photo (`HITS100`)

| Stage | Method | Test Pure Prim | Test Bal Prim | H20 | MRR | qMRR | Deg-M H20 | FP20 Deg | s/ep | VRAM(MiB) | Δ vs prev |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S0 NCNC + margin | `ncnc_margin` | 60.18±3.97 | 60.18±3.97 | 22.51 | 5.23 | 92.82 | 11.07 | 105.2 | 17.14 | 636 | — |
| S1 +SALC(clean) | `ladder_salc_clean` | 59.64±3.93 | 59.33±4.20 | 21.83 | 5.59 | 92.84 | 11.19 | 127.9 | 17.18 | 636 | -0.54 |
| S2 +TVD | `ladder_salc_tvd_clean` | 59.99±4.77 | 60.31±4.56 | 21.67 | 5.75 | 92.81 | 10.88 | 164.5 | 17.19 | 650 | +0.35 |
| S3 +VETU | `ladder_salc_tvd_vetu_clean` | 60.12±4.53 | 60.12±4.53 | 22.76 | 6.98 | 93.00 | 12.32 | 172.3 | 17.24 | 702 | +0.13 |
| S4 VeriNCN | `verincn_clean_bce` | 65.24±2.64 | 65.19±2.67 | 34.26 | 10.40 | 93.69 | 23.68 | 149.3 | 17.29 | 713 | +5.12 |
| S5 VeriNCN-H | `verincn_h_clean_bce` | 64.88±2.96 | 64.88±2.96 | 33.46 | 10.43 | 93.70 | 23.18 | 146.9 | 17.32 | 727 | -0.36 |
| C  channel-shuffled | `ctrl_shuffled_clean` | 64.74±3.00 | 64.74±3.00 | 32.06 | 10.09 | 93.53 | 20.95 | 160.8 | 17.51 | 731 | -0.15 |

### Amazon_Computers (`HITS100`)

| Stage | Method | Test Pure Prim | Test Bal Prim | H20 | MRR | qMRR | Deg-M H20 | FP20 Deg | s/ep | VRAM(MiB) | Δ vs prev |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S0 NCNC + margin | `ncnc_margin` | 72.24±0.92 | 72.29±0.88 | 33.22 | 8.88 | 92.54 | 24.37 | 354.1 | 20.46 | 769 | — |
| S1 +SALC(clean) | `ladder_salc_clean` | 72.61±1.13 | 72.61±1.13 | 34.81 | 11.30 | 92.73 | 25.13 | 322.4 | 16.37 | 820 | +0.37 |
| S2 +TVD | `ladder_salc_tvd_clean` | 71.81±0.20 | 71.91±0.80 | 34.20 | 11.30 | 92.68 | 23.12 | 229.3 | 16.42 | 863 | -0.80 |
| S3 +VETU | `ladder_salc_tvd_vetu_clean` | 71.96±0.62 | 72.15±0.56 | 35.27 | 11.02 | 92.83 | 23.94 | 282.7 | 16.45 | 915 | +0.15 |
| S4 VeriNCN | `verincn_clean_bce` | 74.55±1.10 | 74.85±0.48 | 37.68 | 12.69 | 93.48 | 26.84 | 282.2 | 20.42 | 926 | +2.59 |
| S5 VeriNCN-H | `verincn_h_clean_bce` | 74.71±1.05 | 75.00±0.54 | 39.11 | 12.79 | 93.46 | 26.31 | 291.6 | 20.44 | 940 | +0.16 |
| C  channel-shuffled | `ctrl_shuffled_clean` | 74.93±0.42 | 74.93±0.42 | 39.34 | 11.34 | 93.37 | 25.13 | 227.5 | 16.67 | 943 | +0.22 |

### Coauthor_CS (`HITS100`)

| Stage | Method | Test Pure Prim | Test Bal Prim | H20 | MRR | qMRR | Deg-M H20 | FP20 Deg | s/ep | VRAM(MiB) | Δ vs prev |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S0 NCNC + margin | `ncnc_margin` | 80.37±2.06 | 80.35±1.79 | 59.09 | 26.89 | 93.30 | 50.83 | 19.3 | 8.71 | 1405 | — |
| S1 +SALC(clean) | `ladder_salc_clean` | 80.01±1.95 | 80.23±2.22 | 60.34 | 24.24 | 93.29 | 51.26 | 19.0 | 8.62 | 1437 | -0.36 |
| S2 +TVD | `ladder_salc_tvd_clean` | 80.95±2.28 | 80.83±2.11 | 57.30 | 19.93 | 93.45 | 44.16 | 18.2 | 8.67 | 1480 | +0.94 |
| S3 +VETU | `ladder_salc_tvd_vetu_clean` | 81.13±2.19 | 81.21±2.23 | 57.78 | 20.43 | 93.50 | 47.65 | 19.0 | 8.74 | 1532 | +0.17 |
| S4 VeriNCN | `verincn_clean_bce` | 83.77±0.59 | 83.77±0.59 | 62.83 | 29.59 | 93.83 | 52.71 | 19.0 | 9.35 | 1543 | +2.65 |
| S5 VeriNCN-H | `verincn_h_clean_bce` | 83.84±0.32 | 83.82±0.39 | 62.98 | 25.20 | 93.85 | 54.16 | 21.1 | 9.38 | 1557 | +0.06 |
| C  channel-shuffled | `ctrl_shuffled_clean` | 84.52±0.33 | 84.52±0.37 | 62.51 | 28.69 | 93.87 | 54.48 | 19.3 | 8.96 | 1561 | +0.69 |

### Actor (`HITS100`)

| Stage | Method | Test Pure Prim | Test Bal Prim | H20 | MRR | qMRR | Deg-M H20 | FP20 Deg | s/ep | VRAM(MiB) | Δ vs prev |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S0 NCNC + margin | `ncnc_margin` | 41.91±1.73 | 41.89±2.03 | 20.93 | 7.23 | 63.20 | 10.94 | 111.2 | 4.41 | 297 | — |
| S1 +SALC(clean) | `ladder_salc_clean` | 40.44±0.98 | 40.45±0.98 | 17.82 | 6.56 | 62.72 | 11.19 | 110.8 | 4.38 | 297 | -1.48 |
| S2 +TVD | `ladder_salc_tvd_clean` | 40.32±1.75 | 40.32±1.75 | 18.23 | 6.91 | 62.74 | 10.74 | 112.7 | 4.43 | 345 | -0.11 |
| S3 +VETU | `ladder_salc_tvd_vetu_clean` | 40.16±1.50 | 40.16±1.50 | 18.04 | 6.64 | 62.73 | 10.42 | 112.0 | 4.47 | 369 | -0.16 |
| S4 VeriNCN | `verincn_clean_bce` | 44.30±0.15 | 44.35±0.17 | 21.93 | 6.36 | 63.56 | 9.98 | 61.3 | 4.59 | 369 | +4.14 |
| S5 VeriNCN-H | `verincn_h_clean_bce` | 44.07±0.42 | 44.07±0.42 | 21.76 | 6.33 | 63.74 | 9.93 | 57.7 | 4.59 | 377 | -0.23 |
| C  channel-shuffled | `ctrl_shuffled_clean` | 43.42±0.98 | 44.55±0.68 | 20.07 | 6.23 | 63.44 | 10.05 | 100.0 | 4.60 | 393 | -0.65 |

### Chameleon (`HITS100`)

| Stage | Method | Test Pure Prim | Test Bal Prim | H20 | MRR | qMRR | Deg-M H20 | FP20 Deg | s/ep | VRAM(MiB) | Δ vs prev |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S0 NCNC + margin | `ncnc_margin` | 97.57±0.13 | 97.59±0.15 | 81.89 | 40.08 | 98.14 | 68.41 | 166.6 | 8.96 | 477 | — |
| S1 +SALC(clean) | `ladder_salc_clean` | 97.56±0.11 | 97.59±0.12 | 82.44 | 40.84 | 98.09 | 67.24 | 162.9 | 9.05 | 477 | -0.01 |
| S2 +TVD | `ladder_salc_tvd_clean` | 97.59±0.19 | 97.65±0.13 | 82.36 | 40.70 | 98.08 | 67.36 | 154.5 | 9.09 | 478 | +0.03 |
| S3 +VETU | `ladder_salc_tvd_vetu_clean` | 97.56±0.05 | 97.70±0.11 | 83.29 | 41.31 | 98.14 | 68.20 | 160.0 | 9.09 | 486 | -0.03 |
| S4 VeriNCN | `verincn_clean_bce` | 97.62±0.10 | 97.65±0.14 | 84.77 | 43.49 | 98.13 | 67.31 | 170.5 | 9.05 | 486 | +0.06 |
| S5 VeriNCN-H | `verincn_h_clean_bce` | 97.64±0.11 | 97.60±0.05 | 84.60 | 42.68 | 98.13 | 64.01 | 152.2 | 9.07 | 494 | +0.02 |
| C  channel-shuffled | `ctrl_shuffled_clean` | 97.60±0.12 | 97.52±0.07 | 83.50 | 36.14 | 98.19 | 62.98 | 164.5 | 9.38 | 510 | -0.04 |

### ogbl_collab (`HITS50`)

| Stage | Method | Test Pure Prim | Test Bal Prim | H20 | MRR | qMRR | Deg-M H20 | FP20 Deg | s/ep | VRAM(MiB) | Δ vs prev |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S0 NCNC + margin | `ncnc_margin` | 64.26±3.27 | 64.40±3.25 | 49.92 | 10.88 | 10.88 | 20.58 | 26.8 | 9.67 | 1585 | — |
| S1 +SALC(clean) | `ladder_salc_clean` | 64.37±3.77 | 64.41±3.27 | 42.96 | 10.08 | 10.08 | 18.67 | 25.6 | 9.43 | 1615 | +0.11 |
| S2 +TVD | `ladder_salc_tvd_clean` | 61.84±7.52 | 64.27±3.32 | 46.59 | 9.87 | 9.87 | 19.74 | 29.4 | 9.88 | 1638 | -2.53 |
| S3 +VETU | `ladder_salc_tvd_vetu_clean` | 64.43±3.50 | 64.43±3.50 | 49.63 | 10.83 | 10.83 | 20.65 | 28.7 | 9.84 | 1662 | +2.59 |
| S4 VeriNCN | `verincn_clean_bce` | 65.98±1.52 | 65.78±1.48 | 53.18 | 12.32 | 12.32 | 18.09 | 26.6 | 9.81 | 1673 | +1.55 |
| S5 VeriNCN-H | `verincn_h_clean_bce` | 65.40±1.17 | 65.40±1.17 | 52.81 | 13.35 | 13.35 | 19.65 | 31.3 | 9.40 | 1683 | -0.58 |
| C  channel-shuffled | `ctrl_shuffled_clean` | 65.70±1.80 | 65.71±1.78 | 56.21 | 15.63 | 15.63 | 23.35 | 34.7 | 7.75 | 1683 | +0.30 |

## 2. Suite B：6 图 SALC=clean 五子项留一消融

> 说明：Suite B 子项均按引擎规格 `mu=0.08`、`use_anc_split=True` 运行；参考行 `verincn_h_clean_bce` 为 Suite A 的 `mu=0` 定型模型，Δ 仅作方向性对照（损失项不同，非严格同口径）。

### Cora (`HITS100`)

| Sub-item | Method | Test Pure Prim | Test Bal Prim | H20 | MRR | Deg-M H20 | Δ vs ref |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference | `verincn_h_clean_bce` | 90.03±1.56 | 90.03±1.69 | 64.17 | 21.45 | 57.35 | — |
| B1 w/o 3-hop anchor | `sub_clean_no_3hop_anc` | 90.53±1.07 | 90.53±1.07 | 66.54 | 24.60 | 63.83 | +0.51 |
| B2 w/o LOO debias | `sub_clean_no_loo_debias` | 90.53±1.97 | 90.56±1.10 | 65.62 | 23.37 | 66.35 | +0.51 |
| B3 w/o TVD cons | `sub_clean_no_tvd_cons` | 90.81±1.48 | 90.50±2.02 | 70.33 | 29.07 | 69.41 | +0.79 |
| B4 w/o TVD asym | `sub_clean_no_tvd_asym` | 90.53±1.09 | 90.62±0.95 | 68.84 | 27.08 | 63.04 | +0.51 |
| B5 w/o TVD LN | `sub_clean_no_tvd_ln` | 90.75±0.30 | 90.50±2.03 | 67.08 | 25.34 | 58.27 | +0.73 |

### Pubmed (`HITS100`)

| Sub-item | Method | Test Pure Prim | Test Bal Prim | H20 | MRR | Deg-M H20 | Δ vs ref |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference | `verincn_h_clean_bce` | 85.07±1.85 | 84.94±1.76 | 62.03 | 30.04 | 43.56 | — |
| B1 w/o 3-hop anchor | `sub_clean_no_3hop_anc` | 84.39±2.00 | 84.58±1.80 | 57.26 | 19.85 | 34.74 | -0.68 |
| B2 w/o LOO debias | `sub_clean_no_loo_debias` | 85.21±1.95 | 85.09±1.73 | 60.33 | 24.83 | 43.29 | +0.14 |
| B3 w/o TVD cons | `sub_clean_no_tvd_cons` | 84.58±1.96 | 84.96±1.85 | 57.79 | 24.95 | 38.03 | -0.49 |
| B4 w/o TVD asym | `sub_clean_no_tvd_asym` | 84.76±1.95 | 84.65±1.81 | 59.72 | 25.68 | 42.38 | -0.30 |
| B5 w/o TVD LN | `sub_clean_no_tvd_ln` | 84.92±1.54 | 85.00±1.61 | 60.39 | 26.25 | 40.00 | -0.15 |

### Amazon_Photo (`HITS100`)

| Sub-item | Method | Test Pure Prim | Test Bal Prim | H20 | MRR | Deg-M H20 | Δ vs ref |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference | `verincn_h_clean_bce` | 64.88±2.96 | 64.88±2.96 | 33.46 | 10.43 | 23.18 | — |
| B1 w/o 3-hop anchor | `sub_clean_no_3hop_anc` | 63.79±3.04 | 64.14±3.59 | 30.89 | 9.69 | 20.89 | -1.09 |
| B2 w/o LOO debias | `sub_clean_no_loo_debias` | 64.35±2.83 | 64.35±2.83 | 32.85 | 10.18 | 22.91 | -0.53 |
| B3 w/o TVD cons | `sub_clean_no_tvd_cons` | 64.67±3.75 | 64.67±3.75 | 31.98 | 9.21 | 21.84 | -0.21 |
| B4 w/o TVD asym | `sub_clean_no_tvd_asym` | 64.56±3.01 | 64.56±3.01 | 32.41 | 9.93 | 22.22 | -0.32 |
| B5 w/o TVD LN | `sub_clean_no_tvd_ln` | 64.83±2.77 | 64.83±2.77 | 32.67 | 9.54 | 21.43 | -0.05 |

### Amazon_Computers (`HITS100`)

| Sub-item | Method | Test Pure Prim | Test Bal Prim | H20 | MRR | Deg-M H20 | Δ vs ref |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference | `verincn_h_clean_bce` | 74.71±1.05 | 75.00±0.54 | 39.11 | 12.79 | 26.31 | — |
| B1 w/o 3-hop anchor | `sub_clean_no_3hop_anc` | 74.78±0.51 | 74.52±0.07 | 38.63 | 11.40 | 26.20 | +0.07 |
| B2 w/o LOO debias | `sub_clean_no_loo_debias` | 75.07±0.30 | 74.92±0.05 | 39.54 | 10.84 | 25.74 | +0.36 |
| B3 w/o TVD cons | `sub_clean_no_tvd_cons` | 74.13±1.36 | 74.83±0.68 | 38.48 | 10.06 | 23.87 | -0.58 |
| B4 w/o TVD asym | `sub_clean_no_tvd_asym` | 74.51±0.17 | 74.74±0.56 | 38.24 | 10.41 | 24.23 | -0.20 |
| B5 w/o TVD LN | `sub_clean_no_tvd_ln` | 74.96±0.06 | 75.16±0.39 | 38.17 | 10.72 | 25.65 | +0.25 |

### Coauthor_CS (`HITS100`)

| Sub-item | Method | Test Pure Prim | Test Bal Prim | H20 | MRR | Deg-M H20 | Δ vs ref |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference | `verincn_h_clean_bce` | 83.84±0.32 | 83.82±0.39 | 62.98 | 25.20 | 54.16 | — |
| B1 w/o 3-hop anchor | `sub_clean_no_3hop_anc` | 84.20±0.13 | 84.11±0.06 | 63.13 | 34.15 | 58.58 | +0.36 |
| B2 w/o LOO debias | `sub_clean_no_loo_debias` | 84.62±0.21 | 84.62±0.21 | 61.98 | 26.95 | 54.86 | +0.78 |
| B3 w/o TVD cons | `sub_clean_no_tvd_cons` | 84.16±0.54 | 84.34±0.35 | 60.70 | 27.04 | 55.40 | +0.32 |
| B4 w/o TVD asym | `sub_clean_no_tvd_asym` | 84.33±0.62 | 84.21±0.34 | 60.87 | 23.57 | 53.45 | +0.50 |
| B5 w/o TVD LN | `sub_clean_no_tvd_ln` | 84.41±0.44 | 84.32±0.46 | 60.56 | 28.13 | 54.70 | +0.57 |

### Actor (`HITS100`)

| Sub-item | Method | Test Pure Prim | Test Bal Prim | H20 | MRR | Deg-M H20 | Δ vs ref |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference | `verincn_h_clean_bce` | 44.07±0.42 | 44.07±0.42 | 21.76 | 6.33 | 9.93 | — |
| B1 w/o 3-hop anchor | `sub_clean_no_3hop_anc` | 43.55±0.83 | 44.84±0.47 | 19.05 | 6.65 | 10.09 | -0.53 |
| B2 w/o LOO debias | `sub_clean_no_loo_debias` | 44.27±0.53 | 44.69±0.28 | 21.26 | 6.88 | 9.64 | +0.20 |
| B3 w/o TVD cons | `sub_clean_no_tvd_cons` | 44.59±0.26 | 44.65±0.34 | 20.78 | 6.61 | 9.83 | +0.51 |
| B4 w/o TVD asym | `sub_clean_no_tvd_asym` | 44.46±0.84 | 44.46±0.84 | 22.72 | 6.76 | 10.77 | +0.39 |
| B5 w/o TVD LN | `sub_clean_no_tvd_ln` | 44.87±0.21 | 44.15±1.18 | 21.64 | 6.10 | 9.24 | +0.80 |

## 3. 自动结论摘要

### Suite A 阶梯净增益（Test Pure Prim，相对 S0 NCNC+margin）

| Dataset | S1 +SALC | S2 +TVD | S3 +VETU | S4 VeriNCN | S5 VeriNCN-H | Shuffled ctrl |
|---|---:|---:|---:|---:|---:|---:|
| Cora | -0.13 | +0.38 | +0.60 | +0.32 | -0.09 | +0.13 |
| Citeseer | +0.00 | +0.77 | +0.92 | +1.10 | +1.03 | +0.84 |
| Pubmed | -0.17 | +1.30 | +0.85 | +2.09 | +2.01 | +1.76 |
| Amazon_Photo | -0.54 | -0.19 | -0.06 | +5.06 | +4.70 | +4.56 |
| Amazon_Computers | +0.37 | -0.43 | -0.28 | +2.31 | +2.47 | +2.69 |
| Coauthor_CS | -0.36 | +0.59 | +0.76 | +3.41 | +3.47 | +4.16 |
| Actor | -1.48 | -1.59 | -1.75 | +2.39 | +2.16 | +1.51 |
| Chameleon | -0.01 | +0.02 | -0.01 | +0.05 | +0.07 | +0.03 |
| ogbl_collab | +0.11 | -2.42 | +0.17 | +1.72 | +1.14 | +1.44 |

### Suite B 子项移除损失（Test Pure Prim 相对参考，负值=移除后变差）

| Dataset | B1 3-hop | B2 LOO | B3 TVD cons | B4 TVD asym | B5 TVD LN |
|---|---:|---:|---:|---:|---:|
| Cora | +0.51 | +0.51 | +0.79 | +0.51 | +0.73 |
| Citeseer | - | - | - | - | - |
| Pubmed | -0.68 | +0.14 | -0.49 | -0.30 | -0.15 |
| Amazon_Photo | -1.09 | -0.53 | -0.21 | -0.32 | -0.05 |
| Amazon_Computers | +0.07 | +0.36 | -0.58 | -0.20 | +0.25 |
| Coauthor_CS | +0.36 | +0.78 | +0.32 | +0.50 | +0.57 |
| Actor | -0.53 | +0.20 | +0.51 | +0.39 | +0.80 |
| Chameleon | - | - | - | - | - |
| ogbl_collab | - | - | - | - | - |

### 学习到的标量（`verincn_h_clean_bce` 3-seed 均值）

| Dataset | topo_boost | γ_rel | γ_cos | b_max | TVD cons | TVD asym | VETU | RAVD gate | RAVD res |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Cora | 0.003 | 0.009 | 0.013 | 2.50 | 1.228 | 0.700 | 1.023 | 0.115 | 0.089 |
| Citeseer | 0.010 | 0.081 | 0.018 | 2.50 | 2.016 | 1.524 | 2.308 | 0.709 | 0.599 |
| Pubmed | 0.029 | 0.149 | 0.090 | 2.50 | 2.519 | 1.343 | 3.117 | 0.535 | 0.618 |
| Amazon_Photo | -0.012 | -0.092 | 0.006 | 2.50 | 1.631 | 1.353 | 3.109 | 0.652 | 0.592 |
| Amazon_Computers | -0.023 | -0.108 | 0.115 | 2.50 | 1.164 | 1.272 | 2.204 | 0.551 | 0.497 |
| Coauthor_CS | 0.051 | -0.038 | 0.014 | 2.50 | 1.467 | 0.857 | 1.700 | 0.828 | 0.572 |
| Actor | 0.014 | -0.062 | 0.016 | 2.50 | 1.883 | 2.211 | 2.397 | 0.687 | 0.605 |
| Chameleon | 0.018 | 0.059 | -0.021 | 2.50 | 0.945 | 0.861 | 1.739 | 0.312 | 0.204 |
| ogbl_collab | 0.018 | -0.045 | 0.050 | 2.50 | 0.232 | 0.644 | 0.547 | 0.305 | 0.366 |

## 4. 完整性核验

✅ 全部 279 个组合均为 3 seeds 完整 `COMPLETED`。

_报告由 `build_stage4_report.py` 于 2026-12-10 14:10:32 自动生成，耗时 0.5s。_
