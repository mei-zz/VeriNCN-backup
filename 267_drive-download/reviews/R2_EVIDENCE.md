# Reviewer 2

评审日期为 2026-10-18。评审对象是共享不可变材料包中的 V4.4，目标为一般 Q2/Q3 方法或应用期刊。以下判断侧重实验有效性与充分性，不代表任何期刊的录用判断。

## 评审范围与总体判断

我独立阅读了完整 manuscript.md、共同实验协议、五组结果 JSON、上下文实现和正式训练接口，并追查了原始候选输入接口及 V17.3 冻结协议。未读取其他评审意见，未运行训练或模型评估，未改变论文与实验材料。本文中的行号指共享包 manuscript.md；JSON 指针以顶层字段及 dataset/control 条件定位，不依赖数组顺序。

**总体判断** 当前证据已足以支撑一个有明确范围的方法应用结论。在指定三个引文图、既有划分、固定 1:20 候选与已报告预算下，小型 context-contrast 残差相对若干匹配语义头提供优化重复层面的 MRR 增益。没有发现必须再训练才能建立这一有限结论的阻断问题。建议完成候选协议复现说明及局部统计措辞修订后投稿。不能由此延伸为完整结构编码必要性、候选路由必要性、收敛后普遍优势或未见图上的可靠泛化；V4.4 已大体主动排除了这些强主张。

感兴趣的读者包括图学习方法研究者，以及希望在已有结构链路预测器上加入低参数属性修正的应用研究者。主要价值是可复用的残差接口、清楚的目标删除定义和包括负面结果的控制实验。它不是原生超图观测或新的独立数据资源。

## 主要优点

1. 语义头比较具有实际识别力。五轮的 cosine、neighbor mean、uncentered cross、self affinity、shuffle 等控制保留 33 参数头，20 轮继续比较 D_CONTEXT 与 D_COS。20 轮测试差为 +0.013252/+0.006743/+0.010162，均为 10/10 正差，属于本文最直接的效用证据。证据为第 5.2、6.2、7.1 节及 TEST20_RESULTS.json 的 contrasts20，control=D_COS。
2. 作者没有把 nominal parameter equality 当作有效容量相等。常量输入、断开的参数、shuffle 分层保留的信息均有披露。20 轮 count replacement 接近 full，架构完整的 router-shuffle 没有稳定优势，已经足以限制 I1/I2 的性能归因，不应为了取得正结果继续追加变体。证据为第 4.3、5.2、7.2 节，表 8、11、15。
3. 5 与 20 轮分开报告，原始不利结果保留。BUDDY20 在 Cora 明显更强，BUDDY100 反而较弱，两者均列出；这比只呈现更弱外部行更可信。外部比较定义为适配后的共同候选研究，并说明 masking、PPR、负例池和计算量差异。证据为第 5.2、6.4 节及 BUDDY_TEST_RESULTS.json。
4. 统计单位已有正确限定。十个 seed 是固定图与划分上的优化重复，未包装成十个图样本；CE/AP 的人工类别比例及 Hits@20 饱和问题也有明确说明。测试集的历史使用和后续批次重用并未隐去。

## Major Concerns

### R2-M1 候选负例的生成与数据划分来源尚未形成可复现的论文协议

- **Severity** Major
- **Blocking** No
- **Axis** reproducibility
- **Evidence status** located
- **Claim pointer** 第 3 节及第 5.1 节将任务定义为每个正查询与 20 个固定负例的排名；第 5.1 节第 231 行称使用 citation benchmarks 的 existing publication splits，并引用 Planetoid。
- **Evidence pointer** manuscript.md 第 63、231–243、389 行；原始 `HYPERGRAPH_RESEARCH/R_HSPE_BENCHMARK_V17_3/00_PROTOCOL.md` 的 Test 段；`HYPERGRAPH_RESEARCH/PAPER_FINAL_EXPERIMENTS/scripts/campaign.py` 第 58–111 行；`R_HSPE_BENCHMARK_V17_3/FROZEN_AUDIT.json` 的 datasets。
- **Concern** 正文提供了负例数、共同候选与训练负例的可见信息，却未明确评估负例是任意无序节点对、共享端点替换，还是某种困难候选；也未交代 query 内是否无放回、query 间是否重复、完整已知正边过滤和生成种子。追溯原始冻结协议可确认，历史评估负例生成曾排除包括 heldout 在内的全部已知正边，而训练过滤只使用训练边。这个合理的评估构造步骤应直接写入论文，避免与“test labels only in metric step”等泛化表述混淆。第 389 行“queries share the 20 negatives”也有歧义，需区分跨模型共用候选与不同 query 共用同一组负对。划分本身应给出其确切构造来源，而不能只靠数据集来源引用让读者重建边划分。
- **Why it matters** 在只有 21 个候选的任务中，候选产生方式决定 MRR 的难度与可解释对象。相同数组保证模型间可比，却不足以让他人构造同一任务。当前问题不推翻已有共同候选上的相对结果，但显著削弱复现和实际应用解释。
- **Resolution test** 用既有候选清单、生成源代码和冻结哈希补一张协议表。逐项列出正边划分来源、负例分布、端点约束、已知正边排除范围、重复规则、seed 及数组 hash。必要时进行只读数组一致性审计，报告重复和交集，不筛掉已有候选，不重算模型成绩。若原生成器无法定位，应明确标注历史固定候选及未恢复字段，并随文提供可合法发布的候选清单。此项由材料整理和文字修正解决，无需新 split 或训练。

## Minor Comments

### R2-m1 分批 Holm 的推断范围需要在显著性叙述附近更直白

- **Severity** Minor
- **Blocking** No
- **Axis** statistical-rigor
- **Claim pointer** 摘要与第 6.2 节强调 20 轮语义比较显著，第 6.4 节强调 BUDDY 六比较校正通过。
- **Evidence pointer** 第 5.1、5.3、6.2、6.4 节；TEST20_RESULTS.json 的 families 与 contrasts20；BUDDY_TEST_RESULTS.json 的 paired_contrasts。
- **Issue** 原始 18 比较、20 轮 21 比较、预算变化 15 比较、外部 BUDDY 六比较有各自 family。现有说明允许核对，但各 family 的 Holm 并不构成整个反复使用 benchmark 的统一错误率保证。历史测试重用也不能由一次 batch 冻结消除。作者已承认不是新盲测，因此无需另造 holdout。
- **Required correction** 在摘要或首次显著性结论处明确 p 值是各自声明批次内的条件性证据，并用一张时间顺序表连接协议冻结、验证观察、授权与测试批次。不要合并不同实验的 p 值来声称全研究验证成功，也不必事后把所有探索比较强行混为一个新确认性 family。现有记录足够。

### R2-m2 query 层二项 p 值与依赖结构不相称

- **Severity** Minor
- **Blocking** No
- **Axis** statistical-rigor
- **Claim pointer** 第 6.2 节使用 82 对 56 个 query signs 和 descriptive binomial p=0.033 描述 CiteSeer 的增益广度。
- **Evidence pointer** manuscript.md 第 389 行。
- **Issue** 同一图上的 query 共享节点与邻域，且 query signs 汇总自同一组优化模型。即使标注 descriptive，二项 p 值仍容易被读作独立 query 的显著性证据；其独立性不由该设计建立。改善、持平、变差比例本身已经传达了有用信息。
- **Required correction** 保留计数及比例，删除该二项 p 值，或者完整限定其只是忽略图依赖的参考量且不用于结论。无需再构造另一套显著性检验，也不应用 query×seed 数目替换十个优化重复的统计单位。

### R2-m3 将容量控制与信息控制的用途统一写清

- **Severity** Minor
- **Blocking** No
- **Axis** claim-moderation
- **Claim pointer** 第 7.5 节第 547 行称小路由优势在匹配 83 参数 capacity 时未得到重现。
- **Evidence pointer** 第 4.3、7.2、7.5 节及表 15；CAP20_RESULTS.json 的 design、capacity_contrasts。
- **Issue** 正文别处已正确说明 GLOBAL_CAP_CONTEXT 的零输入使部分权重不起作用，因此这里简称匹配 capacity 仍略强。ROUTER_SHUFFLE_CONTEXT 保留架构和参数，但分层仍保留部分候选信息，也不是“完全去除路由信息”。
- **Required correction** 将这里统一写成 declared parameter count，并把结论保持为未建立路由优势。无需通过再加 padding、参数或训练追求所谓完全容量相同。

## 对未完成实验的必要性判断

| 问题 | 现有证据可以建立什么 | 是否阻断当前有限主张 |
| --- | --- | --- |
| I1 详细 rank-token 编码是否必要 | count replacement 在验证和 20 轮测试都接近 full，历史零秩结果混合 | 否。必须保留“必要性未建立”，不得用 package gains 代替该结论 |
| I2 候选路由是否必要 | fixed/global/shuffle 及 20 轮路由控制未建立稳定额外优势 | 否。架构可被描述，机制优势不能声称 |
| context subtraction 是否有实用价值 | 等参数 semantic controls 支持该指定输入构造的效用 | 否。它不证明唯一机制，也不证明减法优于所有 q、b 联合可学习函数 |
| 个体 target deletion 与 host minibatch deletion 不同 | 共同 host 控制保留同一差异，未见标签进入特征的证据 | 否。应保留 scope 说明；不能据此单独判定泄漏 |
| 20 轮是否训练收敛、是否适用于原生新负例重采样 | 只支持固定负例池预算扩展；5→20 变化很大 | 否。收敛和原生重采样主张已排除 |
| 现代外部比较是否不足 | 已有适配 BUDDY、LPFormer，存在真实 adverse Cora 结果 | 否。无需默认补齐所有 SEAL/ELPH/Neo-GNN 等名称；外部 superiority 须维持当前限定 |
| 新图、新领域或新候选难度泛化 | 当前三图和一套候选不能建立 | 否。若提高主张范围才需要相应新证据 |

**需要在论文成立前解决的技术问题** 未识别出 Blocking Yes 项。R2-M1 是实质性复现修订；它可通过已有来源和清单完成。保留现有证据范围时，没有必做的新模型实验。

## 目标期刊维度评估与建议姿态

原创性以具体构造和集成为限，通用 set encoding、路由和双线性比较本身不是新的基本原理。科学价值是受控的局部修正与实用集成，适合以方法复用和实验清楚为重点的目标读者。技术可靠性在共同候选、匹配语义头和负面控制层面较强，外推范围有限。复现性主要剩下候选与 split 的可复现协议说明。可读性总体清楚，读者应能分辨设计产物、性能证据和机制归因。

建议按上述有限定位修订后投稿，不将“还没有证明所有结构模块必要”解释成无限补实验的任务，也不以拒绝显著的路由对照作为更换历史 I1/I2 定义的理由。

## 至多三项优先解决程序

### P1 必做材料审计，补全固定候选协议

- **Arms** 共同输入审计覆盖 full、D_COS、COUNT_CONTEXT、routing controls、BUDDY、LPFormer 的输入清单，不运行任何模型。
- **Unchanged variables** 原三图、原 split、原候选顺序、原负例、原 checkpoint 全部保留。
- **Budget** 三图、已有 seeds 0–9，新增训练 0 epoch，新增模型评分 0 次。
- **Metrics** 数组 hash、shape、query 内与跨 query 重复数、正边交集、端点约束和可定位的生成 seed，不产生新的 MRR。
- **Falsifying control** 不把“hash 相同”当作负例生成规则正确的证明；若发现跨 arm 数组不同或负例与已知正边异常交叉，应按原记录披露并先判定影响，禁止静默过滤后改成绩。
- **Existing saved outputs** 冻结协议、候选清单和 input hashes 已足以起步。生成种子与采样分布须追溯原生成器，未找到时如实标注。此程序解决 R2-M1，无需再测试。

### P2 用已有结果完成一页证据归因表

- **Arms** full、D_COS、N_CONTEXT、COUNT_CONTEXT、FIXED_CONTEXT、ROUTER_SHUFFLE_CONTEXT、GLOBAL_CAP_CONTEXT，另列 BUDDY20/100 与 LPFormer100。
- **Unchanged variables** 原划分、候选、5/20 轮预算、seed 配对、已声明检验 family 均不更改。
- **Budget** 三图、seeds 0–9，新增训练和模型评分均为 0；只读取现有汇总与 per-seed 输出。
- **Metrics** MRR paired Δ、10-seed wins、现有 CI 与 family 内 Holm p，同时列 adverse results。CE/AP 可辅助说明排序收益不等于校准收益。
- **Falsifying control** COUNT_CONTEXT 接近 full、路由控制无稳定优势、BUDDY20 胜 Cora 均作为反证列出；任何一项都不得由增加新 seeds 至显著来“解决”。
- **Existing saved outputs** 共享 TEST20、BUDGET20、CAP20、MECHANISM120、BUDDY_TEST_RESULTS 已足够。这是呈现与核对程序，不是新增实验，不把 family 重分组包装成新确认。

### P3 条件性可选实验，原生负例重采样的最小稳健性检查

仅当作者要将“固定负例池下效用”扩展为“20 轮原生重采样下效用”时执行。当前稿可用保留范围限定替代此实验。

- **Arms** full 与 D_COS 两臂，各有既有固定池 20 轮输出作参考。
- **Unchanged variables** 原三图及 split、同一 host/语义头初始化、学习率、batch size、目标 masking、固定 epoch20；epochs1–5 保留原 schedule，epochs6–20 两臂共用新生成的 train-visible 负例。预先扩展 target-deleted caches，保持训练 normalizer 定义一致并记录，禁止依据验证结果改预算。
- **Budget** 三图 × 两臂 × seeds0–9，共 60 个 20-epoch fits；不新建划分，不先小样本筛好看的图或 seed 再扩充。仅验证评分，测试默认关闭。
- **Metrics** validation MRR 为主，paired Δ、wins 与一次预声明三图 family；CE/AP 和训练成本为次。比较原固定池差值只作 schedule 敏感性描述。
- **Falsifying control** D_COS 是匹配头反证臂。若效应缩小、消失或转负，保留并将结论限定到固定池；不得追加模型、epochs 或 seed 寻找通过。
- **Existing saved outputs** 不足以替代原生重采样轨迹，但足以支持当前限定结论。不得自动评分现有测试集；任何新测试程序须有单独、具体、有界的授权，不能沿用历史批次授权。

本报告至此冻结，SHA256 记录见同名 .sha256 伴随文件。冻结前未比较或接收其他评审的内容。
