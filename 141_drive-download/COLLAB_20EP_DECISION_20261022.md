# Collab 20-epoch 决策（2026-10-22，修复 forward 后）

## 协议

- official ogbl-collab train/validation；test 未打开。
- 修复 `Wrapped.forward` 广播 bug 后从头重跑；epoch-20 评估数组形状恢复为 `(60084,)`/`(100000,)`。
- M0 与 RESP_SET 均在同一 full host、同一 seed0、同一训练负例池下训练 20 epochs；指标为 official Hits@K + AUC/AP。

## 结果（seed0，epoch 20）

| Arm | Hits@10 | Hits@50 | Hits@100 | AUC | AP |
|---|---:|---:|---:|---:|---:|
| M0（full host，无新头） | 0.48416 | **0.63664** | 0.66677 | 0.97346 | 0.96891 |
| RESP_SET | 0.47027 | 0.63212 | **0.67126** | **0.97549** | **0.97128** |
| RESP_SET − M0 | **−0.01388** | **−0.00452** | +0.00449 | +0.00204 | +0.00237 |

## 判断

- 主指标 **Hits@50 和 Hits@10 均下降**；只有 Hits@100/AUC/AP 小幅正。属于 **secondary-only**，不是“所有指标变好”。
- 历史上旧 33 参数 L3 的固定 checkpoint 诊断对 Hits@50 有 +0.0133（3/3）贡献；新 RESP_SET（1169 参数）在 20 epochs 反而低于 M0。说明 RESP_SET 不是旧 L3 的升级，至少在 collab 主指标上没有兑现。
- 这与 citation plain 主机的结果一致：RESP_SET 在两套主机/协议上都没有稳定的主指标优势。**停止 RESP_SET 的 100-epoch 长跑**，不再为它消耗 GPU。
- 下一步：用 **MIX_SET**（响应+raw 8 维 token）做 collab 20-epoch 筛选，对照 RAW_SET/M0；若 MIX_SET 的 Hits@50 也不超过 M0，则 collab 不支持新头，论文回到 T1（旧 33p L3 test-validated 主模型 + validation-only 分析）。
- 不打开 test；不把 20-epoch validation 当 test。

## MIX_SET 20-epoch（补测，修复后）

| Arm | Hits@10 | Hits@20 | Hits@50 | Hits@100 | AUC | AP |
|---|---:|---:|---:|---:|---:|---:|
| M0 | 0.48416 | 0.57716 | **0.63664** | 0.66677 | 0.97346 | 0.96891 |
| MIX_SET | 0.48356 | 0.56344 | 0.62676 | **0.67221** | **0.97488** | **0.96984** |
| MIX − M0 | −0.00060 | −0.01372 | **−0.00988** | +0.00544 | +0.00142 | +0.00093 |

MIX_SET 同样是 secondary-only：Hits@50/Hits@20 下降，只有 Hits@100/AUC/AP 小幅正。结合 Cora seed2 的 RAW 反超，响应特征方向判定为不稳健，停止。

## 备注

- 旧的 `validation_epoch20.npz`（541MB，广播产物）已隔离在 `invalid_pre_forward_fix/`；本表来自修复后的 0.539MB 文件。
- M0 seed1 的 20-epoch 评估也已保存，可用于 seed 一致性检查。
