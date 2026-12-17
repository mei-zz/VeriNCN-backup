# 资源故障修复及阶段结论

2026-10-21。100轮矩阵此前不是全部完成：51/216后，6个PubMed和4个小图任务混合时CUDA OOM，队列主控停止。先前稳定启动不代表后来无故障；并发上限设置过于激进。

修复仅调度：最多5并发，剩余显存>3500MiB才启动，跳过51个已完成100轮结果，只补剩余165。失败日志、旧controller/sourcefreeze和未完成目录均保留，未重写完成结果。模型、采样、学习率、种子、100轮预算和候选名单不变。已确认修复后的实际轮数推进、GPU利用率及显存情况，见OOM_RECOVERY_STABILITY.json。该文件覆盖旧“最多10并发”的当前运行说明。

完整20轮结果给SIGNED_COORD最强局部证据：Cora对原版MRR+.017231、CAP+.004365、COMMON_FOUR+.018213、SHUF+.022500，均3/3。保存分数重算9个候选/对照记录一致。但100轮目前seed0没有延续对CAP优势，仍需其余种子，不可称100轮已确认升级。

NEIGHBOR_DOMINANCE与DIRECTION_ENERGY_RANK的CiteSeer100 seed0分别对CAP+.006131/+.001646，都是单种子且匹配对照未齐，仅优先观察线索。不改已冻结全部216矩阵，不按当前排名删候选。全100完成前不做最终创新点选择。

见interim_analysis/阶段候选判断与补跑说明.md、CURRENT_EVIDENCE.json、ALL_CANDIDATES20_AND_PARTIAL100.csv、PAIRED20_AND_PARTIAL100.csv。旧100 C2C_HANDOFF是启动历史，新OOM修复记录和当前STATUS为权威。未访问test、未改论文、无图表、无新增算法。
