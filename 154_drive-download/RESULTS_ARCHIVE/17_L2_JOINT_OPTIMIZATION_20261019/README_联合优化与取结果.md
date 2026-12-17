# L2端到端指标优化 — 2026-10-19

用户授权“朝着指标提升角度优化L2”。本轮从后处理门控筛选转向端到端联合训练，不修改历史模型或结果。

## 已启动

- 服务器10.16.126.245；mei_env。
- 本地代码：E:/我的资料库/Documents/Downloads/DCDLP-main/L2_JOINT_OPTIMIZATION_20261019。
- 远端：/home/ubuntu/DCDLP-main/L2_JOINT_OPTIMIZATION_20261019。
- 四组：RICH_JOINT、CONTRAST_JOINT、SUM_JOINT、SHUFFLE_JOINT。
- 三数据集、种子0–2、固定20epochs，共36次完整模型训练。第20轮为主结果，第5轮单独辅助报告，不挑最好epoch。
- 模型从相同原始初始化训练；门控、R/G/P、backbone、L3权重一起更新，L1/L3特征与架构定义不变。门控1523参数，各臂相同；整套新增1781参数，比旧模型增加1440参数。不能只靠胜过旧模型归因语义机制。
- 复用既有划分、原20epoch采样数组；无新test。

## 稳定性与配对核验

三份全量候选门控特征已准备，压缩cache共155,722,156字节，约148.5MiB。后台最多4个GPUworker，按4GiB可用显存与2GiB磁盘保留量准入。没有删除数据集、旧cache或旧checkpoint。

稳定快照：GPU99%、显存约5368MiB，3项训练已完成，另有任务正常运行，无报错。已完成Cora seed0普通/对比门控的初始参数哈希、全部20轮负例/排列/CPU-CUDA RNG轨迹完全一致，见EARLY_PAIRING_QA.json。这只是检查当时状态，后续实时状态以STATUS.json为准。

## 取状态与完整结果

```powershell
& 'E:\anaconda\python.exe' 'E:\我的资料库\Documents\Downloads\DCDLP-main\L2_JOINT_OPTIMIZATION_20261019\server.py' status
& 'E:\anaconda\python.exe' 'E:\我的资料库\Documents\Downloads\DCDLP-main\L2_JOINT_OPTIMIZATION_20261019\server.py' fetch
```

fetch会把本批结果、评分、最终模型权重和派生cache取到本目录，体积高于前两轮小门控实验。未备份前不清理任何最终权重。不要对已存在任务重复launch；如FAILED先读日志。

## 完成后的判断顺序

1. 三数据集六指标、逐种子差值、CiteSeer负迁移是否缓解；20epochs主结果与5epochs分开。
2. 对比门控是否超过同容量普通、q+b及shuffle，而不只是旧83参数DSR。
3. 哪一预声明臂有最实用的性能收益就先保留，不能隐藏普通或q+b更强的情况；其原创性和机制强度另判。
4. 本轮最多36次训练，无自动扩种子或新算法。若有用，再冻结单一设计开展“加性／路由／两者”及源控制消融、随后补必要外部比较，最后统一画图画表。

GPU高利用率用于缩短实际训练时间，不作为科学成功指标。当前前台在稳定性核验后停止监控，等用户通知取结果。
