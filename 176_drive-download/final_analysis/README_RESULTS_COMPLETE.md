# 64号实验已完成并分析

75/75单元齐全；42新训练、33复用；6个回传副本去重。原始评分、配置、负结果和启动失败记录完整保存，test关闭，.245未连接。

结论：LIMITED_GO，保留固定方法的条件性收益；通用同质/异质排序与高阶表示普遍必要性不成立。

先读FINAL_ANALYSIS.md与DECISION.json。全部逐种子指标ALL_PER_SEED_METRICS.csv，均值/SD见MEAN_SD_ALL_METRICS.csv；主要配对比较PAIRED_QUERY_BOOTSTRAP.csv，辅助AP/AUC见AUXILIARY_PAIRED_QUERY_BOOTSTRAP.csv；HGB全局/查询内差异见HGB_GLOBAL_AND_WITHIN_QUERY_DIAGNOSTIC.csv。

完整原始评分与查询贡献NPZ位于E:/Z/后续实验结果_20261018/64_FIXED_MODEL_CONVERGENCE_20261025/final_analysis。RESULT_SOURCE_INDEX.csv提供每个单元的实际来源，METRIC_REPLAY_AUDIT.csv给出重放误差。镜像目录只放文本/CSV/JSON/代码，避免重复复制原始大数组。
