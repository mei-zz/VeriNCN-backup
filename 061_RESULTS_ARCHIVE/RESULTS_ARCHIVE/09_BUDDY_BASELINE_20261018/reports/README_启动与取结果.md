# BUDDY外部基线：启动交接

日期：2026-10-18。工作区已按本地Git根目录、远端路径和必要源码哈希核验为DCDLP-main。

## 已启动的固定实验

- Cora / PubMed / CiteSeer，既有canonical划分，种子0–9，30次100 epoch训练。
- 官方作者BUDDY源码commit3562d94a07d1166faa0949030824bf75ad9bb2c4；采用官方citation数据命令及默认网络参数。
- 固定保存5/20/100 epoch；20epoch用于同epoch比较，100epoch作为长预算参考。epoch不等于同算力。
- 单独特征适配层删除查询目标边；官方网络、哈希及特征公式不改写。预启动检查发现的孤立节点自环边界已修正。
- 前20epoch负例精确复用BUDGET20（与主干双向正例出现次数匹配）；21–100epoch从冻结first5负例池扩展。没有原生100epoch重采样或新划分。
- 用户已明确授权固定20/100epoch共60个checkpoint各一次统一test；TEST_AUTHORIZATION.json记录原回复。训练协议中初始test关闭状态由此单独授权扩展，不改变训练定义。
- 后台test_stage.py等待全部30次训练完成后才加载test候选；所有60条结果均报告。现有完整模型指标作为已保存比较参考。

## 当前启动证据

见LATEST_PIPELINE_STATE.json：多次完整训练已结束，其余训练持续推进，GPU满负荷；test阶段等待训练完成。此文件是最后一次观察快照，不是实时状态。预启动失败及修复记录保存在服务器任务目录prelaunch_failures，不删除。

## 位置与后续取结果

服务器：/home/ubuntu/DCDLP-main/PAPER_BUDDY_BASELINE_20261018/ 。训练控制器controller.py，独立test控制器test_stage.py。结果报告：/home/ubuntu/DCDLP-main/result/PAPER_BUDDY_BASELINE_20261018/ 。服务器使用mei_env。

本地项目：E:/我的资料库/Documents/Downloads/DCDLP-main 。在项目中运行：

```powershell
python PAPER_BUDDY_BASELINE_20261018/collect.py
```

该命令读取状态并取回已有报告，不启动训练/评估。报告副本放在E:/Z/后续实验结果_20261018/09_BUDDY_BASELINE_20261018。

完整交付预期：ALL_PER_SEED_VALIDATION.csv、RESULTS.json、ALL_PER_SEED_TEST.csv、TEST_RESULTS.json、FINAL_REPORT.md、C2C_HANDOFF.md，以及服务器保存的checkpoint、评分NPZ和日志。最终完成状态以TEST_STATUS.json的COMPLETE、60/60为准；训练控制器的TRAINING_COMPLETE_TEST_CLOSED表示它自身已结束，独立授权的test阶段可能仍在运行。

新结果用于外部基线比较；不会根据方向改参数或筛种子。BUDDY属于经过掩码与候选协议适配的官方源码基线，不能标注为对其原始公开benchmark结果的完整复现。
