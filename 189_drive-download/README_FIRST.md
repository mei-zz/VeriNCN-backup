# L3新方向：结构不完整时的可靠语义证据

**已完成：36/36模型种子作业、360/360视图评估，967份结果文件已校验本地备份。先读FINAL_REPORT.md与C2C_CLOSEOUT.md。** 对同容量COS的预定主/次终点均未达+1个百分点；PubMed PR90召回有+1.59个百分点的辅助探索线索（2/3种子，绝对值仍低于NCNC/M0）。本轮仅冻结推理，未训练新模型，test关闭。下面启动描述保留为历史。

用户2026-10-22授权转向并开始实验；本轮已启动服务器第一阶段验证。三agent分别负责runtime公平重建、方法/重合审查、可靠性指标实现，主agent实现并部署重建/推理/调度。

## 当前执行的具体内容

**冻结checkpoint缺边诊断，不是新模型训练。** 六种版本NCNC、M0、RESP_SET、COALITION、MEMBER_K、REMAINDER_COS；Cora/PubMed；模型seed0–2；均固定原100轮最终checkpoint。缺边率0/10/20/30%，非零各3扰动种子，同一批候选/标签。20张图视图共享重建，36模型种子作业×10视图=360组评估。

目标按**至少+0.01绝对量纲（1个百分点）**记录。主要比较0–30%缺边平均AP；次比较30%缺边ROC Recall@FPR1%，均对同容量普通余群COS参照并同时报告M0/NCNC。其它指标完整保留，不在结果后任择正数凑目标。不保证达到；若只secondary达到就按secondary报告。

同时记录P@K、Recall@Precision90探索包络、固定干净阈值FPR/Recall、Brier/ECE15、排名翻转、最差档AP、固定低度节点群和已有MRR/Hits/AUC/CE。阈值和曲线口径区分，所有校准数据只代表1:20采样分布。

## 公平实现已完成

每张缺边图重建GCN/NCNC邻接、R rank token、投影GRAPH、PBD/P3/P4、23维语义结构gate、L3事件及J/K/余群cosine；从原训练图冻结ECDF及所有normalizer，未按缺边图重新拟合。每view重新前向GCN，不用干净embedding或局部cache。

2dataset×6version共12组门禁全部通过：原checkpoint评分、重建零缺边评分、30%缺边有限正确解码。零缺边logit最大差<1e−6，feature token/GRAPH/PBD/events等精确匹配，gate struct只有float32舍入差。推理前后statehash一致，无训练梯度。

这里是训练后观察图缺失的压力测试，不是从头在未知缺图训练，不是自然OOD泛化，也不是噪声标签实验。

## 服务器与状态

- 10.16.126.245，mei_env，工作区/home/ubuntu/DCDLP-main。
- 任务目录/home/ubuntu/DCDLP-main/L3_INCOMPLETE_STRUCTURE_20261022。
- 当前恢复后controller PID3665874；以STATUS.json为实时状态源。
- 启动检查时曾缺失NCNC历史参考评分（已在空间清理中本地备份）。已恢复并SHA256核对6checkpoint+6score，见REFERENCE_RESTORATION.json；旧错误记录PREFLIGHT_MISSING_REFERENCE_RECOVERED.json保留。不是方法/权重或协议变更。当前无活动ERROR，正式评估无失败/OOM。
- 最新稳定检查时20视图全部就绪，16/36模型种子作业已COMPLETE，三个GPU进程评分继续。

按用户此前偏好，确认稳定后结束前台监控。结果完成后读取SUMMARY.json及三份CSV，并取回全部scores/metadata，不将进度当科学结果。

## 文件

- source/PROTOCOL.md：冻结协议、目标、metrics、全重建、view定义及停止边界。
- DESIGN_AND_NOVELTY_REVIEW.md：下一训练假设与CORE/RGIB/PREM-SEAL重合边界。
- RUNTIME_REBUILD_NOTES.md：纯GCN无跨view缓存及各cache精确重建依据。
- SOURCE_FREEZE.json：本地/服务器源码一致、Git工作区身份。
- PRECHECK.json及checks/：12组正确性门禁。
- views/{dataset}/{view}/READY.json：graph hash、候选hash、重建/孤立点元数据。
- results/{dataset}/{version}/seed{0,1,2}/{view}.json与scores.npz：全指标、固定节点群、原评分。
- 自动完成后生成ALL_VIEW_METRICS.csv、ROBUSTNESS_PER_MODEL_SEED.csv、PAIRED_ROBUSTNESS_CONTRASTS.csv、SUMMARY.json。

当前只做第一阶段。完整诊断若显示可用缺口，下一训练才冻结一个角色条件多上下文响应分布编码，并比同预算普通增强/普通几何与响应对应打乱；本轮没有偷偷启动未冻结的新算法或10方向搜索。

test关闭，不新划分，不改I1/I2或历史结果，不改论文不绘图。
