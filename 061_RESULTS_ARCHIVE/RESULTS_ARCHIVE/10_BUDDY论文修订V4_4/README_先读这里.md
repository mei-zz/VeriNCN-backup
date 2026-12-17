# BUDDY完成后的论文材料

- 实验结果与论文影响.md：中文结论，包含Cora负向结果及全部预算。
- manuscript/main.pdf：完整英文V4.4审阅稿；加入BUDDY方法、六项配对比较、六指标附录及资源说明。
- manuscript/manuscript.md、main.tex、references.bib、build_pdf.py：正文与可编译源。
- manuscript/figures：Figure3增加BUDDY20和100，PDF/SVG/600dpiPNG及全部420条绘图种子记录。
- manuscript/tables/V44_Table01–16：对应当前正文表号；S4/S5位于正文附录。
- EXTERNAL_COMPARISON_ALL_PER_SEED.csv：完整模型20、BUDDY20/100、LPFormer100的全部120条六指标记录。
- VERIFIED_BUDDY_PAIRED_CONTRASTS.csv、RESULT_QA.json：重算配对与评分完整性。

主要结论：完整模型20在PubMed/CiteSeer上超过BUDDY20，Cora上低于BUDDY20；三个差异均通过本次六项Holm校正。BUDDY100在三图均低于BUDDY20，两个预算均保留。模型与参数没有按结果调整。

原09目录保留30次训练、60次test及150份评分NPZ和日志。模型权重仍在服务器。原V4.3及更早归档未改写。

当前稿件可供作者通读，仍需目标期刊格式、作者与声明、代码/数据公开地址以及全部参考文献逐字段复核。下一步优先收敛这些材料；本轮没有自动启动新的算法探索或额外test。
