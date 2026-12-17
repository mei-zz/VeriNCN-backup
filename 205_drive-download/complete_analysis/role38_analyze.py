"""Completed focused ablation analysis. Reuse all prior runs; no inference."""
import json,csv,statistics,sys,shutil
from pathlib import Path
import numpy as np
sys.path.insert(0,'E:/Z');import role38_server as h
A=h.A;D=A/'complete_analysis';D.mkdir(exist_ok=True);DS=['cora','pubmed','citeseer'];M=['mrr','hits10','hits20','ce','auc','ap']
def write(p,z):p.write_text(json.dumps(z,indent=2,ensure_ascii=False),encoding='utf-8')
def csvout(name,rows):
 with (D/name).open('w',newline='',encoding='utf-8-sig') as z:w=csv.DictWriter(z,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def scores_metrics(ps,ns):
 ps=ps.astype(np.float64);ns=ns.astype(np.float64);rank=1+.5*((ns>ps[:,None]).sum(1)+(ns>=ps[:,None]).sum(1));s=np.r_[ps,ns.ravel()];y=np.r_[np.ones(len(ps)),np.zeros(ns.size)];order=np.argsort(-s,kind='mergesort');ss=s[order];ends=np.r_[np.flatnonzero(ss[1:]!=ss[:-1]),len(ss)-1];tp=np.cumsum(y[order])[ends];fp=ends+1-tp;pg=np.diff(np.r_[0.,tp]);ng=np.diff(np.r_[0.,fp]);return dict(mrr=float((1/rank).mean()),hits10=float((rank<=10).mean()),hits20=float((rank<=20).mean()),ce=float((np.logaddexp(0,s)-y*s).mean()),ap=float(np.sum(pg/len(ps)*tp/(ends+1))),auc=float(np.sum(pg*(ns.size-fp+.5*ng))/(len(ps)*ns.size)))
def main():
 b=json.loads((A/'reports/ALL_RESULTS.json').read_text());new=b['new_results'];old=b['reused_results'];ext=b['external_references'];assert len(new)==18 and len(old)==90 and len(ext)==18;allr=new+old+ext;index={(z['dataset'],z['arm'],z['seed']):z for z in allr};errors={m:0. for m in M};classes=[];replay=[]
 assert len(list((A/'results').glob('*/*/seed[0-2]/epoch100.pt.gz')))==18
 for z in new:
  ds=z['dataset'];arm=z['arm'];s=z['seed'];ref=index[(ds,'ROLE_COALITION',s)];assert z['epochs']==100 and z['state']=='COMPLETE' and not z['test_opened'];assert z['input_hashes']==ref['input_hashes'];assert [x['negative_hash'] for x in z['trace']]==[x['negative_hash'] for x in ref['trace']];assert z['parameter_audit']['initial_full_host_hash']==ref['parameter_audit']['initial_full_host_hash'];assert z['parameter_audit']['initial_new_head_hash']==ref['parameter_audit']['initial_new_head_hash'];assert z['parameter_audit']['total_parameters']==ref['parameter_audit']['total_parameters']
  with np.load(A/'results'/ds/arm/('seed%d'%s)/'validation_epoch100.npz') as f:ps=f['positive'];ns=f['negative']
  assert ns.shape==(len(ps),20);mm=scores_metrics(ps,ns);delta={m:abs(mm[m]-z['validation']['100'][m]) for m in M};assert max(delta.values())<1e-9
  for m in M:errors[m]=max(errors[m],delta[m])
  replay.append(dict(dataset=ds,arm=arm,seed=s,**mm));classes.append(dict(dataset=ds,arm=arm,seed=s,positive_ce=float(np.logaddexp(0,-ps.astype(np.float64)).mean()),negative_ce=float(np.logaddexp(0,ns.astype(np.float64)).mean())))
 status=json.loads((A/'LATEST_STATUS.json').read_text());integrity=dict(state='COMPLETE_ANALYZED',new_runs=18,reused_internal=90,reused_external=18,local_weights=18,local_scores=len(list((A/'results').glob('*/*/seed[0-2]/validation_epoch*.npz'))),local_probes=len(list((A/'results').glob('*/*/seed[0-2]/branch_probe_epoch*.npz'))),all_final_metrics_replayed=True,replay_max_errors=errors,all_100_negative_sequences_match_full=True,initial_host_and_new_head_hashes_match_full=True,parameters_match_full=True,test_opened=False,new_training=False)
 c=h.connect()
 try:
  remote=h.parent.old.remote(c,"""import pathlib,json,hashlib,subprocess
r=pathlib.Path('REMOTE');lock=json.loads((r/'SOURCE_FREEZE.json').read_text());assert all(hashlib.sha256((r/name).read_bytes()).hexdigest()==v for name,v in lock['files'].items());assert all(hashlib.sha256((r.parent/name).read_bytes()).hexdigest()==v for name,v in lock['parent_hashes'].items());st=json.loads((r/'STATUS.json').read_text());assert st['state']=='COMPLETE' and st['completed']==18
print(json.dumps(dict(status=st,sources_and_parents_match=True,oom_reports=[p.name for p in (r/'reports').glob('OOM_*.json')],gpu=subprocess.getoutput('nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader,nounits'),compute_processes=subprocess.getoutput('nvidia-smi --query-compute-apps=pid,process_name --format=csv,noheader'))))
""".replace('REMOTE',h.R))
 finally:c.close()
 integrity['remote']=remote;write(D/'FINAL_INTEGRITY.json',integrity);csvout('FINAL_SCORE_REPLAY.csv',replay);csvout('NEW_CONTROLS_CLASS_CE.csv',classes)
 means=list(csv.DictReader((A/'reports/ALL_MEAN_SD.csv').open()));value=lambda ds,arm,m:float(next(z[m] for z in means if z['dataset']==ds and z['arm']==arm));pairs=[]
 for ds in DS:
  for name in ['ROLE_COALITION','ROLE_SIZE_ONLY','ROLE_ADD_ONLY']:
   aa={s:index[(ds,name,s)] for s in range(3)}
   for ctrl in ['ROLE_COALITION','ROLE_SIZE_ONLY','ROLE_ADD_ONLY','LOO_INFLUENCE','LOO_DUP','RESPONSE_GENERIC','ROLE_RANDOM','NO_SOC','CAPACITY','RAW_FOUR','NCNC','BUDDY']:
    if ctrl==name:continue
    bb={s:index[(ds,ctrl,s)] for s in range(3)}
    for m in M:
     delta=[aa[s]['validation']['100'][m]-bb[s]['validation']['100'][m] for s in range(3)];tail=[statistics.mean(aa[s]['validation'][str(e)][m]-bb[s]['validation'][str(e)][m] for e in range(50,101,10)) for s in range(3)];pairs.append(dict(dataset=ds,candidate=name,control=ctrl,metric=m,delta=statistics.mean(delta),wins=sum(x<0 if m=='ce' else x>0 for x in delta),seed0=delta[0],seed1=delta[1],seed2=delta[2],tail_delta=statistics.mean(tail),tail_wins=sum(x<0 if m=='ce' else x>0 for x in tail)))
 csvout('ALL_FOCUSED_PAIRED_WITH_TAIL.csv',pairs)
 lines=['# ROLE聚焦消融：完整结果与创新点最终判断','','## 当前判断','','18/18次缺失消融全部完成100轮；复用90份内部匹配记录和18份NCNC/BUDDY100轮记录。18个新权重、198份验证scores、198份分支探针已备份；六指标从最终scores独立重算一致。源码/父源码、初始化、参数量、输入及100轮负采样序列核对通过。服务器GPU空闲，本轮无OOM。','','**保留完整ROLE在Cora/AP的观测增益，但不建议把“角色群语义非加性是额外增益的必要来源”作为已成立的L3核心创新。** 完整ROLE确实优于同角色单删求和，但最关键的仅群大小对照已达到更高Cora AP；CiteSeer上大小对照的MRR和AP三个种子全部更高。它证明有用的角色拓扑信息值得保留，同时使复杂语义非加性解释缺乏充分独立支持。','','这不推翻原L3既有证据，也不要求删除ROLE正向结果。更准确的状态是：ROLE有范围明确的性能信号，非加性必要性未建立，SIZE是强经典结构对照。不能因SIZE更好就把群大小直接更名为新语义创新。','','## 主结果：固定100轮三种子均值','','|数据集|模型|MRR|AP|AUC|CE↓|Hits@10|Hits@20|','|---|---|---:|---:|---:|---:|---:|---:|']
 for ds in DS:
  for arm in ['ROLE_COALITION','ROLE_ADD_ONLY','ROLE_SIZE_ONLY','ROLE_RANDOM','LOO_INFLUENCE','NO_SOC','CAPACITY']:
   lines.append('|%s|%s|%s|'%(ds,arm,'|'.join('%.6f'%value(ds,arm,m) for m in ['mrr','ap','auc','ce','hits10','hits20'])))
 lines+=['','ROLE_COALITION保持原冻结定义；ROLE_ADD_ONLY把proper角色组的非加性项换成单删响应绝对和；ROLE_SIZE_ONLY只保留同proper组的log1p(size)。三者同参数、同初始化、同可用群条件、同优化预算，头均33参数。大小控制不是少训练或增加容量得到的优势。','','## Cora：原先最强AP线索的决定性比较','','完整ROLE AP=0.797613，单删求和=0.795621，仅群大小=0.798701，旧LOO=0.796081。','','完整ROLE对单删求和AP+0.001992（3/3），50–100尾段+0.002373（3/3）；说明它相对该特定语义聚合方式有优势。但完整ROLE对大小AP−0.001088（仅1/3正），尾段−0.000025（1/3正）；大小特征可以复现并在固定终点超过这条正向AP信号。','','完整ROLE对大小的MRR−0.001621（1/3），CE+0.006983且三个种子都更差。ROLE的复杂响应没有显示出优于简单群大小的一致增量。','','大小控制自身对旧LOO AP+0.002620（3/3）、对原L3主模型+0.006858（3/3）、对容量+0.005847（3/3），尾段均保留；它是可保留的实用组件线索。其Cora MRR仍低于容量−0.001302，不能升级为全面优势。','','## PubMed：局部对照优势仍不能构成L3升级','','完整ROLE MRR=0.951949，高于大小0.951137，三个种子均正（+0.000811），AP也高于大小+0.001956（2/3）。但完整ROLE AP=0.903794低于单删求和0.904804，亦低于随机群0.905440、旧LOO0.906240和原L3主模型0.906277。完整ROLE MRR低于原L3主模型0.952806和容量0.952983。','','因此保留“完整ROLE胜大小控制的PubMed局部MRR/AP”这一事实，不能把它写成超过原模型的有效升级。','','## CiteSeer：大小特征给出更强反证','','完整ROLE MRR/AP=0.913305/0.853569，仅群大小=0.920910/0.860439。大小对完整ROLE MRR+0.007605（3/3）、AP+0.006869（3/3），尾段两指标均正；这是比单个seed波动更清楚的对照结果。','','大小对旧LOO MRR+0.005497（3/3）、AP+0.004403（3/3）；对原L3主模型MRR+0.006363（2/3）、AP+0.000699（1/3）。对容量MRR+0.003794（2/3）、AP+0.000496（2/3）。但普通RAW_FOUR的MRR0.922626高于大小0.920910；大小AP对原模型/容量的尾段均转负。仍应按指标与预算限定其价值。','','完整ROLE的CiteSeer CE低于大小（0.186260 vs0.192632），所以不是大小在所有指标都赢；排序/AP指标与损失应分开报告。','','## 为什么大小对照不构成新的语义创新','','令候选遮蔽后的端点度为k_u,k_v，共同邻居数为c。角色组大小完全由以下三个经典拓扑量决定：共同组大小c，u独占组k_u−c，v独占组k_v−c。','','定义E(n,k)=1[2≤n<k]，两维大小特征精确写成：','','S_common=0.5·(E(c,k_u)+E(c,k_v))·log(1+c)','','S_exclusive=0.5·[E(k_u−c,k_u)log(1+k_u−c)+E(k_v−c,k_v)log(1+k_v−c)]','','所以大小控制不读取节点属性，不计算单删/群删语义分数，只是端点度与共同邻居数量的条件变换。这说明原ROLE的收益至少还存在经典角色拓扑统计的竞争解释。不能声称全部效果已经被数学证明“只来自大小”，因为局部对照仍有差异；但现有性能证据不足以确认复杂语义非加性不可替代。','','## 外部基线：同一完整ROLE系统跨数据集比较','','|数据集|模型|MRR|AP|AUC|CE↓|','|---|---|---:|---:|---:|---:|']
 for ds in DS:
  for arm in ['NCNC','BUDDY','ROLE_COALITION','ROLE_SIZE_ONLY']:
   lines.append('|%s|%s|%s|'%(ds,arm,'|'.join('%.6f'%value(ds,arm,m) for m in ['mrr','ap','auc','ce'])))
 lines+=['','完整ROLE系统和大小控制系统在三个数据集的MRR/AP都高于这批本地复现的NCNC/BUDDY。这支持完整论文系统的竞争力，但原L3主模型已经具备相当优势，不能把全部外部差距归给ROLE的新模块。BUDDY在Cora/CiteSeer的CE更低；这些不利指标同样保留。外部输入/候选一致、均固定100轮，不代表相同计算量或原论文官方最优值。ELPH/LPFormer/Link-MoE等其他历史协议结果未混入本表，也未重跑。','','## 逐种子差异与尾段（FULL−控制）','','|数据集|指标|控制|均值差|胜数|seed0差|seed1差|seed2差|尾段差|尾段胜数|','|---|---|---|---:|---:|---:|---:|---:|---:|---:|']
 for ds in DS:
  for m in ['ap','mrr','ce']:
   for ctrl in ['ROLE_ADD_ONLY','ROLE_SIZE_ONLY']:
    z=next(z for z in pairs if z['dataset']==ds and z['candidate']=='ROLE_COALITION' and z['metric']==m and z['control']==ctrl);lines.append('|%s|%s|%s|%+.6f|%d/3|%+.6f|%+.6f|%+.6f|%+.6f|%d/3|'%(ds,m,ctrl,z['delta'],z['wins'],z['seed0'],z['seed1'],z['seed2'],z['tail_delta'],z['tail_wins']))
 lines+=['','## 成本说明','','新增头33参数、两维float32特征每候选8字节。CPU统计完整验证候选，8线程、5配对重复、排除JIT和图加载；GPU头8192候选20次warmup、200次同步计时。以下不能替代全模型端到端公平效率基准。','','|数据集|候选数|LOO-only CPU秒|LOO+ROLE CPU秒|新增头GPU毫秒/8192候选|','|---|---:|---:|---:|---:|']
 cost=json.loads((A/'ROLE_COST_SUMMARY.json').read_text())
 for z in cost:lines.append('|%s|%d|%.6f|%.6f|%.6f|'%(z['dataset'],z['candidates'],z['loo_cpu_seconds_median'],z['loo_role_cpu_seconds_median'],1000*z['head_gpu_seconds_per8192']))
 lines+=['','CPU开销很小，CiteSeer某些配对差值为负，属于毫秒级计时噪声，不能解释为新增工作让计算加速。上一轮十特征联合预处理耗时不归属于ROLE单独成本。当前结果说明它成本可控，但便宜本身不能证明信息必要性。','','## 论文可用性与后续建议','','可直接用于论文实验材料：完整六指标三seed结果；非加性/加性/群大小/随机群的同容量对照；保留原L3和旧LOO的组合消融；全部数据集与不利结果；固定100轮与尾段；外部NCNC/BUDDY同协议比较；参数与增量计算成本。它们足以支撑诚实的角色特征分析，不足以把ROLE语义非加性宣布为已验证的新核心贡献。','','推荐停止继续调ROLE非加性变体，保留它和SIZE作为L3机制/结构捷径消融，原L3方法与已有有效结果继续保留。若只追求实用效果，SIZE有Cora/AP和CiteSeer/MRR线索，可以作为轻量组件选择，但需称经典拓扑条件特征，不单独包装为第三创新。若仍要强化L3的新颖性，下一方向必须明确提供超出端点度/共同邻居/角色大小的新信息，并把SIZE列为强基线；当前不自动提出或启动新训练。','','本轮都是既有validation、每正样本20个负候选，不是全图排序或新test。18补充seed重复同一图划分；尾段六点不是六个独立样本。十候选筛选后的聚焦对照仍存在重复validation选择偏差。没有用新test选择方法，也没有新划分/图表/论文修改。无需为了维持复杂机制叙事忽略更强简单对照。','','## 文件索引','','reports/ALL_PER_SEED.csv：126份新旧模型记录逐seed全部六指标；ALL_MEAN_SD.csv：均值标准差；FULL_ROLE_PAIRED_CONTRASTS.csv：完整ROLE对全部控制/外部基线；complete_analysis/ALL_FOCUSED_PAIRED_WITH_TAIL.csv：FULL、SIZE、ADD三候选的完整配对与尾段；NEW_CONTROLS_CLASS_CE.csv：新控制正负类CE；FINAL_SCORE_REPLAY.csv、FINAL_INTEGRITY.json：数值核对；results/：18模型权重、198scores、198分支探针。原始243矩阵及旧模型保存在archive37，未修改。']
 (D/'ROLE聚焦消融最终判断.md').write_text('\n'.join(lines),encoding='utf-8')
 c2c=dict(status='EXECUTED',task='ROLE_COALITION_FOCUSED100_20261021_CLOSEOUT',workspace='DCDLP-main',complete='18/18',epochs=100,reused_internal=90,reused_external=18,role_performance='RETAINED_SCOPED_CORA_AP',nonadditivity_necessity='NOT_ESTABLISHED_SIZE_CONTROL_MATCHES_OR_EXCEEDS',role_core_l3_upgrade='NOT_ESTABLISHED',size_control='STRONG_CLASSICAL_TOPOLOGY_CONTROL_NOT_NEW_SEMANTIC_INNOVATION',external_system_competitiveness='MRR_AP_ABOVE_LOCAL_NCNC_BUDDY_100_ALL3',test_opened=False,new_training=False,new_plots=False,manuscript_modified=False,next_step='USER_RESEARCH_DECISION');write(D/'C2C_FINAL_REVIEW.json',c2c);write(A/'COMPLETE_DATA_INDEX.json',dict(integrity=integrity,decision=c2c,report=str(D/'ROLE聚焦消融最终判断.md')))
 (A/'README_结果已完成.md').write_text('# 18次聚焦ROLE消融已完成并取回\n\n完整判断见complete_analysis/ROLE聚焦消融最终判断.md。完整ROLE的Cora AP正向保留，但ROLE_SIZE_ONLY在Cora AP更高，在CiteSeer MRR/AP三个种子均更高，故语义非加性必要性未建立，不升级为已验证的L3核心创新。18权重、198评分、198探针本地完整；90内部和18外部记录复用。无新test/训练/作图/论文修改。\n\n完整数字在reports/ALL_PER_SEED.csv、ALL_MEAN_SD.csv和complete_analysis/ALL_FOCUSED_PAIRED_WITH_TAIL.csv。当前交接complete_analysis/C2C_FINAL_REVIEW.json。启动时的C2C_HANDOFF/稳定进度为历史记录。\n',encoding='utf-8')
 for src in [Path('E:/Z/role38_analyze.py'),Path('E:/Z/role38_existing_evidence.py')]:shutil.copy2(str(src),str(D/src.name))
 print(json.dumps(dict(state='COMPLETE_ANALYZED',completed=18,weights=18,scores=integrity['local_scores'],probes=integrity['local_probes'],report=str(D/'ROLE聚焦消融最终判断.md'),nonadditivity='NOT_ESTABLISHED',replay_errors=errors,test_opened=False)))
if __name__=='__main__':main()
