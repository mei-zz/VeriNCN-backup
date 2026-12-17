# NEXT_EXPECTED_STEP

本次NO_GO：当前不推荐A/B/C/D任何一个机制进入“六图同质/异质统一创新”正式训练。交付的是证据审查，不是新实验。所有训练和模型推理计数为0，test关闭。

用户新增的未来要求已固定：**下一轮创新点实验必须加入真正异质关系数据集并产出训练/验证指标。** 无需再次询问是否要加入；当前不能提前虚构结果。原六网保留，新增typed组不静默替换原六网。

下一轮先定一个真实typed数据版本和目标关系，不把类别标签当节点类型。可优先审查LastFM或HGB的LP数据组，具体版本/schema/属性仍需在新实验方案中锁定，不混同HGB-PubMed与当前Planetoid PubMed。以下是已核实的适配障碍，不是已通过预检的数据协议：

- [PyG LastFM文档](https://pytorch-geometric.readthedocs.io/en/2.3.1/generated/torch_geometric.datasets.LastFM.html)说明其包含user/artist/tag三类实体、可用于LP，但没有节点属性。若填相同常量x，原始r=−(x_u−x_v)·(mu_u−mu_v)/2恒为0，L3会退化；须选择有适用属性的数据版本，或为全部对照共享一套train-only表征，并披露这项适配及参数，不能只给新方法额外信息。
- [HGB LP源码](https://github.com/THUDM/HGB/blob/master/LP/benchmark/scripts/data_loader.py)的默认构造函数会读取link.dat.test并从测试关系决定test_types；不能在test关闭阶段直接调用。未来需train/validation-only读取，目标关系从预先固定schema确定，不通过隐藏测试信息推断。
- 同源码的MRR按源节点候选组找第一个正例，不等于当前单正例20负例MRR。应保留数据原生评价并单独报告，先固定关系合法负例、候选组与主指标，不把同名MRR当同协议。

协议和特征预检需包含：目标及逆关系遮蔽、派生typed路径重建、不同类型属性对齐、合法负例、预算与强baseline。R-GCN/HGT等关系模型是未来外部参照的候选，不能以当前NCNC/RAW宿主等同其完成结果。具体新机制尚未成立，不在本轮设计或补训。

现有缺口要真实保留：Photo7组失败未补；Chameleon/Photo原始独立L3参照未做；全局距离与真实typed路径没有原审计记录。这些是下一实验设计需要处理的覆盖问题，不是本轮偷偷开启训练的理由。
