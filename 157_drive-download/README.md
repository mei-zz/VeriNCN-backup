# JSC-NCN v3 快筛

工作区的两个源码版本均保留。根目录是 pilot2 的 v3 源，formal_r1 是修正消融并加强恢复的 r1 源。模型复用服务器 /home/collaborator/jsc_ncn_v2 中的 NCNC 代码、数据和 B0 检查点。迁移到其他机器时设置 JSC_V2_ROOT，并在实际训练目录将 dataset 指向原始数据目录。启动前需有兼容的 PyTorch/CUDA、torch_sparse、scikit-learn 和 PyArrow。

服务器目录为 /home/collaborator/jsc_ncn_v3_20261110。下面是一项完整 r1 的可复现命令，使用新输出目录，避免覆盖旧 fit。

```bash
cd /home/collaborator/jsc_ncn_v3_20261110/formal_r1
PY=/home/zhoulihui/anaconda3/envs/mei_env/bin/python
"$PY" test_v3.py
"$PY" run_v3.py --dataset Pubmed --seed 0 --mode joint --variant graph --epochs 2 --run ../research/runs/replay/Pubmed_v3_s0
```

查看服务器上的当前产物。从已经存在的 run 恢复时使用原配置加 --resume。任何重跑请写独立批次。

```bash
cd /home/collaborator/jsc_ncn_v3_20261110
PY=/home/zhoulihui/anaconda3/envs/mei_env/bin/python
"$PY" research/scripts/query_results.py --dataset PubMed --seed 0 --compare B0 B6 v3 NCNC_continue mlp --metric Hits@100
"$PY" research/scripts/query_results.py --dataset Cora --group cn0 --show-improved-and-regressed
"$PY" research/scripts/query_results.py --run-id Pubmed_v3_s0 --show-marginal-calibration
"$PY" research/scripts/query_results.py --run-id Pubmed_v3_s0 --show-dependency-vs-shuffle
"$PY" research/scripts/query_results.py --run-id Pubmed_v3_s0 --show-schedule
```

验证诊断的主要记录在 research/runs/lr40 和 research/runs/v2_calibration_formal_s0.json。快筛使用 screen2_r1，状态以 registry.jsonl 和 summary.json 为准。formal_r1 的正式模式要求明确提供筛选方案，后台只提交了快速筛选。原定全矩阵留作设计历史。研究笔记和快照在 research，完整运行工件保存在服务器。


## 缺失腿协同校验 LEG-V1

新版本在 `leg_v1`，完整配置、已有对照和假设在 `leg_v1/PROTOCOL.md`。部署路径为 `/home/collaborator/jsc_ncn_v3_20261110/leg_v1`。在该目录可复现一轮完整快筛。指定新的输出目录即可保留历史批次。

```bash
PY=/home/zhoulihui/anaconda3/envs/mei_env/bin/python
"$PY" test_leg.py
"$PY" queue_leg.py --out ../research/runs/leg_v1_replay --workers 2
```

查询现有结果时在项目根目录运行 `"$PY" research/scripts/query_results.py --dataset Cora --seed 1 --compare v3 NCNC_continue anchored independent shuffled no_feedback`。注意比较同为两轮的对应批次，旧原型 v3 分开引用。每个运行的 summary.json 和逐边 parquet 含修正幅度、覆盖，heldout_pair_nll.jsonl 含训练图遮蔽腿校准前后 NLL。

