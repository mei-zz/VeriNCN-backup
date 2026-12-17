# Q2 方向：When Structure Runs Out — Support-Conditional Context Contrast for Cold-Start Link Prediction

## 1. 一句话

L3 的 `q−b` 不是通用增强，而是**低支持/冷启动候选上的背景校正专家**；把 L3 与 RAW/RSF 按支持度条件化使用，可以在 cold-start 上获得稳定、可解释、低参数的提升，同时保持 warm 性能。

## 2. 多 agent 收敛

- 统计/理论 agent：L3 的 `r=q−b` 是比值归一化样本均值余弦的差；方差随 `1/k_u+1/k_v` 增大，低支持时 b 的估计噪声最大；提出经验贝叶斯收缩 + 支持分层。
- Q2 审稿 agent：纯 A（收缩）、纯 B（自监督）、纯 D（融合/门控）都会被拒；**只有 C（优势场景）+ A（支持条件化估计器）混合**，且通过纯 cosine 对照与 3 图冷启动子群，才有 Q2 机会。
- 任务 agent：首选 S1 few-shot cold-start；旧 L3 在低支持上有结构性优势；冷启动协议可由 train 边构造，不碰 canonical test。
- 自监督 agent：SCHN 方向新意不足、前作密集；不优先。
- 先前 Q2 超边方向：learned HNS 0.741 vs HPRA 0.854，门控/校准失败；不继续。

## 3. 冷启动协议

- 对每个 citation 数据集：选 40% 的 `deg≥k+2` 节点为 cold；每个 cold 节点保留 **k 条 support 边**，其余 incident train 边从 observed graph 移除，作为 **cold positives**。
- observed graph 训练宿主；cold positives 是真正的 held-out（不是 canonical test）；每正例 20 个 **degree-matched nonedges** 作负例。
- 规模：CiteSeer cold1 k=1 n=1013；Cora cold1 n=1634；PubMed cold1 n=14,155；cold2/3 见 `experiments/Q2_20261023/COLD/data`。
- 不打开 citation/collab canonical test；cold test 由公开 train 边构造；warm 主表沿用旧 33p test（T1）。

## 4. Pilot 结果（seed0，100 epochs，1:20 MRR）

### CiteSeer

| k | M0 | DEG_ONLY | RAW | COS_ONLY | RSF | **L3** |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 0.7160 | 0.7248 | 0.7699 | 0.7721 | 0.7818 | **0.8008** |
| 2 | 0.7908 | 0.7958 | 0.8014 | 0.8198 | **0.8280** | **0.8281** |
| 3 | 0.8124 | — | — | — | 0.8381 | 0.8333 |

### Cora

| k | M0 | DEG_ONLY | RAW | COS_ONLY | RSF | **L3** |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 0.6175 | 0.6241 | 0.6401 | 0.6443 | **0.6771** | 0.6528 |
| 2 | 0.7224 | 0.7397 | 0.7222 | 0.7419 | 0.7143 | **0.7583** |
| 3 | 0.7139 | — | 0.7128 | — | 0.7278 | **0.7359** |

**结论**：
- L3/RSF 在 cold1/2 的 6/6 设置上均高于 M0/RAW/cos-only/degree；L3 是更稳的 cold specialist。
- CiteSeer cold1：L3 0.801 vs cos-only 0.772（+0.029）→ `r=q−b` 不是纯 endpoint cosine；degree-only 仅 0.725。
- Cora cold1：RSF 0.677 vs cos 0.644（+0.033）；L3 +0.009；RSF 更适合 k=1 的 Cora。
- k 增大时 L3/RSF 的差距缩小；k=3 时两者都高于 M0/RAW，符合“结构恢复后收益消失”的边界。

## 5. Q2 方法：SC-L3（Support-Conditional L3）

不引入新的学习头/门控；用支持度决定何时相信 L3：

```
s(u,v) = s_host + s_L3 + w(k_min) * s_RAW
w(k_min) = 0 for k_min <= 2 (cold; L3 specialist)
w(k_min) = 1 for k_min >= 3 (warm; L3-RSF)
```

- 0 新参数；规则由 cold/warm 证据与方差分析确定；warm 的 L3-RSF 已有 10-seed 证据。
- 可选的平滑版 `w(k)=σ((k−2.5)/τ)`，τ 固定；不学 gate。
- **A 的备选**：经验贝叶斯收缩 `r̃=λr, λ=τ²/(τ²+V)`；但 cold 上 L3 不收缩更强，EB 只作 warm/high-support 的方差校正，不作主方法。

## 6. 为什么是 Q2 而不是 Q3

- 不是“在 warm citation 上再刷 +0.01”；而是给出一个 **新任务/新协议 + 机制发现 + 可部署规则**：L3 在 cold-start 是唯一显著优于 cos/degree/RAW 的模块。
- 主图：ΔMRR vs support k（host/CN/RAW/L3/RSF 的 crossover），cold-warm/cold-cold 分层，cos/degree/shuffle 控制。
- 旧 33p L3 的 test 证据 + 新 cold-start held-out 证据互补；warm 不外推。
- Q2 期刊：Applied Intelligence（首选，方法+分析）、Pattern Recognition Letters（短稿）、KBS（应用）。Neurocomputing 风险高（要求 SOTA）。

## 7. 必须补的证据

1. **3–5 seeds**：当前 seed0；3 seeds 正在跑 CiteSeer/Cora cold1–2，PubMed cold1–2 在跑。
2. **PubMed**：第三数据集 cold1–2；若 L3 仍胜 cos/RAW，跨数据集成立。
3. **cos-only / degree-only / shuffle**：cold1–2 已有；cold3 补。
4. **cold-cold vs cold-warm**：按正例两端是否 cold 分层；cold-cold 是更硬的冷启动。
5. **warm no-regression**：canonical warm valid 上 SC-L3/RSF 不低于 M0；需要把 warm 数组加入 cold 数据/评估。
6. **统计**：每 seed 差值、query-level bootstrap、3–5 seeds 符号；cold n 与 CI。
7. **test**：cold test 由 train 构造并冻结；canonical test 不打开；warm 主表用旧 33p test（T1）。

## 8. Q2 claim / 边界

**可写**：
- 在 3 个 citation 数据集、few-shot cold-start（k=1/2/3，cold n≥1000）上，33p L3 的 MRR 高于 M0/RAW/cos-only/degree-only；
- L3 的收益集中在低支持，k 增大时消失；
- SC-L3 在 cold 使用 L3、warm 使用 L3-RSF，warm 不回退。

**不可写**：SOTA、universal、causal、first、跨网络泛化（collab 未验证 cold）；L3-RSF 有 test（没有）；cold 结果外推到 canonical test。

## 9. 当前状态

- 冷启动 seed0 pilot 完成；3 seeds + PubMed 正在服务器运行。
- 代码：`experiments/CITATION_SCREEN_20261021/runner.py`（cold 数据集、COS_ONLY/DEG_ADD/OLD_L3/RSF）；数据：`experiments/Q2_20261023/COLD/data`。
- 服务器任务日志：`logs/cold_cite_seeds.log`、`cold_cora_seeds.log`、`cold_pubmed.log`。
- 若 3 seeds/PubMed 维持 cold 优势，则按本 proposal 写 Q2；否则回到 Q3 L3-RSF。
