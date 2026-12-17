# 四服务器并行验证：执行入口

2026-10-23，Asia/Shanghai。用户明确授权四方向同时执行；方向4随后明确选择冻结COALITION/J，补CiteSeer和ogbl-collab。

|服务器|任务目录|新拟合数|固定预算|
|---|---|---:|---|
|10.16.15.66|53_L3_FROZEN_HOST_DIAG_20261023|18|同一个既有M0-100 checkpoint起步，三个臂各新增100轮|
|10.16.126.245|52_L3_MISSING_ADAPT_TRAIN_20261022|30|五臂×Cora/PubMed×三个seed，各100轮|
|10.16.37.78|54_L3_GEOM_RESIDUAL_20261023|24|四臂×Cora/PubMed×三个seed，各100轮|
|10.16.126.250|55_L3_COALITION_COVERAGE_20261023|18|J/ROLE_RANDOM/FULL_EVENT×CiteSeer/collab×三个seed，各100轮|

合计90次新拟合。诊断性smoke、初始化纠正前的废弃尝试另记，不混入正式拟合。所有任务沿用原train/validation与既有负例协议，test关闭，没有新划分、图表或论文修改。

## 读取真实状态

`LATEST_FOUR_SERVER_STATUS.json` 是最近一次快照；不是实时监控。每个阶段目录的 `LATEST_SERVER_SNAPSHOT.json` 与取回的STATUS/PREFLIGHT/源码/PROTOCOL提供细节。准备、预检、正式训练与完成明确区分。

本地更新命令：`python E:/Z/fourway_collect_status.py`。这是手动状态收集工具，不是持续监控或定时任务。所有控制器均在远端独立后台执行。

## 冻结的方法与判定

1. 方向1：FROZEN_RAW、FROZEN_RESP、JOINT_RESP从相同M0 checkpoint和新头初始化出发。冻结臂固定宿主参数及BN/dropout状态，按原目标边遮蔽规则重新计算训练分数。新增100轮使用原100轮负例schedule作为第二阶段，不能描述为新的101–200轮采样。主MRR，关键FROZEN_RESP−FROZEN_RAW；记录共享预训练与新增成本。这是工程诊断。
2. 方向2：CLEAN_CAP、AUG_CAP、AUG_GEOM、AUG_RESP、AUG_PERM。外层观测图与所有图依赖输入同步重建；保留监督正例，不能将删去的正边转成负例。主0–30%缺边范围平均绝对AP，关键30%低FPR召回。相对活跃几何及置乱对照的1pp是目标，不承诺达到。
3. 方向3：固定六列RAW几何输入，训练内五折canonical候选分组的加权线性ridge（alpha=.001）预测dq/db。训练用OOF残差，validation用全训练参考拟合的g。继承45号的冻结训练频数，不声称重新统计100轮实际出现频数。只剥离该固定线性预测器能解释的部分，不证明完整统计独立。实际方差、覆盖及置乱变化率先检查。为避免软件栈混淆，四臂全部在同一P100环境重训；旧RESP/RAW保留参考。
4. 方向4：固定46号J的公式和1201参数头；补已有版本缺口。新三臂同栈训练。CiteSeer主MRR、collab主Hits50，分协议报告；历史RESP/RAW/M0及外部NCNC/BUDDY作有软件差异说明的参考。

## 机器与环境

1/2号V100使用Python3.11/PyTorch2.8+cu128。3号P100使用Python3.12/PyTorch2.6+cu124，4号P100使用Python3.12/PyTorch2.5.1+cu124。主机2.8构建不含sm60，不能直接搬给P100。

3/4号已创建可conda激活的mei_env，复用各自base的兼容包和运行库；额外依赖安装在新环境目录，未替换base的Torch。四机实际CUDA张量与SparseTensor/scatter GPU算子检查通过。环境不是完全自包含的打包副本，后续迁移时需保留base依赖或重新打包验证。

四机项目均在各自用户home的DCDLP-main；用户目录分别为zhoulihui、ubuntu、ubuntu、ubuntu2。通过NHMC_RUNTIME_ROOT指定本机相同源码的运行路径。主机共享内存中的L2与collab宿主缓存已按原内容迁移；CiteSeer被清理的特征从本地原件恢复，缺失上下文及schedule按原冻结算法重建，核对所有100轮负例哈希。

第三台原有smart_tree作业保留，未终止。不同GPU/软件栈间墙钟不直接当方法加速比；关键新臂比较均在同机形成。

## 实施纠正及历史保留

52的初版13维输入层未复制原六列权重。已在接受结果前修正为复制六列、七新列权重置零；早期尝试完整保存在远端 `SUPERSEDED_INIT_ATTEMPT_20261023`，不计入正式结果。修正后重新通过clean一步replay，并重跑受影响的正式拟合。

首次跨机预检发现的缺失运行路径/共享内存缓存/CiteSeer文件，属于部署恢复，失败日志保存在各新任务attempts中。没有通过降低方法门槛、改变原数据或挑选结果解决问题。

接下来仅需在用户要求时取回已完成结果，按冻结终点和全部种子分析。不得因早期分数自动改结构、超参、缺边率、数据集或主指标，也不自动开启test。
