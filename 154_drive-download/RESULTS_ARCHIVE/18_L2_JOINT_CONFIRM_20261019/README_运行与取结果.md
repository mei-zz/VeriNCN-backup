# 固定L2配置的种子扩展 — 2026-10-19

上一轮36项端到端训练已完成。Cora/PubMed有一致正向性能线索，因此冻结同一配置，扩展原划分的优化器种子；不继续加结构、改loss、调温度或挑epoch。

- 服务器10.16.126.245，mei_env。
- 本地代码E:/我的资料库/Documents/Downloads/DCDLP-main/L2_JOINT_CONFIRM_20261019。
- 远端/home/ubuntu/DCDLP-main/L2_JOINT_CONFIRM_20261019。
- 新增三数据集×种子3–9×四组=84次20epoch端到端训练。
- 四组RICH_JOINT、CONTRAST_JOINT、SUM_JOINT、SHUFFLE_JOINT完全沿用上一轮核函数。
- 结合上一轮种子0–2，最终报告120次训练、全部10种子；新七种子的差值也单独报告。不存在新图划分或新盲测。
- 无test，不覆盖历史模型。最多4个GPUworker，2GiB磁盘保留量。

稳定性核验快照：已完成2项，仍有任务推进实际轮次，GPU99%，无worker错误。此为历史快照；实时结果以STATUS.json为准，不能据此判断后来是否还在运行。

## 查状态／完成后取回

```powershell
& 'E:\anaconda\python.exe' 'E:\我的资料库\Documents\Downloads\DCDLP-main\L2_JOINT_CONFIRM_20261019\server.py' status
& 'E:\anaconda\python.exe' 'E:\我的资料库\Documents\Downloads\DCDLP-main\L2_JOINT_CONFIRM_20261019\server.py' fetch
```

reports/RESULTS.json与ALL_PER_SEED.csv汇总原36+新84全部结果，RESULTS_NEW_SEEDS_3_9.json单列新增方向。最终权重与5/20epoch评分都保存，不选best。若FAILED先读日志，不重复launch覆盖已有任务。

## 备份与共享内存缓存

上一轮0–2种子共36个最终权重现在**只在本地**相邻17_L2_JOINT_OPTIMIZATION_20261019/results中，已逐文件SHA256核验。服务器仅删除了对应重复副本；原训练指标/评分、源代码和历史依赖仍保留。本轮3–9种子权重完成后仍在服务器，fetch时下载。

17/cache与本轮cache共享软链接到/dev/shm/DCDLP_L2_JOINT_20261019_cache；压缩派生缓存约148.5MiB。共享内存易失，服务器重启后需从本地17/cache备份恢复九个文件到同一/dev/shm目录，并按17/BACKUP_VERIFICATION.json核验，才能继续。不能重新生成不同数据代替。当前任务不删除数据集或其它历史checkpoint。

## 完成后应怎样判断

先看全部10种子系统性能与新增七种子方向，再看rich/q+b/shuffle强对照；保留任何一致、可解释的实用收益。若打乱对照相当，记录普通融合/正则化收益，不能宣称真实语义对应机制成功。下一阶段应锁定单一模型后做针对性消融、必要外部比较，再统一画图表；本后台程序不会自行启动这些后续任务或test。
