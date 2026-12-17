# coding: utf-8
"""Review-only delivery. Retain adverse results and superseded diagnostics."""
from pathlib import Path
import csv,json,shutil,hashlib,importlib.util
import numpy as np
from audit66_prepare import OUT,SRC,DS
from attribution65_prepare import OUT as OLD
spec=importlib.util.spec_from_file_location('a66',Path('E:/Z/audit66_analyze.py'));a=importlib.util.module_from_spec(spec);spec.loader.exec_module(a)
A=OUT/'analysis';LABEL=dict(cora='Cora',citeseer='CiteSeer',pubmed='PubMed',collab='collab',hgb_pubmed='HGB-PubMed',lastfm='LastFM')
def read(name):return list(csv.DictReader((A/name).open(encoding='utf-8-sig')))
def csvout(name,rows):return a.csvout(name,rows)
def js(name,j):return a.js(name,j)
def report(name,lines):
 text='\n'.join(lines)+'\n';(A/name).write_text(text,encoding='utf8');(SRC/name).write_text(text,encoding='utf8')
def table(headers,rows):return ['| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |']+['| '+' | '.join(map(str,r))+' |' for r in rows]

def main():
 rank=read('CONTEXT_RANK_RESCUE_ANALYSIS.csv');strata=read('CONTEXT_DAMAGE_AND_STRATA.csv');probe=read('TRAIN_ONLY_CONDITIONAL_PROBE_PER_SEED.csv');boot=read('PROBE_PAIRED_QUERY_CI.csv');swaps=read('FROZEN_ROUTER_SWAP.csv');replay=read('COMPONENT_REPLAY_AUDIT.csv');idx=a.score_index()
 risk=[];risk_json=[];cost=[];routing=[];primary_replay=[];cpu_models=0;recovered=[];means={};strata_mean=[];query_stats=[]
 for ds in DS:
  means[ds]={method:np.mean([float(x['primary']) for x in probe if x['dataset']==ds and x['method']==method]) for method in a.st.METHODS}
  for seed in range(3):
   D=OUT/'data'/ds/('seed%d'%seed)
   with np.load(D/'DESCRIPTORS.npz',allow_pickle=False) as z:d={k:z[k] for k in z.files}
   raw={};parts={};contributions={}
   for arm in ['M01','M11']:
    ready=json.loads((D/(arm+'_READY.json')).read_text());assert ready['neural_training_steps']==0 and ready['checkpoint_unchanged'];cost.append(dict(dataset=ds,seed=seed,arm=arm,stage='frozen_inference',seconds=ready['seconds']))
    with np.load(idx[ds,arm,seed],allow_pickle=False) as z:p=z['positive'].reshape(-1);n=z['negative'];raw[arm]=(p,n)
    _,contributions[arm],_=a.st.metric(p,n,ds,d.get('valid_heads'),d.get('valid_negative_heads'))
    with np.load(D/(arm+'_VALID_PARTS.npz'),allow_pickle=False) as z:parts[arm]=np.r_[z['positive'],z['negative']]
    x=parts[arm][:,8];_,qq,_=a.st.metric(x[:len(p)],x[len(p):].reshape(n.shape),ds,d.get('valid_heads'),d.get('valid_negative_heads'))
    primary_replay.append(dict(dataset=ds,arm=arm,seed=seed,max_query_primary_error=float(np.max(np.abs(qq-contributions[arm])))))
   p,n=raw['M01'];ids,ip,ineg,qf,cn0=a.query_view(ds,p,n,d['valid_positive_features'],d.get('valid_heads'),d.get('valid_negative_heads'))
   F,H=parts['M11'],parts['M01'];E1,E0=F[:,1:4],H[:,1:4];W1,W0=F[:,4:7],H[:,4:7]
   terms=dict(backbone=F[:,0]-H[:,0],head=F[:,7]-H[:,7],route=.5*((W1-W0)*(E1+E0)).sum(1),experts=.5*((W1+W0)*(E1-E0)).sum(1))
   pp=d['valid_positive'];nn=d['valid_negative'].reshape(-1,2)
   values=dict(query_ids=ids,positive_witness_pairs=pp[ip],reference_negative_witness_pairs=nn[ineg-len(pp)],query_features=qf,cn0=cn0,
    reference_primary=contributions['M01'],full_primary=contributions['M11'],primary_delta=contributions['M11']-contributions['M01'],
    reference_witness_margin=np.r_[p,n.ravel()][ip]-np.r_[p,n.ravel()][ineg],full_witness_margin=np.r_[raw['M11'][0],raw['M11'][1].ravel()][ip]-np.r_[raw['M11'][0],raw['M11'][1].ravel()][ineg],
    **{k+'_margin_delta':v[ip]-v[ineg] for k,v in terms.items()})
   np.savez_compressed(A/('QUERY_AUDIT_'+ds+'_seed%d.npz'%seed),**values)
   for group,mask in [('positive',np.arange(len(H))<len(p)),('negative',np.arange(len(H))>=len(p))]:
    l1=np.abs(W1-W0).sum(1);ent0=-(W0*np.log(np.maximum(W0,1e-12))).sum(1);ent1=-(W1*np.log(np.maximum(W1,1e-12))).sum(1)
    routing.append(dict(dataset=ds,seed=seed,group=group,candidates=int(mask.sum()),alpha_L1_shift=float(l1[mask].mean()),dominant_expert_switch_rate=float((W1.argmax(1)[mask]!=W0.argmax(1)[mask]).mean()),
     head_router_entropy=float(ent0[mask].mean()),full_router_entropy=float(ent1[mask].mean()),
     **{'alpha_'+k+'_mean_shift':float((W1-W0)[mask,i].mean()) for i,k in enumerate(['R','G','P'])}))
   cpu=json.loads((D/'CPU_PROBE/RESULT.json').read_text());cpu_models+=len(cpu['models']);cost.append(dict(dataset=ds,seed=seed,arm='all',stage='CPU_diagnostic_probes',seconds=cpu['seconds']))
   rj=json.loads((D/'BENEFIT_RISK_COMPLETE.json').read_text());risk_json.append(rj);cost.append(dict(dataset=ds,seed=seed,arm='all',stage='CPU_full_query_risk',seconds=rj['seconds']))
   for r in rj['records']:
    o={k:r[k] for k in ['dataset','seed','target','model','train_events','valid_events','status']}
    for phase in ['oof','validation','validation_reference_wrong','validation_reference_correct']:
     for metric in ['auc','ap','queries','positives','prevalence']:o[phase+'_'+metric]=r.get(phase,{}).get(metric)
    risk.append(o)
   if ds in ['cora','citeseer','pubmed']:
    recovered.append(dict(dataset=ds,seed=seed,stored_negative_rows=len(d['train_negative']),consumed_prefix_rows=len(d['train_positive']),
     proof='vendor train uses negedge[:,perm], perm ranges0..Npositive-1; remaining schedule columns unused',early_error='descriptor2N versus inferenceN length mismatch',resolution='CPU only re-run on original consumed prefix; frozen inference and historical experiments unchanged'))
  for field in ['CN','degree_min','support','P3']:
   labels=list(dict.fromkeys(x['group'] for x in strata if x['dataset']==ds and x['field']==field))
   for label in labels:
    block=[x for x in strata if x['dataset']==ds and x['method']=='M11' and x['reference']=='M01' and x['field']==field and x['group']==label]
    if block:
     v=[float(x['primary_delta']) for x in block];strata_mean.append(dict(dataset=ds,field=field,group=label,queries=int(block[0]['queries']),mean_delta=float(np.mean(v)),positive_seeds=sum(x>1e-12 for x in v),seed_deltas=v))
 csvout('FULL_QUERY_RISK_DIAGNOSTICS.csv',risk);js('FULL_QUERY_RISK_MODEL_RECORDS.json',risk_json);csvout('ROUTING_WEIGHT_SHIFT.csv',routing);csvout('FROZEN_REPLAY_QUERY_RANK_CHECK.csv',primary_replay)
 csvout('AUDIT_COST.csv',cost);js('CPU_PREFIX_FAILURE_AND_RECOVERY.json',recovered);csvout('CROSS_DATASET_STATE_PATTERNS.csv',strata_mean)
 js('RETRACTED_ACTIVE_SUBSET_DIAGNOSTIC.json',dict(file='BENEFIT_SIGN_PREDICTABILITY.csv and original CPU_PROBE/RESULT.json benefit_predictability',
  reason='For binary Hits@50, among changed queries the help/harm target is determined by reference correctness. Its near-perfect AUC is not a learned structural rescue rule.',
  replacement='FULL_QUERY_RISK_DIAGNOSTICS.csv includes unchanged queries, structural-only and margin-only controls; not used to build a validation oracle gate'))
 report('CONTEXT_RANK_RESCUE_ANALYSIS.md',['# 上下文排序纠错审计','',
  '数据为65号固定72组验证评分，四配置COS/M00、仅路由/M10、仅评分头/M01、FULL/M11；六网各三个固定训练种子。原始72份评分作为排名参照，不以新推理分数替换历史结果。新增36次冻结checkpoint推理仅用于训练候选评分和验证组件分解；没有反向传播、优化器更新或新的L3训练。',
  '', 'FULL相对仅评分头的逐种子结果：rank改善/变差统计MRR变化（collab为Hits@50变化）；修正/破坏统计Hits@1的错→对/对→错，collab沿用Hits@50。两种统计不可混用。','']+
  table(['数据集','seed','主指标差值','rank改善/变差','修正/破坏'],[[LABEL[x['dataset']],x['seed'],'%+.6f'%float(x['primary_delta']),x['rank_improved']+'/'+x['rank_worsened'],x['rescued']+'/'+x['damaged']] for x in rank if x['method']=='M11' and x['reference']=='M01'])+
  ['', '同一查询的三种子符号交集见CROSS_SEED_QUERY_STABILITY.csv。Cora没有任何查询在三个种子都改善，虽然三个种子总体均值都正；HGB也没有三个种子都改善或都变差的查询组，存在44个正负符号冲突组。collab有28个三个种子都改善、42个都受损的查询，另有348个符号冲突。平均增益不等于同一批候选被稳定修正。',
  '', '逐查询ID、参考正例/负例见证、结构状态、边际和组件差值保存在QUERY_AUDIT_<dataset>_seedN.npz。见证由M01分数预先确定；它们仅用于解释，不输入验证标签门控。HGB/LastFM以源节点-固定目标关系组为查询，CN0表示组内全部正例都无共同邻居。'])
 report('CONTEXT_DAMAGE_ANALYSIS.md',['# 损害与作用来源','',
  '系统分数为 b(u,v)+Σk αk(u,v)ek(u,v)+h(cos,r)。两处r开关的系统总效应可以由2×2实验比较，但四臂分别联合训练，因此总分差包含宿主、专家、路由和独立评分头共同变化。不能仅从负交互项推出上下文信息干扰。',
  '', '本审计对两个冻结模型做对称精确分解：Δ(α·e)=0.5(αF−αH)·(eF+eH)+0.5(αF+αH)·(eF−eH)。前项是路由权重差贡献，后项是专家输出差贡献，再加Δ宿主和Δ独立头。这是算术分解，不是训练机制因果证明。',
  '', '对M01的固定正负见证，HGB的原始平均间隔变化约+0.0271，但MRR下降；collab的原始平均间隔约−0.0817，但Hits@50均值上升。分数尺度、容易查询和边界附近查询的权重不同，不能把平均间隔当排名收益。SCORE_MARGIN_ANALYSIS.csv另列仅用训练分数标准差归一化的结果。',
  '', '冻结权重交换提供更具体的区分：把FULL的α直接放到M01专家上，collab三个种子的Hits@50变化为−0.010702/−0.010502/−0.021986，全部下降；而完整FULL相对M01均值为正。说明不能把完整收益当作可以直接搬运的路由权重收益。HGB替换权重的效果也非一致，不支持简单关闭路由就能修复已训练FULL。交换结果仅是固定模型的前向反事实，不能替代重训消融。',
  '', '上下文重复：M11的路由和独立头确实读入同一r，但两者函数不同。训练内线性解释r的OOF R²约为Cora0.311、CiteSeer0.392、PubMed0.397、collab0.849、HGB0.059、LastFM0.001。可解释比例高的collab仍有部分组合收益，比例低的HGB仍可能受损，因而没有“重复越多、干扰越大”的共同证据。低R²也只针对指定线性特征集合，不证明响应无法由更完整的普通几何重建。',
  '', '路由组织：ROUTING_WEIGHT_SHIFT.csv记录α的L1变化、主专家切换和熵；存在真实权重重组，但收益符号需结合专家/宿主的共同变化。',
  '', '容量与训练波动：原四臂参数数一致，不支持“FULL只是新增了更多参数”的解释；不同输入引发不同训练轨迹、同一候选跨种子的符号变化很大，优化波动仍不能被这三种子排除。探针里条件模型25参数、加性模型14参数，状态置乱控制同为25参数，额外容量已单列。',
  '', '校准：单个模型的严格单调校准不会改变其MRR/Hits排序，因此不能单独解释FULL与M01的排名差。混合两个模型时，尺度会影响权重；固定均值融合先用训练分数标准化，普通融合也只在训练上拟合。SCORE_SCALE_AND_CALIBRATION.csv记录实际分数尺度，不把全局AUC/AP当作组内排序。'])
 report('CROSS_DATASET_FAILURE_PATTERNS.md',['# 跨数据集规律与优先网络','',
  '共同现象是变化更集中于CN0/较弱结构证据区域；共同的变化区域尚未转化为共同的有益方向。所有分层均为解释性检查，未据此构建或评价事后CN0门控。度数分界仅用训练正例三分位数；支撑0/1/2+和P3零/非零预先固定，完整数据见CONTEXT_DAMAGE_AND_STRATA.csv。','']+
  table(['数据集','CN0主指标差值','非CN0差值','CN0正向种子'],[[LABEL[ds],'%+.6f'%next(x['mean_delta'] for x in strata_mean if x['dataset']==ds and x['field']=='CN' and x['group']=='0'),'%+.6f'%next(x['mean_delta'] for x in strata_mean if x['dataset']==ds and x['field']=='CN' and x['group']=='non0'),str(next(x['positive_seeds'] for x in strata_mean if x['dataset']==ds and x['field']=='CN' and x['group']=='0'))+'/3'] for ds in DS])+
  ['', 'HGB-PubMed：FULL−M01为−0.004579，三个种子−0.003219/+0.003062/−0.013581；损害较集中CN0，但seed1方向相反。并非简单的“有上下文一定好”或“无CN就禁用上下文”。合法两步关系路径有4种（去掉对称关系重复逆向）；它们是可见训练关系模式的合法组合，不能当生物学语义机制证明，也不能因覆盖不同忽略总CN/度数混杂。',
  '', 'collab：FULL−M01为+0.002225；CN0均值+0.008374、2/3正向，非CN0−0.001103、3/3负向。这个分组很值得保存，但与HGB的CN0方向相反，而且权重交换不能迁移收益，不构成统一门控规则。',
  '', 'PubMed：FULL相对M01有+0.001410，部分修正了评分头单独配置的损失；M01−COS为−0.002100，因此FULL−COS仍为−0.000691。不是所有上下文作用都无效，而是修正和破坏近乎抵消，组合不足以超过COS。',
  '', 'LastFM：目标user→artist存在user→user→artist的合法两步路径；仅1种模式。主指标近饱和，真实变化和训练事件稀少，固定随机ID64不是原生属性。不能将其微小变化用作语义规律的独立确认。',
  '', '异质图所有候选均通过节点类型合法性核对，路径仅来自可见训练三元组。训练推理按正例块同步移除所有重复目标及逆向弧，保留辅助关系；每个候选的缓存仍用原目标删除规则。关系模式只是解释性分层，本轮没有新的关系编码器或验证标签选出的路径规则。'])
 probe_lines=['# 训练内条件探针','',
  '本轮使用用户第7/8项授权的CPU诊断拟合，神经训练仍为零。所有特征、归一化和系数只用原训练候选；验证标签只用于一次性评价已固定的全部探针。没有验证调参、删种子、选择最优条件阈值或按数据集换算法。',
  '', '关键范围：只有探针层做三折交叉拟合；冻结宿主的权重已经学习过原训练标签，并不是完整宿主折外预测。这是当前TRAINING DISABLED条件下的诊断，不能当作严格无宿主标签复用的stacking确认。训练候选使用原epoch20实际消费的负例，未重新采样；引文原文件存2N负例而vendor只索引前N，本轮保留原文件并使用前N，修复过程见CPU_PREFIX_FAILURE_AND_RECOVERY.json。训练一负例与验证20负例/全局池/头组的分布差异保留，不偷偷更换原评测协议。',
  '', '候选探针使用相同三折：引文、collab和对称目标HGB按canonical候选/事实ID归组，LastFM按源节点归组，重复候选不能跨折。HGB不能仅按源节点分折，否则同一事实的正反向记录可能跨折；已修复并保留旧SOURCEFOLD_SUPERSEDED数据，所有最终验证预测逐值不变（最大差0），只纠正折外诊断。查询风险探针则按完整head查询归组；不将两种分析单元混称。折内缩放只拟合该折训练部分。固定C=1、L2、lbfgs、max_iter100。条件状态是原缓存的CN/AA/RA、排序后的端点度数、token/star覆盖、P3/P4、短路径代理和cosine；不访问test。',
  '', '普通融合学习两个分数的全局线性组合；加性控制额外加入普通结构状态；条件探针再加入状态×(FULL−HEAD)乘积；置乱控制在相同参数量下破坏状态对应。探针参数数分别3、14、25、25，所有模型均需两个冻结宿主分数，不能将25参数头说成端到端单模型零成本。','']
 probe_lines+=table(['数据集','FULL','普通融合','加性结构控制','条件校正','条件−加性'],[[LABEL[ds],'%.6f'%means[ds]['FULL'],'%.6f'%means[ds]['PLAIN_LOGISTIC'],'%.6f'%means[ds]['ADDITIVE_STATE'],'%.6f'%means[ds]['CONDITIONAL_DELTA_X_STATE'],'%+.6f'%(means[ds]['CONDITIONAL_DELTA_X_STATE']-means[ds]['ADDITIVE_STATE'])] for ds in DS])
 probe_lines += ['', 'Cora条件模型相对普通融合和FULL提升明显，但相对强加性控制只有+0.000471、1/3种子正向，查询区间跨0。collab条件−加性为−0.002225、0/3正向；HGB为−0.003742、1/3正向。PubMed相对加性虽然3/3微幅正向，但仅+0.000129且整体仍低于FULL；不是有实际价值的跨图独立收益。',
  '', '风险可预测性额外检查：最初“仅在发生变化的查询上分类help/harm”的指标被标记为不可靠；尤其Hits@50中一旦限定变化，方向与原模型正确性存在定义上的联系，接近1的AUC不能证明结构规律。现改为全查询help-vs-rest、harm-vs-rest，包含未变化查询，并比较仅结构状态与仅参考分数间隔。见FULL_QUERY_RISK_DIAGNOSTICS.csv和RETRACTED_ACTIVE_SUBSET_DIAGNOSTIC.json，旧记录完整保留。',
  '', '全查询检验显示某些结构状态能识别易变化或困难查询，特别是HGB；但参考分数间隔常同样强或更强，LastFM和小引文网络事件稀少、种子波动大。可预测“哪里容易变化”不足以证明知道该怎样纠错；真正的候选校正探针未超过强加性控制并跨数据集复现。',
  '', 'PROBE_PAIRED_QUERY_CI.csv提供2000次查询级配对bootstrap，所有探针共享抽样索引并保留三种子列。区间为固定图/固定种子的点态描述区间，无多重比较校正，不是训练随机性总体置信区间。模型拟合warnings完整保存，无验证选择。']
 report('TRAIN_ONLY_CONDITIONAL_PROBE.md',probe_lines)
 report('NOVELTY_RISK.md',['# 新颖性与撞车风险','',
  '本轮没有足以通过强对照的统一新增机制，因此不另造一个L3方法名。以下只对拟测试的候选条件融合形式做公式级风险核对，不声称穷尽相关文献。',
  '', 'FWLS直接形式重合：本轮条件探针logit可写为aH+bF+cᵀz+dᵀ[z(F−H)]=(a−dᵀz)H+(b+dᵀz)F+cᵀz。它是使用常数模型与状态元特征的Feature-Weighted Linear Stacking预测函数族的受约束特例；本文探针用logistic损失，原FWLS用平方损失，因此不能说整个训练算法完全相同，但候选条件化权重和分数×状态的公式不新。原论文第2.1节Eq2–4明确给出权重依赖元特征及其乘积形式，第5页亦明确要求基模型折外预测；本轮未重训宿主的限制必须保留。[Sill等，FWLS原文](https://arxiv.org/pdf/0911.0460)',
  '', 'Link-MoE的Eq1用候选启发式产生专家权重再加权分数，第4.2节包括CN/AA/RA及特征接近性。本轮原DSR和拟议条件融合共享“不同候选选择不同证据”的研究空间；具体响应r、专家定义和训练方式不同，不据此认定整套L3与Link-MoE公式完全等价。[Link-MoE原文](https://arxiv.org/html/2402.08583v1#S4)',
  '', 'LPFormer第3节Eq2及Eq4–5以候选对条件的权重聚合节点证据，再用注意力学习权重与表示。这是候选适应性和结构/特征上下文的概念近邻，不是本轮冻结双评分线性探针的逐式等价。[LPFormer原文](https://arxiv.org/html/2310.11009v3#S3)',
  '', '因此，即使普通结构加性探针在Cora或collab提分，也不能把一般融合、候选条件权重或残差校正本身改名为新的超图创新。原始r的定义和图派生支撑来源可作为具体实现区别继续保留；当前数据没有建立新的统一纠错机制、独立原生高阶信息或关系语义创新。'])
 decision=dict(status='NO_GO',scope='New context-interference/candidate-conditional L3 correction branch under this audit',
  retained='Original FULL and all scoped gains; ordinary additive-structure probe improvements are retained as engineering evidence',
  evidence='Structural-conditional term fails to provide repeatable practical gain beyond additive state control, especially collab and HGB; CN0 signs differ across datasets; same-query seed consistency weak',
  new_mechanism_proposed=None,neural_training=0,test_opened=False,excluded245_connected=False,
  next='Stop this new branch; do not launch a new L3 gate/residual/rank-loss module to rescue it. Preserve original uniform model and complete only user-authorized essential paper evidence gaps.')
 js('GO_NO_GO.json',decision);(SRC/'GO_NO_GO.json').write_text(json.dumps(decision,indent=2,ensure_ascii=False),encoding='utf8')
 report('NEXT_EXPECTED_STEP.md',['# 下一步','',
  '本轮NO_GO针对新“上下文干扰识别→候选校正”分支，不删除原FULL或Cora/collab的实际收益。停止为该分支追加新门控、残差、排序损失或高阶交互训练。',
  '', '保存普通加性结构控制在Cora/collab上的工程增益；它是新的CPU融合诊断，不是已经确认的新L3，也不是单模型轻量部署结果，不按数据集选择最佳探针拼表。',
  '', '如果继续以快速Q2/Q3论文收敛为目标，使用已有统一版本和有边界的贡献论证，补确有缺口的匹配外部比较/公式区别；本轮不自动写论文、画图或训练。当前没有通过本审计的新机制提案。'])
 completeness=dict(state='REVIEW_COMPLETE',original_score_models=72,frozen_checkpoint_passes=36,all_checkpoint_parameters_unchanged=True,
  cpu_seed_blocks=18,retained_candidate_logistic_fits=cpu_models,superseded_HGB_candidate_logistic_fits=48,retained_response_ridge_fits=54,full_query_risk_records=len(risk),
  neural_training_steps=0,test_opened=False,forbidden245_connections=0,unresolved_inference_failures=0,unresolved_cpu_failures=0,
  historical_source_results_overwritten=False,max_component_score_replay_error=max(float(x['max_abs_score_error']) for x in replay),
  max_component_query_primary_replay_error=max(x['max_query_primary_error'] for x in primary_replay),
  decision='NO_GO',train_oof_scope='probe only, not frozen host',pointwise_query_bootstrap=2000)
 js('FINAL_VERIFICATION.json',completeness);(SRC/'FINAL_VERIFICATION.json').write_text(json.dumps(completeness,indent=2),encoding='utf8')
 readme=['# 66号上下文纠错只读审计已完成','',
  '结论NO_GO：未发现能超过普通加性结构强控制、并跨同质/真实异质数据复现的上下文条件纠错机制。原FULL和局部性能信号保留。神经训练0，test关闭，.245未连接；36个既有checkpoint仅只读推理，CPU诊断拟合按用户第7/8项进行。',
  '', '七项交付：CONTEXT_RANK_RESCUE_ANALYSIS.md、CONTEXT_DAMAGE_ANALYSIS.md、CROSS_DATASET_FAILURE_PATTERNS.md、TRAIN_ONLY_CONDITIONAL_PROBE.md、NOVELTY_RISK.md、GO_NO_GO.json、NEXT_EXPECTED_STEP.md。',
  '', '全部原始验证评分沿用65号，不以本轮新前向替换历史排名。逐查询、见证边和分解位于本地archive66/analysis/QUERY_AUDIT_*.npz；训练候选评分、特征与CPU模型记录位于archive66/data。仓库analysis目录镜像小型CSV/JSON，避免复制大型推理缓存。',
  '', '注意：BENEFIT_SIGN_PREDICTABILITY.csv的旧active-subset AUC已被标记为不可靠，不能作为机制证据；采用FULL_QUERY_RISK_DIAGNOSTICS.csv。CPU原状态中的9项负例长度错误已按vendor实际消费前缀修复，原日志保留；HGB候选OOF亦修正为canonical事实分折，旧记录保留，最终验证预测逐值未变。没有重跑或修改历史神经实验。',
  '', '本轮工作区经Git核验DCDLP-main；workspace_info/execution_output未挂载，按既有授权通过本地Git、实际结果文件list/read完成审查。']
 report('README_FIRST.md',readme)
 # Mirror compact artifacts and the exact analysis source; never alter65 data.
 dest=SRC/'analysis';dest.mkdir(exist_ok=True)
 for f in A.iterdir():
  if f.suffix in ['.md','.csv','.json']:shutil.copy2(str(f),str(dest/f.name))
 for name in ['audit66_prepare.py','audit66_cpu_launch.py','audit66_fetch.py','audit66_analyze.py','audit66_report.py']:
  shutil.copy2(str(Path('E:/Z')/name),str(A/name))
 for f in SRC.glob('*.py'):shutil.copy2(str(f),str(OUT/f.name))
 print(json.dumps(completeness))

if __name__=='__main__':main()
