# 下一轮：MIX_SET（主）与 RG_SET（门控消融）预注册协议（2026-10-22）

> **状态：PAUSED / 不推荐继续（2026-10-22 晚）**。Cora seed2 反向、collab MIX 20ep Hits@50 低于 M0；响应特征方向未通过稳健性门槛。保留本文件作为协议与负向记录，不再执行。下一步见 `PIVOT_DECISION_20261022.md`。

> 2026-10-22 更新：seed0 曲线显示 MIX_SET 对 MIX_RAND 的收益跨 epoch 稳定，RG_SET 对 RG_RAND 的优势主要在 100 epoch。**主候选改为 MIX_SET**；RG_SET 保留为门控消融/备选。

## MIX_SET（主候选）

对候选 (u,v) 的每个端点-邻居事件 (i,w)，8 维 token：
`[Δq, Δb, cross, own, log(1+k_i), log(1+d_w), common(w), c_i]`
其中 `cross=x_j·x_w`、`own=x_i·x_w` 是原始兼容性；`Δq/Δb` 是解析删除响应。其他端点/共同事件上下文与对称读出同 RESP_SET；输入 8→16，1,201 参数。
同容量控制 MIX_RAND：把 cross/own 两列在所有事件间打乱，保留边际分布但破坏事件对应。

## RG_SET（门控消融/备选）

RG_SET = Response-Gated Raw Set Encoder。

对候选 (u,v) 的每个端点-邻居事件 (i,w)：
- raw 兼容性：`[x_j·x_w, x_i·x_w, log(1+k_i), log(1+d_w), common(w), c_i]`
- 响应重要性：解析删除 `w` 对 `q/b` 的影响 `[Δq, Δb]`，加同样的结构元数据；
- 门控：`g = sigmoid(W_g [Δq, Δb, logk, logdw, common, c])`；
- 事件表示：`h = ReLU(W_raw raw) * g`；
- 端点/共同事件上下文、对称 sum/abs-diff 读出与 RESP_SET 相同；
- 1,176 参数（比 RESP_SET 多 7）。

解释：raw 衡量“这个 witness 与另一端点有多兼容”，响应衡量“这个 witness 对本端点上下文有多重要”；两者相乘而不是拼接/替换。

## 必跑矩阵

### 快速确认（1–2 天）

- 数据集：CiteSeer、Cora；seeds 0–2；100 epochs；20 训练负例；1:20 验证。
- Arms：M0、RAW_SET、RESP_SET、MIX_SET、MIX_RAND、RG_SET、RG_RAND。
- 已完成：CiteSeer seed0 全部 7 arms。
- 待跑：CiteSeer seeds1–2（优先 MIX_SET/MIX_RAND/RAW_SET）；Cora seeds0–2。
- 主指标：MRR；secondary：AP、AUC、CE、Hits@10。
- 每个 arm 的 seed 结果全部保留，不挑 seed。

### 扩展确认（+1 天）

- PubMed seeds0–2（M0、RAW_SET、RG_SET、RG_RAND）；若 PubMed 单 fit >70 min，减到 3 seeds。
- CiteSeer/Cora seeds3–9（只跑 RAW_SET、RG_SET、RG_RAND）用于 seed 符号检验。
- 统计：paired bootstrap（query 内 + seed 重采样）；报告每 seed 差值、符号数、95% CI；Holm 分族校正。
- 实质阈值：MRR δ=0.002；AUC δ=0.001；CE δ=0.005。

### Collab full host（与 T2 并行）

- 官方 train/validation；test 不打开。
- Arms：M0、RESP_SET、RAW_SET、RG_SET、RG_RAND；seeds0–2；100 epochs。
- 主指标：official Hits@50；secondary Hits10/20/100、AUC、AP、CE。
- 当前：RESP_SET seed0 + M0 seed0/1 正在跑；RG_SET/RG_RAND 排在队列。

## Keep / Pivot 规则

**KEEP（升级为下一轮基础方法）**：
- MIX_SET − RAW_SET：至少 2/3 数据集 MRR ≥ +0.002，且在 ≥2/3 数据集上 ≥5/7 seeds 同号；
- MIX_SET − MIX_RAND：MRR 正，且 ≥5/7 seeds 同号；
- AP/AUC/CE 没有超过 δ 的回退；
- collab Hits@50 至少在 2/3 seeds 不低于 M0/RAW_SET，且无灾难性回退。

**SCOPED（保留但降级）**：
- 只在 1 个数据集或只赢 secondary；或 MIX_SET 与 MIX_RAND 打平；或 collab 只在 secondary 正。
- 写法：CiteSeer/Cora scoped；不写跨网络/通用。

**DROP（放弃 MIX_SET）**：
- ≥2 个数据集 MRR ≤ 0；或 MIX_RAND 追平；或只在 20 epoch/≤1 seed 有效；或任一数据集 MRR 回退 >0.005。
- 回到 T1（旧 33 参数 L3 test-validated 主模型），MIX_SET/RESP_SET/RG_SET 只作 validation 分析；不再开新公式。

## 禁止事项

- 不打开 test；不把 collab validation 当 test。
- 不在看到结果后改公式/加层/调 seed/换 budget。
- 不用旧 5/20 test 给新方法背书。
- 不把 plain 主机数字与论文 full host 数字混排。
- 不删 adverse seed/结果。

## 当前状态（2026-10-22）

- **MIX_SET**：
  - CiteSeer seed0：四项全胜 RAW_SET；四项全胜 MIX_RAND。
  - CiteSeer seed1：四项全胜 RAW_SET；四项全胜 MIX_RAND。
  - Cora seed0：MRR/AP/CE 胜 RAW_SET，AUC 基本持平；MIX_RAND 待出。
  - 合计 3/3 数据-种子点 MRR/AP/CE 正，AUC 2 正 1 平；是目前最稳候选。
- **RG_SET**：seed0 四项胜 RAW_SET，但 seed1 MRR 仅 +0.0008、AUC/CE 略负；对 RG_RAND 两 seed 均四项正。降为门控消融。
- **RESP_SET**：plain 主机两协议均低于 RAW_SET；主方法地位不成立。
- Collab full host 已修复 `forward` 广播 bug 并从头重跑；RESP_SET/M0 进行中，epoch-20 评估待出。
- 下一步：Cora seeds1–2、PubMed 的 MIX_SET/MIX_RAND/RAW_SET；collab 若 20-epoch 正向则继续 100，否则收窄到 T1。
