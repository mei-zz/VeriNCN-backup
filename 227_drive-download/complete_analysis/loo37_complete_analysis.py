"""Offline review of all243 completed fits. No inference or training."""
import csv,json,statistics,hashlib,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,'E:/Z');import loo37_server as h
A=h.A;D=A/'complete_analysis';D.mkdir(exist_ok=True)
NAMES=['SIGNED_REDUNDANCY','SHARED_COMPENSATION','DIRECTIONAL_LEVERAGE','MATCHED_REPLACEMENT','PROVENANCE_INFLUENCE','CROSS_SELF_CANCELLATION','TAYLOR_REMAINDER','ROLE_COALITION','PAIR_SYNERGY','EGO_INFLUENCE']
DS=['cora','pubmed','citeseer'];M=['mrr','hits10','hits20','ce','auc','ap']
def write(p,d):p.write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding='utf-8')
def csvout(name,rows):
 with (D/name).open('w',newline='',encoding='utf-8-sig') as z:w=csv.DictWriter(z,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def loadcsv(name):return list(csv.DictReader((A/'reports'/name).open(encoding='utf-8')))
def metric(ps,ns):
 ps=ps.astype(np.float64);ns=ns.astype(np.float64);rank=1+.5*((ns>ps[:,None]).sum(1)+(ns>=ps[:,None]).sum(1));scores=np.r_[ps,ns.ravel()];labels=np.r_[np.ones(len(ps)),np.zeros(ns.size)];order=np.argsort(-scores,kind='mergesort');ss=scores[order];yy=labels[order];ends=np.r_[np.flatnonzero(ss[:-1]!=ss[1:]),len(ss)-1];tp=np.cumsum(yy)[ends];fp=ends+1-tp;ap=np.sum(np.diff(np.r_[0.,tp])/len(ps)*tp/(ends+1));pg=np.diff(np.r_[0.,tp]);ng=np.diff(np.r_[0.,fp]);auc=np.sum(pg*(ns.size-fp+.5*ng))/(len(ps)*ns.size)
 return dict(mrr=float((1/rank).mean()),hits10=float((rank<=10).mean()),hits20=float((rank<=20).mean()),ce=float((np.logaddexp(0,scores)-labels*scores).mean()),auc=float(auc),ap=float(ap))
def main():
 bundle=json.loads((A/'reports/ALL_RESULTS_AND_REFERENCES.json').read_text(encoding='utf-8'));rr=bundle['results'];refs=bundle['references'];assert len(rr)==243 and len(refs)==27;assert all(z['state']=='COMPLETE' and z['epochs']==100 and len(z['trace'])==100 and not z['test_opened'] for z in rr)
 means=loadcsv('ALL_MEAN_SD.csv');paired=loadcsv('PAIRED_CONTRASTS.csv');tails=loadcsv('TAIL50_100_PAIRED.csv');classes=loadcsv('CLASS_CE.csv');allby={(z['dataset'],z['arm'],z['seed']):z for z in rr+refs}
 mean=lambda ds,arm,m:float(next(z[m] for z in means if z['dataset']==ds and z['arm']==arm))
 contrast=lambda ds,arm,m,ctrl,tail=False:next(z for z in (tails if tail else paired) if (z['dataset'],z['candidate'],z['metric'],z['control'])==(ds,arm,m,ctrl))
 integrity=json.loads((A/'COMPLETION_INTEGRITY.json').read_text(encoding='utf-8'));maxerr={m:0. for m in M};cohorts={};replay=[]
 assert len(list((A/'results').glob('*/*/seed[0-2]/epoch100.pt.gz')))==243
 for r in rr:
  ds=r['dataset'];s=r['seed'];a=r['arm'];ref=allby[(ds,'LOO_INFLUENCE',s)];assert r['input_hashes']==ref['input_hashes']==integrity['datasets'][ds]['input_hashes'];assert [z['negative_hash'] for z in r['trace']]==[z['negative_hash'] for z in ref['trace']];assert r['parameter_audit']['new_supplement_parameters']==33
  key=ds+'_seed'+str(s);initial=r['parameter_audit']['initial_full_host_hash'];assert cohorts.setdefault(key,initial)==initial
  with np.load(A/'results'/ds/a/('seed%d'%s)/'validation_epoch100.npz') as z:ps=z['positive'];ns=z['negative']
  assert ns.shape==(len(ps),20);got=metric(ps,ns);diff={m:abs(got[m]-r['validation']['100'][m]) for m in M};assert max(diff.values())<1e-9,(ds,a,s,diff)
  for m in M:maxerr[m]=max(maxerr[m],diff[m])
  replay.append(dict(dataset=ds,arm=a,seed=s,**got))
 integrity.update(local_weights=243,local_scores=len(list((A/'results').glob('*/*/seed[0-2]/validation_epoch*.npz'))),local_probes=len(list((A/'results').glob('*/*/seed[0-2]/branch_probe_epoch*.npz'))),all_final_scores_replayed=True,max_metric_replay_error=maxerr,paired_initial_host_cohorts=cohorts,all100_negative_sequences_match_oldLOO=True,validation_negatives_per_positive=20)
 write(D/'FINAL_INTEGRITY.json',integrity);csvout('FINAL_SCORE_REPLAY.csv',replay)
 # Existing external references are context, not proof of a new branch's isolated contribution.
 ext=[];extpaired=[]
 for ds in DS:
  for arm in ['NCNC','BUDDY']:
   for s in range(3):
    z=json.loads((A.parent/'28_SOC_EXTERNAL_LONG100_20261020/results'/ds/arm/('seed%d'%s)/'result.json').read_text());assert z['epochs']==100 and z['input_hashes']==integrity['datasets'][ds]['input_hashes'];ext.append(dict(dataset=ds,arm=arm,seed=s,**z['validation']['100']))
 for ds in DS:
  for name in NAMES:
   for ctrl in ['NCNC','BUDDY']:
    for m in M:
     delta=[allby[(ds,name,s)]['validation']['100'][m]-next(z[m] for z in ext if (z['dataset'],z['arm'],z['seed'])==(ds,ctrl,s)) for s in range(3)];extpaired.append(dict(dataset=ds,candidate=name,control=ctrl,metric=m,delta=statistics.mean(delta),wins=sum(d<0 if m=='ce' else d>0 for d in delta),seed0=delta[0],seed1=delta[1],seed2=delta[2]))
 csvout('EXTERNAL100_PER_SEED.csv',ext);csvout('EXTERNAL100_PAIRED.csv',extpaired)
 focused=[('cora','ROLE_COALITION','ap'),('cora','MATCHED_REPLACEMENT','ap'),('cora','CROSS_SELF_CANCELLATION','ap'),('pubmed','DIRECTIONAL_LEVERAGE','mrr'),('pubmed','ROLE_COALITION','mrr'),('citeseer','EGO_INFLUENCE','ap'),('citeseer','TAYLOR_REMAINDER','mrr'),('citeseer','TAYLOR_REMAINDER','auc'),('citeseer','MATCHED_REPLACEMENT','mrr')];leadrows=[]
 for ds,name,m in focused:
  for z in paired:
   if (z['dataset'],z['candidate'],z['metric'])==(ds,name,m):
    t=contrast(ds,name,m,z['control'],True);leadrows.append(dict(dataset=ds,candidate=name,metric=m,control=z['control'],mean=mean(ds,name,m),delta=float(z['delta']),wins=int(z['wins']),seed0=float(z['seed0']),seed1=float(z['seed1']),seed2=float(z['seed2']),tail_delta=float(t['delta']),tail_wins=int(t['wins'])))
 csvout('FOCUSED_LEADS_WITH_TAIL.csv',leadrows);write(D/'FOCUSED_LEADS_WITH_TAIL.json',leadrows)
 lines=['# 十项LOO增强：完整100轮结果与研究方向判断','','全部243/243次训练完成：10候选、10对应机制对照、7通用对照，三个数据集、三个配对种子，固定100轮。另复用27份旧LOO/原模型/容量对照记录。本轮无OOM；GPU训练进程已退出。243个最终检查点、2673份验证scores和2673份分支探针已备份本地。所有最终六指标从保存scores重算一致，100轮负采样序列及输入哈希与旧LOO一致。','','## 先给判断','','有值得继续保留的LOO增强线索，优先 **ROLE_COALITION（角色群删）/Cora AP**。它在第100轮对旧LOO三个种子均有提升，对同容量重复LOO、普通响应统计和同规模随机分组均值也为正，50–100轮尾段仍保留这些平均增量。它比上一轮单邻居极值LOO提供了更明确的同端非加性群响应定义，可支撑一条待进一步整理的机制叙事。','','次级保留CiteSeer的EGO_INFLUENCE/AP、TAYLOR_REMAINDER/MRR与AUC，以及PubMed的DIRECTIONAL_LEVERAGE/MRR；这些各有重要边界，见下文。没有必要把10项全部写成创新，也没有依据把整个LOO方向判为失败。当前最合适的表述是限定指标/数据集上的探索性增益。','','## 协议与指标含义','','本表为既有FINAL **validation**，不是test。每个正候选配20个预设负候选，MRR/Hits不是全图排序；AP/AUC按该候选总体统一汇总，AP依赖1:20的类比例。100轮指从初始化训练预算；没有按验证最优epoch替换固定100终点。50/60/70/80/90/100六点的每种子均值另列，不当成六个独立种子。三seed在同一划分上重复，不冒充新划分复验。','','原L3与旧LOO定义均保留，每项额外33参数（总新增1847 over NCNC），同容量比较均有相同旧LOO底座。主网络联合训练，因此即使新特征在某候选为零，整网权重或新增头偏置仍可能改变该候选分数；不能把总体提升全部归因于特征非零子群。','','## 全部候选主指标MRR与AP（三种子均值）','','|模型|Cora MRR|Cora AP|PubMed MRR|PubMed AP|CiteSeer MRR|CiteSeer AP|','|---|---:|---:|---:|---:|---:|---:|']
 for name in ['NO_SOC','CAPACITY','LOO_INFLUENCE','LOO_DUP','RESPONSE_GENERIC','GEOMETRY_GENERIC','RAW_FOUR']+NAMES:lines.append('|'+name+'|'+'|'.join('%.6f'%mean(ds,name,m) for ds in DS for m in ['mrr','ap'])+'|')
 lines+=['','## 优先候选：ROLE_COALITION','','定义：在每个端点的候选遮蔽邻域内，把邻居分为共同与独占角色；只对大小≥2且小于整个端点邻域的proper组计算整体删除响应与单删响应和之差的绝对值，再对两端平均。它描述语义均值归一化带来的同端非加性，不能称跨端因果协同。','','Cora AP=0.797613；对旧LOO+0.001532，逐种子+0.001943/+0.001982/+0.000672，3/3；对容量对照+0.004759，3/3。对LOO_DUP+0.002193（3/3）、RESPONSE_GENERIC+0.002055（2/3）、ROLE_RANDOM+0.000563（2/3）。尾段对应增量+0.002272/+0.000915/+0.000855/+0.000660，均值方向全部保留。AP比MRR更支持这条增强；Cora MRR=0.870791，低于旧LOO0.871824和容量0.873714。','','覆盖限制：proper角色群在Cora仅占2.68%的唯一验证候选，角色随机组实际改变特征的比例2.41%；PubMed/CiteSeer覆盖分别1.62%/1.76%。共同见证≥2仅约0.65%–0.70%。因此更适合写“稀有角色群的语义非加性补充”，不能写普遍高阶关系已被证明。PubMed MRR虽高于旧LOO+0.000995（3/3），仍低于原模型−0.000857和容量−0.001034；CiteSeer也无普遍优势。','','## 次级保留信号','','### CiteSeer EGO_INFLUENCE：AP增强较大，跨训练尾段的基线优势不稳定','','AP=0.861282；对旧LOO+0.005245（3/3），对RESPONSE_GENERIC+0.006985（3/3），对对应响应置换+0.005064（2/3），对旧EGO+0.001724（2/3）。尾段对旧LOO+0.004753（3/3）、普通响应+0.003304（3/3）、置换+0.004271（2/3），保留。','','但是，对原模型和容量的最终AP只有+0.001542/+0.001339（各2/3），尾段变成−0.002469/−0.001825；纯几何通用对照的CiteSeer AP=0.862051，还高于本候选。MRR=0.916139低于容量0.917116。故保留为AP专向响应拓扑线索，不升级为整体更强的L3。EGO有诱导边覆盖42.22%，实际响应置换改变29.98%的唯一验证候选。','','### CiteSeer TAYLOR_REMAINDER：MRR提升与强控制比较较好，但旧LOO差异由单seed主导','','MRR=0.919754；对原模型+0.005207（3/3）、容量+0.002638（2/3）、LOO_DUP+0.009527（3/3）、RESPONSE_GENERIC+0.007246（3/3）、打乱+0.003879（3/3）、线性项+0.008597（3/3）。但对旧LOO平均+0.004341，逐种子−0.000949/−0.001872/+0.015844，仅1/3正；尾段对旧LOO也仅1/3。不能把这个平均值写成三个种子稳定升级。','','AUC=0.984208；比旧LOO+0.000444（2/3）、打乱+0.000691（3/3）、线性+0.001498（2/3），但略低于容量0.984245。RAW_FOUR普通四项模型的CiteSeer MRR=0.922626高于所有新候选。Taylor余量在度1端点等于原侧分数贡献，并非都代表复杂协同；约72.66%的唯一验证候选至少一个端点度≤1。保留为可解释的非线性余量方案，避免声称已胜过所有简单特征。','','### PubMed DIRECTIONAL_LEVERAGE：固定终点MRR正向，但机制增量较小','','MRR=0.953464；比旧LOO+0.002510（3/3）、原模型+0.000658（3/3）、容量+0.000481（2/3）、LOO_DUP+0.001722（3/3）、RESPONSE_GENERIC+0.001802（3/3）、几何对照+0.002552（2/3）。但对对应打乱仅+0.000200（2/3）；尾段对打乱为−0.000351（0/3），对容量−0.000060。DEGREE_COHERENCE通用模型的MRR=0.953537也略高。保留固定100轮MRR效果，解释为结构归一化候选，机制暂不充分。','','### MATCHED_REPLACEMENT：较直观的跨数据集线索，效应仍小','','Cora AP=0.797119，对旧LOO+0.001038（2/3）、容量+0.004265（3/3）、随机替换+0.000585（2/3），尾段三个均值方向保留。CiteSeer MRR=0.917214，对旧LOO+0.001801（2/3）、随机替换+0.004555（2/3），但对容量仅+0.000098（1/3），原模型尾段差异转负。PubMed MRR=0.952045高于旧LOO，低于原模型/容量。替换覆盖接近100%，约97.85%–99.89%的替换事件保持原训练度桶，匹配是近似的，不是严格属性相等。可作为次级备选，不宜同时扩展多个参数变体。','','## 逐候选保留判断','','|候选|判断|理由|','|---|---|---|','|SIGNED_REDUNDANCY|低优先级|主要是CE局部变化；打乱和简单对照可达到相当表现|','|SHARED_COMPENSATION|低优先级观察|PubMed MRR比旧LOO+0.000572，原模型/容量更强；共同身份置换有效覆盖稀少|','|DIRECTIONAL_LEVERAGE|保留PubMed固定100轮线索|MRR对主要对照正向，打乱差距小、尾段不支持机制独占性|','|MATCHED_REPLACEMENT|次级保留|Cora AP与CiteSeer MRR有正向，容量与跨预算稳定性不完全支持|','|PROVENANCE_INFLUENCE|低优先级|局部CE改善；MRR/AP未提供明确升级，普通一致性特征已很强|','|CROSS_SELF_CANCELLATION|保留Cora AP记录|终点对打乱和四项输入正向，尾段对通用响应/重复LOO转负|','|TAYLOR_REMAINDER|保留CiteSeer线索|对多项同容量对照有MRR/AUC收益，但旧LOO差异由seed2主导，有低度退化|','|ROLE_COALITION|本轮首选|Cora AP逐seed与尾段、同容量及随机群对照均有正向证据，限定稀有角色群|','|PAIR_SYNERGY|低优先级|CiteSeer MRR高于旧LOO，但与随机配对几乎完全相同；不能归因强见证选取|','|EGO_INFLUENCE|次级保留AP方向|CiteSeer AP增量较大，尾段胜旧LOO/对应置换；仍未胜简单几何及原模型尾段|']
 lines+=['','## 现有现代外部基线：相同100轮与候选总体','','复用archive28已有NCNC/BUDDY100轮、同seed和输入哈希记录，未重新训练或打开test。以下为系统级比较，不能单独证明新增LOO分支必要；100epoch也不代表相同计算量或官方最优调参。','','|数据集|模型|MRR|AP|AUC|CE|Hits@10|Hits@20|','|---|---|---:|---:|---:|---:|---:|---:|']
 for ds,selected in [('cora','ROLE_COALITION'),('pubmed','DIRECTIONAL_LEVERAGE'),('citeseer','TAYLOR_REMAINDER'),('citeseer','EGO_INFLUENCE')]:
  for name in ['NCNC','BUDDY',selected]:
   vals={m:statistics.mean(z[m] for z in ext if z['dataset']==ds and z['arm']==name) for m in M} if name in ['NCNC','BUDDY'] else {m:mean(ds,name,m) for m in M};lines.append('|%s|%s|%s|'%(ds,name,'|'.join('%.6f'%vals[m] for m in ['mrr','ap','auc','ce','hits10','hits20'])))
 lines+=['','这些系统的MRR/AP整体高于本地复现的NCNC/BUDDY，能够保留论文外部竞争力线索。BUDDY在Cora/CiteSeer的CE更低，不能只列排名优势而隐藏校准/损失差异。外部全部逐seed六指标与10候选对两基线的配对差异已另存EXTERNAL100_PER_SEED.csv和EXTERNAL100_PAIRED.csv。','','## 全部10候选的六指标','','|数据集|候选|MRR|Hits@10|Hits@20|CE↓|AUC|AP|','|---|---|---:|---:|---:|---:|---:|---:|']
 for ds in DS:
  for name in NAMES:lines.append('|%s|%s|%s|'%(ds,name,'|'.join('%.6f'%mean(ds,name,m) for m in M)))
 lines+=['','## 重点线索逐种子对照与尾段','','|数据集/候选/指标|对照|100轮均值差|胜数|seed0差|seed1差|seed2差|50–100尾段差|尾段胜数|','|---|---|---:|---:|---:|---:|---:|---:|---:|']
 for z in leadrows:lines.append('|%s/%s/%s|%s|%+.6f|%d/3|%+.6f|%+.6f|%+.6f|%+.6f|%d/3|'%(z['dataset'],z['candidate'],z['metric'],z['control'],z['delta'],z['wins'],z['seed0'],z['seed1'],z['seed2'],z['tail_delta'],z['tail_wins']))
 oldclasses=list(csv.DictReader((A.parent/'36_L3_TEN_CANDIDATES100_20261021/reports/CLASS_CE.csv').open(encoding='utf-8')));ccrows=[]
 lines+=['','## 正负类损失与开销','','|数据集/候选|正类CE|负类CE|旧LOO正类CE|旧LOO负类CE|','|---|---:|---:|---:|---:|']
 for ds,name in [('cora','ROLE_COALITION'),('citeseer','EGO_INFLUENCE'),('citeseer','TAYLOR_REMAINDER'),('pubmed','DIRECTIONAL_LEVERAGE')]:
  vals=[statistics.mean(float(z[m]) for z in classes if z['dataset']==ds and z['arm']==name) for m in ['positive_ce','negative_ce']]+[statistics.mean(float(z[m]) for z in oldclasses if z['dataset']==ds and z['arm']=='LOO_INFLUENCE') for m in ['positive_ce','negative_ce']];lines.append('|%s/%s|%s|'%(ds,name,'|'.join('%.6f'%v for v in vals)));ccrows.append(dict(dataset=ds,candidate=name,positive_ce=vals[0],negative_ce=vals[1],old_loo_positive_ce=vals[2],old_loo_negative_ce=vals[3]))
 csvout('FOCUSED_CLASS_CE.csv',ccrows)
 lines+=['','ROLE/AP改善没有同时降低总体CE：正类CE基本不变，负类CE略增。Taylor余量的CiteSeer正类CE改善更明显，同时负类CE上升。排序增益与概率损失/校准要分别陈述，不能把AP/MRR上升写成全部预测质量提高。','','|数据集|新特征预处理秒数|本轮100轮单任务平均秒数|','|---|---:|---:|']
 for ds in DS:
  ready=json.loads((A/'cache'/ds/'READY.json').read_text());lines.append('|%s|%.1f|%.1f|'%(ds,ready['seconds'],statistics.mean(z['seconds'] for z in rr if z['dataset']==ds)))
 lines+=['','训练时间来自实际五worker并发下各任务墙钟，包含评估，不是独占GPU公平效率基准；增加头仅33参数，CPU特征预处理/缓存成本仍须报告。']
 lines+=['','## 后续如何收敛','','如果只保留一条推进线，建议围绕ROLE_COALITION整理LOO的“单见证响应→角色群非加性”定义与证据，主张限定为Cora/AP补充，不把简单的集中度、Taylor或空间相关工具宣称为原创。稀有群覆盖和随机同规模群的差距需要如实写入。若进一步实验，应先冻结一个候选，并补它对原LOO的必要性/组合消融、增益作用的子群与成本；本次只分析，不自动启动新训练。','','EGO_INFLUENCE和TAYLOR_REMAINDER保存为两个各有不同指标优势的备选；DIRECTIONAL_LEVERAGE保留PubMed终点结果。不要把不同数据集各自最好的候选拼成一个已冻结模型，也不要再并行展开10个新的变体。现有三个候选在模型结构上都只是小残差特征头；更复杂的公式或更多模型不等于更强的新颖性。以对照后的信息增量和清晰适用范围讲故事更稳妥。','','新颖性仍按NOVELTY_AUDIT.md：NORA的删除影响、JuryGCN的jackknife、MAGE的交互归因、PREM-SEAL的多扰动LP均是近邻先例。当前差异是固定候选遮蔽语义分数的精确邻居响应及特定角色/组织统计进入预测；没有证明全球首次，也没有证明真实因果。十候选在重复使用的validation上筛选，有选择偏差，不冒充新盲测。','','## 文件索引','','完整原始逐seed六指标：reports/ALL_PER_SEED.csv；各模型均值标准差：reports/ALL_MEAN_SD.csv；全部机制/通用对照：reports/PAIRED_CONTRASTS.csv；尾段：reports/TAIL50_100_PAIRED.csv；正负CE：reports/CLASS_CE.csv；本报告重点数值：complete_analysis/FOCUSED_LEADS_WITH_TAIL.csv；外部比较：complete_analysis/EXTERNAL100_PAIRED.csv；数值重算及完整性：complete_analysis/FINAL_INTEGRITY.json；全部权重、分数与探针：results/。本轮未新训练、未访问test、未画图、未改论文或历史定义。']
 (D/'LOO十项增强完整结果与方向判断.md').write_text('\n'.join(lines),encoding='utf-8');write(D/'C2C_FINAL_REVIEW.json',dict(status='EXECUTED',task='L3_LOO_TEN100_20261021_CLOSEOUT',workspace='DCDLP-main',completed=243,epochs=100,performance_status='SCOPED_EXPLORATORY_GAINS',priority='ROLE_COALITION_CORA_AP',secondary=['EGO_INFLUENCE_CITESEER_AP','TAYLOR_REMAINDER_CITESEER_MRR_AUC','DIRECTIONAL_LEVERAGE_PUBMED_FIXED100_MRR'],mechanism_status='PARTIAL_CONTROL_SUPPORT_NOT_UNIVERSAL',novelty='NOT_CONFIRMED',test_opened=False,new_training=False,new_plots=False,manuscript_modified=False,next_step='USER_RESEARCH_DECISION'))
 print(json.dumps(dict(state='COMPLETE_ANALYZED',report=str(D/'LOO十项增强完整结果与方向判断.md'),replay_max_errors=maxerr,weights=243,scores=integrity['local_scores'],probes=integrity['local_probes'],external_references=len(ext),test_opened=False)))
if __name__=='__main__':main()
