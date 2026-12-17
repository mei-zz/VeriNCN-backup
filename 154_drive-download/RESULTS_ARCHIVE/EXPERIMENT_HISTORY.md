# 已跑实验总史（2026-10-21）

> 目的：让后续 Agent 先读历史，再决定创新方向。包含已完成、NO_GO、STOPPED、OOM/重跑、审计和正在跑的实验。
>
> 本文件是 `E:/Z/后续实验结果_20261018` 的**文字/JSON/CSV 摘要层**；原始 NPZ、score、checkpoint、cache 仍在原归档，未复制到本快照。
>
> 状态标记：`COMPLETE` = 完成；`NO_GO` = 明确不推进；`STOPPED` = 用户/资源停止；`REDIRECTED` = 被新方向替代；`FAILED→RESUMED` = 失败后修复重跑；`AUDIT` = 只审计；`RUNNING` = 正在跑。

---

## A. 论文核心实验（01–14）

| ID | 实验 | 状态 | 关键结果 | 判定/教训 |
|---|---|---|---|---|
| 01 | BUDGET20 20-epoch validation（210 runs） | COMPLETE | complete 0.822200/0.944141/0.917796；vs DSR +0.034880/+0.007711/+0.029313（10/10, Holm 0.0293）；vs count +0.003163/+0.000461/+0.000054（n.s.） | 20-epoch 是 fixed-candidate-pool extension；count replacement 接近；L1 非必要 |
| 02 | CAP20 capacity routing（60 runs） | COMPLETE | full−router shuffle n.s.；full−global cap n.s. | L2 路由无容量匹配优势；DSR 是架构，不是 routing 机制 |
| 03 | TEST20 20-epoch test（270 checkpoints） | COMPLETE | complete 0.815154/0.941374/0.912040；vs DSR +0.017844/+0.009097/+0.026791（Cora Holm 0.0547）；vs D_COS +0.013252/+0.006743/+0.010162（10/10, Holm 0.0410）；vs count n.s. | test reuse；5/20 分开；旧 L3 模型 |
| 04 | CN/AA/RA test（9 deterministic） | COMPLETE | Cora 0.468820/0.481154/0.480205；PubMed 0.344143/0.345482/0.345369；CiteSeer 0.401002/0.402467/0.402467 | 远低于 learned models；raw-score CE |
| 05 | paper_analysis（per-query、B2/B3、LPFormer） | COMPLETE | full−DSR 改善/持平/恶化 query 比例；B2 vs B3 null/弱 | 描述性；不作因果 |
| 06 | V4.2 工作稿 | COMPLETE | 20-epoch、capacity、per-query、LPFormer 整合 | 工作稿，不是终稿 |
| 07 | run audit records | COMPLETE | 启动、预检、失败重试、审计 | 可追溯性 |
| 08 | V4.3 review/verified test20 | COMPLETE | 审稿式自查、verified tables | 工作稿 |
| 09 | BUDDY baseline（20/100） | COMPLETE | BUDDY20 test 0.835791/0.908982/0.878824；BUDDY100 0.819520/0.893747/0.876624 | BUDDY20 在 Cora 强于 complete；adverse |
| 10 | V4.4（BUDDY 修订） | COMPLETE | 加入 BUDDY 外部比较 | 工作稿 |
| 11 | Reviewer-driven completion / joint factorial / V4.5 | COMPLETE | A−D +0.002108/+0.002584/+0.007708（6/10, 9/10, 9/10；Holm 0.582/0.029/0.029）；interaction CIs cross 0 | 条件性结构价值；不是独立 token/routing 必要性 |
| 12 | SEAL pilot（30 runs） | COMPLETE（non-official） | 0.718989/0.886676/0.658587；低于 host | 非官方配方、validation-only；不支持 SEAL 性能结论；不重跑 |
| 13 | I1 rank/count attribution | COMPLETE | 20ep full−count n.s.；5ep 负；Cora T=0 −0.0305 / T>0 +0.0171 | L1 无总体增量；Cora-only 诊断；不是性能创新 |
| 14 | Link-MoE router swap（10 seeds） | COMPLETE | DSR_JOINT > FIXED PubMed/CiteSeer；balanced Link-MoE gate Cora +0.030895、PubMed +0.004242、CiteSeer −0.000469 vs DSR | L2 无独特 routing 优势；必须披露 Link-MoE；架构化 |

---

## B. L2/L1 继续与外部比较（15–24）

| ID | 实验 | 状态 | 关键结果 | 判定/教训 |
|---|---|---|---|---|
| 15 | L2_SUPPORT_ROUTING | COMPLETE | 9 seed jobs / 45 gate fits；无 dataset 合格，PhaseB 未跑 | SUPPORT 候选失败；停止该方向 |
| 16 | L2_SEMANTIC_ROUTING | COMPLETE | 30 seed jobs / 180 gate fits；Cora phaseA 合格；main .839763/.946201/.911083；vs original +.017562/+.002060/−.006713；vs rich gate +.003040/+.000136/+.000547；all Holm n.s. | Cora exploratory lead；mechanism unresolved；不要继续 frozen-gate sweep |
| 17 | L2_JOINT_OPTIMIZATION | COMPLETE 36/36 | CONTRAST vs original/rich：Cora +.009628/+.002980（3/3）；PubMed +.003393/+.001410（3/3）；CiteSeer +.000027/+.007083（1/3, 2/3） | 保留实用性能 lead；shuffle 仍竞争；不是 unique mechanism |
| 18 | L2_JOINT_CONFIRM | COMPLETE 84/84（combined 120） | 10-seed CONTRAST .830694/.947183/.914582；vs original +.008494(9/10)/+.003042(8/10)/−.003214(2/10)；vs rich +.001190(7/10)/+.000401(8/10)/+.001871(5/10) | L2 保留 scoped；不要求 universal/Holm |
| 19 | L2_COMPONENT_ABLATION | COMPLETE 36/36 | FULL−NO_R/G/P/additive：Cora +.004912/+.007453/+.002872/+.022643（3/3）；PubMed mixed；CiteSeer +.006315/+.004938/+.000815/+.010457（2/3） | L2 保留为 scoped performance/method design；停止 gate variants |
| 20 | L1_IN_NEW_FUSION | COMPLETE 9/9 | FULL−COUNT +.001121(2/3)/+.000732(1/3)/+.008971(2/3) | L1 scoped token benefit（尤其 CiteSeer）；5-epoch 仍负；不 rescue |
| 21 | ELPH_EXTERNAL | COMPLETE 9/9 | MAIN20−ELPH20 +.002325 Cora(1/3)、+.034382 PubMed(3/3)、+.028167 CiteSeer(3/3)；vs ELPH100 +.000492(1/3)/+.030851/+.053710 | PubMed/CiteSeer external gain；Cora not stable；不是官方划分复现 |
| 22 | FROZEN_FINAL_TEST（48 checkpoints） | COMPLETE 48/48 | MAIN20 test .815921/.944374/.913367；ELPH20 .825319/.907907/.871383；ELPH100 .819801/.910553/.857762；MAIN−ELPH20 Cora −.002483(1/3)，PubMed +.036866，CiteSeer +.036770 | Cora adverse；不同 test pass/预算；不要与旧 20 test 混用 |
| 23 | OGBL_COLLAB（official collab，20 epoch） | COMPLETE 9/9 | NCNC/BUDDY/Proposed on official collab；见 `23.../STATUS.json`/reports | collab transfer；test not opened；后续 SOC/collab 继续 |
| 24 | LINKMOE_COLLAB（2-expert adapted） | COMPLETE 3/3（full roster 缺） | 800ep Hits50 .729023 vs NCNC .722255 (+.006768 3/3)、BUDDY .689551 (+.039472)、UNIFORM_LOGIT_MEAN .737095 (−.008072 0/3) | 2-expert gate 不是完整 Link-MoE；gate 非必要；full author roster 未跑 |

---

## C. L3 候选探索（25–38）— 大量 NO_GO/STOPPED/scoped

| ID | 实验 | 状态 | 关键结果 | 判定/教训 |
|---|---|---|---|---|
| 25 | L3_ADAPTIVE_BACKGROUND | COMPLETE 9/9 | 20ep ADAPTIVE Hits50 .626778 vs original .634229；MLP .623716；shuffle .631177；8 mean metrics 多不利 | **NOT_PROMOTED**；adaptive 版本不 generalize；原 L3 保留 |
| 26 | L3_SCESC | COMPLETE_FEASIBILITY_ONLY **NO_GO** | train reference coverage 277/2048=13.53%；validation 335/2048=16.36%，低于 95% gate；0 neural runs | 不是性能拒绝，是覆盖不足；不要 auto-expand K/pools |
| 27 | L3_SECOND_ORDER_CONTRAST | COMPLETE 15/15 | SOC20 Hits50 .625491 vs original .634229（0/3）；SOC5 Hits10 +.014169（2/3 vs 4 controls）；FOUR_MOMENT_MLP20 global MRR +.018701；VARIANCE_MAG CE/AUC/AP positive | primary upgrade **NO_GO**；SOC5 budget-specific exploratory；原 L3 保留 |
| 28 | SOC_EXTERNAL_LONG100 | COMPLETE 36/36 | Fixed100 SOC/NCNC/BUDDY citation MRR .874489/.848855/.808827；.951537/.940737/.902937；.918532/.892586/.882769；SOC beats baselines 3/3 citation；collab Hits50 .627599 vs NCNC .636953 (0/3)，vs BUDDY +.016904 (3/3) | full-system external positive retained；SOC-specific 33p increment unresolved；collab mixed |
| 29 | SOC_ATTRIBUTION100 | **STOPPED 51/60** | 45 citation + 6 collab；interim SOC−NO_SOC Cora +.006630(2/3)、PubMed −.001269(0/3)、CiteSeer +.003985(2/3)；collab NO_SOC negative | 用户停止；33p SOC 非普遍必要；不要重启旧队列 |
| 30 | L3_WITNESS_CONTRAST | COMPLETE 24+24 screen/continuation | Cora/Cite fixed100 WITNESS .872906/.918170；vs NO +.005047(3/3)/+.003623(2/3)；vs CAP mixed；vs LINEAR mixed；Cite CE benefit mainly negative-class | **RETAIN_SCOPED_POSITIVE**，not universal；old L3 retained；不要 tau/MLP rescue |
| 31 | L3_FROZEN_BRANCH_INTERVENTION | COMPLETE 12 loads +48 interventions | WITNESS FULL−OFF Cora +.007004(3/3)、Cite +.004797(2/3)；FULL−shuffle positive；FOUR also positive；degree>=4 zero | 直接推理 value；不是 exclusive WITNESS formula；机制 unresolved |
| 32 | L3_WITNESS_PUBMED_TRANSFER | COMPLETE 6/6 | PubMed WITNESS .951000 vs NO .952806(0/3)、CAP .952982、FOUR .953281；H10 +.000451(2/3,3/3) | WITNESS 不 universal；原 L3 保留；H10 小信号 |
| 33 | L3_ROLE_BACKGROUND200 | **REDIRECTED/STOPPED 35/45** | 部分结果；被 34 替代 | 用户显式改方向；不要 resume 旧 33 |
| 34 | L3_LEARNED_CONTEXT | COMPLETE 36/36 fixed20；**NO_GO long** | Main .835972/.944342/.869767；vs original +.002574(2/3)/−.002949(0/3)/−.042803(0/3)；Cora scoped H10/AUC/AP | learned encoder long 不 generalize；original L3 保留；不要 auto 50/100/200 |
| 35 | L3_TEN_CANDIDATES (20ep) | COMPLETE 216/216 | SIGNED_COORD Cora20 MRR .850628 vs original +.017231、CAP +.004365、COMMONFOUR +.018213、SHUF +.022500（3/3）；100 seed0 loses | 20 强、100 不升级；保留 scoped；原 L3 保留 |
| 36 | L3_TEN_CANDIDATES100 | **FAILED 51/216 OOM → RESUMED COMPLETE 216/216** | No 100 MRR candidate beats all controls；5 scoped secondary leads；LOO_INFLUENCE Cora AP .796081 vs NO +.004237(3/3)、CAP +.003226(3/3)、COMMONFOUR +.001393(2/3)、SHUF +.005663(3/3) | 100 MRR 无 universal；scoped AP leads；不要 auto new candidate |
| 37 | L3_LOO_TEN100 | COMPLETE 243/243 | ROLE_COALITION Cora AP .797613 vs oldLOO +.001532(3/3)、CAP +.004759(3/3)、LOODUP +.002193(3/3)、RESPONSE +.002055(2/3)、ROLE_RANDOM +.000563(2/3)；MRR below oldLOO/CAP；role coverage 2.68% | scoped AP lead；not universal；old L3 retained；不要 new ten variants |
| 38 | ROLE_COALITION_FOCUSED100 | COMPLETE 18/18 | Cora AP FULL .797613 vs ADD .795621 (+.001992 3/3) but SIZE .798701 (FULL−SIZE −.001088 1/3)；Cite SIZE > FULL MRR/AP；SIZE is classical topology control | nonadditivity necessity **NOT_ESTABLISHED**；不要 promote ROLE as core innovation |

---

## D. 新 L3：RESP_SET（39–43）

| ID | 实验 | 状态 | 关键结果 | 判定/教训 |
|---|---|---|---|---|
| 39 | L3_RESEARCH_REDIRECTION | COMPLETE（research only） | 3 agents; propose ResponseGraph/RESP_SET; `NOVELTY_UNRESOLVED`; no training | 新方向；不声称新 GNN/因果/原生超图 |
| 40 | L3_RESPONSE_GRAPH100（CiteSeer，12 fits） | COMPLETE 12/12 | M0 .909283；RG .910968；RAW_G .909459；RESP_SET .915825（MRR），AP .841449，AUC .983628，CE .161032；SET vs M0 MRR +.006542/AUC +.000602/CE −.033550（3/3）；RG not better than SET | RESP_SET preferred；graph relation necessity not supported；old L3 AP higher; 20 neg/query |
| 41 | L3_RAW_SET_CONTROL100（CiteSeer，3 fits） | COMPLETE 3/3 | RAW_SET .915333/.836119/.981398/.165797；SET vs RAW AUC +.002230(3/3; tail +.001237 2/3)；MRR +.000492(1/3)；AP +.005329(2/3; tail −.002030) | response-specific benefit **AUC-centric**；not stable MRR |
| 42 | L3_RESP_SET_PAPER_AUDIT | AUDIT（3 independent reviews） | method slot **CAN_ADOPT_WITH_BOUNDARIES**；novelty concrete but nearest-prior incomplete；cross-network NOT established；submission evidence not ready；old L3 not hard gate | 可固定方法定义；不能宣称泛化/首次/因果 |
| 43 | L3_RESP_SET_COLLAB100（ogbl-collab，9 fits） | **RUNNING** | M0/RESP_SET/RAW_SET; 3 seeds ×100; official Hits@50; test not opened；快照时 M0 seed0 73/100, RESP_SET 48/100；0/9 completed | 决定 L3 是否从 CiteSeer-scoped 扩到 two-network；结果前不写泛化 |

---

## E. 给后续 Agent 的方向判断（从历史直接得到的结论）

1. **L3 不是“越复杂越好”**：25–38 的 14 个候选/增强里，绝大多数是 NO_GO/STOPPED/scoped；只有 RESP_SET 在 CiteSeer 有 component-level MRR/AUC/CE + response-specific AUC 信号。
2. **旧 L3 的 test 证据很强，但它是旧 33 参数头**；RESP_SET 还没有 test。不要把旧 test 归给 RESP_SET。
3. **L1/L2 不要再做“新机制”搜索**：
   - L1 count replacement 无总体增量；
   - L2 routing 无独特优势，balanced Link-MoE-style gate 可匹配/超过；
   - 继续做 L1/L2 新 gate/新 rank/pooling 的边际收益很低。
4. **论文应按 L3/RESP_SET-centric 组织**：L1/L2 是 architecture components；不是三个等权创新。
5. **下一步最值钱的是 collab 结果 + L3 claim 决策（T1/T2/T3）**，不是再开一个新 L3 公式。
6. **失败/停止的实验不要重开**：29/33/36 旧队列、34 的 long extension、35/36/37 的 ten-candidate 新变体、30/32 的 tau/MLP rescue，都已被明确判定为低价值。

---

## F. 原始归档与复制范围

- 原始结果归档：`E:/Z/后续实验结果_20261018/`（01–43；含 NPZ、weights、scores、logs、reports）。
- 本快照的 `RESULTS_ARCHIVE/`：复制了 43 个文件夹的 **top-level / reports / complete_analysis / interim_analysis** 文本、JSON、CSV（939 个文件，约 22MB）；**未复制** NPZ、checkpoint、大 cache、原始图数据。
- 需要原始 per-seed scores/weights 时，去原归档对应文件夹；本快照的 `RESULTS_ARCHIVE/` 只用于阅读和决策。

---

## G. 2026-10-22 continuation (post-snapshot)

| ID | experiment | status | key result | decision |
|---|---|---|---|---|
| 44 | SATURATION_AWARE_AUDIT | COMPLETE | random-negative saturation; CN/degree hard + mixed pools A–E; controlled 2×2 shows response-input advantage is AUC-centric | audit paper base |
| 45 | LCN_Q2 | SUPERSEDED | local LCN +0.06…+0.34 on A–E, identity on random/hard; but global null calibration is stronger and LCN harms Amazon/Coauthor D | keep as ablation |
| 46 | ASNC_6DS | VALIDATION-ONLY COMPLETE | ASNC (CDF/mean + gates) +0.14…+0.52 on citation/coauthor cells, exact identity on Amazon/random/hard; 6 datasets, up to 5 hosts; test **not opened** | current Q2/Q3 direction; test table next after authorization |
