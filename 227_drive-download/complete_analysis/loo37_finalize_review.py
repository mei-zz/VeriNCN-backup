"""Archive closeout and evidence-linked human-readable summary; no experiments."""
import json,sys,shutil
from pathlib import Path
sys.path.insert(0,'E:/Z');import loo37_complete_analysis as a
r=a.A;d=a.D;sg=json.loads((d/'ROLE_POSTHOC_SUBGROUPS.json').read_text(encoding='utf-8'));report=d/'LOO十项增强完整结果与方向判断.md';text=report.read_text(encoding='utf-8')
text=text.replace('因此更适合写“稀有角色群的语义非加性补充”','因此更适合写“角色条件的语义非加性补充”').replace('限定稀有角色群','限定角色条件及Cora/AP证据')
extra=['## 角色覆盖与事后查询子群解释','','2.68%是Cora全部唯一验证候选的覆盖率，不能理解为正样本中也稀少。冻结特征在106/263个正样本非零（40.30%），在42/5260个负样本非零（0.80%）。对照ROLE_RANDOM保持对应群大小及可用条件，因而其差异不单是“有没有角色群”的指标。总体实际改变2.41%，约占有特征候选的89.87%。','','将正查询按其冻结ROLE特征是否非零分组，每个查询仍保留原来的20个负样本：','','|正查询子群|数量|ROLE AP|旧LOO AP|随机群AP|ROLE MRR|旧LOO MRR|','|---|---:|---:|---:|---:|---:|---:|']
for label,title in [('positive_has_role_feature','有角色特征'),('positive_no_role_feature','无角色特征')]:
 z={x['arm']:x for x in sg['summary'] if x['subgroup']==label};extra.append('|%s|%d|%.6f|%.6f|%.6f|%.6f|%.6f|'%(title,z['ROLE_COALITION']['positive_count'],z['ROLE_COALITION']['ap'],z['LOO_INFLUENCE']['ap'],z['ROLE_RANDOM']['ap'],z['ROLE_COALITION']['mrr'],z['LOO_INFLUENCE']['mrr']))
extra+=['','有角色特征查询的AP比旧LOO+0.002437、比随机群+0.002012；无角色特征查询AP比旧LOO−0.000279、比随机群−0.001243。有角色查询MRR已近0.985，本轮没有提高它。这支持把观测效果解释为角色条件下的全局分数分离/AP改善，而不能声称改善困难查询MRR。AP在不同子群的重算结果不可加权相加还原总体AP；主网络联合更新也不支持把差异直接归因为单一局部机制。此分析仅描述已有验证输出，未按子群重新训练/选择参数，也不是新的盲测。原始逐seed保存ROLE_POSTHOC_SUBGROUPS_PER_SEED.csv。','']
if '## 角色覆盖与事后查询子群解释' not in text:text=text.replace('## 后续如何收敛','\n'.join(extra)+'\n## 后续如何收敛')
report.write_text(text,encoding='utf-8')
integrity=json.loads((d/'FINAL_INTEGRITY.json').read_text(encoding='utf-8'));fetched=dict(state='COMPLETE_COLLECTED_ANALYZED',completed=243,epochs=100,weights=integrity['local_weights'],scores=integrity['local_scores'],probes=integrity['local_probes'],test_opened=False,source_and_parent_hashes_verified=True,all_final_score_metrics_replayed=True,report=str(report),priority='ROLE_COALITION_CORA_AP',new_training=False,new_plots=False)
a.write(r/'COMPLETE_DATA_INDEX.json',fetched)
readme='''# 本轮243次实验全部完成，结果已取回

当前权威科学报告：[LOO十项增强完整结果与方向判断.md](complete_analysis/LOO十项增强完整结果与方向判断.md)。全部训练为100轮，Cora/PubMed/CiteSeer各3个配对种子，固定100终点，无test。共243个新模型权重、2673份scores、2673份分支探针。243份最终六指标独立重算一致；源码/输入哈希及100轮负采样序列核对一致；本轮无OOM。服务器GPU计算进程已退出。

**首选保留ROLE_COALITION/Cora AP**：0.797613，相对旧LOO+0.001532（三种子均正），对容量+0.004759（三种子均正）；随机群+0.000563（2/3），尾段保留。角色特征覆盖40.3%的正样本，子群AP相对旧LOO/随机群均改善；不改善该子群MRR。它是范围清晰的探索线索，不能宣布普遍提升或机制唯一成立。

次级保留EGO_INFLUENCE/CiteSeer AP、TAYLOR_REMAINDER/CiteSeer MRR/AUC、DIRECTIONAL_LEVERAGE/PubMed固定100轮MRR，完整边界与不利对照见报告。严禁把各数据集最好的不同候选拼成一个已冻结模型。

完整数字：reports/ALL_PER_SEED.csv、ALL_MEAN_SD.csv、PAIRED_CONTRASTS.csv、TAIL50_100_PAIRED.csv、CLASS_CE.csv。重点与外部NCNC/BUDDY100轮比较：complete_analysis/FOCUSED_LEADS_WITH_TAIL.csv、EXTERNAL100_PER_SEED.csv、EXTERNAL100_PAIRED.csv；子群：ROLE_POSTHOC_SUBGROUPS.json及逐seedCSV；重算与完整性：FINAL_INTEGRITY.json；本轮结果：results/。每个正查询20个负候选，结果不是全图排名或新test。

最新交接：complete_analysis/C2C_FINAL_REVIEW.json，C2C_CLOSEOUT.md，COMPLETE_DATA_INDEX.json。启动时的C2C_HANDOFF与8/243、194/243快照均为历史记录。没有新训练、test、作图、论文更改或后续候选自动启动。等待用户研究决定。原L3与既有方法保留。
'''
(r/'README_结果已完成.md').write_text(readme,encoding='utf-8')
close='''# C2C CLOSEOUT

STATUS: EXECUTED
TASK: L3_LOO_TEN100_20261021_ANALYSIS
WORKSPACE: DCDLP-main
COMPLETE: 243/243
EPOCHS: 100_ALL_RUNS
RESULTS_COLLECTED: YES
FINAL_SCORE_REPLAY: PASS_ALL243_SIX_METRICS
OOM: NONE
PRIORITY: ROLE_COALITION_CORA_AP
PERFORMANCE: SCOPED_EXPLORATORY_GAINS
MECHANISM: PARTIAL_SUPPORT_WITH_LIMITATIONS
NOVELTY: NOT_CONFIRMED
SECONDARY: EGO_INFLUENCE_CITESEER_AP;TAYLOR_REMAINDER_CITESEER_MRR_AUC;DIRECTIONAL_LEVERAGE_PUBMED_FIXED100_MRR
EXTERNAL_REFERENCES: NCNC_BUDDY_FIXED100_MATCHED_INPUTS_18_RUNS_REUSED
VALIDATION_NEGATIVES_PER_POSITIVE: 20
TEST_OPENED: NO
NEW_TRAINING: NO
HISTORICAL_METHODS_MODIFIED: NO
PLOTS_OR_MANUSCRIPT_UPDATED: NO
NEXT_EXPECTED_STEP: USER_RESEARCH_DECISION

ROLE CoraAP0.797613,vsoldLOO+.0015323/3;CAP+.0047593/3;ROLE_RANDOM+.0005632/3. TailpositivevsoldLOO/LOODUP/RESPONSE_GENERIC/random. CoraMRRnotimproved. Featureavailable106/263positive40.3%,42/5260negative0.8%;frozenfeatureposthocpositive-querysubgroupAPROLE.961118vsoldLOO.958681/random.959106;no-featureAPslightlynegative. No independent split or causal proof.

EGO CiteAP.861282vsoldLOO+.0052453/3,permutation+.0050642/3;tailversusoriginal/CAPnegativeandGEOMETRYAPhigher. TaylorCiteMRR.919754vsNO+.0052073/3,CAP+.0026382/3,oldLOO+.004341butonly1/3positive(seed2dominates);RAW_FOURMRR.922626higher. DirectionPubMRR.953464vsoldLOO+.0025103/3,butshuffle+.000200andtailshuffle−.0003510/3. No universalnewLOOupgradeclaim. No further experiment auto-started.
'''
(r/'C2C_CLOSEOUT.md').write_text(close,encoding='utf-8')
entry='''

## LOO ten-enhancement full100 complete and analyzed —2026-10-21

TaskL3_LOO_TEN100_20261021 COMPLETE243/243,noOOM,serverGPUidle/no computeprocess. All243weights/2673scores/2673branchprobeslocalarchive37. Source/parenthashesPASS,all100negativehashesmatcholdLOO,paired9initialhostcohortsconsistent,inputhashesmatch;final243sixmetricsindependentreplaymax4.44e-16. Validation20negativesperpositive(!),not100negativesorfullranking;100meansfixedepochs. No newtraining/test/split/plot/manuscriptchange incloseout. ExistingNCNC/BUDDYfixed10018referencesmatchedinputsreusedforcontext,sameepochsnotcompute-equivalenceornewbranchnecessity.

PriorityROLE_COALITION/CoraAP.797613;vsoldLOO+.0015323/3,vsCAP+.0047593/3,LOODUP+.0021933/3,RESPONSEGENERIC+.0020552/3,ROLE_RANDOM+.0005632/3. Tailcorresponding+.002272/+.000915/+.000855/+.000660meanpositive. MRR.870791belowoldLOO.871824/CAP.873714. Roleproperoverallcandidatecoverage2.68%,butpositive106/26340.30%,negative42/52600.80%;do notsayrolecoverageonlyrarepositives. PosthocpositivequerysubgroupAPROLE.961118,oldLOO.958681,random.959106;nofeatureAPROLE.665146oldLOO.665425/random.666389. RolefeaturegroupMRR.984801unchangedvsoldLOO;APnotadditivedecomposition. Interpretcandidate-role-conditionedsemanticnonadditivity,notcausaloruniversalgain. Group/taylor/influencepriorartremainrisks.

SecondaryCiteEGOAP.861282vsoldLOO+.0052453/3,permutation+.0050642/3,OLDEGO+.0017242/3;tailoldLOO/permpositivebutvsNO/CAPnegative,GEOMETRY_GENERICAP.862051higher. TaylorCiteMRR.919754vsNO+.0052073/3,CAP+.0026382/3,oldLOO+.004341only1/3(seed2+.015844);linear/shuffleall3positive;AUC.984208< CAP.984245slightly. RAW_FOURCiteMRR.922626higherthanall10. DirectionPubMRR.953464vsoldLOO+.0025103/3,NO+.0006583/3,CAP+.0004812/3,shuffle+.0002002/3buttailshuffle−.0003510/3,degreecoherenceMRR.953537higher. MatchedreplacementCoraAPpositiveplusCitMRRexploratory;notcapacityuniversal. PairSynergyCiteMRR.917699equalsPAIR_RANDOM.917700,noevidenceinfluentialpairchoice. Retainscopedleads,nouniversalupgradeclaim,noautotrain.

ReadE:/Z/后续实验结果_20261018/37_L3_LOO_TEN100_20261021/README_结果已完成.md;complete_analysis/LOO十项增强完整结果与方向判断.md,FINAL_INTEGRITY.json,FOCUSED_LEADS_WITH_TAIL.csv,ROLE_POSTHOC_SUBGROUPS.json,EXTERNAL100_PAIRED.csv,C2C_FINAL_REVIEW.json;rootC2C_CLOSEOUT.md. Allseed/allmetricsunderreports,weights/scores/probesunderresults. Source/helpersreadonlyretained. Historicallaunch8/243andstatus194/243supersededbycomplete. NextUSER_RESEARCH_DECISION;recommendfocusedROLEnecessaryablationandcostonlyifuserauthorizes,notnewtenvariantsornewtest. Nofigures/paperauto.
'''
for path in [Path('E:/Z/CURRENT_RESEARCH_STATE.md'),a.h.ROOT/'CURRENT_RESEARCH_STATE.md']:
 with path.open('a',encoding='utf-8') as z:z.write(entry)
for src in ['E:/Z/loo37_complete_analysis.py','E:/Z/loo37_role_subgroup.py','E:/Z/loo37_finalize_review.py']:shutil.copy2(src,str(d/Path(src).name))
print(json.dumps(fetched))
