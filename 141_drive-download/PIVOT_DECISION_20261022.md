# 方向决策：停止响应头/排序损失线，回到 T1（2026-10-22）

## 一、本轮尝试与结果

| 方向 | 证据 | 主指标 | 结论 |
|---|---|---|---|
| RESP_SET（response-only，1,169p） | CiteSeer plain host 1/20 负例；collab full host 20ep | CiteSeer 低于 RAW_SET；collab Hits@50 0.6321 < M0 0.6366 | **不成立** |
| MIX_SET（response+raw，1,201p） | CiteSeer seeds0/1；Cora seeds0/1/2；collab 20ep | CiteSeer 四项全胜 RAW；Cora seed2 反向（RAW 0.8533 vs MIX 0.8303）；Cora 三 seed 平均 MRR −0.0047；collab Hits@50 0.6268 < M0 0.6366 | **不稳健** |
| RG_SET（response-gated raw，1,176p） | CiteSeer seeds0/1 | seed0 四项胜 RAW；seed1 MRR +0.0008、AUC/CE 略负；对 RG_RAND 两 seed 四项正 | **只赢打乱控制，不赢 RAW** |
| Ranking loss（RAW_SET + listwise） | CiteSeer seed0，λ=0.5/1.0，100ep | λ=0.5：MRR −0.0046、AP +0.0088、AUC −0.0076、CE −0.0069；λ=1.0：MRR +0.0003、AP −0.0080、AUC −0.0029、CE +0.0031 | **mixed，无全指标提升** |
| 旧 33p L3（现有论文主模型） | 5/20 test；collab fixed-checkpoint 诊断 | 5/20 test 有完整证据；collab 移除加性头 Hits@50 −0.0133（3/3） | **唯一 test-validated 主线** |

### 关键对照数字

- collab 20ep：M0 Hits@50 **0.63664**；RESP_SET **0.63212**；MIX_SET **0.62676**。
- MIX_SET 对 M0 的 Hits@100/AUC/AP 小幅正，但 Hits@10/Hits@20/Hits@50 负；典型 secondary-only。
- CiteSeer plain host：RESP_SET 在 1 负例和 20 负例下都低于 RAW_SET；MIX_SET 的增益在 Cora seed2 反向。
- Cora 三 seed 平均：MIX_SET vs RAW_SET：MRR −0.0047、AP 0.0000、AUC −0.0010、CE −0.0034。

## 二、结论

1. **响应特征（Δq/Δb）不是稳健增益来源**。它相对“打乱响应”的控制有贡献，但相对 raw-only 在跨 seed/数据集/主机上不稳定。
2. **不要继续在同一 host 上开 response/mix/gate/loss 新变体**。25–38 的历史失败模式（控制追平、secondary-only、预算依赖）在本轮再次出现。
3. **当前论文回到 T1**：旧 33 参数 L3 保留 test-validated 主模型；RESP_SET/MIX/RG/ranking-loss 作为 validation-only 的负向/条件性分析，不写主创新。
4. **新方向必须是不同任务或不同机制**，不是继续调这个头。

## 三、新方向建议（优先级）

### A. 原生超边预测（推荐，Q2 潜力）

- 任务从“pairwise link prediction”改为“hyperedge prediction”：给定超图，预测缺失的超边（整组节点）。
- 数据：contact-primary-school、email-Enron、DBLP、Senate 等标准超图数据；本地下载后上传服务器。
- 基线：HPRA、CAT-Walk、NHP、Hyper-SAGNN；负采样与基数分层 MRR。
- 方法空位：现有超边预测多基于 motif/注意力；可把“候选超边的成员集合编码 + 结构条件读出”作为新方法，但**不要**再用逐邻居 deletion response 作为唯一卖点。
- 成本：中高；需要新数据、baseline、协议。收益：真正不同的任务，审稿人不会用“same host/head tuning”质疑。

### B. 排序/校准分析（Q3 备选）

- 不改模型，系统分析为什么 AUC/AP 高但 Hits@50 低；给出 calibration/tail 诊断和简单后处理。
- 成本低；新颖性弱；适合作为 T1 论文的分析章节，不足以单独支撑 Q2。

### C. 其他 host/数据集上的 backbone-agnostic 插件（谨慎）

- 只在明确的新假设下做；不要重复 response 头的路线。

## 四、当前服务器状态

- 所有训练已停止；GPU 空闲；结果、日志、checkpoint、event bank 保留在 `/home/ubuntu2/DCDLP_RESP/`。
- 修复了 collab `Wrapped.forward` 广播 bug；无效 541MB validation 数组隔离在 `invalid_pre_forward_fix/`；新结果形状正确（60,084/100,000）。
- 未打开 test；所有新数字均为 validation。

## 五、建议的用户决策

- **当前论文**：选 T1（最快、Q3 稳），把本轮负向结果写成“response-only / response+raw 的边界分析”。
- **是否 Q2**：需要新任务（A）或新的、可跨数据集复现的机制；不建议继续在当前 host 上加头。
- **是否授权 T2 test**：在 T1 路线下不需要；若坚持把新头作为最终方法，才需要新的 bounded test 授权，但目前证据不支持。
