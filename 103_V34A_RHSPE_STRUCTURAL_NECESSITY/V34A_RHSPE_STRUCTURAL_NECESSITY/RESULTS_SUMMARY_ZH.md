# V34A 实验结果摘要

**最终分类：FULL_CONTEXT_GAIN_EXPLORATORY**

- 结构可约化：原始星超图的加权二部投影满足 `m(x,w)=2A[x,w]+A²[x,w]`（非对角项）。候选屏蔽后，支持数 S 与 R-HSPE token 数 T 均由加权投影精确恢复。
- 图重构：C6 不读取 C1 token 缓存，直接由训练图、中心度和 target masking 重构秩对 token；Cora、PubMed、CiteSeer 的 train/discovery/confirmation 共 9 个缓存中，source_tokens.npy 与 graph_tokens.npy 的 SHA-256 均完全一致（共 524,802 个候选）。原报告 False 是后处理错误：把 C1/C6 训练指标是否逐位相同误当作特征重构判据。训练结果未修改。这说明 R-HSPE 是图派生表示，不是独立观测信息。
- Phase A 晋级门：通过，进入了确认集评估。达标数据集：citeseer。
- 确认统计：COMPLETE。5 个配对种子的双侧精确 sign-flip p 值下限为 0.0625，15 项 Holm 校正无法达到 0.05；确认集正均值仅作为性能信号。
- 所有数据集的每 seed MRR、CE、Hits@10/20、ROC-AUC、AP、参数量、训练时间、峰值显存均见 Phase A/B CSV 和 MASTER ledger。
- 历史 test 未读取、未复评；R-HSPE、DSR、V3.1 未修改。完整解释见 `FINAL_REPORT.md`。
