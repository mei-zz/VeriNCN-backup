# SIX_DATASET_PROTOCOL_MATRIX

六网络由用户确认：Cora、CiteSeer、PubMed、ogbl-collab、Chameleon、Amazon Photo。configs/dataset另有ddi/ppa，不属于本次选定六网。当前六网都是同质图；Chameleon是异配性场景，不是异质节点/关系图。PyG以[HeteroData](https://pytorch-geometric.readthedocs.io/en/latest/generated/torch_geometric.data.HeteroData.html)单独保存节点与关系类型，而当前项目只有x与无类型边对。

| 网络 | 目标关系 | 节点/属性维度 | 训练正例/验证查询 | 主指标/候选 | 原始L3与对照覆盖 |
|---|---|---|---|---|---|
| cora | 论文/引用 | 2708/1433 | 4488/263 | MRR；每正例20个负例 | 原始scalar L3，CONTRAST_JOINT/Proposed20，seeds0/1/2 |
| citeseer | 论文/引用 | 3327/3703 | 3870/227 | MRR；每正例20个负例 | 原始scalar L3，CONTRAST_JOINT/Proposed20，seeds0/1/2 |
| pubmed | 生物医学论文/引用 | 19717/500 | 37676/2216 | MRR；每正例20个负例 | 原始scalar L3，CONTRAST_JOINT/Proposed20，seeds0/1/2 |
| collab | 作者/合作 | 235868/128 | 1179052/60084 | Hits@50；共享100000负例池 | 原始scalar L3，CONTRAST_JOINT/Proposed20，seeds0/1/2 |
| chameleon | 网页/超链接（在实验中无向化） | 2277/2325 | 26666/1568 | MRR；每正例20个负例 | 57号M0：去独立L3头的宿主100，seeds0/1/2；非原始L3 |
| amazon_photo | 商品/共购 | 7650/745 | 101219/5954 | MRR；每正例20个负例 | 57号M0：去独立L3头的宿主100，seeds0/1/2；非原始L3 |

**版本与协议边界。** 本次原始L3主分层使用四个历史网络均有的固定20轮版本、三个相同编号种子；选择理由是同版本可复用，不按结果挑epoch。57号两个新网络只有去独立L3头的宿主M0及新头控制，不能替代原始L3。四网20轮与两网100轮的分层明确分栏，不合并均值，不视作六图同一模型结果。更近的100轮已有结果作为背景证据；没有按网络选出最佳模型拼接。

三引文网络使用原FINAL候选（1正:20负），并非configs里旧HeaRT500负例评价。collab使用官方时间划分、共享100000负例，主指标Hits@50，global-pool MRR仅辅助；未来年份合作可与既往训练同一作者对重现，所以不能机械地把“训练出现过的pair”视为非法标签。历史collab实现保留训练发生次数，message graph无权并去重；年份/权重未作为当前模型特征。官方任务定义见[OGB](https://ogb.stanford.edu/docs/linkprop/#ogbl-collab)。

Chameleon/Photo为新批准的LP划分，不是其原节点分类mask。Chameleon训练边类别同配率0.230256、Photo为0.826515，来自已保存训练元数据；类别不是节点类型。57号训练每种子一个固定1:1负例池重复100轮；原三引文网络沿用随epoch变化的既有负例schedule。57号负例在原始数据准备时过滤已知原图边；本次仅复用固定train/validation候选，没有重新接触隐藏边。

所有网络超边均由训练图raw_star推导，R的大小对/乘法token及支撑不是独立采集的群体关系。保留相同描述符的多重性不代表每份token是独立证据。目标候选遮蔽、train-only归一化和原NCNC minibatch规则以已有源码为准，本次未执行模型推理或重建图。

**外部强基线。** NCNC与BUDDY的已保存固定100轮validation记录覆盖三引文与collab，逐种子见EXTERNAL_BASELINES_AVAILABLE.csv；它们是官方代码的已披露适配，不是完全调优的排行榜复现，也不是本轮20轮宿主的等预算因果对照。LPFormer/ELPH在历史citation任务中存在，不能当作57号两个新网络已完成的外部基线。两个新增网络目前主要是同宿主RAW/COS/FULL_EVENT/ROLE_RANDOM内部比较，没有审查到对应独立NCNC/BUDDY结果。

57号当前去重后仍29/36成功：Chameleon18/18、Photo11/18，Photo仅seed0具备完整六臂对照。缺7组为执行失败，不能填成方法负结果。本次不补训。原始完整scalar L3在Chameleon/Photo未训练，不假造其成绩。
