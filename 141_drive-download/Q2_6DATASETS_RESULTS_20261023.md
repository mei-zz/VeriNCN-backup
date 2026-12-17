# 6 数据集冷启动实验结果（已完成）

更新：2026-10-22 16:10（服务器时间）
状态：**实验完成**。cold1 主矩阵（citation/PubMed 3 seeds，扩展集 2 seeds；扩展集消融 1 seed）+ citation cold1–3 支持度边界（3 seeds）+ 外部 baseline + 内部分解。本文件只记录已落盘 result.json，不包含推测数字。未打开 canonical test。

## 0. 协议与口径

- 数据：CiteSeer / Cora / PubMed（citation，cold1–3，support k=1/2/3）+ Amazon-Computers / Amazon-Photo / Coauthor-CS（cold1，support k=1）。
- cold split：每数据集按 `cold_build.py` 采样 40% eligible 节点为 cold；每个 cold 节点只保留 k 条训练边作为 support，其余训练边全部 held-out 为 cold positives，并从 observed graph 移除。20 个 degree-matched 负例。大图 cold positives 上限 5000。**未打开 canonical test。**
- 训练：NCNC host（GCN64 + incn1cn1），20 epochs，20 train negatives/pos，seed 0–2。主表报 20-epoch；另报告 100-epoch 敏感性。
- 指标顺序：cold MRR → Hits@10 → AP → AUC → CE。均值 ± sd（seed 维度）。
- 预算等价性已验证：同一 seed 下，100-epoch 运行的 epoch-20 评估与专门 20-epoch 运行**逐位相同**（CiteSeer M0/OLD_L3、Cora OLD_L3 核对）。因此表中 `e100@20` 与 `e20` 可直接混合，来源在括号标注。
- Arms：M0 = host only；OLD_L3 = host + 33p L3 event-residual head；RAW_SET = structural residue；L3_RAW_SUM = RSF（L3+RAW）；SC_L3 = support gate（kmin≥3 时加 RAW）；L3_SHUFFLE = r 通道固定置换；COS_ONLY = 用 endpoint cosine 替换 event token；DEG_ADD = 仅 degree 残差。

## 1. cold1 主表（20 epochs，mean±sd，n=seed 数）

| dataset | arm | n | cold MRR | Hits@10 | AP | AUC | CE |
|---|---|---|---|---|---|---|---|
| CiteSeer | M0 | 3 | .7259±.0063 | .9556 | .5311 | .9196 | .2122 |
| CiteSeer | OLD_L3 | 3 | **.7924±.0115** | .9829 | **.6853** | **.9515** | **.1455** |
| CiteSeer | RAW_SET | 3 | .7709±.0069 | .9753 | .6371 | .9230 | .1745 |
| CiteSeer | L3_RAW_SUM | 3 | .7852±.0074 | .9809 | .6536 | .9299 | .1568 |
| CiteSeer | SC_L3 | 2 | .7936±.0081 | .9842 | .6794 | .9503 | .1500 |
| CiteSeer | COS_ONLY | 3 | .7678±.0014 | .9701 | .6332 | .9381 | .1579 |
| CiteSeer | L3_SHUFFLE | 2 | .7688±.0073 | .9709 | .6342 | .9383 | .1713 |
| CiteSeer | DEG_ADD | 3 | .7233±.0022 | .9599 | .5468 | .9215 | .1874 |
| Cora | M0 | 3 | .6043±.0070 | .9247 | .3645 | .8673 | .2894 |
| Cora | OLD_L3 | 3 | .6648±.0030 | .9565 | **.4915** | **.9040** | **.2084** |
| Cora | RAW_SET | 3 | .6588±.0033 | .9525 | .4237 | .8757 | .2370 |
| Cora | L3_RAW_SUM | 3 | **.6705±.0082** | **.9610** | .4395 | .8838 | .2220 |
| Cora | SC_L3 | 1 | .6720 | .9590 | .4700 | .9084 | .1808 |
| Cora | COS_ONLY | 3 | .6346±.0028 | .9366 | .4431 | .8843 | .2157 |
| Cora | L3_SHUFFLE | 1 | .6390 | .9419 | .4543 | .8910 | .2557 |
| Cora | DEG_ADD | 3 | .6076±.0099 | .9241 | .3662 | .8659 | .2512 |
| PubMed | M0 | 3 | .7510±.0092 | .9924 | .3955 | .9285 | .3360 |
| PubMed | OLD_L3 | 3 | **.8051±.0011** | .9937 | **.5415** | **.9466** | .2654 |
| PubMed | RAW_SET | 2 | .7962±.0049 | .9951 | .5161 | .9404 | **.2195** |
| PubMed | L3_RAW_SUM | 2 | .8038±.0022 | .9938 | .5211 | .9412 | .2214 |
| PubMed | SC_L3 | 2 | .8012±.0065 | .9935 | .5121 | .9466 | .2818 |
| PubMed | COS_ONLY | 2 | .7846±.0075 | .9932 | .4913 | .9399 | .2832 |
| PubMed | L3_SHUFFLE | 2 | .7818±.0033 | .9934 | .4905 | .9393 | .3093 |
| PubMed | DEG_ADD | 2 | .7652±.0007 | .9923 | .3882 | .9255 | .1872 |
| Amazon-Computers | M0 | 2 | .6034±.0385 | .9723 | .2443 | .8889 | .1764 |
| Amazon-Computers | OLD_L3 | 2 | .6178±.0376 | .9727 | .2644 | .8983 | .1776 |
| Amazon-Computers | RAW_SET | 1 | .5429 | .9602 | .1677 | .8488 | .2317 |
| Amazon-Computers | L3_RAW_SUM | 1 | .5360 | .9636 | .1694 | .8502 | .2072 |
| Amazon-Computers | SC_L3 | 1 | .5933 | .9736 | .2453 | .9003 | .1741 |
| Amazon-Computers | COS_ONLY | 1 | .6142 | .9772 | .2775 | .9054 | .1732 |
| Amazon-Photo | M0 | 2 | .6428±.0098 | .9906 | .3134 | .9218 | .1560 |
| Amazon-Photo | OLD_L3 | 2 | .6502±.0102 | .9883 | .3155 | .9208 | .1577 |
| Amazon-Photo | RAW_SET | 1 | .5900 | .9726 | .2324 | .8841 | .1828 |
| Amazon-Photo | L3_RAW_SUM | 1 | .6030 | .9774 | .2413 | .8906 | .1765 |
| Amazon-Photo | SC_L3 | 1 | .6183 | .9884 | .2727 | .9134 | **.1555** |
| Amazon-Photo | COS_ONLY | 1 | .6558 | .9914 | .3228 | .9217 | .1446 |
| Coauthor-CS | M0 | 2 | .7832±.0008 | .9854 | .6190 | .9533 | .1608 |
| Coauthor-CS | OLD_L3 | 2 | **.9183±.0046** | **.9989** | **.8406** | **.9850** | **.1001** |
| Coauthor-CS | COS_ONLY | 1 | .9132 | .9990 | .8381 | .9853 | .0920 |

已出结果的小结（只陈述已落盘数字）：
- **稳健核心（citation/PubMed，3 seeds）**：L3 的 cold MRR 相对 M0 为 CiteSeer +.0665（3/3）、Cora +.0605（3/3）、PubMed +.0541（3/3）；相对 COS_ONLY 为 +.0246 / +.0302 / +.0205（CiteSeer 2/3 seeds 的 CI>0，Cora 3/3，PubMed 1/1）。相对 L3_SHUFFLE 为 +.0236 / +.0258 / +.0233。相对 RAW 为 +.0215 / +.0060 / +.0089（Cora 不显著）。
- **扩展集（Amazon/Coauthor，2 seeds）**：L3 相对 M0 的均值增益为 Photo +.0074（seed0 +.0216、seed1 −.0066，1/2 同号）、Computers +.0144（seed0 +.0682、seed1 −.0394，1/2）、Coauthor +.1351（2/2，但 COS_ONLY .9132 vs L3 .9183，差 +.0051）。
- **扩展集上事件残差 r 无增量**：Photo L3−COS = −.0056（COS .6558 > L3 .6502）、Computers +.0036、Coauthor +.0051。三者的 L3 相对 host 的增益都可以由 endpoint cosine 解释。
- **SC-L3 没有稳健方法增益**：CiteSeer +.0012（同函数，噪声）、Cora +.0072（n=1）、PubMed −.0039、Computers −.0245、Photo −.0391；唯一正向是 CiteSeer cold3 +.0108（此时 SC 等于 RSF），Cora cold3 −.0030。
- **RSF（L3+RAW）在稠密图上明显有害**：Photo .6030 << L3 .6502、Computers .5360 << .6178；在 citation 上与 L3 接近（Cora .6705 略高、CiteSeer .7852 略低、PubMed .8038 略低）。

## 2. 冷-冷 vs 冷-暖（从已保存的 per-query scores 重算；all/cc/cw 为 seed 均值，配对 bootstrap 那一行为 seed0）

| dataset | arm | all MRR | cold-cold MRR | cold-warm MRR | cc/cw queries |
|---|---|---|---|---|---|
| CiteSeer | M0 | .7259 | .7286 | .7254 | 147 / 866 |
| CiteSeer | OLD_L3 | .7924 | .8055 | .7902 | 147 / 866 |
| CiteSeer | RAW_SET | .7709 | .7479 | .7748 | 147 / 866 |
| CiteSeer | COS_ONLY | .7678 | .7856 | .7648 | 147 / 866 |
| Cora | M0 | .6043 | .5592 | .6139 | 287 / 1347 |
| Cora | OLD_L3 | .6648 | .6305 | .6721 | 287 / 1347 |
| Cora | RAW_SET | .6588 | .6104 | .6691 | 287 / 1347 |
| Cora | L3_RAW_SUM | .6705 | .6311 | .6789 | 287 / 1347 |
| PubMed | M0 | .7573 | .8355 | .7372 | 2892 / 11263 |
| PubMed | OLD_L3 | .8047 | .8618 | .7900 | 2892 / 11263 |
| PubMed | RAW_SET | .7972 | .8132 | .7931 | 2892 / 11263 |
| Amazon-Photo | M0 | .6358 | .6335 | .6366 | 1182 / 3818 |
| Amazon-Photo | OLD_L3 | .6574 | .6859 | .6486 | 1182 / 3818 |

配对 bootstrap（CiteSeer cold1，per-query reciprocal rank，2000 次）：L3−M0 的 dRR 在 seed0/1/2 分别为 +.0462 [.0311,.0613]、+.0781 [.0615,.0950]、+.0753 [.0596,.0913]，三个 seed 的 95% CI 均不含 0。冷-冷与冷-暖同时为正。

分层的关键模式（已出 3 个数据集一致）：
- L3 相对 **RAW** 的优势集中在 **cold-cold**：CiteSeer +.0576（.8055 vs .7479）、Cora +.0201（.6305 vs .6104）、PubMed +.0486（.8618 vs .8132）；在 cold-warm 上仅 +.0154 / +.0029 / −.0031（PubMed 基本持平）。
- L3 相对 **COS_ONLY** 的优势在 cold-cold 与 cold-warm 都存在：CiteSeer +.0199 / +.0254，Cora +.0394 / +.0282，PubMed +.0117 / +.0228。
- 即：当一对查询的两个端点都只有极少量 support 边时，通用结构残差（RAW）几乎失效，而逐端点事件残差（L3）仍能提供信号；cosine 控制只能解释其中一部分。

但 L3 相对 RAW 的**整体**优势并不总是显著（per-query paired bootstrap，L3−RAW）：
- CiteSeer：seed0 +.0030 [−.0127,.0183]，seed1 +.0255 [.0085,.0429]，seed2 +.0360 [.0191,.0538]；cold-cold 分层 +.0585 [.0201,.0989]、+.0423 [−.0078,.0901]、+.0720 [.0246,.1167]。
- Cora：+.0081 [−.0056,.0216]、+.0051 [−.0084,.0190]、+.0046 [−.0097,.0187]，三个 seed 的整体 CI 都含 0；cold-cold 分层仅 seed1 的 CI 不含 0（+.0410 [.0072,.0754]）。
- 结论边界：L3 相对 **host / COS / SHUFFLE** 的优势是稳健的；相对 **RAW** 的优势集中在 cold-cold 且数据集相关（CiteSeer/PubMed 明显，Cora 不显著）。不能写成“L3 全面优于 RAW”。

## 3. 支持度边界（citation，k=1/2/3）

| dataset | M0 | OLD_L3 | RAW_SET | L3_RAW_SUM | COS_ONLY | 观察 |
|---|---|---|---|---|---|---|
| CiteSeer cold1 | .7259 (3) | .7924 (3) | .7709 (3) | .7852 (3) | .7678 (3) | L3 最高 |
| CiteSeer cold2 | .7866 (3) | .8330 (3) | .8276 (3) | .8379 (3) | .8172 (2) | RSF 最高 |
| CiteSeer cold3 | .8093 (3) | .8442 (3) | .8476 (3) | **.8531 (3)** | .8245 (3) | RSF/SC > L3（RAW 有益） |
| Cora cold1 | .6043 (3) | .6648 (3) | .6588 (3) | **.6705 (3)** | .6346 (3) | RSF 最高 |
| Cora cold2 | .7204 (3) | **.7451 (3)** | .7234 (2) | .7320 (2) | .7265 (2) | L3 最高 |
| Cora cold3 | .7130 (3) | **.7528 (3)** | .7277 (3) | .7400 (3) | .7326 (3) | L3 最高，RAW 有害 |
| PubMed cold1 | .7510 (3) | **.8051 (3)** | .7962 (2) | .8038 (2) | .7846 (2) | L3/RSF 接近 |

- L3 在 cold1/2 上领先 M0 的幅度为 +.025–.067；k=3 时 M0 本身变强（CiteSeer .8093, Cora .7130），L3 的优势缩小到 +.035–.040（CiteSeer +.0349, Cora +.0398）。
- RSF/SC 在 k=3 的表现分裂：CiteSeer cold3 RSF .8531 / SC .8550 > L3 .8442（+0.9–1.1 pt）；Cora cold3 RSF .7400 / SC .7498（2 seeds）< L3 .7528。因此“高 support 时加 RAW”不是稳健规则，SC 门控只在 CiteSeer 上略有益。
- COS_ONLY 在 k=1/2/3 都比 L3 低 .015–.030（CiteSeer/Cora；k=3 为 +.0197 / +.0202），说明 citation 上 r 的增量不依赖 k 的单调变化。

## 4. 外部 baseline（CN/AA/RA，cold1）

| dataset | CN MRR | AA MRR | RA MRR | 来源 |
|---|---|---|---|---|
| CiteSeer | .1984 | .2007 | .2007 | classic_cold.log |
| Cora | .1935 | .1960 | .1960 | classic_cold.log |
| PubMed | .1231 | .1235 | .1235 | classic_cold2.log |
| Amazon-Computers | .1568 | .1641 | .1647 | classic_cold2.log |
| Amazon-Photo | .1861 | .1951 | .1968 | classic_cold2.log |
| Coauthor-CS | .2035 | .2039 | .2040 | classic_cold2.log |

CN/AA/RA 在移除 support 后的 observed graph 上几乎失效（MRR≈.12–.20，Hits@10≈.04–.13）。所有已出 L3/M0 的 cold1 数据集上，L3 的 MRR 是 CN/AA/RA 的 3–5 倍。BUDDY 尚未适配 cold 协议，本表不包含 BUDDY；外部强 GNN baseline 是本轮证据的缺口。

## 5. 数据/支持度统计（用于解释数据集差异）

cold 节点取 eligible 节点的 40%（elig 定义：原度 ≥ k+2），因此下表 `cold frac` 是占全部节点的比例，不是 40%。

| dataset | n | cold nodes | cold frac | cold 原度中位数 | 全部节点度中位数 | support 比例 k/原度 | cold positives |
|---|---|---|---|---|---|---|---|
| CiteSeer cold1 | 3327 | 379 | .114 | 4 | 2 | 1/4 | 1013 |
| Cora cold1 | 2708 | 543 | .201 | 4 | 3 | 1/4 | 1634 |
| PubMed cold1 | 19717 | 2604 | .132 | 6 | 2 | 1/6 | 14155 |
| Amazon-Computers cold1 | 13752 | 5040 | .366 | 21 | 19 | 1/21 | 5000 (cap) |
| Amazon-Photo cold1 | 7650 | 2809 | .367 | 20 | 19 | 1/20 | 5000 (cap) |
| Coauthor-CS cold1 | 18333 | 5833 | .318 | 7 | 5 | 1/7 | 5000 (cap) |

三个扩展集的 support 比例远低于 citation（1/20 vs 1/4）。最终结果：Photo/Computers 的 L3−M0 均值仅 +.0074/+.0144 且 1/2 seeds 同号；Coauthor 的 +.1351 由 cosine 解释。即在这些低 support 扩展集上，L3 相对 host 的增益不稳定，事件残差 r 无增量。

## 6. 状态（截至 16:08）

已完成：
- 6 数据集 cold1 主表：M0/L3 在 citation 3 seeds、PubMed 3 seeds、扩展集 2 seeds；RAW/RSF/COS/DEG/SC 在 citation 3 seeds、扩展集 1 seed。
- 内部消融：COS_ONLY、L3_SHUFFLE、DEG_ADD、RAW_SET、RSF、SC_L3。
- 外部 CN/AA/RA 在 6 数据集 cold1。
- cold-cold / cold-warm 分层与 per-query paired bootstrap（CiteSeer/Cora/PubMed/Photo/Computers/Coauthor）。
- 100-epoch 敏感性（citation）与 epoch-20 等价性核对。

已补完：
- Citation cold3 seeds1–2 × 6 arms 已完成（cold3 表已是 3 seeds）。

未做（明确缺口）：
- BUDDY 未适配 cold 协议；warm no-regression 未在新数据集测试；5 seeds 未跑；PubMed cold2/3 已主动取消。

## 7. 解释边界

- 所有数字均为 cold split 的 observed-graph 评测，非 canonical test，不能与论文旧 test 数字混表。
- SC-L3 在 k=1/2 的评测函数等于 L3，cold1 上的微小差异来自训练期 RAW 分支对共享参数的梯度影响，属于运行噪声，不能写成“门控增益”。
- 20 vs 100 epoch：CiteSeer M0/RAW 在 100 epoch 略降、L3 上升；主表按协议用 20 epoch，100 epoch 只作敏感性，不择优。
- 扩展集只有 2 seeds，且 Photo/Computers 的 seed 方向相反；不能把它们写成“稳健提升”。

## 8. 判定：SCOPED(Q3)

独立审计 + 最终 6 数据集证据判定为 **SCOPED(Q3)**，不是 Q2 方法论文。决定性理由：
1. **只有 3/6 数据集稳健**：CiteSeer/Cora/PubMed 上 L3 > M0（3/3 seeds）且 L3 > COS_ONLY（+.0205–.0302，citation 2–3/3 seeds CI>0）。Amazon-Photo / Amazon-Computers 只有 1/2 seeds 同号，Coauthor 的 +.1351 完全由 cosine 解释。
2. **扩展集上事件残差 r 无增量**：L3−COS 为 Photo −.0056、Computers +.0036、Coauthor +.0051；三者相对 host 的增益都可以由 endpoint cosine 解释。
3. **L3 相对 RAW 的优势不稳健**：Cora 三个 seed 的整体 paired CI 都含 0；PubMed 均值 +.0089（seed0 bootstrap +.005 [.0009,.0093]）；CiteSeer 2/3 seeds。
4. **SC-L3 与 RSF 是负结果**：SC 在 PubMed/Computers/Photo 均低于 L3；RSF 在 Amazon 上比 L3 低 .07–.08 MRR。
5. **强外部 BUDDY 完成 6 数据集 × 3 seeds**：MRR 上 BUDDY 4/6 更高（CiteSeer +.050、Cora +.033、Computers +.007、Photo +.008），L3 只在 PubMed（+.042）与 Coauthor（+.055）更高。L3 在 AP/AUC/CE 上 4/6 占优，参数少 50–150×，但**不是性能 SOTA**。
6. **warm 不是全局不回退**：citation/PubMed 上 L3 优于 M0 与 COS；Amazon-Photo 上 L3 warm MRR .7933 < M0 .8215（−.0282）。

可站住的最强 claim（不是 SOTA）：
> 一个 33 参数的事件残差读出与 1.6–8M 参数的 BUDDY 竞争：MRR 在 PubMed/Coauthor 反超，AP/AUC/CE 在 4/6 数据集更好；在稀疏 citation/PubMed 上，r 还在 endpoint cosine 之上提供 +.015–.030 的 cold MRR，并集中在 cold-cold 子群。稠密同配的 Amazon/Photo 上 cosine 已足够，r 无增量，且 Photo 的 warm 会回退。

必须避免的 overclaim：
1. 不能写“6 数据集稳健 / SOTA / 全面超过 host、cosine 或 BUDDY”——扩展集 seed 反转，BUDDY 的 MRR 在 4/6 更高。
2. 不能写“support 密度决定 r 的增益”——同数据集 k=1→2→3 非单调，Coauthor 与 PubMed 的 ratio 接近但结论相反。
3. 不能写“自适应门控 / RSF 融合有效”——SC 无增益，RSF 在 Amazon 上有害。
4. 不能把 CN/AA/RA 的 .12–.20 MRR 当作强 baseline 论证；BUDDY 未适配。

论文定位建议：
- **安全路径（Q3）**：把 3 个 citation/PubMed 数据集作为主证据，把 Amazon/Coauthor 作为“边界/负结果”研究，主打“何时事件残差有用”的机制分析 + cold-cold 分层 + cosine 分解。
- **Q2 还缺**：BUDDY 外部强 baseline、新数据集 warm no-regression、5 seeds、以及一个能压过 cosine 控制的更强 r 变体。当前证据不支持 Q2 方法性 SOTA；若坚持 Q2，需要新方向而不是继续加 seed。

## 9. 事件残差 r 的增量：跨数据集相关，但不是 support 的单调律

用 L3−COS_ONLY（同一 33p 头，r 置零）作为 r 的增量。

跨数据集（cold1，support ratio = cold 节点 observed 平均度 / 原图平均度）：

| dataset | support ratio | L3 | COS | L3−COS | 显著 |
|---|---|---|---|---|---|
| CiteSeer | .248 | .7924 (3) | .7678 (3) | +.0246 | 2/3 seeds CI>0 |
| Cora | .246 | .6648 (3) | .6346 (3) | +.0302 | 3/3 seeds CI>0 |
| PubMed | .139 | .8051 (3) | .7846 (2) | +.0205 | mean 差值 +.0205；seed0 paired CI [.0117,.0179]（对应 seed0 的 +.0147） |
| Coauthor-CS | .147 | .9183 (2) | .9132 (1) | +.0051 | 否 |
| Amazon-Photo | .050 | .6502 (2) | .6558 (1) | −.0056 | 否（COS 更高） |
| Amazon-Computers | .042 | .6178 (2) | .6142 (1) | +.0036 | 否 |

同数据集内改变 k（citation）：

| dataset | k=1 ratio / L3−COS | k=2 ratio / L3−COS | k=3 ratio / L3−COS |
|---|---|---|---|
| CiteSeer | .248 / +.0246 | .369 / +.0158 | .439 / +.0197（3 seeds：.8442 vs .8245） |
| Cora | .246 / +.0302 | .383 / +.0186 | .389 / +.0202（3 seeds：.7528 vs .7326） |
| PubMed | .139 / +.0147 | .225 / — | .291 / — |

结论：r 的增量呈清晰的 **3/3 分裂**，而不是 support ratio 的单调函数。
- 3 个稀疏 citation/PubMed 数据集上，r 在 k=1/2/3 都提供约 +.015–.030 的增量，citation 的 3-seed 结果稳健；
- 3 个稠密/高同配扩展集上，r 的增量为 −.006 到 +.005，且在 Photo 上 COS 反而更高；这些数据集相对 host 的增益由 endpoint cosine 解释；
- support ratio 不能解释该分裂：Coauthor (.147) 与 PubMed (.139) 的 ratio 接近，但 r 的增量分别为 +.005 与 +.021。更可能的解释是特征-结构同配程度：Coauthor/Amazon 的 bag-of-words 特征高度同配，cosine 已饱和；citation/PubMed 的特征噪声更大，事件残差才有额外信息。

因此论文中最安全、也最有信息量的表述是：
> 邻居事件残差不是普适增益；它只在“结构稀疏、特征同配性不足以让 cosine 饱和”的图上提供 +.015–.030 的 cold MRR 增量。稠密同配图上应直接用 endpoint cosine，不要加事件残差或结构残差（RAW/RSF 在 Amazon 上分别低 .07/.08 MRR）。

**必须避免的 overclaim**：(1) “L3 在 6 个数据集上稳健超过 host/cosine”——扩展集只有 1/2 seeds 同号且 r 无增量；(2) “support 密度决定 r 的增益”——同数据集内 k=1→2→3 非单调，跨数据集又被同配性混淆；(3) “RSF/门控融合有效”——RSF 在 Amazon 上明显有害，SC 无增益。

## 10. 指标补强（6 数据集，cold1，20ep）

### 10.1 Top-K / 校准（seed 均值；Hits@50 在 20 负例下恒为 1，见 10.2）

| dataset | arm | Hits@1 | Hits@3 | Hits@10 | NDCG@10 | ECE | Brier |
|---|---|---|---|---|---|---|---|
| CiteSeer | M0 | .598 | .826 | .956 | .780 | .075 | .060 |
| CiteSeer | L3 | **.683** | **.876** | **.983** | **.838** | **.041** | **.040** |
| CiteSeer | COS | .652 | .858 | .970 | .816 | .047 | .043 |
| CiteSeer | RAW | .664 | .845 | .975 | .819 | .043 | .042 |
| CiteSeer | RSF | .680 | .867 | .981 | .832 | .037 | .038 |
| Cora | M0 | .445 | .702 | .925 | .677 | .110 | .087 |
| Cora | L3 | **.517** | **.761** | **.957** | **.733** | **.068** | **.059** |
| Cora | COS | .484 | .734 | .937 | .704 | .071 | .061 |
| Cora | RAW | .514 | .751 | .952 | .727 | .065 | .063 |
| Cora | RSF | .525 | .766 | .961 | .739 | .059 | .060 |
| PubMed | M0 | .600 | .889 | .992 | .811 | .144 | .105 |
| PubMed | L3 | **.687** | **.912** | **.994** | **.852** | .109 | .078 |
| PubMed | COS | .652 | .898 | .993 | .834 | .121 | .087 |
| PubMed | RAW | .670 | .908 | .995 | .845 | .084 | .067 |
| PubMed | RSF | .685 | .909 | .994 | .850 | **.080** | **.062** |
| Amazon-Computers | M0 | .417 | .735 | .972 | .691 | .053 | .052 |
| Amazon-Computers | L3 | .438 | .746 | .973 | .702 | .051 | .053 |
| Amazon-Computers | COS | .423 | .758 | .977 | .701 | .059 | .051 |
| Amazon-Photo | M0 | .452 | .797 | .991 | .728 | .046 | .047 |
| Amazon-Photo | L3 | .469 | .793 | .988 | .732 | .039 | .046 |
| Amazon-Photo | COS | **.475** | **.802** | **.991** | **.738** | **.032** | **.042** |
| Coauthor-CS | M0 | .657 | .895 | .985 | .833 | .059 | .050 |
| Coauthor-CS | L3 | **.862** | **.973** | **.999** | **.939** | .032 | .027 |
| Coauthor-CS | COS | .852 | .975 | .999 | .935 | **.029** | **.025** |

关键变化：**Hits@1 比 Hits@10 更能区分方法**（CiteSeer +.085、Cora +.072、PubMed +.087），Hits@10 已饱和；Photo 上 COS 的 Hits@1/3/10 全部高于 L3，说明该数据集不能用 L3 的故事解释。

### 10.2 Hits@50 / 大负例池

20 负例时排名上限 21，Hits@50 对所有 arm 恒为 1.0，**无信息量**。用 1000 个 degree-matched 负例重评（CiteSeer L3 seed0）：MRR .3547、Hits@1 .2577、Hits@3 .3850、Hits@10 .5410、Hits@50 .7502、AP .1389、AUC .9510、CE .1329。
100 负例重评（L3 seed0）：CiteSeer MRR .6050、Hits@1 .4847、Hits@10 .8381、Hits@50 .9872、AP .4467、AUC .9513；Cora MRR .4472、Hits@1 .3127、Hits@10 .7087、Hits@50 .9651、AP .2229、AUC .9031。大池显著降低绝对 MRR，但恢复 Hits@50 的判别力；6 数据集 × 4 arms 的 100 负例表运行中（RSF 需扩展 event bank，先跳过）。

### 10.3 Seed 级配对检验（citation/PubMed，3 seeds；Holm 跨 3 数据集）

| 对比 | 指标 | CiteSeer d (p/Holm) | Cora d (p/Holm) | PubMed d (p/Holm) |
|---|---|---|---|---|
| L3−M0 | MRR | +.0665 (.023/.068) | +.0604 (.007/.044) | +.0541 (.008/.044) |
| L3−M0 | Hits@1 | +.0846 (.033/.098) | +.0722 (.020/.085) | +.0867 (.008/.045) |
| L3−M0 | AP | +.1543 (.012/.049) | +.1270 (.004/.020) | +.1459 (.001/.007) |
| L3−COS | MRR | +.0246 (.063/.063) | +.0302 (.008/.023) | +.0228 (.030/.061) |
| L3−COS | Hits@1 | +.0306 (.094/.094) | +.0337 (.042/.085) | +.0348 (.024/.071) |
| L3−COS | AP | +.0521 (.005/.016) | +.0484 (.015/.029) | +.0514 (.021/.029) |
| L3−RAW | MRR | +.0215 (.158/.158) | +.0059 (.032/.097) | +.0098 (.061/.122) |
| L3−SHUFFLE | MRR | +.0202 (.148/.148, n=2) | — | +.0235 (.006/.012) |

- L3 对 host 的 MRR/Hits@1/AP 在 Cora/PubMed 上 Holm 显著；CiteSeer 的 MRR/Hits@1 边缘（.068/.098），AP 显著（.049）。
- L3 对 COS 的 AP 三个数据集都 Holm 显著；MRR 仅 Cora Holm 显著（.023），CiteSeer/PubMed 边缘（.063/.061）。
- L3 对 RAW 的 MRR **没有任何数据集 Holm 显著**，再次确认 RAW 对照是弱点。
- 效应量 d_z 普遍 >2（L3−M0 MRR：3.76/6.68/6.27）。

### 10.4 效率（seed 均值）

| dataset | host params | L3 额外 | RSF 额外 | L3 训练秒 | M0 训练秒 | L3 峰值 MiB | RSF 峰值 MiB |
|---|---|---|---|---|---|---|---|
| CiteSeer | 266,953 | 33 | 1,202 | 31.6 | 24.9 | 227 | 248 |
| Cora | 121,673 | 33 | 1,202 | 47.1 | 40.1 | 158 | 186 |
| PubMed | 61,961 | 33 | 1,202 | 169.6 | 139.9 | 295 | 430 |
| Amazon-Computers | 79,049 | 33 | 1,202 | 868.6 | 824.0 | 702 | 2,096 |
| Amazon-Photo | 77,641 | 33 | 1,202 | 298.0 | 328.5 | 455 | 1,053 |
| Coauthor-CS | 465,481 | 33 | 1,202 | 241.7 | 271.6 | 1,208 | 1,369 |

L3 的额外参数是 33，训练时间与 host 同量级；RSF 的 1,202 参数在 Amazon 上把峰值显存推高 2–3 倍。

### 10.5 Warm-warm 探针（cold 训练模型，warm canonical valid；20 负例）

| dataset | L3 warm MRR | L3 Hits@1 | L3 AP | n_warm |
|---|---|---|---|---|
| CiteSeer | .7152 | .586 | .558 | 157 |
| Cora | .6786 | .533 | .531 | 137 |
| PubMed | .8123 | .688 | .582 | 1,077 |
| Amazon-Photo | .7933 | .673 | .300 | 6,639 |

M0/COS 的 warm 对照待 checkpoint 队列完成；warm 绝对 MRR 低于 cold 不代表回退，必须与同协议 M0 比。

## 11. 强外部 baseline：BUDDY（官方适配 cold 20ep，18/18 fits，3 seeds）

| dataset | BUDDY MRR | L3 MRR | Δ(L3−BUDDY) | BUDDY AP | L3 AP | BUDDY AUC | L3 AUC | BUDDY CE | L3 CE | BUDDY params |
|---|---|---|---|---|---|---|---|---|---|---|
| CiteSeer | **.8422±.0003** | .7924 | −.0498 | .6770 | **.6853** | **.9654** | .9515 | **.1234** | .1455 | 4,845,891 |
| Cora | **.6978±.0109** | .6648 | −.0330 | .4874 | **.4915** | **.9095** | .9040 | **.2078** | .2084 | 2,521,411 |
| PubMed | .7636±.0053 | **.8051** | **+.0415** | .4362 | **.5415** | .9301 | **.9466** | .3176 | **.2654** | 1,566,719 |
| Amazon-Computers | **.6249±.0063** | .6178 | −.0071 | **.2778** | .2644 | .8700 | **.8983** | .3490 | **.1776** | 1,839,427 |
| Amazon-Photo | **.6581±.0098** | .6502 | −.0079 | **.3608** | .3155 | .9070 | **.9208** | .2410 | **.1577** | 1,816,899 |
| Coauthor-CS | .8630±.0117 | **.9183** | **+.0553** | .7422 | **.8406** | .9662 | **.9850** | .2016 | **.1001** | 8,022,339 |

- **MRR（主指标）**：BUDDY 4/6 更高（CiteSeer +.050、Cora +.033、Computers +.007、Photo +.008），L3 2/6 更高（PubMed +.042、Coauthor +.055）。
- **AP/AUC/CE**：L3 在 4/6 更高（CiteSeer/Cora/PubMed/Coauthor 的 AP；PubMed/Computers/Photo/Coauthor 的 AUC 与 CE），BUDDY 只在 Amazon 的 AP 与 CiteSeer/Cora 的 AUC/CE 占优。
- 参数：BUDDY 1.57–8.02M；L3 额外 33（总 62k–465k）。BUDDY 训练 4–75s/20ep（ELPH 预处理另计），L3 25–869s。
- 结论：**L3 不是 SOTA**；可站住的是“33 参数头在 MRR 上接近 1.6–8M 参数 BUDDY（2 个数据集反超），并在 AP/AUC/CE 上 4/6 占优”的效率-互补定位。任何“全面超过 BUDDY”的写法禁止。

## 11.1 Warm no-regression（cold 训练模型，warm canonical valid，20 负例）

| dataset | M0 warm MRR | COS warm MRR | L3 warm MRR | L3−M0 | 判定 |
|---|---|---|---|---|---|
| CiteSeer | .5858 | .6574 | **.7152** | +.1294 | 不回退 |
| Cora | .6259 | .6581 | **.6786** | +.0527 | 不回退 |
| PubMed | .7681 | .7889 | **.8123** | +.0442 | 不回退 |
| Amazon-Photo | **.8215** | .7926 | .7933 | −.0282 | **回退** |
| Amazon-Computers | — | — | .7618 | — | M0/COS 待跑 |
| Coauthor-CS | — | — | .9073 | — | M0/COS 待跑 |

Warm 结论分裂：citation/PubMed 上 L3 不回退且优于 cosine；Photo 上 L3 比 M0 低 .028，和 cold 上“Photo 增益由 cosine 解释”是同一现象。不能写“L3 全局不伤 warm”。


## 12. 互补性与创新点优化：BUDDY × L3 score fusion

固定权重、无调参的 per-query z-score 融合（Z50 = 0.5·z(L3)+0.5·z(BUDDY)），以及 rank-average（Rank50）：

| dataset | L3 MRR | BUDDY MRR | Z50 | Z30 | Z70 | Rank50 | Z50−best single |
|---|---|---|---|---|---|---|---|
| CiteSeer | .7924 | .8422 | .8519 | **.8579** | .8317 | .8337 | +.0097 |
| Cora | .6648 | .6978 | .7159 | **.7197** | .6982 | .6977 | +.0181 |
| PubMed | .8051 | .7636 | .8159 | .8037 | **.8187** | .7898 | +.0108 |
| Amazon-Computers | .6178 | .6268 | **.6818** | .6713 | .6732 | .6504 | +.0550 |
| Amazon-Photo | .6502 | .6566 | **.7121** | .7040 | .6993 | .6834 | +.0555 |
| Coauthor-CS | .9183 | .8601 | .9158 | .8994 | **.9250** | .8939 | −.0025 |

- **固定 Z50 在 5/6 数据集上超过两个单模型中较强者**（+.010–+.055 MRR）；Coauthor 上 Z70 反超 L3（+.0067）。rank-average 在 Cora/Computers/Photo 有增益，但总体弱于 z-fusion。
- 注意：z-fusion 的 AP/AUC 数值被 per-query 标准化放大（如 CiteSeer AP .829 vs 单模型 .677/.685），CE 也因分数不再校准而变差（.65）。**融合表只能报 MRR/Hits 等排序指标**；AP/AUC/CE 需先做跨 query 校准，否则是伪增益。
- 机制解释：BUDDY 的 subgraph sketch 与 L3 的 endpoint event residual/cosine 捕捉不同信号；两者在 5/6 数据集互补，不是单一模型的调参问题。

### 12.1 创新点优化路径（按推荐顺序）

**A. ERC-BUDDY（推荐，冲 Q2）**：冻结 BUDDY，把其 logit 与 L3 的两维输入 [r, cosine] 拼接，训练一个 3→8→1 的 33 参数残差头（零初始化），加到 BUDDY logit 上。训练数据用 cold train edges + 20 负例；评估 cold valid。它把“融合”从无参数的 ensemble 变成可学习、可解释的残差修正，直接利用互补性。预期：MRR ≥ Z50、AP/AUC/CE 优于 BUDDY；若成立，是 Q2 级方法（强 backbone + 33p correction）。
- 消融：BUDDY only、L3 only、fixed Z50、learned residual；6 数据集 × 3 seeds。
- 风险：若 learned residual 只追平 Z50，则退化为 ensemble，需诚实写成分析。

**B. 互补读出（安全 Q3）**：把固定 Z50/Z70 写成“两种冷启动信号的互补性”分析，主表报 MRR/Hits + 校准后的 AP/AUC；不宣称新方法。证据已足够，风险最低。

**C. 换 regime（高风险高回报）**：利用“r 只在稀疏/非饱和同配图上有效”的边界，做异配冷启动或 k=0 基准；若 r 在异配图上成为主信号，可形成新方法+新基准。需要新数据/协议，周期最长。

**不做**：继续单独调 L3；它相对 BUDDY 的 MRR 上限已经清楚。

## 13. 鲁棒性实验状态

- k=0 锚点（6 数据集）、cold fraction 20% vs 40%（CiteSeer/Photo）、uniform vs degree-matched 训练负例（CiteSeer/Photo）已交给独立 agent 在 `ROBUST_COLD_20261022` 运行，不改动本目录结果。
- host swap（GraphSAGE/GAT）尚未开始；建议只做 CiteSeer 一个数据集，作为附录鲁棒性检查。

## 14. 第二轮审计与融合对照（2026-10-22 晚）

### 14.1 三份独立审计的收敛结论

- **ERC-BUDDY 不作为 Q2 方法**：它是“两个冻结打分器 + 二维门控”的 stacking 特例；与 Link-MoE（NeurIPS'24）冲突风险高，与 HL-GNN 中，C&S 中低。能成立的只有“跨家族 + 冷启动 + 33 参数 + 冻结主干”的效率—互补经验主张。
- **替代方向排序**：C（同配饱和度 × support 条件化权重，非学习规则）> A（异配冷启动的度校正 event residual）> B（k=0 偏差校正 cosine）。只做一个选 C；若愿投 4–6 周冲 Q2 上限，改 A。
- **红队判定线**：若 ERC−Z50 的 95% CI 下界 ≤0，或 Δ < head-seed sd，或 logit-only 头回收 ≥2/3 增益，或 BUDDY+COS 达到 BUDDY+L3 增益的 80%，则放弃方法化，退回 Q3 分析。

### 14.2 融合对照（seed0，per-query bootstrap 500 次）

| dataset | BUDDY | L3 | ZBL | ZBC (BUDDY+COS) | ZBL−BUDDY [CI] | ZBL−ZBC [CI] |
|---|---|---|---|---|---|---|
| CiteSeer | .8422 | .7924 | .8519 | .8348 | +.0136 [.0018,.0266] | +.0141 [.0056,.0229] |
| Cora | .6978 | .6648 | .7159 | .7012 | +.0215 [.0093,.0317] | +.0122 [.0046,.0202] |
| PubMed | .7636 | .8051 | .8159 | .8027 | +.0472 [.0437,.0503] | +.0084 [.0061,.0106] |
| Amazon-Computers | .6323 | .6444 | .6975 | .6830 | +.0652 [.0590,.0714] | +.0145 [.0095,.0189] |
| Amazon-Photo | .6660 | .6574 | .7203 | .7224 | +.0543 [.0466,.0622] | −.0021 [−.0077,.0027] |
| Coauthor-CS | .8707 | .9151 | .9191 | .9171 | +.0484 [.0441,.0538] | +.0020 [−.0007,.0047] |

- **ZBL 相对 BUDDY 在 6/6 数据集显著**；但 **BUDDY+COS 也能拿到大部分增益**；ZBL−ZBC 只在 CiteSeer/Cora/PubMed/Computers 显著，Photo/Coauthor 不显著。即“互补”有一部分来自任意特征相似度的去噪，L3 的独特增量集中在稀疏 citation/PubMed/Computers。
- **global z ≈ per-query z**（.8527 vs .8519；.7160 vs .7159；…），排除“per-query 标准化伪增益”。
- rank fusion（RBL）在 CiteSeer/PubMed/Coauthor 低于单模型，进一步说明 Z 融合靠 score gap，不是纯排序互补。

### 14.3 学习融合的权重（5-fold CV，LogitCV）

| dataset | Z50 | LogitCV | 最优 wL | 特征同配度 | dcos | cold obs deg |
|---|---|---|---|---|---|---|
| CiteSeer | .8552 | .8572 | .28 | .190 | .131 | 1.19 |
| Cora | .7205 | .7213 | .35 | .169 | .104 | 1.29 |
| PubMed | .8123 | .8189 | .66 | .272 | .204 | 1.29 |
| Amazon-Computers | .6736 | .6834 | .54 | .490 | .126 | 1.39 |
| Amazon-Photo | .7025 | .7121 | .50 | .487 | .130 | 1.40 |
| Coauthor-CS | .9104 | .9266 | .75 | .295 | .243 | 1.33 |

- LogitCV 在 6/6 超过 Z50，但增益仅 +.001–.016；相对于最佳单模型的增益为 +.008–.057。
- **最优 wL 不能由同配度/support/dcos 单调预测**：Coauthor 同配 .295、dcos .243，wL 却 .75；CiteSeer 同配 .19、dcos .131，wL 只有 .28。方向 C 的“简单闭式定律”在当前 6 点上不成立，只能作为数据集级描述。

### 14.4 当前判断

- 单独 L3：Q3；ERC-BUDDY：Q3（stacking，非 Q2）；方向 C：描述性，未形成可外推定律。
- 唯一还能提供**机制上限**的是方向 A：异配冷启动。已构建 chameleon/squirrel/actor cold1（特征同配度 .015/.016/.160，各 5000 正例），正在跑 M0/COS/L3 seed0。
- Gate：若 3 个异配图上 L3−COS ≤ 0，A 停止；保留“BUDDY×L3 互补”的 Q3 分析论文作为安全落点。

## 15. pairwise 线关闭（2026-10-22 终审）

按项目规则（不接受 ensemble/thin effect、null 即换轴），pairwise cold-start 方向正式关闭。关闭依据：

| 证据 | 结果 |
|---|---|
| k=0 BUDDY（外部强 baseline） | CiteSeer BUDDY .674 / AP .365 vs L3 .446 / AP .190；Cora .546 vs .364。**BUDDY 零 support 压倒性更强** |
| k=0 融合 | CiteSeer Z50 .584 / Z30 .640 < BUDDY .674；Cora Z30 .516 < BUDDY .546。**零 support 上 L3 无互补** |
| k=1 融合 | ZBL 6/6 显著超 BUDDY（+.013–.065），但按规则属 ensemble，不作为贡献 |
| ERC-BUDDY | 33p 残差头 = stacking 特例，Link-MoE 撞车高，非 Q2 方法 |
| 权重定律 | 最优 wL = .28/.35/.66/.54/.50/.75，无法由同配度/support/dcos 预测 |
| 异配图 | chameleon L3−COS +.022（L3−M0 +.004）；actor −.001（近随机）；squirrel L3 .323 < COS .345 |
| HYPER-L3 零训练（ScHoLP） | contact val .396 vs HPRA .467；Enron .567 vs .664；Eu .718 vs .865，全部低于 CN/HPRA |
| k=0 鲁棒性（独立 agent） | 引文图 L3−COS 仍 +.016–.039，但 Amazon/Coauthor 退化（photo −.009、coauthor −.037）；frac20 是 40% 的严格子集，方向不变；degree-matched 训练负例方向不变 |
| warm | citation/PubMed 优于 M0/COS，Photo −.028、Coauthor 低于 COS |

保留的边界证据（可写 Q3 分析，不可当方法）：
- k=1 时 BUDDY×L3 互有胜负（MRR 偏 BUDDY 4/6，AP/AUC/CE 偏 L3 4/6）；
- k=0 cold-warm 上推理期 r 有 .030–.057 MRR 贡献（cc 的异常是标准化偏移伪影）；
- 支持度、同配度、warm 的三条边界。

**下一步：转向超图线（R-HSPE plug-in + context-reliability gate），pairwise 不再新增实验。**
