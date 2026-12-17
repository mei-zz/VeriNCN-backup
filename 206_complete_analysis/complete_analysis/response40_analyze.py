"""Offline analysis of twelve first-stage fits. No training or inference."""
import csv,json,statistics,sys,shutil
from pathlib import Path
import numpy as np
sys.path.insert(0,'E:/Z');import response40_server as h
A=h.A;D=A/'complete_analysis';D.mkdir(exist_ok=True);M=['mrr','ap','auc','ce','hits10','hits20']
def write(p,z):p.write_text(json.dumps(z,indent=2,ensure_ascii=False),encoding='utf-8')
def csvout(name,rows):
 with (D/name).open('w',newline='',encoding='utf-8-sig') as z:w=csv.DictWriter(z,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def score_metrics(ps,ns):
 ps=ps.astype(np.float64);ns=ns.astype(np.float64);rank=1+.5*((ns>ps[:,None]).sum(1)+(ns>=ps[:,None]).sum(1));s=np.r_[ps,ns.ravel()];y=np.r_[np.ones(len(ps)),np.zeros(ns.size)];order=np.argsort(-s,kind='mergesort');ss=s[order];ends=np.r_[np.flatnonzero(ss[1:]!=ss[:-1]),len(ss)-1];tp=np.cumsum(y[order])[ends];fp=ends+1-tp;pg=np.diff(np.r_[0.,tp]);ng=np.diff(np.r_[0.,fp]);return dict(mrr=float((1/rank).mean()),ap=float(np.sum(pg/len(ps)*tp/(ends+1))),auc=float(np.sum(pg*(ns.size-fp+.5*ng))/(len(ps)*ns.size)),ce=float((np.logaddexp(0,s)-y*s).mean()),hits10=float((rank<=10).mean()),hits20=float((rank<=20).mean()))
def main():
 bundle=json.loads((A/'reports/ALL_RESULTS.json').read_text());rr=bundle['results'];refs=bundle['references'];assert len(rr)==12 and len(refs)==9;idx={(r['arm'],r['seed']):r for r in rr+refs};maxerr={m:0. for m in M};classes=[];replays=[];cost=[]
 assert len(list((A/'results').glob('*/seed[0-2]/epoch100.pt.gz')))==12
 for r in rr:
  arm=r['arm'];s=r['seed'];ref=idx[('NO_SOC',s)];assert r['epochs']==100 and r['state']=='COMPLETE' and not r['test_opened'];assert r['input_hashes']==ref['input_hashes'];assert [z['negative_hash'] for z in r['trace']]==[z['negative_hash'] for z in ref['trace']];assert r['parameter_audit']['old_independent_l3_removed'] and r['parameter_audit']['gate_original_r_preserved']
  with np.load(A/'results'/arm/('seed%d'%s)/'validation_epoch100.npz') as z:ps=z['positive'];ns=z['negative']
  assert ns.shape==(227,20);got=score_metrics(ps,ns);errs={m:abs(got[m]-r['validation']['100'][m]) for m in M};assert max(errs.values())<1e-9
  for m in M:maxerr[m]=max(maxerr[m],errs[m])
  replays.append(dict(arm=arm,seed=s,**got));classes.append(dict(arm=arm,seed=s,positive_ce=float(np.logaddexp(0,-ps.astype(np.float64)).mean()),negative_ce=float(np.logaddexp(0,ns.astype(np.float64)).mean())));cost.append(dict(arm=arm,seed=s,parameters=r['parameter_audit']['total_parameters'],new_parameters=r['parameter_audit']['new_parameters'],seconds=r['seconds'],peak_gpu_mib=r['peak_gpu_mib']))
 for s in range(3):
  assert len({idx[(arm,s)]['parameter_audit']['initial_actual_host_hash'] for arm in ['M0','RG','RAW_G','RESP_SET']})==1;assert len({idx[(arm,s)]['parameter_audit']['initial_new_head_hash'] for arm in ['RG','RAW_G','RESP_SET']})==1
 c=h.connect()
 try:
  remote=h.shared.remote(c,"""import pathlib,json,hashlib,subprocess
r=pathlib.Path('REMOTE');lock=json.loads((r/'SOURCE_FREEZE.json').read_text());assert all(hashlib.sha256((r/name).read_bytes()).hexdigest()==v for name,v in lock['files'].items());assert all(hashlib.sha256((r.parent/name).read_bytes()).hexdigest()==v for name,v in lock['parent_hashes'].items());status=json.loads((r/'STATUS.json').read_text());assert status['state']=='COMPLETE' and status['completed']==12
print(json.dumps(dict(status=status,source_and_parent_hashes_match=True,oom_reports=[p.name for p in (r/'reports').glob('OOM_*.json')],gpu=subprocess.getoutput('nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader,nounits'),compute_processes=subprocess.getoutput('nvidia-smi --query-compute-apps=pid,process_name --format=csv,noheader'))))
""".replace('REMOTE',h.R))
 finally:c.close()
 integrity=dict(state='COMPLETE_COLLECTED_AND_ANALYZED',new_runs=12,epochs=100,weights=12,scores=len(list((A/'results').glob('*/seed[0-2]/validation_epoch*.npz'))),probes=len(list((A/'results').glob('*/seed[0-2]/branch_probe_epoch*.npz'))),all_final_six_metrics_replayed=True,max_replay_error=maxerr,all_inputs_and100_negative_hashes_match_reference=True,shared_host_and_head_initialization_match=True,remote=remote,test_opened=False)
 write(D/'FINAL_INTEGRITY.json',integrity);csvout('FINAL_SCORE_REPLAY.csv',replays);csvout('CLASS_CE.csv',classes);csvout('RUN_COST.csv',cost)
 means=list(csv.DictReader((A/'reports/ALL_MEAN_SD.csv').open()));value=lambda arm,m:float(next(z[m] for z in means if z['arm']==arm));paired=[]
 for name in ['RG','RESP_SET']:
  for ctrl in ['M0','RG','RAW_G','RESP_SET','NCNC','BUDDY','NO_SOC']:
   if ctrl==name:continue
   for m in M:
    dd=[idx[(name,s)]['validation']['100'][m]-idx[(ctrl,s)]['validation']['100'][m] for s in range(3)];tail=[statistics.mean(idx[(name,s)]['validation'][str(e)][m]-idx[(ctrl,s)]['validation'][str(e)][m] for e in range(50,101,10)) for s in range(3)];paired.append(dict(candidate=name,control=ctrl,metric=m,delta=statistics.mean(dd),wins=sum(x<0 if m=='ce' else x>0 for x in dd),seed0=dd[0],seed1=dd[1],seed2=dd[2],tail_delta=statistics.mean(tail),tail_wins=sum(x<0 if m=='ce' else x>0 for x in tail)))
 csvout('RG_AND_SET_PAIRED_WITH_TAIL.csv',paired)
 epochs=[]
 for ep in [5,10,20,30,40,50,60,70,80,90,100]:
  for arm in ['M0','RG','RAW_G','RESP_SET']:epochs.append(dict(arm=arm,epoch=ep,**{m:statistics.mean(idx[(arm,s)]['validation'][str(ep)][m] for s in range(3)) for m in M}))
 csvout('ALL_EPOCH_CURVES.csv',epochs)
 elph=list(csv.DictReader((A.parent/'21_ELPH_EXTERNAL_20261019/reports/MAIN_ELPH_MATCHED_SEEDS_SIX_METRICS.csv').open(encoding='utf-8-sig')));elph=[z for z in elph if z['dataset']=='citeseer' and z['method']=='ELPH' and z['epoch'] in ['20','100']];csvout('EXISTING_ELPH_CONTEXT.csv',elph)
 lines=['# Response-Graph首阶段：完整结果与L3可用性判断','','## 判断先行','','12/12次CiteSeer实验全部完成100轮；12权重、132份验证评分和132份分支探针已取回。输入/负采样100轮/源码/初始化核对一致，最终六指标从保存分数重算通过；无正式训练OOM，GPU计算进程已退出。本次分析未启动训练、test、作图或论文修改。','','**按用户外部竞争力标准，保留RG完整系统为替代L3候选；但更值得优先推进的是预先定义的RESP_SET控制臂。** 它不是新发明的第五个变体，而是本轮已经训练的响应集合编码，固定100轮MRR比无新增头宿主+0.006542，三个种子均正，尾段均值也正。完整RG只比M0终点MRR小幅提高，尾段均值转负；RESP_SET比RG的MRR/AP/AUC/CE均值都更好。因此不能宣称真实ego/共享身份图消息传递是已验证的增益来源。','','原L3不是晋级硬门槛。以下会披露其更高AP作为参考，不据此删除新模型的MRR/AUC/损失和外部正向表现。','','## 固定100轮主结果（三种子均值±样本标准差）','','|模型|MRR|AP|AUC|CE↓|Hits@10|Hits@20|','|---|---:|---:|---:|---:|---:|---:|']
 for arm in ['M0','RG','RAW_G','RESP_SET','NCNC','BUDDY','NO_SOC']:
  z=next(z for z in means if z['arm']==arm);lines.append('|%s|%s|'%(arm,'|'.join('%.6f ± %.6f'%(float(z[m]),float(z[m+'_sd'])) for m in M)))
 lines+=['','M0：相同I1/I2宿主，移除独立L3加性头，但I2仍保留r输入；RG：完整响应事件图；RAW_G：同图和同1169参数，响应槽换原始cross/own cosine；RESP_SET：同响应与结构元数据，真实ego/身份消息改成端点/共同角色集合均值。SET不是“完全无结构”，仍有degree/role/coherence，也有集合上下文交互。NO_SOC是保留原L3的旧主模型参考，并非去掉所有语义信息。','','## 本轮最清楚的正向信号：RESP_SET','','RESP_SET MRR=0.915825，逐seed0/1/2为0.919915/0.913013/0.914546。M0分别0.905622/0.909286/0.912940，配对增量+0.014293/+0.003727/+0.001606，3/3正。50–100尾段均值差+0.002641，2/3种子正，不是仅挑终点的一次跳动。','','对RAW_G MRR+0.006365（2/3），对RG+0.004856（2/3），两项尾段均为正且2/3；AUC对M0+0.000602（3/3），对RAW_G+0.001572（3/3）。CE对M0−0.033550（3/3），尾段−0.025235（3/3）。','','不利结果保留：RESP_SET AP=0.841449，对M0−0.000890（1/3），尾段−0.008019（1/3）；它没有改善所有指标。MRR是每个正query与其20个负例的相对排序；AP是全候选总体的分数分离，二者可以方向不同。不能将MRR收益写成AP也改善。','','对原L3参考，SET MRR均值+0.001278（2/3），AP低约0.018291。旧L3仅作参考，不是取消SET候选资格的理由。','','## 完整RG应如何保留','','RG MRR=0.910968，相对M0+0.001686（2/3），但50–100尾段为−0.000927；AP对M0−0.003590，AUC−0.000136。它的CE对M0下降0.031422（3/3）。','','RG对RAW_G AUC+0.000834（3/3），尾段+0.001054（3/3），说明在固定相同图和网络下，删除响应输入相对该RAW输入有AUC线索；MRR/AP终点均值也正但尾段不稳。这个证据不能单独证明SET中的响应特异性，因为没有训练RAW_SET。','','RG对SET终点MRR−0.004856、AP−0.002700、AUC−0.000738、CE+0.002128，尾段方向也大体支持SET。结论限定为：本实现的真实稀疏关系聚合没有胜过集合均值，不能泛化成“真实图关系永远无用”。SET提供稠密的端点/共同角色上下文，RG只按稀疏真实边传播，二者是不同归纳偏置，不是单纯删掉一条线后的等价网络。','','## 外部竞争力：按用户标准保留','','|模型|MRR|AP|AUC|CE↓|','|---|---:|---:|---:|---:|']
 for arm in ['RG','RESP_SET','NCNC','BUDDY']:
  lines.append('|%s|%s|'%(arm,'|'.join('%.6f'%value(arm,m) for m in ['mrr','ap','auc','ce'])))
 for z in elph:lines.append('|ELPH%s轮（既有参考）|%.6f|%.6f|%.6f|%.6f|'%(z['epoch'],float(z['mrr_mean']),float(z['ap_mean']),float(z['auc_mean']),float(z['ce_mean'])))
 lines+=['','SET相对NCNC MRR+0.023239、AP+0.044636，均3/3；相对BUDDY MRR+0.033056、AP+0.020438，均3/3。RG相对NCNC MRR+0.018382、AP+0.041936，均3/3；相对BUDDY MRR+0.028200、AP+0.017738，均3/3。两候选外部竞争力保留，不因旧L3某些分数更高而抹除。','','BUDDY的CE仍低于所有新臂，必须披露。NCNC/BUDDY100为同输入/固定候选共享协议，ELPH20/100作为既有作者模型适配参考，masking和训练扩展已注明，不能叫完全相同官方榜单协议。20轮ELPH不是100轮同预算主比较，不只挑较弱的ELPH100。未重跑任何外部方法，也没打开历史test。','','系统仍包括I1/I2，所以全部外部差距不能归给新L3。SET相对M0的正向MRR/AUC/CE提供比单独外部过线更具体的组件证据。','','## 逐种子配对与尾段','','|候选|对照|指标|100轮差|胜数|seed0差|seed1差|seed2差|50–100差|尾段胜数|','|---|---|---|---:|---:|---:|---:|---:|---:|---:|']
 for candidate in ['RG','RESP_SET']:
  for ctrl in ['M0','RAW_G','RG' if candidate=='RESP_SET' else 'RESP_SET','NCNC','BUDDY']:
   for m in ['mrr','ap','auc','ce']:
    z=next(z for z in paired if z['candidate']==candidate and z['control']==ctrl and z['metric']==m);lines.append('|%s|%s|%s|%+.6f|%d/3|%+.6f|%+.6f|%+.6f|%+.6f|%d/3|'%(candidate,ctrl,m,z['delta'],z['wins'],z['seed0'],z['seed1'],z['seed2'],z['tail_delta'],z['tail_wins']))
 lines+=['','## 正负类损失与优化取向','','|模型|正类CE|负类CE|','|---|---:|---:|']
 for arm in ['M0','RG','RAW_G','RESP_SET']:lines.append('|%s|%.6f|%.6f|'%(arm,statistics.mean(z['positive_ce'] for z in classes if z['arm']==arm),statistics.mean(z['negative_ce'] for z in classes if z['arm']==arm)))
 lines+=['','新编码器降低负类CE，但正类CE比M0更高。由于每正例有20负例，总体CE更容易由负类改善驱动；不能把CE下降解释为正例预测全部更好。SET的MRR仍3/3改善，是独立于损失均值的有用排序信号。','','## 成本','','|模型|总参数|新头参数|三任务平均墙钟秒|峰值allocated MiB最大值|','|---|---:|---:|---:|---:|']
 for arm in ['M0','RG','RAW_G','RESP_SET']:
  z=[z for z in cost if z['arm']==arm];lines.append('|%s|%d|%d|%.1f|%.1f|'%(arm,z[0]['parameters'],z[0]['new_parameters'],statistics.mean(v['seconds'] for v in z),max(v['peak_gpu_mib'] for v in z)))
 ready=json.loads((A/'cache/READY.json').read_text());lines+=['','新头1169参数，约占整个1.48M参数模型的0.079%%；数据事件缓存不写入权重。CPU预处理实测%.2f秒：训练377857候选、1778594事件、1027320有向ego边，验证4766候选、23448事件、14674ego边。无节点/边截断。'%ready['seconds'],'','上述墙钟来自最多6worker并发、包含验证和保存，不能当作独占GPU公平速度排名。当前仅小Cite图；collab大规模ragged缓存仍需资源测算，不以小图显存直接外推。','','## 下一步优先级','','建议保留RG为有外部竞争力的系统备选，优先把本轮预定义RESP_SET作为更有证据的替代L3候选。它保留逐邻居Δq/Δb分布，经非线性事件映射、端点/共同角色集合上下文及交换对称读出，已超出原始两标量头的表达形式；但集合编码工具本身成熟，不宣称发明DeepSets或已有机制都被排除。','','最省新增成本的一项补充是**RAW_SET，三个种子各100轮，共3次**：保持SET网络/结构元数据/预算，只把Δq/Δb换成原始cross/own槽。现有RG、RAW_G、RESP_SET已构成2×2中的三格，RAW_SET补齐第四格；无需重复已有模型。如果SET胜该匹配输入控制，则删除响应作为集合输入的解释更充分；若匹配，仍可保留外部和系统收益，改写为通用结构条件集合编码而不虚构响应特异性。它是高价值最小控制，不是强加新划分或全指标门槛。','','该缺口目前只能标为未决，不能用RG胜RAW_G直接替代SET胜RAW_SET：改变聚合架构后，响应优势可能不同。新增RAW_SET并未在本次分析启动。之后若继续，可按相同固定配置把SET/M0/RAW_SET迁到collab，检验官方Hits50及Hits10/AP等范围化收益，不再回到十个小公式筛选；先做数据与资源预检。当前没有自动启动collab或任何新训练。','','## 当前状态与证据边界','','PERFORMANCE_RESULT: RETAINED_EXTERNAL_COMPETITIVENESS_RG_AND_RESP_SET；RESP_SET_COMPONENT_GAIN: CITESEER_MRR_AUC_CE_POSITIVE；REAL_GRAPH_RELATION_NECESSITY: NOT_SUPPORTED_OVER_SET；RESPONSE_SPECIFICITY_IN_SET: UNRESOLVED_PENDING_MATCHED_RAW_SET；NOVELTY: UNRESOLVED；ORIGINAL_L3_HARD_GATE: NO。','','本轮为既有validation，227个正query，各20个负候选，非全图排序。三seed同图划分重复，固定100主终点，尾段六epoch点不是六个独立种子。Cite选择来自历史EGO信号，仍有重复validation选择偏差。没有新test、新图划分、图表或论文更改。','','## 文件索引','','完整三seed六指标reports/ALL_PER_SEED.csv与ALL_MEAN_SD.csv；RG与SET全配对complete_analysis/RG_AND_SET_PAIRED_WITH_TAIL.csv；各epoch曲线ALL_EPOCH_CURVES.csv；正负损失CLASS_CE.csv；逐任务成本RUN_COST.csv；最终分数重算与完整性FINAL_SCORE_REPLAY.csv、FINAL_INTEGRITY.json；全部12权重、132scores和132探针在results/。']
 report=D/'ResponseGraph完整结果与L3保留判断.md';report.write_text('\n'.join(lines),encoding='utf-8');decision=dict(status='EXECUTED',task='L3_RESPONSE_GRAPH100_20261021_CLOSEOUT',workspace='DCDLP-main',completed='12/12',epochs=100,rg_performance='RETAINED_EXTERNAL_COMPETITIVENESS',preferred_existing_candidate='RESP_SET',resp_set_component_gain='MRR_AUC_CE_OVER_M0',real_relation_necessity='NOT_SUPPORTED_OVER_SET',response_specificity_in_set='UNRESOLVED_MISSING_RAW_SET',novelty='UNRESOLVED',original_l3_hard_gate=False,next_smallest_experiment='RAW_SET_3SEEDS_100EPOCHS_REUSE_EXISTING',test_opened=False,new_training=False,collab_started=False,next_step='USER_RESEARCH_DECISION');write(D/'C2C_FINAL_REVIEW.json',decision);write(A/'COMPLETE_DATA_INDEX.json',dict(integrity=integrity,decision=decision,report=str(report)));shutil.copy2('E:/Z/response40_analyze.py',str(D/'response40_analyze.py'))
 print(json.dumps(dict(state='COMPLETE_ANALYZED',weights=12,scores=integrity['scores'],probes=integrity['probes'],preferred_existing_candidate='RESP_SET',report=str(report),replay_errors=maxerr,test_opened=False)))
if __name__=='__main__':main()
