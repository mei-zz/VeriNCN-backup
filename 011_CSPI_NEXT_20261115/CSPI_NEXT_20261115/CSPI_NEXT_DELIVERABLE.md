# CSPI Next Stage 最终交付：Host 筛选、Readout 训练与归因

日期：2026-11-15。validation only；**没有打开 test**；未修改历史目录。  
服务器：`/home/zhoulihui/cspi_next_20261115`。本地归档：`E:/Z/CSPI_NEXT_20261115`。  
结果文件：`NEXT_RESULTS.json`、`NEXT_RESULTS.md`、`SCREEN_STATUS.json`、各 run 的 `summary.json/curve.jsonl/per_edge_*`。

---

## 0. 结论（先给裁决）

1. **Host 有真实收益**：NCNC 200 epoch 的三图平均 H100 明显高于 NCNC20/100；Cora/Citeseer 在 100 epoch 已饱和，PubMed 到 200 仍有收益。Host 收益来自 **训练预算/收敛**，不是新结构。
2. **NCNC200 可与 OCN 竞争但不全面超过**：Cora +0.0082、Citeseer +0.0205，PubMed −0.0127（同 split、同 evaluation；OCN 官方预算）。
3. **RTCRE（Role-Typed Candidate Relation Encoder）没有通过独立贡献门槛**：
   - 强 Host 上 real 相对 none 只有 +0.0038（Cora）/ +0.0044（Citeseer），PubMed +0.0002（seed0）；
   - real 未稳定超过 unary/shuffled；Cora H20/pAUC 被 unary 超过；Citeseer real 与 shuffled 接近；
   - CN-matched 加权后 real 明显变差（Cora AP .799→.622、AUC .851→.763；PubMed AP .881→.797）；
   - Host×Readout 交互为负：弱 Host 上 readout 增益 +3.2/+3.1/+6.8 pp，强 Host 上只剩 +0.57/+0.22/+0.02 pp。
4. **因此不推荐冻结 RTCRE**。唯一验证有效的完整模型是 **NCNC200 host-only**（或 host + unary/校准读出，但后者不是结构创新，只是校准）。若需要“自己的结构贡献”，必须重新设计 readout，目标应是 **CN>0 / CN-matched 困难负例**，而不是 pooled H100。
5. **HL-GNN 仍是外部强基线**：其官方 Planetoid split 与 CSPI split 不同，当前不能混表；需先做 split 适配再比较。其 Cora/Citeseer H100 仍高于 NCNC200。

---

## 1. Host 筛选（同一 split、配对 seed、统一 validation）

### 1.1 三数据集 seed0 筛选

| Dataset | NCNC20 H100 | NCNC100 H100 | NCNC200 H100 | OCN official H100 |
|---|---:|---:|---:|---:|
| Cora | .8444 | .9203 | .9222 | .8988 |
| Citeseer | .9231 | .9560 | .9560 | .9355 |
| Pubmed | .6855 | .8186 | .8296 | .8497 |

- Cora/Citeseer 在 100 epoch 已基本饱和；PubMed 到 200 仍提升。
- OCN 与 CSPI 使用同一 split（`config.json source_split` 与 CSPI `split_hash` 一致），可直接比较。
- HL-GNN 使用 `do_edge_split` 官方 Planetoid split，不能与上表直接混算；仅作外部参考。

### 1.2 NCNC 20/100/200 三 seed 复核（H100 mean）

| Dataset | 20 ep | 100 ep | 200 ep |
|---|---:|---:|---:|
| Cora | .8539 | .9064 | .9070 |
| Citeseer | .9216 | .9531 | .9560 |
| Pubmed | .7320 | .8270 | .8370 |

完整 200-epoch 指标（mean of 3 seeds）：

| Dataset | H20 | H50 | H100 | AP | AUC | pAUC@1% |
|---|---:|---:|---:|---:|---:|---:|
| Cora | .6578 | .8324 | .9070 | .9371 | .9637 | .7279 |
| Citeseer | .7949 | .8901 | .9560 | .9616 | .9771 | .7999 |
| Pubmed | .5578 | .7254 | .8370 | .9788 | .9885 | .8306 |

- 相对 CSPI exact（B0-40 + partition + route）：Cora .9020→.9070、Citeseer .9480→.9560、PubMed .8266→.8370。收益主要来自 host 预算，而不是 partition/readout。
- NCNC200 vs OCN：Cora +.0082、Citeseer +.0205、PubMed −.0127。不能说全面超过 OCN。
- HL-GNN 外部参考：Cora H100 .9494、Citeseer .9729（官方 split；不可直接同表）。NCNC200 仍明显低于 HL-GNN。

**Host 结论**：NCNC200 是当前最强可集成 Host；但它本质上是 **NCNC 训练预算增强**，不是新的网络结构。不得把 Host 提升包装成原创结构贡献。

---

## 2. Readout 设计、训练与结果

### 2.1 设计：RTCRE

固定 K=12 候选，冻结 Host 输出 `h` 与 base score。对每个候选 `k`：

```text
x_k = W_p h[c_k]
z_k = MLP([x_k, x_k * p_k, p_k, valid_k, log(1+var_k), log(1+deg_k),
           mean_t response_kt, std_t response_kt, cn, role_k])
```

候选关系：

```text
rel_ij = [bridge_ij, 1[role_i != role_j], rho_ij,
          p_i p_j, |p_i-p_j|, |log deg_i - log deg_j|,
          cos(x_i,x_j), |rmean_i-rmean_j|, |rstd_i-rstd_j|, valid_i valid_j]
e_ij = <q z_i + k z_j + W_r rel_ij> / sqrt(w)
alpha_ij = softmax_j(e_ij)
z_i' = LayerNorm(z_i + U[z_i, sum_j alpha_ij V z_j])
```

角色平衡池化：

```text
z_L = sum_{role=0} softmax(z_k) z_k
z_R = sum_{role=1} softmax(z_k) z_k
r = MLP([z_L, z_R, |z_L-z_R|, z_L*z_R, context])
score = base_host + r          # r zero-init
```

假设：正例应有左右两侧相互支持、关系一致的候选证据；困难负例可能一侧偏置或关系不稳定。RTCRE 通过 typed relation attention 学习这种差异。

### 2.2 对照

| 对照 | 定义 |
|---|---|
| `none` | 不加 readout，只用 Host score |
| `summary` | 18 维候选摘要 + 2 层 MLP（641 params） |
| `mlp` | 展平候选特征 + MLP（约 23.6k params，容量控制） |
| `unary` | 同 RTCRE 结构，但 relation 输入置零；参数数完全相同（19,425） |
| `real` | 真实候选关系（RTCRE） |
| `shuffled` | role-preserving 反转 relation 行；保留关系多重集、破坏对应 |
| `hard` | 在 `real/unary/shuffled` 上加 top-1% 困难负例尾部损失 |

### 2.3 强 Host（NCNC200）三 seed 结果

| Dataset | none H100 | summary | mlp | unary | real | shuffled |
|---|---:|---:|---:|---:|---:|---:|
| Cora | .9070 | .9184* | .9222* | .9089 | .9108 | .9083 |
| Citeseer | .9560 | .9538* | .9560* | .9575 | .9604 | .9590 |
| Pubmed | .8296 | .8269* | .8260* | .8317 | .8299 | .8306 |

`*` 仅 seed0（未做多 seed），不能与三 seed 均值严格比较。

完整指标（三 seed 均值，Cora/Citeseer）：

| Dataset | readout | H20 | H50 | H100 | AP | AUC | pAUC |
|---|---|---:|---:|---:|---:|---:|---:|
| Cora | none | .6578 | .8324 | .9070 | .9371 | .9637 | .7279 |
| Cora | unary | .6774 | .8381 | .9089 | .9389 | .9642 | .7368 |
| Cora | real | .6692 | .8355 | .9108 | .9370 | .9648 | .7136 |
| Cora | shuffled | .6597 | .8324 | .9083 | .9365 | .9636 | .7256 |
| Citeseer | none | .7949 | .8901 | .9560 | .9616 | .9771 | .7999 |
| Citeseer | unary | .7956 | .8945 | .9575 | .9606 | .9774 | .7821 |
| Citeseer | real | .8007 | .9026 | .9604 | .9618 | .9778 | .7821 |
| Citeseer | shuffled | .7978 | .9018 | .9590 | .9606 | .9774 | .7696 |

PubMed 只有 seed0：none .8296、unary .8317、real .8299、shuffled .8306；real 不优于 unary。

### 2.4 困难负例损失

| Dataset | unary H100 | real H100 | shuffled H100 |
|---|---:|---:|---:|
| Cora | .9096 | .9083 | .9083 |
| Citeseer | .9626 | .9656 | .9626 |

Citeseer real 略高 +.0030；Cora real 低于 unary；仍低于 MDE（~1.5–2 pp）。困难负例损失没有把 RTCRE 变成稳定独立贡献。

### 2.5 Host × Readout 交互（seed0，H100）

| Dataset | weak host gain (NCNC20) | strong host gain (NCNC200) | Δ interaction |
|---|---:|---:|---:|
| Cora | +.0323 | +.0057 | −.0266 |
| Citeseer | +.0308 | +.0022 | −.0286 |
| Pubmed | +.0681 | +.0002 | −.0679 |

**负交互**：Host 越强，readout 增益越小。这与“readout 主要在补偿 host 弱结构”一致，而不是独立结构贡献。

---

## 3. 困难负例 / CN 组成

读出的 pooled 提升没有通过困难负例检验：

| Dataset | readout | CN-weighted AP | CN-weighted AUC | CN-weighted pAUC |
|---|---|---:|---:|---:|
| Cora | none | .7993 | .8509 | .7452 |
| Cora | real | .6215 | .7626 | .6033 |
| Citeseer | none | .9517 | .9631 | .8071 |
| Citeseer | real | .9256 | .9467 | .7931 |
| Pubmed | none | .8811 | .9429 | .6033 |
| Pubmed | real | .7973 | .9178 | .5515 |

- 负池仍为 99.6–99.9% CN=0；正例 CN=0 比例 63.6%/72.5%/76.3%。
- top-100 高分负例仍是 96%/99%/92% CN=0。
- 因此 pooled H100 的 +0.4 pp 不能称为结构泛化；CN-matched 下 real 明显变差。

---

## 4. 最终推荐

### 4.1 唯一验证有效的完整模型：NCNC200 host-only

```text
h = GCN3(X, A_train)
s(u,v) = NCNC_depth1(h, G_train, (u,v))
```

- 三 seed H100：Cora .9070、Citeseer .9560、PubMed .8370。
- 相对 OCN：Cora +.0082、Citeseer +.0205、PubMed −.0127。
- 这不是新的结构模型；它是 NCNC 的充分训练版本。**不得声称原创结构贡献。**

### 4.2 不推荐冻结 RTCRE

- real 相对 none：Cora +.0038、Citeseer +.0044、PubMed +.0002（seed0）。
- real 相对 unary/shuffled：Cora +.0019/+.0025；Citeseer +.0029/+.0014；PubMed −.0018/−.0007。
- H20/pAUC 不稳定；CN-weighted 明显下降；host×readout 负交互。
- 结论：**删除 RTCRE 作为主模型**，保留为负结果/对照。

### 4.3 如果必须保留一个轻量读出

`unary`（参数匹配、关系输入置零）在强 Host 上更稳定：

- Cora .9089、Citeseer .9575、PubMed .8317（seed0）；Cora pAUC .7368。
- 但它是单候选/校准读出，不是独立结构创新；只能作为工程读出，不能作为论文核心。

### 4.4 下一轮真正值得做的 Readout 方向

Stage 0 + 本轮结果表明，下一步 readout 必须针对 **CN>0 / CN-matched 困难负例**，而不是 pooled H100。可检验的设计方向（尚未训练，不能写成结果）：

1. **Hard-negative candidate contrast**：在同一 query 内，对高分负例与正例做候选角色/关系配对，学习“缺少哪一侧/哪种关系”导致误报。
2. **Role-balanced evidence recovery**：显式建模左右两侧证据的相互支持，而不是普通计数或 logistic 校准。
3. **CN-matched objective**：训练/验证目标直接使用 CN 匹配或 CN>0 子群，避免 CN=0 组成主导。
4. 任何新 readout 必须同时通过：`real > unary/shuffled/parameter-matched MLP`、H20/pAUC 不退化、CN-weighted 不退化、host×readout 交互不为负；否则删除。

---

## 5. 模块贡献矩阵（本轮）

| 模块 | 证据 | 裁决 |
|---|---|---|
| Host 训练预算（20→100/200） | Cora .8539→.9070；Citeseer .9216→.9560；PubMed .7320→.8370 | **真实收益；但非新结构** |
| NCNC200 vs OCN | +.0082/+.0205/−.0127 | 有条件竞争；PubMed 仍落后 |
| NCNC200 vs HL-GNN | HL-GNN 官方 split .9494/.9729 | 外部更强；split 不适配，不能同表 |
| RTCRE real vs none | +.0038/.0044/+.0002 | 小、低于 MDE |
| RTCRE real vs unary | +.0019/+.0029/−.0018 | 不稳定 |
| RTCRE real vs shuffled | +.0025/+.0014/−.0007 | 不稳定 |
| hard-negative loss | Cora real 低于 unary；Citeseer +.0030 | 未形成独立贡献 |
| CN-weighted | real 大幅下降 | **pooled 提升是组成效应** |
| Host×Readout | Δ_int −.0266/−.0286/−.0679 | **负交互；readout 补偿 host** |

---

## 6. 与最近邻工作的差异

- **Host**：NCNC200 是 NCNC 的充分训练版本，不构成新方法；与 NCNC/OCN/HL-GNN 无结构差异。
- **RTCRE**：候选关系编码 + typed attention + role-balanced pooling，与 set/subgraph GNN 同族；当前没有证据证明它比 unary/shuffled 有独立结构贡献；**不作为创新点**。
- **OCN**：同 split 结果更强于 NCNC200 的 PubMed；不能声称全面超越。
- **HL-GNN**：官方 split 仍显著高于 NCNC200；需适配 split 后才能做同表比较。
- 不得声称 first EBM/logZ/cardinality/cavity/learned inference/candidate relation；RTCRE 未通过控制，不能包装。

---

## 7. 外部基线复核计划

| Baseline | 当前状态 | 下一步 |
|---|---|---|
| NCNC | 本机已有；本轮完成 20/100/200 | 作为 host/预算基线 |
| OCN | 同 split 9 fit 已有；H100 .8988/.9355/.8497 | 直接同表比较；不再重跑已完成项 |
| HL-GNN | 官方 Planetoid split；Cora .9494/Citeseer .9729 | **先适配 CSPI split/负例**，再同表；不能直接混表 |
| BUDDY/ELPH | 代码存在 | 同 split 适配；预计算成本单列 |
| MPLP/MPLP+ | 代码缺失/无网络 | 文献参考；或用户提供代码后 pilot |
| Neo-GNN | 仅 run 目录，无官方代码 | 文献参考 |
| SEAL | feasibility only；DGL 缺失 | 文献参考；per-edge 成本过高 |
| citation2/ppa/ddi | 数据缺失、无网络、磁盘 3.9G | 当前不可执行；需数据/磁盘/更大 GPU |
| Amazon Photo/Computers | 本地 npz，未上传/未建 cache | 下一阶段上传后跑；非官方 split，报 MRR/AP/AUC |

---

## 8. 实验矩阵、fit 数量与预算（实际执行）

| 阶段 | 内容 | Runs | 说明 |
|---|---|---:|---|
| Host grid | NCNC20/100/200 × 3 datasets × 3 seeds | 27 | 全部完成；H100 见上 |
| Cache prep | e20/e200 × 3 datasets seed0 + Cora/Citeseer e200 seeds1/2 | 10 | 固定 K=12 candidate；4-view response |
| Readout seed0 | 2 hosts × 3 datasets × 6 kinds | 36 | none 不训练；其余 20 epochs |
| Readout multi | Cora/Citeseer e200 seeds1/2 × 4 kinds | 16 | none 不训练 |
| Hard readout | Cora/Citeseer e200 seeds0–2 × 3 kinds | 18 | top-1% hard-negative loss |
| OCN | 已有 3 datasets × 3 seeds | 9 | 复用，不重跑 |
| HL-GNN | 已有 Cora/Citeseer × 3 seeds | 6 | 不同 split，外部参考 |

- 新训练 runs：27 host + 30 screen-trained + 12 multi-trained + 18 hard = **87 trained fits**；总 runs 97（含 none）。
- GPU：约 1 小时（host 约 30 min；readout 约 10 min；cache 约 20 min）。
- 显存：host 峰值 Cora 141 MiB、PubMed 534 MiB；readout 未出现 OOM。
- 磁盘：新增约 5 GiB；当前剩余 3.9 GiB；不再启动大训练。所有新 checkpoint/日志保留，未删除历史。
- 校准参数均使用其他 seed 拟合、held-out seed 报告；没有在同一验证集拟合并报告。
- 没有 test 访问。

---

## 9. 不能主张

- 不能声称 RTCRE 或 candidate relation 有独立结构贡献；它没有通过 unary/shuffled/参数匹配控制。
- 不能把 NCNC200 的预算收益包装成新架构/新结构创新。
- 不能声称 NCNC200 全面超过 OCN/HL-GNN；PubMed 仍低于 OCN，HL-GNN 仍更高。
- 不能用 pooled H100 的提升掩盖 CN-matched 指标下降。
- 不能把 HL-GNN 的官方 split 数字与 CSPI split 直接同表。
- 不能声称 9 数据集、collab、citation2/ppa/ddi 或 test 结果。
