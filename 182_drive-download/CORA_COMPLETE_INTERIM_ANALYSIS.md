# Cora三种子完整阶段结果；PubMed仍在运行

12/12 Cora fits finished. This is a complete Cora cohort, NOT the24fit overall result. No configuration changes are made from these results. All fixed PubMed experiments continue, no further modules or parameter scans.

|方法|MRR均值|种子0|种子1|种子2|
|---|---|---|---|---|
|SOURCE100|0.874063|0.884112|0.863509|0.874570|
|CLEAN_CONTINUE|0.874628|0.881704|0.865726|0.876453|
|AUG_CONTINUE|0.877009|0.883679|0.869651|0.877698|
|AUG_POINT_KD|0.876665|0.884267|0.869799|0.875929|
|AUG_MARGIN_KD|0.876701|0.884440|0.867180|0.878482|

AUG_CONTINUE−CLEAN_CONTINUE MRR +0.002382，3/3正向；AUG_MARGIN_KD−CLEAN_CONTINUE +0.002073，3/3正向；AUG_MARGIN_KD−AUG_CONTINUE −0.000309，仅2/3正向。因此目前支持普通缺边训练适应，未显示分差蒸馏超过增强强控制。源100轮权重MRR0.874063仅作历史参考，等预算比较以四个120轮模型为准。

所有方法在每个种子使用相同初始权重、输入及负例schedule；三个增强臂的minibatch顺序也完全相同（CORA_PAIRING_CHECK.json）。bootstrap2000次查询共享重抽样，保留3种子对应，n=263而非789。全部逐种子差值/95%CI见CORA_COMPLETE_PAIRED_QUERY_CI.csv。没有开启test、改目标指标或挑checkpoint。

限定判断：保留普通增强的性能收益，蒸馏额外增量尚不成立；最终跨数据集GO/LIMITED_GO/NO_GO等待完整PubMed，不用Cora最优臂与PubMed另一个臂拼成绩。此处不是独立划分或独立数据集复验。


## 与已知普通增强绝对成绩的对照

52号既有AUG_CAP100的Cora MRR均值为0.877447；新AUG_CONTINUE120为0.877009，尚未超过这个已知普通增强参考。两者训练起点/过程和运行栈不同，故仅作绝对背景，不能当同预算机制对照。当前相对CLEAN_CONTINUE的正向增量，不代表刷新项目最佳指标或证明新蒸馏设计有效。
