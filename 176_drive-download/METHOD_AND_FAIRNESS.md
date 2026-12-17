# 固定方法与公平性

五数据集：Cora、CiteSeer、Planetoid PubMed、ogbl-collab、HGB-PubMed。前三网主指标MRR（每正例20负例）；collab主Hits@50（共享100000负例池）；HGB-PubMed为既定head-group MRR。不得跨协议平均MRR。

五方法：

1. FULL：原始scalar L3的CONTRAST_JOINT/Proposed完整模型，20轮。
2. COUNT：已有75参数COUNT_NEW_FUSION对照，R细粒度token替换为log1p(T)/log1p(S)计数头，保留G/P、23维情境路由和33参数原L3。原R声明75、结构活跃51，COUNT为75活跃，不宣称有效函数类严格等容。
3. COS_CONTEXT：本轮新冻结的强语义控制；在路由情境和独立33头两处，将r同时换成端点cosine，各自仅使用训练统计标准化。参数数量不增加。它比只更换独立头的旧D_COS作用范围更广，名称/结果不混报；不得据单个对照宣称原始语义因果机制已确立。
4. NCNC：同协议原始宿主。
5. HGNN_STAR：HGNN归一化超图关联传播，两层64维、dropout0.1、对称乘积链接解码器，使用同一原生属性和训练图闭邻域超边。计算G=Dv^(-1/2) H De^(-1) H^T Dv^(-1/2)，稀疏分解执行；数值检查与稠密公式相差5.96e-8。它是HGNN到当前LP任务的明确适配，**不是NSLR-HMANN或DHGNN作者结果的重现**。

作者代码审查与版本保留在third_party及UPSTREAM_BASELINE_SOURCES.json。NSLR作者实现涉及N×N稠密求逆；DHGNN公开代码涉及稠密图处理及不同输入/评分约定，未为填表强行改成新模型。当前采用可在完整图上按共同遮蔽规则运行的稀疏HGNN基线；若未来需要最接近的NSLR正式比较，须另列准确适配范围，不能把本批HGNN分数冠以NSLR名称。

历史33组直接复用（FULL12、COUNT9、NCNC12），75个固定单元中补42组。额外保留已归档RICH/SUM/SHUFFLE情境控制，结果均在RUNTIME_AND_EXISTING_RESULTS.json；它们不按数据集选择后替换主方法。复用FULL/COUNT的9个引文配对已核对输入与逐epoch负例哈希一致。CiteSeer在.66缺失的20轮schedule从.250复制，60个epoch/seed数组哈希均与历史FULL trace一致。

历史四网划分、候选、负例schedule保持。HGB仅使用已准备V2：公开训练源中目标事实组90/10、seed20261063，正反同组，r2 disease–disease，原生文本属性200维，1:1类型合法负例并排除公开源已知正边，不使用test过滤。离线候选过滤范围包括拟划入validation的公开源正事实；其身份不用于拟合模型、选特征或归一化。该适配协议与官方随机tail HGB设置有差别，报告为本项目适配验证，不能对照官方排行榜直接声称胜出。

HGB使用2048训练batch，其余沿用1152/384/2048/8192。HGB的15组共同使用该预算与负例。训练时保留可见辅助关系，移除整个batch的目标及逆/重复事实；原vendor loop从监督边重建图会丢辅助关系，因此HGB采用显式共享训练loop。原L1/L2/L3计算定义保持；mask后重新构建图上下文，结构缓存采用原冻结kernel、无token/path截断。

输入层只为固定单目标关系提供三元组合法性和逆关系一致性；宿主仍是原无向投影，不将其称为新关系敏感神经编码器。

软件版本分别记录为.66 Torch2.8/cu128、.78 Torch2.6/cu124、.250 Torch2.5/cu124，设备V100/P100。HGB FULL/COUNT/COS按种子成组在同一设备执行；NCNC/HGNN外部参照与部分受控组可能在不同设备，保留版本/设备/耗时，不宣称跨设备逐位数值重放。
