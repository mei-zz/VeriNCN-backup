# 代码快照说明

## 目录

```
CODE/
├── runner.py                 # RESP_SET collab runner (M0/RESP_SET/RAW_SET)
├── event_ops.py              # exact ragged event/token construction
├── controller.py             # 9-fit controller
├── server.py                 # 原任务 launch/fetch helper（路径/凭据需改）
├── SOURCE_FREEZE.json        # 原任务源码哈希
└── PAPER_OGBL_COLLAB_20261019/
    ├── runner.py             # 父任务：collab data/NCNC/BUDDY/training
    ├── features.py
    ├── frozen_graph_kernel.py
    ├── frozen_make_graph_tokens.py
    ├── controller.py
    ├── server.py
    ├── PROTOCOL.md
    ├── ASSETS.json
    └── SOURCE_FREEZE.json
```

## 依赖环境

原服务器使用：

- Python 3.11，conda env `mei_env`
- torch 2.8.0+cu128
- torch_geometric 2.5.3
- numba、scipy、scikit-learn、numpy
- Tesla V100 16GB；`/dev/shm` 至少 8GB（当前 collab 协议准备约 3.8GB event bank）

新服务器请固定自己的环境，并在 `SOURCE_FREEZE`/`requirements` 中记录版本。不要假设旧路径存在。

## 重要：路径需要改

`CODE/runner.py` 和父任务代码中的 `PARENT`/`HERE`/`ROOT` 原本指向：

- `/home/ubuntu/DCDLP-main/PAPER_OGBL_COLLAB_20261019`
- `/home/ubuntu/DCDLP-main/L3_RESP_SET_COLLAB100_20261021`

在新服务器上，请把 `PARENT` 指向本快照的 `CODE/PAPER_OGBL_COLLAB_20261019/`（或你重新组织的目录），并把 cache 路径指向新服务器上重新生成的 cache。不要直接复用旧服务器 `/dev/shm` 路径。

## 数据/cache

- `DATASETS/ogbl-collab/collab.zip` 是官方原始数据；`DATASETS/ogbl-collab/README_DATASETS.md` 有说明。
- 父任务 cache（约 500MB）没有复制；请按 `PAPER_OGBL_COLLAB_20261019/PROTOCOL.md` 和 `runner.py` 在新服务器重新生成。
- cache 包含 `keys.npy`、`ix.npy`、`x.npy`、`train.npy`、`negative_seed{0,1,2}.npy`、BUDDY features 等；`offsets.npy`/chunks 通过 `/dev/shm` 链接，需按新环境调整。
- 所有实验仍然 **train/valid only**；不要打开 test，除非有新的 bounded authorization。

## Citation 模型代码

本快照**没有**完整复制 citation 模型代码（`PAPER_THREE_INNOVATIONS_FINAL_20261017/common.py` 及其 `HYPERGRAPH_RESEARCH` 运行时依赖）。原因：依赖树较大，直接复制容易缺失/路径错。

如果要在新服务器跑 citation 实验，两个选择：

1. 从原项目复制完整代码树（推荐，保持依赖一致）：
   `E:/我的资料库/Documents/Downloads/DCDLP-main/PAPER_THREE_INNOVATIONS_FINAL_20261017/`
   加上 `HYPERGRAPH_RESEARCH/` 中对应的运行时；
2. 只复制 `PAPER_THREE_INNOVATIONS_FINAL_20261017/common.py`、`protocol.json`、`run.py` 和所需 runtime，按新路径修改常量。

本快照的 `METHODS/V4_5_manuscript_snapshot.md` 和 `INNOVATION_POINTS.md` 足以定义方法；代码运行请以原项目 + 新服务器为准。

## 安全/完整性

- `server.py` 是原任务的 launch/fetch helper；其中可能包含旧 IP/路径/凭据读取逻辑。**不要原样运行**；在新服务器上重写连接配置，不要把凭据写入快照/日志。
- 不要修改原项目或旧结果；本快照是独立副本。
- 新实验结果单独记录在本文件夹的 `experiments/`（建议新建），不要覆盖 `METHODS/`/`EVIDENCE/` 快照。
