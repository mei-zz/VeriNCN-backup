# CSPI Stage 0 最终交付：机制筛选、证据矩阵、瓶颈归因与下一轮最小训练

日期：2026-11-15。范围：仅使用已有 checkpoint、逐边结果、same-checkpoint 势和 validation；**没有启动训练、没有修改服务器历史结果、没有打开 test**。

服务器产物：`/home/zhoulihui/cspi_stage0_20261115/`  
本地归档：`E:/Z/CSPI_STAGE0_20261115/`  
核心文件：`STAGE0_REPORT.md`、`STAGE0_FACTS.json`、`STAGE0_PARTITION_SUMMARY.json`、`STAGE0_ANALYSIS.json`、`TAIL_PROBE.json`、`MATH_CHECKS.json`、`COLLAB_AUDIT.json`、`COLLAB_SHA256_MANIFEST.csv`、`EVIDENCE_MATRIX.csv`、`per_query_*.parquet`。

Stage 0 是机制筛选，不是“删除模块”的绝对门槛。固定 checkpoint 的干预结果不能替代重训练消融；MDE 不作为删除模块的绝对阈值。以下结论区分“已证实”“未识别”“数学上死掉”。

---

## 1. 实际诊断结果

### 1.1 证据矩阵（best，3 seed 均值，validation）

| 数据集 | 方法 | H20 | H50 | H100 | AP | AUC | pAUC@1% |
|---|---|---:|---:|---:|---:|---:|---:|
| Cora | NCNC | .6578 | .7894 | .8912 | .9259 | .9580 | .6895 |
| Cora | B2 | .6572 | .7913 | .8899 | .9226 | .9577 | .6751 |
| Cora | Row | .6420 | .8096 | .9070 | .9290 | .9631 | .6728 |
| Cora | unary_capacity | .6781 | .8134 | .9007 | .9258 | .9621 | .6650 |
| Cora | CSPI exact | .6768 | .8210 | .9020 | .9240 | .9628 | .6480 |
| Cora | CSPI meanfield | .6736 | .8197 | .9020 | .9237 | .9627 | .6485 |
| Citeseer | NCNC | .7788 | .8740 | .9370 | .9540 | .9736 | .7671 |
| Citeseer | B2 | .7817 | .8740 | .9377 | .9542 | .9737 | .7661 |
| Citeseer | Row | .7590 | .8923 | .9480 | .9534 | .9747 | .7358 |
| Citeseer | unary_capacity | .7348 | .8828 | .9407 | .9481 | .9732 | .7230 |
| Citeseer | CSPI exact | .7436 | .8886 | .9480 | .9509 | .9748 | .7299 |
| Citeseer | CSPI meanfield | .7414 | .8879 | .9480 | .9502 | .9751 | .7347 |
| Pubmed | NCNC | .4918 | .6925 | .8087 | .9763 | .9883 | .8022 |
| Pubmed | B2 | .5193 | .6905 | .8137 | .9771 | .9884 | .8084 |
| Pubmed | Row | .5232 | .7006 | .8240 | .9786 | .9892 | .8153 |
| Pubmed | unary_capacity | .5154 | .7116 | .8280 | .9775 | .9888 | .8125 |
| Pubmed | CSPI exact | .5353 | .7173 | .8266 | .9781 | .9890 | .8161 |
| Pubmed | CSPI meanfield | .5456 | .7163 | .8269 | .9781 | .9890 | .8168 |

结论：

- CSPI exact 在 Cora 低于 Row（.9020 vs .9070），Citeseer 与 Row 持平（.9480），PubMed 略高（.8266 vs .8240）。
- unary_capacity 在 PubMed 高于 exact（.8280 vs .8266），Cora/Citeseer 接近；参数匹配的单候选容量控制已经解释大部分“结构收益”。
- exact 与 meanfield 的三项主指标几乎相同；exact 不再是默认候选。

### 1.2 通道分解（same checkpoint，路径积分）

| 数据集 | unary | pair | cover | triad |
|---|---:|---:|---:|---:|
| Cora | .482 | .215 | .283 | .008 |
| Citeseer | .550 | .189 | .205 | .005 |
| Pubmed | .437 | .222 | .323 | .001 |

- 通道份额是沿着一条 class path 的敏感性，不是独立因果贡献；unary 是最大通道，pair+cover 合计约 42–56%，triad 可忽略。
- D_out RMS 约 3.25–5.14；D_in RMS 约 3.38–6.21；A1 RMS 约 .22–.67。
- 17 步路径积分的通道闭合误差约 2.3e-6；9 步逐边诊断也可用。

### 1.3 单类变分误差与抵消

| Case | g+ RMS | g− RMS | class gap corr | cancellation mean | cancellation >0.8 |
|---|---:|---:|---:|---:|---:|
| Cora s0 | .0142 | .0425 | .702 | .510 | .162 |
| Cora s1 | .0247 | .0460 | .689 | .690 | .396 |
| Cora s2 | .0276 | .0426 | .882 | .772 | .639 |
| Citeseer s0 | .0145 | .0229 | .741 | .526 | .312 |
| Citeseer s1 | .0215 | .0239 | .281 | .563 | .337 |
| Citeseer s2 | .0203 | .0422 | .126 | .465 | .238 |
| Pubmed s0 | .0378 | .0314 | .713 | .535 | .333 |
| Pubmed s1 | .0337 | .0252 | .651 | .612 | .369 |
| Pubmed s2 | .0329 | .0314 | .546 | .544 | .280 |

- 两类 variational gap 都只有 .01–.05，而 D_out RMS 为 3–5；exact−MF 的最终修正被两类差分、K 归一化和 route 进一步缩小。
- 两类 gap 有时同向（Cora s2 corr .882，cancel .772），有时不同向（Citeseer s2 corr .126，cancel .465）；不存在统一“完全 common-mode”结论，但量级不足以改变排序。
- 这不是“joint inference 不存在”，而是“在现有 3 seed、当前读出和当前训练目标下不可识别/不可测量”。

### 1.4 D0：去掉 query-level 残差成分

对 `residual = raw − base` 用 query-level 协变量（base、ref、route、logCN、log degree、Kvalid、nL/nR、single-side、posterior dispersion/entropy）做 cross-seed ridge 预测；不使标签。`partition` 列只对 partition score 做同样处理。

| 数据集 | R² | 原 H100 | 去 residual H100 | 去 partition H100 | 原 pAUC | 去 residual pAUC | 去 partition pAUC |
|---|---:|---:|---:|---:|---:|---:|---:|
| Cora | .199 | .9020 | .8691 | .8931 | .6480 | .5905 | .6355 |
| Citeseer | .688 | .9480 | .9319 | .9502 | .7299 | .6611 | .7262 |
| Pubmed | .275 | .8266 | .8100 | .8188 | .8161 | .7963 | .8140 |

- Citeseer：partition 的 H100 贡献几乎完全可由 query-level 协变量复现（.9502 ≥ .9480），pAUC 也只差 .0037；强证据表明它是 query-level 校准，而非候选特异结构。
- Cora：去掉 partition 损失约 .009 H100、.0125 pAUC；仍有少量候选特异成分。
- PubMed：去掉 partition 损失约 .008 H100、.002 pAUC；大部分是 query-level/弱信号。
- 去掉整个 residual 损失更大，但其中混有 SB anchor/route 交互，不能把全部损失归给 partition。

### 1.5 D1：候选级后验与困难样本

- posterior dispersion 均值：Cora .027–.109，Citeseer .029–.043，PubMed .027–.109；候选级后验差异很小。
- posterior contrast RMS：Cora .23–.49，Citeseer .28–.57，PubMed .14–.25；PubMed 尤其接近 query-level。
- 与 D_out 的相关：Cora .30–.74，Citeseer .27–.69，PubMed −.08–.44；后验对比不是稳定的候选级机制。
- top-100 高分负例：93–98% 是 CN=0，平均 degree 低（Cora 1.7、Citeseer 1.0、PubMed 3.2）；partition 提升了约 54–58% 的 top FP 排名。
- bottom-100 正例：98–99% 是 CN=0，平均 degree 低；约 45–56% 被 partition 降级。
- 结论：当前收益/损失主要集中在 CN=0、低 degree 的“冷”pair；不是多候选结构见证。

### 1.6 D2：CN、degree、候选规模

- 负池几乎全是 CN=0：Cora 99.6%，Citeseer 99.9%，PubMed 99.8%。
- 正例 CN=0 比例：Cora 63.6%，Citeseer 72.5%，PubMed 76.3%。
- CN>0 组几乎没有负例：Cora 7.3、Citeseer 1.7、PubMed 12.7（平均每 seed）；within-CN>0 AUC 无意义。
- 按正例 CN 分布重加权负例后，AP/AUC/pAUC 大幅下降：
  - Cora：AP .585，AUC .785，pAUC .539（原 .924/.963/.648）。
  - Citeseer：AP .656，AUC .853，pAUC .530（原 .951/.975/.730）。
  - PubMed：AP .791，AUC .920，pAUC .554（原 .978/.989/.816）。
- Kvalid 四分位 H100：Cora .964→1.0，Citeseer .978→1.0，PubMed .794→.875；degree 四分位也显示类似混杂。候选规模和 degree 是重要的 query-level 协变量。

### 1.7 D3：Route 前后排序

| 数据集 | base H100 | final H100 | raw (w=1) H100 | ref (w=0) H100 | ref0 H100 | route mean | w≤1 比例 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Cora | .8779 | .9020 | .9032 | .8849 | .9001 | .889 | 1.000 |
| Citeseer | .9267 | .9480 | .9480 | .9355 | .9443 | .703 | 1.000 |
| Pubmed | .7987 | .8266 | .8180 | .8029 | .8269 | .574 | 1.000 |

- route 在所有 query 上 w≤1，是向 B2 的纯收缩；不是外推，也不是联合信息开关。
- raw（w=1）在 Cora/Citeseer 的 H100 略高或持平，PubMed 略低；route 对 pAUC/H20 有不同方向的影响。
- 用 base 替换 B2 reference（ref0）后 H100 基本不变；Citeseer 下降约 .004。B2 reference 不是强承载信号。
- rank correlation：raw–final .9998/.9967/.9925；base–final .955/.935/.978；ref–final .956/.923/.987；D_in–final .761/.807/.987；A1–final .984/.995/.9997。Route 主要是尺度校准，不是重排序机制。

### 1.8 D4：D_in / A1 与同容量简单校准

cross-seed oracle 校准使用其他 seed 的 validation 标签，是诊断上界，不是可选模型。

| 数据集 | 读出 | H20 | H50 | H100 | pAUC |
|---|---|---:|---:|---:|---:|
| Cora | original | .6768 | .8210 | .9020 | .6480 |
| Cora | din_affine | .6806 | .8223 | .9007 | .6500 |
| Cora | a1_affine | .6268 | .8052 | .8880 | .6416 |
| Cora | simple_channel_logistic | .6654 | .8140 | .8931 | .6620 |
| Cora | simple_cov_logistic | .6521 | .8027 | .8899 | .6735 |
| Citeseer | original | .7436 | .8886 | .9480 | .7299 |
| Citeseer | din_affine | .7458 | .8923 | .9480 | .7275 |
| Citeseer | a1_affine | .6864 | .8352 | .9414 | .7052 |
| Citeseer | simple_channel_logistic | .7963 | .8996 | .9487 | .7692 |
| Citeseer | simple_cov_logistic | .7106 | .8842 | .9465 | .7231 |
| Pubmed | original | .5353 | .7173 | .8266 | .8161 |
| Pubmed | din_affine | .5413 | .7128 | .8236 | .8159 |
| Pubmed | a1_affine | .5200 | .7062 | .8120 | .8100 |
| Pubmed | simple_channel_logistic | .5196 | .6948 | .8068 | .8094 |
| Pubmed | simple_cov_logistic | .5029 | .6907 | .8071 | .8056 |

- D_in affine 不提高 H100；A1 更差。
- Citeseer 上，8 参数 channel logistic 在 H20/pAUC 明显优于 D_in 和原模型；这说明“联合推理”没有提供简单通道重加权之外的增益。
- 因此不能仅凭 D_in 的局部指标改善归因于联合推理；同容量简单校准已经能复现/超过。

### 1.9 D5：B2 reference

- ref0（base 替代 B2）H100：Cora .9001 vs .9020，Citeseer .9443 vs .9480，PubMed .8269 vs .8266。
- B2 reference 只在 Citeseer 有小幅作用；不是当前主要收益来源。
- Route/B2 reference 应作为校准/集成对照，不作为结构机制。

### 1.10 D6：CN-matched 评估

- 见 1.6：按正例 CN 分布重加权后，AP/AUC/pAUC 全面下降；当前 pooled 指标主要衡量 CN=0 排序。
- 任何“结构收益”必须在 CN=0、CN>0、degree、Kvalid、single/double-side 分层报告；不能只报 pooled H100。

### 1.11 D7：prior eta

- prior RMS 在 seed 间差异很大：Cora .28–.76，Citeseer .015–.25，PubMed .037–.928；prior share 从 .025 到 .989。
- 不能说 prior 全局 inert；它是 seed-dependent 的，需要 flat/absolute/role-agnostic 控制，但当前优先级低于 host/readout。

### 1.12 D-HCP0：候选 tail

| 数据集 | tail mass mean | median | p90 | tail count | Spearman(tail,residual) | Spearman(tail,partition) |
|---|---:|---:|---:|---:|---:|---:|
| Cora | .042 | 0 | .069 | 1.87 | .316 | −.135 |
| Citeseer | .019 | 0 | 0 | .86 | .364 | −.236 |
| Pubmed | .126 | 0 | .541 | 4.15 | .114 | .134 |

- Cora/Citeseer 的 tail 在大多数 query 为 0；PubMed 有 tail，但与 partition 的相关性弱/不一致。
- HCP core–tail 没有 Stage 0 支持；任何 tail 工作必须先建立新的 response/candidate cache，并做 tail-swap 对照。

### 1.13 数学检查

- zero coupling：exact == MF == Σ softplus(field)，最大差 8.9e-16。
- generic potentials：exact−MF gap ≥0，最大 .0162。
- 路径通道闭合：17 步最大 2.3e-6。
- V−=0：D_in == D_out，A1 == 0（精确 0）。
- all-invalid residual 0；candidate permutation 0；role swap 0。
- 未发现 partition/Potts 实现的数值错误。

---

## 2. 核心模块证据矩阵

| 模块 | Stage 0 证据 | 裁决 |
|---|---|---|
| Host（NCNC/GCN + base） | CSPI exact 不高于 Row（Cora −.005；Citeseer 0；PubMed +.0026）；HL-GNN/OCN headroom 更大 | **最大瓶颈；必须单独升级/预算对照** |
| B2/B3/D/R anchor | B2 接近 full；Row 强；B2/B3/D/R 未单独隔离 | 背景/基线；不作为原创贡献 |
| prior η | RMS/占比 seed-dependent，.025–.989 | 保留但需 flat/absolute 控制；当前优先级低 |
| unary field | 通道占比 .44–.55；unary_capacity PubMed .828 > exact .827 | **实际载体**；不能声称独立结构创新 |
| same-side J | pair 占比 .19–.22；Cora no_pair .907 > exact .902 | 弱/未证实；不能单独主张 |
| cross-side J | 无 No-Cross；pair_null .905 Cora | 未证实；保留为控制 |
| coverage | 占比 .20–.32；Cora no_card .907 > exact .902 | 不支持独立贡献 |
| triad | 占比 <.008 | **死掉** |
| two-class partition | exact≈MF；A1 秩亏；D0 Citeseer 可去掉 partition | **作为机制死掉；最多保留单类特征生成器** |
| exact/MF | 最终指标相同；routed logit RMS .004–.010 | exact 退出默认；MF 为默认 |
| route | w≤1 100%；raw≈final；ref0≈ref | 纯校准/收缩；冻结并消融 |
| negative composition | CN=0 99.6–99.9%；CN 重加权后 AP/AUC/pAUC 崩溃 | **一阶评估混杂；必须分层报告** |
| tail/K32/HCP | tail mass 多数为 0；相关弱 | **当前无支持；不训练** |
| D_in | H100 不升；简单校准更强 | 不作为主读出 |
| A1 | H100 下降；秩亏 | **死掉** |
| simple channel calibration | Citeseer H20 +.053、pAUC +.039 | 作为读出对照/候选 fallback |
| 数学实现 | zero coupling/permutation/role/invalid/path closure 通过 | 实现正确 |

---

## 3. 性能瓶颈归因（按优先级）

1. **Host / 训练预算（最大）**：CSPI 在 Cora 低于 Row，Citeseer 持平，PubMed 仅 +.0026；exact 与 MF 相同；HL-GNN/OCN 的已复现/公开 headroom 远大于 partition 的 1 pp 量级。当前首先要把 host 和训练预算做公平对照，不能继续在 K=12 分区上叠模块。
2. **Readout / calibration（第二）**：8 参数 channel logistic 在 Citeseer H20/pAUC 显著超过 D_in；D0 在 Citeseer 可直接去掉 partition。说明“读出/校准”比“联合推理”更有解释力。
3. **负例组成 / 评估（第三，且是一阶混杂）**：负池 99.6–99.9% CN=0；CN 重加权后 AP/AUC/pAUC 崩溃。任何 pooled H100 提升都可能只是 CN=0 冷 pair 的排序变化。
4. **候选结构因子（最低）**：unary 主导；pair/cover 弱；triad 死；two-class 死；tail 无支持。Stage 0 不支持继续训练 HCP/LRT/CFI/D_in。

---

## 4. 最值得优化的完整架构

### 4.1 主候选：CSPI-H（Host-upgraded Single-class Witness Readout）

> 这是下一轮**待验证**的完整候选，不是已获性能证明的模型。Host 升级的收益必须单独报告，不能算作原创结构贡献。

```text
强 host（多阶结构编码器；HL-GNN/OCN 风格或宽结构 host，按 Stage A 选择）
  → 目标 pair 表示与 base score
  → K=12 固定候选 witness 集
  → 单类能量 E(z)=Σ f_k z_k + Σ J_ij z_i z_j + c0·cover(z)
       f = η + u；same-side J<0，cross-side J signed；无 triad
  → MF 推理（默认）；exact 仅诊断
  → prior-only null: logZ0 = logsumexp_z Σ η_k z_k
  → 读出 r = [(logZ−logZ0)/√(1+K), mean m, cov(m), H(m)/K,
                Σ|J_ij|m_i m_j, cover(m)]
  → zero-init gate γ(ctx)ᵀ r，加回 host pair score
```

关键点：

- **删除第二类**：two-class 在 Stage 0 不可识别；A1 秩亏；D_in 无 H100 增益。
- **删除 route/B2 reference 作为机制**：只保留为校准对照。
- **删除 triad**；coverage 只作为读出特征/控制。
- **单类 partition 只作为特征生成器**，不声称 joint inference/logZ 是收益来源。
- **Host 独立消融**：host-only、host+readout、host×readout 2×2；不能把 host 的收益写成新结构贡献。
- **同容量控制**：`independent` partition、同特征 MLP、8–16 参数 logistic calibration。
- **初始化**：γ 零初始化，step 0 精确复现 host pair score；所有结构头零初始化。
- **复杂度**：MF O(B·T·K²)，K=12；host 是主要成本；V100 16GB 可行。

### 4.2 Fallback：H* + calibrated row readout

如果单类 witness readout 不能超过同容量 `independent`/MLP/8 参数 calibration，则冻结：

```text
score = host_pair_score + g([base, ref, unary/prior, logCN, log degree, Kvalid,
                             nL/nR, single-side, post_disp, entropy])
```

- 8–16 参数，零初始化，严格复现 host。
- 论文主张转为“matched-capacity readout + evaluation composition”，而不是“结构 partition”。

### 4.3 不推荐的方向

- HCP/core-tail、K=32、cavity feedback、exact/logZ 作为贡献。
- D_in/A1 作为主读出。
- Route 作为 query-adaptive structure。
- Two-class 作为必要机制。
- 在 Cora/Citeseer 上继续加 pair/card 因子；Stage 0 已显示 lesions 不低于 full。

---

## 5. 下一轮最小但最有判别力的训练任务

### Stage A（0 GPU，先做）

用现有 `per_query_*.parquet` 完成：

1. 8–16 参数 logistic calibration on `[partition, unary, pair, cover, base, ref, route, logCN, log degree, Kvalid, nL, nR, single-side, post_disp]`，nested 2-of-3-seed 拟合，held-out seed 评估；报告 H20/H50/H100/pAUC。
2. CN-matched / degree-matched / Kvalid-stratified 指标，对所有已有 variant；不训练。
3. 计算 host headroom：复用已有 NCNC/B2/Row/HL-GNN（若协议匹配）结果；先做 split/negative 协议审计。

### Stage B（host screen，seed0，3 图，6 fits）

| Arm | Host | Readout | Epochs | 目的 |
|---|---|---|---|---|
| H0 | 当前 NCNC host | R0 current | 20 | 已存在，0 fit |
| H1a | 当前 host | R0 | 100/200 | 隔离预算 |
| H1b | 强 host（HL-GNN/宽结构） | plain | 20/100 | 隔离 host |

Gate：H1 胜 H0 ≥2 pp 平均 H100，且无数据集下降 >.5 pp；若 H1a 复现 H1b−H0 的 80%，选预算修正而非新 host。

### Stage C（readout 2×2，winner host，3 seeds，3 图，约 36 fits）

| Arm | Host | Readout | 控制 |
|---|---|---|---|
| R0 | winner | 当前/历史 partition | 参考 |
| R1 | winner | 8–16 参数 calibrated logistic | 同容量 |
| R2 | winner | 单类 witness readout | γ 零初始化 |
| R2i | winner | `independent` partition | 参数匹配 |
| C1 | winner | MLP on same features | 容量控制 |
| C2 | winner | no partition | 残差控制 |

Gate：
- R2−R2i ≥ +0.5 pp 平均 H100（这是唯一允许的结构主张）；
- R2 不低于 R1/C1；否则结构读出只是校准；
- 3 seeds 同号，paired bootstrap CI 在 ≥2 个 seed 排除 0；
- 报告 CN=0/CN>0、degree、Kvalid、best/last。

### Stage D（交互与外推，seed0）

- 2×2：{H0,H*}×{R0,R2}，Cora/Citeseer/PubMed + Amazon Photo/Computers + collab seed0；12 fits。
- `Δ_int = (H*R2−H*R0) − (H0R2−H0R0)`；只有 Δ_int>0 才能说 host 与 readout 有协同；否则收益归 host。
- 负例组成：50% CN-matched + 50% hard negatives，Citeseer/PubMed，3 seeds，6 fits；报告 pooled 与 CN-matched。

### Stage E（外部 baseline，协议审计后）

- NCNC、OCN、BUDDY、ELPH、HL-GNN（代码存在/可审计）；MPLP/Neo-GNN/SEAL 仅文献参考，除非提供代码/数据。
- collab seed0：先清理/重定向 6.77 GiB duplicate（需授权），offload 等价已通过；H50 单 seed 只作扩展性。
- Amazon Photo/Computers：上传本地 npz，建 cache，3 seeds，报 MRR/AP/AUC，明确 non-official。
- citation2/ppa/ddi：当前不可执行；不承诺。

### 预算

- Stage A：0 GPU，数小时。
- Stage B：约 12 min–1 h。
- Stage C：约 1–2 h。
- Stage D：约 1–2 h（collab 另计 5.4–6.1 h/seed）。
- Stage E：取决于外部 baseline；collab/Amazon 另计。

**不要运行**：tail/K32、cavity、exact-vs-MF 扩展、D_in/A1 主训练、route 机制、citation2/ppa/ddi、test。

---

## 6. Collab 缓存审计（只报告，不删除）

- `/home/zhoulihui/crsi_partition_20261114/research/responses/collab_s0`：**6.766 GiB**。
- `/home/zhoulihui/crsi_target_utility_20261114/research/responses/collab_s0`：**6.766 GiB**。
- 71/71 个共同文件 SHA-256 完全一致；逐文件 manifest：`COLLAB_SHA256_MANIFEST.csv`。
- 示例：`epoch1_batch0.pt`，206,670,150 bytes，SHA-256 `0c3e12dda0da7223efba67a6ca1f1c9ae5b3ff1ea496a82d7307bb42d77b2122`（两份相同）。
- source cache `collab_s0.pt`：1.919 GiB。
- 依赖：6 个 collab run config（B2/NCNC20/NCNC24/Row/Unary/Exact）+ 10 个 manifest/summary/scale 文件引用 partition cache。
- 当前无训练、GPU 空闲、磁盘 9.2 GiB、网络被阻断（pypi/ogb/github 不可达）。
- 安全清理建议：**不要删除** partition cache（仍被历史 run 引用）；更安全的候选是 byte-identical 的 utility cache 副本，可释放约 6.77 GiB，但必须：
  1. 确认无活动 run/未被 TUSR manifest 引用；
  2. 逐文件 SHA-256 清单已保存；
  3. 重定向/确认 source 路径；
  4. 重新核验 input_hash/graph_hash；
  5. 用户明确授权后才删除。
- 本次**没有删除任何文件**。

---

## 7. 外部 baseline 与新增数据集资源缺口

### 已有代码/可运行

- NCNC：`/home/collaborator/jsc_ncn_v2/NeuralCommonNeighbor`（148K）。
- OCN：`/home/zhoulihui/crsi_target_utility_20261114/external/OCN`（392K）。
- BUDDY：`/home/zhoulihui/DCDLP-main/PAPER_BUDDY_BASELINE_20261018/third_party/BUDDY_official`（336K）。
- ELPH：`/home/zhoulihui/DCDLP-main/PAPER_ELPH_BASELINE_20261019`（1.1M）。
- HL-GNN：`/home/zhoulihui/DCDLP_MAIN/HL-GNN-PDG-V0`（1.8M）；**协议/数据 split 必须先审计**，不能直接把 in-repo 数字当同条件结果。

### 缺失/阻塞

- MPLP/MPLP+、Neo-GNN 官方代码：未确认/仅有 run 目录；无外网，无法下载。
- SEAL：仅有 feasibility 记录；DGL 缺失；per-edge 子图成本高，当前不可行。
- ogbl-citation2/ppa/ddi：无 OGB 数据目录；无网络；citation2/ppa 需要更大显存/磁盘，当前不可执行。
- Amazon Photo/Computers：本地 `.npz` 存在（2–4 MB），未上传/未建 CSPI cache；没有官方 split，20 个 query-specific negatives，Hits@20 退化；只能报 MRR/AP/AUC 并标 non-official。
- 外部数据/代码补充需要：联网或用户上传；磁盘 ≥15–20 GiB；citation2/ppa 可能需要 ≥24–48 GB GPU；否则论文主张只能覆盖 3 引文图 + collab seed0 + Amazon 非官方。

---

## 8. 结论与边界

- Stage 0 **没有**发现实现错误；exact/MF、D_in/A1、路径通道、permutation/role/invalid 检查均通过。
- 当前 CSPI 的收益主要不是 exact joint inference，也不是 two-class/route/tail；更多是 host/容量/读出/CN=0 评估组成。
- 最值得投资的是 **host + 单类 witness readout**；但必须先做 host screen 和 2×2 host×readout，不能把 host 的收益写成结构贡献。
- 如果单类 readout 失败，最诚实的 fallback 是 **calibrated row readout + evaluation-composition analysis**；这不是失败，而是可发表的测量/校准贡献。
- 全部历史结果、失败日志、checkpoint 保留；test 关闭。

**不能主张**：first EBM/logZ/cardinality/cavity/learned inference；exact joint inference 是收益来源；two-class 必要；D_in/A1 提升；route 是 query-adaptive structure；coverage/triad 独立有效；tail/HCP；CSPI 全面超过 Row/OCN/HL-GNN；“9 datasets”或任何 citation2/ppa/ddi/test 数字。
