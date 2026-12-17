# Response-Graph首阶段已稳定运行

服务器10.16.126.245，mei_env，任务/home/ubuntu/DCDLP-main/L3_RESPONSE_GRAPH100_20261021。CiteSeer四臂M0/RG/RAW_G/RESP_SET，各seed0–2，固定100轮，共12次。三个神经头1169参数，基线去新增头；三神经臂替换原L3独立加性头，I2仍保留原r。旧L3作为参考，不设全面超越硬门槛。最终判断看外部竞争力与有范围的分支/RAW/SET证据。

实现已完成，不是仅研究提案。随机图稠密事件/边/身份检查、全部真实候选LOO一致性、三种神经模式批量/逐候选稠密GNN一致性、四臂梯度与完整validation预检均通过。所有宿主和新头各自初始化匹配。单worker峰值约0.4GiB，按预声明公式准入最多6并发，实测GPU约99%，未见正式训练OOM。准确时间/进度/显存见LAUNCH_STABILITY_CONFIRMED.json。

缓存无截断：377857训练候选、1778594事件、1027320有向ego边；4766验证候选、23448事件。预处理约8.8秒（本机实测，不是全任务性能保证）。验证仍为既有20负例/正例，未读test。服务器完成后自动保存逐seed六指标、100终点与原始评分/探针；50–100尾段用于描述。没有新划分、图表、论文修改或自动collab。

结果查询/取回：E:/Z/response40_server.py status/fetch。完成后优先reports/ALL_PER_SEED.csv、ALL_MEAN_SD.csv、RG_PAIRED_CONTRASTS.csv、ALL_RESULTS.json、FINAL_REPORT.md；模型和每个11检查点评分/探针在results/arm/seedN。当前仅启动，不能据前几轮下结论。

首次预检遇到Numba的float(bool)兼容问题，已在任何正式训练前修正，旧源码/错误日志保存在infrastructure_revisions。不是训练OOM。近邻IGLP全文方程仍未取得，新颖性未决；允许探索，不宣称首创GNN/删除影响/多视图LP。见PROTOCOL.md与archive39/NOVELTY_AND_PRIOR_ART.md。

空间处理：旧task37的243个最终检查点与本地archive37副本逐个SHA256核对后，删除服务器重复权重，释放877246935字节。所有本地权重、数据集和依赖缓存保留。需要旧模型推理时从本地恢复权重，不误判为模型丢失。记录VERIFIED_OLD_WEIGHT_BACKUPS.json、STORAGE_RELEASE.json。

前台已按要求在稳定后停止，无本机常驻监控。服务器后台独立执行，OOM时有一次排空后同初始化重试、并发降2的资源恢复；模型/LR/batch/chunk不改。请在用户要求结果时取回，不自动开启新搜索/test。
