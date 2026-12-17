import json,csv,hashlib,shutil
from pathlib import Path
ROOT=Path('E:/Z/后续实验结果_20261018');A=ROOT/'42_L3_RESP_SET_PAPER_AUDIT_20261021';P=A/'review_packet';P.mkdir(parents=True,exist_ok=True)
sources={
 'response_runner.py':ROOT/'40_L3_RESPONSE_GRAPH100_20261021/runner.py',
 'response_event_ops.py':ROOT/'40_L3_RESPONSE_GRAPH100_20261021/event_ops.py',
 'response_protocol.md':ROOT/'40_L3_RESPONSE_GRAPH100_20261021/PROTOCOL.md',
 'raw_set_runner.py':ROOT/'41_L3_RAW_SET_CONTROL100_20261021/runner.py',
 'raw_set_protocol.md':ROOT/'41_L3_RAW_SET_CONTROL100_20261021/PROTOCOL.md',
 'ALL_MEAN_SD.csv':ROOT/'41_L3_RAW_SET_CONTROL100_20261021/reports/ALL_MEAN_SD.csv',
 'ALL_PER_SEED.csv':ROOT/'41_L3_RAW_SET_CONTROL100_20261021/reports/ALL_PER_SEED.csv',
 'SET_PAIRED_CONTRASTS.csv':ROOT/'41_L3_RAW_SET_CONTROL100_20261021/reports/SET_PAIRED_CONTRASTS.csv',
 'FACTORIAL_INTERACTION.csv':ROOT/'41_L3_RAW_SET_CONTROL100_20261021/reports/FACTORIAL_INTERACTION.csv',
 'ALL_EPOCH_CURVES.csv':ROOT/'41_L3_RAW_SET_CONTROL100_20261021/complete_analysis/COMPLETE_FACTORIAL_EPOCH_CURVES.csv',
 'RUN_COST.csv':ROOT/'40_L3_RESPONSE_GRAPH100_20261021/complete_analysis/RUN_COST.csv',
 'CLASS_CE_PREVIOUS.csv':ROOT/'40_L3_RESPONSE_GRAPH100_20261021/complete_analysis/CLASS_CE.csv',
 'RAW_SET_CLASS_CE.csv':ROOT/'41_L3_RAW_SET_CONTROL100_20261021/complete_analysis/RAW_SET_CLASS_CE.csv',
 'INTEGRITY_RAW_SET.json':ROOT/'41_L3_RAW_SET_CONTROL100_20261021/complete_analysis/FINAL_INTEGRITY.json',
 'INTEGRITY_PREVIOUS.json':ROOT/'40_L3_RESPONSE_GRAPH100_20261021/complete_analysis/FINAL_INTEGRITY.json'}
for name,src in sources.items():shutil.copy2(str(src),str(P/name))
packet='''# RESP_SET模块独立审查统一材料

审查对象是一个拟用于图链接预测论文的L3模块，工作名RESP_SET。用户目标为Q2/Q3期刊，当前只审模块定义、方法区别与实验支持，不审完整稿录用概率。没有提供当前全文，I1/I2不属于本轮正式评审范围。

用户允许替代L3不在所有数据集/指标战胜原L3；公平外部竞争力可以支持保留一个完整方法候选。要求诚实说明作用与先例，不把全部宿主优势归给新模块。无需新增独立图划分或所有控制全面胜出的强制门槛。

## 作者拟采用的方法定义

目标边遮蔽训练图上，单位化节点属性x。端点i的上下文m_i为邻居属性和的单位化向量，空集合为零。

q=0.5(x_u^T m_v+x_v^T m_u)，b=0.5(x_u^T m_u+x_v^T m_v)，原r=q−b。

对每个端点—邻居事件(i,w)定义Δq=q_before−q_without_(i,w)，Δb=b_before−b_without_(i,w)。共同邻居有两侧各自事件。token为[Δq,Δb,log1p(k_i),log1p(d_w),common_flag,coherence_i]，coherence_i=||sum邻居x||/max(k_i,1)。全部只用训练可见图/属性，不用验证标签拟合特征或归一化。

先h_w=ReLU(Wt_w+a)，隐藏16。对事件取该端点全体事件的h均值a_i；若w为共同邻居，c_uv取候选全部共同事件h均值，否则c=0。再h'_w=ReLU(Uh_w+Va_i+Zc_uv+β)。两端分别mean pool得p_u,p_v，以[p_u+p_v,abs(p_u−p_v)]输入32→8→1头得最终L3加性logit。共享权重、最后层零初始化，共1169参数。Δr=Δq−Δb不是第三独立信号。

这是RESP_SET的实际集合聚合，不用真实ego边或一对一共享身份消息。替换原独立33参数L3加性头；I2门控中原r输入仍保留。I1/I2架构定义不变，训练时宿主与新模块权重共同更新。

RG用真实ego及共享身份图消息替换上述集合均值。RAW_G保留RG聚合、token前两槽换为cross/own cosine。RAW_SET保留RESP_SET聚合、token前两槽换相同cross/own cosine。RAW与RESP网络参数量/初始化、结构元数据、训练预算相同，第一二槽训练归一化分别拟合训练发生频率。M0为相同宿主去新增独立加性头，参数更少。

## 实验事实与材料定位

首次四臂M0/RG/RAW_G/RESP_SET，CiteSeer三个配对seed0/1/2、固定100轮，共12模型。补RAW_SET相同三seed100共3模型。原L3(NOSOC)与NCNC/BUDDY固定100历史记录复用。完整sixmetrics/perseed/paired/tail/interaction均见本目录CSV，不挑seed。

这些是相同既有FINAL validation，227个正query、每query20个预设负候选。100轮长预算训练负采样按现有固定池扩展，所有新臂与旧参考轨迹哈希一致。没有新test、新盲图划分、新外部重训或本轮图表。尾段是50/60/70/80/90/100六点每seed均值，不是六个独立seed。当前RESP_SET仅在CiteSeer完成训练，尚无其collab结果。

源码、源缓存、参数/初始化/输入/100负采样轨迹与新结果评分重算记录在INTEGRITY*.json。除源码与预先protocol外，不提供上一轮agent评语或主agent分析结论。不要去阅读其他agent报告。

## 可自主检索的相关工作入口

DeepSets https://arxiv.org/abs/1703.06114
GraphSAGE https://arxiv.org/abs/1706.02216
SEAL https://arxiv.org/abs/1802.09691
NORA https://arxiv.org/abs/2403.08333
LPFormer https://arxiv.org/abs/2310.11009
PREM-SEAL https://link.springer.com/article/10.1007/s44443-026-00849-6
IGLP https://www.sciencedirect.com/science/article/pii/S095070512600818X

这只是入口清单，不是对等价与否的预先判断。可自行检索primary sources。无法取得完整式时说明不可评估，不能以没搜到同名方法推断首创。

## 统一审查要求

独立按Q2/Q3技术期刊的模块贡献需要审查，不能当完整稿评审或保证某分区收稿。不把公式长短/特定GNN存在作为充分新颖性判断。没有新训练或test授权，不启动实验，不改现有源码/指标/论文。

回答四个问题：方法是什么并与原r区别；哪些作用被对照支持；是否能现在作为论文第三项方法设计正式采用，是否能现在定稿声称泛化已证明；最小而真正影响结论的缺口是什么。每条重大意见给可核实sourcefile/field，区分可支持、弱支持、未评估。

报告使用nature-reviewer的Major Concerns/Minor Comments/Blocking与证据指针形式，适配本模块范围；无配额，无须套Nature广泛读者门槛。Blocking只针对所声明的具体贡献，不要把未测跨域当局部性能不存在。报告末附JSON判断同字段如下。

METHOD_DEFINITION 可正式固定/需修订
SCOPED_PERFORMANCE 可保留/不足
INDEPENDENT_COMPONENT_SIGNAL 有/无/局部
NOVELTY_STATUS 已有明确差异但待完整审查/高重合风险/证据不足
PAPER_L3_METHOD_SLOT 可采用带边界/暂不建议
SUBMISSION_EVIDENCE_READY 是/否
MINIMAL_NEXT_ACTION 具体内容

只写自己指定输出文件，不读其他审稿人的草稿/报告，不相互通信，不预设共识。报告完成后冻结，综合由主agent在三份都完成后进行。
'''
(P/'REVIEW_PACKET.md').write_text(packet,encoding='utf-8');manifest={name:dict(sha256=hashlib.sha256((P/name).read_bytes()).hexdigest(),source=str(src)) for name,src in sources.items()};manifest['REVIEW_PACKET.md']=dict(sha256=hashlib.sha256((P/'REVIEW_PACKET.md').read_bytes()).hexdigest());(A/'REVIEW_PACKET_MANIFEST.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding='utf-8');print(json.dumps(dict(state='PACKET_FROZEN',path=str(P),files=len(manifest))))
