import json,csv,statistics
from pathlib import Path
A=Path('E:/Z/后续实验结果_20261018/31_L3_FROZEN_BRANCH_INTERVENTION_20261020');O=A/'analysis'
def read(name):
 with (O/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
S=read('MEAN_SD.csv');P=read('PAIRED_CONTRASTS.csv');D=read('DECOMPOSITION_MEAN.csv');G=read('DEGREE_GROUP_PAIRED.csv');Q=read('SHUFFLE_AND_MEAN_CONTROL.csv');N=dict(cora='Cora',citeseer='CiteSeer')
def sr(ds,arm,mode):return next(r for r in S if r['dataset']==ds and r['arm']==arm and r['mode']==mode)
L=['# 多Agent推进结果：冻结分支干预与贡献收敛','',
'2026-10-20。已实际完成12个既有100轮检查点的48组validation干预，**没有新增训练或optimizerstep**。全部数据取回，原始完整模型分数12/12逐值完全复现，参数状态不变。旧SOC队列保持停止，没有访问test、创建新划分、绘图或改论文。','',
'## 1. 当前最有价值的新结论','',
'**在这些既有检查点中，WITNESS分支包含有助于排序的逐候选信息，不能仅用全局常数或host-only分数解释。** 对Cora/CiteSeer关闭分支，MRR平均下降0.007004/0.004797；条件桶打乱分支输出，平均下降0.002914/0.008932。',
'但FOUR_LME也有相同类型的排序依赖，且CiteSeer更强；因此支持的是候选相关邻域证据的实际作用，不是WITNESS特定压缩公式独占、已完全排除容量因素或新颖性成立。',
'这项短分析补上了之前“完整系统更强，但新增头到底做了什么”的一部分缺口，优先级高于立刻新造一个公式。PubMed迁移建议暂未执行。','',
'## 2. 具体做了什么','',
'Cora、CiteSeer，WITNESS、FOUR_LME，seed0/1/2，全部使用原100轮checkpoint。每个检查点：FULL原样、BRANCH_OFF关闭分支、TRAIN_MEAN替换训练均值常数、CONDITIONAL_SHUFFLE无标签degree/cos桶内置乱。输入候选、host、权重全部固定。',
'TRAIN_MEAN由前五轮训练候选频率计算，不用验证标签，不声称是100轮实际频率；常数平移不改变排序，所以其MRR/AUC/AP与OFF相同是数学性质，不是另一份独立证据。桶置乱在唯一候选key上进行，重复key映射一致，不按标签分桶。','',
'## 3. 固定检查点的MRR','',
'| 数据集 | 分支形式 | FULL | OFF | 训练均值常数 | 条件置乱 |','|---|---|---:|---:|---:|---:|']
for ds in ['cora','citeseer']:
 for arm in ['WITNESS','FOUR_LME']:
  rr=[sr(ds,arm,m) for m in ['FULL','BRANCH_OFF','TRAIN_MEAN','CONDITIONAL_SHUFFLE']];L.append('| %s | %s | %.6f | %.6f | %.6f | %.6f |'%(N[ds],arm,*[float(r['mrr_mean']) for r in rr]))
L+=['','### FULL减对照：配对差异','',
'| 数据集 | 分支形式 | 对照 | MRR差值 | 胜出seed |','|---|---|---|---:|---:|']
for r in P:
 if r['metric']=='mrr' and r['control']!='TRAIN_MEAN':L.append('| %s | %s | %s | %+.6f | %s/3 |'%(N[r['dataset']],r['arm'],r['control'],float(r['mean_delta']),r['wins']))
L+=['',
'WITNESS在Cora对OFF3/3、对置乱2/3；CiteSeer对OFF2/3、对置乱3/3。不同seed和控制仍有不利结果，全部保存，不以均值替代逐seed稳定性。FOUR也在两数据集对OFF3/3，说明一般LME证据本身同样具有作用。','',
'## 4. 把历史总差分成两部分','',
'指标恒等式：FULL−历史NO_SOC = (FULL−OFF) + (OFF−历史NO_SOC)。',
'第一项是固定模型的分支依赖，第二项是训练后host与另一个NO_SOC训练结果的差，包含训练轨迹、参数耦合等；只是准确记账，不是已经独立识别的因果路径。','',
'| 数据集 | 分支形式 | 指标 | FULL−OFF | OFF−历史NO_SOC | 总差 |','|---|---|---|---:|---:|---:|']
for r in D:
 if r['metric'] in ['mrr','ce']:L.append('| %s | %s | %s | %+.6f | %+.6f | %+.6f |'%(N[r['dataset']],r['arm'],r['metric'],float(r['direct_branch_difference']),float(r['trained_host_difference']),float(r['total_vs_historical_NO_SOC'])))
L+=['',
'WITNESS的两数据集平均MRR host差均为负：−0.001956/−0.001174，而分支直接差为正：+0.007004/+0.004797。故其完整模型MRR正差没有仅由host训练变好解释；在这些训练轨迹中，新增分支抵消了host-only相对基线的负差并贡献净收益。不能推断该分支在所有其他host或重训设置都必要。','',
'## 5. CiteSeer的CE解释需要修正','',
'| WITNESS场景 | CE，越低越好 |','|---|---:|']
for mode in ['FULL','BRANCH_OFF','TRAIN_MEAN','CONDITIONAL_SHUFFLE']:L.append('| %s | %.6f |'%(mode,float(sr('citeseer','WITNESS',mode)['ce_mean'])))
L+=['',
'历史NO_SOC CE为0.207352；WITNESS完整模型0.168953看起来更好。但同一已训练host关闭分支后CE进一步降到0.142340，FULL−OFF=+0.026613，三个seed都变差。因此此前总CE收益不能直接说是新分支输出改善了概率预测，它主要与训练后host更低的CE关联。',
'同时，FULL比训练均值常数0.180408更好，差−0.011455，3/3，说明候选相关变化相对自身平均偏置也能改善CE，不能反过来说分支只会损害CE。条件置乱CE0.164497也低于FULL，三个seed均如此；正确对应有利排序而不保证CE更优。',
'这与先前正负类分析一致：总CE在20负/1正总体中主要受负类影响。MRR和CE的机制证据应分开表述。','',
'## 6. 子群的新发现，防止把相对优势当成新增收益','',
'| 数据集 | 分支形式 | 分组 | FULL−OFF MRR | 胜出 |','|---|---|---|---:|---:|']
for r in G:
 if r['metric']=='mrr' and r['control']=='BRANCH_OFF':L.append('| %s | %s | %s | %+.6f | %s/3 |'%(N[r['dataset']],r['arm'],r['group'],float(r['mean_delta']),r['wins']))
L+=['',
'两数据集WITNESS较高度组的MRR在FULL/OFF之间每个seed都相同，平均差0；当前直接MRR收益来自低度组。不能因此断言高阶分布不存在作用：低度阈值<4含2/3邻居，且较高度组可能已有排名天花板。',
'CiteSeer此前WITNESS相对FOUR在较高度组有优势，但FOUR分支在该组FULL−OFF=−0.012195（0/3正胜），WITNESS为0。该相对优势不能改写成“WITNESS在高程度节点新增了正收益”；它主要与FOUR在该组的负贡献相容。所有子群都是解释性诊断，不能事后据此发明并宣称已验证的新门控。','',
'## 7. 置乱是否有效','',
'| 数据集 | 分支形式 | 实际输出变化率（seed0/1/2） |','|---|---|---|']
for ds in ['cora','citeseer']:
 for arm in ['WITNESS','FOUR_LME']:
  rr=sorted([r for r in Q if r['dataset']==ds and r['arm']==arm],key=lambda r:int(r['seed']));L.append('| %s | %s | %s |'%(N[ds],arm,' / '.join('%.2f%%'%(100*float(r['branch_output_changed_fraction'])) for r in rr)))
L+=['',
'置乱保留了固定无标签桶的度数/原始cosine条件，移动和输出变化率较高，避免把弱置乱当作强反证。但它仍是特定粗条件桶中的经验依赖检验，不是随机化因果识别或完整排除所有替代特征。','',
'## 8. 研究收敛决定','',
'1. **保留原L3主线和WITNESS的范围性排序证据。** 本轮把“有外部性能”推进到“在已有模型上确有候选相关的直接排序作用”。',
'2. **停止继续发明L3公式、调温度或简单加深MLP。** 同信息FOUR也有效，专属公式优越性仍未建立；继续救援难以增加说服力。',
'3. 如果下一步继续训练，唯一建议是固定定义的PubMed最小迁移：WITNESS与FOUR_LME各3seed、100轮，共6新轨迹，复用已有NO_SOC/CAPACITY。目的是确定适用范围，非新算法；本轮尚未启动，不自动恢复collab。',
'4. 若不需要统一纳入新分支，可直接将它保留为增强/补充证据，优先整理现有贡献、必要外部覆盖和之后统一图表。不得把一般LME/MLP改名为新独立创新。','',
'STATUS: EXECUTED','NEW_TRAINING: NO','FROZEN_BRANCH_RANKING_SIGNAL: SUPPORTED_IN_SCOPE','EXCLUSIVE_WITNESS_FORMULA: UNRESOLVED','CE_ATTRIBUTION: DIRECT_BRANCH_VS_TRAINED_HOST_DISTINGUISHED','NOVELTY: UNCONFIRMED','TEST_OPENED: NO','NEXT_EXPECTED_STEP: USER_RESEARCH_DECISION','',
'完整数值见analysis/MEAN_SD.csv、PAIRED_CONTRASTS.csv、DECOMPOSITION_*、DEGREE_GROUP_*、CLASS_CE_PER_SEED.csv。results/保留48组逐候选分数和12份host/branch/donor/RR源数据。']
(A/'完整结果与贡献收敛分析.md').write_text('\n'.join(L)+'\n',encoding='utf-8');print(str(A/'完整结果与贡献收敛分析.md'))
