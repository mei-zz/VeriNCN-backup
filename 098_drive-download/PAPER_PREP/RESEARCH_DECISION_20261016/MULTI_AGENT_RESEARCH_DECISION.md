# Part 1 [Manuscript Quality Diagnosis]

日期：2026-10-16（Asia/Shanghai）。目标：三区/二区期刊、三个有说服力的贡献。本文为研究决策，不是已获验证的新算法报告，也不是录用预测。

## 当前结论

已经具备完整稿件、冻结实现、较好的可复现记录和真实正向结果，但尚未具备三个已验证的创新点。现阶段瓶颈是方法必要性、与近邻方法的区别、充分训练下的外部竞争力；不是缺少实验数量。已有结果不能删除，旧稿也不能继续仅以早期正向结果定位论文。

本轮仅做本地资料审查、文献核验、多agent交叉讨论，以及一个不使用真实数据的合成前向数学检查；未训练模型、未读取历史test数组、未更新稿件或冻结方法。

本地核验：Git根目录 `E:/我的资料库/Documents/Downloads/DCDLP-main`，HEAD `5da7af3d282f4378b128a0ef8fb7f2e3503a9c74`。本轮不声称重新核验了服务器最新运行状态。

## 客观证据

各行属于不同协议，绝对分数不能跨行直接比较。

| 工作 | 真实正向证据 | 限制与反证 | 当前可辩护定位 |
|---|---|---|---|
| 冻结R-HSPE | 历史冻结测试相对NCNC：Cora ΔMRR +0.0181，9/10胜，Holm .03516；PubMed +0.0299，10/10胜，Holm .02344 | CiteSeer −0.0191；不能说明每个结构细节必要 | 有效但数据集相关的候选结构残差 |
| V34A结构必要性 | 完成216个fits；与部分低阶摘要不同的表示可被构造和诊断 | raw-star token可由原图精确重建；9/9缓存、524,802候选行hash一致。确认阶段full−weighted-projection：Cora −.003997（1/5），PubMed −.006303（0/5），CiteSeer −.007733（2/5） | 图可恢复的归纳偏置；不是独立原生超图信息；full机制仍未立住 |
| DSR fresh split | 1800 fits；PubMed相对equal fusion +.005258、global weights +.005147、重复GRAPH +.005901，均12/12 split胜、Holm .005859 | PubMed相对context shuffle仅+.000542、Holm .18457；Cora近零；CiteSeer相对equal −.088731、0/12胜。声明参数相同但活动容量不同 | PubMed上复现的架构效用；候选上下文必要性未建立，不宜继续作为已验证独立路由原理 |
| COS 20 epochs | Cora MRR .785215→.806445，Δ+.021229，3/3胜，并胜过所设匹配控制 | PubMed .939591→.939538，Δ−.000053、1/3胜；复用canonical validation、3seeds | 单数据集探索信号；原始COS本身不是新创新 |
| V35A SCLR | PubMed对generic listwise有部分均值改善 | 关键shuffle只2/5胜，移去主导seed后差值变负；跨数据集不稳定 | 不提升为创新3，不救援 |

主要本地来源：

- `result/PAPER_FINAL_EXPERIMENTS/PAPER_RESULTS_SUMMARY_ZH.md`
- `result/innovation_strengthening/V34A_RHSPE_STRUCTURAL_NECESSITY/FINAL_REPORT.md`
- `result/innovation_strengthening/V34A_RHSPE_STRUCTURAL_NECESSITY/05_CONFIRMATION/CONFIRMATION_STATISTICS.json`
- `result/innovation_strengthening/DSR_ROUTING_FRESH_SPLIT_CONFIRMATION/FINAL_REPORT.md`
- `COS_BREAKTHROUGH_RESEARCH/FINAL_REPORT.md`、`runtime/POSTRUN_AUDIT.json`、`runtime/ERROR_ANALYSIS.json`
- `AUTONOMOUS_INNOVATION_3/07_INNOVATION_3/V35A_FINAL_SCIENTIFIC_REVIEW.md`

统计解释：五个seed的双侧exact sign-flip最小p=.0625，不能把不显著全部解释为无效；但full相对weighted projection的负均值也不能用统计功效不足掩盖。DSR的10优化seed嵌套在12个split内，1800 fits不是1800个独立图样本。

## 多agent讨论与分歧

本轮实际调用三个子agent：`current_paper_audit`（论文与证据）、`targeted_ideas`（候选设计）、`independent_feasibility`（独立反驳与查新），由主agent核对原始确认统计并综合。候选设计结果发给独立审查者，审查者的LPFormer反驳又回传设计者；不是将互不相干的建议简单拼接。

| 讨论者 | 首轮意见 | 用户提出三个贡献目标后的意见 |
|---|---|---|
| 论文审查 | 先纳入V34A/DSR新证据并补强外部baseline，不凑第三算法 | 表示＋交互＋计算可以形成连贯贡献，但每项必须有自己的证据；普通缓存不能算计算创新 |
| 候选设计 | 首先独立来源图验证；联合语义候选低优先级 | 发现分段仿射的隐式计算路线，有比再加gate更明确的数学抓手；联合语义仍是最弱一环 |
| 独立可行性 | LPFormer是最近强baseline；当前不足两个已确证机制 | 联合语义与LPFormer重叠高；隐式计算具有降阶潜力，但Sliced ReLU Attention是重要近邻，不能宣称排序/前缀技术首创 |

共识：不把DSR或COS改名后充当第二、第三新算法。分歧主要在外部baseline与新来源图哪个先做；综合建议先解决一个最近强baseline的可比性，再扩展来源，避免同时引入两类工程不确定性。若用户选择继续争取三项技术贡献，先做可快速证伪的隐式计算门禁；该门禁不是额外模型搜索。

## 当前论文的主要风险

1. 旧稿V3.1没有完整吸收V34A图可恢复性及DSR 1800fits结果；需要科学内容更新。
2. 缺少与LPFormer等近邻强方法的同协议可比结果，无法证明外部竞争力，也不能宣称SOTA。
3. R-HSPE全表示必要性不稳定；DSR机制与Link-MoE/LPFormer接近且关键控制未通过。
4. 三个citation数据集、5epoch旧主表、1:20均匀负例限制适用范围；Hits@20接近饱和。
5. 原始COS的收益依赖数据和训练长度，不应据此直接推导“CN=0专属补偿”机制。这里的诊断CN来自raw-star投影共同支撑，并非原始训练图一跳CN。

# Part 2 [Revision Roadmap]

## 推荐的三个贡献结构：表示、交互、计算

这是目标框架，不是三项已完成创新的认证。若其中一项未过门槛，必须如实删除相应创新主张，不能用实验数量填补。

### 贡献1：候选局部rank-pair多重集表示（现有基础，需收窄与补强）

保留冻结R-HSPE，强调其作为紧凑图派生结构编码的归纳偏置、候选端点对称性与训练ECDF标准化。图可恢复不等于方法没有贡献；但不能再主张“不可还原的原生超图信息”。与scalar count和weighted projection的对照不能省略。若充分训练与外部比较表明计数替代同样好，则仅保留特定有效场景，不宣传完整token机制的普适必要性。

### 贡献2候选：同一结构支撑上的尺寸—语义联合关系（准确率候选，风险最高）

固定一个候选定义，不进行公式搜索：对token `(w,e,f)`，以原始训练可见属性定义

\[
q_w=\cos(x_u,x_w)\cos(x_v,x_w),
\]

将 `(r_e,r_f,q_w)` 的联合关系送入对称集合编码。端点COS只看u/v；原R只看尺寸；独立汇总后一般丢失两者的对应关系。该分支不引入超出完整(A,X)的新信息，只增加显式关系归纳偏置；NCNC自身已经接触属性与结构，不得称其完全无法表达这些信息。

要与计算算法兼容，token神经元可限制为

\[
\operatorname{ReLU}[w_1(a+b)+w_2|a-b|+w_3ab+w_4q_w+c].
\]

support内q固定，可作为该support的bias，保留分段仿射性。任意复杂MLP不再自动具备后述加速性质。此式只是待检验设计，不修改冻结I1。

**独立审查结论：**产生MRR增益 `UNCERTAIN`；有明确论文问题 `PASS`；方法差异与新颖性 `UNCERTAIN/HIGH_OVERLAP_RISK`。LPFormer已在同一上下文节点联合使用属性与相对结构位置，区别只可能是具体rank-pair多重集与绑定设计。不是首次结构语义融合。

必须比较：①R+COS；②容量匹配的两边际late fusion；③同输入的attributed-support聚合；④保持尺寸与语义边际的对应打乱；⑤LPFormer近邻对照。joint需超过强控制，而不只是超过M3。

打乱必须处理support重复度：support间乱换语义会改变token加权语义边际，逐token乱换又破坏一个support具有同一q的规则。可在同token multiplicity的support组内置换，并报告真实change rate与覆盖；低power则不能宣称机制成立。投影support零的候选没有直接token，不能假装该分支自动补足所有结构空白。

### 贡献3候选：无需展开笛卡尔积的精确结构池化（计算收益，不是精度收益）

冻结单隐单元为

\[
z(a,b)=w_1(a+b)+w_2|a-b|+w_3ab+c.
\]

固定a：

\[
b\le a:\ z=(w_1-w_2+w_3a)b+(w_1+w_2)a+c,
\]

\[
b>a:\ z=(w_1+w_2+w_3a)b+(w_1-w_2)a+c.
\]

两段均为b的仿射函数。排序b并维护前缀计数与和，可对ReLU激活区间二分，计算sum/mean；max查每段实际端点，包括a附近前驱/后继。对每个support，显式代价O(hmn)可改为排序/读入O(m+n log n)及参数步O(h min(m,n) log max(m,n))。预排序与数据读取不能从总成本中省掉。跨support聚合和计数保留。此方法即使rank不重复也可能降阶，区别于np.unique去重。

三位agent均认为代数推导有依据；但正确反传、GPU性能、真实输入收益与新颖性尚未完成。特别处理max并列的multiplicity梯度、ReLU零点、零斜率、空集、端点交换；实数等价不代表float32逐位相同或训练轨迹完全相同。

**本轮额外无训练验证：**`range_pool_precheck.py`在1000组带重复rank、空集、常数/零/随机神经元的合成输入上比较枚举和隐式mean/max，并检查端点交换。float64最大前向绝对误差 `4.75175454539567e-14`（门限1e-10），通过。没有真实图、没有训练、没有test。完整反传、float32、真实GPU/端到端加速均未验证，不能把此PASS当算法已经完成。

**独立审查结论：**精度预期应保持不变；计算/内存收益 `PLAUSIBLE_NOT_MEASURED`；论文技术角度 `PROMISING_CONDITIONAL`；差异/新颖性 `UNRESOLVED`。Sliced ReLU Attention已用排序进行准线性ReLU计算，不能把前缀和技巧称首次。要争取特定含绝对差/双线性核、sum/max及严格反传的完整算法贡献。

## 最快执行顺序与停止条件

以下为工作包和计划上限，不是GPU墙钟承诺；本轮没有自动启动这些训练。

1. **先设一轮无训练技术门禁。** 延续已通过的合成前向检查：补齐反传、float32、对抗tie、真实候选m/n分布与R分支耗时占比；不遍历真实test。若R分支不构成显著成本、range方案输给分块/unique基线或反传不一致，降为实现优化，不再计创新3。新算法实现应独立于冻结版本保留可复现比较。
2. **补一个最近强外部baseline。** 先官方LPFormer；工程适配设一个工作日检查点，不能正确适配则明确NR，不拿近似复刻冒充。公平固定split/候选/target masking/预算和官方配置的调参机会，报告5epoch和20epoch为两个独立预声明协议，不将相同epoch数直接等同相同算力。记录训练、缓存、推理和峰值内存。不能把原论文分数复制进同协议表。
3. **联合语义只给一次有限机会。** 先无标签覆盖/置换power/实际图可实现反例审查，通过才运行一个锁定pilot。建议三数据集×六臂×三配对seed×固定20epoch；M3仅作历史架构参考，另外五臂统一采用H=NCNC+冻结R+COS宿主，分别为H基线、H+joint、H+边际融合、H+attributed-support、H+有效binding-shuffle。H参考臂本身不冒充同容量机制对照；joint、边际、attributed、shuffle必须匹配连接参数/可达容量、输入可见性和初始化，不能靠不使用的padding凑参。预先冻结主要对比、实质效应门槛及晋级规则，3seeds只做筛查、不声称显著。只在joint相对各强控制有重复正向信号时进行新seed与封存确认。失败不换q公式救援。
4. **确认与论文收口。** 一次新来源属性图/独立保留数据检验，数据按任务许可与规模预选而非结果筛选；新划分不等于新图。对确认阶段做一次锁定评估，不能继续回到已反复使用的canonical validation寻找提升。将所有已完成正负结果更新到新稿。若交互或计算贡献失败，明确当前三个创新目标尚未实现，选择收窄稿件或另外立项，不伪造三点完成。

用日历压缩方式应并行做“文稿证据整合”和“无训练技术门禁”；不是同时启动多轮候选海选。起步两三个工作日应得到是否值得继续的技术判断，实际完整模型和外部数据适配可能更久，无法据当前日志承诺几天获得正结果。

## 哪些不值得继续投入

不再开发同源CN/degree/path统计的换名版本，不再救SCLR、OT互惠匹配或背景校准；不继续用更多canonical-validation seed追求转正。不把数据集/分区称独立算法创新，不把普通去重、多写图表或常规统计检验算第三技术创新。

## 近邻文献与差异边界（定向查新，非穷尽检索）

- [NCNC, ICLR 2024](https://proceedings.iclr.cc/paper_files/paper/2024/hash/3efb4bdc6bfe13e1ff95b4407c37961d-Abstract-Conference.html)：宿主本身已聚合共同邻居表示。
- [LPFormer, KDD 2024](https://arxiv.org/html/2310.11009v4)：同上下文节点属性与结构位置的联合编码，是语义候选最重要近邻和强baseline。
- [Link-MoE, NeurIPS 2024](https://proceedings.neurips.cc/paper_files/paper/2024/hash/1d0bcb52067128f826c86db234280dce-Abstract-Conference.html)：候选级专家选择已有先例，DSR不能宣称通用路由首创。
- [BUDDY, ICLR 2023](https://openreview.net/pdf?id=m1oqEOAozQU)：结构计数与属性处理的高效强基线，相关但不是当前joint设计完全相同的公式。
- [Sliced ReLU attention, 2025/2026](https://arxiv.org/abs/2512.11411)：排序计算pairwise ReLU的直接近邻；目前是预印本，不能据此宣称新算法已被它完全覆盖，也不能忽略它。

二区/三区不是“凑齐三项模块”后的自动结果。具体分区需在选刊时按用户采用的JCR或中科院体系、学科和年份核验；本轮未推荐或认证任何期刊分区。

## 决策交接

STATUS: REVIEWED_AND_DISCUSSION_COMPLETED

CURRENT_THREE_VALIDATED_INNOVATIONS: NO

PRESERVE_I1_PERFORMANCE_SIGNAL: YES

DSR_POSITIONING: DATASET_SPECIFIC_AUXILIARY_FUSION

PROPOSED_CONTRIBUTION_STRUCTURE: REPRESENTATION / CONTROLLED_SEMANTIC_BINDING / EXACT_IMPLICIT_COMPUTATION

NEW_METHOD_NOVELTY_CONFIRMED: NO

SYNTHETIC_FORWARD_PRECHECK: PASS_1000_CASES_ONLY

NEW_TRAINING: NO

HISTORICAL_TEST_ARRAYS_ACCESSED: NO

MANUSCRIPT_OR_FROZEN_METHODS_MODIFIED: NO

NEXT_EXPECTED_STEP: REVIEW_BOUNDED_TECHNICAL_PLAN
