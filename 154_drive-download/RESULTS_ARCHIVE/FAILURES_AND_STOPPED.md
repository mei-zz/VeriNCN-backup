# 失败、停止与 NO_GO 实验清单（2026-10-21）

> 目的：避免后续 Agent 重复低价值方向。失败不等于“方法一定无效”，但这里的失败大多有明确的协议/覆盖/控制原因；重开前必须先读对应报告。
>
> 原始证据：`E:/Z/后续实验结果_20261018/` 对应编号文件夹；本快照 `RESULTS_ARCHIVE/` 只含文本摘要。

---

## 1. 明确 NO_GO / 不推进

### 1.1 L3_ADAPTIVE_BACKGROUND（25）— NOT_PROMOTED
- **尝试**：9 个 20-epoch 匹配 54 参数 semantic-module fits：ADAPTIVE、ORDINARY_MLP、SHUFFLED_CONDITION。
- **结果**：ADAPTIVE Hits50 .626778 vs original .634229；MLP .623716；shuffle .631177；8 个 mean metrics 多数不利。
- **原因/判断**：adaptive 背景没有 generalize；不是实现错误，是当前协议下无效。
- **不要再做**：lambda/自适应背景/新 gate 变体，除非有新数据/新机制。

### 1.2 L3_SCESC（26）— NO_GO_FEASIBILITY
- **尝试**：SCESC 可行性与覆盖检查。
- **结果**：train reference coverage 277/2048=13.53%；validation 335/2048=16.36%，低于预声明 95% gate；0 neural training admitted。
- **原因/判断**：覆盖不足/非邻居选择导致 miss，不是性能拒绝。
- **不要再做**：auto-expand K/pools/loosen bins；不要把“未覆盖”误读为“方法无效”。

### 1.3 L3_SECOND_ORDER_CONTRAST（27）— primary upgrade NO_GO
- **尝试**：SOC（二阶协方差背景对比）15 个 20-epoch fits；SOC、CAPACITY、FOUR_MOMENT_MLP、VARIANCE_MAG、SHUFFLED_AXES。
- **结果**：SOC20 Hits50 .625491 vs original .634229（0/3）；SOC5 Hits10 +.014169 vs 4 controls（2/3，budget-specific）；FOUR_MOMENT_MLP20 global MRR +.018701；VARIANCE_MAG CE/AUC/AP positive。
- **原因/判断**：SOC 作为主升级失败；局部 secondary/budget-specific 信号保留，但不能当主创新。
- **不要再做**：SOC 主升级、二阶协方差新变体，除非有明确新假设。

### 1.4 L3_LEARNED_CONTEXT（34）— NO_GO long extension
- **尝试**：一个共享非线性 phi + 4 arms × 3 DS × 3 seeds × 20 epochs（36 fits）；原计划 conditional 50。
- **结果**：main .835972/.944342/.869767；vs original +.002574(2/3)/−.002949(0/3)/−.042803(0/3)；vs CAP mostly negative；Cora scoped H10/AUC/AP only。
- **原因/判断**：learned encoder 的 fixed20 结果没有跨数据集支持，long extension 被拒绝；原 L3 保留。
- **不要再做**：phi/LR/depth/rank rescue；不要 auto 50/100/200。

### 1.5 ROLE_COALITION（38）— nonadditivity NOT_ESTABLISHED
- **尝试**：ROLE_COALITION 的 additive vs size-only 控制（18 fits 100 epoch）。
- **结果**：Cora AP FULL .797613 vs ADD .795621（+0.001992, 3/3），但 SIZE .798701（FULL−SIZE −0.001088, 1/3）；Cite SIZE > FULL MRR/AP；SIZE 是 classical topology control。
- **原因/判断**：ROLE 的非加性“群体响应”没有超过简单组大小；不能把 ROLE 当核心创新。
- **不要再做**：ROLE 新变体/重命名 classical topology control；保留为 ablation。

---

## 2. 用户/资源 STOPPED

### 2.1 SOC_ATTRIBUTION100（29）— STOPPED 51/60
- **尝试**：60 个 100-epoch fits：NO_SOC/CAPACITY/SHUFFLED_AXES/FOUR_MOMENT_MLP/VARIANCE_MAG × 4 datasets × seeds；SOC 12 refs reused。
- **完成**：45 citation + 6 collab；7 unstarted。
- **结果**：interim SOC−NO_SOC Cora +.006630(2/3)、PubMed −.001269(0/3)、CiteSeer +.003985(2/3)；collab NO_SOC negative。
- **原因/判断**：用户主动停止，不是科学失败；33p SOC 不是普遍必要，partial scoped signal 保留。
- **不要再做**：重启旧 29 队列；把 partial 51/60 当完整结果。

### 2.2 L3_ROLE_BACKGROUND200（33）— REDIRECTED/STOPPED 35/45
- **尝试**：45 trajectories，5 arms，200 epochs；ROLE/RAW_ROLE/ROLE_SHUFFLE + baselines。
- **完成**：35/45；被 34 的 learned-semantic short screen 替代。
- **原因/判断**：用户显式改方向；partial results/source/logs 保留，但不是 45/45。
- **不要再做**：resume 旧 33；把 35/45 当完整结果。

### 2.3 L3_TEN_CANDIDATES100（36）— FAILED 51/216 OOM → RESUMED 216/216
- **失败**：初始 10-worker 并发，Cite metric first backward 时 6 PubMed + 4 Cite 耗尽 16GB，51/216 完成后 FAILED。
- **修复**：resource-only max5 workers/free>3500MiB/stagger7；保留 51，剩余 165 从 paired init 重跑；模型/优化器/采样/100 budget 不变。
- **最终**：216/216 complete；无 100 MRR candidate beats all controls；5 scoped secondary leads。
- **教训**：并发不是越高越好；16GB V100 上 PubMed/Cite 组合要留余量；OOM repair 可恢复，但不要改模型/budget。
- **不要再做**：10-worker 高并发；把 OOM 当科学失败；用 51/216 partial 当最终结果。

---

## 3. Scoped / mixed，不是普遍胜利

### 3.1 L3_WITNESS（30/31/32）— scoped, not universal
- **30**：Cora/Cite fixed100 WITNESS .872906/.918170；vs NO +.005047(3/3)/+.003623(2/3)；vs CAP mixed；vs LINEAR mixed；Cite CE benefit mainly negative class；Cora/Cite selected exploratory from prior results。
- **31**：frozen branch intervention；WITNESS FULL−OFF Cora +.007004(3/3)、Cite +.004797(2/3)；FULL−shuffle positive；FOUR also positive；degree>=4 zero。
- **32**：PubMed transfer WITNESS .951000 vs NO .952806(0/3)、CAP .952982、FOUR .953281；H10 +.000451 small positive。
- **判断**：WITNESS 有 scoped ranking/CE 信号，但不是 exclusive formula / universal；原 L3 保留。
- **不要再做**：tau/MLP rescue、新 WITNESS 变体、把 H10 小信号当主 MRR 升级。

### 3.2 L3_TEN_CANDIDATES（35/36/37）— no universal winner
- **35（20ep）**：SIGNED_COORD Cora20 MRR .850628 vs original +.017231/CAP +.004365/COMMONFOUR +.018213/SHUF +.022500（3/3）；但 100 seed0 对 CAP/SHUF 反向。
- **36（100）**：无 100 MRR candidate beats all controls；LOO_INFLUENCE Cora AP .796081 vs NO +.004237(3/3)、CAP +.003226(3/3)、COMMONFOUR +.001393(2/3)、SHUF +.005663(3/3)；SIGNED Cora 20 budget-specific。
- **37（LOO ten）**：ROLE_COALITION Cora AP .797613 vs oldLOO/CAP/LOODUP/RESPONSE/ROLE_RANDOM mostly 2–3/3；MRR below oldLOO/CAP；role coverage 2.68%。
- **判断**：存在 scoped secondary/AP leads；没有 universal MRR/primary winner；不要用单一 secondary lead 宣称新主创新。
- **不要再做**：再开 10 个新候选/新 100 矩阵；除非有明确的新机制假设和独立验证计划。

### 3.3 Link-MoE 2-expert（24）— not full roster, gate not necessary
- **尝试**：仅 2 expert 适配版，800 gate epochs。
- **结果**：Hits50 .729023 vs NCNC .722255 (+.006768 3/3)、BUDDY .689551 (+.039472)、UNIFORM_LOGIT_MEAN .737095 (−.008072 0/3)。
- **判断**：2-expert 适配版不是完整 Link-MoE；固定专家均值即可竞争，gate 非必要；full author roster 未跑。
- **不要再做**：把 2-expert 结果当完整 Link-MoE；继续加 expert 但不解决 novel mechanism。

### 3.4 SEAL pilot（12）— non-official
- **尝试**：3 DS × 10 seeds × 20 epochs，non-official recipe。
- **结果**：0.718989/0.886676/0.658587；低于 host；Cora/Cite 过拟合。
- **判断**：工程/附录 pilot；不支持 SEAL 性能结论；不重跑。
- **不要再做**：用 pilot 声称 SEAL 弱；与 100 epoch BUDDY/LPFormer 作 equal-compute。

---

## 4. 审计/未完成

### 4.1 L3_RESP_SET_PAPER_AUDIT（42）— submission evidence not ready
- **结论**：method slot adoptable with boundaries；novelty concrete but full nearest-prior review incomplete；cross-network not established；submission evidence not ready；old L3 not hard gate。
- **不要再做**：在 collab 结果前写 cross-network generalization；声称 first/only/causal；忽略 IGLP 全文未取得。

### 4.2 L3_RESP_SET_COLLAB100（43）— RUNNING
- **状态**：9 fits；test not opened；结果未出。
- **不要做**：提前用部分进度写结论；根据 collab 结果改 RESP_SET 公式；把 collab validation 当 test。

---

## 5. 总体教训（给后续 Agent）

1. **L3 已经探索了很多方向；不要再开“新公式抽奖”。** 25–38 的失败率很高，RESP_SET 是当前唯一值得固定的新 L3 方法。
2. **先读失败原因，再决定是否重开**：覆盖不足（26）、主指标不升（25/27/34）、secondary-only（30/35/36/37）、控制追平（38）、资源失败（36 初跑）。
3. **不要把“full system 外部竞争力”当“新模块独立贡献”**。SOC/ROLE/WITNESS 都有这个问题。
4. **不要用旧 test 数字给 RESP_SET 背书**。RESP_SET 只有 validation；T1/T2/T3 必须由用户决定。
5. **资源策略**：16GB V100 上 PubMed/Cite 组合并发要留余量；`/dev/shm` 和 disk 要预检；失败后只做 resource-only repair，不改模型/budget。
6. **保留所有 adverse/partial 结果**。本快照的 `RESULTS_ARCHIVE/` 已复制 939 个文本/JSON/CSV 摘要；原始 scores/weights 在原归档。
