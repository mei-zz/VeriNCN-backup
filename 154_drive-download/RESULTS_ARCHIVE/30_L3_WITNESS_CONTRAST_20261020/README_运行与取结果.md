# L3语义见证对比：有限快筛

运行任务L3_WITNESS_CONTRAST_20261020。服务器10.16.126.245，mei_env。

路径：/home/ubuntu/DCDLP-main/L3_WITNESS_CONTRAST_20261020。
本地源码：E:/我的资料库/Documents/Downloads/DCDLP-main/L3_WITNESS_CONTRAST_20261020。

旧SOC_ATTRIBUTION100队列已按用户要求停止51/60，不能自动恢复。详细根因、方案取舍与文献边界见 `多Agent根因分析与执行决定.md` 和 `PROTOCOL.md`。

## 规模

Cora+CiteSeer，seed0/1/2，WITNESS/LINEAR_PAIR/FOUR_LME/SHUFFLED_AXES四臂，共24条新轨迹，先20轮。NO_SOC/CAPACITY直接复用29的相同预算结果。

只有对NO_SOC和CAPACITY在同一个预声明指标上均值有利且≥2/3胜出的数据集，才全部四臂三seed恢复20轮优化器及RNG继续到100轮；不重新初始化、不换模型或温度。最多24条轨迹各100轮，不是48个独立实验。

如果screen未晋级，任务正常COMPLETE且confirm_total=0不是缺失任务；如果晋级，需confirm_completed=confirm_total才结束。screen是探索性筛查；100轮才是晋级数据集的最终预算结果。

## 数据

- screen/：24条20轮训练的result、逐候选分数、优化器/RNG检查点、分支输入输出。
- confirm/：晋级轨迹的100轮结果、完整曲线、50/100轮及最佳验证权重；前20轮分数复制自screen。
- cache/：目标删除的四项logmeanexp、四项线性均值、四项打乱证据、有效见证数、最大权重、邻居数、温度与训练标准化。
- reports/SCREEN_DECISION.json：固定规则的晋级依据；SCREEN/CONFIRM_PER_SEED.csv、*_CONTRASTS.json保存完整对比。
- 原L3/同容量参考权重和结果在29保留，不重复复制；旧SOC完整模型与外部结果在28保留。

## 取结果

E:/Z/witness_server.py status 或fetch。旧本地Python用UTF-8编译入口：

```python
from pathlib import Path
import sys
sys.argv=['witness_server.py','status']  # 或fetch
p=Path('E:/Z/witness_server.py')
exec(compile(p.read_text(encoding='utf-8'),str(p),'exec'))
```

没有新test授权，不读test；不绘图或改论文。旧同样数据集的多个验证选择意味着这轮不是新盲测，不能隐藏先前失败结果。

后台稳定后结束前台会话，无长期监控。若失败/无增益，保存证据结束该固定候选；不自动换温度或开启另一创新。


## 2026-10-20 完成更新

快筛24/24与续训24/24全部完成，两个阶段属于同24条训练轨迹。全部数据已取回，120份检查点、336份验证分数文件（含72份重复前缀）完整。请阅读完整结果与研究判定.md和C2C_CLOSEOUT.md。候选有局部增益，未建立普遍MRR升级；无新test、调参、绘图或改稿。
