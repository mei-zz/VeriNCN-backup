# 子Agent讨论、文献与主Agent决策

## 三个独立职责

1. l3_literature_direction：检索图/超图链路预测、候选相关编码、邻域分布文献，比较方向方差、拓扑见证路径语义、OT。
2. l3_failure_and_mechanism：审查原始L3、Adaptive-lambda失败及SCESC覆盖失败，建议共享/专属角色语义，备选核均值对比。
3. l3_independent_feasibility：从增益可能、论文区别、工程成本及反证控制独立评价，提出二阶cross/self背景差公式及等均值反例。

主Agent负责取舍、实现与服务器执行；子Agent未修改代码或启动训练。最终方案经文献Agent与独立可行性Agent再次审查。不是通过多人意见证明有效，性能与机制仍由预声明对照决定。

## 候选比较

|方向|可讲的机制|成本/风险|选择|
|---|---|---|---|
|再学lambda/改变null候选池|对旧r或参照定义再拟合|Adaptive20全部均值不利；SCESC当前支持13–16%，不宜盲救援|不选|
|共享/专属邻域角色语义|剥离共同社区背景|全覆盖、便宜，但NCN/NOH/LPFormer及历史角色探索接近|保留备选，首轮不并行多候选搜索|
|核均值/RFF|把均值对比升级为分布嵌入|有真实新信息，但核方法/核超图先例多，带宽/随机投影易引入额外解释|保留备选，不做扫参|
|路径见证语义|绑定真实跨邻域边与属性|机制较强但数百万候选路径预处理成本高|不选首轮|
|普通方差sum/gap|解释多主题邻域混杂|成熟矩聚合重叠大，背景校正故事不足|作为对照|
|二阶自身/跨端点语义背景差|比较端点方向在两侧局部分布的支持差异|可给同均值反例，全128维精确查询，无随机null|主选|

## 主选方案与三项客观评价

令a=xuT Cu xu,b=xvT Cv xv,c=xuT Cv xu,d=xvT Cu xv，新增s=(c+d-a-b)/2及s/(1e-8+(a+b+c+d)/2)。原始一阶L3保留。

- 增益可能性：中等，尚无新数据证明。原L3只见均值，合作网络多主题邻域可能均值相同而分布不同；新信息可能改善候选前排和阈值排名，也可能因低度估计噪声失败。
- 论文角度：从一阶背景差深化为候选方向的二阶背景差，具有可检验的具体归纳偏置和反例，不靠增加网络深度制造叙事。
- 最近方法区别：不是首次方差、协方差、多阶矩或候选编码；限定为这种局部candidate cross/self双差及其配套证据。没有检索到完全同样的精确组合不等于证明全球原创。

## 独立审查修正

四方差普通MLP必须端点对称：输出共享MLP两方向平均，输入[a,b,c,d]交换为[b,a,d,c]；标准化也对a/b、c/d绑相同统计。参数保持33，但多一次小头前向。比只对照一阶四项内积更强，因为它拥有构造s的全部二阶信息。

坐标打乱只置换covariance或端点查询方向之一，不同时置换属性与covariance，否则二次型严格不变。它是语义坐标对应控制，不称节点背景打乱。

全128维直接GPU邻域投影sum/sumsq，一次缓存10个候选统计；不存15.46GB稠密节点协方差，也不以16维随机投影偷换精确公式。度0/1协方差0，有定义的零证据不是SCESC缺匹配参照。

## 已核验primary文献与边界

- PNA (NeurIPS2020),Principal Neighbourhood Aggregation for Graph Nets: https://papers.neurips.cc/paper_files/paper/2020/hash/99cad265a1768cc2dd013f0e740300ae-Abstract.html 。已建立多聚合器与度数缩放，普通多统计量不是创新保证。
- MM-GNN (WSDM2023): https://arxiv.org/abs/2208.07012 。已用多阶邻域矩建模分布；不声称首次用矩保留语义分布。
- Second-Order Pooling for GNNs: https://arxiv.org/abs/2007.10467 。已研究二阶/双线性/注意力图池化；区别是本方法的局部候选背景差，而非全图池化。
- LPFormer: https://arxiv.org/abs/2310.11009 。候选相关关系编码已有先例，不声称首次candidate-aware。
- NOH,Neighborhood overlap-aware heterogeneous hypergraph neural network for link prediction: https://www.sciencedirect.com/science/article/abs/pii/S0031320323005162 。邻域重叠与超图语义融合已有先例，不把共同邻居/高阶一词本身作为新意。
- NSLR-HMANN,Hypergraph modeling and hypergraph multi-view attention neural network for link prediction: https://doi.org/10.1016/j.patcog.2024.110292 。图派生超图及多视图注意力已有工作。当前星形邻域分布仍由原训练图和属性决定，不产生额外原生超图观测。

本轮检索有范围，不是系统性穷尽所有同构公式。若未来表现正向，再对保留方法做更完整的新颖性审查；此处只作研究定位，不写正式论文、不保证增益或期刊接受。

## 执行决定

反例范围：它区分原L3、所列一阶均值/内积与普通方差特征，不证明完整NCNC、任意非线性GNN或原始图/属性不能恢复这些量。

GO_TO_MINIMAL_EXPERIMENT。15个新fit（5新臂×3种子）对3个已有原始参考；同图/候选/20epoch、test关闭。任何有用正向结果按具体指标保留，特定背景差机制必须经同信息MLP、普通方差与有效打乱比较。失败不自动救援或扩展。服务器稳定后停止前台监控。
