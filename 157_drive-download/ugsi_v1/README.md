# UGSI-01 复现与工件索引

服务器工作目录为 `/home/collaborator/jsc_ncn_v3_20261110/ugsi_v1`，Python 使用 `/home/zhoulihui/anaconda3/envs/mei_env/bin/python`，候选提议依赖只读旧 `/home/collaborator/jsc_ncn_v2`。原 B2/B3 检查点和预测通过引用读取。先检查旧矩阵 60/60、无测试标记、CUDA 可用与磁盘余量。新输出目录避免覆盖原运行。

```bash
PY=/home/zhoulihui/anaconda3/envs/mei_env/bin/python
"$PY" test_ugsi.py
"$PY" queue_ugsi.py --out ../research/runs/ugsi_01_replay --workers 2
```

需要用旧数据根目录的 `dataset` 链接。逐 dataset/seed 的共享 .pt 是可恢复的固定候选工件，包含 B0 检查点和源代码 SHA、数据哈希、候选及训练顺序，只含 train/val。每臂的 config.json 固定相同 cache SHA。已有完成臂由队列跳过；未完成臂若有 last.ckpt 从下一个 epoch 恢复，随机种子按 epoch 重置。

- HISTORICAL_EVIDENCE.md 记录旧 B0/B2/B3 的逐边互补、阈值、CN、度和原始 p 方差分组。
- PROTOCOL.md 记录代码审计、两种架构、输入输出、目标、近邻威胁与预登记。
- ugsi-architectures.drawio 是两页可编辑源。
- 每臂 config.json、split_hash.json、batch_hashes.json、environment.json 和 .pt 记录配置及版本。原 NCNC pin 为 `11d597013750da17ce7468e344bec756a7af39a4`。
- curve.jsonl 记录全部训练轮与每轮的梯度、耗时和验证；best.ckpt/last.ckpt 含权重和优化器。
- per_edge_val.parquet 含逐边分数、标签、结构子组和命中；interaction_arrays.npz 含 B2、B3、三类型表示、门权重、分支贡献、候选和原校准 p。以同一行顺序对应逐边表。group_metrics.json 记录 CN 与度数分组。
- summarize_ugsi.py 在服务器项目根目录运行，按同缓存 SHA 验证并生成现有快照、逐边失败样例与关键对照。pAUC 为诊断，预登记主指标仍为 Hits@100。
- 训练秒不含一次性候选准备。缓存推理吞吐不包括 NCNC 候选提取。参数为声明数，部分对照的分支闲置。


同检查点开关另见 FIXED_CHECKPOINT_ABLATIONS.md。可从服务器项目根目录运行 ugsi_v1/ablate_saved.py。该脚本提供所有 LL/LH/HH、目标条件读出、Rel 对相容性条件与新增残差的独立开关复算。
