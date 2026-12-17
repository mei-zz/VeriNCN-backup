# SIX_DATASET_PROTOCOL_AUDIT

状态：四个历史网络原始 L3 可复算；两个真实异质网络尚不具备可执行协议。六网完整预检未通过。

## 复用范围

- Cora、CiteSeer、Planetoid PubMed：CONTRAST_JOINT20，seeds0/1/2，沿用现有 FINAL train/validation、每正查询20负例、平均并列排名，主指标 MRR。
- ogbl-collab：Proposed20，同三种子，官方时间切分，60084个验证正例及共享100000负例。主指标仍为 Hits@50；全局负例池 MRR 是辅助值。不同协议不平均。
- 选择20轮是因为这四网均有同版本完整原始评分，不以缺失的100轮分数或去头M0混补。100轮宿主及外部基线历史结果不删除、不混入本次固定20轮均值。
- Chameleon 与 Amazon Photo 不填入两个真实异质位置；其历史M0移除了独立L3头，且均无显式类型关系。

具体路径、逐种子复算、候选对齐见 SCORE_ALIGNMENT_AND_REPLAY.csv；数据规模和输入规范见 SIX_DATASET_PROTOCOL_AUDIT.csv。

## 两个真实异质协议审查对象

选定 HGB LP 的 HGBl-LastFM 和 HGBl-PubMed，锁定上游源码提交，见 PINNED_UPSTREAM_ca6fd5bb0c1ca32e63b132c8bfe8f11a4a6629feS.json。LastFM目标为(user, relation0, artist)，逆关系artist→user；PubMed目标为(type1, relation2, type1)，语义为disease–disease，另加显式逆关系。后者不是当前19717节点的Planetoid PubMed。

这些是固定的审查对象，**并非已经取得不可变数据版本、完成划分并通过预检的数据集**。本地EXTRA_DATASETS和三个允许服务器的指定DCDLP-main路径扫描未发现对应数据/已冻结划分或完整原始L3评分，范围详见服务器清单，不能据此声称已遍历所有外部磁盘。

已核实障碍：

1. 原生HGB构造器先读link.dat.test，再由它推断目标类型；本次未调用该构造器或任何test读取函数。不能为方便直接运行官方默认loader。
2. 官方get_train_valid_pos在运行时生成validation；没有本项目已有冻结清单。不得将其静默改为新的85/5/10，或把不同loader的随机划分混作原协议。
3. 原生get_train_neg/get_valid_neg仅限定目标节点类型，未排除已知正边。类型合法不等于真负例合法；本任务同时要求不改负采样及合法负例，当前尚无法宣告两者均满足。不得通过查询test标签过滤负例。
4. 原生evaluate按head分组，取该head组中第一个正例排名的倒数，不等于引文网络每正例配20负例的MRR。异质bootstrap单元须按(source,relation)整组重抽，保留组内全部候选及全部种子。
5. LastFM无原生属性。统一常量x使原始L3的cos恒定、r=0，不能算有效的原始L3属性参照。独热ID或训练所得嵌入是额外适配，不能默认为原属性，也不能只给P4。PubMed有原属性的上游声明，但各类型维度及语义尚未通过实际数据核验。
6. 当前GraphDataset只保存无向节点对，canonical_edges会排序端点，不保存r或节点类型，不能原样承担(u,r,v)评分。不存在已验证的原始L3 typed适配与checkpoint。PRECHECK_ONLY不允许以新宿主深度训练填补这一缺口。

源码证据：本目录 HGB_data_loader.py 第19–37、39–67、224–251、293–318行；OpenHGNN_LinkPredictionDataset.py 第336–366行提供独立于隐藏标签的显式schema。读取的是公开实现，不是历史或新增test数据。

## 遮蔽与输入权限

任何未来可执行清单都须从可见训练图生成上下文：移除目标(u,r,v)、其显式逆(v,r_inv,u)、重复记录及依赖它派生的超边/路径，再生成所有P0–P4共用的度数、普通结构、PPR、属性上下文。三元组方向不能由无向端点排序吞掉。异质图不强求同r端点交换对称，仅检查声明逆关系的对应一致性。

collab是时间预测：过去同一作者对的训练事件本身不等于泄漏。应重放既有宿主的候选遮蔽规则，不利用未来事件、权重或test边；不能未经说明转成静态pair-disjoint任务。

源文件固定链接：

- [HGB loader](https://github.com/THUDM/HGB/blob/ca6fd5bb0c1ca32e63b132c8bfe8f11a4a6629fe/LP/benchmark/scripts/data_loader.py)
- [OpenHGNN显式schema](https://github.com/BUPT-GAMMA/OpenHGNN/blob/efc3923ce85e0574cd7727cf3c3763588fe9bec8/openhgnn/dataset/LinkPredictionDataset.py)
