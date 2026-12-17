# DSR 新划分确认实验：结果摘要

## 结论

- DSR 相对等权融合 F0：**EXPLORATORY**。
- DSR 相对全局可学习权重 F1：**EXPLORATORY**。
- 候选上下文必要性（F2 对打乱上下文 F3）：**UNRESOLVED**。
- R/G/P 专家互补性（F2 对重复 GRAPH F4）：**UNRESOLVED**。
- 整体对固定融合的结果：**MIXED**。
- 新颖性风险：**高重叠风险**。Link-MoE 已使用候选对条件门控组合链路预测/GNN 专家；本实验不能证明广义门控机制具有优先权。

## 主指标

确认集 MRR 的全部 12 个数据集×控制臂检验及 Holm 校正见 FINAL_REPORT.md 和 `06_STATISTICS/PRIMARY_CONFIRMATION_TESTS.json`。95%区间以切分为外层、优化种子为内层进行层级 bootstrap。10 个优化种子没有被当成独立图样本。

## 指标和边界

CE、MRR、Hits@10、Hits@20、AUC、AP 的逐种子发现/确认结果可追溯到 `MASTER_EXPERIMENT_LEDGER.csv` 和配对对比 CSV。AP 从保存的原始正负分数向量计算。历史 test 未访问；训练和模型定义未修改。held-out 正边被训练负采样器误采样的概率只在训练锁完成后做了回顾性审计，未用于过滤或改动训练。

V34A 未给出稳健的 R-HSPE 结构必要性证据，V35A 为探索性且机制未决。如果 DSR 未通过其预注册控制，建议将其降为辅助结构融合组件，停止创新点2的开放式变体搜索，并优先评估冻结 R-HSPE/DSR 在独立图来源上的可迁移性。本任务不启动后续实验，也不自动修改论文。
