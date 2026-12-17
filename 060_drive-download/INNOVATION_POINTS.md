# 当前论文创新点（隔离快照，2026-10-21）

> 本文件是当前论文创新点的**唯一定义快照**。后续实验探索请在本文件夹内进行，不要修改 `E:/我的资料库/Documents/Downloads/DCDLP-main`、`E:/Z/后续实验结果_20261018` 或其他 agent 正在使用的文件夹。
>
> 本快照对应：V4.5 工作稿 + 新 L3/RESP_SET 方法审计 + 正在跑的 ogbl-collab RESP_SET 验证。

---

## 0. 一句话结论

论文按 **L3/RESP_SET-centric** 组织：

- **主方法创新**：**RESP_SET**（结构条件的删除响应集合编码器，1,169 参数）。
- **架构贡献**：**structural residual host**（NCNC + R-HSPE + DSR）作为承载 RESP_SET 的具体架构，不作为独立性能创新。
- **评估/分析贡献**：canonical split、5/20 epoch、外部基线、L1/L2 负向/条件性对照、RESP_SET vs M0/RAW_SET 的 2×2 归因。

**不是三个等权创新。** L1 无总体增量；L2 无独特 routing 优势；只有 L3/RESP_SET 有明确的方法设计和新证据方向。

---

## 1. 论文级创新点（建议写法）

### 1.1 主方法创新 — RESP_SET

> 一个候选边条件的、结构条件的**删除响应集合编码器**：逐端点-邻居事件解析计算删除导致的 `Δq/Δb`，保留 masked endpoint degree、witness degree、共同邻居标记和 endpoint coherence，通过端点/共同事件集合上下文与对称读出生成交换不变的链接校正分数。

- 1,169 参数；替换旧 33 参数 `r=q−b` additive head；旧标量 `r` 仍保留在 I2 gate；宿主与新头联合训练。
- 不是新 GNN 层、不是新集合神经网络、不是因果邻居效应、不是原生超图观测。
- 具体 novelty：**解析双删除响应 + 结构条件 token + 端点/共同事件集合读出** 的组合。

### 1.2 架构贡献 — structural residual host

> NCNC host + R-HSPE（candidate incident-hyperedge-pair encoding）+ DSR（R/G/P structural residual experts + compact router）。

- 作为承载 RESP_SET 的具体、可复现架构；
- **不作为独立性能创新**：L1 count replacement 无总体增量；L2 router 无独特优势（balanced Link-MoE-style gate 可匹配/超过）；
- 论文应称其为 “architecture composition / design”，不要称 “three validated mechanisms”。

### 1.3 评估/分析贡献

- canonical split、10 seeds、1:20 MRR、5/20 epoch 分离；
- 外部基线：BUDDY 20/100、LPFormer 100、CN/AA/RA；SEAL pilot 仅附录；
- L1/L2 负向/条件性控制：count replacement、fixed/global/router shuffle/global cap、Link-MoE-style gates；
- RESP_SET 的 M0 / RAW_SET / RESP_SET 归因；
- 所有 adverse results 保留。

---

## 2. L1 / I1 — R-HSPE（架构组件，不是性能创新）

### 2.1 定义

- 从训练图构造 raw-star hypergraph；每个训练顶点 c 的 incident star 是一条 hyperedge。
- 对 candidate (u,v)，target edge 删除后枚举 incident hyperedge pairs，形成 token multiset；token 含 rank/size 等 6 维描述。
- 共享 token map、mean/max pooling、count channels → 18 维 context → 75 参数 residual head。
- 零 token 时 mean/max 为 0，log1p(T)/log1p(S) 通道为 0。

### 2.2 证据状态

- 20-epoch full−count：+0.003163/+0.000461/+0.000054；全部 CI 跨 0；BUDGET20 paired Holm 1.0；per-query pos/neg/tie 57/66/140、149/138/1929、27/27/173。
- 5-epoch：−0.002137/−0.002953/−0.009247；PubMed/CiteSeer query bootstrap CI 排除 0；非平局 query 中 count 多数更好。
- Cora T=0（n=77）−0.0305；T>0（n=186）+0.0171；Cora-only；T>0 内部 rank 多样性无剂量反应。

### 2.3 可写/不可写

- **可写**：candidate-specific hyperedge-pair representation；zero-token behavior；count replacement negative ablation；Cora-specific diagnostic。
- **不可写**：完整 token 有总体性能增量、L1 是必要机制、Cora 符号翻转可推广。

---

## 3. L2 / I2 — DSR（架构组件，不是 routing 创新）

### 3.1 定义

- 三个 75 参数 expert：R = R-HSPE residual；G = GRAPH/projected-neighborhood overlap；P = PBD/path-branch dispersion（P3/P4）。
- 6 维 symmetric candidate context：log1p(R token count)、log1p(support)、log1p(P3)、log1p(P4)、log1p(deg_u+deg_v)、log1p(|deg_u−deg_v|)；target-masked。
- Router：Linear(6,8)→ReLU→Linear(8,3)→softmax，83 参数；zero-init 初始 1/3。
- 无 context 时 DSR 增加 308 参数；完整模型（+L3）增加 341 参数。

### 3.2 证据状态

- DSR_JOINT − FIXED：Cora −0.001835（4/10，n.s.）；PubMed +0.007920（10/10，Holm 0.0352）；CiteSeer +0.031251（10/10，Holm 0.0352）。
- Capacity controls：full−router shuffle +0.003251/+0.001062/+0.002442（n.s.）；full−global cap +0.003700/+0.002563/+0.008103（n.s.）。
- Link-MoE router swap：10× negative loss gate 塌缩、低于 DSR；balanced Link-MoE-style gate 在 Cora +0.030895（10/10）、PubMed +0.004242（9/10）、CiteSeer −0.000469（n.s.）vs DSR_JOINT。
- DSR_JOINT router 本身 diverse（entropy ~1.00/0.93/0.54），但增益可被 balanced prior-art-style gate 复现/超过。

### 3.3 可写/不可写

- **可写**：DSR 是具体 joint residual-fusion 架构；PubMed/CiteSeer 相对 fixed 有条件增益；Cora 无增益；Link-MoE overlap 已披露。
- **不可写**：candidate routing novelty/necessity；DSR router 优于 prior-art gating；Link-MoE 弱于本方法（未做官方 baseline）。

---

## 4. L3 / I3 — RESP_SET（主方法创新）

### 4.1 名称

**RESP_SET — 结构条件的删除响应集合编码器**（Structurally Conditioned Deletion-Response Set Encoder）。

不是 ROLE_COALITION，不是完整 Response-Graph，不是新训练损失；它是替换旧 33 参数独立 L3 head 的**可学习加性解码分支**，使用既有 BCE 训练目标，与宿主联合训练。I2 gate 的旧标量 `r` 保留；旧独立 33 参数头被移除。

### 4.2 直观定义

旧 L3 把跨端支持 `q` 与自身背景 `b` 压成一个标量 `r=q−b`。RESP_SET 逐邻居问：

> 如果从端点 i 的上下文中移除邻居 w，跨端支持和自身背景各改变多少？

对每个候选 (u,v)、每个端点 i∈{u,v}、每个 target-masked 邻居 w∈N_i：

```
m_i = normalize(S_i),  S_i = Σ_{w∈N_i} x_w
m_(i,-w) = normalize(S_i − x_w)

Δq_(i,w) = 1/2 · x_jᵀ [m_i − m_(i,-w)]      (j = 另一端点)
Δb_(i,w) = 1/2 · x_iᵀ [m_i − m_(i,-w)]
```

不是从整图删除节点 w，不是重跑 GNN，不是因果效应识别；`Δr=Δq−Δb` 不是第三个独立输入。

### 4.3 六维 token

```
t_(i,w) = [Δq, Δb, log(1+k_i), log(1+d_w), 1_common(w), c_i]
```

- `k_i`：target-masked 端点度；
- `d_w`：训练图中 witness 度；
- `1_common(w)`：w 是否同时是两端邻居；
- `c_i = ||S_i|| / max(k_i,1)`：上下文一致性。

输入按训练候选发生频率加权标准化；只使用训练统计，不按验证拟合；σ 下限 1e−8。

### 4.4 集合编码器

```
h_(i,w) = ReLU(W t_(i,w) + a)                   # 6→16
a_i = mean_{w∈N_i} h_(i,w)                      # 端点上下文
c_uv = mean_{w common} h_(i,w)                  # 共同事件上下文（无共同事件则为 0）
g_(i,w) = ReLU(U h_(i,w) + V a_i + Z[1_common c_uv] + β)   # 16→16
p_u = mean_{w∈N_u} g_(u,w),  p_v 同理
z_uv = [p_u + p_v, |p_u − p_v|]                 # 32
s_L3 = MLP(32→8→1)(z_uv)                        # 零初始化输出层
```

- 共享参数、端点交换对称读出；
- 没有真实 ego 连边传播，也没有同一共同邻居的逐身份配对消息；
- 仍使用 degree/role/coherence，不能称为完全无结构模型；
- 参数：输入 112 + 上下文更新 784 + 读出 273 = **1,169**。

### 4.5 与旧 L3 的关系

| 项目 | 旧 L3 | 新 L3 / RESP_SET |
|---|---|---|
| 输入单位 | 候选全局 `q,b` → 标量 `r` + endpoint cosine | 逐端点-邻居事件的 `Δq,Δb` + 结构条件 |
| 头 | 2→8→1，33 参数 | 6→16→16，1,169 参数，集合读出头 |
| 组合 | 固定减法后小 MLP | 端点/共同事件上下文 + 对称集合读出 |
| 训练 | 联合训练 | 联合训练；旧独立头移除，I2 gate 的 `r` 保留 |
| 证据 | 旧 L3 在 citation 上有 5/20 test；CiteSeer 100 AP 更高 | CiteSeer 100 scoped AUC/component；collab 正在跑 |

**RESP_SET 是更丰富的替代方案，不是旧 L3 的全面升级。** 旧 L3 的 AP 在 CiteSeer 更高（0.859740 vs 0.841449）；RESP_SET 的 MRR 仅 +0.001278（2/3）。论文应把旧 L3 作为 compact baseline。

### 4.6 现有证据（CiteSeer fixed-100，3 seeds，20 negatives/query）

| Arm | MRR | AP | AUC | CE |
|---|---:|---:|---:|---:|
| M0（无新头） | 0.909283 | 0.842339 | 0.983027 | 0.194581 |
| RAW_SET（同容量/同结构，raw cosine 替代 Δq/Δb） | 0.915333 | 0.836119 | 0.981398 | 0.165797 |
| **RESP_SET** | **0.915825** | **0.841449** | **0.983628** | **0.161032** |
| 旧 L3 reference | 0.914547 | 0.859740 | — | — |

关键配对：

- **RESP_SET − M0**：MRR **+0.006542**（3/3）、AUC **+0.000602**（3/3）、CE **−0.033550**（3/3）；AP −0.000890（1/3）。
- **RESP_SET − RAW_SET**：AUC **+0.002230**（3/3）、tail +0.001237（2/3）；AP +0.005329（2/3）、tail −0.002030；MRR +0.000492（1/3）、tail −0.004798；CE −0.004765（1/3）、tail +0.004897；Hits@10 +0.002937（2 wins/1 tie）、tail +0.001224（3/3）。
- **RESP_SET − 旧 L3**：MRR +0.001278（2/3）；旧 L3 AP 更高；SET AUC +0.001984（3/3）。

**解读：**

1. **组件层面**：RESP_SET 分支相对 M0 在 MRR/AUC/CE 有 3/3 正信号；这是“新分支 + 联合训练”的总体效果。
2. **响应输入层面**：相对同容量 RAW_SET，响应输入的特异收益主要体现在 **AUC**（3/3），不是稳定 MRR；尾段 MRR 甚至反向。不能把 RESP_SET 写成稳定 MRR 优势。
3. **旧 L3 不是硬门槛**：旧 L3 AP 更高；RESP_SET 是更丰富的方法。
4. **外部系统竞争力**不能全部归因于 L3；宿主本身很强。

---

## 5. 三份独立评审的结论

来源：`E:/Z/后续实验结果_20261018/42_L3_RESP_SET_PAPER_AUDIT_20261021/AUDIT_DECISION.json`

- `status`: **AUDITED_METHOD_SLOT_ADOPTABLE_WITH_BOUNDARIES**
- `method_definition_ready`: true
- `paper_l3_method_slot`: **CAN_ADOPT_WITH_BOUNDED_CLAIMS**
- `component_evidence`: **LOCAL_CITESEER_AUC_AND_HOST_COMPONENT_SIGNALS**
- `novelty_status`: **CONCRETE_OPERATIONAL_DISTINCTION_FULL_NEAREST_PRIOR_REVIEW_INCOMPLETE**
- `cross_network_generalization`: **NOT_YET_ESTABLISHED**
- `submission_evidence_ready`: false
- `old_l3_hard_gate`: false

### 可主张的 novelty

- 具体组合：**解析双删除响应 Δq/Δb + 结构条件元数据 + 端点/共同事件集合上下文 + 对称读出**。
- 不是：新集合神经网络、首次邻居删除、首次 LOO、因果邻居效应、新 GNN 层、原生超图观测、世界首次。
- 最近邻 prior art：DeepSets、GraphSAGE、NORA、LPFormer、PREM-SEAL、IGLP；IGLP 全文未取得，不能声称完全排除。

### 不可主张

- 跨网络泛化（collab 结果未出）。
- 所有排名的稳定提升（MRR vs RAW_SET 只有 1/3）。
- 图/ego/identity 关系必要性（RG 未胜 SET）。
- 全部外部优势归因于 L3。
- 因果邻居影响、原生超图、独立校准改善。

---

## 6. Test evidence gap（写论文前必须决策）

- 现有 **5-epoch formal test** 和 **20-epoch authorized reused test** 验证的是**旧的 33 参数 L3 模型**，不是 RESP_SET。
- RESP_SET 目前只有 CiteSeer + ogbl-collab **validation**；没有 RESP_SET 的 test。
- 不能把旧 test 数字写成 RESP_SET 的 test 结果；collab validation 不能当 test。

三条路线：

| 路线 | 做法 | 优点 | 代价/风险 |
|---|---|---|---|
| **T1（最快）** | 旧 L3 保留为 test-validated 主模型；RESP_SET 作为 validation-only 增强/未来工作 | 保留现有 5/20 test 表，最快投稿 | 最终方法 RESP_SET 没有 test |
| **T2（最一致）** | 冻结 RESP_SET，重新 end-to-end 训练 3 datasets × seeds，并在**新的 bounded authorization** 下评分 test | 最终方法与 test 表一致 | 需要新训练 + 新 test 授权 |
| **T3（不推荐）** | L3-centric validation paper；旧 test 作为历史支持 | 不需要新 test | 审稿风险最高 |

**建议：** 最快投稿选 T1；若要把 RESP_SET 写成最终方法，T2 是唯一完全一致的路径。不要在未授权时打开 test。

---

## 7. 当前正在跑的 collab 验证

任务：`L3_RESP_SET_COLLAB100_20261021`

- official `ogbl-collab` train/validation，test 未打开；
- M0 / RESP_SET / RAW_SET；3 seeds × 100 epochs = 9 fits；
- primary：official validation **Hits@50**（100k negatives）；
- 快照时：0/9 completed（`STATUS.json` 只计 controller 完成的 job）；M0 seed0 epoch **73/100**，RESP_SET seed0 **48/100**；预计仍需约 **6–9 小时** 完成全部 9 fits；
- 它是决定 L3 能否从 CiteSeer-scoped 扩展到 two-network validation 的关键证据；结果出来前不写 cross-network claim。

### Collab 结果后的决策树

**A. 强支持**：RESP_SET 相对 M0 与 RAW_SET 在 Hits@50 或 coherent secondary 上 ≥2/3 seeds 正向，且无灾难性回归 → 可扩展为 two-network validation claim，仍区分组件/响应输入。

**B. 混合**：只在部分指标/seed 正向，或 RAW_SET 追平 → 保持 CiteSeer-scoped，collab 如实报告。

**C. 负向**：不明显优于 M0/RAW_SET 或更差 → 保留方法定义和 CiteSeer scoped AUC；collab 负结果保留；L3 作为探索性/条件性组件，不写主创新。

**不要**根据 collab 结果临时改公式、加层、调 seed、换 budget；RESP_SET 已冻结。

---

## 8. 可写/不可写（摘要与引言）

### 可直接使用的克制表述

> 我们提出 RESP_SET：一个结构条件的删除响应集合编码器，将每个端点-邻居事件的解析删除响应、端点/见证结构和共同事件上下文编码为候选边级校正。在 CiteSeer fixed-100 验证协议上，该分支相对无新头宿主在 MRR/AUC/CE 上表现出一致收益；其响应输入相对同容量原始相似度集合控制的收益主要体现在 AUC。跨网络 ogbl-collab 验证正在进行，最终 test 证据尚待单独授权。

### 不要写

- “RESP_SET universally improves MRR.”
- “RESP_SET generalizes across networks” before collab.
- “RESP_SET is the first set-based deletion method.”
- “The full external gain is due to L3.”
- “RG/ego graph is necessary” (RG not better than SET).
- “Causal neighbor effect.”
- 把旧 5/20 test 数字写成 RESP_SET 的 test 结果。

---

## 9. 源文件

| 内容 | 路径 |
|---|---|
| RESP_SET 方法说明 | `E:/Z/后续实验结果_20261018/42_L3_RESP_SET_PAPER_AUDIT_20261021/RESP_SET方法说明.md` |
| 三审综合 | `.../42_L3_RESP_SET_PAPER_AUDIT_20261021/POST_REVIEW_SYNTHESIS.md` |
| 审计决策 | `.../42_L3_RESP_SET_PAPER_AUDIT_20261021/AUDIT_DECISION.json` |
| CiteSeer RESP_SET 完整分析 | `.../40_L3_RESPONSE_GRAPH100_20261021/complete_analysis/ResponseGraph完整结果与L3保留判断.md` |
| CiteSeer RAW_SET 分析 | `.../41_L3_RAW_SET_CONTROL100_20261021/complete_analysis/RAW_SET完整对照与L3最终保留判断.md` |
| 当前 collab 协议 | `E:/我的资料库/Documents/Downloads/DCDLP-main/L3_RESP_SET_COLLAB100_20261021/PROTOCOL.md` |
| 当前 collab 实现 | `.../L3_RESP_SET_COLLAB100_20261021/runner.py` |
| 当前 collab handoff | `.../L3_RESP_SET_COLLAB100_20261021/C2C_HANDOFF.md` |
| 旧 V4.5 工作稿 | `E:/Z/后续实验结果_20261018/11_REVIEWER_DRIVEN_COMPLETION_20261018/paper_v4_5/manuscript.md` |
