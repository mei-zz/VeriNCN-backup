# 固定WITNESS的PubMed迁移

用户“开始下一步”明确批准前一轮提议：PubMed，WITNESS与FOUR_LME各3种子、100轮，共6条新训练。NO_SOC和CAPACITY的6条同协议结果复用实验29；SOC/NCNC/BUDDY的9条100轮结果复用实验28，仅作历史上下文，不重新训练。

## 目的与冻结设置

判断固定WITNESS是否有超出Cora/CiteSeer的可保留收益，以及是否优于同信息普通MLP。原始L3、L1/L2、损失、采样、学习率和架构均不改；温度沿原算法由PubMed训练边cosine标准差确定，不搜索。

固定100轮MRR为主；5/10/20/30/40/50/60/70/80/90/100轮六指标与原始分数全部保存，best-validation单独报告。20轮只是中间点，不再晋级筛查。保存分支输入输出、低度组、有效见证数、最大权重、20/50/100模型与Adam/RNG状态。收集时须分解正/负类CE，不将负类主导的CE改善当作全面排名提升。

本轮PubMed虽然未参与WITNESS公式筛选，但其原validation和历史方法已被查看，故是固定方法的数据集迁移，不是新的盲测。没有新增划分或test授权。

FOUR_LME仍33参数，层形不同但总容量、host初始化和训练预算匹配。未新增PubMed LINEAR/shuffle臂，不能声称已隔离这两类迁移机制。若普通FOUR也有效，应如实限定专属公式主张。

## 执行路径

- 服务器10.16.126.245，mei_env。
- `/home/ubuntu/DCDLP-main/L3_WITNESS_PUBMED_TRANSFER_20261020`。
- 本地源码：`E:/我的资料库/Documents/Downloads/DCDLP-main/L3_WITNESS_PUBMED_TRANSFER_20261020`。
- 新runner只在进程内重定向实验30的HERE/输出缓存及活动数据集/臂，不改动原30文件。
- 本地Git根目录、远端项目结构/路径和必要源码哈希匹配；远端无.git如实记录。
- 初始空闲约3.6GiB，预估输出与新缓存不足600MiB，保留2GiB，不删数据。最多4个显存准入工作进程，12秒错开启动。

## 后续取结果

使用E:/Z/pubmed_transfer_server.py status或fetch。旧本地Python建议：

```python
from pathlib import Path
import sys
sys.argv=['pubmed_transfer_server.py','status']  # 或fetch
p=Path('E:/Z/pubmed_transfer_server.py')
exec(compile(p.read_text(encoding='utf-8'),str(p),'exec'))
```

为兼容旧实现，100轮从初始化训练的结果存储在confirm/pubmed/，该目录名不表示做了独立确认或先20轮筛查。result.json中的training_from_initialization和protocol_role为本轮权威说明。

STATUS COMPLETE且completed=6才算整批完成。reports/REFERENCE_RESULTS.json保存复用来源，SUMMARY.json和ALL_PER_SEED_VALIDATION.csv保存全部逐seed与配对差异。

完成后先固定100轮MRR及六指标、正负CE分解，再看统一best-validation和低度组；结果正负全部保留。无论结果如何本轮结束，不自动换温度、新公式、扩种子或collab。旧29仍保持USER_STOPPED；不重启。无test、图表或改稿。


## 2026-10-20 完成更新

6/6已完成并取回，24份检查点、66份验证分数、66份分支探针完整。阅读完整结果与迁移收敛判断.md和C2C_CLOSEOUT.md：PubMed主MRR迁移不支持统一升级，小幅Hits@10正向保留。没有追加调参/模型/test/图表/改稿；原L3继续保留。
