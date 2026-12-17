# Codex 交接手册（2026-10-19）

> **2026-10-21 L3 update（优先阅读）：L3 已由旧的 33 参数 `r=q−b` additive head 替换为 RESP_SET（结构条件的删除响应集合编码器，1,169 参数）。本手册中所有“L3 = neighborhood context contrast / 33-param”段落均为历史；当前 L3 定义、CiteSeer 证据、三审结论和正在跑的 ogbl-collab 9-fit 实验见 `L3_RESP_SET_UPDATE.md`。**
>
> 目标：让 Codex 在不重复已有实验、不违反测试授权、不夸大结论的前提下，快速确定最终创新点、补齐必要实验，并进入论文写作。
>
> 本手册中的 L1/L2/L3 与论文中的 I1/I2/I3 一一对应：
> - **L1 = I1 = R-HSPE**（candidate incident-hyperedge-pair rank encoding）
> - **L2 = I2 = DSR**（R/G/P structural residual experts + candidate router）
> - **L3 = I3 = neighborhood context contrast**（cross-minus-self semantic residual）

---

## 0. 一页结论

### 0.1 当前状态

- 阶段：**EXPERIMENT_SUPPLEMENTATION_AND_INNOVATION_STRENGTHENING**；V4.5 是工作稿，不是终稿。
- 已有：formal 5-epoch test、authorized 20-epoch reused-test、210 个 20-epoch validation、60 个 capacity controls、30 个 BUDDY、LPFormer、CN/AA/RA、NCN transfer、SEAL pilot、I1 attribution、Link-MoE router swap。
- 数据/代码：本地 `E:/我的资料库/Documents/Downloads/DCDLP-main`；归档 `E:/Z/论文与实验完整总结_20261017` 与 `E:/Z/后续实验结果_20261018`；服务器 `/home/ubuntu/DCDLP-main`。
- 当前没有正在运行的训练任务。

### 0.2 三个模块的判定

| 模块 | 当前证据 | 能否作为主创新 | 建议 |
|---|---|---|---|
| **L3 / I3** | 5-epoch test 对 D_COS +0.010823/+0.010959/+0.018167；20-epoch test 对 D_COS +0.013252/+0.006743/+0.010162（10/10，Holm 0.0410）；matched semantic controls 全胜；NCN transfer +0.0501/+0.0189/+0.0414；仅 33 参数 | **可以，且是最强** | 作为论文核心；不需要新实验 |
| **L1 / I1** | 20-epoch full−count +0.003163/+0.000461/+0.000054，全部 CI 跨 0；5-epoch −0.002137/−0.002953/−0.009247（PubMed/CiteSeer query CI 排除 0）；Cora T=0 −0.0305 / T>0 +0.0171；T>0 内部无 rank 多样性剂量反应 | **不能作为性能创新** | 降级为 representation/analysis；或做 targeted gate 实验（高风险） |
| **L2 / I2** | DSR_JOINT > FIXED：PubMed +0.007920、CiteSeer +0.031251（10/10，Holm 0.0352）；Cora −0.001835（n.s.）；但 balanced Link-MoE-style gate 在 Cora +0.030895（10/10）、PubMed +0.004242（9/10）、CiteSeer −0.000469（n.s.） | **不能作为 routing novelty/necessity** | 降级为 joint residual-fusion 架构；或替换 router；必须披露 Link-MoE |

### 0.3 最快可投稿路线（推荐）

**Route A：L3-centric paper。** 保留现有 frozen model 和全部实验；L1/L2 作为“explicitly specified architecture components”，诚实报告 negative/conditional ablations；论文核心是 L3 的 lightweight cross-minus-self context contrast + 结构 residual host。**不需要新训练/test**，只需写作、图表、参考文献、reproducibility。

如果必须保留三个 named innovations，走 **Route C**：做两个 targeted validation-only 实验（L1 zero-token/high-diversity gate；L2 final fusion comparison）。可行但高风险；详见第 6 节。

---

## 1. 路径、环境与运行方式

### 1.1 本地路径

| 路径 | 内容 |
|---|---|
| `E:/我的资料库/Documents/Downloads/DCDLP-main` | 真实代码/数据/实验任务；本地 git |
| `E:/Z/论文与实验完整总结_20261017` | 原始冻结归档（不要修改） |
| `E:/Z/后续实验结果_20261018` | 汇总结果归档（01–14） |
| `E:/Z/实验阶段总结与新Agent交接_20261018` | 上一版 handoff（背景） |
| `E:/Z/CODEX_HANDOFF_20261019` | 本交接包 |
| `E:/Z/v35a_ssh.py` | SSH exec 辅助脚本 |
| `E:/Z/ssh_put.py` / `E:/Z/ssh_get.py` | SFTP 上传/下载辅助脚本 |
| `E:/我的资料库/Documents/Downloads/DCDLP-main/.env` | 服务器 ip/user/psw/python_env；**不得打印/复制到交付物** |

### 1.2 服务器

- 主机：`ubuntu-ProLiant-DL380-Gen9`；GPU：Tesla V100-PCIE-16GB。
- 代码：`/home/ubuntu/DCDLP-main`（无 git）。
- Python：`/home/ubuntu/anaconda3/envs/mei_env/bin/python`（torch 2.8.0+cu128，PyG 2.5.3）。
- 磁盘：约 2.6 GiB 空闲；**不要复制大 cache/checkpoint**；PubMed 全量 feature cache 很大。
- 关键任务目录：
  - `/home/ubuntu/DCDLP-main/BUDGET20_20261017/`
  - `/home/ubuntu/DCDLP-main/CAP20_20261017/`
  - `/home/ubuntu/DCDLP-main/TEST20_20261018/`
  - `/home/ubuntu/DCDLP-main/CLASSICAL_TEST_20261018/`
  - `/home/ubuntu/DCDLP-main/PAPER_BUDDY_BASELINE_20261018/`
  - `/home/ubuntu/DCDLP-main/PAPER_SEAL_BASELINE_20261018/`
  - `/home/ubuntu/DCDLP-main/I1_ATTRIBUTION_20261018/`
  - `/home/ubuntu/DCDLP-main/LINKMOE_ROUTING_20261018/`
- 服务器保留全部 checkpoint；本地只保留结果 JSON、评分 NPZ、协议和报告。

### 1.3 SSH 用法（不要打印凭据）

`E:/Z/v35a_ssh.py` 从 `.env` 读取连接信息；支持：
```bash
cd E:/Z
python v35a_ssh.py exec cmd.txt          # cmd.txt 里放远端 shell 命令
MSYS_NO_PATHCONV=1 python ssh_put.py "/home/ubuntu/DCDLP-main/TASK" "E:/local/file.py"
MSYS_NO_PATHCONV=1 python ssh_get.py "/home/ubuntu/DCDLP-main/TASK" "SUMMARY.md" "E:/local/SUMMARY.md"
```
注意：
- 远端路径要加 `MSYS_NO_PATHCONV=1`，否则 Git Bash 会把 `/home/...` 转成 Windows 路径。
- `v35a_ssh.py exec` 的长命令/引号在 Windows 上容易解析失败，**优先把命令写入 `cmd.txt`**。
- `ssh_put.py` 使用 SFTP chdir + basename；不要传完整远端路径给 `put`（会触发 Windows 反斜杠问题）。

### 1.4 远端训练/评测的通用模式

```bash
cd /home/ubuntu/DCDLP-main
mkdir -p TASK/logs
setsid nohup /home/ubuntu/anaconda3/envs/mei_env/bin/python -u TASK/runner.py ... \
  > TASK/logs/run.log 2>&1 < /dev/null &
echo $! > TASK/logs/run.pid
```
- 启动后只检查一次 `ps`/日志；不要长时间前台监控。
- 任务完成后用 `ssh_get.py` 取回 `SUMMARY.md`/`result.json`；大 NPZ 留在服务器。
- 写结果前先检查 `pgrep -f '[r]unner.py'`，避免读到正在写的 NPZ。

### 1.5 测试授权（硬约束）

- 5-epoch test：原始冻结 formal test；已用完，是主表。
- 20-epoch test：用户单独授权的 270 个预声明 checkpoint；test 复用，不是新盲测。
- **任何新的 test 评分都需要用户新的、明确的、有界的授权**。不要在 Codex 中自行打开 test。
- validation-only 实验可以直接做；不要用 test 结果选模型/超参。

---

## 2. 方法定义（写论文时必须准确）

### 2.1 Host

- Host：NCNC。
- 结构/语义模块都以 residual 形式加到 host logit 上；zero-initialized residual heads 使初始模型等于 host。
- 正式实验：canonical split，10 seeds（0–9），1 positive + 20 fixed negatives per query；MRR primary，Hits@10/20、CE、AUC、AP secondary。

### 2.2 L1 / I1：R-HSPE

- 从训练图构造 raw-star hypergraph：每个训练顶点 c 的 incident star 是一条 hyperedge；保留 center identity。
- 对 candidate (u,v)，在 target edge 删除后枚举 incident hyperedge pairs，形成 token multiset；token 含 rank/size 等 6 维描述。
- 共享 token map、mean/max pooling、count channels → 18 维 context → 75 参数 residual head。
- **零 token 行为**：T=0 时 mean/max 为 0，log1p(T)/log1p(S) 通道为 0；R 分支输出 head bias。
- Count replacement（COUNT_CONTEXT）：75 参数 MLP，输入是训练集标准化的 `log1p(T), log1p(S)`；router/expert slots/context 不变。它是 L1 的关键 control。
- 注意：R-HSPE 是 training-derived raw-star construction，不是独立 native hypergraph observation；写论文时不要过度声称“hypergraph learning”。

### 2.3 L2 / I2：DSR

- 三个 75 参数 expert：
  - R = R-HSPE residual；
  - G = GRAPH / projected-neighborhood overlap；
  - P = PBD / path-branch dispersion（P3/P4）。
- 6 维 symmetric candidate context：`log1p(R token count)`, `log1p(support)`, `log1p(P3)`, `log1p(P4)`, `log1p(deg_u+deg_v)`, `log1p(|deg_u-deg_v|)`；target-masked。
- Router：`Linear(6,8) → ReLU → Linear(8,3) → softmax`，83 参数；zero-init 使初始权重 1/3。
- 无 context head 时 DSR 增加 308 参数；完整模型（+L3）增加 341 参数。
- 关键 controls：FIXED（1/3）、GLOBAL（3 个 global logits）、ROUTER_SHUFFLE（83 参数，context 在 degree/GRAPH/P3/P4 strata 内置换）、GLOBAL_CAP（83 参数，zero context）。
- **不要**把 DSR 写成“novel routing mechanism”。V4.5 已将其定位为 concrete fusion architecture；Link-MoE 实验进一步削弱 routing 必要性。

### 2.4 L3 / I3：neighborhood context contrast

- 归一化 endpoint 特征 `x̄_u`；target-deleted neighbor context `c_u`。
- 直接 cosine `c_uv = x̄_uᵀ x̄_v`。
- cross-context affinity `q_uv = c_uᵀ c_v`；self-context affinity `b_uv = (c_uᵀ x̄_u + c_vᵀ x̄_v)/2`。
- 对比 `r_uv = q_uv − b_uv`；与 direct cosine 一起进入 33 参数 head。
- 空/零邻居 context 设为 0。
- Matched semantic controls：cosine-only、neighbor mean、uncentered cross、shuffled contrast、self-affinity、raw-cross 等；L3 对 D_COS 和这些 controls 的 test/validation 结果是最强证据。
- 注意：q/b/cosine 是常见组件；论文的 evaluated distinction 是 **fixed cross-minus-self residual + integration with structural host**，不是“首次提出 bilinear comparison”。

---

## 3. 已完成实验全景

### 3.1 Master ledger

| ID | 实验 | 规模 | split | test | 关键结果 | 证据 |
|---|---|---|---:|---|---|---|
| E1 | Formal 5-epoch test | 630 trainings / 510 test scores | canonical | 5-epoch frozen | complete 0.735255/0.901430/0.885437；vs DSR +0.046160/+0.032202/+0.052503，10/10，Holm 0.035156 | `PAPER_THREE_INNOVATIONS_FINAL_20261017`；V4.5 Table 3 |
| E2 | 20-epoch validation (BUDGET20) | 210 runs (7 arms × 3 ds × 10 seeds) | canonical | none | complete 0.822200/0.944141/0.917796；vs DSR +0.034880/+0.007711/+0.029313（10/10, Holm 0.0293）；vs count +0.003163/+0.000461/+0.000054（n.s.） | `E:/Z/后续实验结果_20261018/01_BUDGET20_20epoch_validation` |
| E3 | CAP20 capacity routing | 60 runs | canonical | none (later scored in E4) | full−shuffle +0.003251/+0.001062/+0.002442（n.s.）；full−global_cap +0.003700/+0.002563/+0.008103（n.s.） | `02_CAP20_capacity_routing` |
| E4 | 20-epoch test | 270 checkpoints | canonical | 20-epoch reused | complete 0.815154/0.941374/0.912040；vs DSR +0.017844/+0.009097/+0.026791（Cora Holm 0.0547）；vs D_COS +0.013252/+0.006743/+0.010162（10/10, Holm 0.0410）；vs count n.s. | `03_TEST20_20epoch_test`；V4.5 Tables 5/8 |
| E5 | Joint L1×L2 factorial | 30 runs | canonical | none | A−D +0.002108/+0.002584/+0.007708（6/10, 9/10, 9/10；Holm 0.582/0.029/0.029）；interaction CIs cross 0 | `11_REVIEWER_DRIVEN_COMPLETION_20261018` |
| E6 | BUDDY baseline | 30 training runs / 60 test scores (20/100 epoch) | canonical | 20/100 test | BUDDY20 test 0.835791/0.908982/0.878824；BUDDY100 0.819520/0.893747/0.876624 | `09_BUDDY_BASELINE_20261018` |
| E7 | LPFormer 100 | external reference | canonical | 100 test | 0.753097/0.906113/0.852296 | `05_paper_analysis`, `06_V4_2` |
| E8 | CN/AA/RA | deterministic | canonical | test | 0.468820/0.481154/0.480205；0.344143/0.345482/0.345369；0.401002/0.402467/0.402467 | `04_CLASSICAL_TEST_CN_AA_RA` |
| E9 | SEAL pilot | 30 runs | canonical | none | 0.718989/0.886676/0.658587；non-official recipe | `12_SEAL_PILOT_20261018` |
| E10 | L1 rank/count attribution | 0 training | canonical | none | 20 ep +0.003163/+0.000461/+0.000054（n.s.）；5 ep −0.002137/−0.002953/−0.009247；Cora T=0 −0.0305 / T>0 +0.0171 | `13_I1_ATTRIBUTION_20261018` |
| E11 | Link-MoE router swap | 30 base seeds; 13 arms on Cora/CiteSeer, 9 on PubMed | canonical | none | DSR_JOINT > fixed on PubMed/CiteSeer；balanced Link-MoE gate beats DSR on Cora/PubMed, ties CiteSeer；10× gate collapses | `14_LINKMOE_ROUTING_20261018` |
| E12 | NCN transfer | 4 arms × 3 ds × 10 seeds | validation | none | NCN+DSR+context 0.723504/0.910096/0.886285 | V4.5 Table 12 |
| E13 | L3 semantic controls | formal + follow-up | canonical | test/val | D_COS, neighbor mean, uncentered, shuffled, self, raw-cross；L3 wins | V4.5 Tables 3/10 |
| E14 | Efficiency | isolated inference | canonical | none | context adds 3.2%/2.3%/5.1% latency；params 830,553/591,705/1,477,977 | V4.5 §7.5 |
| E15 | V4.5 manuscript | working draft | — | — | 3 modules, claims narrowed; references/figures incomplete | `11_REVIEWER_DRIVEN_COMPLETION_20261018/paper_v4_5` |

### 3.2 Formal 5-epoch test（主表）

Complete model: **0.735255 / 0.901430 / 0.885437** (Cora/PubMed/CiteSeer).

Predeclared contrasts (V4.5 Table 3/4):
- Complete − DSR: **+0.046160 / +0.032202 / +0.052503**, 10/10 on all, Holm **0.035156**.
- Complete − DSR+cosine (D_COS): **+0.010823 / +0.010959 / +0.018167**, 9/10, 10/10, 10/10; Holm 0.035156.
- Complete − Neighbor mean: +0.021609 / +0.019036 / +0.029924, 10/10.
- Complete − Uncentered cross: +0.013103 / +0.012351 / +0.023752, 8/10/10/10.
- Complete − Shuffled contrast: +0.021831 / +0.013736 / +0.019832, 10/10.
- R-HSPE+context − R-HSPE+cosine: +0.007169 / +0.012989 / +0.015763, 7/10/10/10.

Important adverse result: **NCNC+context 0.889499 > complete 0.885437 on CiteSeer at 5 epochs**; no-cosine PubMed 0.901734 > complete 0.901430; LPFormer > complete on Cora/PubMed at 5 epochs. These are in V4.5 and must be retained.

### 3.3 20-epoch test（separately authorized reuse）

Complete: **0.815154 / 0.941374 / 0.912040**; 20−5 +0.079899/+0.039944/+0.026603 (10/10, Holm 0.0293).

Contrasts:
- vs DSR: +0.017844/+0.009097/+0.026791 (9/10, 10/10, 10/10; Holm 0.0547/0.0410/0.0410).
- vs D_COS: +0.013252/+0.006743/+0.010162 (10/10, Holm 0.0410).
- vs count: −0.000229/+0.000329/+0.001185 (n.s., Holm 1.0).
- vs fixed: +0.001656/+0.001169/+0.008129 (5/10, 8/10, 9/10; Holm 1.0/0.195/0.0547).
- vs router shuffle: +0.004134/+0.000683/−0.000172 (8/10, 9/10, 5/10; Holm 0.734/0.195/1.0).
- vs global cap: +0.000001/+0.002233/+0.009778 (5/10, 9/10, 9/10; Holm 1.0/0.0645/0.0547).
- vs N_CONTEXT: +0.005704/+0.009927/+0.014048 (8/10, 10/10, 10/10; Holm 1.0/0.0410/0.0410).

Boundary: 20-epoch negatives are a **fixed-candidate-pool extension** (first 5 epochs frozen; epochs 6–20 resampled from the frozen 5-epoch pool), not native 20-epoch resampling. Test is reused, not a fresh blind holdout.

### 3.4 BUDGET20 20-epoch validation

Complete: **0.822200 / 0.944141 / 0.917796**; 5-epoch 0.734278/0.907353/0.886435.

- vs DSR: +0.034880/+0.007711/+0.029313 (10/10, Holm 0.0293).
- vs D_COS: +0.013159/+0.005235/+0.011337 (10/10, 9/10, 8/10; Holm 0.0293/0.0293/0.082).
- vs fixed: +0.004877/+0.002300/+0.008762 (7/10, 10/10, 10/10; Holm 0.283/0.0293/0.0293).
- vs count: +0.003163/+0.000461/+0.000054 (n.s., Holm 1.0).
- vs N_CONTEXT: +0.017122/+0.010669/+0.026630 (7/10, 10/10, 10/10; Cora Holm 0.283; PubMed/CiteSeer 0.0293).

### 3.5 Capacity controls（CAP20）

- full − ROUTER_SHUFFLE: +0.003251/+0.001062/+0.002442 (7/10,7/10,6/10; Holm 0.102/0.199/0.223).
- full − GLOBAL_CAP: +0.003700/+0.002563/+0.008103 (7/10,8/10,9/10; Holm 0.223/0.059/0.059).
- No capacity-matched routing contrast is Holm-significant. DSR is a **concrete fusion architecture**, not a demonstrated routing mechanism.

### 3.6 Joint L1×L2 factorial（20-epoch validation）

- A (R+routing+I3) 0.822200/0.944141/0.917796.
- D (count+fixed+I3) 0.820093/0.941557/0.910088.
- A−D +0.002108/+0.002584/+0.007708; wins 6/10, 9/10, 9/10; Holm 0.582/0.029/0.029.
- Interaction A−B−C+D 0.005932/0.000177/0.001108; all CIs include 0.
- Interpretation: conditional structural value on PubMed/CiteSeer; not independent token/routing necessity.

### 3.7 External baselines

- BUDDY20 test 0.835791/0.908982/0.878824; BUDDY100 0.819520/0.893747/0.876624.
  - Complete 20-epoch is **below BUDDY20 on Cora**, above on PubMed/CiteSeer. Report this adverse result.
- LPFormer100 test 0.753097/0.906113/0.852296; complete 20-epoch above all three, but budget/PPR/masking differ; not equal-compute.
- CN/AA/RA test: known above; far below complete; deterministic, no seed SD; CE is raw-score.
- SEAL pilot: 0.718989/0.886676/0.658587; non-official, validation-only, **does not support SEAL performance conclusions**; appendix/engineering record only.

### 3.8 I1 attribution（zero training）

- 20-epoch full−count: +0.003163/+0.000461/+0.000054; all query bootstrap CIs include 0; BUDGET20 seed-paired Holm 1.0; per-query pos/neg/tie 57/66/140, 149/138/1929, 27/27/173.
- 5-epoch: −0.002137/−0.002953/−0.009247; PubMed/CiteSeer query bootstrap CI excludes 0; pos/neg/tie 43/49/171, 271/300/1645, 24/42/161; non-tied count replacement wins more queries on all three.
- Cora T=0 (n=77) −0.0305; T>0 (n=186) +0.0171; Cora-only, exploratory; T=0 count branch standardized log1p counts are nonzero at zero, so not a pure no-information comparison.
- Among T>0, rank-diversity association vanishes (Cora rho 0.30→0.06; PubMed 0.09→−0.02).
- Claim: no general increment; do not claim L1 performance necessity.

### 3.9 Link-MoE router swap（latest）

Final MRR (10 seeds, validation-only, frozen B3 host+R/G/P):

| Arm | Cora | PubMed | CiteSeer |
|---|---:|---:|---:|
| DSR_JOINT | 0.787320 | 0.936430 | 0.888483 |
| FIXED | 0.789156 | 0.928510 | 0.857232 |
| DSR_POSTHOC_BAL（6 维 context） | 0.800006 | — | 0.864352 |
| LM_GATE_S_BAL（rich inputs, small） | 0.810077 | — | 0.880153 |
| LM_GATE_W_BAL（rich inputs, wide） | **0.818216** | **0.940672** | **0.888015** |
| LM_GATE_W（Link-MoE 10× neg） | 0.785942 | 0.926641 | 0.859543 |

Key contrasts:
- DSR_JOINT − FIXED: Cora −0.001835 (4/10, p=0.4785); PubMed +0.007920 (10/10, Holm 0.0352); CiteSeer +0.031251 (10/10, Holm 0.0352).
- LM_GATE_W_BAL − DSR_JOINT: Cora +0.030895 (10/10); PubMed +0.004242 (9/10); CiteSeer −0.000469 (6/10, n.s.). Secondary/exploratory.
- 10× LM_GATE_W − DSR_JOINT: PubMed −0.009789 (0/10, Holm 0.0352); CiteSeer −0.028941 (1/10, Holm 0.0586).
- DSR_POSTHOC_BAL − DSR_JOINT: Cora +0.012685 (10/10); CiteSeer −0.024132 (0/10).
- LM_GATE_W_BAL − DSR_POSTHOC_BAL: Cora +0.018210 (9/10); CiteSeer +0.023663 (10/10).

Attribution:
- 10× negative loss (Link-MoE recipe) collapses to G/P and is ≈ FIXED on all datasets.
- Balanced loss is necessary for the gate to work.
- Rich inputs matter: 6-coordinate DSR context is insufficient on CiteSeer; wide gate needed to match DSR_JOINT.
- Capacity helps but is not the only factor (small balanced gate already beats DSR on Cora).
- DSR_JOINT router itself is diverse (entropy ≈1.00/0.93/0.54), not collapsed; expert residuals are highly correlated (R-G 0.78–0.97).
- Conclusion: **DSR router is not uniquely necessary; L2 should be framed as a specific joint residual-fusion architecture, not a routing innovation.** Disclose Link-MoE overlap.

### 3.10 Efficiency

- Context head adds ~3.2%/2.3%/5.1% isolated validation inference latency on Cora/PubMed/CiteSeer.
- Parameters: 830,553 / 591,705 / 1,477,977 declared (host-dependent).
- These are declared counts, not equal active capacity; cache/preprocessing costs separate.

---

## 4. 证据判定与创新点

### 4.1 L3 / I3 — keep

Why it survives:
1. Formal 5-epoch test: complete > DSR 10/10; complete > D_COS 9/10, 10/10, 10/10; complete > neighbor mean/uncentered/shuffled 8–10/10.
2. 20-epoch test: complete > D_COS 10/10, Holm 0.0410; complete > N_CONTEXT significant on PubMed/CiteSeer.
3. Matched semantic controls isolate cross-minus-self: D_COS, neighbor mean, uncentered cross, shuffled contrast, self-affinity, raw-cross.
4. NCN host transfer: NCN+DSR→+context +0.050147/+0.018873/+0.041418 on validation.
5. Only 33 parameters; small incremental cost.

Caveats to report:
- At 5 epochs on CiteSeer, NCNC+context (0.889499) > complete (0.885437).
- At 20 epochs, complete > D_COS on CiteSeer is +0.010162 (10/10, Holm 0.0410), but complete − N_CONTEXT on Cora is +0.005704 (8/10, Holm 1.0), not significant.
- LPFormer has lower Cora CE; CE conventions differ.
- q/b/cosine are common components; novelty is the fixed cross-minus-self residual + integration, not the ingredients.

### 4.2 L1 / I1 — cannot be a performance innovation as-is

Evidence:
- 20-epoch full−count +0.003163/+0.000461/+0.000054, all CIs include 0, Holm 1.0.
- 5-epoch negative on PubMed/CiteSeer; count replacement wins more non-tied queries on all three.
- Cora T=0 negative / T>0 positive; T>0 internal rank diversity has no dose response.
- Historical count-channel removal decreases MRR (0.003889/0.008123/0.002367) but the full token vs count replacement is null/negative; these are different comparisons.

Options:
- **A (recommended):** demote L1 to a representation/analysis contribution: candidate-specific hyperedge-pair encoding, zero-token behavior, rank-token analysis, count replacement negative ablation. Do not call it a performance innovation.
- **B (targeted fix):** add a zero-token fallback/gate or a high-rank-diversity emphasis, train validation-only, compare full vs count vs fallback. Success criterion: positive on ≥2 datasets with paired CI excluding 0 and a mechanism-consistent subgroup; stop if no gain. If adopted, a new test pass requires authorization.
- **C (drop):** remove L1 from the headline; keep it as an architecture component/appendix.

Do not:
- Claim “full token improves MRR.”
- Claim “count replacement proves no token information.”
- Claim Cora T=0/T>0 generalizes.

### 4.3 L2 / I2 — cannot be a routing novelty/necessity

Evidence:
- DSR_JOINT > FIXED on PubMed/CiteSeer (10/10, Holm 0.0352), Cora null.
- Capacity-matched routers n.s.; fixed/global/shuffled competitive.
- Link-MoE 10× gate collapses and is worse; balanced Link-MoE-style gate matches/beats DSR.
- DSR_JOINT router is diverse, but its gain is reproducible/beat by a post-hoc rich-input gate; joint training is not uniquely necessary.
- Expert residuals highly correlated; mixture complementarity limited.

Options:
- **A (recommended):** frame L2 as a specific joint residual-fusion architecture; router is a low-parameter design choice; report DSR_JOINT > fixed on PubMed/CiteSeer, Cora null; disclose Link-MoE and balanced gate. No new experiments.
- **B (final fusion decision):** run the missing PubMed ablations (`DSR_POSTHOC_BAL`, `LM_GATE_S_BAL`) and maybe an end-to-end balanced gate; if adopting the balanced gate, require new training + bounded test authorization. This changes the model and weakens the “DSR” identity.
- **C (drop router from headline):** present R/G/P residual fusion + L3 as the architecture; router is an implementation detail.

Do not:
- Claim “candidate routing is our novelty.”
- Claim “DSR router is necessary/superior to prior-art gating.”
- Claim “Link-MoE is weaker” from the non-official pilot.

### 4.4 Overall innovation framing

The evidence supports **one strong module (L3) + a concrete structural residual architecture**. L1 and L2 are not independently validated performance mechanisms. The paper should either:
- **Route A (recommended):** L3-centric; L1/L2 as architecture components with honest ablations.
- **Route B:** two-innovation: L3 + L1 as representation/analysis (not performance); L2 architecture.
- **Route C:** three-innovation with targeted new experiments; high risk.
- **Route D (not recommended):** performance-centric adoption of the balanced Link-MoE-style gate; requires new end-to-end training/test and prior-art disclosure.

---

## 5. 最终创新点路线（决策矩阵）

| Route | Headline | New experiments | Test needed | Risk | Time | Recommendation |
|---|---|---|---|---|---|---|
| A | L3-centric: lightweight neighborhood context contrast within a structural residual host | none | none (existing 5/20 test) | low | days–weeks (writing) | **Recommended** |
| B | L3 + L1 representation/analysis; L2 architecture | none | none | low–medium | weeks | Good if three sections needed |
| C | Three innovations: L1 fix + L2 final fusion | L1 zero-token/high-diversity; L2 PubMed ablations/end-to-end | new bounded test if model changes | high | 2–6 weeks | Only if three innovations mandatory |
| D | Performance-centric: balanced Link-MoE-style gate + L3 | new end-to-end training; new test | yes | high; prior-art | weeks | Not recommended |

**Recommendation:** Start with Route A. If the target venue/reviewer requires three named innovations, move to Route C only after a short validation-only gate: L1 targeted experiment must show a positive, mechanism-consistent gain on ≥2 datasets; otherwise keep Route A/B. Do not spend time on a new routing mechanism; Link-MoE overlap is direct.

---

## 6. 剩余实验 backlog（P0/P1/P2）

### P0 — 先做决策，不要先跑实验

**P0-1. 写一页 decision memo（0 compute）**
- 选择 Route A/B/C/D；写明目标期刊/时间预算；列出必须保留的 adverse results。
- 产出：`DECISION_MEMO.md`，由用户确认后再执行。

**P0-2. 环境/数据 smoke check（0 training）**
- 验证本地/服务器路径、conda env、canonical split、checkpoint/结果可读。
- 不要打开 test；只读 validation/results。
- 产出：`ENV_CHECK.md`。

### P0-A — Route A（L3-centric，推荐）

**无需新训练/test。** 剩余工作：
1. 从 V4.5 生成 V5：标题/摘要/贡献改为 L3-centric；L1/L2 降级为 architecture components。
2. 完成 Tables 1–11、Figures 1–7 的最终版；补 references/BibTeX、表号、图注。
3. 补 reproducibility/data availability：canonical split、source hashes、seeds、checkpoints on server、test reuse disclosure。
4. 写 limitations：5-epoch short budget；20-epoch fixed-pool reuse；3 citation graphs；seed = optimization repeats；L1 null; L2 router replaceable; BUDDY20 Cora; LPFormer budget mismatch; SEAL pilot non-official.
5. 可选：把 I1 attribution 和 Link-MoE router swap 放入 supplementary；主文只用一段 limitation。

**Stop rule:** 如果写作中发现某个 claim 需要新实验，先记录到 `OPEN_QUESTIONS.md`，不要临时启动训练。

### P0-B — Route B（L3 + L1 representation/analysis）

**无需新训练。** 但与 Route A 的写作不同：
- L1 的 contribution 写成“candidate-specific hyperedge-pair encoding + zero-token/rank analysis”，不是性能提升。
- 主文保留 count replacement negative ablation；把 Cora T=0/T>0 作为 exploratory diagnostic。
- 不要用 L1 作为标题/摘要的核心；核心仍是 L3。
- 产出：V5B manuscript + supplementary L1 analysis.

### P0-C — Route C（three innovations，targeted experiments）

#### C1. L1 zero-token / high-diversity gate（validation-only）

**Question:** 能否让 full token 在 T=0 子组不劣于 count，并在 T>0/高 rank 多样性子组获得稳定正增量？

**Design（建议，需用户确认）：**
- 在 R-HSPE residual 前加一个 **T=0 gate/fallback**：T=0 时 residual=0 或走 count-only 子分支；T>0 时保留 full token。
- 或加一个 **token-presence × rank-diversity** 的小 gate（参数 ≤ 20）。
- 训练 5 epochs（先 validation-only），3 datasets × 10 seeds；arms: full, count, fallback/gate, fixed.
- 评估：整体 MRR；T=0/T>0 分层；rank 多样性四分位；paired seed tests + Holm.
- 成功标准：≥2 datasets 的 overall full/gate > count，paired CI 排除 0；T=0 不再显著负；T>0 子组正增量可复现。
- 停止规则：如果 5-epoch validation 在 ≥2 datasets 没有正增量，停止，不进入 20-epoch/test。
- 成本：30–60 个 5-epoch fits；约 1–2 天（服务器）。
- 如果成功且要写入主表：需要新的 bounded test 授权；否则只能作为 validation-only appendix。

#### C2. L2 final fusion comparison（validation-only，post-hoc）

**Question:** 在 3 个数据集上，DSR router、6-coord balanced router、rich-input balanced gate 三者谁是最终 fusion？

**Design：**
- 补 PubMed 的 `DSR_POSTHOC_BAL` 和 `LM_GATE_S_BAL`（Cora/CiteSeer 已有）。
- 可选：加 `LM_GATE_W_BAL` 的 **capacity-matched** 版本（hidden 4/8），确认 capacity 归因。
- 10 seeds，validation-only；同一 frozen B3 experts；同一 gate pool。
- 成功/决策标准：
  - 若 balanced rich gate 在 ≥2 datasets ≥ DSR_JOINT 且 Cora/PubMed 显著，考虑把最终 fusion 换成 balanced gate；但这需要新的 end-to-end 训练 + bounded test。
  - 若 DSR_JOINT 在 PubMed/CiteSeer 仍最好，保留 DSR router，但只作为 architecture component；披露 Link-MoE。
- 成本：PubMed 10 seeds × 2–3 arms，约 15–30 分钟（post-hoc）；若 end-to-end 新模型，另需 30 fits + test 授权。
- 停止规则：不要在 post-hoc 结果上直接改主表；任何新模型都要新的 test 授权。

#### C3. L2 “routing-specific” claim（不推荐）

- 需要一个 DSR 变体在 **capacity/input-matched** 条件下显著超过 Link-MoE-style gate；当前证据相反（balanced gate 更好）。
- 不建议投入；Link-MoE 重叠直接，且 6-coord context 在 CiteSeer 明显不足。

### P1 — 如果 Route A/B，仍建议补的稳健性/写作实验

1. **Native 20-epoch resampling**（reviewer risk）：重建 6–20 epoch 负采样和 feature cache；3 datasets × 10 seeds × 1–2 arms；validation-only。成本高（PubMed cache 大），只有在 reviewer 明确要求时做。当前 20-epoch 是 fixed-candidate-pool extension，必须如实标注。
2. **NCN test**（如果需要外部 host 证据）：当前 NCN 只有 validation；test 需要新授权。成本 30 fits + test。
3. **Efficiency**：已有 isolated inference；补 cached preprocessing/cache size 表；不要用 concurrent wall time 冒充 latency。
4. **Figures/tables**：5/20 epoch 主表、contrast 表、external baselines、semantic controls、NCN transfer、efficiency；图 3/4/7 需要最终版。
5. **References/BibTeX**：NCN/NCNC、SEAL、BUDDY、Link-MoE、LPFormer、feature heterophily、hypergraph/set encoding、classical heuristics；用 DOI/NeurIPS/ICLR 记录核对。
6. **Supplementary**：I1 attribution、Link-MoE router swap、SEAL pilot、historical R-HSPE ablations、per-seed tables。

### P2 — Optional / only if required

- Official-config SEAL 20-epoch gate (lr 1e-4, max_dist 4, max_nodes None, 100 epochs, official protocol) — only if target journal requires SEAL; ~2 h diagnostic + ~10 h full; test requires authorization.
- Neo-GNN/ELPH baseline — new external baseline; validation-only first.
- Full Link-MoE reproduction (10 experts + HeaRT) — not feasible/necessary; current router-swap is the closest decisive comparison.
- New datasets (ogbl-collab/ppa) — new split/data; not recommended for the current paper.

---

## 7. 论文写作方案（V5）

### 7.1 Title/abstract options

**Route A title:**
- “Neighborhood Context Contrast for Link Prediction on Citation Graphs”
- “A Structural Residual Host with Cross-Minus-Self Neighborhood Context for Link Prediction”

Avoid “mixture of experts”, “novel routing”, “hypergraph learning” in the title.

**Abstract structure:**
1. Problem: endpoint similarity alone does not describe compatibility with local neighborhoods.
2. Method: structural residual host (R-HSPE/DSR) + 33-param cross-minus-self context contrast.
3. Results: 5-epoch frozen test 0.7353/0.9014/0.8854; 20-epoch reused test 0.8152/0.9414/0.9120; vs D_COS 10/10, Holm 0.0410; external baselines.
4. Boundaries: count replacement similar; routing controls n.s.; BUDDY20 Cora stronger; 20-epoch fixed-pool/reuse.
5. Conclusion: lightweight context contrast is the supported contribution; structural encoding/router remain architecture choices.

### 7.2 Contributions（Route A）

1. **Lightweight context contrast**: a fixed cross-minus-self neighborhood residual (33 params) that improves a strong structural host on three citation graphs at two budgets, with matched semantic controls and NCN transfer.
2. **Explicit structural residual host**: R-HSPE/DSR as a concrete, reproducible architecture; count replacement and routing controls show where simpler alternatives are competitive.
3. **Controlled evaluation**: frozen 5-epoch test + authorized 20-epoch reused test; external baselines BUDDY/LPFormer/CN-AA-RA; per-seed/query statistics; honest limitations.

Do **not** list “three equal innovations.” If Route B, add L1 as a representation/analysis contribution, explicitly not a performance claim.

### 7.3 Section structure

1. Introduction: link prediction; structural vs semantic information; three questions; contributions.
2. Related work: classical heuristics; SEAL/ELPH/BUDDY/Neo-GNN; NCN/NCNC; Link-MoE/LPFormer; hypergraph/set encoders; feature heterophily/context.
3. Method:
   - 3.1 Host NCNC.
   - 3.2 R-HSPE (definition, masking, token encoder, zero-token).
   - 3.3 DSR (R/G/P, context, router, parameter counts).
   - 3.4 Context contrast (q, b, r, 33-param head).
   - 3.5 Training/inference/caching.
4. Experiments:
   - 4.1 Datasets/splits/protocol/metrics.
   - 4.2 Formal 5-epoch test (main table).
   - 4.3 20-epoch validation/test (secondary/reuse).
   - 4.4 Ablations/controls: L3 semantic controls; L1 count replacement; L2 fixed/global/shuffle/capacity; joint factorial.
   - 4.5 External baselines: BUDDY, LPFormer, CN/AA/RA; SEAL appendix.
   - 4.6 NCN transfer.
   - 4.7 Efficiency.
5. Discussion: what is supported (L3), what is not (L1/L2), dataset dependence, BUDDY/LPFormer, budget/test reuse.
6. Limitations.
7. Conclusion.
8. Reproducibility/data availability.
9. Appendix: I1 attribution, Link-MoE router swap, SEAL pilot, historical ablations, per-seed tables.

### 7.4 Tables/figures

- Table 1 datasets.
- Table 2 formal 5-epoch test main arms.
- Table 3 formal contrasts (primary family).
- Table 4 20-epoch validation.
- Table 5 20-epoch test.
- Table 6 mechanism controls (count/fixed/global/shuffle/capacity).
- Table 7 joint factorial.
- Table 8 external baselines.
- Table 9 NCN transfer.
- Table 10 efficiency.
- Table 11 (supplementary) I1 attribution.
- Table 12 (supplementary) Link-MoE router swap.
- Figure 1 R-HSPE schematic.
- Figure 2 overall architecture.
- Figure 3 5/20 test MRR.
- Figure 4 semantic controls.
- Figure 5 router weights.
- Figure 6 efficiency.
- Figure 7 (supplementary) I1/Link-MoE diagnostics.

### 7.5 What to change from V4.5

- Abstract: move L3 to the foreground; do not say “three structural experts” as the main novelty.
- Contributions: remove “multi-source structural residual fusion” as a standalone innovation if L2 is not validated; call it architecture.
- L1 section: keep method but add the count-replacement negative result and T=0/T>0 diagnostic; do not claim stable token advantage.
- L2 section: add Link-MoE overlap and balanced gate result; explicitly state router is a design choice, not a demonstrated mechanism.
- Discussion: strengthen “what remains dataset-dependent” with the Link-MoE result; do not claim routing necessity.
- Tables: add Link-MoE/I1 attribution to supplementary; do not put them in the main performance table.
- Title/keywords: remove “mixture of experts” if present; use “context contrast”/“structural residual”.

### 7.6 Reviewer-risk checklist

- “Only 3 citation graphs” → acknowledge; no new datasets unless time.
- “5 epochs is too short” → 20-epoch extension; but fixed-pool/reuse; discuss.
- “Count replacement is equal” → already reported; frame L1 as representation.
- “Routing is prior art (Link-MoE)” → cite and report balanced gate; frame L2 as architecture.
- “BUDDY20 beats on Cora” → report; discuss dataset dependence.
- “LPFormer budget mismatch” → disclosure; no equal-compute claim.
- “SEAL missing/weak” → pilot appendix; no performance conclusion; official SEAL only if required.
- “Test reuse” → explicit disclosure; 5-epoch primary, 20-epoch secondary; no selection.
- “Statistical significance vs practical significance” → effect sizes/CIs; per-query breadth.
- “Hypergraph claim” → raw-star construction is training-derived; do not claim native hypergraph observations.

---

## 8. 统计规范

- MRR: 1 positive + 20 fixed negatives; rank = 1 + 0.5(#neg ≥ pos + #neg > pos); MRR = mean(1/rank).
- CE: stable logit BCE on positive/negative scores; LPFormer uses clipped-probability CE; do not mix.
- AUC/AP: computed over 1+20 candidate scores per query; report as secondary.
- Seeds: 10 optimization repeats on one graph/split; not independent graph samples.
- Seed-level paired tests: exact two-sided sign-flip over 2^10 assignments; smallest p=0.00195; Holm across predeclared family.
- Bootstrap: 10,000 paired resamples; percentile 95% CI.
- Query-level: descriptive; queries share 20 negatives; do not treat as independent.
- Primary family: 6 contrasts × 3 datasets = 18 tests (V4.5); Holm 0.035156.
- 20-epoch test family: 21 tests (V4.5 Table 8); Holm 0.0410/0.0547 etc.
- Link-MoE secondary balanced contrasts: exploratory, not in primary Holm; label clearly.
- I1 attribution: query bootstrap descriptive; T=0/T>0 exploratory.
- Never compare validation MRR to test MRR; never mix 5/20; never compare pilot SEAL to main; never claim equal compute for BUDDY/LPFormer.

---

## 9. 禁止事项

1. 不要创建新 split（除非用户明确要求并冻结协议）。
2. 不要在没有新的 bounded authorization 的情况下打开/评分 test。
3. 不要用 test 结果选择模型、超参或 checkpoint。
4. 不要重跑 SEAL；pilot 是非官方、validation-only，不支持 SEAL 性能结论。
5. 不要声称 L1 有总体性能增量；不要声称 L2 有 routing novelty/necessity。
6. 不要声称“count replacement 证明图中没有 token-level 信息”。
7. 不要删除/覆盖原始归档、V4.5、数据集、checkpoint、后续任务目录。
8. 不要过滤不利 seed/config；所有结果保留。
9. 不要在交付物中打印/复制 `.env` 凭据。
10. 不要用 concurrent wall time 冒充 isolated latency；不要混用 CE 约定。
11. 不要把 validation-only 结果写进 test 主表；不要把 20-epoch reused test 说成 fresh blind holdout。
12. 不要把 Link-MoE-style gate 说成 official Link-MoE baseline。

---

## 10. Codex 第一天 checklist

1. 读 `README_FIRST.md`、本手册、`STATE.json`、`EXPERIMENT_LEDGER.csv`、`NEXT_ACTIONS.md`。
2. 检查本地路径和服务器：
   - `E:/Z/后续实验结果_20261018` 存在 01–14。
   - `/home/ubuntu/DCDLP-main` 存在；conda env 可用。
   - 没有正在运行的训练任务。
3. 只读验证：
   - 打开 V4.5 manuscript，确认 formal 5/20 test 数字。
   - 打开 I1 attribution 和 Link-MoE SUMMARY，确认结论。
   - 不要打开 test 标签/重新评分。
4. 写 `DECISION_MEMO.md`：
   - Route A/B/C/D；目标期刊/时间；必须保留的 adverse results；需要用户确认的问题。
5. 用户确认后，更新 `NEXT_ACTIONS.md`，只执行被批准的 P0 项。
6. 如果选择 Route C，先写 frozen protocol（datasets/seeds/arms/metrics/stop rules），再启动 validation-only；不要直接上 test。
7. 每次实验后用 `ssh_get.py` 取回 `SUMMARY.md`/`result.json`，并在 `EXPERIMENT_LEDGER.csv` 增加一行。
8. 写作时先改 claim/structure，再改表格/图；不要把新结果直接塞进旧摘要。

---

## 11. 关键文件索引

### 11.1 归档

| 路径 | 内容 |
|---|---|
| `E:/Z/论文与实验完整总结_20261017` | 原始冻结归档（00–07） |
| `E:/Z/后续实验结果_20261018/01_BUDGET20_20epoch_validation` | 210 个 20-epoch validation；reports、per-seed |
| `E:/Z/后续实验结果_20261018/02_CAP20_capacity_routing` | 60 个 capacity controls |
| `E:/Z/后续实验结果_20261018/03_TEST20_20epoch_test` | 270 个 20-epoch test |
| `E:/Z/后续实验结果_20261018/04_CLASSICAL_TEST_CN_AA_RA` | CN/AA/RA test |
| `E:/Z/后续实验结果_20261018/05_paper_analysis` | per-query、B2/B3、LPFormer、外部审计 |
| `E:/Z/后续实验结果_20261018/09_BUDDY_BASELINE_20261018` | BUDDY 20/100 |
| `E:/Z/后续实验结果_20261018/11_REVIEWER_DRIVEN_COMPLETION_20261018` | joint factorial、V4.5 |
| `E:/Z/后续实验结果_20261018/12_SEAL_PILOT_20261018` | SEAL pilot（non-official） |
| `E:/Z/后续实验结果_20261018/13_I1_ATTRIBUTION_20261018` | L1 rank/count attribution |
| `E:/Z/后续实验结果_20261018/14_LINKMOE_ROUTING_20261018` | L2 router swap |

### 11.2 服务器任务

| 路径 | 内容 |
|---|---|
| `/home/ubuntu/DCDLP-main/BUDGET20_20261017` | 20-epoch validation code/results |
| `/home/ubuntu/DCDLP-main/CAP20_20261017` | capacity controls |
| `/home/ubuntu/DCDLP-main/TEST20_20261018` | 20-epoch test scoring |
| `/home/ubuntu/DCDLP-main/CLASSICAL_TEST_20261018` | CN/AA/RA test |
| `/home/ubuntu/DCDLP-main/PAPER_BUDDY_BASELINE_20261018` | BUDDY |
| `/home/ubuntu/DCDLP-main/PAPER_SEAL_BASELINE_20261018` | SEAL pilot |
| `/home/ubuntu/DCDLP-main/I1_ATTRIBUTION_20261018` | L1 attribution |
| `/home/ubuntu/DCDLP-main/LINKMOE_ROUTING_20261018` | L2 router swap |

### 11.3 关键脚本

| 脚本 | 用途 |
|---|---|
| `PAPER_THREE_INNOVATIONS_FINAL_20261017/common.py` | frozen model definitions/runner |
| `PAPER_REVIEW_COMPLETION_20261018/reference_code/budget20_common.py` | BUDGET20 runner |
| `BUDGET20_20261017/runner.py` | 20-epoch validation CLI |
| `TEST20_20261018/controller.py` | 20-epoch test scoring |
| `I1_ATTRIBUTION_20261018/i1_attribution.py` | L1 attribution |
| `LINKMOE_ROUTING_20261018/linkmoe_routing.py` | Link-MoE router swap |
| `LINKMOE_ROUTING_20261018/summarize.py` | summary/paired stats |
| `PAPER_SEAL_BASELINE_20261018/seal_baseline.py` | SEAL pilot |

---

## 12. 术语表

| 术语 | 含义 |
|---|---|
| NCNC | host model; completion-based neighborhood link predictor |
| R-HSPE / L1 / I1 | candidate incident-hyperedge-pair rank encoding |
| DSR / L2 / I2 | R/G/P structural residual experts + 83-param candidate router |
| L3 / I3 | neighborhood context contrast; `r=q−b`; 33-param head |
| B0 | NCNC only |
| B3 | NCNC + DSR (no context head) |
| D_CONTEXT | complete model: DSR + context contrast |
| D_COS | DSR + cosine-only semantic head (33 params; matched control) |
| N_CONTEXT | NCNC + context contrast (no structural experts) |
| FIXED_CONTEXT | fixed 1/3 R/G/P fusion + context |
| COUNT_CONTEXT | count replacement for R-HSPE + router + context |
| ROUTER_SHUFFLE_CONTEXT | 83-param router with context shuffled in strata |
| GLOBAL_CAP_CONTEXT | 83-param router with zero context (global fusion) |
| 5-epoch test | frozen formal test table |
| 20-epoch test | authorized reuse of 270 checkpoints; fixed-candidate-pool extension |
| BUDGET20 | 20-epoch validation study; 210 runs |
| CAP20 | capacity-matched routing controls; 60 runs |
| TEST20 | 20-epoch test scoring; 270 checkpoints |
| Link-MoE | prior art: pair-conditioned mixture of link predictors (NeurIPS 2024) |
| SEAL pilot | non-official, validation-only SEAL-style pilot; no performance conclusion |

---

## 13. 最后的建议（给用户/Codex）

- **不要为了“三个创新点”而制造三个创新点。** 现有证据最支持的是 L3；L1/L2 可以作为架构组件，但不应作为独立的性能/机制创新。
- **最快投稿路径是 Route A。** 如果目标期刊明确要求三个 named contributions，再走 Route C，并先做 validation-only gate；不要在未验证的情况下直接改主模型或打开 test。
- **写作时把“我们证明了什么/没证明什么”写清楚。** 审稿人会更尊重一个边界清晰、对照充分的 L3 论文，而不是一个过度声称三个模块都必要的论文。
- **保留所有 adverse results。** Count replacement、fixed/global/shuffled routing、Link-MoE balanced gate、BUDDY20 Cora、LPFormer、SEAL pilot、20-epoch reuse 都是论文可信度的一部分。
