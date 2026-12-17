# RESP_SET collab：2026-10-22 清理、修正与续跑交接

STATUS: RUNNING_STABLE
TASK: L3_RESP_SET_COLLAB100_20261021
WORKSPACE: DCDLP-main
SERVER: 10.16.126.245
ENV: mei_env

## 当前执行状态

原计划9次：M0/RESP_SET/RAW_SET × seed0–2 × 固定100轮，官方ogbl-collab validation。已有M0 seed0和RESP_SET seed0完成100轮，其权重保留复用。缺失7次已恢复：当前RAW_SET seed0到第2轮、M0 seed1到第1轮，另5次排队。GPU利用率96%，占用9990MiB、空余6155MiB；无OOM。后台控制器PID3165401，工作进程3165403、3165531。此记录是启动时快照，后续进度以STATUS.json/RESUME_STATUS.json为准。

使用resume_controller_20261022.py；不要重启原controller.py。新控制器跳过已完成结果，最多2个worker，按实测空闲显存放行；若OOM则保留失败目录，待现有任务完成后退回单worker，从同种子初始化重试一次，不改模型/批大小/学习率。全部9次完成后自动输出逐种子、均值标准差和配对CSV。

## 已修正的问题与数据使用边界

旧forward将(B,1)宿主分数与(B,)残差广播成(B,B)，造成错误评估和约1.6GB膨胀评分；训练multidomainforward形状正确，两份100轮权重有效。原RESP_SET seed0 result.json中的validation数字已作废。正确数据在analysis_20261022/corrected_validation_v1/RESP_SET/seed0/。恢复矩阵对角线后，使用不变100轮权重完整重算60084正例/100000负例核对，Hits指标完全一致；数值差仅为浮点归约误差。新源代码已修复reshape并断言每候选一个分数，17候选真实权重推理输出(17,1)，与已恢复分数最大差3.81e-6。见EVALUATION_INVALIDATION_NOTICE.md和REPLAY_AUDIT.json。

新控制器汇总时优先读取修正后的RESP_SET seed0；不要从原始旧JSON直接取其指标。20/50轮修正数据同样已保存；固定100轮仍是主终点。原两次总耗时包含错误广播评估开销，不能用于正常端到端成本结论。

## 空间释放

共移除7477个文件、17451665227字节（16.25GiB）：7025个文件先核对已有/新增本地副本及SHA256，452个属于可重建旧缓存。磁盘空余从约1.25GiB升至17.52GiB。源代码、原始数据集、mei_env、PAPER_OGBL_COLLAB全套当前依赖、当前有效权重及共享内存事件库保留。

本地备份：E:/Z/服务器腾空间备份_20261022_RESP43/
VERIFIED_BACKUP_MANIFEST.json逐文件指明本地路径或缓存清理依据。已存在的本地归档被复用；应保留清单指向的其他既有归档。错误大评分已本地备份，服务器副本删除。未清理其他项目/环境。

## 已完成部分的初步科学结果

只有一个配对种子，不能写成三种子结论：RESP_SET100 Hits@50=0.637391，M0=0.637857；AUC/AP相对M0 +0.002196/+0.001283；但Hits@10和global-pool MRR下降。相对同seed NCNC/BUDDY100 Hits@50 +0.009237/+0.022219。保留正向指标与不利比较，等待RAW_SET和另外两种子，未宣布机制成立。

完整已完成部分的CSV和分析：analysis_20261022/INTERIM_RESULT_ANALYSIS.md、CORRECTED_SEED0.csv、SEED0_CONTRASTS.csv、BUDGET_TRAJECTORY.csv。

## 下一次取结果

远端任务：/home/ubuntu/DCDLP-main/L3_RESP_SET_COLLAB100_20261021
先看STATUS.json和RESUME_STATUS.json、各results/*/seed*/progress.json、logs/resume_*attempt*.log。结束后应为9/9，reports/ALL_RESULTS_CORRECTED.json、MEAN_SD.csv、PAIRED_CONTRASTS.csv由新控制器生成。优先取这些、全部正确评分、权重和日志；不用下载3.76GB共享内存事件库。

TEST_OPENED: NO
NEW_SPLIT: NO
I1_I2_MODIFIED: NO
FIGURES_OR_MANUSCRIPT_UPDATED: NO
NEXT_EXPECTED_STEP: WAIT_FOR_COMPLETION_THEN_COLLECT_AND_ANALYZE_ALL_9
