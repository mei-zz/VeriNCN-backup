# L3强化：二阶邻域语义背景对比

## 最新状态：15/15已完成并分析

完整记录、30份checkpoint和30份评分文件已取回。阅读“完整结果与研究判定.md”和C2C_HANDOFF.md。SOC20主指标不升级原始L3；SOC5 Hits10对原始及全部匹配对照均正均值/2种子胜，作为预算特定线索保留。四方差MLP20 MRR、普通方差CE/AUC/AP也有范围明确的正向结果，未删掉。当前没有本轮待跑训练，没有新test/调参/绘图/写稿。下方运行说明和Agent方案是事前历史记录。

## 为什么选这个方向

用户担心原L3过于简单，要求多Agent检索、讨论并由主Agent执行。三Agent分别负责文献、历史失败及方案可行性。比较了角色分解、核均值/OT、路径语义、普通方差等方向后，主选“二阶自身/跨端点语义背景差”。详见MULTI_AGENT_REVIEW.md，保留替代方案、近邻文献和独立审查修正。

原始L3均值对比保留；新增维度描述邻域的语义分布，而不再学习旧q/b的缩放，也不再依赖SCESC稀有匹配参照。它是研究候选，不是已确认的新创新。

## 公式与论文解释

对于删除候选边后的邻域，C_i是单位属性向量的中心协方差。记a=xu^T Cu xu,b=xv^T Cv xv,c=xu^T Cv xu,d=xv^T Cu xv。

- 自身背景方差=(a+b)/2。
- 跨端点投影方差=(c+d)/2。
- 二阶对比s=(c+d-a-b)/2。
- 归一化对比=s/(1e-8+(a+b+c+d)/2)。

原一阶L3侧重平均语义差异；新特征测量候选方向在两侧局部分布中的差异。可以用同图结构、同度数、同端点cosine、同邻域均值/一阶四内积/原r、同普通方向方差，但s=±0.36的反例证明信息区分。不是通过把公式写复杂就断言创新。

最近PNA/MM-GNN/Second-Order Pooling等已覆盖多聚合器、矩和二阶统计，不能声称首次使用方差或协方差。这里的候选贡献是具体的局部candidate cross/self背景双差和与原L3的互补；能否提升、是否值得写为强化贡献，等待本轮对照。图派生邻域/星形集合是语义分布，不是新增原生超图观测。

## 已通过预检

- 154个候选，GPU投影统计与独立NumPy完整协方差最大误差4.44e-16。
- 目标边删除后重建一致，端点交换误差1.11e-16，度0/1方差精确0。
- 四方差MLP双方向共享输出平均，a/b与c/d标准化绑定，保证对称。
- 新补充头均33参数，无padding；原始L3头保留。
- 全4636534个候选精确full128维计算，无随机投影/邻居采样；缓存185461488bytes，预处理总17.37秒，其中投影阶段8.24秒。
- 全验证160084个正/负候选中，98.29%有非零s；与原r相关−0.03895，与cosine相关0.02530；这些仅为特征诊断，不是独立性或性能证明。
- 语义坐标置换改变约98.29%验证候选特征；它保留协方差谱/trace，但不是节点对应打乱。

## 最小训练与对照

任务L3_SECOND_ORDER_CONTRAST_COLLAB_20261019，服务器10.16.126.245，/home/ubuntu/DCDLP-main/同名目录，mei_env。

|新臂|补充信息|额外参数|
|---|---|---:|
|SOC|二阶cross/self背景差及归一化差|33|
|CAPACITY|重复原cos/r，检验加容量|33|
|FOUR_MOMENT_MLP|同样a/b/c/d全部信息，普通对称MLP|33|
|VARIANCE_MAG|候选差向量方向的方差总量/差量|33|
|SHUFFLED_AXES|只置换协方差语义坐标后的同样背景差|33|

5臂×种子0/1/2，共15次20epoch新训练；原始3个参考复用。固定保存5/20，20主预算。每个新模型39961参数，原39928。共享原始NCNC64collab参数、原R/G/P/router、原cos/r语义头、负例池、batch8192和原初始化；新头零输出初始化。原模型权重和历史指标不改。

主指标official fullvalidationHits50；同时保存Hits10/20/100、global_poolMRR、CE/AUC/AP。低度min_degree<4固定组仍对完整100000负例池排名。不要与Link-MoE尾部20000负例评估或旧citation1:20MRR混算。

若SOC只胜原模型但不胜同信息MLP，保留二阶信息收益，限制特定背景差形式的机制解释。普通方差/坐标置换控制若匹配收益也如实保留。用户不要求所有指标通胜，但不能从全阴性结果挑零星种子称创新成立。无自动救援、扩种子或下一候选。

## 运行与边界

GPU预处理后最多3GPUworker，按空闲显存>=4.5GiB和磁盘>=2GiB admission。任务启动时GPU空闲，磁盘约8GiB余量，本轮无须清理、未删除数据集。父任务大R缓存仍在/dev/shm，经核验后复用；重启会消失，需要重建，原始输入及当前新矩缓存/检查点/分数在持久盘。

原始L3、Adaptive-lambda、SCESC历史全部保留。本轮不读/评分test、不新划图、不绘图、不改论文。先让后台完成15次，用户要求取结果时再分析；稳定运行后停止前台监控。

## 取结果

- 状态：本地E:/anaconda/python.exe执行E:/Z/soc_collab_status.py，保存STABILITY_SNAPSHOT.json。
- 收集：同Python执行E:/Z/soc_collab_collect.py，完整结束才汇总。
- 服务器STATUS.json：completed/total=15，active/pending。
- 每run：results/arm/seed*/result.json、PARAMETER_AUDIT.json、validation_epoch5/20.npz、epoch5/20.pt.gz。
- SANITY.json、cache/READY.json与SOURCE_FREEZE.json：定义、预检和来源。
- MULTI_AGENT_REVIEW.md、references.bib、PROTOCOL.md：讨论、文献及冻结实验方案。

任何方法的“可行/有区别”都不是“增益已确认”。最终decision待结果。
