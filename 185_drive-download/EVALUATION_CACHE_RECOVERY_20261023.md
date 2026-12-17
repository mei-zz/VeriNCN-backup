# 52号评估缓存恢复记录

2026-10-23。用户要求完成既有52/55队列，保留正负结果，暂不开冻结残差分支。

## 现象和原因

PubMed AUG_PERM seed0已经完成原100轮训练并保存epoch100权重，训练阶段约770.17秒。它随后在CPU评估输入构造中长时间停留；进程rchar约730 GB而read_bytes为0，说明大量读取来自页缓存。直接原因是将压缩NpzFile交给逐候选置乱循环，循环中的每次成员索引都会重新解压数组。

此前的确定性置乱复用缓存解决了同一视图跨epoch的重复构造，但验证视图仍需第一次构造，因此尚未消除这个解压瓶颈。

## 修正与恢复

验证缓存现在与训练缓存一样，先将NPZ各成员一次载入数组字典，再传给原有Store、置乱和标准化。没有改变图、事件、随机种子、g/Head、normalizer、训练步数、负例schedule或评价定义。

先验证既有epoch100文件完整和100条训练历史，再停止本任务的旧控制器及CPU评估进程。使用原epoch100权重续评估，没有任何额外optimizer update。原clean评分重新计算的最大误差为0；保留原clean评分及阈值参考。权重文件SHA256在恢复前后相同。

此fit已完成全部10视图，计入原30个fit之一，没有被重训或重复计数。已重新接回原队列，当前控制器PID3843964；新Cora CLEAN_CAP seed1已完成，PubMed CLEAN_CAP seed1实际推进到第4轮。状态变化后以最新snapshot为准。

## 可追溯性与成本

远端VALID_CACHE_RECOVERY_20261023保存修改前源码、原SOURCE_FREEZE、状态、日志、训练历史、clean评分及RECOVERY_RECORD。SOURCE_FREEZE保留前后版本信息。

恢复的result.json中evaluation_recovery明确记录optimizer_updates_repeated=0、clean_score_replay_max_error=0、此前废弃评估墙钟约5869.44秒。累计seconds包含这段基础设施耗时；不得把它隐去或当作方法本身的独占推理基准。恢复阶段记录的GPU峰值只涵盖续评估，旧训练峰值没有记录，因此另有peak_gpu_scope标记，不能冒充完整fit峰值。

阶段性备份已取回10个完成fit的280份文件（压缩85,097,205字节），含评分、权重、源码和恢复记录。此后新完成的fit先保留远端，最终批次统一取回；未清理任何结果。

52仍未完成30/30。不能把单seed结果当成完整机制判断。55仍按原队列执行，本次未改其训练设置。
