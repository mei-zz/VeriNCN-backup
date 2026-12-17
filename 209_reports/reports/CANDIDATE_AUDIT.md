# 十项L3候选：交叉讨论、剔除记录与创新边界

日期2026-10-20。用户要求多agent充分复盘、提案、独立审查，严重重合直接剔除。三个agent分别承担失败证据、模型设计、独立先例审查，互相发送提案并质疑；主agent统一实现，模型agent只读复核关键公式。

## 不把十项候选预先当成十项创新

目前没有办法客观保证每项都有高概率提升或全球无人做过。批准意味着：有明确科学问题、不同于旧失败实验及最近成熟套路的具体信息/约束区别、可以低成本反证。最终是否足以成为Q2/Q3论文贡献，仍由完整结果及针对性控制决定。所有候选和失败结果一起报告，不能从十项中挑一个小涨幅就宣称首创。

## 历史失败的事实与假说

- 原始L3正式20轮对D_COS三数据集+0.013252/+0.006743/+0.010162、各10/10，是保留核心。
- Adaptive-lambda未改善collab20；SCESC未进入预测训练，原因是参照支持不足，不能把它说成科学假设整体证伪。
- SOC/WITNESS的局部排序信号存在，普通FOUR/容量经常竞争；新特征必须保留这些强对照。
- ROLE后期MRR不稳，且角色与归一化变化混杂。不能默认加轮数补救。
- learned-phi20真实训练、打乱有力，但Cite正例CE.161185→.489002。固定属性空间被压缩或优化干扰只是猜测，不是已证原因；本轮保留原始L3和原始语义身份通道。

## 明确剔除、未训练的初稿

1. 普通非回溯二跳语义聚合：精确删边正确性不构成新机制，与成熟多跳方法差别不足。
2. 自相似×逆度邻居加权：与IGLP/属性增强AA、RA重合明显。
3. 裸GaussianRFF-MMD：成熟分布距离的直接套用。
4. 普通tr(CuCv)/Frobenius协方差比较：成熟二阶核。
5. 仅核化旧L3、普通属性modularity trace：补一点符号或核仍不足。
6. 新φ再压低维、换λ/温度、旧SOC协方差投影改名：不重复。

这些初稿没有进入神经训练；源代码中临时占位参数不代表运行了这些模型。最终NAMES名单及SOURCE_FREEZE权威。

## 最终批准的十项

|编号|程序名|明确区别与合理动机|审稿风险与强反证|
|---|---|---|---|
|1|SIGNED_COORD|分离逐坐标支持/反对，补充原r抵消后丢失的证据总量|正负分解成熟；须赢重复r和通用FOUR|
|2|NEIGHBOR_DOMINANCE|计数多少邻居偏向对方，不是均值幅度或LME极端值|秩统计成熟；须与旧LINEAR/WITNESS及打乱比较|
|3|DIRECTION_ENERGY_RANK|在当前端点差方向上比较两邻域经验分布的秩与energy，能区别相同低阶矩|energy/rank不是发明；小度退化、投影与通用统计解释需保留|
|4|IDENTITY_RESIDUAL_METRIC|原始四项保留，只学习额外秩一度量方向，避免34用φ替代原几何|低秩度量成熟；同8参数的METRIC_GENERIC必需|
|5|SEMANTIC_P3|合法三跳实际中间边语义支持减两端自身边背景，不是共同邻居cos乘积|属性路径已有先例；当前只是具体校准组合，胜出后仍需未校正路径控制|
|6|ENDPOINT_COV_EXCESS|从整体协方差耦合中剥离端点差方向正交部分；普通协方差核不随固定端点方向改变，本式会变|投影、二阶核成熟；COV_GENERIC含K/Korth/scale/normalizedExcess，不能只赢shuffle|
|7|CROSS_BRANCH_EXCESS|真实P3分支配对在当前候选差方向上的协方差，减固定分支边际乘积|Pearson/configuration模型成熟；区别普通modularity trace但仍需度保持重连控制，初筛机制未决|
|8|LOCAL_SPAN_RIDGE16|对方属性由本端邻域语义子空间解释程度，减自身解释背景，不只比较均值|ridge重构成熟；跨/自身具体任务不同，需普通同信息重构控制才能强化机制|
|9|LOO_INFLUENCE|精确删除一条端点邻居边后实际原L3变化区间，衡量单邻居支配与冗余支持|不是因果证书；CRIAGE等影响分析已有，需度/一致性/LME排除简单解释|
|10|EGO_SUPPORT_ORGANIZATION|同邻域属性multiset和全部矩不变，属性支持在ego内部边上的排列仍可改变候选统计|Moran成熟；覆盖率、ego内属性置换控制必需，不能只用总体候选shuffle证实机制|

数学实现复核：目标边先删除；LOO重算符号与归一化、Sherman–Morrison删邻居、端点协方差超额恒等式、metric缓存与运行时、simpleP3四点互异均获只读复核。84toy候选覆盖零属性和目标边存在/不存在；数值秩并列1e-12处理属于训练前修复。

## 两项训练前数值修正

1. 独立NumPy与稀疏点积累加次序使理论相等的投影出现1e-16差异，rank采用固定1e-12数值并列；在任何神经结果前修复并保留日志。
2. 初始端点协方差比例除以接近0的K，在无标签Cora缓存中标准差达2764。主agent改为Frobenius尺度，比例有界；加强generic为同信息4输入33参数头。仅使用无标签数值诊断，尚无神经结果；旧cache和源码存服务器infrastructure_revisions。

## 先例核查与主张边界

- LPFormer：https://arxiv.org/html/2310.11009v3 已有候选/邻居属性和位置编码，一般“候选感知聚合”不是区别。
- GraphSAGE：https://arxiv.org/abs/1706.02216 ，邻域编码已有。
- LowFER：https://proceedings.mlr.press/v119/amin20a.html ，低秩双线性交互已有。
- 属性增强启发式：https://github.com/simondelarue/link-prediction-without-learning 。
- IGLP：https://www.sciencedirect.com/science/article/pii/S095070512600818X ，结构与属性重要性限制普通权重方案。
- CRIAGE：https://aclanthology.org/N19-1337/ 是删除KG事实、估计重训嵌入的攻击/解释；本轮LOO是不重训的原L3解析敏感度输入，有具体区别。
- 普通assortativityLP：https://link.springer.com/article/10.1007/s13278-021-00787-3 ，不把相关性统计当首创。

未检索到完全同式不等于全球优先权证明。保留“候选条件约束＋实证增量”的具体贡献，不发明首创称号。选出性能领先者后仍需最贴近的机制控制；本轮程序不自动宣告论文ready，不访问test，不自动长轮。
