# 十候选L3增强：统一短预算实验

任务L3_TEN_CANDIDATES_20261020，服务器10.16.126.245，mei_env。用户授权多agent筛选、主agent统一实现、程序完成全部候选后一起分析。严重重合方案已撤除，见CANDIDATE_AUDIT.md，不把10项假设预称10项论文创新。

## 阅读顺序

CANDIDATE_AUDIT.md → PROTOCOL.md → SOURCE_FREEZE.json → WORKSPACE_VERIFICATION.json → STABILITY_SNAPSHOT.json。

## 实验矩阵

三数据集Cora/PubMed/CiteSeer，种子0/1/2，固定20轮。每项原L3完整宿主保留，只添加零输出残差。

- 10候选×9配对cohort=90条。
- 每候选有一个同参数的对应关系打乱，共90条。
- COMMON_FOUR、METRIC_GENERIC、COV_GENERIC、BRIDGE_GENERIC四类通用控制，共36条。
- 合计216条新20轮训练；旧29的原版及CAPACITY共18条参考复用。

除可学习残差度量及其两控制新增41参数外，其余分支均33参数。不同头层形状按协议说明，不把相同声明参数数误当相同函数类。各候选预处理成本单独记录。

5/10/20轮分数与指标均保存，固定20为主。只保存最终20轮model-only检查点，不承诺Adam续训；若以后批准完整长预算，需按冻结配方从初始状态训练。程序不自动50/100/200，不中途按分数调参，不test、不新划分、不绘图、不改论文。

## 执行和取结果

远端 `/home/ubuntu/DCDLP-main/L3_TEN_CANDIDATES_20261020`。

- STATUS.json实时队列状态；COMPLETE且216/216才是全矩阵结束。
- cache/<dataset>/READY.json为变异、覆盖、打乱强度及预处理耗时。
- reports/TOY_SANITY.json、PREFLIGHT_COMPLETE.json为正确性和真实梯度检查。
- results/<dataset>/<arm>/seed<seed>/保留分数、探针、损失、hash和最终权重。
- reports/ALL_PER_SEED.csv、ALL_MEAN_SD.csv、PAIRED_CONTRASTS.csv：全候选全对照六指标。
- reports/CLASS_CE.csv区分正负类，防止负类主导CE的误读。
- reports/UNIFIED_CANDIDATE_REVIEW.json、FINAL_REPORT.md：全部完成后自动统一分析；探索flag不是机制和新颖性证明。

本地工具 E:/Z/ten_candidates_server.py status / fetch；E:/Z/ten_snapshot.py简洁快照。旧Python遇中文编码，按UTF-8读取再compile执行。认证静默使用既有SSH程序，不打印凭据。

## 分析的必要边界

保留有范围的dataset/指标收益，不要求全面胜或显著性。比较必须配对相同seed/预算。尽管做了candidate-shuffle，跨分支假设仍需度保持重连、ego组织仍需属性在同ego内置换、LOO仍需度/一致性对照；程序不会把初筛胜出直接命名机制成立。十候选选择本身引入选择偏差，报告全部候选，不把它包装成新盲测。

## 存储和训练前修正

本地34的108检查点逐文件hash核验后移除服务器重复副本，释放907,779,780字节；另28的48个NCNC检查点完整本地校验后移除服务器重复副本，释放315,995,344字节。数据集、当前依赖和所有结果指标保留。清单分别见VERIFIED_LOCAL_34_CHECKPOINT_BACKUP.json、STORAGE_RELEASE.json、NCNC_LOCAL_BACKUP_MANIFEST.json、NCNC_STORAGE_RELEASE.json。原28/34完整权重在本地原目录可恢复。

训练前两次数值修复均保留源码/日志/旧缓存：rank并列1e-12；近正交协方差用Frobenius尺度消除近0分母的不稳定，并加强generic为同信息33参数4输入头。没有使用神经实验结果来选择修正；少量预检smoke不是正式训练结果，正式216轨迹尚未产生时修正。服务器infrastructure_revisions保存证据。
