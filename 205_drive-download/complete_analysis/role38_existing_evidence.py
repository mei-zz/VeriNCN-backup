"""Inventory and analysis of existing ROLE runs; no repeated experiment."""
import csv,json,statistics,sys
from pathlib import Path
sys.path.insert(0,'E:/Z');import role38_server as h
A=h.A;A.mkdir(parents=True,exist_ok=True);OLD=A.parent/'37_L3_LOO_TEN100_20261021';METRICS=['mrr','hits10','hits20','ce','auc','ap'];DS=['cora','pubmed','citeseer']
bundle=json.loads((OLD/'reports/ALL_RESULTS_AND_REFERENCES.json').read_text(encoding='utf-8'));records=bundle['results']+bundle['references'];selected=['ROLE_COALITION','ROLE_RANDOM','LOO_INFLUENCE','LOO_DUP','RESPONSE_GENERIC','DEGREE_COHERENCE','GEOMETRY_GENERIC','RAW_FOUR','NO_SOC','CAPACITY'];old=[z for z in records if z['arm'] in selected];assert len(old)==90
external=[]
for ds in DS:
 for arm in ['NCNC','BUDDY']:
  for s in range(3):
   z=json.loads((A.parent/'28_SOC_EXTERNAL_LONG100_20261020/results'/ds/arm/('seed%d'%s)/'result.json').read_text());ref=next(x for x in old if x['dataset']==ds and x['arm']=='ROLE_COALITION' and x['seed']==s);assert z['input_hashes']==ref['input_hashes'];external.append(z)
means=[];paired=[];rows=[]
for z in old+external:rows.append(dict(dataset=z['dataset'],arm=z['arm'],seed=z['seed'],**z['validation']['100']))
for ds in DS:
 for arm in selected+['NCNC','BUDDY']:
  rr=[z for z in rows if z['dataset']==ds and z['arm']==arm];means.append(dict(dataset=ds,arm=arm,**{m:statistics.mean(z[m] for z in rr) for m in METRICS},**{m+'_sd':statistics.stdev(z[m] for z in rr) for m in METRICS}))
 aa={z['seed']:z for z in old if z['dataset']==ds and z['arm']=='ROLE_COALITION'}
 for ctrl in selected[1:]+['NCNC','BUDDY']:
  bb={z['seed']:z for z in old+external if z['dataset']==ds and z['arm']==ctrl}
  for m in METRICS:
   delta=[aa[s]['validation']['100'][m]-bb[s]['validation']['100'][m] for s in range(3)];tail=[statistics.mean(aa[s]['validation'][str(e)][m]-bb[s]['validation'][str(e)][m] for e in range(50,101,10)) for s in range(3)];paired.append(dict(dataset=ds,control=ctrl,metric=m,delta=statistics.mean(delta),wins=sum(x<0 if m=='ce' else x>0 for x in delta),seed0=delta[0],seed1=delta[1],seed2=delta[2],tail_delta=statistics.mean(tail),tail_wins=sum(x<0 if m=='ce' else x>0 for x in tail)))
def csvout(name,data):
 with (A/name).open('w',newline='',encoding='utf-8-sig') as z:w=csv.DictWriter(z,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
csvout('REUSED_ALL_PER_SEED.csv',rows);csvout('REUSED_ALL_MEAN_SD.csv',means);csvout('REUSED_ROLE_PAIRED.csv',paired)
lines=['# ROLE_COALITION聚焦验证：现有证据与补充清单','','## 当前可直接判断的结论','','已有数据支持保留ROLE_COALITION为Cora/AP限定的语义响应增强。现有100轮validation系统指标在三个数据集的MRR/AP均高于本地NCNC/BUDDY复现，但相对原L3主模型的额外收益集中在Cora/AP。外部系统优势不能替代分支内部增量证据。','','目前不能判断“非加性项本身必要”，因为缺少同角色群的单删响应聚合与群大小对照。新任务只补这两个控制，不重复已有完整ROLE或外部基线。指标均存在的比较已直接复用，18份补充结果结束后才形成最终机制结论。','','## 已有固定100轮对比：同一ROLE配置用于全部数据集','','以下都是既有validation，每个正样本20个预设负候选，三个配对seed0/1/2；不是全图排序或新test。NCNC/BUDDY输入哈希完全匹配，均固定100轮；相同epoch不等于相同计算量，也不是照搬原论文官方最优指标。','','|数据集|模型|MRR|AP|AUC|CE↓|Hits@10|Hits@20|','|---|---|---:|---:|---:|---:|---:|---:|']
for ds in DS:
 for arm in ['NCNC','BUDDY','NO_SOC','CAPACITY','LOO_INFLUENCE','ROLE_COALITION']:
  z=next(z for z in means if z['dataset']==ds and z['arm']==arm);lines.append('|%s|%s|%s|'%(ds,arm,'|'.join('%.6f'%z[m] for m in ['mrr','ap','auc','ce','hits10','hits20'])))
lines+=['','NO_SOC是保留原L3的强主模型，并非去掉所有语义信息。ROLE在PubMed与CiteSeer对NO_SOC的AP均下降；Cora/AP提升不能扩写成跨数据集全面提升。','','## 全数据集ROLE配对证据','','|数据集|指标|对照|ROLE−对照|胜数|50–100尾段差|尾段胜数|','|---|---|---|---:|---:|---:|---:|']
for ds in DS:
 for m in ['mrr','ap']:
  for ctrl in ['LOO_INFLUENCE','ROLE_RANDOM','NO_SOC','CAPACITY','NCNC','BUDDY']:
   z=next(z for z in paired if (z['dataset'],z['metric'],z['control'])==(ds,m,ctrl));lines.append('|%s|%s|%s|%+.6f|%d/3|%+.6f|%d/3|'%(ds,m,ctrl,z['delta'],z['wins'],z['tail_delta'],z['tail_wins']))
lines+=['','## 消融覆盖盘点','','|问题|现有证据|本轮动作|','|---|---|---|','|仅增加参数是否足够|LOO_DUP、RESPONSE_GENERIC、CAPACITY均完成三数据集3seed100轮|直接复用|','|角色划分是否有信息|ROLE_RANDOM保持同规模群，已完成9份|直接复用|','|是否胜过原L3/旧LOO|NO_SOC、LOO_INFLUENCE等已完成|直接复用|','|局部群可用性与性能是否对应|冻结特征覆盖、Cora正/负覆盖与事后子群AP已有|直接复用，标注事后分析|','|非加性是否比同角色单删响应求和更好|没有完全匹配的ROLE_ADD_ONLY|补9份|','|是否只是群大小/出现条件|没有完全匹配的ROLE_SIZE_ONLY|补9份|','|NCNC/BUDDY跨数据集竞争力|同100轮18份外部结果已存在、输入一致|直接复用|','|LPFormer/ELPH/Link-MoE等旧结果|已有其他预算/宿主/数据集或test协议资料，不作为本轮固定100验证表的混合分数|保留历史记录，本轮不重跑或打开test|','|额外参数和缓存|新头33参数，固定两特征每候选8字节|直接给出|','|ROLE专属预处理开销|上一轮67/182/67秒为所有十特征联合预处理，不能归到ROLE|测同候选LOO-only与LOO+ROLE配对CPU耗时|','|新增头推理开销|暂无同设置孤立计时|测8192候选33参数头，不误称整个系统端到端耗时|']
lines+=['','## 补充协议','','新任务ROLE_COALITION_FOCUSED100_20261021：两控制×三数据集×三seed=18次；原L3、旧LOO、完整ROLE、参数、初始化、优化器、LR、batch、负采样与固定100轮终点全部对齐。新增仅控制特征；FULL_ROLE不重训。每正样本20个负候选的既有验证集合保持一致，不使用新test或新划分。','','ROLE_ADD_ONLY以同proper角色群的|sum Δ|取代|r_without_G−r+sum Δ|；ROLE_SIZE_ONLY使用同proper群log1p(size)。二者都保留群的出现条件，因而能质疑“只是角色可用性/单删强度”。前者仍经过abs与MLP，所谓additive只描述单删响应聚合，不能称整个模型线性。','','如果这两对照复现FULL收益：保留有用系统效果，收窄“非加性必要”的解释；若FULL在Cora/AP维持额外增益且尾段一致，可保留为有控制支持的范围化创新候选。无需所有数据集和指标都赢，也不因单项不利结果删除已有信号。','','## 成本说明的口径','','CPU基于完整既有validation候选，8线程、5个配对重复、交替顺序，排除JIT与图加载，比较数学等价的单删LOO统计与再加完整ROLE。仅报告此候选总体，不能推广为其他数据的全集代价。GPU仅测新增33参数头：8192候选、20次warmup、200次同步计时；不包括已有宿主、特征lookup与数据传输。训练墙钟来自多worker并发，仅作运行记录，不当作独占GPU公平效率排名。','','原L3与旧方法定义/历史记录保留。当前仍为补充实验阶段，不作图、不自动改论文。待服务器稳定后结束前台会话。']
(A/'EXISTING_EVIDENCE_AND_MISSING_CONTROLS.md').write_text('\n'.join(lines),encoding='utf-8');(A/'REUSE_INVENTORY.json').write_text(json.dumps(dict(existing_matched_internal_runs=90,existing_external_runs=18,new_fits=18,retrained_full=0,retrained_external=0,missing_controls=['ROLE_ADD_ONLY','ROLE_SIZE_ONLY'],test_opened=False),indent=2));print(json.dumps(dict(state='EXISTING_EVIDENCE_CONSOLIDATED',archive=str(A),reused_internal=90,reused_external=18,new_fits=18)))
