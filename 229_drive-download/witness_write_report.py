import csv,json,statistics
from pathlib import Path
A=Path('E:/Z/后续实验结果_20261018/30_L3_WITNESS_CONTRAST_20261020');O=A/'analysis'
def read(name):
 with (O/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
S=read('FIXED100_MEAN_SD.csv');P=read('FIXED100_PAIRED.csv');F=read('FIXED100_PER_SEED.csv');B=read('BEST_VALIDATION_MEAN_SD.csv');BP=read('BEST_VALIDATION_PAIRED.csv');C=read('NEW_METHOD_LEARNING_CURVES.csv');SP=read('FIXED20_PAIRED.csv');GP=read('DEGREE_GROUP_FIXED100_PAIRED.csv');E=read('EFFICIENCY.csv');Q=read('SCORE_CLASS_DECOMPOSITION.csv');feat=read('WITNESS_FEATURE_POPULATIONS.csv');DS=['cora','citeseer'];N=dict(cora='Cora',citeseer='CiteSeer')
def sr(rows,ds,arm):return next(r for r in rows if r['dataset']==ds and r['arm']==arm)
def pr(rows,ds,arm,m):return next(r for r in rows if r['dataset']==ds and r['control']==arm and r['metric']==m)
def fmt(x):return '%.6f'%float(x)
L=['# L3语义见证对比：完整结果与研究判定','',
'日期：2026-10-20。任务L3_WITNESS_CONTRAST_20261020。24条20轮快筛全部完成，两数据集均按冻结规则续至100轮，24条续训全部完成。它们是**24条训练轨迹的两个阶段，非48次独立重复**。所有结果为既有validation；没有访问test、新划分、追加训练、绘图或修改论文。旧SOC任务继续保持USER_STOPPED。','',
'## 1. 结论','',
'**得到可保留的局部增量，但没有获得跨两个数据集、对所有强控制都明确领先的MRR升级。** Cora固定100轮WITNESS对原完整系统NO_SOC、线性同形控制、坐标打乱的MRR分别+0.005047/+0.002853/+0.004594，均3/3；CiteSeer对同容量头MRR+0.001054，3/3，并降低相同host多项控制的CE。',
'限制也明确：Cora MRR低于同容量头，CiteSeer MRR低于普通FOUR_LME与线性控制的均值；两个数据集的平均MRR均未超过旧SOC。按统一best-validation规则，Cora对NO_SOC近乎相当，CiteSeer低于NO_SOC。因此可保留为有范围的L3补充，尚不宜直接替换所有数据集的原始L3或宣称唯一分布机制成立。',
'完整系统对NCNC/BUDDY的外部收益继续保留；这些差值同时包含L1/L2/原L3，不能全部归因于新33参数分支。新颖性仍未确认。','',
'## 2. 固定100轮主MRR','',
'NO_SOC表示保留原始L3的完整融合系统，仅没有新增SOC/WITNESS分支，不是删除整个L3。表中为三种子均值±样本标准差。','',
'| 方法 | Cora MRR | CiteSeer MRR |','|---|---:|---:|']
arms=['NO_SOC','CAPACITY','WITNESS','LINEAR_PAIR','FOUR_LME','SHUFFLED_AXES','SOC','FOUR_MOMENT_MLP','VARIANCE_MAG','NCNC','BUDDY']
for arm in arms:
 vals=[sr(S,ds,arm) for ds in DS];L.append('| %s | %s ± %s | %s ± %s |'%(arm,fmt(vals[0]['mrr_mean']),fmt(vals[0]['mrr_sd']),fmt(vals[1]['mrr_mean']),fmt(vals[1]['mrr_sd'])))
L+=['','### WITNESS减去对照，固定100轮','',
'| 对照 | Cora差值 / 胜出 | CiteSeer差值 / 胜出 |','|---|---:|---:|']
for arm in arms:
 if arm=='WITNESS':continue
 rr=[pr(P,ds,arm,'mrr') for ds in DS];L.append('| %s | %+.6f（%s/3） | %+.6f（%s/3） |'%(arm,float(rr[0]['mean_delta']),rr[0]['wins'],float(rr[1]['mean_delta']),rr[1]['wins']))
L+=['','### 新方法逐seed主指标','',
'| 数据集 | seed0 | seed1 | seed2 |','|---|---:|---:|---:|']
for ds in DS:
 rr=sorted([r for r in F if r['dataset']==ds and r['arm']=='WITNESS'],key=lambda r:int(r['seed']));L.append('| %s | %s | %s | %s |'%(N[ds],*[fmt(r['mrr']) for r in rr]))
L+=['','## 3. 六指标完整结果','',
'| 数据集 | 方法 | MRR ↑ | Hits@10 ↑ | Hits@20 ↑ | CE ↓ | AUC ↑ | AP ↑ |','|---|---|---:|---:|---:|---:|---:|---:|']
for ds in DS:
 for arm in ['NO_SOC','CAPACITY','WITNESS','LINEAR_PAIR','FOUR_LME','SHUFFLED_AXES','SOC','NCNC','BUDDY']:
  r=sr(S,ds,arm);L.append('| %s | %s | %s | %s | %s | %s | %s | %s |'%(N[ds],arm,*[fmt(r[m+'_mean']) for m in ['mrr','hits10','hits20','ce','auc','ap']]))
L+=['',
'**Cora：** MRR对NO_SOC/LINEAR_PAIR/SHUFFLED均3/3正向，说明在固定100轮终点存在有范围的补充收益；但对CAPACITY为−0.000807（1/3）。AUC对NO_SOC+0.001038、CAPACITY+0.000704、FOUR_LME+0.000717、SHUFFLED+0.000528，均3/3；对LINEAR_PAIR的AUC反而略低−0.000078（1/3），所以不能把AUC收益独占归于非线性分布聚合。',
'**CiteSeer：** MRR对NO_SOC+0.003623（2/3），对CAPACITY+0.001054（3/3）；但对LINEAR_PAIR均值−0.000416、FOUR_LME−0.001918。CE对NO_SOC−0.038399、CAPACITY−0.029474、LINEAR_PAIR−0.018102、FOUR_LME−0.032597，均3/3；对SHUFFLED−0.022391为2/3。AUC低于CAPACITY与SHUFFLED，均0/3。这是目标/指标之间的取舍，不是全面领先。','',
'## 4. CiteSeer的CE改进来自哪里','',
'本次仅分解已保存的分数，没有新模型推理。每正例20负例，总CE的正例权重1/21、负例20/21。三种子均值：','',
'| 方法 | 正例平均CE ↓ | 负例平均CE ↓ | 总CE ↓ |','|---|---:|---:|---:|']
for arm in ['WITNESS','NO_SOC','CAPACITY']:
 rr=[r for r in Q if r['dataset']=='citeseer' and r['arm']==arm];L.append('| %s | %.6f | %.6f | %.6f |'%(arm,*[statistics.mean(float(r[m]) for r in rr) for m in ['positive_ce','negative_ce','aggregate_ce']]))
L+=['',
'WITNESS对NO_SOC的负例CE降低约0.042313（3/3），正例CE反而增加约0.039893（3/3）；总CE下降主要由数量更多的负例损失改善贡献。对CAPACITY也存在相同方向。因此总CE是可用正向结果，但不能写成所有正负样本都更好、普遍校准改善或全部排名提升。当前未做独立概率校准研究。固定前缀分支探针也不代表全体候选或因果作用。','',
'## 5. 筛查、续训与最佳轮次','',
'20轮晋级依据按原预声明规则：Cora为CE/AUC，CiteSeer为AUC/AP，均要求同一指标对NO_SOC和CAPACITY平均有利且≥2/3。两者不是因为主MRR全面通过才晋级；这符合用户接受部分指标的要求，但不能在报告中改写成MRR筛查成功。',
'100轮在同一训练轨迹和同一validation上延续，完整保存Adam及Python/NumPy/CPU/CUDA RNG恢复。前20轮history/trace/metrics与快筛逐项相同，训练输入及100轮负采样哈希与原参考一致；没有新独立盲验证。','',
'| 数据集 | 方法 | 20轮MRR | 100轮MRR | 同网格最佳MRR |','|---|---|---:|---:|---:|']
for ds in DS:
 for arm in ['WITNESS','NO_SOC','CAPACITY','LINEAR_PAIR','FOUR_LME','SHUFFLED_AXES']:
  r20=sr(read('FIXED20_MEAN_SD.csv'),ds,arm);r100=sr(S,ds,arm);rb=sr(B,ds,arm);L.append('| %s | %s | %s | %s | %s |'%(N[ds],arm,fmt(r20['mrr_mean']),fmt(r100['mrr_mean']),fmt(rb['mrr_mean'])))
L+=['',
'最佳validation作为次级比较：Cora WITNESS−NO_SOC仅+0.000219（2/3），对CAPACITY−0.003210（0/3）；CiteSeer对NO_SOC−0.003351（0/3），对CAPACITY+0.004890（3/3），对FOUR_LME−0.003785（1/3）。因此固定100轮的局部收益不能延伸成各种checkpoint选择下都稳定优于原L3。主结果仍固定100，未事后换主指标。','',
'## 6. 机制与特征诊断','',
'- 必要数值检查通过：76个玩具候选，GPU/暴力最大误差约1.8e−15，交换误差约6.7e−16，目标边显式重建一致。存在完整邻域均值/协方差相同而新表示不同的例子；这是表示区分能力的例子，不是算法优先权或真实增益证明。',
'- 训练特征与同形线性统计相关较高：Cora约0.938，CiteSeer约0.967。保留了一部分非线性残差，但并未形成全新独立信号的保证。LINEAR_PAIR控制不可忽略。',
'- validation正例两端均至少2个邻居的比例：Cora62.36%、CiteSeer48.02%；其余候选可能一侧/两侧为空或单邻居，单邻居上logmeanexp就是线性均值，不能将其收益全称为高阶分布收益。',
'- 正例多邻居方向的最大单见证权重平均约Cora0.466、CiteSeer0.479，有效权重占邻居数比例约0.749/0.764；该聚合有集中但并非普遍只保留一个邻居。这些统计为描述性解释，不证明某种语义因果机制。',
'- FOUR_LME在CiteSeer主指标更好，说明保留四项绝对证据是一个现实竞争解释。Cora主指标对LINEAR与SHUFFLE的收益值得保留，但其与CAPACITY的关系仍限制独立机制论断。','',
'## 7. 范围和成本','',
'两数据集是在既有结果基础上选择的快速探索场景，没有PubMed/collab的新迁移结果。3个种子为同划分优化重复，不能称独立图复现或统计显著。反复使用同validation筛选方向存在选择偏差；本轮没有新增test评价授权或访问。',
'全部新臂补充分支33参数、总容量相同。FOUR_LME层形不同，其头只能匹配参数量；共享host初始化一致。同形头使用相同seed/fork_rng/零输出初始化。温度训练前按train-edge cosine标准差固定为Cora0.127041、CiteSeer0.141582，没有温度搜索。',
'每个100轮阶段的用时是20→100续训墙钟，包含并发竞争，不能用来宣称相对历史任务的单GPU速度提升。全部原始耗时/显存在EFFICIENCY.csv。','',
'## 8. 研究判定及后续','',
'PERFORMANCE_STATUS: RETAIN_SCOPED_POSITIVE','COMPONENT_GAIN: Cora fixed100MRR/AUC and CiteSeer fixed100MRRvsCAPACITY/CE have support','NONLINEAR_MECHANISM: PARTIALLY_SUPPORTED_ON_CORA_FIXED100_MRR; otherwise UNRESOLVED','UNIVERSAL_L3_UPGRADE: NOT_ESTABLISHED','NOVELTY_STATUS: UNCONFIRMED','TEST_OPENED: NO','NEXT_EXPECTED_STEP: USER_RESEARCH_DECISION','',
'建议保留为有范围的候选/组件证据；不直接将它替换全部数据集的原始L3，也不再自动温度扫描、扩大网络或开启collab救援。若后续形成论文主方法，固定100轮与最佳验证的相反结果、CE正负类取舍以及所有强控制应一并呈现。旧原L3和完整系统外部收益继续保留，普通MLP若更好不改名当作新创新。本轮结束后没有启动任何新训练。','',
'## 9. 交付索引','',
'- analysis/FIXED20_*、FIXED100_*：三种子六指标、均值/标准差及全部配对差值。',
'- analysis/BEST_VALIDATION_*：同一预声明轮次网格的次级比较。',
'- analysis/SCORE_CLASS_DECOMPOSITION.csv：正负类CE分解与分支探针均值。',
'- analysis/WITNESS_FEATURE_POPULATIONS.csv：有效见证数、最大权重和覆盖率。',
'- analysis/NEW_METHOD_LEARNING_CURVES.csv、DEGREE_GROUP_*、BRANCH_PROBE_METADATA.csv：训练过程与子群诊断。',
'- analysis/RESULT_INTEGRITY.json、FILE_RETRIEVAL_CHECK.json：恢复/采样一致性及下载检查。',
'- screen/与confirm/：24条轨迹的两阶段result，120份检查点、336份score文件（含72份相同前20轮分数复制，不是336个独立checkpoint）。实际不同trajectory/epoch分数组合264个。']
(A/'完整结果与研究判定.md').write_text('\n'.join(L)+'\n',encoding='utf-8');print(str(A/'完整结果与研究判定.md'))
