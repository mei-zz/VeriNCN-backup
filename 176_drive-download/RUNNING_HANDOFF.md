# 固定模型收敛实验：后台执行

唯一训练目录：各允许服务器的DCDLP-main/FIXED_MODEL_CONVERGENCE_20261025。
本地结果根：E:/Z/后续实验结果_20261018/64_FIXED_MODEL_CONVERGENCE_20261025。

主队列：

- .66：Cora/CiteSeer COS与HGNN，以及collab COS；V100承担较重的R token对照。
- .78：Planetoid PubMed COS/HGNN、collab COUNT。
- .250：HGB全部可见结构缓存，NCNC/HGNN参照，collab HGNN，以及HGB seed0的FULL/COUNT/COS。

为加快收尾，HGB seed2的FULL/COUNT/COS成组交给.66，seed1成组交给.78。通过相同缓存副本和自治结果回传协调，中央队列等待这些单元的真实COMPLETE结果，不重复拟合。后台助手受GPU剩余显存准入控制，不打断其他训练；所有失败保留。

主进度STATUS64.json，助手HELPER_STATUS64.json，CiteSeer恢复队列RECOVERY_STATUS64.json，跨服务器结果RELAY_STATUS.json，逐拟合results/<dataset>/<arm>/seed*/result.json和validation_epoch20.npz。主队列中最初CiteSeer blocked记录作为历史保留，其后由恢复队列补齐，不据历史blocked重复拟合。主状态显示COMPLETE但存在failed/blocked时不能宣布全部完成；先检查恢复队列、错误清单及实际75单元覆盖。

预检使用完整可见训练图和完整声明batch的一步梯度检查，通过后才跑正式20轮。mini validation只供数值/显存检查，不用于模型选择；正式验证完整候选保存。CiteSeer部署缺schedule/旧输入与PBD情境缓存，以及collab mini池不足Hits100的启动错误已修复并存档；恢复来自允许服务器上的既有同协议数据，完成的正式拟合没有重训或覆盖。大缓存使用服务器内网直传；最初桌面中转已取消，未中断任何服务器训练。

下次取结果：读取三台状态和逐拟合原评分，按REUSE_MANIFEST/补齐清单去重，重新计算MRR/Hits/AUC/AP、逐seed差值、查询级配对区间。异质以(source,r)整组bootstrap，跨seed保留列，不倍增样本；citation按原正查询；collab固定共享负池。源论文/历史test不读取，无新test授权。

执行后停止前台长期监控，待用户要求时取结果。阶段状态不等于性能GO；不按提前返回的validation分数改变队列。稳定确认与实际进度以STABLE_HANDOFF_CONFIRMED.json为准。
