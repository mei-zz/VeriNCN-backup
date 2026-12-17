# 已授权48checkpoint最终test评估 — 2026-10-19

## 当前状态

ELPH9/9次100epoch训练及全部validation比较已完成。用户随后明确授权：“授权这48个固定checkpoint一次统一test评估”。本任务已启动，不是在等待授权。

- MAIN：保留的新L1+语义条件L2+L3完整模型，固定20epoch，三数据集×10种子=30。
- ELPH：固定20/100epoch，三数据集×种子0–2×两预算=18。
- 合计48，模型哈希、配置、训练归一化、jobID均固定，见CHECKPOINT_LIST.csv与CHECKPOINT_MANIFEST.json。
- 不训练、不调参、不按test挑模型/预算/种子；所有结果报告。

服务器10.16.126.245，mei_env。代码E:/我的资料库/Documents/Downloads/DCDLP-main/PAPER_FROZEN_TEST_20261019；远端同相对目录。最多4个推理worker。稳定检查8/48完成，其余并行评分，无当前错误。这是历史快照，最新完成情况读STATUS.json。

## 测试总体与旧描述更正

严格复用既有最终test：Cora527、PubMed4432、CiteSeer455个正例，**每个20负例**。规范元数据是HYPERGRAPH_RESEARCH/R_HSPE_BENCHMARK_V17_3/FROZEN_AUDIT.json，对应SHA256和查询数已固定在manifest。旧内部交接提及1000负例属于旧生成描述，并非当前最终评估总体；不得据此重新采样。test已被历史研究使用，本次是复用，不是新盲测。

## 实现修复记录

候选准备最初发现哈希约定不一致：规范使用dtype+JSON(shape)+bytes，代码误用rawbytes。原规范加载器已经验证数组正确；在任何模型test预测之前（完成0个），只修复了此元数据校验表示，保存原source/log和旧freeze，checkpoint清单与授权不变。随后继续同一批48。见HASH_CONVENTION_REPAIR.md及implementation_repair/，不是换候选、换模型或额外test pass。

## 取状态／完成后下载

```powershell
& 'E:\anaconda\python.exe' 'E:\我的资料库\Documents\Downloads\DCDLP-main\PAPER_FROZEN_TEST_20261019\server.py' status
& 'E:\anaconda\python.exe' 'E:\我的资料库\Documents\Downloads\DCDLP-main\PAPER_FROZEN_TEST_20261019\server.py' fetch
```

完成后reports/ALL_PER_SEED_TEST.csv和RESULTS.json含全部48项六指标、均值/标准差及MAIN−ELPH同种子0–2配对。MAIN n10与ELPH n3分别标注，不能混作10种子配对。ELPH20与100都保留。同轮数不是同计算量。

主模型权重从本地17/18备份恢复至RAM，仅用于固定推理。ELPH权重在原21任务和本地备份。新小型候选/门控缓存也在/dev/shm，重启易失；若发生基础设施故障，只能恢复相同哈希权重并完成缺失清单，不用结果改变方法。已完成评分不重复。

## 下一步

先汇总新主模型test、ELPH和既有BUDDY/LPFormer/NCNC等结果，严格区分validation消融与test主表。保留L1/L2/L3有范围的贡献和不利结果，不再默认扩创新搜索。随后准备最终主表、消融、外部比较和图表素材；当前不自动改论文结论或启动新test批次。
