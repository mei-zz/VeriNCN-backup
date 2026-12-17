# 冻结分支干预：零训练机制诊断

任务L3_FROZEN_BRANCH_INTERVENTION_20261020，服务器10.16.126.245/mei_env。

读取实验30中WITNESS和FOUR_LME的100轮checkpoint。2数据集×2模型×3seed=12次加载，每次FULL/BRANCH_OFF/TRAIN_MEAN/CONDITIONAL_SHUFFLE四情形，共48组validation分数。

定义与解释边界见PROTOCOL.md和多Agent决策与执行说明.md。没有新增训练，没有使用test，旧29继续保持停止。所有检查点和旧分数不改。

服务器：/home/ubuntu/DCDLP-main/L3_FROZEN_BRANCH_INTERVENTION_20261020。
本地源码：E:/我的资料库/Documents/Downloads/DCDLP-main/L3_FROZEN_BRANCH_INTERVENTION_20261020。

取状态/结果：E:/Z/branch_intervention_server.py status/fetch；本地旧Python可用UTF-8读取compile入口。STATUS COMPLETE、completed=12才算结束。

输出results/保存每个检查点4组分数、冻结host/branchlogits、无标签桶donor、逐queryRR、低度组、六指标、正负CE分解、完整分数回放误差、状态哈希和与NO_SOC的差值分解。reports/自动写逐seed CSV和配对汇总。

BRANCH_OFF的host是由含分支训练得到的，和历史重新训练NO_SOC不同；不要将干预影响直接解释为重新训练必要性。TRAIN_MEAN的排序和off相同是数学结构，不是“阴性实验”。分支打乱需结合实际change rate解释。

这是短验证任务，无需长期前台监控；完成后只分析，不自动新训。


## 2026-10-20 已完成

12/12检查点、48组分数已完成并取回；完全复现旧完整分数，零训练。阅读完整结果与贡献收敛分析.md和C2C_CLOSEOUT.md。PubMed迁移只是下一步建议，本轮没有启动。
