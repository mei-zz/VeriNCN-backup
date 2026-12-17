# ResponseGraph首阶段12次100轮已完成并分析

优先阅读complete_analysis/ResponseGraph完整结果与L3保留判断.md和C2C_FINAL_REVIEW.json。所有12模型、132评分NPZ、132探针已备份本地；源码、输入、负采样、参数与初始化核对通过；六指标重算最大误差3.33e−16。没有新test/图划分/作图/论文修改。服务器已完成，启动时的C2C_HANDOFF.json和稳定进度是历史记录。

按用户标准保留RG的外部竞争力，优先保留预先定义的RESP_SET作为更有证据的替代L3候选：CiteSeer100MRR0.915825，相对同宿主M0+0.006542（3/3），50–100尾段+0.002641（2/3）；AUC+0.000602（3/3），CE−0.033550（3/3）。AP对M0−0.000890，未改善所有指标。SET对NCNC/BUDDY100 MRR分别+0.023239/+0.033056，AP+0.044636/+0.020438，均3/3。原L3不是晋级硬门槛。

RG真实关系编码没有胜SET：RG MRR/AP0.910968/0.838749，SET0.915825/0.841449。因此不能把图连边必要性写成已验证创新。SET仍有degree/role/coherence和集合上下文，不是完全无结构的网络；本轮支持其组件价值，响应特异性尚缺同参数RAW_SET。最小下一实验建议RAW_SET三种子100轮，不重复现有模型；当前未自动启动，也没启动collab。

完整数据：reports/ALL_PER_SEED.csv、ALL_MEAN_SD.csv、RG_PAIRED_CONTRASTS.csv、ALL_RESULTS.json。新分析：complete_analysis/RG_AND_SET_PAIRED_WITH_TAIL.csv、ALL_EPOCH_CURVES.csv、CLASS_CE.csv、RUN_COST.csv、EXISTING_ELPH_CONTEXT.csv、FINAL_SCORE_REPLAY.csv、FINAL_INTEGRITY.json。权重/评分/探针在results/。指标仅既有validation，每正query20负候选，未验证跨数据集泛化。
