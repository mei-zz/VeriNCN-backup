# RAW_SET三种子100轮已启动并稳定运行

任务L3_RAW_SET_CONTROL100_20261021，服务器10.16.126.245，mei_env。仅新增CiteSeer RAW_SET seed0/1/2各100轮，不重训前12模型或外部基线。RAW_SET复用RAW_G完全相同6维输入/训练归一化和RESP_SET完全相同集合聚合/读出。1169参数头与相同seed的旧三臂宿主/头初始化和参数量核对通过。独立旧加性L3头仍移除，I2中的r保留；原L3不是硬晋级门槛。

所有3种子已实际推进训练，具体时间、轮次、GPU和显存见LAUNCH_STABILITY_CONFIRMED.json。GPU约99%、显存约2.6GB，三worker同时运行，无正式OOM；准确数值以该文件为准。Smoke两步梯度和完整validation通过。新代码只包装未改动的task40实现，不新增公式/架构；复用父cache，不重算。

三次全部100轮完成后自动保存reports/ALL_PER_SEED.csv、ALL_MEAN_SD.csv、SET_PAIRED_CONTRASTS.csv、FACTORIAL_INTERACTION.csv、ALL_RESULTS.json、FINAL_REPORT.md，复用旧12模型和9参考。固定100终点+50–100尾段，全六指标。2×2差中差为(RESP_SET−RAW_SET)−(RG−RAW_G)，描述性，不冒充独立因果证据。每新fit保存11点scores/探针、最终权重及100负采样/RNG轨迹。

取回：E:/Z/rawset41_server.py status/fetch；服务器/home/ubuntu/DCDLP-main/L3_RAW_SET_CONTROL100_20261021。结果在results/RAW_SET/seedN。父目录L3_RESPONSE_GRAPH100_20261021/cache为本任务只读symlink依赖，不要删除；父源码也保留。新任务cache无本地重复，父cache已在archive40归档。

本轮无新test/划分/图表/论文；前台在稳定后停止，没有本机常驻监控，没有自动collab。之后用户要求结果时验证3/3完成再统一分析。若RAW_SET匹配RESP_SET，保留整体外部竞争力但收窄删除响应特异性；若RESP_SET保留有用增量则可更清楚保留该组件，均不要求所有指标全面胜出。
