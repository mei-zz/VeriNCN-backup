# RACE-L3 COMPLEMENTARITY AUDIT — PRECHECK_ONLY

**当前结论：NO_GO（启动条件未通过）；RACE性能结论尚未建立。** 这不等于P4已经实测输给P3。两个真实异质网络未具备冻结协议/原始L3参照，因此没有启动P1–P4拟合或神经训练。

已完成本地DCDLP-main核验、三个允许服务器只读清单、原始L3代码及历史负结果审查、四网12份原评分复算、查询级配对区间、CN0分层错误互补、度数/属性/路径proxy固定置乱筛查、PPR遮蔽与代数检查，以及可取得全文的公式级文献对照。`.245`连接数为0；test数据读取及评分均为0；历史文件保留。

两个有实质意义的发现：

- 无向图双向PPR给定度数后精确冗余；“双向”本身不产生新信息。线性解释函数+线性残差头与同输入直接融合假设类等价，需控制正则化和解释器成本。
- collab CN0组用cos替换原分数有三个种子正向Hits@50差，但全图大幅下降，三个引文网络CN0也没有同类正向。cos已属于原L3输入，这只能保留为探索性排序异质性，不能建立跨六网独立机制。

请求的交付：

1. SIX_DATASET_PROTOCOL_AUDIT.md/.csv
2. RESIDUAL_FEATURE_DIAGNOSTICS.md
3. PAIRWISE_RANK_RESCUE_ANALYSIS.md
4. FAIR_CONTROL_COMPARISON.md
5. NOVELTY_COLLISION_REPORT.md
6. GO_NO_GO.json
7. NEXT_EXPECTED_STEP.md

补充：CURRENT_L3_AND_HISTORY_REVIEW.md、完整逐seed及错误/区间CSV、逐查询排名NPZ、源代码版本、远程失败及成功清单、运行成本与执行矩阵。表格中的NOT_RUN保持缺失状态，不填0或虚构指标。

workspace_info/execution_output未挂载，沿用用户已批准的本地Git+SSH方式。服务器是部署副本，关键源码与唯一指定本地Git工作区一致；通过Git状态、报告diff及文件list/read审查交付。
