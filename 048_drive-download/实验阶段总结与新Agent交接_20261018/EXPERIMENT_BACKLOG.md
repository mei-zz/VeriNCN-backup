# 实验缺口与优先级：建议，不是已经执行的任务

所有新协议用既有划分，不默认建立fresh holdout。数据集为Cora/PubMed/CiteSeer，默认参考既有种子0–9；具体外部训练长预算先按官方设定和资源冻结，不能按test选择。主要MRR，辅以CE/Hits10/Hits20/AUC/AP。以下没有新test授权。

|优先级|科学问题与下一项工作|现有证据/缺口|最有力的对照及失败解释|
|---|---|---|---|
|P0|SEAL外部比较，先实现兼容冻结split、候选与target masking|BUDDY/LPFormer已做；局部子图GNN路线尚缺|作者实现+相同输入/候选；不能换默认split；若完整模型输则保留结果，说明适用范围|
|P0|I1增益来源：秩描述还是计数/覆盖？先逐候选归因与已有消融汇总|两数据集R有正向；COUNT强对照未拉开；联合简化两数据集损失|同有效容量count、GRAPH重复、rank shuffle、no-count；结果不支持rank则保留表示/系统价值，不伪称rank必要|
|P0|I2路由何时有效？直接比较候选自适应融合与更强替代|PubMed小正向、联合简化正向；GLOBAL/SHUFFLE限制强机制结论|同容量固定/全局权重/候选对应shuffle/重复GRAPH；先避免重训已有同协议对照|
|P1|Link-MoE近邻方法比较或严格模块对照|是DSR最近的prior art；尚无当前协议完整对照|区分专家、路由输入、融合对象与训练方式；只不同命名不算区别|
|P1|Neo-GNN外部比较；ELPH作为BUDDY同族补充|当前无共享协议完整记录|先做16GB/依赖预检；官方旧环境勿污染mei_env；ELPH不是独立于BUDDY的路线|
|P1|原生20epoch负采样稳健性|现有20epoch固定候选总体扩展，非原生每轮采样|完整vsD_COS，3×10×2=60fits候选计划；训练可见新负例、共享随机流，先冻结归一化与新缓存；不可宣称已做|
|P1|主模型NCN跨host 20epoch及现有checkpoint评估覆盖|现有NCN120个5epoch val；近期协议test未完成|相同host下基线/I1/融合/完整配对；新test另授权|
|P1|I3对比形式必要性|对D_COS增益最强|[c,q+b]同33参数；[c,q,b]41参数需标容量差；不要把所有邻域语义收益归因固定减法|
|P1|完整效率比较|有部分cached latency/训练耗时；预处理成本缺口|分离预处理、训练、推理、cache、峰值显存；缺失标NR，禁止跨不同计时口径作倍率|
|P2|跨域/更具挑战候选协议|当前三引用网络覆盖窄；外部hard-negative不完整|先核查已有公共LP split是否可复用；不得擅自新划分或把节点分类mask当LP split|

## 第一笔实验建议：SEAL

价值：补上与sketching和Transformer不同的局部子图方法，检验结果是否只对已选基线有利。先读官方实现，冻结DRNL/层数/特征与删边配置，以相同训练可见图与既有validation候选跑功能检查；先记录CPU提取开销、缓存尺寸、吞吐及16GB显存。采用官方固定长预算与20epoch检查点并列，不能事后挑较差基线预算。是否全十种子以可执行资源计划为准，不用小试结果调参。

SEAL作者仓库：https://github.com/facebookresearch/SEAL_OGB 。其默认划分与本项目不同，必须接现有冻结数组，不能直接运行默认随机划分。
Neo-GNN作者仓库：https://github.com/seongjunyun/neo-gnns 。原环境老，官方OGB资源要求不能假定16GB可直接满足。
Link-MoE作者仓库：https://github.com/ml-ml/Link-MoE/ 。这是I2近邻方法，不应只做泛泛文字区别。
BUDDY/ELPH作者仓库：https://github.com/melifluos/subgraph-sketching 。BUDDY已完成，避免重复。

## 建议的“转正式写作”检查项（由用户决定，不是新硬门槛）

- 外部比较覆盖至少不同机制路线，并报告Cora不利结果；预算/候选/删边/输入差异透明。
- I1、I2有清楚、可被对照证伪的问题；保留正向证据，机制不支持的范围明确。
- 主要贡献能对应主表、针对性消融、结构覆盖图及效率表。
- 全部种子与原始分数可追溯，test使用与历史选择过程公开。
- 缺失实验有理由；没有用参数搜索或重复test制造好看结果。
- 不要求每个数据集或每个指标均超过每个baseline；不以性能直接推出原创性。
