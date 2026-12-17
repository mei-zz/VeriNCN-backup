# 保留L2后的必要组件消融 — 2026-10-19

十种子联合训练已确认Cora/PubMed有值得保留的性能收益。按用户“不要求全面胜出”的标准，L2配置CONTRAST_JOINT先保留，下一步解释组件作用，不继续扫结构。

## 正在运行

- 服务器10.16.126.245，mei_env，远端/home/ubuntu/DCDLP-main/L2_COMPONENT_ABLATION_20261019。
- 本地代码E:/我的资料库/Documents/Downloads/DCDLP-main/L2_COMPONENT_ABLATION_20261019。
- NO_R、NO_G、NO_P：分别去掉一个学习的残差支路，改为两路融合；源相关统计仍保留在router。
- NO_ADDITIVE_L3：去掉最终33参数加性L3头，仍保留r作为门控输入。
- 三数据集、种子0–2、固定20epoch，共36次；完整L2引用上一轮同种子结果，不重复训练。
- 第5轮辅助、第20轮主结果，六指标与逐种子差值完整保存。没有新split或test。
- 稳定检查时3项完成，其余继续实际训练，无报错。最多4任务并行，并保留2GiB磁盘空间。

移除组件会减少参数，属于常规消融，不声称同有效容量。结果只说明学习支路/加性项的作用，不推导所有超图/语义信息均被移除。任何有用指标或数据集收益均可支持有范围的组件说明，未显著或其它指标不赢不构成自动否决。

## 获取状态和结果

```powershell
& 'E:\anaconda\python.exe' 'E:\我的资料库\Documents\Downloads\DCDLP-main\L2_COMPONENT_ABLATION_20261019\server.py' status
& 'E:\anaconda\python.exe' 'E:\我的资料库\Documents\Downloads\DCDLP-main\L2_COMPONENT_ABLATION_20261019\server.py' fetch
```

查看STATUS.json与reports/FINAL_REPORT.md、RESULTS.json、ALL_PER_SEED.csv。当前后台只跑36次及汇总，不自行新增算法、复验或test。完成后优先衔接必要外部比较，最后整理正式图表。

## 备份和缓存

前两轮120份完整L2最终权重已备份本地：17/results有36份，18/results有84份；服务器对应重复副本已在SHA256备份核验后清理，本轮消融权重暂保留服务器直到取回。本轮复用共享内存cache，无新大cache。/dev/shm数据重启会消失，本地17/cache保留九份完整备份，可按原路径恢复后继续。数据集、旧依赖和其它checkpoint保留。
