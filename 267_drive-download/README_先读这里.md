# 审稿驱动补实验与V4.5完整稿

本轮完成主Agent执行实验、三位子Agent独立模拟审稿、报告冻结后综合、30次补实验、候选与成本审计、论文修订。

1. paper_v4_5/main.pdf：当前完整英文审阅稿，包含19张正文表、8张图及S1–S9附录表，LaTeX/Markdown/参考文献与绘图代码齐备。
2. reviews/：三位审稿人的原报告及SHA256。它们评审的是V4.4，不应误称为对新V4.5的重新背书。
3. EDITOR_SYNTHESIS.md：三份报告冻结后的综合与实验选择。
4. AUTHOR_RESOLUTION_LEDGER.md：主Agent逐项处理记录、结论及仍需作者决定的信息。
5. experiment/reports/FINAL_REPORT.md：联合简化30次新训练，复用90条参考；主比较及全部统计。
6. ALL_FACTORIAL_METRIC_SUMMARIES.csv：四格六指标均值/SD及独立缓存后验证计时；逐种子在experiment/reports/ALL_PER_SEED_VALIDATION.csv。
7. experiment/raw_and_code/：30次新训练记录、60份验证评分NPZ、日志、只含训练/验证的候选fixture和代码。最终权重留在服务器。
8. information_audit/：复用的图可还原理论与历史descriptor反例。
9. FINAL_QA.json：报告冻结、20轮随机轨迹、评分复算、候选复现及稿件检查边界。

关键新结果为full−count/fixed验证MRR，Cora +0.002108（6/10，Holm0.582031），PubMed +0.002584、CiteSeer +0.007708（均9/10，Holm0.029297）。新方案缓存后验证推理约快10.4%–11.2%。不能把这项联合替换的损失说成I1/I2各自必要。

验证负例生成器只排除训练正边及自身query正边，因此存在0/2/1个与其他验证正边重叠的候选。原候选与原成绩保留，敏感性分析单列，没有新test访问。种子72200/72201已逐元素复现三图候选。

当前最强独立增量证据仍属于I3，I2作为具体结构融合架构有实用支持，I1作为具体编码组件有明确信息边界。下一步是作者通读、全量文献核验与具体期刊适配，不再自动增加弱变体或反复开启test。

还需作者提供的最终投稿信息包括期刊、作者/机构与声明、公开代码/数据链接。此稿不是期刊录用保证，模拟审稿也不是真实编辑决定。原V4.4及历史结果未改写。
