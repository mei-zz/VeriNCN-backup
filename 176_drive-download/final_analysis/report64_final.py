# coding: utf-8
from pathlib import Path
import csv,json,shutil,time
import numpy as np
from converge64_inventory import OUT
P=OUT/'final_analysis';REPO=Path('E:/我的资料库/Documents/Downloads/DCDLP-main');M=REPO/'FIXED_MODEL_CONVERGENCE_20261025/final_analysis'
def read(n):return list(csv.DictReader((P/n).open(encoding='utf-8-sig')))
def put(n,s):(P/n).write_text(s.strip()+'\n',encoding='utf8')
def js(n,x):put(n,json.dumps(x,ensure_ascii=False,indent=2))
def fmt(v):return '%.6f'%float(v)
def pp(v):return '%+.4f'%(100*float(v))
def ci(r,scale=1):return '[%+.6f, %+.6f]'%(float(r['ci95_low'])*scale,float(r['ci95_high'])*scale)
if __name__=='__main__':
    completion=json.loads((P/'ANALYSIS_COMPLETION.json').read_text());assert completion['unique_cells']==75 and not completion['numeric_warnings']
    means=read('MEAN_SD_ALL_METRICS.csv');contrasts=read('PAIRED_QUERY_BOOTSTRAP.csv');aux=read('AUXILIARY_PAIRED_QUERY_BOOTSTRAP.csv');cost=read('COST_PER_FIT.csv');strata=read('RESCUE_DAMAGE_AND_CN_STRATA.csv');raw=read('ALL_PER_SEED_METRICS.csv')
    DS=['cora','citeseer','pubmed','collab','hgb_pubmed'];ARM=['FULL','COUNT','COS_CONTEXT','NCNC','HGNN_STAR']
    label={'cora':'Cora / MRR','citeseer':'CiteSeer / MRR','pubmed':'Planetoid PubMed / MRR','collab':'ogbl-collab / Hits@50','hgb_pubmed':'HGB-PubMed / head-group MRR'}
    primary='| 网络 / 主指标 | FULL | COUNT | COS_CONTEXT | NCNC | HGNN_STAR |\n|---|---:|---:|---:|---:|---:|\n'
    for ds in DS:primary+='| '+label[ds]+' | '+' | '.join(fmt(next(r['primary_mean'] for r in means if r['dataset']==ds and r['arm']==a)) for a in ARM)+' |\n'
    primarydiff='| 网络 | FULL−COUNT / 正向seed | FULL−COS / 正向seed | FULL−NCNC / 正向seed |\n|---|---:|---:|---:|\n'
    for ds in DS:
        parts=[]
        for a in ['COUNT','COS_CONTEXT','NCNC']:
            r=next(r for r in contrasts if r['dataset']==ds and r['method']=='FULL' and r['reference']==a and r['metric']=='primary');parts.append(pp(r['delta'])+' pp / '+r['positive_seeds']+'/3')
        primarydiff+='| '+label[ds]+' | '+' | '.join(parts)+' |\n'
    ap='| 网络 | FULL−COS AP | 查询配对95%CI | 正向seed |\n|---|---:|---|---:|\n'
    for ds in DS:
        r=next(r for r in aux if r['dataset']==ds and r['reference']=='COS_CONTEXT' and r['metric']=='ap');ap+='| '+label[ds].split(' / ')[0]+' | '+fmt(r['delta'])+' | '+ci(r)+' | '+r['positive_seeds']+'/3 |\n'
    decomp=json.loads((P/'HGB_AUC_DECOMPOSITION_MEANS.json').read_text());F=decomp['FULL'];N=decomp['NCNC'];w=F['within_head_pair_fraction'];cross_part=(1-w)*(F['cross_head_auc']-N['cross_head_auc']);total=F['global_auc']-N['global_auc'];cross_share=cross_part/total
    js('HGB_AUC_DECOMPOSITION_INTERPRETATION.json',dict(within_head_pair_fraction=w,cross_head_pair_fraction=1-w,global_auc_delta=total,within_head_macro_auc_delta=F['within_head_macro_auc']-N['within_head_macro_auc'],within_head_macro_ap_delta=F['within_head_macro_ap']-N['within_head_macro_ap'],cross_head_comparison_contribution_to_global_auc_delta=cross_part,cross_head_share_of_global_auc_delta=cross_share,interpretation='fixed-score exploratory decomposition, not probability calibration or a causal mechanism'))
    results='''
# 64号固定主版本收敛实验：最终分析

**实验完成。整体判断为 LIMITED_GO：保留原始完整方法的范围化性能与上下文判别价值；不将当前版本推广为同质/异质通用排序增强，也不认定细粒度超边对表示普遍不可替代。**

75/75单元齐全：历史33组、新训练42组，均固定20轮、seed0/1/2。三台服务器已空闲，无未解决正式训练错误；.66的历史CiteSeer blocked项由恢复队列补齐。6份跨服务器结果副本按评分文件哈希去重，48份取回评分对应42次新拟合，未重复计数。75份指标重放最大误差4.44e-16。只用train/validation，test关闭，.245连接数0。

## 1. 主要指标结果

三种子均值；不同协议分开，不平均跨协议MRR。完整逐seed、样本SD及辅助指标在ALL_PER_SEED_METRICS.csv和MEAN_SD_ALL_METRICS.csv。

'''+primary+'''
差值以百分点(pp)表示：

'''+primarydiff+'''
### 同质网络

- 完整模型在三个引文网络均超过同20轮NCNC，三个数据集各3/3种子正向，表明系统存在可复现的实际收益。这是固定预算、既有候选协议的结论，不是所有训练预算或官方排行榜的SOTA结论。
- 相对COUNT，Cora只+0.001121、PubMed只+0.000732；CiteSeer+0.008971，但seed0为+0.029089，seed1为−0.006759，seed2为+0.004582。三个引文网络的FULL−COUNT查询区间均跨0，不能宣称细粒度超边对普遍必要。
- 相对同时替换路由和头部r的COS_CONTEXT，Cora MRR+0.021363、3/3，查询CI[+0.011285,+0.033097]；CiteSeer约持平，PubMed均值略低。
- collab主Hits@50相对COUNT/COS分别+0.007062/+0.004605，但均2/3种子正向；相对NCNC为−0.006069，0/3。FULL−COUNT的查询CI[+0.006313,+0.007795]条件于固定三个种子；逐seed为−0.002580/+0.019007/+0.004760，不能将窄查询区间解释成换训练seed必胜。

### 真实异质网络

HGB-PubMed固定r2 disease–disease，63109节点、4节点类型、10关系，原生200维文本属性。3356条验证正例归入2123个(source,r)查询组；主指标沿用适配协议中的组内第一个正例MRR。

- FULL−NCNC：−0.014314，0/3，查询CI[−0.020124,−0.008505]。
- FULL−COUNT：−0.009447，1/3，查询CI[−0.014497,−0.004919]，seed2下降−0.030225，对均值影响较大。
- FULL−COS：+0.002329，2/3，查询CI[−0.001073,+0.005783]，尚无稳健排序优势。

当前固定版本没有达到异质排序增强目标。该适配采用无向宿主投影及固定目标关系，合法三元组/逆边遮蔽属于输入正确性；没有训练新的关系敏感神经机制，不能据此主张异质关系算法创新。

## 2. 保留的判别信号

FULL相对COS的AP均值在五网均为正；前四网各3/3，HGB为2/3。具体如下：

'''+ap+'''
这是预定辅助指标上的有范围证据，未将AP事后改为本轮主指标。CiteSeer和HGB的查询AP区间跨0，不能声称五网AP均被独立确认。COS在路由与33参数头两处同时移除r，因此差值反映上下文差分的系统联合作用，不能全部归给独立L3头，也不能证明因果或排除所有普通几何解释。

HGB的FULL全局AUC0.846795高于NCNC0.814162，差+0.032634，3/3；查询配对CI[+0.007993,+0.058334]。同时FULL主MRR和组内平均AP/AUC更低，需明确其评价含义。

## 3. HGB全局判别与组内排序的区别

本次额外做了不拟合模型的评分分解：

| 指标 | FULL | NCNC |
|---|---:|---:|
| 全局AUC | 0.846795 | 0.814162 |
| 按查询组等权的组内AUC | 0.841174 | 0.866425 |
| 按查询组等权的组内AP | 0.918529 | 0.930928 |
| 组内正负配对数加权AUC | 0.822767 | 0.679703 |

全部全局正负比较中，约98.16%发生在不同查询组之间。FULL相对NCNC的全局AUC增量中，点估计约91.95%来自跨查询比较；部分大候选组的组内配对加权AUC也有改善，但多数查询等权后的指标更差。不能把全局AUC提升解释成普遍改善每个查询的候选排序；同样也不能否认它在既定总体正负判别上的真实数值收益。此分解是探索性描述，不是概率校准验证，不据此追加门控或新模型。

## 4. 超图贡献和基线边界

FULL在五网均值均超过HGNN_STAR，但NCNC本身也超过该HGNN适配基线；HGB的FULL−HGNN只有+0.005064、2/3且查询区间跨0。因此仅凭这组比较不能证明特殊超边对机制成立。

HGNN_STAR是普通HGNN归一化关联传播到本任务的适配，不是NSLR-HMANN/DHGNN官方复现，也没有做穷尽调参。固定20轮、原生属性、相同候选和适用mask构成公平预算比较，但没有证明其已达到最佳充分收敛性能。不能将击败这一基线包装成击败所有最近邻超图方法。

FULL−COUNT是R细粒度token与计数替代的比较，原始r在两者均保留；它与FULL−COS检验的问题不同。一个版本的系统收益不能自动拆成三个独立创新。

## 5. 错误修正与CN分层

全部逐seed纠错、破坏、四格重叠、MRR/Hits改变量见RESCUE_DAMAGE_AND_CN_STRATA.csv。

- Cora的FULL−COUNT在149个CN0查询上的MRR差三种子均为负（约−0.031410/−0.022807/−0.011769）；而FULL−COS同组均为正。当前证据更支持上下文输入的作用，不能推出细粒度超边对专门补足CN0。
- PubMed的FULL−COUNT与FULL−COS在CN0组均未稳定胜出。
- HGB中1034个组的全部正候选都为CN0；FULL−NCNC的该组主指标差三种子均负。其定义是head组的“全部正候选CN0”，与citation单正例查询分组分别报告。
- 本批是原始scalar版本，不能与53号冻结RESP/RAW在149查询上的探索结果合并成同一机制复现。

## 6. 统计和运行范围

主指标2000次查询级配对bootstrap；AP/AUC另用相同查询抽样索引的加权精确重算，带权基础指标复算误差3.33e-16。每次保留三训练种子对应列，所有方法共享索引，不把查询数乘3。HGB按(source,r)整组抽，collab共享负池固定。

区间条件于固定图、候选和这三个种子；不是跨图泛化区间，也未涵盖新的种子分布。图查询及HGB反向事实之间仍可能相关。这里给出逐项95%区间，不作多重比较调整，不使用其宣称所有探索性对照的整体显著性。所有种子和负向结果保留。

42次新拟合的训练段墙钟计时累计14327.3秒（约3.98小时），作业总记录计时累计14810.0秒；并行作业可重叠，不是GPU独占小时或整批墙钟。单拟合PyTorch记录峰值最大2455.3MiB，整体GPU占用还含并发、缓存与运行时。HGB精确缓存准备约274.0秒，约3170万压缩token保留15.5亿完整多重性；缓存/传输成本单独记录，不称免费。

旧复用记录部分未保存软件/逐轮trace字段，按来源与缓存协议复用；实际存在的输入、schedule、HGB初始backbone哈希均匹配，缺字段明确保留。三台新软件版本不同，受控HGB FULL/COUNT/COS同seed成组执行，记录实际硬件，不声称跨设备逐位训练一致。

## 7. 研究决策

**LIMITED_GO：保留固定方法及上下文差分的范围化判别价值，收窄论文主张。**

**NO_GO：当前版本的同质/异质通用排序增强、细粒度超边对普遍不可替代、以及新异质关系机制主张。**

建议停止追加L3变体，先围绕现有固定方法做贡献取舍和最近邻具体差异核验。将系统优势、结构表示必要性和上下文输入效用分别陈述，保留collab/HGB主指标负结果；不改本轮主指标，不按数据集拼接最佳版本。当前结果尚不是投稿就绪或新颖性优先权认证。
'''
    put('FINAL_ANALYSIS.md',results)
    js('DECISION.json',dict(overall='LIMITED_GO',scope='retain fixed method with conditional system/classification evidence; narrow claims',primary_citation_vs_NCNC='positive all three networks and all seeds',universal_homo_hetero_primary_improvement='NO_GO',fine_grained_hyperedge_pair_universal_necessity='NOT_ESTABLISHED',context_joint_classification_increment='SCOPED_POSITIVE_AUXILIARY_EVIDENCE',standalone_L3_attribution='NOT_IDENTIFIED_BY_THIS_COMBINED_COS_CONTROL',new_heterogeneous_relation_mechanism='NOT_TESTED_NOT_ESTABLISHED',submission_ready=False,novelty_priority_verified=False,new_training_started_for_analysis=False,test_opened=False))
    put('FAIRNESS_AND_FAILURE_AUDIT.md','''
# 公平性、完成度与失败记录

75单元＝42新拟合＋33历史复用，6个回传副本经哈希去重。48份新结果副本全部评分文件哈希核验；旧PubMed的FULL/COUNT/NCNC评分从已有本地17/20/01归档补齐，与复用元数据的validation严格一致，未重训。所有75份评分重新计算主/辅助指标，最大误差4.44e-16。

三台最终GPU空闲；主/助手/恢复/回传队列已结束。.66最初CiteSeer blocked项已恢复完成，不能据旧主状态否定实际75单元，也不能忽略真实结果缺口。本次实际缺失0、未解决正式训练错误0，启动输入路径/缓存/smoke小池错误全部保留。没有读取test数组，没有启动新训练。

PAIRED_INPUT_SCHEDULE_AND_INITIALIZATION_AUDIT.json列出15个dataset/seed块：所有已归档输入字段匹配，所有已归档逐轮负例trace匹配。HGB的FULL/COUNT/COS/NCNC初始backbone哈希逐seed一致。旧collab等记录缺逐轮trace字段，依据固定源码/输入版本/同一缓存协议复用，不虚构缺失字段。

COS同时替换路由与独立头的r；COUNT替换R分支但保留r；HGNN_STAR适配与主模型架构/参数数不同，不冒充同容量机制控制。保持五网络的原评价协议；HGB采用单独冻结适配协议，不与官方榜单或citation MRR直接平均。

所有来源路径、逐seed分数、配对区间、CN分层和成本已保存。执行服务workspace_info/execution_output未挂载，按既有授权使用本地Git核验及文件list/read/diff审查，不仅采用终端摘要。
''')
    put('NEXT_EXPECTED_STEP.md','''
# 下一步

1. 固定本轮FULL版本及全部正负结果，停止追加新的响应/残差/高阶交互变体。
2. 论文候选贡献收窄为：图派生结构证据与语义上下文的联合链接判别设计。将citation上的排序收益、上下文辅助AP信号、异质迁移的排序代价分别报告；不声称新原生高阶观测或异质关系敏感网络。
3. 复用已做的内部控制和最近邻审查，闭合具体差异：构图来源、候选表示、r使用位置、训练和评分方式；当前HGNN_STAR不是最接近论文的正式复现，因此不能将最近邻比较视为全部完成。仅在确有一项关键缺口时再补匹配对照，不再先提出新模块。
4. 主张与最近邻区别能够成立后，整理实验报告与论文论证；原稿/图表是否恢复由用户决定。当前不自动写论文、不画图、不访问test。

若必须以“同质/异质通用排序提升”为论文核心，当前版本应停止该主张。HGB全局AUC正信号可保留，不能将AP/AUC事后改成这一轮的主终点。
''')
    new=[r for r in cost if r['reused']=='False'];js('COST_SUMMARY.json',dict(new_fits=len(new),training_segment_seconds_sum=sum(float(r['training_history_seconds']) for r in new),total_recorded_fit_seconds_sum=sum(float(r['total_reported_seconds']) for r in new),max_per_fit_torch_peak_mib=max(float(r['peak_gpu_mib']) for r in new),interpretation='summed overlapping per-fit wall times; not campaign wall clock or GPU-exclusive hours',HGB_cache_prepare_seconds=274.0454292297363))
    put('README_RESULTS_COMPLETE.md','''
# 64号实验已完成并分析

75/75单元齐全；42新训练、33复用；6个回传副本去重。原始评分、配置、负结果和启动失败记录完整保存，test关闭，.245未连接。

结论：LIMITED_GO，保留固定方法的条件性收益；通用同质/异质排序与高阶表示普遍必要性不成立。

先读FINAL_ANALYSIS.md与DECISION.json。全部逐种子指标ALL_PER_SEED_METRICS.csv，均值/SD见MEAN_SD_ALL_METRICS.csv；主要配对比较PAIRED_QUERY_BOOTSTRAP.csv，辅助AP/AUC见AUXILIARY_PAIRED_QUERY_BOOTSTRAP.csv；HGB全局/查询内差异见HGB_GLOBAL_AND_WITHIN_QUERY_DIAGNOSTIC.csv。

完整原始评分与查询贡献NPZ位于E:/Z/后续实验结果_20261018/64_FIXED_MODEL_CONVERGENCE_20261025/final_analysis。RESULT_SOURCE_INDEX.csv提供每个单元的实际来源，METRIC_REPLAY_AUDIT.csv给出重放误差。镜像目录只放文本/CSV/JSON/代码，避免重复复制原始大数组。
''')
    for name in ['fetch64_final.py','analyze64_final.py','aux64_bootstrap.py','audit64_pairing.py','diagnose64_auc.py','report64_final.py']:shutil.copy2(str(Path('E:/Z')/name),str(P/name))
    M.mkdir(exist_ok=True)
    for p in P.iterdir():
        if p.is_file() and p.suffix in ['.md','.csv','.json','.py']:shutil.copy2(str(p),str(M/p.name))
    print(json.dumps(dict(state='FINAL_ANALYSIS_COMPLETE',decision='LIMITED_GO',cells=75,report=str(P/'FINAL_ANALYSIS.md'),cross_head_auc_gain_share=cross_share),ensure_ascii=True))
