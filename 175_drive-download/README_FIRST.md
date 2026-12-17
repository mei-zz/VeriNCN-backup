# 65号：2×2上下文归因实验

完成状态：33/33新增拟合 + 39复用 = 72/72结果已取回并完成原评分重算，最大误差4.44e-16；三台GPU空闲。早期两项collab缺缓存已补跑成功，没有未解决正式失败。当前结论LIMITED_GO，保留固定系统与局部上下文评分收益；不支持六网普遍正协同。详见analysis/FINAL_ANALYSIS.md、DECISION.json、PRIMARY_2X2_SUMMARY.csv、FACTORIAL_EFFECTS_PAIRED_QUERY_CI.csv与FINAL_DELIVERY_VERIFICATION.json。旧启动状态保存在README_STARTUP_SNAPSHOT.md。当前无新训练、test读取、画图或论文修改。

本轮只补上下文的作用位置，不增加门控、响应网络或排序损失。四配置使用同一宿主与1781个新增参数，同一种子配对、20轮和固定epoch20验证；不按验证结果选择epoch。

| 配置 | 路由的响应位置 | 独立33参数头 |
| --- | --- | --- |
| M00 | cosine替代r | [cos,cos] |
| M10 | 原始r | [cos,cos] |
| M01 | cosine替代r | [cos,r] |
| M11 | 原始r | [cos,r] |

“无上下文”只是这两个指定位置用cosine替代r，其他候选/结构输入仍存在，不能解释为完全无上下文模型。

原始响应r=q−b，使用候选边删除后的可见训练邻域归一化均值；本轮保留已有计算和缩放，不改L1/L2/L3架构。这里只检验r进入两处的性能贡献，不声称结构因果交互或原创性已经成立。

## 范围与复用

六网：Cora、CiteSeer、Planetoid PubMed、ogbl-collab、HGB-PubMed、LastFM。前五网沿用64号协议；LastFM按用户“缺少的内容就进行补充”加入原已准备的TARGET_FACT_GROUP_V2协议。

72单元=6网络×4配置×3种子。复用39，新增33：原五网M00/M11共30、引文网络RICH_JOINT对应M01共9。RICH_JOINT与历史FULL的九个配对输入、负例、初始化和训练轨迹一致；见RICH_JOINT_REUSE_CHECK.json。缺失的旧结果直接补训，不用不匹配版本替代。

LastFM无原生属性，所有配置共享相同固定随机ID64输入（种子20261063），不能解释为原生语义泛化。其目标为r0 user→artist；66840训练正例、7427验证正例/匹配合法负例、1847个head查询组。保留其他可见训练关系、同步遮蔽目标及逆向消息边；原始宿主仍使用已声明的无向投影，不宣称新增关系敏感编码器。该协议不是HGB官方榜单协议。

## 评价与下一步

引文网络MRR、collab Hits@50、HGB-PubMed与LastFM的固定head-group MRR为各自主指标，不跨协议平均。保存AP/AUC及Hits辅助指标和原始分数。按同一查询配对重抽样，四方法共享索引，保留三列种子；不把查询数乘3当独立样本。

分别计算路由效应、评分头效应、二者交互和四个条件简单效应；报告逐种子值及查询级95%区间。区间是固定图/固定种子下的描述性不确定性，种子波动单列，不证明六个独立图复现。联合高于单项不等于交互为正。

完成后再决定聚焦路由、评分或联合设计；局部实用收益可以保留并收窄主张。阶段B候选校准和阶段C排序损失本轮均未启动，也不会自动启动。

## 运行与取数

只用.66/.78/.250，.245在SSH建立前拒绝连接。所有队列使用mei_env、独立进程和新结果目录。历史结果不覆盖；test不读、不评分；不画图、不改论文。

.250缺少的collab旧缓存已按同源字节恢复，失败smoke保留；对应两项在recovery_attempt1独立补跑。LastFM缓存只构建一次，向允许的两台服务器复制并验证哈希；磁盘不足时采用足够容量的共享内存缓存，若复制失败则将未分配种子回收到.250，不丢实验。

原队列STATUS65.json中的两个旧blocked项不能单独作为最终失败结论；须同时检查recovery_attempt1/STATUS65.json。新增LastFM须检查lastfm/COORDINATOR_STATUS.json及三台lastfm/STATUS65.json。完成判据为33个唯一新增结果加39个复用结果，而非终端日志最后一行。

本地原数据目录：E:/Z/后续实验结果_20261018/65_CONTEXT_ATTRIBUTION_20261025。

取数：python E:/Z/attribution65_fetch.py。仅当33/33新增单元齐全后，执行python E:/Z/attribution65_analyze.py；保留每个结果的原始评分、checkpoint、输入/负例哈希、失败和成本记录。

当前没有workspace_info/execution_output挂载工具。工作区由本地Git根目录核验为DCDLP-main；远程目录及源码哈希逐台核验。详见WORKSPACE_VERIFICATION.json、SOURCE_FREEZE.json及部署/运行快照。
