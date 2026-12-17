import json,statistics,shutil
from pathlib import Path
A=Path('E:/Z/后续实验结果_20261018/43_L3_RESP_SET_COLLAB100_20261021');O=A/'complete_analysis';D=json.loads((O/'ANALYSIS_DATA.json').read_text());M=['hits50','hits10','hits20','hits100','global_pool_mrr','auc','ap','ce'];ARMS=['M0','RESP_SET','RAW_SET','NCNC','BUDDY','SOC']
def table(header,rows):return '|'+ '|'.join(header)+'|\n|'+ '|'.join(['---']*len(header))+'|\n'+''.join('|'+ '|'.join(str(v) for v in row)+'|\n' for row in rows)
def avg(arm,epoch=100):return next(v for v in D['means'] if v['arm']==arm and v['epoch']==epoch)
def delta(control,metric,epoch=100):return next(v for v in D['paired'] if v['control']==control and v['metric']==metric and v['epoch']==epoch)
def main():
 text='''# RESP_SET：ogbl-collab百轮三种子完整结果与研究判断

日期：2026-10-22。任务L3_RESP_SET_COLLAB100_20261021。9/9次训练全部完成100轮，GPU已空闲，本轮无OOM。以下全部为既定validation结果，test未访问。本次只取回和分析结果，没有新增训练、图表或论文修改。

## 1. 结论与当前L3定位

**建议保留RESP_SET作为新L3，并继续补齐数据集覆盖。** 现有证据支持一个边界清楚的方法价值：同容量、同初始化的集合编码器使用删除响应输入，比当前原始cosine输入在collab的global-pool MRR、AUC、AP、CE及Hits@100上取得3/3种子改善；此前CiteSeer的同容量AUC比较也为3/3正向。它已有跨两类网络的范围化输入设计证据。

对同宿主M0，最稳定的本轮组件收益是Hits@20：+0.007262，3/3；但官方主指标Hits@50为−0.004993，0/3，Hits@100也为0/3，MRR为−0.019639，1/3。不能写成“新L3在collab稳定提高主指标或总体排名”。

外部完整系统竞争力仍应保留：对BUDDY100的Hits@50 +0.014241、3/3；对NCNC100的Hits@10/20、MRR、AUC、AP均3/3胜出，但Hits@50 −0.012017、1/3，CE明显更差。系统包含I1/I2，上述全部外部差值不能归因于新L3。

这支持继续收敛到RESP_SET，不支持立即重新发散十个变体，也不能直接宣布原创性或因果机制全部成立。当前不需要所有指标胜出作为保留门槛；应把有效指标和不利结果一起保留。

## 2. 本批设计及数据来源

ogbl-collab官方既有time split，训练图为既有无权简单图处理，不输入validation边。验证60084正例、100000共享负例；官方主指标Hits@50。global-pool MRR不是引用网络每正例20负例MRR。三种子0/1/2、固定100轮最终checkpoint为主终点，20/50轮为同次训练诊断。

- M0：原NCNC+R/G/P融合宿主，移除独立33参数语义评分头；原r仍在I2门控中。因此M0不是“完全没有原L3信息”。
- RESP_SET：M0加1169参数删除响应集合头，逐端点邻居事件的Δq/Δb与degree/role/coherence经共享映射、端点/共同事件上下文、交换不变读出形成残差。
- RAW_SET：相同集合结构、参数和初始化，只把前两通道改为cross/own cosine；训练拟合归一化各按相同规则执行。
- NCNC/BUDDY：复用历史SOC_EXTERNAL_LONG100_20261020同输入、固定负采样池、100轮适配复现；不是新重训或官方榜单最优复现。
- SOC：历史“原始L3+二阶SOC分支”完整系统作参考，不能把它叫成单独的原始L3。

每种子训练正例及固定训练负例在100轮复用。无新划分、无最优epoch选择、无test调参；同epoch不等于同算力，三种子是同图划分的重复训练。

## 3. 固定100轮完整均值

三种子的算术均值；越大越好，CE除外。全部样本标准差见下一表和CSV。

'''
 text+=table(['模型','Hits@50','Hits@10','Hits@20','Hits@100','global MRR','AUC','AP','CE↓'],[[a]+['%.6f'%avg(a)[m] for m in M] for a in ARMS])
 text+='\n样本标准差（n=3、ddof=1）：\n\n'+table(['模型']+M,[[a]+['%.6f'%avg(a)[m+'_sd'] for m in M] for a in ARMS])
 text+='''
## 4. 逐种子：本批9个新拟合

'''+table(['模型','seed']+M,[[a,s]+['%.6f'%next(v for v in D['per_seed'] if v['arm']==a and v['seed']==s and v['epoch']==100)[m] for m in M] for a in ARMS[:3] for s in range(3)])
 text+='''
外部参考的逐种子数据同样保存在PER_SEED_ALL_BUDGETS.csv，包含所有不利种子，未筛选。均值不代表每个种子都正向。

## 5. 关键配对比较

各单元格为RESP_SET−对照；括号为有利种子数/3。CE差值小于零才有利。

'''
 text+=table(['对照']+M,[[control]+['%+.6f（%d/3）'%(delta(control,m)['mean_delta'],delta(control,m)['wins']) for m in M] for control in ['M0','RAW_SET','NCNC','BUDDY','SOC']])
 text+='''
### 同容量RAW_SET说明了什么

MRR +0.027040、AUC +0.004102、AP +0.004643、CE −0.150885，全部3/3；Hits@100也3/3。两者总参数41064完全相同、新头1169参数相同、共享宿主和新增头初始化相同、训练负例相同。这些增益不是“只加了更多参数”的比较。

Hits@50均值+0.003146，但逐seed差+0.022219/−0.008471/−0.004311，只有1/3，均值主要由seed0贡献。不能把同容量主指标写成稳定胜出。

RAW_SET最终训练损失通常更低，而validation的CE、AUC、AP更差，符合原始通道更易拟合训练、泛化更弱的现象。删除响应是一种有用的计算变换和归纳偏置；这不证明普通网络在表示上绝不能恢复同样信息，也不把归一化/优化效应从特征设计中完全分离。

### 相对M0说明了什么

Hits@20逐seed增加0.009154/0.003528/0.009104，全部正向。相对M0的AUC均值+0.000811，2/3；AP+0.000154，只有1/3。长预算100轮并没有把这些分类收益扩大成普遍排名收益。

Hits@50和Hits@100相对M0全部下降，MRR下降主要由seed0/1贡献。模块保留价值主要是特定阈值与输入设计，而不是笼统的整体排序提升。

## 6. 逐查询阈值变化

对同一组60084正例，比较两模型各自官方负例分数阈值；promoted/demoted是相应top-K集合的进入/退出查询，不是因果解释。同一查询会在不同种子重复出现，不能将三个种子的数量视为独立新样本。

'''
 tr=[v for v in D['query_transitions'] if v['control']=='M0' and v['k'] in [20,50]]
 text+=table(['对照','seed','K','进入TopK','退出TopK','净增加'],[[v['control'],v['seed'],v['k'],v['promoted'],v['demoted'],v['net_queries']] for v in tr])
 text+='\nHits@20平均每种子净增%.1f条正例；Hits@50平均净增%.1f条（即减少）。这是截止位置的取舍，不能把Hits@20提高直接改写成MRR或所有top-K提高。\n'%tuple(statistics.mean(v['net_queries'] for v in tr if v['k']==k) for k in [20,50])
 text+='''
## 7. 预算稳定性：全部固定检查点

'''
 text+=table(['轮数','对照','ΔHits50（胜）','ΔHits20（胜）','ΔMRR（胜）','ΔAUC（胜）','ΔAP（胜）'],[[ep,control]+['%+.6f（%d/3）'%(delta(control,m,ep)['mean_delta'],delta(control,m,ep)['wins']) for m in ['hits50','hits20','global_pool_mrr','auc','ap']] for ep in [20,50,100] for control in ['M0','RAW_SET']])
 text+='''
RESP_SET对RAW_SET的AUC/AP在20/50/100轮全部3/3正向，是最稳定的一条输入设计证据；Hits@50则20轮0/3、50轮3/3、100轮1/3，不宜选50轮替换原定100轮主结果。对M0的AUC20/50轮3/3、100轮2/3；更长训练不自动意味着主指标更好，不建议仅继续加轮数来补主指标。

## 8. 和CiteSeer已有证据合起来看

此前CiteSeer100：RESP_SET−RAW_SET AUC +0.002230、3/3；MRR只有+0.000492、1/3。此次collab100同容量AUC +0.004102、3/3，MRR也3/3正向。可以说删除响应输入对同容量原始输入控制的AUC价值已在引用网络与合作网络上观察到。

CiteSeer相对M0的MRR +0.006542、3/3；collab却为−0.019639、1/3，说明“新L3提升MRR”的跨数据集说法不成立。Cora/PubMed尚未完成当前RESP_SET版本的同宿主三臂百轮比较，不能用旧SOC/LOO/ROLE指标填补这一空白。

CiteSeer来源：E:/Z/后续实验结果_20261018/41_L3_RAW_SET_CONTROL100_20261021/complete_analysis/RAW_SET完整对照与L3最终保留判断.md。

## 9. 参数、资源与成本边界

M0总参数39895；RESP_SET和RAW_SET均41064，增加1169（相对M0约2.93%）。两种新头的实测峰值GPU allocated约6303–6304MiB，M0约2455MiB。主要新增内存来自预加载全候选事件银行，不应仅凭参数少称端到端低成本。

117547022条事件、8列float32，缓存3761504704字节（3.76GB，约3.50GiB）；CPU特征构建124.17秒，32个Numba线程。事件不截断、不采样，权重文件不包含这份缓存。RAW_SET和RESP_SET共享同规格缓存。

所有逐种子的训练时长、记录总时长和显存见RESOURCE_PER_SEED.csv。运行时两worker交错，RAW_SET seed2最后阶段有较少竞争；记录总时长还排除了模型/事件银行加载，RESP_SET seed0另包含错误广播评估开销。因此这些数据只作实际运行描述，不宣称独占GPU的公平耗时优势，不用seed0错误评估时间推断方法正常成本。真正端到端独占计时可留到最终模型冻结后的成本补充，不在本次新增实验。

## 10. 完整性、错误修正与文件

已取回144个文件、9份最终权重和用于主分析的27份正确评分，下载字节数/哈希核对通过。每份评分60084正例、100000负例，27份的8指标从原始分数独立重算，最大误差2.22e-16；配对宿主初始化、固定负例池哈希、RESP/RAW新增头初始化和参数量匹配通过。9次均100轮，未发生OOM重试。服务器GPU空闲、磁盘仍有约17.5GiB。

RESP_SET seed0旧评估存在(B,1)+(B,)广播为(B,B)的问题；训练multidomainforward原本正确。旧评分已备份，按批矩阵对角线恢复的正确分数经原100轮权重完整validation重算核对，Hits完全一致。主分析只读取corrected_validation_v1下的修正结果，旧RESP_SET seed0 result.json中的原validation字段不得使用。新代码已固定reshape并检查每候选一个分数。

主分析目录complete_analysis：
- PER_SEED_ALL_BUDGETS.csv：所有模型逐种子20/50/100轮8指标。
- MEAN_SD_ALL_BUDGETS.csv：均值、样本标准差。
- PAIRED_ALL_BUDGETS.csv：每种子差、均值差、胜出数。
- QUERY_THRESHOLD_TRANSITIONS.csv：完整Top10/20/50/100集合变化。
- RESOURCE_PER_SEED.csv、FINAL_INTEGRITY.json、METRIC_REPLAY.json、ANALYSIS_DATA.json。
- final_20261022保留正确评分、9个权重、代码和原始日志；FINAL_DOWNLOAD_MANIFEST/VERIFICATION记录144个文件校验。

## 11. 下一步建议（本次不启动）

冻结当前RESP_SET，不再扩大collab变体搜索；优先补Cora、PubMed的同宿主M0/RESP_SET/RAW_SET，沿用固定协议并复用完全匹配记录，以形成当前模型四数据集覆盖。已有NCNC/BUDDY100外部结果继续复用。随后再决定是否补当前完整系统的L1/L2消融与外部方法空缺。

当前能保留的论文论点是“候选删除响应集合编码在匹配控制下改善特定判别/排序指标，并与融合宿主形成有范围的互补”；不能写“所有网络主指标提升”“唯一机制已证明”或“世界首次删除影响/集合编码”。已有近邻文献审查的未决项仍在，性能不构成原创性证明。暂不画图、改论文或访问test。
'''
 (O/'RESP_SET_COLLAB完整结果与L3判断.md').write_text(text,encoding='utf8')
 decision=dict(status='COMPLETE',task='L3_RESP_SET_COLLAB100_20261021',completed=9,epochs=100,performance_signal='SCOPED_METRIC_GAINS',retain_L3=True,collab_primary_vs_M0=dict(delta=delta('M0','hits50')['mean_delta'],wins=0),same_capacity_response_input_gain_metrics=['global_pool_mrr','auc','ap','ce','hits100'],same_capacity_primary_metric_wins=1,M0_hits20_wins=3,novelty_status='NOT_CONFIRMED',cross_dataset_coverage='CiteSeer and collab only for current RESP_SET',test_opened=False,new_training=False,next_step='USER_DECIDES_NEXT_EXPERIMENT')
 (O/'RESEARCH_DECISION.json').write_text(json.dumps(decision,indent=2),encoding='utf8')
 handoff='''STATUS: EXECUTED
TASK: L3_RESP_SET_COLLAB100_20261021
WORKSPACE: DCDLP-main
COMPLETED: 9/9 × 100 epochs
FINAL_METRIC_REPLAY: PASS (27 score files, max error 2.22e-16)
DOWNLOAD_INTEGRITY: PASS (144 files)
RESP_SET_HITS50: 0.624936 ± 0.010807
RESP_SET_VS_M0_HITS50: -0.004993, 0/3
RESP_SET_VS_M0_HITS20: +0.007262, 3/3
RESP_SET_VS_RAW_MRR: +0.027040, 3/3
RESP_SET_VS_RAW_AUC: +0.004102, 3/3
RESP_SET_VS_RAW_AP: +0.004643, 3/3
RESP_SET_VS_RAW_CE: -0.150885, 3/3
RESP_SET_VS_NCNC_HITS50: -0.012017, 1/3
RESP_SET_VS_BUDDY_HITS50: +0.014241, 3/3
L3_DECISION: RETAIN_WITH_SCOPED_CLAIMS
NOVELTY: NOT_CONFIRMED
CURRENT_RESP_SET_DATASETS: CiteSeer, ogbl-collab
SERVER_TRAINING: FINISHED
TEST_OPENED: NO
NEW_TRAINING_THIS_TURN: NO
FIGURES_OR_MANUSCRIPT_UPDATED: NO
NEXT_EXPECTED_STEP: USER_DECIDES_NEXT_EXPERIMENT

Read complete_analysis/RESP_SET_COLLAB完整结果与L3判断.md and ANALYSIS_DATA.json. Use corrected RESP_SET seed0 metrics; raw original seed0 result.json validation is invalid. All records and original failure logs preserved. Do not automatically start new experiments.
'''
 (A/'C2C_HANDOFF.md').write_text(handoff,encoding='utf8');(A/'README_FIRST.md').write_text('9/9全部完成并取回。完整分析见complete_analysis/RESP_SET_COLLAB完整结果与L3判断.md。结论：保留RESP_SET的范围化收益，官方Hits@50对M0/NCNC仍不占优。全部CSV含不利结果，test未访问，本次无新增训练/画图/论文修改。\n',encoding='utf8')
 shutil.copy2('E:/Z/resp43_final_analyze.py',O/'reproduce_analysis.py');shutil.copy2(__file__,O/'reproduce_report.py')
 print('FINAL_REPORT_SAVED',str(O));print('TOP20_NET',[v['net_queries'] for v in tr if v['k']==20]);print(json.dumps(decision))
if __name__=='__main__':main()
