# L2收敛后转L1：新宿主中的COUNT对照

三位子Agent已一致建议保留L2，停止新门控搜索。完整讨论和本轮消融证据在相邻19/子Agent讨论与L2收敛决定.md。

## 当前任务

- 服务器10.16.126.245，mei_env；远端/home/ubuntu/DCDLP-main/L1_IN_NEW_FUSION_20261019。
- 本地代码E:/我的资料库/Documents/Downloads/DCDLP-main/L1_IN_NEW_FUSION_20261019。
- 唯一新增臂COUNT_NEW_FUSION：当前新L2+L3中R75→已有COUNT75，其它定义/预算不变，联合训练全部权重。
- 三数据集×种子0–2=9次20epoch；第5轮辅助，20轮主结果。完整R与NO_R引用17/19，无重复训练。
- 仅训练/validation，既有划分，无test或新holdout。
- 稳定检查时2项完成，PubMed与CiteSeer实际轮次推进，GPU99%，无错误。此为当时快照，完成状态请读实时STATUS。

## 取状态／完成后取结果

```powershell
& 'E:\anaconda\python.exe' 'E:\我的资料库\Documents\Downloads\DCDLP-main\L1_IN_NEW_FUSION_20261019\server.py' status
& 'E:\anaconda\python.exe' 'E:\我的资料库\Documents\Downloads\DCDLP-main\L1_IN_NEW_FUSION_20261019\server.py' fetch
```

看reports/FINAL_REPORT.md、RESULTS.json与ALL_PER_SEED.csv。FULL−COUNT是token表示相对计数的实测增量，COUNT−NO_R说明计数残差作用；不要把NO_R写成完全消除R统计，router仍含T/S。

只要有可解释的局部指标收益就先保留，不要求全数据集/显著。若COUNT匹配或更强，原L1保留表示/组件定位，停止本轮token救援变体，转外部比较。后台只完成这9次和汇总，不自动扩种子、改模型或打开test。

## 文件保留

本轮复用RAM缓存/dev/shm/DCDLP_L2_JOINT_20261019_cache，完整本地备份在17/cache；服务器重启后需按该备份恢复。17/18权重已存本地，其远端重复副本已清理；19消融权重在服务器和本地均保留；本轮新权重未备份前不删除。无数据集或旧依赖清理。
