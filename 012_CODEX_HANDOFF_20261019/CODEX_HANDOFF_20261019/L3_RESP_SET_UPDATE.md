# L3 RESP_SET update（2026-10-21）— 最终 L3 方法定义与创新点判定

> 本文件**取代** `CODEX_HANDOFF.md` 中旧的 L3 = 33-parameter `r=q−b` additive head 的描述。旧的 L3 段落保留为历史，不再是当前方法定义。
>
> 当前正在跑：`L3_RESP_SET_COLLAB100_20261021`（ogbl-collab，M0/RESP_SET/RAW_SET，3 seeds × 100 epochs，validation only）。

---

## 1. 最终 L3 是什么

### 1.1 名称

**RESP_SET — 结构条件的删除响应集合编码器**（Structurally Conditioned Deletion-Response Set Encoder）。

不是 ROLE_COALITION，不是完整 Response-Graph，不是新的训练损失；它是替换旧 33 参数独立 L3 head 的**可学习加性解码分支**，使用既有 BCE 训练目标，与宿主联合训练。I2 gate 中的旧标量 `r` 仍保留；旧独立 33 参数头被移除。

### 1.2 直观定义

旧 L3 把跨端支持 `q` 与自身背景 `b` 压成一个标量 `r=q−b`。RESP_SET 逐邻居问：

> 如果从端点 i 的上下文中移除邻居 w，跨端支持和自身背景各改变多少？

对每个候选 (u,v)、每个端点 i∈{u,v}、每个 target-masked 邻居 w∈N_i，计算解析删除响应：

```
m_i = normalize(S_i),  S_i = Σ_{w∈N_i} x_w
m_(i,-w) = normalize(S_i − x_w)

Δq_(i,w) = 1/2 · x_jᵀ [m_i − m_(i,-w)]      (j = 另一端点)
Δb_(i,w) = 1/2 · x_iᵀ [m_i − m_(i,-w)]
```

这不是从整图删除节点 w，不是重跑 GNN，也不是因果效应识别。`Δr=Δq−Δb` 不是第三个独立输入。

### 1.3 六维 token

```
t_(i,w) = [Δq, Δb, log(1+k_i), log(1+d_w), 1_common(w), c_i]
```

- `k_i`：target-masked 端点度；
- `d_w`：训练图中 witness 度；
- `1_common(w)`：w 是否同时是两端邻居；
- `c_i = ||S_i|| / max(k_i,1)`：上下文一致性。

输入按训练候选发生频率加权标准化；只使用训练统计，不按验证拟合；σ 下限 1e−8。

### 1.4 集合编码器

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

### 1.5 与旧 L3 的关系

| 项目 | 旧 L3 | 新 L3 / RESP_SET |
|---|---|---|
| 输入单位 | 候选全局 `q,b` → 标量 `r` + endpoint cosine | 逐端点-邻居事件的 `Δq,Δb` + 结构条件 |
| 头 | 2→8→1，33 参数 | 6→16→16，1,169 参数，集合读出头 |
| 组合 | 固定减法后小 MLP | 端点/共同事件上下文 + 对称集合读出 |
| 训练 | 联合训练 | 联合训练；旧独立头移除，I2 gate 的 `r` 保留 |
| 证据 | 旧 L3 在 citation 上有 5/20 test 证据；CiteSeer 100 AP 更高 | CiteSeer 100 有 scoped AUC/component 证据；跨网络 collab 正在跑 |

**RESP_SET 是更丰富的替代方案，不是旧 L3 的全面升级。** 旧 L3 的 AP 在 CiteSeer 更高（0.859740 vs 0.841449）；RESP_SET 的 MRR 仅 +0.001278（2/3）。论文应把旧 L3 作为 compact baseline，不要声称 RESP_SET 在所有指标上更好。

---

## 2. 当前证据（CiteSeer fixed-100，3 seeds，20 negatives/query）

| Arm | MRR | AP | AUC | CE |
|---|---:|---:|---:|---:|
| M0（无新头） | 0.909283 | 0.842339 | 0.983027 | 0.194581 |
| RAW_SET（同容量/同结构，raw cosine 替代 Δq/Δb） | 0.915333 | 0.836119 | 0.981398 | 0.165797 |
| **RESP_SET** | **0.915825** | **0.841449** | **0.983628** | **0.161032** |
| Old L3 reference | 0.914547 | 0.859740 | ~0.981644 | — |

关键配对：

- **RESP_SET − M0**：MRR **+0.006542**（3/3）、AUC **+0.000602**（3/3）、CE **−0.033550**（3/3）；AP −0.000890（1/3）。
- **RESP_SET − RAW_SET**：AUC **+0.002230**（3/3）、tail +0.001237（2/3）；AP +0.005329（2/3）、tail −0.002030；MRR +0.000492（1/3）、tail −0.004798；CE −0.004765（1/3）、tail +0.004897；Hits@10 +0.002937（2 wins/1 tie）、tail +0.001224（3/3）。
- **RESP_SET − old L3**：MRR +0.001278（2/3）；old L3 AP 更高；SET AUC +0.001984（3/3）。
- 完整系统对 NCNC/BUDDY 的 MRR/AP/AUC 有正向竞争力，但**不能把全部外部差距归给 L3**；宿主本身很强。

**证据解读：**

1. **组件层面**：RESP_SET 分支相对 M0 在 MRR/AUC/CE 有 3/3 正信号；这是“新分支 + 联合训练”的总体效果。
2. **响应输入层面**：相对同容量 RAW_SET，响应输入的特异收益主要体现在 **AUC**（3/3），不是稳定 MRR；尾段 MRR 甚至反向。不能把 RESP_SET 写成稳定 MRR 优势。
3. **旧 L3 不是硬门槛**：旧 L3 AP 更高，但 RESP_SET 是更丰富的方法；论文可以保留旧 L3 作为 compact baseline，同时采用 RESP_SET 作为方法槽位。
4. **External**：完整系统有外部竞争力，但不是 L3 单独的因果贡献。

---

## 3. 三份独立评审的结论（archive 42）

`AUDIT_DECISION.json`：

- `status`: **AUDITED_METHOD_SLOT_ADOPTABLE_WITH_BOUNDARIES**
- `method_definition_ready`: true
- `paper_l3_method_slot`: **CAN_ADOPT_WITH_BOUNDED_CLAIMS**
- `component_evidence`: **LOCAL_CITESEER_AUC_AND_HOST_COMPONENT_SIGNALS**
- `novelty_status`: **CONCRETE_OPERATIONAL_DISTINCTION_FULL_NEAREST_PRIOR_REVIEW_INCOMPLETE**
- `cross_network_generalization`: **NOT_YET_ESTABLISHED**
- `submission_evidence_ready`: false
- `old_l3_hard_gate`: false

### 可主张的 novelty

- 具体组合：**解析双删除响应 Δq/Δb + 结构条件元数据 + 端点/共同事件集合上下文 + 对称读出**，用于候选边级 link residual。
- 不是：新集合神经网络、首次邻居删除、首次 LOO、因果邻居效应、新 GNN 层、原生超图观测、世界首次。
- 最近邻 prior art：DeepSets、GraphSAGE、NORA、LPFormer、PREM-SEAL、IGLP；IGLP 全文未取得，不能声称完全排除。
- 论文应写“具体操作差异”，不要写“首次/优先/唯一”。

### 不可主张

- 跨网络泛化（collab 结果未出）。
- 所有排名的稳定提升（MRR vs RAW_SET 只有 1/3）。
- 图/ego/identity 关系必要性（RG 未胜 SET）。
- 全部外部优势归因于 L3。
- 因果邻居影响、原生超图、独立校准改善。

---

## 4. 当前 collab 实验（决定性跨网络证据）

任务：`L3_RESP_SET_COLLAB100_20261021`

- 数据集：official `ogbl-collab`，**train/validation only**，test 未打开。
- Arms：`M0`（无新头，旧标量 r 保留在 gate）、`RESP_SET`（1,169 参数删除响应集合头）、`RAW_SET`（同头/同参数/同初始化，`[Δq,Δb]` 换成 `[cross cosine, own cosine]`）。
- 3 seeds（0/1/2）× 100 epochs = **9 fits**；固定 epoch 100 primary，20/50 诊断。
- Primary：official validation **Hits@50**（100,000 negatives）；secondary：Hits@10/20/100、global-pool MRR、AP、AUC、CE。
- 复用现有 NCNC/BUDDY/SOC 100-epoch 参考；不重训 baseline。
- 当前状态（2026-10-21 22:33）：0/9 completed；M0 seed0 epoch 33/100；RESP_SET seed0 epoch 17/100；GPU 97%，显存 ~10.0/16GB；预计 8–10 小时完成。
- 结果未出，**不能提前写 cross-network claim**。

### Collab 结果后的决策树

**A. 强支持（可扩展 cross-network claim）**
- RESP_SET 相对 M0 与 RAW_SET 在 Hits@50 或 coherent secondary（Hits@10/global MRR/AUC/CE）上 ≥2/3 seeds 正向，且无灾难性回归。
- 写法：RESP_SET 在 CiteSeer + ogbl-collab 两个网络上有一致/部分一致的 scoped 证据；仍区分组件效果与响应输入效果。

**B. 混合（保持 CiteSeer-scoped）**
- 只在部分指标/部分 seed 正向，或 RAW_SET 追平。
- 写法：CiteSeer 验证的模块；collab 结果混合/不支持泛化；不写“cross-network validated”。

**C. 负向**
- RESP_SET 不明显优于 M0/RAW_SET，或明显更差。
- 写法：保留方法定义与 CiteSeer scoped AUC 证据；collab 负结果保留；把 L3 作为探索性/条件性组件，不写主创新；考虑旧 L3 作为 compact baseline 或把 L3 降级为 architecture component。

**不要**根据 collab 结果临时改公式、加层、调 seed、换 budget；RESP_SET 已冻结。

---

## 5. 最终创新点判定（现在可以定的部分）

### 5.1 方法创新点

**L3 = RESP_SET**：
> 一个候选边条件的、结构条件的删除响应集合编码器：逐端点-邻居事件解析计算删除导致的 Δq/Δb，保留端点度、witness 度、共同邻居标记和上下文一致性，通过端点/共同事件集合上下文与对称读出生成交换不变的链接校正分数。

这是**方法定义层面的创新点**，可以现在固定。它比旧 L3 的“全局 q−b + 33 参数头”更具体、更有方法内容，也更能支撑第三项贡献。

### 5.2 实证 claim（现在只能定 scoped 版本）

**当前可写：**
> 在 CiteSeer fixed-100、3 seeds、20 negatives/query validation 上，RESP_SET 分支相对无新头宿主 M0 在 MRR/AUC/CE 上 3/3 正向；其响应输入相对同容量 RAW_SET 的收益主要体现在 AUC（+0.002230，3/3；tail +0.001237，2/3）。完整系统对 NCNC/BUDDY 有外部竞争力，但不能把全部差距归因于 L3。

**collab 完成后的两种版本：**
- 若 A：加一句“在 ogbl-collab official validation 上观察到一致的/部分的 scoped 支持”，并明确 Hits@50 与 100k negatives 的协议差异。
- 若 B/C：保持 CiteSeer-scoped，collab 作为 negative/mixed transfer 如实报告。

**不要写：**
- “RESP_SET universally improves MRR.”
- “RESP_SET generalizes across networks” before collab.
- “RESP_SET is the first set-based deletion method.”
- “The full external gain is due to L3.”
- “RG/ego graph is necessary” (RG not better than SET).
- “Causal neighbor effect.”

### 5.3 论文层面的创新组合

**推荐（L3-centric，最稳）：**
1. **Primary method contribution — RESP_SET**：结构条件的删除响应集合编码器；方法定义 + scoped CiteSeer evidence + collab transfer（pending）。
2. **Architecture contribution — structural residual host**：NCNC + R-HSPE + DSR；作为承载 RESP_SET 的具体架构，不作为独立的性能创新。
3. **Evaluation/analysis contribution**：canonical split、5/20 epoch、external baselines、L1/L2 negative/conditional controls、RESP_SET vs M0/RAW_SET 的 2×2 归因；诚实报告 adverse results。

**不推荐：**
- 把 L1、L2、L3 写成三个等权创新。L1 无总体增量；L2 无独特 routing 优势；只有 L3 (RESP_SET) 有明确的方法设计和新证据方向。
- 把旧 L3 和新 L3 同时作为两个创新；它们是同一方法槽位的两代设计，旧 L3 是 compact baseline。
- 把 RESP_SET 写成全新 GNN/set network；组件 prior art 很多，贡献是具体组合与任务证据。

### 5.4 一句话版本（给摘要/引言）

> 我们提出 RESP_SET：一个结构条件的删除响应集合编码器，将每个端点-邻居事件的解析删除响应、端点/见证结构和共同事件上下文编码为候选边级校正；在 CiteSeer 验证协议上相对无新头宿主和同容量原始相似度集合控制表现出 scoped 收益，并正在 ogbl-collab 上做跨网络验证。

---

## 6. Codex 下一步（按顺序）

1. **等 collab 9/9 完成**；读取 `STATUS.json`、每个 `results/{arm}/seed{0,1,2}/result.json`、`progress.json`、日志。
2. 计算 M0/RESP_SET/RAW_SET 的 fixed-100 Hits@50 主表 + 所有 secondary；按 seed 配对；报告 tail（50–100）与 20/50 诊断，不只报最好 epoch。
3. 按第 4 节决策树给 L3 claim 定级 A/B/C；把结论写入 `L3_CLAIM_DECISION.md`。
4. 更新 V5 的 L3 方法节：
   - 方法定义用 RESP_SET；
   - 旧 L3 作为 compact baseline；
   - 表：M0 / RAW_SET / RESP_SET（CiteSeer + collab）；如有空间加 RG/RAW_G；
   - 明确 component vs response-specific 的分层；
   - 明确 collab 协议（official Hits@50，100k negatives）与 CiteSeer 20 negatives 不可直接混比。
5. 更新 prior-art 表：DeepSets、GraphSAGE、NORA、LPFormer、PREM-SEAL、IGLP；IGLP 全文未取得要写 unknown，不要写“无撞车”。
6. **不要**启动新的 L3 公式/层数/温度/seed 搜索；RESP_SET 已冻结。
7. 不要打开 test；collab 是 validation only；任何新 test 需要新的 bounded authorization。

---

## 7. 文件索引

| 文件 | 内容 |
|---|---|
| `E:/我的资料库/Documents/Downloads/DCDLP-main/L3_RESP_SET_COLLAB100_20261021/PROTOCOL.md` | 当前 collab 协议 |
| `.../C2C_HANDOFF.md` | 当前任务 handoff/状态 |
| `.../runner.py` | RESP_SET 实现（EventBank/RespHead/Wrapped） |
| `E:/Z/后续实验结果_20261018/42_L3_RESP_SET_PAPER_AUDIT_20261021/RESP_SET方法说明.md` | 正式方法定义 |
| `.../POST_REVIEW_SYNTHESIS.md` | 三份独立评审综合 |
| `.../AUDIT_DECISION.json` | 审计决策 |
| `E:/Z/后续实验结果_20261018/40_L3_RESPONSE_GRAPH100_20261021/` | CiteSeer M0/RG/RAW_G/RESP_SET 100 |
| `E:/Z/后续实验结果_20261018/41_L3_RAW_SET_CONTROL100_20261021/` | CiteSeer RAW_SET 100 对照 |
| `E:/Z/后续实验结果_20261018/43_L3_RESP_SET_COLLAB100_20261021/` | 当前 collab 结果归档（待完成） |

---

## 8. Test evidence gap（写论文前必须决策）

这是新 L3 最关键的限制：

- 现有 **5-epoch formal test** 和 **20-epoch authorized reused test** 验证的是**旧的 33 参数 L3 模型**，不是 RESP_SET。
- RESP_SET 目前只有：
  - CiteSeer fixed-100、3 seeds、20 negatives/query **validation**；
  - ogbl-collab fixed-100、3 seeds、official validation Hits@50（正在跑）；
  - **没有 RESP_SET 的 test 结果**。
- 因此不能把旧的 5/20 test 数字写成 RESP_SET 的 test 结果；也不能把 collab validation 当作 test。

三条可选路线：

**T1（最快，推荐用于当前投稿）：旧 L3 保留为 test-validated 主模型；RESP_SET 作为 validation-only 的增强/未来工作。**
- 保留现有 5/20 test 表；RESP_SET 放 validation section/appendix；
- 论文主 claim 仍是旧 L3 的 test 证据；
- 风险：新 L3 不是最终模型，第三项创新的“最终版本”没有 test。

**T2（新 L3 作为最终模型，需要新 test）：**
- 冻结 RESP_SET 后，做 end-to-end 训练（3 datasets × seeds）并在**新的 bounded authorization** 下评分 test；
- 现有 5/20 test 不能替代；需要新训练/新 checkpoint；
- 成本高、周期长，但论文的最终方法与 test 表一致。

**T3（L3-centric validation paper）：**
- 主文以 RESP_SET validation + old L3 test 作为历史支持；
- 明确“最终 RESP_SET 尚未 test”；
- 审稿风险最高，除非期刊接受 validation-only method paper。

**Codex 不要在未获授权时打开 test；不要在 T1/T2/T3 之间自动选择，先让用户决策。**

## 9. 边界（必须在论文中保留）

- RESP_SET 当前只有 CiteSeer fixed-100、3 seeds、20 negatives/query 的完整证据；collab 是 official validation（100k negatives，Hits@50），两套协议不可直接混比。
- 3 seeds 是优化重复，不是独立图样本；旧 L3 和 RESP_SET 的 CiteSeer 证据共享同一 validation，不是独立复现。
- 旧 L3 的部分指标更高；RESP_SET 不是全面升级。
- 响应输入的特异收益主要是 AUC；不是稳定 MRR。
- 完整系统的外部竞争力不等于 L3 的独立因果贡献。
- 方法 novelty 是具体组合；最近邻 IGLP 全文未取得，不能声称完全排除。
- collab 结果出来前，不写 cross-network generalization。
- 所有结果 validation-only；test 未打开；无新 split。
