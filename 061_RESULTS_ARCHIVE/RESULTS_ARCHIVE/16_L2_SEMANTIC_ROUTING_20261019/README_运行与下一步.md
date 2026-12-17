# 多Agent讨论后的L2推进 — 2026-10-19

## 本轮方向

L3保留为当前性能证据最强的核心模块；L2继续强化，选择“邻域语义对比条件化的结构融合”。问题是：L3除了加在最终logit上，能否帮助决定R/G/P结构分支应占多少权重？

不是重新尝试失败的support/null，不新增图统计，不把一般MoE包装成新原理。r=q−b必须读取实际冻结L3缓存，q为两个跨端点—邻域项的平均；不依据简写文档另造公式。

## 子Agent讨论

1. l2_direction主张源级dropout以检验专家共适应，同时明确其ModDrop先例和中低增益预期。
2. hypergraph_literature阅读/检索Link-MoE、C²GMoE、Hyper-SAGNN、SNALS、高阶链路预测对称性破缺等，建议优先已有L3语义对结构融合的条件化，避免直接移植不匹配的原生超边任务。
3. paper_experiment_priority也优先语义条件化，要求未中心化q与q+b控制，指出只比无语义输入强不足以证明背景校正机制。

主Agent选择一个低成本、可被反证的语义条件化筛选。源级dropout暂不执行。详细原始来源和分歧见NOVELTY_AND_DECISION.md。这是研究方向选择，不是确认新颖性或确认增益。

## 已启动内容

- 服务器：10.16.126.245；路径/home/ubuntu/DCDLP-main/L2_SEMANTIC_ROUTING_20261019。
- 环境：mei_env；本地代码E:/我的资料库/Documents/Downloads/DCDLP-main/L2_SEMANTIC_ROUTING_20261019。
- 六种门控：富输入+重复cosine、r、q、q+b、条件shuffle-r、r但R槽改为重复GRAPH（G/G/P）。各1523参数，原模型/L3/专家均冻结。
- 首批三数据集×种子0–2，共54门控拟合；若预声明门槛通过，再扩至0–9，共180门控拟合。不是180次backbone重训。
- 最多四任务并行，结合显存/磁盘余量准入；稳定检查时GPU97%、显存约2062MiB，一个种子任务已完成，其余训练中，无报错。此为历史检查记录，实时完成情况读取STATUS.json。
- 严格validation-only，无新split、无test；原归档和V4.5不改。

## 查状态与取结果

```powershell
& 'E:\anaconda\python.exe' 'E:\我的资料库\Documents\Downloads\DCDLP-main\L2_SEMANTIC_ROUTING_20261019\server.py' status
& 'E:\anaconda\python.exe' 'E:\我的资料库\Documents\Downloads\DCDLP-main\L2_SEMANTIC_ROUTING_20261019\server.py' fetch
```

取回后先看STATUS.json、reports/FINAL_REPORT.md、RESULTS_PHASE_A.json；若扩展还有RESULTS_ALL_10.json及NEW_SEEDS_3_9。保存全部六指标、逐种子表和validation分数。不要重复launch覆盖已部署任务。

## 收敛路径：不自动无限探索

1. **本轮先回答具体L2问题。** 超过原DSR但不过rich/q/sum控制，只能保留较弱的语义辅助融合线索。shuffle有变化且主方法优于shuffle，也不能单独证明机制成功。
2. **若出现可靠线索，固定单一版本再做端到端。** 优先“仅加性L3／仅语义路由／两者都有”、未中心化/对应shuffle和重复源；不要一边扫配置一边补主表。
3. **随后固定完整模型，补外部比较。** 现有BUDDY/LPFormer/经典启发式保留；SEALpilot不算官方复现。按目标期刊和成本选择Neo-GNN/ELPH或有必要的正式SEAL，避免每改一版就重跑全部外部。新增test仍需有界授权。
4. **完整指标与成本。** MRR主指标，CE/Hits10/Hits20/AUC/AP辅指标；参数、候选准备、门控拟合/总训练、缓存推理、显存和cache，口径分开。
5. **最后画图画表。** 主比较、组件递进、L2–L3配对交互/消融、逐种子差分、结构覆盖与权重描述、性能成本图。以实际表和可复现脚本为输入；不提前将探索性结果写成确定创新。

若本轮失败，停止该具体配置、保存不利证据，再审查下一笔投入；后台不会自行创造新变体。完成后用户通知取结果，当前前台不长时间监控。
