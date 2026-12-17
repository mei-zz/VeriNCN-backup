from pathlib import Path
import csv, json, statistics
from collections import defaultdict

OUT=Path(__file__).resolve().parents[1]
BASE=Path('E:/Z/后续实验结果_20261018')
OLD=Path('E:/Z/论文与实验完整总结_20261017')
T=OLD/'09_论文机制修订V4_1/tables'
MET=['mrr','ce','hits10','hits20','auc','ap']
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def link(p,label=None):return '[{}](<{}>)'.format(label or p.name,p.as_posix())
parts=[]
def add(s):parts.append(s.strip()+'\n')
def table(headers,rows):
    add('| '+' | '.join(headers)+' |\n| '+' | '.join(['---']*len(headers))+' |\n'+'\n'.join('| '+' | '.join(str(x).replace('|','/') for x in row)+' |' for row in rows))
def num(x):
    try:return '{:.6f}'.format(float(x))
    except:return str(x)
def aggregate(rows,keys):
    g=defaultdict(list)
    for r in rows:g[tuple(r.get(k,'') for k in keys)].append(r)
    out=[]
    for key,rr in sorted(g.items()):
        row=list(key)+[str(len(rr))]
        for m in MET:
            v=[float(r[m]) for r in rr if r.get(m) not in ('',None)]
            row.append(('{:.6f} ± {:.6f}'.format(statistics.mean(v),statistics.stdev(v)) if len(v)>1 else num(v[0])) if v else '未记录')
        out.append(row)
    table(keys+['n']+['MRR','CE','Hits@10','Hits@20','AUC','AP'],out)

add('''# 全部论文可用实验与数据分析总结

更新日期：2026-10-19。工作区：DCDLP-main。

## 0. 本文用途与当前结论

本文汇总截至本日期已经保存的论文实验数据：内部主实验、外部比较、机制消融、训练预算、迁移、结构诊断及效率。正文用于判断证据，数值附录保留六项指标，文末链接全部历史报告及原始 CSV 索引。你可以据此决定下一笔实验投入。本轮没有启动训练、没有重新评分 test、没有生成图或改写论文。

**当前最稳妥的贡献组织：L3 是独立增量证据最强的模块；L2 已有语义条件融合架构及具体性能收益，可以保留；L1 有明确实现和新宿主下的条件性收益，可保留为结构编码设计，但不能写成已经证实不可替代的超图信息源。** 不要求三者在所有指标、数据集都占优；需要把各自收益的范围说清楚。

最新主模型是 `CONTRAST_JOINT`，下面称 **Proposed20**。它与旧稿中的 `D_CONTEXT` 完整模型不同。旧完整模型称 **OriginalFull20**。不能用旧的 L1/L2 消融冒充新版完整模型的消融，也不能把两版结果悄悄替换。

最新主模型 20 epoch test MRR：**Cora 0.815921，PubMed 0.944374，CiteSeer 0.913367**，均为种子 0–9 的均值。相对旧完整模型均值分别增加 **0.000768 / 0.003000 / 0.001327**，其中 PubMed 最稳定（10/10 种子）。这证明新版系统有可报告的增益，不直接证明全部路由机制解释。

### 已有数据与不能混用的部分

- test、validation、历史 discovery/confirmation 分开；同名模型在不同预算和宿主下分别列出。
- 当前统一 test 汇总有 **417 条逐种子/确定性结果、54 行方法×数据集×预算汇总**；它不是所有历史实验的总数，也不是训练次数。
- 417 = 历史 20 epoch 内部 270 + BUDDY 60 + LPFormer 30 + CN/AA/RA 9 + 最新主模型/ELPH 48。
- 原始 5 epoch 正式实验、120 次机制消融、NCN 迁移和后续 validation 数据另附，不能因不在 417 中误认为没做。
- 最新 48 个 test 评分已完成：主模型 30 个、ELPH 18 个；本总结不添加新 test。
- 历史早期探索的全部逐项指标通过原始报告/CSV 索引访问；不把不兼容协议的旧绝对分数拼成一个排名。

## 1. 三个模块究竟是什么

### L1：R-HSPE，候选相关的超边对编码

由训练图构造星形超边，对候选端点相关超边对生成 rank token，采用 6→8 编码、mean/max 聚合、token 数与支持量上下文，再输出结构残差。声明 75 个可训练参数，其中 51 个在当前特征结构下有效，3 个输入维度恒零。辅助候选特征使用删除目标边后的图。

**可保留的说法：** 一个轻量、候选相关的结构编码组件；在新版宿主 20 epoch 下，相对同容量 count 替换在 CiteSeer 有较明显均值收益。

**不要扩张成：** 访问到了原图无法表达的原生超图信息；全 token 在所有数据集均优于计数；75 个参数全部有效。该超图由原图生成，V34A 的加权投影重建证据限制了“额外信息源”的表述。

### L2：语义条件的多源结构残差融合

旧版 DSR 使用 R/G/P 三源残差和小型 router。当前保留版本把端点语义上下文与结构上下文共同送入门控，联合训练三源残差。R 是 R-HSPE，G 是邻域/图拓扑统计，P 是路径分支分散 PBD。

当前 router：语义 11→16→16，结构 12→16→16，拼接后 32→16→3 softmax；router 1,523 参数，三残差 225，额外 L3 33，总新增 **1,781 参数**。旧完整模型新增 341 参数，二者的容量差异要保留在论文中。

**可保留的说法：** 语义上下文引导多源结构残差融合的具体架构，在 PubMed 的 validation/test 增益较稳定，在其他数据集表现取决于预算与对照。

**不要扩张成：** 所有收益都来自真实候选语义对应；已经排除了全部容量、求和、打乱效应；提出了首个混合专家或首个路径分散统计。SUM/SHUFFLE 在部分设置相当或更好。

### L3：背景校正的邻域语义对比

令归一化节点属性为 x，删除目标边后的归一化邻居聚合为 m。使用 c=x_u·x_v，q=(x_u·m_v+x_v·m_u)/2，b=(x_u·m_u+x_v·m_v)/2，r=q−b=−(x_u−x_v)·(m_u−m_v)/2。将训练总体归一化后的 [c,r] 输入 2→8→1 残差头（33 参数）。q 包含两个交叉项，不应写成单向项。

**这是当前独立增量最有说服力的一点。** 旧正式 test 的匹配语义控制、20 epoch、多种子和 NCN 迁移提供了相互补充的证据。新版融合还将 r 用于 router；删除 L3 加性头并不等于删除模型里全部语义对比信息。

## 2. 共同协议与指标口径

主排名指标为 MRR；同时保留 CE（越低越好）、Hits@10、Hits@20、AUC、AP（其余越高越好）。全文数值使用 0–1 单位；0.01 MRR 等于 1 个百分点。± 为种子间样本标准差，不是标准误或跨图置信区间。

冻结正式评估每正例配 **20 个负例**，不是 1,000 个；因此 Hits@20 接近饱和，不宜单独作为主要创新证据。固定训练/验证/测试划分，验证比例 0.05、测试比例 0.10；配对以相同数据集、相同种子为单位。
''')
add((T/'Table1.md').read_text(encoding='utf-8-sig'))
add('''当前多种子是同一图/同一划分上的优化重复，不能叫跨图独立样本。20 epoch 采用固定候选总体扩展，不等同于原生逐 epoch 完全重采样。最终 test 为既有正式 test 的再次使用，不是新盲测；不应把旧 test 看过之后形成的方法包装成完全盲选。

ELPH 只有种子 0–2：与主模型比较时必须使用主模型相同三个种子，不能拿主模型十种子均值相减声称配对收益。外部模型的预算、PPR、目标遮蔽/实现差异要逐项说明，不能把“分数高”写成严格 equal-compute 胜利。

## 3. 最新主模型与外部比较

### 3.1 主模型六项 test 指标（n=10）
''')
master=read(OUT/'01_test/ALL_COMPARABLE_TEST_PER_SEED.csv')
aggregate([r for r in master if r['method']=='Proposed20'],['dataset','method','epoch'])
add('### 3.2 所有已完成外部 test 比较：MRR 总览')
summary=read(OUT/'01_test/ALL_COMPARABLE_TEST_MEAN_SD.csv')
external=['NCNC20','BUDDY20','BUDDY100','ELPH20','ELPH100','LPFormer100','CN','AA','RA','Proposed20']
table(['方法','预算','Cora','PubMed','CiteSeer'],[[method,'确定性' if method in ['CN','AA','RA'] else ('100 epoch' if '100' in method else '20 epoch')]+[next(('{:.6f} ± {:.6f} (n={})'.format(float(r['mrr_mean']),float(r['mrr_sd']),r['n']) if int(r['n'])>1 else num(r['mrr_mean'])) for r in summary if r['dataset']==ds and r['method']==method) for ds in ['cora','pubmed','citeseer']] for method in external])
add('### 3.3 最新主模型与对照的配对 MRR 差值及获胜种子')
paired=read(OUT/'01_test/PAIRED_MAIN_MINUS_CONTROLS_ALL_SIX_METRICS.csv')
table(['数据集','对照','共同种子数','Proposed−对照','胜/平/负'],[[r['dataset'],r['control'],r['n'],'{:+.6f}'.format(float(r['mean_raw_delta'])),'{}/{}/{}'.format(r['wins'],r['ties'],r['losses'])] for r in paired if r['metric']=='mrr'])
add('''**解读：** PubMed、CiteSeer 对 BUDDY/ELPH 有明确均值优势；Cora 并非所有现代基线都超过，BUDDY20 尤其强。ELPH20 在 Cora 的配对结果优于当前主模型；不能只保留 ELPH100。BUDDY100 三个数据集均弱于其 20 epoch，两个固定检查点都应报告。

LPFormer 是已运行的 100 epoch 参考，存在训练预算及 PPR/masking 差异；它支持实际系统比较，不构成统一计算预算优势证明。CN/AA/RA 是确定性启发式，n=1，不计算种子 SD；其 CE 来自 raw score，不是校准概率。

### 3.4 SEAL validation 与外部基线完成状态

SEAL 已有 20 epoch、每数据集 10 种子的 validation：MRR Cora **0.718989±0.006824**，PubMed **0.886676±0.002932**，CiteSeer **0.658587±0.007895**。六指标见附录源报告。该实现是特定 pilot recipe，2-hop DRNL、max_nodes_per_hop=100；没有 test，不能把它放进 test 排名表，也不能据此宣称超过官方充分调优 SEAL。

已完成现代外部比较：BUDDY、ELPH、LPFormer；SEAL 目前仅 validation。NCNC 是主要宿主基线，NCN 是宿主迁移。Link-MoE 风格诊断只是一类门控对照，不是完整官方 Link-MoE 外部复现。不存在的外部结果不要由文献数字填成“同协议复现”。

## 4. 内部主实验：旧 5 epoch、旧 20 epoch 与新 20 epoch

5 epoch 正式结果说明最初方法分解，20 epoch 结果说明预算稳定性及后续系统表现；两者分别报告。原始 5 epoch 模型与 20 epoch 延长训练的 epoch-5 检查点也不必完全相同，不能互相替代。
''')
formal=read(T/'source_ALL_METRIC_SUMMARIES.csv')
rows=[r for r in formal if r['host']=='NCNC' and r['split']=='test']
table(['原始5 epoch arm','数据集','n','MRR均值','SD'],[[r['arm'],r['dataset'],r['n'],num(r['mrr_mean']),num(r['mrr_sd'])] for r in sorted(rows,key=lambda x:(x['arm'],x['dataset']))])
add('''命名：B0=NCNC，B1=NCNC+R，B2=固定 R/G/P 融合，B3=旧 DSR；D_CONTEXT=旧 DSR+L3；D_COS=同宿主 cosine 语义控制；N_CONTEXT=非三源 DSR 的邻域语义版本。其他 P_/R_/D_ 控制的精确定义保留在原协议，不能仅按缩写臆测。

原始主链在 PubMed 为 **0.829356 → 0.859280 → 0.864744 → 0.869229**（NCNC→+R→固定融合→旧DSR）。CiteSeer 中 +R 反而下降，应同时报告；不能只叙述 PubMed。

旧完整模型加入 L3 后，相对旧 DSR，5 epoch test MRR 提升 **0.046160 / 0.032202 / 0.052503**，均 10/10；相对 D_COS 提升 **0.010823 / 0.010959 / 0.018167**。这一结果比“完整系统超过外部方法”更直接支持 L3。

### 4.1 20 epoch 内部 test MRR
''')
internal=[r for r in summary if r['method'] not in ['LPFormer100','BUDDY20','BUDDY100','ELPH20','ELPH100','CN','AA','RA']]
table(['版本','数据集','n','MRR','SD'],[[r['method'],r['dataset'],r['n'],num(r['mrr_mean']),num(r['mrr_sd'])] for r in internal])
add('''旧完整模型对旧 D_COS，20 epoch test 提升 **0.013252 / 0.006743 / 0.010162**，三个数据集均 10/10；既有检验中的 Holm 为 0.0410。对旧 DSR 提升 **0.017844 / 0.009097 / 0.026791**（Cora 9/10，另两者10/10）。相对旧 COUNT_CONTEXT 为 **−0.000229 / +0.000329 / +0.001185**，均不显著。这同时支持 L3，并限制旧 L1 全 token 必要性主张。

旧完整模型 20 相对原始5 test 提升 **0.079899 / 0.039944 / 0.026603**，均10/10。但预算扩展本身不是新的算法贡献。

`LegacyCount20` 是旧宿主的 COUNT_CONTEXT；新版 `COUNT_NEW_FUSION` 是另一个实验，不应合并。

## 5. L2：新语义条件融合的验证、对照与边界

### 5.1 联合训练五个版本（validation，n=10）

120 个新增 20 epoch 完整训练 = 四个新 gate×三图×十种子；OriginalFull20 为复用参照，另存5/20检查点。RICH/SUM/SHUFFLE 是有用的机制对照，不是可以删除的不利数据。
''')
l2=read(OUT/'02_validation/L2_ROUTING_ALL_PER_SEED_VALIDATION.csv')
aggregate([r for r in l2 if r['epoch']=='20'],['dataset','arm','epoch'])
add('''新 CONTRAST_JOINT 相对旧完整模型 validation MRR：Cora **+0.008494（9/10）**，PubMed **+0.003042（8/10）**，CiteSeer **−0.003214（2/10）**。相对 rich gate 为 **+0.001190 / +0.000401 / +0.001871**，但相对 SUM/SHUFFLE 并非全面正向。

PubMed 5 epoch 相对旧完整模型 **+0.006793（10/10）**，相对 rich **+0.001862（8/10）**，相对 sum **+0.001982（9/10）**，相对 shuffle **+0.001257（9/10）**。说明语义条件在部分预算下更突出；不能用它替代预定20epoch最终 test。

**可写论文的落点：** 面向候选的语义与结构上下文共同控制多源残差，在有限附加参数下获得条件性系统收益。**尚未排除的解释：** 更大 gate、一般非线性融合、部分语义摘要效应；打乱不总破坏收益，因此真实候选语义对应不是已确立唯一机制。

### 5.2 新宿主的源消融（validation，种子0–2）

36 个新训练：NO_R、NO_G、NO_P、NO_ADDITIVE_L3；full复用。下表是 FULL−消融的 MRR，正值表示该模块在这个设置下有帮助。
''')
table(['移除内容','Cora 差值/胜种子','PubMed 差值/胜种子','CiteSeer 差值/胜种子'],[
['R分支','+0.004912 / 3/3','−0.001463 / 0/3','+0.006315 / 2/3'],
['G分支','+0.007453 / 3/3','+0.001646 / 3/3','+0.004938 / 2/3'],
['P分支','+0.002872 / 3/3','−0.000037 / 2/3','+0.000815 / 2/3'],
['L3加性头','+0.022643 / 3/3','+0.001078 / 2/3','+0.010457 / 2/3']])
add('''G 是当前三个数据集最一致有益的结构分支；R 在 Cora/CiteSeer 有益、PubMed 可被移除；P 增量小且不普遍。L3 加性头在保留 r 门控的情况下仍有增量。

这些是删除式消融，不全是同容量控制：full额外1781参数；NO_R/G/P为1689，NO_ADDITIVE为1748。因此能够说明组件作用，但不能单独排除容量差异。完整六指标和5epoch结果在附录。

## 6. L1：当前可以支持到哪里

### 6.1 新宿主 count 替换（validation，种子0–2）

9 个新训练；full与NO_R复用；COUNT_NEW_FUSION 用 75 参数网络处理 token 数/支持量摘要，以匹配 R 的声明参数。
''')
table(['数据集','Full20 MRR','Count20','NoR20','Full−Count','获胜种子'],[
['Cora','.833398','.832276','.828486','+.001121','2/3'],['PubMed','.947292','.946560','.948755','+.000732','1/3'],['CiteSeer','.912570','.903599','.906255','+.008971','2/3']])
add('''5 epoch 下 Full−Count 为 **−0.000436 / −0.004761 / −0.006820**，三个均值反而 count 更好。20 epoch 的 token 编码收益以 CiteSeer 最有说服力，Cora小正向，PubMed小且由少数种子贡献。不能写跨预算普遍优于 count。

**当前可以保留 L1**，定位为“与融合共同训练的候选相关结构表征，具有数据集与训练预算依赖的细粒度收益”；不必因为 count 接近就删掉方法，但也不必声称全 token 是主性能来源。

### 6.2 旧 120 次机制消融

旧实验共120个训练（四种机制替换×三图×十种子，完整参照复用）。在旧5epoch validation中，count、fixed/global/shuffle可相当或更好，尤其count在三图均值均超过完整模型。这限制旧版 rank 编码和 router 的必要性，不否定新版20epoch具体正向结果。
''')
add((T/'Table8_Mechanism_Validation.md').read_text(encoding='utf-8-sig'))
add('''更早 R0–R8 组件验证：完整 R 与若干 token/顺序/摘要变体接近；部分移除降低 Cora/PubMed，同时 CiteSeer并不一致。精确定义须结合早期协议；表格完整保留于附录，不能仅从 R1/R2 缩写猜机制。

## 7. L3：最完整的独立增量证据

已有：普通 cosine、交叉项、校正后 contrast、count+cosine、仅语义分支、与不同结构宿主组合，以及5/20预算test、NCN宿主迁移。六指标逐项见附录正式结果。

**为什么它比一个外部排名更有说服力：** 同一宿主/相近容量下，背景校正语义对比相对简单 cosine 有跨三图、跨预算的正向差；不是仅仅“多加一支网络”。

**还要保留的边界：** 多轮探索后确定，旧test被重复使用；不是全新盲测发现；新版NO_ADDITIVE仍保留router中的r，不能叫彻底删除L3。旧版消融能够支持旧定义，不能声称新版每个机制已经完整排除。

## 8. 交互、迁移与鲁棒性：已经做了哪些

### 8.1 旧完整系统的联合简化（validation，20epoch，n=10）

A=R+router，B=count+router，C=R+fixed，D=count+fixed；四者都保留语义对比。仅D新增30训练，A/B/C复用。A−D 在 Cora/PubMed/CiteSeer 为 **+0.002108/+0.002584/+0.007708**，胜种子 **6/10、9/10、9/10**。A−B−C+D交互项分别 **0.005932/0.000177/0.001108**，既有置信区间均跨0。

说明完整搭配有时优于双重简化，但不证明每个复杂子机制独立必要，更不证明已经统计确立协同交互。

### 8.2 NCN 宿主迁移（validation，5epoch，n=10）
''')
nc=[r for r in formal if r['host']=='NCN' and r['split']=='validation']
table(['数据集','arm','n','MRR','SD'],[[r['dataset'],r['arm'],r['n'],num(r['mrr_mean']),num(r['mrr_sd'])] for r in nc])
add('''NCN 上 L3 完整模型相对DSR MRR为 **+0.050147 / +0.018873 / +0.041418**。这是validation宿主迁移，不是新版CONTRAST_JOINT的20epoch test迁移。R单独加入在CiteSeer仍可能负向。

### 8.3 划分、候选总体与其他域

- 历史DSR fresh-split audit与train-derived内部验证有原始记录，但属于旧方法，不能标成新版完整模型的多划分复验。你已明确不要求默认新增独立划分，本总结不增加这一任务。
- Actor历史验证：困难候选下 COUNT_COS MRR 0.222967，对NCNC 0.167064、COS 0.201491、COUNT 0.212371；uniform候选下COUNT_COS 0.518971，对COUNT 0.522016反而下降。不能概括为跨域始终更好；不宜把一个种子贡献集中的提升写成稳定机制。
- 原生Enron等历史可行性/信号诊断属于数据结构边界，不是当前完整模型跨域泛化正式成绩。
- 现有validation碰撞检查：Cora0、PubMed2、CiteSeer1个与其他held-out positive碰撞的候选，已有敏感性报告；主候选与主结果保持不改。不能据此宣称训练未观测边全部为真实负例。
- per-query分层和覆盖分析已完成一部分，属于已有模型诊断，不能把事后筛出的子群解释成预先指定的独立确认。

## 9. 效率、参数与存储

### 9.1 参数量（声明可训练参数）
''')
param=read(OUT/'03_protocol/MODEL_PARAMETER_COUNTS.csv')
table(['数据集','模型','参数量'],[[r['dataset'],r['method'],r['declared_trainable_parameters']] for r in param])
add('''参数少不等于延迟低；结构预处理、邻居/子图枚举、缓存加载是实际开销的一部分。新模型相对NCNC增加1781参数，旧完整增加341；不能称新旧模型容量完全匹配。

### 9.2 已有隔离推理时间（旧模型，缓存后validation，全体候选）
''')
tim=read(T/'source_ISOLATED_VALIDATION_INFERENCE.csv')
table(['数据集','旧模型arm','中位秒','重复次数'],[[r['dataset'],r['arm'],num(r['median_seconds']),r['trials']] for r in tim])
add('''旧完整模型较NCNC缓存后推理增加约36.5%/41.4%/42.1%；相对旧DSR加L3约增加3.2%/2.3%/5.1%。只适用于这套旧模型计时，不移植为新版语义gate的延迟。

旧联合简化A/B/C/D已有隔离计时：D相比A缓存后约快10–11%，但历史unused token缓存仍被加载，不能声称实现了端到端token预处理节省。

训练时间、CPU RSS、GPU峰值逐run保存在旧source_TRAINING_EFFICIENCY.csv。新主模型与ELPH训练日志也有运行时间，但受并发/缓存影响；尚不能形成公平的新版主模型/BUDDY/ELPH全流程吞吐排名。

新版rich缓存记录：Cora约19.468秒、PubMed64.071秒、CiteSeer46.328秒；三预处理worker并发，属于当时实际用时，不是隔离算法时间。压缩衍生缓存总计155,722,156bytes（约148.5MiB）。现有ELPH单batch探针不是完整推理或训练效率。

**已经足够报告参数与旧版受控计时；新版多方法统一端到端效率目前不完整。** 这是一项数据覆盖说明，不在本轮自动补实验。

## 10. 历史探索与负向证据：可放补充材料，不冒充主结果

| 家族/阶段 | 已有信息与当前用途 |
| --- | --- |
| LCHR、V2–V5 | 超图构造与图/超图互补性早期探索，保留原始结果 |
| V6–V10.1 | QTHS、困难负例、CPTS优化；不是重新命名普通排名损失的新创新 |
| V12–V16 HMC/NHMC | 原生/图派生信号、标量与神经编码诊断，不能跳过等价性结论 |
| V17–V17.5 | R-HSPE定义及冻结来源；旧协议绝对分数不能和统一正式协议直接比较 |
| V18–V29 | CHRI/FCI/RCP/ERDR/MERI/GSIR/CRM/HDP等探索，有阴性及未决控制；完整报告保留 |
| V30A/B/C | 路径/分支分散/碰撞；PBD形成现用P源，BCR与PBD关系限制独立创新解释 |
| V31 | 分支对互锁/C4预检，结构稀疏性与degree-preserving控制资料 |
| V32 | DSR架构来源；不可只沿用早期积极机制叙述 |
| V34A | 加权投影可恢复token、全token必要性未获普遍支持；新宿主条件增益另列 |
| V35A SCLR | 168条实验记录的旧审查对象；性能探索性、结构机制未决、第三创新未确立；不能与目前L3邻域语义对比混称 |
| Link-MoE风格冻结专家诊断 | rich balanced gate可超过旧DSR；不是官方完整外部复现，也不是新版joint模型 |
| support-aware+null路由 | 45个小gate训练；对rich在三图都负向，停止该变体；真support优于shuffle不足以挽救 |
| 冻结专家语义gate | 180小gate训练，对旧完整MRR +.017562/+.002060/−.006713；打乱控制未普遍通过，促成后来的联合训练 |
| 新joint gate | 120完整训练，正向与sum/shuffle边界同时保留，当前主模型来源 |

历史索引可定位每轮确切指标。本总结没有把早期不同split、不同候选、不同宿主的小规模正向信号追加成可直接平均的“总体增益”。也不因为一个机制控制失败删除真实正向信号。

## 11. 现有证据是否足够支撑三个方法设计

| 贡献 | 已有强证据 | 不利/缺口 | 目前合适的论文表述 |
| --- | --- | --- | --- |
| L1 R-HSPE | 明确轻量编码；旧NCNC+R在Cora/PubMed提升；新版20epoch对count在CiteSeer较明显 | 旧count可复现大部分收益；新版5epoch count更好；新对照n=3；图派生信息可重构 | 保留候选结构编码及条件性细粒度收益；避免普遍不可替代/原生高阶新信息 |
| L2语义条件融合 | 新旧系统对照；PubMed test+0.003000且10/10；源消融和budget验证 | gate容量增加；SUM/SHUFFLE可匹配；CiteSeer validation负向；新版消融仅validation n=3 | 保留架构贡献和范围明确的性能改进；不把真实语义对应写成唯一原因 |
| L3邻域语义对比 | 普通cosine匹配对照、5/20test、NCN迁移、多种子一致 | 多轮开发与test复用；新gate也含r；不是全新盲测 | 最有说服力的独立预测增量；说明背景校正形式和受控增益 |

**客观进度：** 已超过“只有一个好看的主结果”的阶段：内部对照、多个现代外部模型、120机制消融、新L2多种子、源消融和新L1count均已具备。当前困难是证据版本多、L1/L2机制不均匀，以及现代基线/效率/迁移覆盖不完全一致；不是完全没有可以写的贡献。

现有三个模块都可以保留为论文方法组成，但若标题/摘要把它们都写成同强度、普遍必要、首次提出的三个独立机制，证据还不支持。系统完整性、具体方法区别与实际收益可以形成三项贡献，不必强行把每个模块都包装成独立理论发现。

## 12. 剩余可选实验与材料缺口（由你决定，不自动执行）

| 项目 | 已有 | 尚缺/选它能解决什么 |
| --- | --- | --- |
| 当前主模型test | 三图十种子六指标已齐 | 不应因均值不够高自动追加test搜索 |
| 外部现代模型 | BUDDY/ELPH/LPFormer已做，SEAL仅validation | 是否补SEAL正式统一评估、其他强基线，取决于最终比较范围；ELPH可增到10种子但非硬要求 |
| L1机制 | 历史组件、count、重建审计、新宿主count n3 | 若想更强调L1，可扩大现有count对照种子；不是必须开新split或新算法 |
| L2机制 | 容量/重复/打乱/全局、rich/sum、joint、source ablation | 若强调新版条件路由的独立机制，需新版同容量控制；否则缩窄为架构增益可直接保留 |
| L3机制 | 当前最完整 | 可优先整理已有证据，无需默认继续救援新候选 |
| 迁移 | 旧NCN5 validation | 新主模型20epoch迁移或更大数据集尚无匹配主证据 |
| 鲁棒性 | 5/20、多种子、部分旧内部划分/候选敏感性 | 新模型统一噪声/稀疏度/负候选数量敏感性尚不齐；均非本轮新增任务 |
| 效率 | 参数、旧隔离计时、训练记录、缓存记录 | 新主模型与现代外部模型同设备全流程时间/峰值显存/预处理分开报告 |
| 路由解释 | 历史权重与分层诊断 | 新gate权重、源贡献、与语义/结构覆盖关系可先用现有score/cache分析；不能凭可视化宣称因果 |
| 图表和论文 | V4.x工作稿与旧图已有 | 新版全套图表待你确认实验完成后统一制作；本轮不画图、不自动写稿 |

这里的“缺”是尚未有同一版本/协议的完整覆盖，不表示必须全部补完才能写论文。优先级取决于你最终要强调“性能型融合系统”还是“特定机制必要性”。

## 13. 数据目录与版本导航
''')
for p in [OUT/'01_test/ALL_COMPARABLE_TEST_PER_SEED.csv',OUT/'01_test/ALL_COMPARABLE_TEST_MEAN_SD.csv',OUT/'01_test/PAIRED_MAIN_MINUS_CONTROLS_ALL_SIX_METRICS.csv',OUT/'04_raw_final_test',OUT/'03_protocol/CHECKPOINT_MANIFEST.json',T/'source_ALL_PER_SEED_METRICS.csv',T/'source_ALL_METRIC_SUMMARIES.csv',T/'mechanism_source_ALL_PER_SEED_METRICS.csv',T/'source_TRAINING_EFFICIENCY.csv',OLD/'07_索引与资料范围/历轮研究项目报告索引.csv',OLD/'07_索引与资料范围/全部历史CSV数据索引.csv',OLD/'07_索引与资料范围/历史评分与日志文件索引.csv']:
    add('- '+link(p))
add('''这些链接不含认证配置。原始归档中可能有环境配置，整理实验时不应随手公开整个归档或把认证文件发到论文仓库。

### 13.1 后续22个目录的内容定位
''')
desc={1:'210个20epoch validation，保留5/20评分',2:'60个容量匹配路由对照',3:'270个旧20epoch test',4:'9个CN/AA/RA',5:'per-query与旧B2/B3诊断',6:'V4.2工作稿，不是最新模型定稿',7:'运行、失败重试和审计记录',8:'早期审稿驱动整理/V4.3',9:'BUDDY训练、validation、60test',10:'BUDDY加入旧稿V4.4',11:'联合简化、隔离计时及V4.5',12:'SEAL20 validation pilot',13:'I1归因分析，无新训练',14:'Link-MoE风格冻结专家门控',15:'support/null门控45小训练',16:'语义门控180小训练',17:'joint初筛，后合并到18',18:'joint总120训练及10种子统计',19:'36个源/加性头消融训练',20:'9个新宿主count训练',21:'9个ELPH100训练、20/100validation',22:'最新固定48个test评分'}
table(['目录','内容'],[[link(p),desc.get(int(p.name[:2]),'历史资料')] for p in sorted(BASE.iterdir()) if p.is_dir() and p.name[:2].isdigit()])
add('''## 14. 数值附录：现有论文证据的完整六指标

下列附录把当前可比主表、旧正式对照及关键validation消融直接写入本文，避免只看MRR。原始逐种子数据与全部历史探索见上面索引。每个表按自己的split/host/budget解读；没有按最大值选种子。

### A. 当前417条test记录的54组完整汇总
''')
aggregate(master,['dataset','method','epoch'])
add('### B. 原始正式实验所有宿主/arm/split六指标（包括5epoch与LPFormer100）')
table(['数据集','宿主','arm','split','epoch','n']+MET,[[r['dataset'],r['host'],r['arm'],r['split'],r['epochs'],r['n']]+['{} ± {}'.format(num(r[m+'_mean']),num(r[m+'_sd'])) for m in MET] for r in formal])
add('### C. 旧120次机制消融完整六指标（validation，5epoch）')
mech=read(T/'mechanism_source_ALL_METRIC_SUMMARIES.csv');g=defaultdict(dict)
for r in mech:g[(r['dataset'],r['arm'],r['n'])][r['metric']]='{} ± {}'.format(num(r['mean']),num(r['std']))
table(['数据集','arm','n']+MET,[list(k)+[v.get(m,'未记录') for m in MET] for k,v in sorted(g.items())])
add('### D. 新L2联合训练全部5/20epoch（validation）')
aggregate(l2,['dataset','arm','epoch'])
add('### E. 新宿主源消融全部六指标（validation）')
aggregate(read(OUT/'02_validation/L2_SOURCE_ABLATIONS_ALL_PER_SEED_VALIDATION.csv'),['dataset','arm','epoch'])
add('### F. 新宿主L1/count/noR全部六指标（validation）')
aggregate(read(OUT/'02_validation/L1_COUNT_ALL_PER_SEED_VALIDATION.csv'),['dataset','arm','epoch'])
add('### G. ELPH固定5/20/100 validation（各n=3）')
aggregate(read(OUT/'02_validation/ELPH_ALL_PER_SEED_VALIDATION.csv'),['dataset','epoch'])
add('### H. 旧BUDGET20与CAP20的全部validation六指标')
budget=read(BASE/'01_BUDGET20_20epoch_validation/reports/ALL_PER_SEED_METRICS.csv')
expanded=[]
for r in budget:
    for ep in [5,20]:
        rr={'dataset':r['dataset'],'arm':r['arm'],'epoch':str(ep)}
        for m in MET:rr[m]=r[m+str(ep) if m in ['mrr','ce','auc','ap'] else m+'_'+str(ep)]
        expanded.append(rr)
aggregate(expanded,['dataset','arm','epoch'])
cap=read(BASE/'02_CAP20_capacity_routing/reports/ALL_PER_SEED_METRICS.csv')
for r in cap:
    r['epoch']='20'
    for m in MET:r[m]=r[m+'20' if m in ['mrr','ce','auc','ap'] else m+'_20']
aggregate(cap,['dataset','arm','epoch'])
add('### I. SEAL20 validation完整六指标（非test）')
aggregate(read(BASE/'12_SEAL_PILOT_20261018/reports/SEAL_VALIDATION_PER_SEED.csv'),['dataset'])
add('### J. L3原始test关键成分对照（括号为获胜种子）')
add((T/'Table4.md').read_text(encoding='utf-8-sig'))
add('### K. 旧版训练/显存/隔离推理汇总（不代替新版效率）')
add((T/'Table7.md').read_text(encoding='utf-8-sig'))
add('### L. 更早R0–R8历史组件验证（不与新宿主混合）')
add((T/'TableS2_Historical_R.md').read_text(encoding='utf-8-sig'))
add('### M. 后续实验最终报告索引（保留原表、配对及诊断）')
reports=sorted(p for p in BASE.rglob('*') if p.is_file() and p.name in ['FINAL_REPORT.md','I1_ATTRIBUTION_REPORT.md','PROTOCOL.md'] and 'paper_v' not in str(p) and 'audit' not in str(p))
for p in reports:add('- '+link(p,str(p.relative_to(BASE))))
add('''## 15. 本次总结完成记录

- 仅根据已有本地结果生成本文，没有新训练、test评分、图表制作或论文改写。
- 原始历史目录未修改；本文与生成脚本保存到当前数据包。
- 当前主表417行、54个汇总组；最新48评分、旧5epoch正式及120机制消融分别保留，不冒充训练总数。
- 数值附录从原CSV计算均值/样本标准差，正文显示6位小数；细微末位差异以逐种子原值为准。
- 本文是证据汇总和分析，不宣称所有历史原始日志逐行重新复审，也不宣称未列入当前主表的探索从未进行。
- 下一步由你选择；本轮到此停止。
''')
dest=OUT/'全部论文可用实验与数据分析总结_20261019.md'
dest.write_text('\n'.join(parts),encoding='utf-8-sig')
print(json.dumps({'output':str(dest),'bytes':dest.stat().st_size,'test_rows':len(master),'test_summary_rows':len(summary),'formal_summary_rows':len(formal),'report_links':len(reports)},ensure_ascii=False))
