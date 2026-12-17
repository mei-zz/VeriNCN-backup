# 本轮243次实验全部完成，结果已取回

当前权威科学报告：[LOO十项增强完整结果与方向判断.md](complete_analysis/LOO十项增强完整结果与方向判断.md)。全部训练为100轮，Cora/PubMed/CiteSeer各3个配对种子，固定100终点，无test。共243个新模型权重、2673份scores、2673份分支探针。243份最终六指标独立重算一致；源码/输入哈希及100轮负采样序列核对一致；本轮无OOM。服务器GPU计算进程已退出。

**首选保留ROLE_COALITION/Cora AP**：0.797613，相对旧LOO+0.001532（三种子均正），对容量+0.004759（三种子均正）；随机群+0.000563（2/3），尾段保留。角色特征覆盖40.3%的正样本，子群AP相对旧LOO/随机群均改善；不改善该子群MRR。它是范围清晰的探索线索，不能宣布普遍提升或机制唯一成立。

次级保留EGO_INFLUENCE/CiteSeer AP、TAYLOR_REMAINDER/CiteSeer MRR/AUC、DIRECTIONAL_LEVERAGE/PubMed固定100轮MRR，完整边界与不利对照见报告。严禁把各数据集最好的不同候选拼成一个已冻结模型。

完整数字：reports/ALL_PER_SEED.csv、ALL_MEAN_SD.csv、PAIRED_CONTRASTS.csv、TAIL50_100_PAIRED.csv、CLASS_CE.csv。重点与外部NCNC/BUDDY100轮比较：complete_analysis/FOCUSED_LEADS_WITH_TAIL.csv、EXTERNAL100_PER_SEED.csv、EXTERNAL100_PAIRED.csv；子群：ROLE_POSTHOC_SUBGROUPS.json及逐seedCSV；重算与完整性：FINAL_INTEGRITY.json；本轮结果：results/。每个正查询20个负候选，结果不是全图排名或新test。

最新交接：complete_analysis/C2C_FINAL_REVIEW.json，C2C_CLOSEOUT.md，COMPLETE_DATA_INDEX.json。启动时的C2C_HANDOFF与8/243、194/243快照均为历史记录。没有新训练、test、作图、论文更改或后续候选自动启动。等待用户研究决定。原L3与既有方法保留。
