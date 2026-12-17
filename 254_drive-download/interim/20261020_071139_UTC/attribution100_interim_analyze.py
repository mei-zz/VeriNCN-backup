import csv,json,statistics,datetime
from pathlib import Path
A=Path('E:/Z/后续实验结果_20261018/29_SOC_ATTRIBUTION100_20261020');O=Path(json.loads((A/'interim/LATEST.json').read_text())['folder']);d=json.loads((O/'SNAPSHOT.json').read_text())
new=[x['result'] for x in d['records']];refs=json.loads(Path('E:/Z/后续实验结果_20261018/28_SOC_EXTERNAL_LONG100_20261020/reports/ALL_RESULTS_AND_DIAGNOSTICS.json').read_text());soc=[x['result'] for x in refs['records'] if x['result']['arm']=='SOC'];rr=new+soc
DS=['cora','pubmed','citeseer','collab'];ARMS=['SOC','NO_SOC','CAPACITY','SHUFFLED_AXES','FOUR_MOMENT_MLP','VARIANCE_MAG'];NAMES=dict(cora='Cora',pubmed='PubMed',citeseer='CiteSeer',collab='ogbl-collab')
def primary(ds):return 'hits50' if ds=='collab' else 'mrr'
def metrics(ds):return ['mrr','hits10','hits20','ce','auc','ap'] if ds!='collab' else ['hits50','hits10','hits20','hits100','global_pool_mrr','ce','auc','ap']
def write(name,rows):
 fields=list(rows[0])+sorted(set().union(*(r.keys() for r in rows))-set(rows[0]))
 with (O/name).open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def collect(mode):
 rows=[];summ=[];pairs=[]
 for r in rr:
  ds=r['dataset'];ep=100 if mode=='fixed100' else max([5,10,20,30,40,50,60,70,80,90,100],key=lambda e:r['validation'][str(e)][primary(ds)])
  rows.append(dict(dataset=ds,arm=r['arm'],seed=r['seed'],selected_epoch=ep,**r['validation'][str(ep)]))
 for ds in DS:
  aa={r['seed']:r for r in rows if r['dataset']==ds and r['arm']=='SOC'}
  for arm in ARMS:
   bb={r['seed']:r for r in rows if r['dataset']==ds and r['arm']==arm};seeds=sorted(bb)
   if not seeds:continue
   v=dict(dataset=ds,arm=arm,n=len(seeds),seeds=json.dumps(seeds))
   for m in metrics(ds):v[m+'_mean']=statistics.mean(bb[s][m] for s in seeds);v[m+'_sd']=statistics.stdev(bb[s][m] for s in seeds) if len(seeds)>1 else None
   summ.append(v)
   if arm=='SOC':continue
   for m in metrics(ds):
    delta=[aa[s][m]-bb[s][m] for s in seeds]
    pairs.append(dict(dataset=ds,control=arm,metric=m,n=len(seeds),paired_seeds=json.dumps(seeds),soc_matched_mean=statistics.mean(aa[s][m] for s in seeds),control_matched_mean=statistics.mean(bb[s][m] for s in seeds),mean_delta=statistics.mean(delta),wins=sum(x<0 if m=='ce' else x>0 for x in delta),ties=sum(x==0 for x in delta),per_seed_delta=json.dumps(delta)))
 for name,records in [('PER_SEED',rows),('MEAN_SD',summ),('PAIRED',pairs)]:write(mode.upper()+'_'+name+'.csv',records)
 return rows,summ,pairs
f,fs,fp=collect('fixed100');b,bs,bp=collect('best_validation')
for r in new:
 ref=next(x for x in soc if x['dataset']==r['dataset'] and x['seed']==r['seed'])
 assert r['input_hashes']==ref['input_hashes']
 assert [x['negative_hash'] for x in r['trace']]==[x['negative_hash'] for x in ref['trace']]
def sr(table,ds,arm):return next(r for r in table if r['dataset']==ds and r['arm']==arm)
def pr(table,ds,arm,m):return next(r for r in table if r['dataset']==ds and r['control']==arm and r['metric']==m)
t=datetime.datetime.fromisoformat(d['snapshot_utc']) if hasattr(datetime.datetime,'fromisoformat') else None
china=(datetime.datetime.strptime(d['snapshot_utc'][:19],'%Y-%m-%dT%H:%M:%S')+datetime.timedelta(hours=8)).strftime('%Y-%m-%d %H:%M:%S')
lines=['# SOC100组件消融：阶段性分析','',
'快照时间（北京时间）：'+china+'。新增任务完成%d/60；45个引用网络对照全部完成，collab完成%d/15。'%(len(new),sum(r['dataset']=='collab' for r in new)),
'本文件仅分析已经完成100轮的任务，完整SOC12份参考来自实验28。当前训练继续原队列，没有暂停、改参、追加实验或访问test。','',
'## 结论：部分符合预期，可以保留局部增强，尚未形成统一机制证据','',
'Cora与CiteSeer满足预声明的宽松组件保留条件：固定100轮SOC对NO_SOC平均正向且2/3种子胜出。PubMed在主MRR上不支持新增SOC。Cora的同容量优势很小、只有1/3胜出；CiteSeer普通四项矩MLP反而更好。因此，“有局部新增信息”得到一定支持，“SOC特定差分是普适且不可替代机制”尚不成立。','',
'完整系统已经获得的外部NCNC/BUDDY优势继续保留；本次控制不利不等于整篇论文失效，也不自动否定原始L3。不能把此前完整系统对外部模型的所有增量归入新33参数SOC分支。','',
'## 1. 三引用网络固定100轮MRR，三种子全部齐全','',
'| 方法 | Cora | PubMed | CiteSeer |','|---|---:|---:|---:|']
for arm in ARMS:lines.append('| %s | %.6f | %.6f | %.6f |'%(arm,*[sr(fs,ds,arm)['mrr_mean'] for ds in DS[:3]]))
lines+=['','### SOC减去对照的配对差值','',
'| 对照 | Cora Δ / 胜出 | PubMed Δ / 胜出 | CiteSeer Δ / 胜出 |','|---|---:|---:|---:|']
for arm in ARMS[1:]:
 vals=[pr(fp,ds,arm,'mrr') for ds in DS[:3]];lines.append('| %s | %+.6f（%d/3） | %+.6f（%d/3） | %+.6f（%d/3） |'%(arm,*[v for r in vals for v in [r['mean_delta'],r['wins']]]))
lines+=['',
'- **Cora：有局部组件信号，容量解释尚未排除。** SOC−NO_SOC=+0.006630，2/3；逐seed为+0.017693/−0.000608/+0.002806，平均提升明显受seed0影响。对CAPACITY仅+0.000775、1/3胜出，不宜说二阶输入已稳定优于重复原特征。对轴打乱、FOUR、VAR均平均正向且2/3。',
'- Cora还有AUC局部证据：SOC对NO_SOC+0.000837、对CAPACITY+0.000503，均3/3胜出；这能保留AUC上的候选相关信息收益，但幅度较小，且并未超过所有二阶控制，不能反过来宣称MRR容量控制已通过。',
'- **PubMed：主MRR不支持新增SOC。** 对NO_SOC−0.001269、对CAPACITY−0.001445，均0/3。对VAR的微小正差不能抵消对去模块的负差，也不能跨指标拼成完整机制通过。',
'- **CiteSeer：有局部组件增量，但普通二阶MLP是更强解释。** 对NO_SOC+0.003985、CAPACITY+0.001416、轴打乱+0.002783、VAR+0.002722，均2/3；但FOUR比SOC高0.002627，SOC仅1/3胜出。可支持“二阶语义补充可能有用”，尚不能证明手工交叉/自我差分最好或必要。','',
'## 2. 次级指标不隐藏','',
'六指标逐seed、均值/SD、配对差值都保存在本快照CSV。以下是SOC对NO_SOC的固定100轮差异；CE负差有利，其余正差有利。','',
'| 数据集 | 指标 | SOC−NO_SOC | 胜出 |','|---|---|---:|---:|']
for ds in DS[:3]:
 for m in metrics(ds):
  r=pr(fp,ds,'NO_SOC',m);lines.append('| %s | %s | %+.6f | %d/3 |'%(NAMES[ds],m,r['mean_delta'],r['wins']))
lines+=['','## 3. 统一最佳validation轮次的次级比较','',
'固定100轮仍是主结果。各方法各seed按同一11轮网格、同一主指标选best，不能称为盲验证或用来删除100轮不利结果。','',
'| 对照 | Cora：SOC差值 / 胜出 | PubMed | CiteSeer |','|---|---:|---:|---:|']
for arm in ARMS[1:]:
 vals=[pr(bp,ds,arm,'mrr') for ds in DS[:3]];lines.append('| %s | %+.6f（%d/3） | %+.6f（%d/3） | %+.6f（%d/3） |'%(arm,*[v for r in vals for v in [r['mean_delta'],r['wins']]]))
lines+=['','Cora最佳validation对NO_SOC仍+0.003775（2/3）；PubMed对NO_SOC近乎相当。CiteSeer则反转：SOC−NO_SOC为−0.004105（1/3），且对FOUR为−0.005691（1/3）。因此CiteSeer对去模块的优势应严格限定为固定100轮终点，不能宣称跨checkpoint选择规则的稳定增益。','',
'## 4. collab：仅报告已完成的相同种子，不冒充三种子总体','',
'五个对照的共同完整种子当前只有seed0。以下全是seed0，而非SOC三种子均值与单种子对照相减。','',
'| 方法 | seed0 Hits@50 | seed0 Hits@10 | seed0 global-pool MRR |','|---|---:|---:|---:|']
for arm in ARMS:
 r=next(r for r in f if r['dataset']=='collab' and r['arm']==arm and r['seed']==0);lines.append('| %s | %.6f | %.6f | %.6f |'%(arm,r['hits50'],r['hits10'],r['global_pool_mrr']))
nc=pr(fp,'collab','NO_SOC','hits50');lines+=['',
'NO_SOC已完成的配对种子为%s：SOC−NO_SOC的Hits@50为%s，胜出%d/%d。'%(nc['paired_seeds'],nc['per_seed_delta'],nc['wins'],nc['n']),
'目前collab主指标不支持SOC新增分支；其他臂大部分还只有一个完整种子，不能提前宣布最终结论。保留原训练队列，不因中途正负结果变更设置。','',
'## 5. 是否符合预期，以及怎样快速收敛','',
'**符合的部分：** 长预算下完整系统有外部竞争力；本批Cora/CiteSeer对去SOC出现局部正差，SOC不是只能以外部比较来支撑的空白组件。按用户接受条件，足以保留研究/方法设计的局部价值。',
'**尚未符合的部分：** 尚不足以把新增二阶SOC写成跨数据集、独立且不可替代的统一机制。Cora容量控制、PubMed去模块、CiteSeer普通四矩MLP以及collab初步主指标都限制这种强说法。',
'**建议保持当前批次完成，然后收敛表述，而不马上优化L2或开发SOC救援变体。** L3仍可围绕原始背景校正语义对比作为核心；SOC作为有范围的二阶补充，普通二阶MLP/离散度控制如实作为竞争解释。是否将二阶SOC升级为最终主模型，待完整collab和全部配对证据后决定，不按各数据集事后挑最有利控制拼成新方案。',
'本分析没有生成新训练计划、访问test、画图或修改论文。阶段性判断与数据快照保留；终局结论等待60/60。']
(O/'阶段性结果分析.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(json.dumps(dict(report=str(O/'阶段性结果分析.md'),fixed_primary=[r for r in fp if r['metric']==primary(r['dataset'])],best_primary=[r for r in bp if r['dataset']!='collab' and r['metric']=='mrr'],secondary_no_soc=[r for r in fp if r['dataset']!='collab' and r['control']=='NO_SOC' and r['metric']!='mrr']),ensure_ascii=False))
