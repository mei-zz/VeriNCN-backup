# RAW_SET三次100轮已完成并分析

权威报告：complete_analysis/RAW_SET完整对照与L3最终保留判断.md。新3权重/33评分/33探针全部取回，六指标重算最大误差2.22e−16；源码、父缓存、参数/初始化/输入、100轮负采样核对通过。无OOM，GPU空闲。旧12模型和9参考结果直接复用。没有新训练/test/图表/论文修改。

RESP_SET继续作为优先替代L3候选保留。固定100轮对RAW_SET：AUC+0.002230（3/3），尾段+0.001237（2/3）；AP+0.005329（2/3），但尾段−0.002030（1/3）；MRR+0.000492（1/3），尾段−0.004798（1/3）。删除响应最可靠的范围化增量在AUC，不是MRR。SET架构本身已贡献大部分MRR提升，不能将全部MRR差值归给新响应。

RESP_SET AUC.983628，对M0+.0006023/3、RAW_G+.0015723/3、RAW_SET+.0022303/3，外部NCNC+.0038783/3/BUDDY+.0117653/3，旧L3参考+.0019843/3。RAW_SET AUC.981398反而低M0.983027三个种子，输入差别有实证价值。原L3不是全面超越门槛。Cite单数据集验证，不等于泛化已解决或世界首创已证明。

下一建议固定RESP_SET，在collab对M0/RESP_SET/RAW_SET三个种子100轮共9次，外部NCNC/BUDDY100复用；先资源预检，SET无需ego/身份边，批内生成token以避免全量cache。此9次当前未启动。不要再补更多Cite小公式。

完整数据reports/ALL_PER_SEED.csv、ALL_MEAN_SD.csv、SET_PAIRED_CONTRASTS.csv、FACTORIAL_INTERACTION.csv、ALL_RESULTS.json；曲线complete_analysis/COMPLETE_FACTORIAL_EPOCH_CURVES.csv；新结果重算FINAL_INTEGRITY.json、RAW_SET_FINAL_SCORE_REPLAY.csv；状态complete_analysis/C2C_FINAL_REVIEW.json。启动C2C_HANDOFF.json为历史记录。
