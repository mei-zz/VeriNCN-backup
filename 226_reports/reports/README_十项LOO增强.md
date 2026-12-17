# 十项LOO增强：讨论、实施与运行索引

## 为什么继续LOO

上一轮完整216次100轮实验中，LOO_INFLUENCE在Cora的AP均值0.796081：相对原模型+0.004237（三种子均正），相对同容量CAPACITY+0.003226（三种子均正），相对COMMON_FOUR+0.001393（2/3），相对打乱+0.005663（三种子均正）。50–100轮尾段均值的AP增量仍在。但它不是全面MRR升级：Cora MRR低于CAPACITY约0.001890，PubMed/CiteSeer也未普遍胜出。保留这一**限定数据集、限定指标的正向线索**，检验更丰富的响应结构是否改善预测或解释。

## 多agent讨论结果

loo_design_statistics提出有符号响应统计与精确几何分解；loo_design_models提出可执行的角色、来源和同端交互方案；loo_novelty_audit检索近邻工作并相互质疑。主agent统一实现并组织独立数值检查，模型设计agent再次只读审查代码。研究规划采用Research Ideation流程。

|编号|实现名|研究问题|优先检查的指标/风险|
|---|---|---|---|
|1|SIGNED_REDUNDANCY|支撑/反对语义是否集中在少数邻居，还是由多邻居共同支撑|AP/AUC、响应强度与度数混淆|
|2|SHARED_COMPENSATION|同一个共享见证在两端的响应是否有配对信息|AP/MRR、共享见证≥2覆盖和置换功效|
|3|DIRECTIONAL_LEVERAGE|实际预测响应相对邻域旋转幅度是否更有区分力|AP/CE、纯几何对照|
|4|MATCHED_REPLACEMENT|邻居是不可替代的见证，还是可由相近非邻居替换|MRR/Hits、近似匹配误差及覆盖|
|5|PROVENANCE_INFLUENCE|邻居自身局部一致性能否区分可信/脆弱语义见证|AP/CE、度桶打乱和普通度/一致性特征|
|6|CROSS_SELF_CANCELLATION|跨端语义与自身背景的删除响应是否相互抵消|AP/AUC、普通四项内积及响应矩对照|
|7|TAYLOR_REMAINDER|归一化造成的非线性响应余量是否提供额外信息|MRR/AP、线性项与低度退化|
|8|ROLE_COALITION|共同/独占角色群整体删除是否存在非加性|Hits/MRR、同规模随机分组|
|9|PAIR_SYNERGY|同一端点的强见证是否互补或冗余|MRR/Hits、随机四邻居及低度无变化|
|10|EGO_INFLUENCE|LOO响应在邻居诱导图上的组织是否有预测意义|AP/AUC、响应置换与旧EGO特征|

淘汰：跨端双删“二阶协同”在原始L3的可分结构下恒为零；普通jackknife均值方差换名缺乏差别；泛化扰动注意力聚合与PREM-SEAL邻近，改用具体的响应分量抵消。保留10项代表可合理检验，不代表审查已证明原创或有效。经典集中度、Taylor、空间相关和群归因工具本身不作为原创。

## 运行协议

- 服务器10.16.126.245，mei_env，V10016GB。
- Cora/PubMed/CiteSeer，配对seed0–2，100轮从相同宿主初始化训练。
- 保留原L3和旧LOO分支；每项额外增加33参数。同容量对照有相同总参数量。
- 27组模型×3数据集×3种子=243次：90候选+90机制对照+63通用对照；另复用27份旧LOO/原模型/容量对照记录。
- 固定100轮作为主检查点，5/10/20/…/100保存中间验证指标、原始scores和分支诊断；50–100尾段另列。
- 保存MRR、Hits@10、Hits@20、CE、AUC、AP和正/负类CE。所有种子、数据集及反向结果保留；不以全面胜出作为保留门槛。
- 无新test授权，本轮test关闭；无新划分、不画图、不改论文。
- 最多5个GPU worker，自由显存>4500MiB才准入，间隔7秒；CPU预处理20线程，单worker3线程。OOM后排空队列中的活跃任务，再将失败运行从同初始化重试一次，并发降至3，保留失败日志；不改模型/训练batch/LR。

## 文件与后续取回

源码目录：E:/我的资料库/Documents/Downloads/DCDLP-main/L3_LOO_TEN100_20261021

服务器任务目录：/home/ubuntu/DCDLP-main/L3_LOO_TEN100_20261021

本地归档：本文件夹。运行查询/结果取回辅助脚本：E:/Z/loo37_server.py 的status/fetch；简短状态E:/Z/loo37_snapshot.py。本轮未安排需要本机常驻的监控。服务器后台controller完成后自动汇总，用户要求时再取回。

优先阅读PROTOCOL.md、NOVELTY_AUDIT.md、IMPLEMENTATION_REVIEW.md、WORKSPACE_VERIFICATION.json、SOURCE_FREEZE.json。稳定启动证据写入LAUNCH_STABILITY_CONFIRMED.json。完成后读取reports/ALL_PER_SEED.csv、ALL_MEAN_SD.csv、PAIRED_CONTRASTS.csv、TAIL50_100_PAIRED.csv、CLASS_CE.csv、UNIFIED_CANDIDATE_REVIEW.json、FINAL_REPORT.md。最终结果不能由初始几个epoch推断。

## 磁盘处理

旧task36的216个检查点与task30的120个检查点共1,885,525,362字节，逐个与本地副本核对SHA256后删除服务器重复副本；所有336个本地备份保留。参见VERIFIED_OLD_CHECKPOINT_BACKUPS.json、STORAGE_RELEASE.json。数据集、旧特征缓存、历史指标/scores和本轮依赖均未删除。服务器task36的权重备份位置有单独记录；未来若需推理应从本地恢复，不能把本轮训练称为旧权重续训。
