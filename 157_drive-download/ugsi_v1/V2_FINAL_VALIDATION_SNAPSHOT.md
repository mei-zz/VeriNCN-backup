# JSC-NCN v2 实验记录

批次 `formal_40_v1`，已完成 60 个训练。

## 验证集

均值 ± 样本标准差，单位为百分数。每个 seed 使用该 seed 对应的同一数据划分。

| 数据集 | 模型 | 种子数 | Hits@20 | Hits@50 | Hits@100 | ROC-AUC | AP |
|---|---|---:|---:|---:|---:|---:|---:|
| Cora | B0 官方 NCNC | 3 | 65.78 ± 2.94 | 78.94 ± 2.33 | 88.93 ± 2.41 | 95.77 ± 0.66 | 92.56 ± 1.14 |
| Cora | B1 等参数量一阶残差 MLP | 3 | 65.72 ± 1.05 | 80.52 ± 3.34 | 88.99 ± 2.42 | 96.02 ± 0.72 | 92.62 ± 0.98 |
| Cora | B2 独立方差 | 3 | 64.01 ± 1.72 | 80.46 ± 1.87 | 89.25 ± 2.85 | 95.86 ± 0.66 | 92.41 ± 0.66 |
| Cora | B3 独立乘积交互 | 3 | 61.29 ± 0.57 | 79.76 ± 1.72 | 89.69 ± 2.90 | 95.72 ± 0.59 | 90.97 ± 1.07 |
| Cora | B4 仅链接损失 | 3 | 55.09 ± 6.32 | 74.38 ± 5.29 | 86.08 ± 3.57 | 94.93 ± 0.86 | 90.70 ± 1.20 |
| Cora | B5 仅联合恢复阶段 | 3 | 49.46 ± 6.11 | 59.77 ± 4.08 | 67.87 ± 7.11 | 85.93 ± 4.90 | 81.99 ± 4.20 |
| Cora | B6 完整 JSC-NCN v2 | 3 | 57.43 ± 3.70 | 75.21 ± 4.21 | 86.59 ± 1.86 | 95.11 ± 0.78 | 90.49 ± 1.10 |
| Cora | B7 合法幅度交换 | 3 | 59.27 ± 4.85 | 76.47 ± 4.52 | 86.02 ± 2.69 | 95.17 ± 0.80 | 90.69 ± 0.94 |
| Cora | B8 移除依赖残差 | 3 | 59.27 ± 3.23 | 76.47 ± 4.24 | 86.46 ± 3.95 | 95.22 ± 0.79 | 91.21 ± 1.61 |
| Cora | B9 等参数量候选注意力 | 3 | 64.58 ± 2.09 | 79.57 ± 3.30 | 88.87 ± 1.90 | 95.83 ± 0.77 | 92.38 ± 0.99 |
| Pubmed | B0 官方 NCNC | 3 | 45.71 ± 7.71 | 66.99 ± 1.79 | 79.52 ± 2.41 | 98.78 ± 0.08 | 97.53 ± 0.30 |
| Pubmed | B1 等参数量一阶残差 MLP | 3 | 50.24 ± 8.57 | 68.26 ± 5.43 | 81.24 ± 3.70 | 98.86 ± 0.16 | 97.73 ± 0.42 |
| Pubmed | B2 独立方差 | 3 | 48.10 ± 8.48 | 65.65 ± 6.46 | 80.17 ± 2.70 | 98.77 ± 0.08 | 97.51 ± 0.31 |
| Pubmed | B3 独立乘积交互 | 3 | 47.41 ± 7.31 | 68.04 ± 4.10 | 79.34 ± 2.57 | 98.81 ± 0.14 | 97.56 ± 0.36 |
| Pubmed | B4 仅链接损失 | 3 | 44.14 ± 10.07 | 60.43 ± 7.86 | 74.15 ± 5.07 | 98.56 ± 0.32 | 97.00 ± 0.75 |
| Pubmed | B5 仅联合恢复阶段 | 3 | 27.38 ± 9.86 | 38.83 ± 15.22 | 48.47 ± 17.03 | 96.21 ± 1.91 | 92.17 ± 4.17 |
| Pubmed | B6 完整 JSC-NCN v2 | 3 | 43.22 ± 6.46 | 60.50 ± 6.33 | 73.71 ± 6.90 | 98.53 ± 0.35 | 96.92 ± 0.79 |
| Pubmed | B7 合法幅度交换 | 3 | 45.24 ± 10.35 | 60.10 ± 7.77 | 73.45 ± 6.61 | 98.52 ± 0.36 | 96.93 ± 0.82 |
| Pubmed | B8 移除依赖残差 | 3 | 41.16 ± 12.45 | 57.85 ± 7.96 | 72.31 ± 6.82 | 98.57 ± 0.28 | 96.89 ± 0.70 |
| Pubmed | B9 等参数量候选注意力 | 3 | 47.11 ± 6.70 | 67.15 ± 6.60 | 79.94 ± 3.25 | 98.81 ± 0.10 | 97.59 ± 0.30 |

Cora B6 − B0 配对 Hits@100 差为 -2.34 个百分点，各 seed 差为 -2.66, -2.66, -1.71。描述性配对 t 区间 [-3.70, -0.98]。

Pubmed B6 − B0 配对 Hits@100 差为 -5.81 个百分点，各 seed 差为 -11.17, -2.14, -4.11。描述性配对 t 区间 [-17.60, +5.99]。

## 机制与成本

NLL 差定义为联合 NLL 减独立 NLL，负值表示联合模型在人工遮蔽数据上更好。该诊断仅解释已观测训练图的合成干预。负恢复标签表示训练观测图中原本并非共同邻居。

| 数据集 | 实验组 | 恢复候选数 | 恢复正例数 | ΔNLL 独立遮蔽 | ΔNLL 固定量 | ΔNLL 度分层 | 训练秒 | 预测边/秒 | 验证秒 | 峰值 MiB | 参数 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Cora | B0 | 18455 | 198 | +0.00000 | +0.00000 | +0.00000 | 4.8 | 57309 | 0.022 | 142 | 830212 |
| Cora | B1 | 18455 | 196 | -0.29798 | -0.29980 | -0.29891 | 18.6 | 14868 | 0.087 | 451 | 1011141 |
| Cora | B2 | 18455 | 197 | -0.00029 | -0.00030 | -0.00034 | 21.0 | 13754 | 0.087 | 291 | 1011141 |
| Cora | B3 | 18455 | 196 | -0.00013 | -0.00013 | -0.00015 | 17.8 | 15491 | 0.088 | 303 | 1011141 |
| Cora | B4 | 18455 | 194 | -0.03719 | -0.04124 | -0.04119 | 16.8 | 16471 | 0.086 | 481 | 1011141 |
| Cora | B5 | 18455 | 194 | -0.00720 | -0.00748 | -0.00698 | 2.9 | 11850 | 0.021 | 189 | 1011141 |
| Cora | B6 | 18455 | 195 | -0.28581 | -0.28720 | -0.28612 | 31.7 | 8747 | 0.087 | 759 | 1011141 |
| Cora | B7 | 18455 | 195 | -0.33651 | -0.33756 | -0.33593 | 33.2 | 8324 | 0.092 | 759 | 1011141 |
| Cora | B8 | 18455 | 195 | -0.34760 | -0.34879 | -0.34826 | 19.6 | 14171 | 0.022 | 424 | 1011141 |
| Cora | B9 | 18455 | 197 | -0.16348 | -0.16588 | -0.16554 | 18.7 | 14801 | 0.087 | 451 | 1011141 |
| Pubmed | B0 | 69944 | 446 | +0.00000 | +0.00000 | +0.00000 | 38.0 | 64985 | 0.100 | 534 | 591364 |
| Pubmed | B1 | 69944 | 435 | -0.13209 | -0.13192 | -0.13187 | 148.2 | 16589 | 0.528 | 1064 | 772293 |
| Pubmed | B2 | 69944 | 435 | -0.00021 | -0.00020 | -0.00021 | 181.4 | 14220 | 0.840 | 752 | 772293 |
| Pubmed | B3 | 69944 | 466 | -0.00018 | -0.00017 | -0.00018 | 147.9 | 16721 | 0.629 | 766 | 772293 |
| Pubmed | B4 | 69944 | 463 | -0.41153 | -0.41131 | -0.41060 | 148.0 | 16842 | 0.812 | 1123 | 772293 |
| Pubmed | B5 | 69944 | 460 | -0.38175 | -0.38092 | -0.37898 | 18.9 | 16251 | 0.096 | 534 | 772293 |
| Pubmed | B6 | 69944 | 465 | -0.53336 | -0.53253 | -0.53250 | 259.3 | 9478 | 0.509 | 1676 | 772293 |
| Pubmed | B7 | 69944 | 470 | -0.50754 | -0.50747 | -0.50692 | 272.7 | 9014 | 0.547 | 1676 | 772293 |
| Pubmed | B8 | 69944 | 467 | -0.62847 | -0.62804 | -0.62817 | 195.6 | 13190 | 0.116 | 1090 | 772293 |
| Pubmed | B9 | 69944 | 458 | -0.59063 | -0.58963 | -0.59167 | 155.5 | 15936 | 0.515 | 1064 | 772293 |

### 完整模型逐链接诊断

| 数据集 / 种子 | 验证 K≥2 | 平均绝对残差 | P95 绝对残差 | 同检查点 ΔHits@100 | 同检查点 ΔAUC | 0-CN ΔAUC | 有 CN ΔAUC |
|---|---:|---:|---:|---:|---:|---:|---:|
| Cora / 0 | 94.9% | 0.3801 | 1.492 | -0.19 | +0.04 | +0.08 | -10.81 |
| Cora / 1 | 94.8% | 0.03875 | 0.1953 | +0.38 | -0.05 | -0.00 | -4.48 |
| Cora / 2 | 92.9% | 0.2681 | 1.172 | +2.85 | +0.09 | -0.03 | -6.87 |
| Pubmed / 0 | 89.4% | 0.1915 | 0.8092 | +4.33 | +0.20 | +0.22 | -8.10 |
| Pubmed / 1 | 89.6% | 0.0007162 | 3.672e-05 | +0.00 | +0.00 | +0.00 | +0.00 |
| Pubmed / 2 | 89.5% | 0.4582 | 1.502 | +7.65 | +0.27 | +0.29 | -2.88 |

## 运行登记

| run_id | seed | 最优 epoch | 验证 Hits@100 | 训练秒 | checkpoint | 日志 | 测试 |
|---|---:|---:|---:|---:|---|---|---|
| `Cora_B0_s0` | 0 | 33 | 0.90323 | 4.8 | `Cora_B0_s0/best_epoch_033.ckpt` | `Cora_B0_s0.stdout.log` | 未评估 |
| `Cora_B0_s1` | 1 | 33 | 0.90323 | 4.8 | `Cora_B0_s1/best_epoch_033.ckpt` | `Cora_B0_s1.stdout.log` | 未评估 |
| `Cora_B0_s2` | 2 | 40 | 0.86148 | 4.9 | `Cora_B0_s2/best_epoch_040.ckpt` | `Cora_B0_s2.stdout.log` | 未评估 |
| `Cora_B1_s0` | 0 | 39 | 0.89564 | 18.2 | `Cora_B1_s0/best_epoch_039.ckpt` | `Cora_B1_s0.stdout.log` | 未评估 |
| `Cora_B1_s1` | 1 | 39 | 0.91082 | 18.7 | `Cora_B1_s1/best_epoch_039.ckpt` | `Cora_B1_s1.stdout.log` | 未评估 |
| `Cora_B1_s2` | 2 | 36 | 0.86338 | 19.0 | `Cora_B1_s2/best_epoch_036.ckpt` | `Cora_B1_s2.stdout.log` | 未评估 |
| `Cora_B2_s0` | 0 | 33 | 0.91082 | 17.5 | `Cora_B2_s0/best_epoch_033.ckpt` | `Cora_B2_s0.stdout.log` | 未评估 |
| `Cora_B2_s1` | 1 | 38 | 0.90702 | 27.5 | `Cora_B2_s1/best_epoch_038.ckpt` | `Cora_B2_s1.stdout.log` | 未评估 |
| `Cora_B2_s2` | 2 | 37 | 0.85958 | 17.9 | `Cora_B2_s2/best_epoch_037.ckpt` | `Cora_B2_s2.stdout.log` | 未评估 |
| `Cora_B3_s0` | 0 | 40 | 0.91271 | 18.1 | `Cora_B3_s0/best_epoch_040.ckpt` | `Cora_B3_s0.stdout.log` | 未评估 |
| `Cora_B3_s1` | 1 | 39 | 0.91461 | 17.7 | `Cora_B3_s1/best_epoch_039.ckpt` | `Cora_B3_s1.stdout.log` | 未评估 |
| `Cora_B3_s2` | 2 | 40 | 0.86338 | 17.7 | `Cora_B3_s2/best_epoch_040.ckpt` | `Cora_B3_s2.stdout.log` | 未评估 |
| `Cora_B4_s0` | 0 | 38 | 0.88425 | 16.4 | `Cora_B4_s0/best_epoch_038.ckpt` | `Cora_B4_s0.stdout.log` | 未评估 |
| `Cora_B4_s1` | 1 | 37 | 0.87856 | 17.3 | `Cora_B4_s1/best_epoch_037.ckpt` | `Cora_B4_s1.stdout.log` | 未评估 |
| `Cora_B4_s2` | 2 | 38 | 0.81973 | 16.6 | `Cora_B4_s2/best_epoch_038.ckpt` | `Cora_B4_s2.stdout.log` | 未评估 |
| `Cora_B5_s0` | 0 | 10 | 0.61480 | 2.9 | `Cora_B5_s0/best_epoch_010.ckpt` | `Cora_B5_s0.stdout.log` | 未评估 |
| `Cora_B5_s1` | 1 | 10 | 0.75522 | 2.9 | `Cora_B5_s1/best_epoch_010.ckpt` | `Cora_B5_s1.stdout.log` | 未评估 |
| `Cora_B5_s2` | 2 | 10 | 0.66603 | 2.9 | `Cora_B5_s2/best_epoch_010.ckpt` | `Cora_B5_s2.stdout.log` | 未评估 |
| `Cora_B6_s0` | 0 | 43 | 0.87666 | 30.0 | `Cora_B6_s0/best_epoch_043.ckpt` | `Cora_B6_s0.stdout.log` | 未评估 |
| `Cora_B6_s1` | 1 | 42 | 0.87666 | 32.2 | `Cora_B6_s1/best_epoch_042.ckpt` | `Cora_B6_s1.stdout.log` | 未评估 |
| `Cora_B6_s2` | 2 | 42 | 0.84440 | 32.8 | `Cora_B6_s2/best_epoch_042.ckpt` | `Cora_B6_s2.stdout.log` | 未评估 |
| `Cora_B7_s0` | 0 | 43 | 0.87476 | 33.4 | `Cora_B7_s0/best_epoch_043.ckpt` | `Cora_B7_s0.stdout.log` | 未评估 |
| `Cora_B7_s1` | 1 | 44 | 0.87666 | 33.7 | `Cora_B7_s1/best_epoch_044.ckpt` | `Cora_B7_s1.stdout.log` | 未评估 |
| `Cora_B7_s2` | 2 | 44 | 0.82922 | 32.6 | `Cora_B7_s2/best_epoch_044.ckpt` | `Cora_B7_s2.stdout.log` | 未评估 |
| `Cora_B8_s0` | 0 | 44 | 0.89374 | 18.5 | `Cora_B8_s0/best_epoch_044.ckpt` | `Cora_B8_s0.stdout.log` | 未评估 |
| `Cora_B8_s1` | 1 | 39 | 0.88046 | 21.9 | `Cora_B8_s1/best_epoch_039.ckpt` | `Cora_B8_s1.stdout.log` | 未评估 |
| `Cora_B8_s2` | 2 | 36 | 0.81973 | 18.5 | `Cora_B8_s2/best_epoch_036.ckpt` | `Cora_B8_s2.stdout.log` | 未评估 |
| `Cora_B9_s0` | 0 | 33 | 0.88994 | 18.4 | `Cora_B9_s0/best_epoch_033.ckpt` | `Cora_B9_s0.stdout.log` | 未评估 |
| `Cora_B9_s1` | 1 | 40 | 0.90702 | 19.1 | `Cora_B9_s1/best_epoch_040.ckpt` | `Cora_B9_s1.stdout.log` | 未评估 |
| `Cora_B9_s2` | 2 | 40 | 0.86907 | 18.6 | `Cora_B9_s2/best_epoch_040.ckpt` | `Cora_B9_s2.stdout.log` | 未评估 |
| `Pubmed_B0_s0` | 0 | 39 | 0.77527 | 41.4 | `Pubmed_B0_s0/best_epoch_039.ckpt` | `Pubmed_B0_s0.stdout.log` | 未评估 |
| `Pubmed_B0_s1` | 1 | 40 | 0.82198 | 36.3 | `Pubmed_B0_s1/best_epoch_040.ckpt` | `Pubmed_B0_s1.stdout.log` | 未评估 |
| `Pubmed_B0_s2` | 2 | 39 | 0.78836 | 36.2 | `Pubmed_B0_s2/best_epoch_039.ckpt` | `Pubmed_B0_s2.stdout.log` | 未评估 |
| `Pubmed_B1_s0` | 0 | 40 | 0.77708 | 146.1 | `Pubmed_B1_s0/best_epoch_040.ckpt` | `Pubmed_B1_s0.stdout.log` | 未评估 |
| `Pubmed_B1_s1` | 1 | 40 | 0.85086 | 147.7 | `Pubmed_B1_s1/best_epoch_040.ckpt` | `Pubmed_B1_s1.stdout.log` | 未评估 |
| `Pubmed_B1_s2` | 2 | 40 | 0.80934 | 150.7 | `Pubmed_B1_s2/best_epoch_040.ckpt` | `Pubmed_B1_s2.stdout.log` | 未评估 |
| `Pubmed_B2_s0` | 0 | 40 | 0.78339 | 168.7 | `Pubmed_B2_s0/best_epoch_040.ckpt` | `Pubmed_B2_s0.stdout.log` | 未评估 |
| `Pubmed_B2_s1` | 1 | 40 | 0.83281 | 236.7 | `Pubmed_B2_s1/best_epoch_040.ckpt` | `Pubmed_B2_s1.stdout.log` | 未评估 |
| `Pubmed_B2_s2` | 2 | 35 | 0.78903 | 138.8 | `Pubmed_B2_s2/best_epoch_035.ckpt` | `Pubmed_B2_s2.stdout.log` | 未评估 |
| `Pubmed_B3_s0` | 0 | 36 | 0.77211 | 138.4 | `Pubmed_B3_s0/best_epoch_036.ckpt` | `Pubmed_B3_s0.stdout.log` | 未评估 |
| `Pubmed_B3_s1` | 1 | 37 | 0.82198 | 164.8 | `Pubmed_B3_s1/best_epoch_037.ckpt` | `Pubmed_B3_s1.stdout.log` | 未评估 |
| `Pubmed_B3_s2` | 2 | 39 | 0.78610 | 140.5 | `Pubmed_B3_s2/best_epoch_039.ckpt` | `Pubmed_B3_s2.stdout.log` | 未评估 |
| `Pubmed_B4_s0` | 0 | 30 | 0.69968 | 133.7 | `Pubmed_B4_s0/best_epoch_030.ckpt` | `Pubmed_B4_s0.stdout.log` | 未评估 |
| `Pubmed_B4_s1` | 1 | 39 | 0.79783 | 173.7 | `Pubmed_B4_s1/best_epoch_039.ckpt` | `Pubmed_B4_s1.stdout.log` | 未评估 |
| `Pubmed_B4_s2` | 2 | 35 | 0.72699 | 136.5 | `Pubmed_B4_s2/best_epoch_035.ckpt` | `Pubmed_B4_s2.stdout.log` | 未评估 |
| `Pubmed_B5_s0` | 0 | 10 | 0.30099 | 18.8 | `Pubmed_B5_s0/best_epoch_010.ckpt` | `Pubmed_B5_s0.stdout.log` | 未评估 |
| `Pubmed_B5_s1` | 1 | 10 | 0.63741 | 18.8 | `Pubmed_B5_s1/best_epoch_010.ckpt` | `Pubmed_B5_s1.stdout.log` | 未评估 |
| `Pubmed_B5_s2` | 2 | 10 | 0.51557 | 19.2 | `Pubmed_B5_s2/best_epoch_010.ckpt` | `Pubmed_B5_s2.stdout.log` | 未评估 |
| `Pubmed_B6_s0` | 0 | 34 | 0.66358 | 262.7 | `Pubmed_B6_s0/best_epoch_034.ckpt` | `Pubmed_B6_s0.stdout.log` | 未评估 |
| `Pubmed_B6_s1` | 1 | 40 | 0.80054 | 257.6 | `Pubmed_B6_s1/best_epoch_040.ckpt` | `Pubmed_B6_s1.stdout.log` | 未评估 |
| `Pubmed_B6_s2` | 2 | 41 | 0.74729 | 257.7 | `Pubmed_B6_s2/best_epoch_041.ckpt` | `Pubmed_B6_s2.stdout.log` | 未评估 |
| `Pubmed_B7_s0` | 0 | 34 | 0.66945 | 276.7 | `Pubmed_B7_s0/best_epoch_034.ckpt` | `Pubmed_B7_s0.stdout.log` | 未评估 |
| `Pubmed_B7_s1` | 1 | 44 | 0.80167 | 272.3 | `Pubmed_B7_s1/best_epoch_044.ckpt` | `Pubmed_B7_s1.stdout.log` | 未评估 |
| `Pubmed_B7_s2` | 2 | 40 | 0.73240 | 269.0 | `Pubmed_B7_s2/best_epoch_040.ckpt` | `Pubmed_B7_s2.stdout.log` | 未评估 |
| `Pubmed_B8_s0` | 0 | 45 | 0.66516 | 161.6 | `Pubmed_B8_s0/best_epoch_045.ckpt` | `Pubmed_B8_s0.stdout.log` | 未评估 |
| `Pubmed_B8_s1` | 1 | 41 | 0.79829 | 260.8 | `Pubmed_B8_s1/best_epoch_041.ckpt` | `Pubmed_B8_s1.stdout.log` | 未评估 |
| `Pubmed_B8_s2` | 2 | 42 | 0.70600 | 164.5 | `Pubmed_B8_s2/best_epoch_042.ckpt` | `Pubmed_B8_s2.stdout.log` | 未评估 |
| `Pubmed_B9_s0` | 0 | 40 | 0.77098 | 145.7 | `Pubmed_B9_s0/best_epoch_040.ckpt` | `Pubmed_B9_s0.stdout.log` | 未评估 |
| `Pubmed_B9_s1` | 1 | 40 | 0.83484 | 175.9 | `Pubmed_B9_s1/best_epoch_040.ckpt` | `Pubmed_B9_s1.stdout.log` | 未评估 |
| `Pubmed_B9_s2` | 2 | 38 | 0.79242 | 144.8 | `Pubmed_B9_s2/best_epoch_038.ckpt` | `Pubmed_B9_s2.stdout.log` | 未评估 |
