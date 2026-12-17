# 从方法补充转向ELPH外部比较 — 2026-10-19

L1新宿主计数对照已完成，保留20epoch的局部编码收益。L2与L3也保留，当前停止增加方法变体，补一项外部对照。

## 已启动

- 服务器10.16.126.245，mei_env；远端/home/ubuntu/DCDLP-main/PAPER_ELPH_BASELINE_20261019。
- 本地代码E:/我的资料库/Documents/Downloads/DCDLP-main/PAPER_ELPH_BASELINE_20261019。
- 作者ELPH类及计算方程，固定源码commit3562d94a07d1166faa0949030824bf75ad9bb2c4，hidden1024/batch1024/Adam1e−4等作者引用网络设置。
- 三数据集×种子0–2，9次100epoch。20epoch为匹配轮数主对照，100为预声明长预算参考；5/20/100六指标均保存，不挑对本模型有利的预算。
- 20/100固定权重采用无损gzip保存，仍是float32。未访问test；以后新增test需单独冻结清单授权。

固定原划分、评估候选、前20负采样数组。21–100沿用已定义的固定候选总体扩展。训练每批目标正边及其反向从特征与sketch消息图共同删除，验证只用训练图。此为作者模型的**共享协议适配比较**，不是原论文公开划分分数复现；也不声称同轮数等于同计算量。基线只有3种子，与模型作配对时使用同样0–2子集，不伪作10种子配对。

## 稳定状态

目标删边与独立手动图、endpoint canonicalization、孤立高编号顶点及真实三数据集forward/backward兼容性检查已通过。根据实测显存最多3任务并发。稳定性快照GPU100%、显存约4628MiB；Cora/CiteSeer已超过30epoch，PubMed在epoch3继续，三个任务均无报错。快照不代表未来实时进度，以STATUS为准。

## 查状态／完成后取回

```powershell
& 'E:\anaconda\python.exe' 'E:\我的资料库\Documents\Downloads\DCDLP-main\PAPER_ELPH_BASELINE_20261019\server.py' status
& 'E:\anaconda\python.exe' 'E:\我的资料库\Documents\Downloads\DCDLP-main\PAPER_ELPH_BASELINE_20261019\server.py' fetch
```

读取reports/FINAL_REPORT.md、RESULTS.json与ALL_PER_SEED_VALIDATION.csv。epoch20/100.pt.gz是无损完整state，可用gzip.open后torch.load读取。不要按validation挑不同预算作为各数据集唯一结果。后台只跑这9次，不自动调参、扩种子、加新算法或打开test。

## 空间与后续

19/20共45份已完成权重已在本地核验备份，随后清理其服务器重复副本，腾175MB。数据集/旧依赖保留；本批新权重在未备份前不删除。控制器保留2GiB磁盘，并按实际模型大小预留18份固定checkpoint空间，无新增巨大特征cache。

完成后汇总共享validation外部表、确定新主模型固定最终test计划及所需授权，之后再完善最终图表与正式论文。当前不把新validation结果填进旧test主表。
