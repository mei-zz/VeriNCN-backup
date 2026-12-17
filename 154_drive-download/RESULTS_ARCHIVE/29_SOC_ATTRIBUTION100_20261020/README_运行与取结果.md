# SOC 100轮组件归因实验

任务：SOC_ATTRIBUTION100_20261020。多Agent讨论和执行理由见 `多Agent决策与下一步.md`。

## 实验规模

新增NO_SOC/CAPACITY/SHUFFLED_AXES/FOUR_MOMENT_MLP/VARIANCE_MAG五臂，四数据集×三种子×100轮，共60次。完整SOC的12次训练直接复用实验28，合计72条记录，不重复训练reference。

主指标：引用网络MRR、collab Hits@50，固定100轮。次级指标、11个中间验证点、统一best-validation、低度组、collab历史/新合作组、分支输入输出、loss和最后一批梯度范数均保存。无需新划分或test，不改旧结果、不画图、不改论文。

全部控制固定在训练前。四个补充头都是33参数；NO_SOC没有这33参数，不加dummy。FOUR网络层形不同，只能参数量匹配，不能逐张量同初始化。SHUFFLED_AXES只检验语义坐标对齐，不是候选对应打乱。

## 服务器

- 10.16.126.245，mei_env。
- `/home/ubuntu/DCDLP-main/SOC_ATTRIBUTION100_20261020`。
- 本地源码：`E:/我的资料库/Documents/Downloads/DCDLP-main/SOC_ATTRIBUTION100_20261020`。
- 身份通过本地Git根目录和远端路径、结构、必要源码哈希核验；远端无.git如实记录。
- 初始空闲约6.3GiB，预计新结果约1.73GB加少量元数据，保留2GiB；不需要删除服务器历史数据。
- 最多4并行工作进程、最多2个collab，根据空闲显存准入。确认后台实际epoch推进后停止前台监控。

## 取结果

使用 `E:/Z/attribution100_server.py status` 或 `fetch`。旧本地Python通过UTF-8加载：

```python
from pathlib import Path
import sys
sys.argv=['attribution100_server.py','status']  # 取回时改为fetch
p=Path('E:/Z/attribution100_server.py')
exec(compile(p.read_text(encoding='utf-8'),str(p),'exec'))
```

STATUS=COMPLETE且completed=60、reused_SOC=12才可称整批完成。reports/REFERENCE_RESULTS.json保存复用reference原始结果及来源；权重和原始分数保留在实验28，不重复占用本目录。需要引用旧SOC探针时，其固定前缀只含正例；本批控制探针含正/负前缀，不能直接把混合均值与旧正例均值相减。

完成后优先固定100轮SOC对五控制的逐种子差异，再分析11轮趋势、同规则最佳验证和子群；不要按有利指标重新定义主结果。保留所有正负证据，不自动进行新算法、test、绘图或改稿。
