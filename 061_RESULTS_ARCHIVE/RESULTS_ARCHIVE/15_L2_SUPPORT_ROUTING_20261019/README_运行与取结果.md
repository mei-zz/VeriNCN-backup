# L2支持约束融合实验 — 2026-10-19

状态：已在服务器分离会话启动，前台仅作稳定性核验，不持续监控。完成与否请读取最新STATUS.json，不能仅根据GPU占用判断。

- 代码：E:/我的资料库/Documents/Downloads/DCDLP-main/L2_SUPPORT_ROUTING_20261019。
- 远端：/home/ubuntu/DCDLP-main/L2_SUPPORT_ROUTING_20261019。
- controller.pid：本批启动PID1779916；以后请结合进程命令确认，不能只信历史PID。
- 环境：/home/ubuntu/anaconda3/envs/mei_env/bin/python。
- 协议：本目录PROTOCOL.md；来源与重叠：NOVELTY_AND_DECISION.md。
- 工作区/启动/状态审计：项目/result/innovation_strengthening/L2_SUPPORT_ROUTING_20261019。

PhaseA：三数据集×种子0–2×五种拟合门控=45小型门控训练，复用九个既有完整模型checkpoint。不是九个新backbone训练。
若预声明门槛通过，PhaseB：三数据集×种子3–9×五种门控=105次，累计150次门控训练。否则停止该候选，保留所有结果，不自动开发rescue。

本轮只validation，无新split，无test授权。旧的R/G/P与L3定义冻结，新融合是单独版本。

## Windows取状态

```powershell
& 'E:\anaconda\python.exe' 'E:\我的资料库\Documents\Downloads\DCDLP-main\L2_SUPPORT_ROUTING_20261019\server.py' status
```

## 完成后取结果

```powershell
& 'E:\anaconda\python.exe' 'E:\我的资料库\Documents\Downloads\DCDLP-main\L2_SUPPORT_ROUTING_20261019\server.py' fetch
```

读取本目录STATUS.json及reports/FINAL_REPORT.md；逐种子表为reports/ALL_PER_SEED_PHASE_A.csv、若进入PhaseB则另有ALL_PER_SEED_ALL_10.csv与NEW_SEEDS_3_9.csv。所有原始validation分数及小门控权重会一并取回。

若FAILED，先看logs中的worker错误，不要force覆盖或直接重新launch。脚本拒绝覆盖已存在的远端任务。数据集、checkpoint和历史cache均不清理。

## 论文解释边界

要看SUPPORT是否优于同容量NULL与有效SHUFFLE，不能只看超过原始DSR。若只有普通零专家有增益，应归因通用退回/收缩，不算支持机制成立。额外门控时间和原backbone20epoch要分别列明。

沿用旧Link-MoE门控池和已有90/10监控标记：不是新划分；冻结backbone已见过这些训练标签，不是独立/交叉拟合的stacking证据。冻结host的训练候选推理沿用原门控替换实验的完整训练邻接；不是对每个训练候选重新训练/重新删边计算host embedding。目标删边保证针对缓存结构见证与语义特征，不能泛称全部host训练推理逐候选都已删边。新门控之间此条件一致，最终仍需另行端到端核查。
