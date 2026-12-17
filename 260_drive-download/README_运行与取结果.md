# 学习语义背景校准：短轮模型验证

任务L3_LEARNED_CONTEXT_20261020。服务器10.16.126.245，mei_env。用户授权多agent复盘、改变实验方向、先小预算验证。

先读：多Agent复盘与独立创新审计.md → PROTOCOL.md → SOURCE_FREEZE.json → WORKSPACE_VERIFICATION.json → STABILITY_SNAPSHOT.json。

原L3及L1/L2定义保持；新增共享phi(d→16→8)在邻域聚合前学习非线性语义，候选边精确减除，使用归一化邻域和。主分支输出方向背景扣除均值及不平衡量，零初始化33参数头。

36条新轨迹：CONTRAST/RAW/FOUR/SHUFFLE × Cora/PubMed/CiteSeer × seeds0/1/2，先固定20轮。复用旧29中原版和33参数容量参考各9条，不把它们与新编码器说成同容量。

主候选固定20MRR相对原版及同编码器FOUR正均值、>=2/3胜，且对RAW和有效SHUFFLE均值正向，才对该dataset全部4臂续同轨迹到50轮。无自动100/200，不新划分，不test，不绘图或改论文。次级指标局部收益仍保留。

服务器目录：/home/ubuntu/DCDLP-main/L3_LEARNED_CONTEXT_20261020。

- STATUS.json：实时状态，完成须screen36/36以及协议要求的全部50续训。
- screen/：固定20轮训练、分数、10/20完整Adam/RNG检查点。
- extended/：条件通过后同一轨迹20→50；不是新独立重复。
- reports/SCREEN_DECISION.json：自动门槛及dataset。
- reports/SCREEN_PAIRED.json、EXTENDED_PAIRED.json：全部六指标逐seed差异。
- encoder_epoch*.json：编码方差及背景打乱实际变化率。

取结果助手：E:/Z/learned_context_server.py status / fetch；简洁快照 E:/Z/learned_context_snapshot.py。本机旧Python用UTF-8读脚本并compile执行，避免中文默认编码问题。SSH认证沿用既有程序，不能输出凭据。

独立审计判定本候选“可做最小验证、创新性有限待证”，不是确认首创。若FOUR/RAW/SHUFFLE匹配，不因加了模型就认定新背景机制成立。保留原L3及全部正负证据，不继续自动扫层数/学习率。

前任务ROLE200被用户新方向停止，35/45完成；33目录USER_DIRECTION_STOP.json权威。已完成metadata/scores与部分进度本地归档，服务器权重未删除，不恢复旧队列。旧29同样保持USER_STOPPED。
