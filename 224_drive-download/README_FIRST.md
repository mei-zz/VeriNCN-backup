# MEMBER_K 条件逐邻居响应 — 实验完成

2026-10-22：24/24完成，无失败/OOM，test未开启。1297份服务器文件已校验备份。先读FINAL_REPORT.md与C2C_CLOSEOUT.md；以下启动说明保留为历史。结论：PubMed AUC及部分排名/子群有可保留信号，Cora普通余群COS更强，尚不支持稳定替代旧J；本次未启动下一实验。

用户于2026-10-22授权执行47讨论方案。固定Cora/PubMed、seed0–2、100轮最终checkpoint；四新臂，共24次。没有自动扩展新变体或数据集。

## 模型

- MEMBER_K：保留前六列事件特征，proper角色组≥3用逐成员add-back背景差K替换两列J。
- MEMBER_PERM：同端点同角色内联合置乱K两通道，其他token不变。
- SAME_ROLE_SIZE：eligible位置用log1p组规模、组规模/端点遮蔽度数替代。
- REMAINDER_COS：eligible位置用余群背景与两端的普通cosine替代。

所有模型头1201参数，复用46 Head类及初始化。双成员角色保持旧J，singleton/full继续0；不把退化群算作新成员信息。每臂相同掩码和train-frequency归一化，置乱臂直接共用主臂矩；raw-zero经归一化后的常数已记录。

完整定义、矩阵和限制见source/PROTOCOL.md。最强普通几何充分统计的高维MLP未纳入本轮，不得因此声称已经排除所有几何解释。

## 运行与取回

服务器10.16.126.245，mei_env。
远端任务：`/home/ubuntu/DCDLP-main/L3_MEMBER_CONDITIONAL100_20261022`。
初始controller PID3514304；STATUS.json是实时状态源。ERROR.json仅在真实失败时产生。

结果：`{cora,pubmed}/results/{MEMBER_K,MEMBER_PERM,SAME_ROLE_SIZE,REMAINDER_COS}/seed{0,1,2}/result.json`，以及validation_epoch*.npz、subgroup、probe、训练trace和epoch100权重。SUMMARY.json只在24次完成后生成。主结果必须用固定100轮，不选最好中间轮数。

主观察AP/AUC，保存MRR/Hits/CE、低FPR指标和固定degree<4群。旧46 J/FULL_EVENT/ROLE_MEAN、45 RESP/RAW/M0及已有NCNC/BUDDY参考复用，不再训练；新结果覆盖不能继承其它未运行数据集。

## 当前基础预检

TOY_SANITY.json：独立向量计算、目标边屏蔽、端点交换、双成员K=J、singleton/full零、SIZE/COS数值和置乱双通道多重集均通过。

PERMUTATION_POWER.json：512个固定训练候选的非零辅助权重/输出测试头，Cora90.04%、PubMed93.75%输出被置乱改变。测试头和RNG均隔离丢弃，正式初始权重未变；这不是正式预测增益。

validation纯特征覆盖：proper≥3候选Cora31.88%、PubMed36.75%；置乱实际改变候选29.49%、35.41%，两份数据均无近零余背景事件。特征构造不使用validation标签。

## 执行边界

test关闭，无fresh split，不改I1/I2或历史方法结果，不画图/改论文。预处理前根盘约17GiB空余，内存充足，无需清理旧内容。测量smoke峰值后最多4进程，有显存预约和磁盘保留；首个OOM保留失败尝试、排空到单进程，按同初始化重启该fit，不改模型/训练batch/LR/采样方案。

确认真实训练稳定后停止前台监控；用户通知完成后再取回所有数据。GPU空闲不能代替24个COMPLETE结果核验。
