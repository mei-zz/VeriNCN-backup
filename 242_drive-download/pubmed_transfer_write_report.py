import csv,json,statistics
from pathlib import Path
A=Path('E:/Z/后续实验结果_20261018/32_L3_WITNESS_PUBMED_TRANSFER_20261020');O=A/'analysis'
def read(name):
 with (O/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
S=read('FIXED100_MEAN_SD.csv');P=read('FIXED100_PAIRED.csv');F=read('FIXED100_PER_SEED.csv');B=read('BEST_VALIDATION_MEAN_SD.csv');BP=read('BEST_VALIDATION_PAIRED.csv');CE=read('CLASS_CE_MEAN_SD.csv');T=read('THREE_DATASET_FIXED100_PAIRED.csv');E=read('EFFICIENCY.csv')
def sr(rows,arm):return next(r for r in rows if r['arm']==arm)
def pair(rows,arm,m):return next(r for r in rows if r['control']==arm and r['metric']==m)
def fmt(v):return '%.6f'%float(v)
L=['# PubMed固定WITNESS迁移：完整结果与收敛判断','',
'2026-10-20。L3_WITNESS_PUBMED_TRANSFER_20261020已完成6/6条从初始化开始的100轮训练。WITNESS/FOUR_LME各seed0/1/2；NO_SOC/CAPACITY复用实验29，SOC/NCNC/BUDDY复用28。全部为同一既有validation协议，没有访问test、新划分、新增公式或结果后调参。','',
'## 1. 结论','',
'**PubMed主MRR不支持把WITNESS作为统一升级版；小幅Hits@10增益可以保留。** 固定100轮WITNESS MRR0.951001，低于原完整系统NO_SOC0.952806、同容量头0.952983及普通FOUR_LME0.953281，对三者都是0/3胜出。统一最佳validation轮次下仍未扭转主MRR结论。',
'次级Hits@10为0.999398，相对NO_SOC与CAPACITY同为+0.000451，分别2/3、3/3胜出，满足预声明的“有局部有用指标即可保留”标准；但它接近天花板，对CAPACITY每个seed只增加1个进入Top10的正例。不能用该小幅收益替换主MRR结论或删除其他负向数据。',
'完整系统仍超过NCNC和BUDDY。原始L3、WITNESS在Cora/CiteSeer的局部收益和实验31的冻结分支排序作用都继续保留；本次结果限定的是新分支的统一跨数据集优越性，不是宣布整个L3无效。','',
'## 2. 固定100轮六指标','',
'下表是三种子均值；完整样本标准差与逐seed数值在analysis/CSV。NO_SOC为含原L3的完整宿主，仅没有新增分支。','',
'| 方法 | MRR ↑ | Hits@10 ↑ | Hits@20 ↑ | CE ↓ | AUC ↑ | AP ↑ |','|---|---:|---:|---:|---:|---:|---:|']
for arm in ['WITNESS','FOUR_LME','NO_SOC','CAPACITY','SOC','NCNC','BUDDY']:
 r=sr(S,arm);L.append('| %s | %s | %s | %s | %s | %s | %s |'%(arm,*[fmt(r[m+'_mean']) for m in ['mrr','hits10','hits20','ce','auc','ap']]))
L+=['','### 配对MRR差异，WITNESS减对照','',
'| 对照 | 平均差 | 胜出seed | seed0 | seed1 | seed2 |','|---|---:|---:|---:|---:|---:|']
for arm in ['NO_SOC','CAPACITY','FOUR_LME','SOC','NCNC','BUDDY']:
 r=pair(P,arm,'mrr');L.append('| %s | %+.6f | %s/3 | %+.6f | %+.6f | %+.6f |'%(arm,float(r['mean_delta']),r['wins'],*[float(r['seed%d_delta'%s]) for s in range(3)]))
L+=['','### 各方法逐seed MRR','',
'| 方法 | seed0 | seed1 | seed2 |','|---|---:|---:|---:|']
for arm in ['WITNESS','FOUR_LME','NO_SOC','CAPACITY']:
 rr=sorted([r for r in F if r['arm']==arm],key=lambda r:int(r['seed']));L.append('| %s | %s | %s | %s |'%(arm,*[fmt(r['mrr']) for r in rr]))
L+=['',
'WITNESS对原系统约下降0.001806、对容量头下降0.001982、对FOUR下降0.002280，幅度不大但三个seed方向一致；不能说主指标迁移已成功。FOUR比NO_SOC平均高约0.000475、比CAPACITY高约0.000298，都是2/3正胜，仍是小幅、非全面优势，不把普通MLP重新命名为独立创新。','',
'## 3. 保留Hits@10的正向信号，但说明量级','',
'| 对照 | WITNESS Hits@10差值 | 胜出 |','|---|---:|---:|']
for arm in ['NO_SOC','CAPACITY','FOUR_LME','SOC','NCNC','BUDDY']:
 r=pair(P,arm,'hits10');L.append('| %s | %+.6f | %s/3 |'%(arm,float(r['mean_delta']),r['wins']))
L+=['',
'每个seed有2216个validation正例，因此0.0004512635恰好等于1/2216。相对CAPACITY三个seed各多1个正例进入Top10；相对NO_SOC三个seed分别多1/0/2个。Hits@10均值约从99.8947%到99.9398%，提高约0.0451个百分点。这个限定收益是真实记录，可以保留，但不足以概括整体前列排名改善；MRR对更靠前的名次更敏感。','',
'## 4. CE与正负类取舍','',
'| 方法 | 正例平均CE ↓ | 负例平均CE ↓ | 总CE ↓ |','|---|---:|---:|---:|']
for arm in ['WITNESS','FOUR_LME','NO_SOC','CAPACITY','SOC']:
 r=sr(CE,arm);L.append('| %s | %s | %s | %s |'%(arm,fmt(r['positive_ce_mean']),fmt(r['negative_ce_mean']),fmt(r['aggregate_ce_mean'])))
L+=['',
'相对NO_SOC，WITNESS正例平均CE约增加0.009043、负例CE约增加0.000217，总CE平均增加0.000638；总CE有2/3seed更低，但平均受一个不利seed影响而变差。相对CAPACITY总CE增加0.007587、0/3改善。',
'相对SOC，总CE平均降低0.007206、2/3改善，不过这主要对应负例CE降低，同时正例CE更高。故不能用它说明WITNESS全面改善了语义判断或概率校准。每正例20负例的权重与全六指标均如实保留。','',
'## 5. 最佳validation轮次没有拯救主结论','',
'固定100轮为主。以下按所有模型相同11轮网格、各seed以MRR选择best，作为次级结果，不冒充新盲验证。','',
'| 方法 | 固定100轮MRR | best-validation MRR |','|---|---:|---:|']
for arm in ['WITNESS','FOUR_LME','NO_SOC','CAPACITY','SOC','NCNC','BUDDY']:L.append('| %s | %s | %s |'%(arm,fmt(sr(S,arm)['mrr_mean']),fmt(sr(B,arm)['mrr_mean'])))
L+=['',
'WITNESS best−NO_SOC为−0.000907（1/3），best−CAPACITY为−0.000749（1/3），best−FOUR为−0.001619（0/3）。因此不是只因为最后一轮恰好较差，统一选择规则也未显示它在PubMed主MRR上更优。','',
'## 6. 外部基线比较仍为正，但属于完整系统','',
'WITNESS固定100轮MRR超过NCNC+0.010264、BUDDY+0.048064，均3/3。与此同时，没有新增分支的完整系统NO_SOC本来就是0.952806、略高于WITNESS。因此外部系统优势可以写入比较证据，但不能全部归给新33参数见证分支。本次基线是既有共同协议适配，并非对各作者完整调参排行榜分数的复现。','',
'## 7. 三数据集放在一起看','',
'| 数据集 | WITNESS−原完整系统MRR | WITNESS−同容量MRR |','|---|---:|---:|']
for ds,label in [('cora','Cora'),('citeseer','CiteSeer'),('pubmed','PubMed')]:
 rr=[next(r for r in T if r['dataset']==ds and r['control']==ctrl and r['metric']=='mrr') for ctrl in ['NO_SOC','CAPACITY']];L.append('| %s | %+.6f（%s/3） | %+.6f（%s/3） |'%(label,float(rr[0]['mean_delta']),rr[0]['wins'],float(rr[1]['mean_delta']),rr[1]['wins']))
L+=['',
'- Cora保留固定100轮排序/AUC的局部收益，但MRR容量解释仍未排除。',
'- CiteSeer保留对容量头MRR的3/3正向和CE特定收益；普通四项证据头更强，且最佳验证轮次相对原版不占优。',
'- PubMed只出现天花板附近的小幅Hits@10收益，主MRR、相对原版AUC/AP均未改善。',
'- 实验31已说明Cora/CiteSeer固定检查点上分支本身含候选相关排序信息。PubMed未做该分支干预，不能把其结论直接外推。',
'总体适合保留为数据集/指标依赖的可选增强，不适合宣传为统一、不可替代的原L3替代品。','',
'## 8. 可能解释与证据边界','',
'PubMed训练候选的新平均见证特征与同形线性均值相关约0.980，去掉线性/旧SOC/度数等统计的简单回归后，平均见证残差标准差占比约5.25%；两端都至少2邻居的validation候选约24.91%（混合正负总体）。这与信息冗余、单邻居线性退化的解释相容，但没有新PubMed LINEAR/shuffle控制，不能据此确定失败原因。',
'FOUR保留全部四项证据、WITNESS压缩成对比均值和方向差；FOUR主MRR更高与“压缩可能丢信息”相容，也不能当作已证明的因果原因。温度0.1672787552严格按既定train-only算法得到，没有根据结果改动。','',
'## 9. 收敛决定','',
'PRIMARY_MRR_TRANSFER: NOT_SUPPORTED_ON_PUBMED','SCOPED_HITS10_TRANSFER: RETAIN_SMALL_GAIN_AT_CEILING','EXCLUSIVE_WITNESS_FORMULA: NOT_ESTABLISHED','FULL_SYSTEM_EXTERNAL_PERFORMANCE: POSITIVE','NOVELTY: UNCONFIRMED','TEST_OPENED: NO','NEXT_EXPECTED_STEP: USER_RESEARCH_DECISION','',
'按照用户“局部有用指标即可保留”的标准，保留Hits@10的小幅迁移信号和此前局部证据；同时冻结原L3为主线，WITNESS列为可选/探索性增强。不再自动调整温度、扩大网络、追加collab或发明新名称。下一步应围绕既有贡献范围及仍必要的外部覆盖做选择，不用继续强迫每个数据集都出现新增分支主指标提升。','',
'## 10. 完整性与数据文件','',
'6/6从初始化训练完成100轮；6条主参考+9条上下文参考复用。训练输入、100轮负样本哈希、初始host哈希匹配；每个新头33参数、模型总593178，对照NO_SOC593145。旧审计中的宿主新增参数1781是加新头之前的继承字段，最终与NCNC的总参数差为1814，按total_parameters计算。',
'24份模型检查点、66份validation分数、66份分支探针已完整取回；源文件哈希匹配，固定100轮MRR/Hits/CE重算一致。未访问test；取回分析阶段没有新增模型推理、结果后重训、图表或改稿。',
'analysis/FIXED100_PER_SEED.csv、FIXED100_MEAN_SD.csv、FIXED100_PAIRED.csv保存六指标；BEST_VALIDATION_*保存统一选点结果；CLASS_CE_*保存正负类分解；THREE_DATASET_FIXED100_*汇总三个数据集同预算证据；DEGREE_GROUP_*、BRANCH_PROBES.csv、EFFICIENCY.csv保存机制与运行数据；RESULT_INTEGRITY.json、FILE_RETRIEVAL_CHECK.json保存检查记录。']
(A/'完整结果与迁移收敛判断.md').write_text('\n'.join(L)+'\n',encoding='utf-8');print(str(A/'完整结果与迁移收敛判断.md'))
