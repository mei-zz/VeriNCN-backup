# V18 — CHRI CONDITIONAL INFORMATION VALIDATION
# Innovation 2: Conditional Hyperedge Relation Information
#
# MODE:
# FALSIFICATION-FIRST / STAGED / TEST-SEALED
#
# IMPORTANT:
# Innovation 1 R-HSPE is FINAL_FROZEN.
# Do not modify, retune, rename, or re-run exploratory tuning for R-HSPE.

STATUS: READY_TO_EXECUTE

GOAL:

验证 Innovation 2 候选：

CHRI — Conditional Hyperedge Relation Information

核心研究假设：

对于候选节点对 (u,v)，设：

    Eu = u 的 training-visible incident-hyperedge set
    Ev = v 的 training-visible incident-hyperedge set

定义：

    B_uv = strong pairwise backbone information
    P_u  = independent encoding of Eu
    P_v  = independent encoding of Ev
    C_uv = strong candidate-aware structural information
    R_uv = relation information that requires jointly observing Eu and Ev

记：

    Z_uv = [B_uv, P_u, P_v, C_uv]

研究问题是：

    I(Y_uv ; R_uv | Z_uv) > 0 ?

本轮不能把：

    cross-attention
    set matching
    hyperedge interaction
    residual connection

本身称为创新。

这些已有 prior art。

本轮只验证：

    endpoint-local incident-hyperedge RELATIONS
    在已经控制强替代信息 Z 以后，
    是否仍提供独立的 conditional predictive information。

如果不存在：

    CHRI = KILL

如果存在：

    再进入 conditional-relation module 验证。

==================================================
0. WORKSPACE / SOURCE CHECK
==================================================

确认当前 workspace：

    DCDLP-main

如果不是：

    STOP immediately.

读取但不要修改：

    HYPERGRAPH_RESEARCH/R_HSPE_FINAL_FROZEN/
    HYPERGRAPH_RESEARCH/PAPER_PREP/INNOVATION_1_R_HSPE/

确认：

    R-HSPE = FINAL_FROZEN
    added parameters = 75
    mechanism = CONTEXT_DRIVEN
    size causal claim = NOT_SUPPORTED

本轮不能重新调 Innovation 1。

创建：

    HYPERGRAPH_RESEARCH/CHRI_V18/

所有新代码、日志、缓存和报告都放在该目录或现有实验框架允许的对应代码目录。

==================================================
1. DATA LEAKAGE RULE
==================================================

CHRI 所有 Eu / Ev / hyperedge latent 必须严格由：

    training-visible hypergraph

生成。

对于正 candidate (u,v)：

被预测的 target relation 必须在构造：

    Eu
    Ev
    hyperedge latent
    relation representation

之前移除。

禁止：

    target edge 出现在 Eu ∩ Ev 中
    validation/test relation 进入 encoder
    future relation information
    用 test data 拟合 normalization / matching / conditional shuffle

生成：

    LEAKAGE_AUDIT.json

如果 leakage audit 失败：

    STATUS = INVALID_EXPERIMENT
    STOP.

==================================================
2. BACKBONE
==================================================

主 backbone 使用当前仓库中已经验证并冻结适配器的：

    NCNC

不要为了 CHRI 调 NCNC 超参数。

使用与 V17.4 canonical strong-backbone protocol
兼容的 candidate split / evaluator / negatives。

B_uv 应优先使用：

    NCNC 的 pair representation / decoder representation

而不是只有一个 scalar score。

如果当前官方 adapter 只能可靠获得 scalar/logit，
记录限制，并保留该 logit。

==================================================
3. DEFINE Z — COMPETING INFORMATION CONTROL
==================================================

CHRI 必须建立在强 Z 上。

--------------------------------
3.1 B_uv
--------------------------------

来自 frozen NCNC。

--------------------------------
3.2 P_u / P_v
--------------------------------

使用 SAME hyperedge latent encoder，
分别独立编码 Eu 和 Ev。

禁止 relation interaction。

使用一个强但标准的 permutation-invariant set encoder：

    shared hyperedge encoder
    + DeepSets or SetTransformer
    + mean/max or learned invariant pooling

P_u 只能看 Eu。
P_v 只能看 Ev。

--------------------------------
3.3 C_uv
--------------------------------

C_uv 必须是 strong candidate-aware structural information。

优先顺序：

1. 如果 repo 已经有可靠的 LPFormer-style / link-centric structural encoder：
   直接复用，不调参。

2. 否则：
   使用 NCNC 内部已经 candidate-conditioned 的 structural representation，
   并明确记录：

       C absorbed by B_NCNC

禁止用：

    只有 CN / degree / shortest path 几个弱标量

然后定义：

    Z = [B, P_u, P_v, C]

如果 C 被 NCNC 吸收：

    Z = [B_NCNC, P_u, P_v]

并在报告中明确说明。

==================================================
4. DEFINE R — RELATION INFORMATION
==================================================

R 必须独立定义：

    R = R(Eu, Ev)

第一轮不要让：

    B
    C
    R-HSPE

进入 relation encoder。

原因：

如果 R encoder 可以重新读取 B/C，
就无法区分：

    relation information

和：

    larger model capacity。

使用一个明确属于 prior-art 风格的 generic relation encoder：

    R_CAT

其目的不是创新，
而是测试 CHRI phenomenon。

建议：

每条 hyperedge 得到 latent：

    z_e

对：

    e_i in Eu
    f_j in Ev

计算：

    M_ij = phi(z_ei, z_fj)

其中 phi 可以是：

    bilinear
    或小 MLP
    或 CATSETMAT-style compatibility

然后：

    R_CAT = rho({M_ij})

rho 必须：

    permutation invariant

例如：

    mean
    max
    mean+max
    或固定 cross-set attention pooling

重要：

R_CAT 的设计冻结。
禁止根据结果不断改 relation operator。

==================================================
5. NESTED PREDICTORS
==================================================

核心不是 residual branch 涨点，
而是 nested predictor comparison。

训练：

    q0(y | Z)

以及：

    q1(y | Z, R_CAT)

两者：

    optimizer
    training epochs
    seed
    negative samples
    initialization policy
    decoder capacity

尽可能严格匹配。

q1 相比 q0 的额外容量必须记录。

另建：

    q1_null

使用 parameter-matched relation branch，
但 relation input 为 zero/null。

==================================================
6. PRIMARY METRIC
==================================================

由于 CHRI 是 conditional predictive information 假设，

PRIMARY：

    binary LogLoss / Cross Entropy

定义：

    Delta_CE =
        CE(q0)
        -
        CE(q1)

如果：

    Delta_CE > 0

表示加入 R 后 held-out predictive log-likelihood 改善。

不要声称：

    finite-model Delta_CE == exact conditional mutual information

只能称：

    operational evidence for conditional predictive relevance

SECONDARY：

    MRR
    Hits@10
    Hits@20
    ROC-AUC

保持当前项目 evaluator。

==================================================
7. PHASE A — LOW-COST SCREEN
==================================================

Datasets：

    Cora
    PubMed

Split：

    validation only

Seeds：

    0,1,2

Epochs：

    5

固定 arms：

A0:
    NCNC backbone only

A1:
    Z

A2:
    Z + R_CAT

A3:
    Z + R_CAT_SHUFFLED

A4:
    Z + NULL_PARAM_MATCHED

--------------------------------
R_CAT_SHUFFLED
--------------------------------

目标：

破坏 relation correspondence，
尽量保持 relation marginals。

不要普通全局随机乱序。

至少按 Z 的近邻或预定义 structural strata
做 matched shuffle：

    candidate i
    从 Z-similar candidates 中
    取另一个 R_j

匹配过程：

    train-only fitting
    no labels
    no validation/test leakage

记录：

    shuffle matching distance
    strata / kNN rule
    marginal preservation diagnostics

Phase A GO 条件：

Cora AND PubMed 都必须满足：

1.
mean Delta_CE(A2-A1) > 0

2.
至少 2/3 seeds：
    CE(A2) < CE(A1)

3.
mean MRR(A2-A1) > 0

4.
A2 优于 A3：
    mean Delta_CE true-vs-shuffle > 0

5.
A2 优于 NULL：
    mean Delta_CE true-vs-null > 0

如果任一数据集完全无 signal：

    CHRI_EARLY_REJECT
    STOP

如果只有一个数据集正向：

    CHRI_TRANSFER_WEAK
    STOP
    不进入 test

==================================================
8. PHASE B — FORMAL VALIDATION
==================================================

只有 Phase A GO 才运行。

Datasets：

    Cora
    PubMed

Seeds：

    0..4

Epochs：

    10

Validation only.

使用完全冻结的：

    Z
    R_CAT
    shuffle rule
    architecture
    optimizer
    evaluation protocol

不允许 tuning。

需要记录 paired per-seed：

    CE
    MRR
    Hits@10
    Hits@20
    AUC

PRIMARY GATE：

Cora：

    Z+R_CAT vs Z:
        mean Delta_CE > 0
        median Delta_CE > 0
        >= 4/5 wins

PubMed：

    Z+R_CAT vs Z:
        mean Delta_CE > 0
        median Delta_CE > 0
        >= 3/5 wins

并且两个数据集都必须：

    Z+R_CAT > Z+R_SHUFFLE
    in mean Delta_CE

以及：

    Z+R_CAT > Z+NULL
    in mean Delta_CE

MRR：

两个数据集 mean paired Delta_MRR 必须 > 0。

如果 primary CE gate 失败：

    CHRI_NOT_CONFIRMED
    STOP

==================================================
9. CONDITIONAL RELATION DIAGNOSTIC
==================================================

在 Phase B validation 上增加：

    matched conditional permutation diagnostic

检验近似假设：

    H0:
        Y ⟂ R | Z

不要把它描述成
“精确 conditional mutual information estimator”。

使用：

    Z-matched permutation / nearest-neighbor conditional shuffle

统计：

    observed Delta_CE

和：

    shuffled Delta_CE distribution

至少：

    500 permutations

如果成本允许：

    1000 permutations

输出：

    CONDITIONAL_RELATION_DIAGNOSTIC.json

记录：

    observed statistic
    null mean
    null std
    empirical p-value
    matching rule

此结果作为支持证据，
不是唯一 GO gate。

==================================================
10. HEURISTIC-CONFOUND DIAGNOSTIC
==================================================

CHRI 最大风险是：

R 只是昂贵的 degree / motif / overlap counter。

因此建立 diagnostic matched candidate set。

尽量匹配：

    degree(u)
    degree(v)

    |Eu|
    |Ev|

    |Eu ∩ Ev| / equivalent overlap statistic

    hyperedge-size mean/std/moments

    CN
    AA
    RA

    已有可用 motif / shared-support statistics

不要改变正式主 validation split。

只创建：

    matched-hard validation diagnostic subset

比较：

    Z
    Z + R_CAT
    Z + R_SHUFFLE

如果主 validation 有明显增益，
但 matched-hard subset：

    Delta_CE ≈ 0
    AND
    Delta_MRR ≈ 0

则：

    CHRI_HEURISTIC_CONFOUND

不要进入模块创新。

==================================================
11. PHENOMENON DECISION
==================================================

只有满足：

    Phase A GO
    Phase B primary gate PASS
    true R > shuffled R
    true R > null
    matched-hard diagnostic 不完全消失

才允许：

    CHRI_PHENOMENON_CONFIRMED

此时才能继续下一阶段。

否则：

    CHRI_KILL

并停止。

==================================================
12. ONLY IF CHRI CONFIRMED:
    CONDITIONAL RELATION MODULE
==================================================

此阶段验证审计中提出的：

    Conditional Relation Innovation Block
    working name: CRIB

注意：

CRIB 仍是 working name。
不要宣称 novelty 已证明。

--------------------------------
12.1 raw relation
--------------------------------

    r = R_CAT(Eu, Ev)

使用已经冻结的 SAME relation encoder。

禁止为了 CRIB 更换更强 R。

--------------------------------
12.2 conditioning state
--------------------------------

    z = Z

--------------------------------
12.3 nuisance predictor
--------------------------------

学习：

    m_psi(z) ≈ E[r | z]

训练 nuisance loss：

    L_nuis =
        ||m_psi(z) - stopgrad(r)||^2

--------------------------------
12.4 relation innovation
--------------------------------

定义：

    r_delta =
        r - stopgrad(m_psi(z))

其解释：

    relation component not predictable from Z

--------------------------------
12.5 predictor
--------------------------------

    s0 = predictor_from_Z(z)

    correction =
        g_omega(r_delta)

    final =
        s0 + correction

--------------------------------
12.6 conditional-null regularization
--------------------------------

从与 z_i 匹配的 candidate 中
取得：

    r_tilde_i

匹配不能使用 label。

要求：

真实：

    g(r_delta_i)

可以提高 prediction，

但 conditional-null：

    g(
        r_tilde_i
        -
        stopgrad(m(z_i))
    )

不应产生系统 correction。

训练：

    L =
        L_pred
        +
        lambda_nuis * L_nuis
        +
        lambda_null * L_null

其中：

    L_null =
        || correction_null ||^2

重要：

lambda 使用一次预注册的小范围固定设置。

不要 validation sweep 大量超参数。

建议：

    lambda_nuis = 1
    lambda_null = 1

如果数值尺度明显不稳定，
允许只做 loss-scale normalization，
不得按最终 MRR 调参。

==================================================
13. CRIB ABLATIONS
==================================================

固定比较：

M0:
    Z

M1:
    Z + raw R_CAT

M2:
    Z + residualized R
    (nuisance subtraction only)

M3:
    Z + CRIB
    (residualization + conditional-null regularization)

M4:
    Z + shuffled relation

参数尽量匹配。

CRIB 只有在：

Cora + PubMed validation 上：

    M3 > M1
    in mean Delta_CE

并且：

    M3 > M1
    in mean MRR

才可称：

    CRIB_EMPIRICALLY_SUPPORTED

如果：

    M1 > M0
    但
    M3 ≈ M1

则：

    CHRI phenomenon supported
    CRIB module NOT supported

不要为了救 CRIB 调结构。

==================================================
14. ORTHOGONALITY WITH INNOVATION 1
==================================================

如果 CHRI phenomenon confirmed：

加载 FINAL_FROZEN R-HSPE。

严禁更新 R-HSPE 参数定义。

在 SAME protocol 下比较：

O0:
    Z

O1:
    Z + frozen R-HSPE

O2:
    Z + selected CHRI relation method
       (优先 CRIB；若 CRIB 不支持则 raw R_CAT 只作为 phenomenon probe)

O3:
    Z + frozen R-HSPE + selected CHRI method

核心问题：

    O3 > O1 ?

如果不是：

    CHRI may duplicate Innovation 1

记录：

    I2_COMPLEMENT_TO_I1 = YES / NO

只有：

    O3 > O1

在 Cora 与 PubMed validation 均为正，
才进入最终 test。

==================================================
15. TEST UNSEAL
==================================================

只有同时满足：

    CHRI_PHENOMENON_CONFIRMED
    I2_COMPLEMENT_TO_I1 = YES

才允许打开 test。

Test：

    Cora
    PubMed

Seeds：

    0..4

Epochs：

    frozen final epoch 10

共享：

    candidates
    negatives
    seed pairing
    initialization
    training permutation
    RNG traces

最终 test arms：

T0:
    Z

T1:
    Z + frozen R-HSPE

T2:
    Z + selected Innovation-2 method

T3:
    Z + frozen R-HSPE + Innovation-2

T4:
    Z + R_SHUFFLE

如果 CRIB validation 不支持：

不要把 CRIB 放 test。

如果只有 raw generic relation encoder 支持 CHRI：

Test 可以验证 CHRI phenomenon，
但最终状态必须写：

    CHRI_PHENOMENON_SUPPORTED
    MODULE_INNOVATION_NOT_ESTABLISHED

不能假装第二个方法创新已经完成。

==================================================
16. THIRD DATASET
==================================================

Citeseer 只在：

    Cora + PubMed final validation pass

以后运行。

先：

    validation only
    3 seeds
    10 epochs

如果失败：

    CITeseer_CHRI_TRANSFER_NOT_SUPPORTED
    no test

不要隐藏。

如果通过预注册 gate，
才允许 test。

==================================================
17. FINAL DECISION LOGIC
==================================================

只允许以下最终状态：

A.

    CHRI_KILL

含义：
relation information 在强 Z 后没有稳定 conditional value。

B.

    CHRI_PHENOMENON_SUPPORTED
    MODULE_INNOVATION_NOT_ESTABLISHED

含义：
relation source 有独立信息，
但 CRIB 没有超过 generic relation encoder。

C.

    CHRI_AND_CRIB_VALIDATED

要求：

    CHRI gate pass
    CRIB > raw generic relation on validation
    frozen test positive
    R-HSPE + CRIB > R-HSPE
    true relation > shuffled relation

D.

    CHRI_SUPPORTED_BUT_NOT_COMPLEMENTARY_TO_I1

含义：
relation 有效，
但加入 frozen R-HSPE 后没有额外增益。

这种情况下不能作为论文第二创新。

==================================================
18. REQUIRED ARTIFACTS
==================================================

创建：

HYPERGRAPH_RESEARCH/CHRI_V18/

至少输出：

00_PROTOCOL.md
01_LEAKAGE_AUDIT.json
02_FEATURE_DEFINITION.md
03_PHASE_A_RESULTS.json
04_PHASE_B_RESULTS.json
05_CONDITIONAL_RELATION_DIAGNOSTIC.json
06_MATCHED_HARD_DIAGNOSTIC.json
07_CHRI_DECISION.md
08_CRIB_RESULTS.json
09_I1_I2_ORTHOGONALITY.json
10_TEST_RESULTS.json
11_THIRD_DATASET.json
FINAL_REPORT.md
SOURCE_HASHES.json
RUN_MANIFEST.json

如果某阶段没有执行：

对应 artifact 写：

    NOT_RUN
    reason

不要伪造空结果。

==================================================
19. FINAL REPORT CONTENT
==================================================

FINAL_REPORT.md 必须回答：

1.
CHRI hypothesis 是否成立？

2.
Z 的 exact definition 是什么？

3.
R 的 exact definition 是什么？

4.
加入 R 后：

    Delta LogLoss
    Delta MRR

分别是多少？

5.
true relation vs matched-shuffle：

结果是什么？

6.
degree/motif matched diagnostic：

是否仍有 signal？

7.
CRIB 是否超过 raw generic relation encoder？

8.
CHRI 是否与 frozen R-HSPE 互补？

9.
Citeseer 是否迁移？

10.
Innovation 2 最终状态是什么？

==================================================
20. NO CLAIM INFLATION
==================================================

即使成功，也禁止写：

    first cross-hyperedge interaction
    first conditional-information link predictor
    first use of conditional mutual information
    first hyperedge relation model
    exact CMI measured
    universal transfer

如果成功，安全 claim 应接近：

    After controlling strong pairwise,
    independent incident-hyperedge,
    and candidate-aware structural representations,
    endpoint incident-hyperedge relations retain
    measurable incremental predictive relevance
    on the supported datasets.

如果 CRIB 也成功：

    A conditional relation innovation block
    further isolates relation components
    not predictable from the competing information state.

==================================================
21. COMPUTE / EXECUTION
==================================================

Server GPU 可以正常使用。

不要因为节省 GPU：

    减 seeds
    改 epochs
    跳过 paired controls

但必须：

    stage gate

避免在已经失败的 hypothesis 上继续浪费训练。

不要做 broad architecture search。

不要自动生成十几个 variants。

严格执行预注册 arms。

==================================================
22. FINAL C2C HANDOFF
==================================================

最终只返回一个清晰 HANDOFF：

STATUS:
EXECUTED

TASK:
CHRI_V18

WORKSPACE:
DCDLP-main

PHASE_A:
PASS / FAIL

PHASE_B:
PASS / FAIL / NOT_RUN

CHRI:
CONFIRMED / KILL / WEAK

TRUE_VS_SHUFFLE:
...

MATCHED_HARD:
...

CRIB:
SUPPORTED / NOT_SUPPORTED / NOT_RUN

I2_COMPLEMENT_TO_I1:
YES / NO / NOT_RUN

CORA_TEST:
...

PUBMED_TEST:
...

CITESEER:
...

FINAL_INNOVATION_2_STATUS:
...

PRIMARY_ARTIFACT:
HYPERGRAPH_RESEARCH/CHRI_V18/FINAL_REPORT.md

NEXT_EXPECTED_STEP:

If CHRI_AND_CRIB_VALIDATED:
    freeze Innovation 2 and prepare handbook.

If CHRI phenomenon only:
    do not freeze a module;
    review whether a new method contribution is still needed.

If CHRI_KILL:
    stop this direction and return to Innovation 2 search.

完成后停止。

不要开始 Innovation 3。
不要修改 Innovation 1。