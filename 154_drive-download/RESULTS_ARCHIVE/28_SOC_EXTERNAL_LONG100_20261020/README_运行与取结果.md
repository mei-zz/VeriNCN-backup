# SOC / NCNC / BUDDY 长预算外部比较

任务：SOC_EXTERNAL_LONG100_20261020，2026-10-20。当前目录为本轮本地归档。

## 已冻结的实验

- Cora、PubMed、CiteSeer、ogbl-collab。
- SOC 完整模型、NCNC、BUDDY，配对 seed0/1/2，共36次新训练，各100 epoch。
- 依据：NCNC 官方四个数据集命令均为100轮；BUDDY官方默认100轮。3种子是本轮快速长预算比较，不冒充作者10次重复的排行榜复现。
- 主结果固定第100轮；全部模型在相同的11个轮次评估，另保存同规则选出的 best-validation 结果，单独报告。
- collab 的 BUDDY 改用作者专用配置：lr0.02、feature_dropout0.05、label_dropout0.1、add_normed_features=True。旧默认配置结果不改。
- 引用网络负采样：前20轮沿用旧schedule，后80轮使用已固定训练候选池重采样，与既有BUDDY100规则一致，三个模型逐轮负样本完全配对。collab维持每seed固定训练负样本总体。不是原生100轮全图新负采样；结果解释时必须说明。
- 不读test，不修改历史模型，不新增划分，不画图、不改论文，不自动开启下一候选。

详细定义、文献链接、主次指标、容量与适配差异见PROTOCOL.md。

## 服务器与运行

服务器10.16.126.245；环境mei_env，Python路径/home/ubuntu/anaconda3/envs/mei_env/bin/python。

任务路径：/home/ubuntu/DCDLP-main/SOC_EXTERNAL_LONG100_20261020。

本地源码：E:/我的资料库/Documents/Downloads/DCDLP-main/SOC_EXTERNAL_LONG100_20261020。

本地Git身份通过；服务器为无.git的运行部署，必要源码哈希一致，详见WORKSPACE_VERIFICATION.json，不能将remote_git_commit=None写成Git提交已比对。

控制器最多4个工作进程、最多2个collab进程，按显存准入。初始空闲约8GB持久磁盘和57GB共享内存，本轮预留2GB持久磁盘，无需删除历史数据。数据集和现有缓存复用。

启动预检修复过一次旧模块导入路径；发生在任何正式训练之前，不改变方法或超参数。旧失败日志及源码保存在服务器infrastructure_revisions/，当前状态以LATEST_STATUS.json和服务器STATUS.json为准，不从历史日志中的Traceback推断当前失败。

## 保存的数据

- 每轮loss、步数、学习率、耗时、负样本哈希和RNG哈希。
- 第5/10/20/30/40/50/60/70/80/90/100轮逐候选原始验证分数及完整指标。
- 第20/50/100轮模型、优化器、RNG恢复检查点；同规则best-validation权重。
- 精确SOC原始二阶矩、标准化参数、覆盖率与变异度。
- 各评估轮次低度/其他节点指标，以及SOC补充分支固定候选探针输出。
- 控制器自动汇总逐seed CSV、各轮均值/标准差、配对差异及胜出数，不提前筛掉不利数据。

## 后续Agent取结果

用E:/anaconda/python.exe执行E:/Z/long100_server.py的status或fetch命令。若本地旧Python因中文路径编码报错，可通过UTF-8 read_text+compile执行脚本，示例：

```python
from pathlib import Path
import sys
sys.argv=['long100_server.py','status']  # 或 fetch
p=Path('E:/Z/long100_server.py')
exec(compile(p.read_text(encoding='utf-8'),str(p),'exec'))
```

只有STATUS=COMPLETE且completed=36才可称整批完成。取回后先汇总100轮主结果，再报告20→100趋势、best-validation次级表和低度子群；不要跨不同负例协议直接比较MRR。对外部模型的正向信号足以保留候选，但完整模型胜出不单独证明SOC模块因果必要性或原创性。

本轮用户要求服务器稳定训练后停止前台会话，不长期监控。任务结束后等待用户取结果。


## 2026-10-20 收尾更新

整批36/36已完成并取回。144份权重检查点、396份validation分数、132份SOC探针文件完整。阅读 `完整结果与外部比较分析.md`、`C2C_CLOSEOUT.md` 和 `analysis/`；此前启动状态保留为历史记录。未访问test，未追加训练或绘图。
