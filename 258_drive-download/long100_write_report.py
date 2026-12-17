import csv,json
from pathlib import Path
A=Path('E:/Z/后续实验结果_20261018/28_SOC_EXTERNAL_LONG100_20261020');O=A/'analysis'
def read(name):
 with (O/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
S=read('FIXED100_MEAN_SD.csv');P=read('FIXED100_PAIRED_CONTRASTS.csv');B=read('BEST_VALIDATION_MEAN_SD.csv');BP=read('BEST_VALIDATION_PAIRED_CONTRASTS.csv');BR=read('BEST_VALIDATION_PER_SEED.csv');F=read('FIXED100_PER_SEED.csv');C=read('PRIMARY_LEARNING_CURVE.csv');G=read('DEGREE_GROUP_FIXED100_MEAN_SD.csv');GP=read('DEGREE_GROUP_FIXED100_PAIRED.csv');E=read('EFFICIENCY_SUMMARY.csv')
DS=['cora','pubmed','citeseer','collab'];ARMS=['SOC','NCNC','BUDDY'];names=dict(cora='Cora',pubmed='PubMed',citeseer='CiteSeer',collab='ogbl-collab')
def primary(ds):return 'hits50' if ds=='collab' else 'mrr'
def row(rows,ds,arm):return next(r for r in rows if r['dataset']==ds and r['arm']==arm)
def diff(rows,ds,ref,m):return next(r for r in rows if r['dataset']==ds and r['comparison']=='SOC-'+ref and r['metric']==m)
def fmt(v):return '%.6f'%float(v)
L=['# SOC 长预算外部比较：完整结果与研究判断','',
'日期：2026-10-20。任务 SOC_EXTERNAL_LONG100_20261020。服务器状态 COMPLETE，36/36 次训练均完成100轮。以下全部是指定 validation 结果，**不是新 test 结果**。未新建划分、未重训、未访问 test、未绘图或修改论文。','',
'## 1. 结论','',
'**保留 SOC 增强完整模型，外部性能信号明确，值得继续作为论文候选方案。** 三个引用网络在固定100轮的 MRR 均超过 NCNC 与 BUDDY，每项都是3/3配对种子胜出；让每个模型按相同规则取其最佳 validation 轮次后，这些优势仍存在。因此，正向结果不只来自“把 BUDDY 强行训练到较差的最后一轮”。',
'ogbl-collab 的结论有范围：固定100轮 Hits@50 超过作者专用配置的 BUDDY，但低于 NCNC；Hits@10 和共享负例池 MRR 则均超过两个外部模型。可以保留这些收益，不需要要求所有指标领先；也不能将次级指标的收益写成官方主指标全面领先。',
'本轮验证的是**含SOC的完整系统与外部模型的竞争力**。系统还包括既有R-HSPE、融合架构和原始L3；此批没有同100轮的“完整系统去掉SOC”对照。因此，不能将全部外部差值归因于新加的33参数二阶分支，也不能据此宣布其机制或原创性已经独立成立。之前20轮消融中的不利控制仍保留，但不构成删除本轮系统级正向信号的理由。','',
'## 2. 固定100轮主结果','',
'数值为3个种子的均值±样本标准差；差值是原始指标分数差。Cora/PubMed/CiteSeer主指标为每正例20负例MRR；collab主指标为100000共享负例池下的官方严格Hits@50，不能将两类MRR混写。','',
'| 数据集 / 主指标 | SOC完整模型 | NCNC | BUDDY | SOC−NCNC（胜出） | SOC−BUDDY（胜出） |','|---|---:|---:|---:|---:|---:|']
for ds in DS:
 m=primary(ds);rr=[row(S,ds,a) for a in ARMS];dn=diff(P,ds,'NCNC',m);db=diff(P,ds,'BUDDY',m)
 L.append('| %s / %s | %s | %s | %s | %+.6f（%s/3） | %+.6f（%s/3） |'%(names[ds],m,*['%s ± %s'%(fmt(r[m+'_mean']),fmt(r[m+'_sd'])) for r in rr],float(dn['mean_delta']),dn['wins'],float(db['mean_delta']),db['wins']))
L+=['','### 各模型逐seed主指标','','| 数据集 | 模型 | seed0 | seed1 | seed2 |','|---|---|---:|---:|---:|']
for ds in DS:
 for arm in ARMS:
  rr=sorted([r for r in F if r['dataset']==ds and r['arm']==arm],key=lambda x:int(x['seed']));m=primary(ds)
  L.append('| %s | %s | %s | %s | %s |'%(names[ds],arm,*[fmt(r[m]) for r in rr]))
L+=['','## 3. 完整100轮指标','',
'### 引用网络','','| 数据集 | 模型 | MRR ↑ | Hits@10 ↑ | Hits@20 ↑ | CE ↓ | AUC ↑ | AP ↑ |','|---|---|---:|---:|---:|---:|---:|---:|']
for ds in DS[:3]:
 for arm in ARMS:
  r=row(S,ds,arm);L.append('| %s | %s | %s | %s | %s | %s | %s | %s |'%(names[ds],arm,*[fmt(r[m+'_mean']) for m in ['mrr','hits10','hits20','ce','auc','ap']]))
L+=['','### ogbl-collab','','| 模型 | Hits@50 ↑ | Hits@10 ↑ | Hits@20 ↑ | Hits@100 ↑ | global-pool MRR ↑ | CE ↓ | AUC ↑ | AP ↑ |','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
for arm in ARMS:
 r=row(S,'collab',arm);L.append('| %s | %s | %s | %s | %s | %s | %s | %s | %s |'%(arm,*[fmt(r[m+'_mean']) for m in ['hits50','hits10','hits20','hits100','global_pool_mrr','ce','auc','ap']]))
L+=['','collab 重要配对差值：','',
'| 比较 | 指标 | SOC−对照 | 胜出种子 |','|---|---|---:|---:|']
for ref in ['NCNC','BUDDY']:
 for m in ['hits50','hits10','global_pool_mrr','ce','auc']:
  d=diff(P,'collab',ref,m);L.append('| SOC−%s | %s | %+.6f | %s/3 |'%(ref,m,float(d['mean_delta']),d['wins']))
L+=['',
'对collab应描述为“偏向部分较前排名指标的收益”，不能概括为整体排名全面改善。SOC的CE为0.655185，明显高于NCNC0.407193与BUDDY0.480269；AUC也没有稳定胜出。因此，当前没有概率校准或所有排序区间都更优的证据。引用网络Hits@20接近或达到1，存在明显天花板，不宜作为主要卖点。','',
'## 4. 相同最佳validation选择规则的次级结果','',
'每个模型、每个seed都在预声明的5/10/20/30/40/50/60/70/80/90/100轮网格上，用本数据集主指标选择最佳轮次，平局取最早。这里只是同一validation的次级汇总，不能冒充未参与选择的盲测，也不能替换固定100主结果。','',
'| 数据集 | SOC最佳均值 | NCNC最佳均值 | BUDDY最佳均值 | SOC−NCNC（胜出） | SOC−BUDDY（胜出） |','|---|---:|---:|---:|---:|---:|']
for ds in DS:
 m=primary(ds);dn=diff(BP,ds,'NCNC',m);db=diff(BP,ds,'BUDDY',m)
 L.append('| %s | %s | %s | %s | %+.6f（%s/3） | %+.6f（%s/3） |'%(names[ds],*[fmt(row(B,ds,a)[m+'_mean']) for a in ARMS],float(dn['mean_delta']),dn['wins'],float(db['mean_delta']),db['wins']))
L+=['','最佳轮次按seed0/1/2：','']
for ds in DS:
 values=[]
 for arm in ARMS:
  rr=sorted([r for r in BR if r['dataset']==ds and r['arm']==arm],key=lambda x:int(x['seed']));values.append(arm+' '+str([int(r['selected_epoch']) for r in rr]))
 L.append('- '+names[ds]+'：'+'；'.join(values)+'。')
L+=['',
'三个引用网络在这套更有利于各外部模型的选择规则下仍保持对两者的3/3 MRR优势。collab最佳Hits@50仍低于NCNC，不能用SOC5轮去比较NCNC5轮后就宣布长期领先。','',
'## 5. 训练预算趋势','',
'所有轮次都来自本轮同一批训练；collab BUDDY不与上一批通用默认配置混算预算效应。','',
'| 数据集 | 模型 | 5轮主指标 | 20轮 | 50轮 | 100轮 |','|---|---|---:|---:|---:|---:|']
for ds in DS:
 for arm in ARMS:
  vals=[next(r['mean'] for r in C if r['dataset']==ds and r['arm']==arm and int(r['epoch'])==ep) for ep in [5,20,50,100]]
  L.append('| %s | %s | %s | %s | %s | %s |'%(names[ds],arm,*[fmt(v) for v in vals]))
L+=['',
'- SOC在三个引用网络的100−20轮MRR分别+0.034270/+0.003864/+0.007317，均3/3；延长训练确有收益，其中Cora最明显。',
'- NCNC在三个引用网络也随预算显著改善；SOC没有仅通过拿长训练模型对比短训练基线获得胜出。',
'- BUDDY在Cora/PubMed的后期MRR下降，表现与后期过拟合相容；本报告因此同时提供其最佳validation，避免只比较其弱终点。',
'- collab SOC三个seed的最佳Hits@50都在5轮；100轮均值仍低于5轮约0.016738。单纯继续堆轮数没有显示出解决其collab主指标短板的作用。',
'- collab NCNC seed1的训练loss在后段才明显下降（约79轮），三个seed全部保留；不能把该训练轨迹当作删除seed或事后调参的理由。','',
'## 6. 低度节点与分布差异','',
'分组定义为未额外扣除目标边的训练图min(deg(u),deg(v))<4；另一组为两端degree均≥4。分组不使用validation标签设计特征。它与早期用目标删除后度数分组的结果不能直接混合。','',
'| 数据集 | 分组 | 正例数 | SOC主指标 | NCNC | BUDDY | SOC−NCNC（胜出） | SOC−BUDDY（胜出） |','|---|---|---:|---:|---:|---:|---:|---:|']
for ds in DS:
 for group in ['degree_lt4','degree_ge4']:
  rr=[next(r for r in G if r['dataset']==ds and r['arm']==arm and r['group']==group) for arm in ARMS]
  dd=[next(r for r in GP if r['dataset']==ds and r['group']==group and r['comparison']=='SOC-'+ref) for ref in ['NCNC','BUDDY']]
  L.append('| %s | %s | %s | %s | %s | %s | %+.6f（%s/3） | %+.6f（%s/3） |'%(names[ds],group,rr[0]['n_queries'],*[fmt(r['mean']) for r in rr],float(dd[0]['mean_delta']),dd[0]['wins'],float(dd[1]['mean_delta']),dd[1]['wins']))
L+=['',
'三个引用网络的低度子群也对两个外部模型保持3/3优势。collab则出现分化：低度组SOC比NCNC高+0.009336（3/3），但比BUDDY低−0.006677（0/3）；较高度组SOC比NCNC低−0.013674，却比BUDDY高+0.022356。总体主指标负差主要对应较高度组，而不能概括为“所有低度样本受益”或“所有结构可靠性场景都受益”。这给后续解释提供线索，但属于完整系统的子群关联证据，不是SOC独立机制证明。','',
'SOC在所有数据集已学到非零分支输出，固定正例探针的均值、方差及参数范数均保存于SOC_PROBE_TELEMETRY.csv。该探针仅含固定前缀正例，不代表全体正负候选，更不能仅凭输出偏移确定CE劣化的原因。','',
'## 7. 资源与容量','',
'| 数据集 | 模型 | 参数量 | 每次100轮平均墙钟分钟 | 峰值GPU allocated MiB（3seed最大） |','|---|---|---:|---:|---:|']
for r in E:L.append('| %s | %s | %s | %.2f | %.1f |'%(names[r['dataset']],r['arm'],r['parameters'],float(r['wall_seconds_mean'])/60,float(r['peak_gpu_mib_max'])))
L+=['',
'墙钟时间包括后台并发的资源竞争和评估，不是隔离单任务速度基准；上述峰值为PyTorch allocated，不是nvidia-smi整卡占用。SOC全系统比NCNC新增1814参数，其中新SOC补充分支33，其余来自既有系统。BUDDY的模型容量更大，但训练实测更快；因此可以说明参数效率，不能声称SOC同时拥有训练速度优势。旧审计字段added_parameters=1781沿用自加SOC前的host；最终总参数差按total_parameters计算为1814，未修改历史元数据。','',
'## 8. 实验有效性和结论边界','',
'- 36次训练、每次100轮、每次11次验证，共396条逐seed验证记录；12个dataset/seed组合的三个模型都使用完全相同的输入数组与100轮训练负样本哈希。SOC与NCNC对应host初始化哈希一致。',
'- 全部历史方法定义、结果和test保留；本次没有test访问或test驱动选择。3seed是同划分的优化重复，不是10次官方排行榜复现或新图划分复验。',
'- 所有数据集使用共同训练可见图。BUDDY-collab采用官方专用学习率/dropout/normed-feature设置，但没有官方year2007筛边；NCNC-collab采用公共batch8192而非作者65536。这是共同协议适配比较，不能当作官方论文原始最佳分数复现。',
'- 负采样仍来自冻结候选总体：引用网络21–100轮在已固定训练负池内重采样，collab每seed固定训练非边，不等同于全图逐轮新采样。偶然的潜在假负例风险仍存在，不使用held-out标签清理。',
'- 稳定逐seed胜出支持保留性能方向，不直接等于统计显著性、SOC独立因果作用或新颖性确认。不因少数不利指标删掉正向结果，也不隐藏collab/CE/容量控制的限制。','',
'## 9. 下一步投入建议（本轮未执行）','',
'**优先补同100轮的SOC组件归因，暂停继续增加训练轮数或盲目新变体。** 外部竞争力已足以保留当前候选；最值得补的是在同一host和负采样协议下比较完整模型、去SOC的原L3、同容量普通输入控制、以及预先定义的打乱二阶控制。现有36个完整模型结果可以复用，不需要新划分或新test。',
'如果完整模型与去SOC基本等价，仍可保留整个方案的外部性能，论文中将二阶SOC表述为可选设计或探索组件，不把所有提升算作其独立创新。如果同预算下SOC对这些控制也有实用正差，才更适合将新二阶模块升级为L3的核心解释。该建议不自动启动训练，不设置“所有指标必须胜出”的额外门槛。','',
'## 10. 本地交付','',
'- 本目录results/：原始result.json、逐候选分数、20/50/100及best-validation权重、逐轮日志。',
'- analysis/FIXED100_PER_SEED.csv、FIXED100_MEAN_SD.csv、FIXED100_PAIRED_CONTRASTS.csv：正式固定100轮数据。',
'- analysis/BEST_VALIDATION_*：统一规则最佳validation数据。',
'- analysis/PRIMARY_LEARNING_CURVE.csv、BUDGET20_TO100_PAIRED.csv：预算趋势。',
'- analysis/DEGREE_GROUP_*、SOC_PROBE_TELEMETRY.csv：子群和分支诊断。',
'- analysis/EFFICIENCY_SUMMARY.csv、RESULT_INTEGRITY.json、FILE_RETRIEVAL_CHECK.json：容量、运行成本、完整性与下载检查。',
'- reports/ALL_RESULTS_AND_DIAGNOSTICS.json：一次性取回的36份完整结果及396份诊断原始内容。','',
'最终研究状态：PERFORMANCE_STATUS=RETAIN_EXTERNAL_POSITIVE；SOC_SPECIFIC_INCREMENT=UNRESOLVED_AT100；COLLAB_PRIMARY_VS_NCNC=NEGATIVE；TEST_OPENED=NO；NEXT_EXPECTED_STEP=USER_RESEARCH_DECISION。']
(A/'完整结果与外部比较分析.md').write_text('\n'.join(L)+'\n',encoding='utf-8')
print(str(A/'完整结果与外部比较分析.md'))
