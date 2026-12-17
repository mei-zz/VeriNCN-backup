# 最新实验判断与V4.3审阅稿

当前结论：I3的独立增量证据最充分；I2可作为三源结构残差融合架构保留，候选路由的特异性贡献仍未确立；I1放入结构专家实现与消融。

- RESEARCH_DECISION_ZH.md：完整科学判断、正反证据、论文定位和下一步优先级。
- manuscript/manuscript.md：完整英文V4.3，212词摘要，收敛为架构、上下文校正、受控实证三项贡献。
- manuscript/main.pdf：19页英文审阅PDF，已渲染检查；不是已完成期刊适配的投稿终稿。
- manuscript/main.tex / references.bib / build_pdf.py：编译源与可重建脚本。
- manuscript/figures：Figure3新增5/20 epoch六面板，PDF/SVG/600dpi PNG及全部逐种子绘图数据；其余图继承且保留预算范围说明。
- manuscript/tables/V43_Table01–15：随当前正文编号的表；旧名称表保留作源数据。
- VERIFIED_TEST20_CONTRASTS.csv / VERIFIED_TEST20_ALL_METRICS.csv：重算的21项配对统计和全部六指标。
- RECORD_RECONCILIATION.json / FINAL_QA.json：数据核对与稿件检查边界。

核心修正：保留PubMed上旧DSR对固定融合的探索性正向信号；移除“不显著等于等价”的措辞；注明GLOBAL_CAP零输入只匹配声明参数量；5/20 epoch分开报告，LPFormer不是等算力比较。

原06_V4_2_manuscript及此前归档未改写。所有操作都基于现有保存记录，没有新训练或模型test评估。

下一项研究资源优先用于一项不同技术路线的现代外部基线比较；本轮完成判断和可审阅稿，不自动开启新的评估批次。文献仍需全量逐字段核验，作者信息、数据/代码发布地址与具体期刊声明待确定。
