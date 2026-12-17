# 运行工件 schema

每个批次下以 dataset_variant_sN 命名，registry.jsonl 保存 queued/running/complete/failed、时间、run_id、命令或错误码。summary.json 是完成标记。临时文件或仅存在的日志不计入完成数。旧 v2 档与 v3/r1 分开。

| 工件 | 字段与口径 |
|---|---|
| config_resolved.yaml | JSON 兼容 YAML，dataset、seed、variant、mode、run、epochs、k、aux、retrieval、no_route、base checkpoint/SHA、官方宿主超参、源码 SHA、test_enabled=false。 |
| environment.json / git_commit.txt | GPU、CUDA、PyTorch、Python、系统。Git 记录指原 NCNC pin，V3 源通过 SHA 跟踪。 |
| split_and_graph_hashes.json | 原 train/feature/valid 正负边与原始 Planetoid 数据 hash。按 seed 与冻结 B0 严格相等。 |
| train.jsonl / val.jsonl | epoch、链接损失、合成辅助合并后的损失、头梯度范数、训练秒、验证 Hits20/50/100、ROC-AUC、AP。 |
| train_schedule_events.jsonl | epoch、冻结状态、骨干/预测头是否训练、Adam LR 列表、aux 系数。 |
| seed_and_neg_sampling_hashes.jsonl | epoch、batch、链接轮、目标/负例/可见 TLR 图 hash，恢复 mask seed、恢复图 hash、隐藏边 hash、支撑对数与三种 NLL。 |
| calibration.json | 来源条件校准系数，训练内六个编号 mask 视图的 fit/diagnose、模式、seed/hash、候选数、正例、校准前后均值、Brier、ECE、AP。r1 记录 K=4/8/12 对同一个 2K 池的候选与命中计数，不能当全图召回。 |
| per_edge_val.parquet | edge_hash、u/v、标签、base_logit/logit、CN/K、端点最大度、base_hit/hit。hit 阈值分别来自该模型全验证负池的第 100 高分。off 臂未计算结构候选，CN/K/degree 为 −1。 |
| per_candidate_val_sample.parquet | 在每个结构组内用 edge_hash mod 13=0 的确定性近似均匀抽样。node、rank、缺失侧 role、桥接来源、raw_p、p_cal、幅度和装载、可见支撑边数。采样包含入选候选，筛选前总量在 calibration.json 中另记。 |
| joint_diagnostics.parquet | 每条验证边的 p_mean、cov_mean_abs、μ/独立方差/依赖向量范数。矩是 w 维对角向量摘要。 |
| group_metrics.csv | CN0/CN>0、K<2/K≥2、最大度≤5/>5 的样本/正例数及该全局阈值下的子组命中率。 |
| heldout_pair_nll.jsonl | 训练内未用于校准的遮蔽视图，mask seed、图/隐藏 hash、可见支撑对数、共享边际的 joint/independent/shuffle NLL。仅解释合成干预。 |
| last.ckpt/best.ckpt | 模型、优化器和 Python/NumPy/CPU/CUDA RNG。r1 末轮文件原子提交，best_epoch 指向保留的最佳 checkpoint。最终 r1 另导出 optimizer_state.pt 与 rng_state.pt。 |
| resource_profile.json / summary.json | GPU训练秒、验证推理秒/边数吞吐、PyTorch 峰值、参数、候选配对乘法 FLOPs 上界（不含 NCNC/排序/编码开销）、最佳/末轮、阈值与边覆盖。 |
| run_summary.md / failure_analysis.md | 运行信息及无提升的记录，归因通过对照证据矩阵完成。 |

查询脚本只打开验证与训练内部遮蔽产物。它按批次和方案独立汇总配对差，保留逐 seed 记录。

