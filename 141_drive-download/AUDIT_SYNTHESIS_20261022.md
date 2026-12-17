# 创新点审计综合（2026-10-22）

> **最终更新（2026-10-22）**：Cora seed2 的 MIX_SET 对 RAW_SET 全面反向（MRR 0.8303 vs 0.8533），collab MIX_SET 20ep Hits@50 0.6268 < M0 0.6366；响应特征方向判定为不稳健。停止 response/mix/gate/ranking-loss 变体，当前论文回到 T1。详见 `PIVOT_DECISION_20261022.md`。

## 四个独立 agent 的结论

1. **创新点审计**：L1/L2 只能作为架构/分析贡献；L3/RESP_SET 是唯一可作主创新的候选，但现有证据只有 CiteSeer validation、3 seeds、20 neg/query；相对 RAW_SET 仅 AUC 稳定，MRR 1/3，AP 不一致。现有 5/20 test 属于旧 33 参数 L3，不能给 RESP_SET 背书。Q3 可谈，Q2 证据不足。
2. **失败模式复盘**：25–38 的共同根因是“系统整体收益误当归因”“同容量/经典拓扑控制追平”“只赢 secondary”“预算依赖”“验证集过拟合”。一票否决：单数据集、单 budget、只赢 secondary、缺 RAW/打乱/degree 控制、事后改公式。建议先完成 collab，不要在结果前开新公式抽奖。
3. **文献定位**：RESP_SET 的具体组合可作为 Q3 贡献，Q2 不够；删除/扰动重要性已有 SPM、GNNExplainer、CFLP 等前作；Δq 与 RA 权重存在潜在代数重叠，审稿人会要求 Δq vs RA 消融。更稳的方向是 backbone-agnostic 插件；真正空位是原生超边预测，但成本高。
4. **实验统计**：预注册矩阵与 keep/pivot 规则；主指标 MRR/Hits，CE 只作 secondary；需要同容量 RAW、打乱、size 控制；多 seed/多数据集；test 必须单独授权。

## 本轮新增证据

- **plain NCNC 主机、CiteSeer、20 训练负例、100 epochs、seed0**：
  - RESP_SET 全面低于 RAW_SET（MRR 0.782 vs 0.818；AP 0.693 vs 0.742；AUC 0.925 vs 0.930；CE 0.156 vs 0.138）。
  - 1 训练负例同样 RAW > RESP（MRR 0.847 vs 0.820）。
  - 说明“response-only”输入的优势对宿主/训练协议敏感，不能作为稳健主创新。
- **新候选 RG_SET（响应门控 raw）**：MRR 0.839、AP 0.750、AUC 0.962、CE 0.125，四项全超 RAW_SET；但 RG_RAND 在 epoch 20–90 常追平/反超，只有 100 epoch 拉开，稳定性不足，降为门控消融/备选。
- **MIX_SET（响应+raw 拼接）**：MRR 0.828、AP 0.753、AUC 0.960、CE 0.131；四项全超 RAW_SET，且对 MIX_RAND 从 epoch 10 起稳定占优。**MIX_SET 是更稳的首选候选**。
- **Per-query**：RG_SET 主要救回 RAW_SET 排名 4–20 的困难 query（26 好/6 差），简单 query 基本不变。
- **边界**：目前只有 CiteSeer seed0；plain 主机不是论文 full host；不能写跨数据集/跨 seed claim。collab full host 正在跑，epoch-20 评估待出。

## 方向判断

- **RESP_SET 从主方法降级为 response-only 消融**；若 collab 也不支持，论文不能再以 RESP_SET 为主创新。
- **MIX_SET 是下一轮首选候选**：把解析响应与 raw 兼容性拼接进同一 8 维 token，保留强 raw 信号；对同容量 MIX_RAND 的收益跨 epoch 稳定。**RG_SET 作为门控消融/备选**，其 100-epoch 优势需多 seed 复核。
- 若 RG_SET 多 seed 失败，回到 T1：旧 33 参数 L3 保留 test-validated 主模型，RESP_SET/RG_SET 作为 validation-only 分析，不再开新公式。
- 不在未授权时打开 test；不把 collab validation 当 test。
