# 公平性、完成度与失败记录

75单元＝42新拟合＋33历史复用，6个回传副本经哈希去重。48份新结果副本全部评分文件哈希核验；旧PubMed的FULL/COUNT/NCNC评分从已有本地17/20/01归档补齐，与复用元数据的validation严格一致，未重训。所有75份评分重新计算主/辅助指标，最大误差4.44e-16。

三台最终GPU空闲；主/助手/恢复/回传队列已结束。.66最初CiteSeer blocked项已恢复完成，不能据旧主状态否定实际75单元，也不能忽略真实结果缺口。本次实际缺失0、未解决正式训练错误0，启动输入路径/缓存/smoke小池错误全部保留。没有读取test数组，没有启动新训练。

PAIRED_INPUT_SCHEDULE_AND_INITIALIZATION_AUDIT.json列出15个dataset/seed块：所有已归档输入字段匹配，所有已归档逐轮负例trace匹配。HGB的FULL/COUNT/COS/NCNC初始backbone哈希逐seed一致。旧collab等记录缺逐轮trace字段，依据固定源码/输入版本/同一缓存协议复用，不虚构缺失字段。

COS同时替换路由与独立头的r；COUNT替换R分支但保留r；HGNN_STAR适配与主模型架构/参数数不同，不冒充同容量机制控制。保持五网络的原评价协议；HGB采用单独冻结适配协议，不与官方榜单或citation MRR直接平均。

所有来源路径、逐seed分数、配对区间、CN分层和成本已保存。执行服务workspace_info/execution_output未挂载，按既有授权使用本地Git核验及文件list/read/diff审查，不仅采用终端摘要。
