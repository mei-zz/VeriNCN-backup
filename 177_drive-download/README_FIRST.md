# RACE真实异质数据准备：已取得数据，待确认新协议

已把上一轮的“缺数据”推进为可复核的输入与协议草案：两份官方训练源、版本指纹、实际schema/属性、负例与逆边诊断、V2候选数组，以及保持原scalar L3公式的输入适配代码均已保存。当前状态DATA_ACQUIRED_AND_INPUT_ADAPTER_CHECKED_PROTOCOL_APPROVAL_PENDING。

主要材料：

- NEW_DATA_PROTOCOL_FOR_APPROVAL.md：需要确认的具体协议及参照预算。
- DATA_VERSION_AND_ATTRIBUTE_PROVENANCE.md：两个官方包和属性的来源。
- NATIVE_PROTOCOL_OBSTACLES.md：实际逆边、自环、负例碰撞诊断及适用边界。
- INPUT_ADAPTER_CHECKS.md：原始公式、类型、遮蔽和负例检查。
- PROTOCOL_APPROVAL_DRAFT.json / TWO_DATASET_PREPARED_INPUTS.csv：精确配置和规模。
- PREPARATION_STATUS.json：哪些已完成、哪些尚未运行。

原始ZIP、白名单训练源、V1/V2草案NPZ和固定ID矩阵位于：
E:/Z/后续实验结果_20261018/63_RACE_HETEROGENEOUS_PROTOCOL_PREPARATION_20261025

V2是推荐草案；V1已废止保留。四网历史输入、结果和原L1/L2/L3源码保持。没有连接任何服务器，`.245`连接数0；测试成员没有打开/解压，未进行评分或用于构造候选。没有启动神经训练、RACE拟合或长时间监控。

下一步只在明确批准新增协议后，继续完整宿主的接入预检及获准的原始参照补齐。原62号RACE预检NO_GO尚未被改写为方法GO；P4/P3仍未比较。

workspace_info/execution_output仍未挂载，沿用本地Git工作区核验及实际文件list/read/diff检查。62号协议文内的固定提交文件名被占位符替换误写；实际应读62号PINNED_UPSTREAM_COMMITS.json，本目录使用的是该真实文件，数据和提交值不受文内笔误影响。
