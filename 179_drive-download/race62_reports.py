# coding: utf-8
from pathlib import Path
import csv,json,shutil,hashlib,subprocess
import numpy as np

REPO=Path('E:/我的资料库/Documents/Downloads/DCDLP-main')
B=Path('E:/Z/后续实验结果_20261018/62_RACE_L3_COMPLEMENTARITY_PRECHECK_20261025')
PREV=B.parent/'61_SIX_DATASET_L3_GENERALIZATION_AUDIT_20261025'
def read_csv(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def put(n,s):
    with (B/n).open('x',encoding='utf8') as f:f.write(s.strip()+'\n')
def putj(n,v):put(n,json.dumps(v,ensure_ascii=False,indent=2))
def putcsv(n,rows):
    with (B/n).open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)));w.writeheader();w.writerows(rows)

if __name__=='__main__':
    assert subprocess.check_output(['git','rev-parse','--show-toplevel'],cwd=str(REPO)).decode().strip().replace('\\','/')==str(REPO).replace('\\','/')
    inventory=json.loads((B/'ALLOWED_SERVER_READ_ONLY_INVENTORY_ATTEMPT02.json').read_text(encoding='utf8'))
    local={n:hashlib.sha256((REPO/n).read_bytes()).hexdigest() for n in inventory['servers'][0]['result']['source_hashes']}
    assert all(r['rc']==0 and r['result']['source_hashes']==local for r in inventory['servers'])
    commits=json.loads((B/'PINNED_UPSTREAM_COMMITS.json').read_text(encoding='utf8'));hs=commits['HGB'];oh=commits['OpenHGNN']
    baselines=read_csv(B/'P0_AND_FIXED_HEURISTIC_PER_SEED.csv');overlap=read_csv(B/'FIXED_HEURISTIC_RESCUE_DAMAGE.csv');ci=read_csv(B/'P0_QUERY_UNCERTAINTY.csv')
    rows=[]
    for d in ['cora','citeseer','pubmed','collab']:
        mm=[r for r in baselines if r['dataset']==d and r['method']=='P0_ORIGINAL_L3_FIXED20']
        vals={k:float(np.mean([float(r[k]) for r in mm])) for k in ['mrr','hits1','hits3','hits10','hits50','auc','ap']}
        vals.update(dataset=d,seed_count=3,epochs=20,primary='Hits@50' if d=='collab' else 'MRR',status='EXISTING_ORIGINAL_L3_REPLAY_ONLY');rows.append(vals)
    putcsv('FOUR_ORIGINAL_L3_MEAN_REPLAY.csv',rows)
    matrix=[]
    for r in read_csv(PREV/'SIX_DATASET_PROTOCOL_MATRIX.csv')[:4]:
        matrix.append(dict(dataset=r['dataset'],kind='homogeneous',version='existing immutable FINAL split / OGB collab time split',target=r['domain_target'],relation_id='single relation',primary=r['primary'],negative_schema=r['validation_candidates'],attributes=r['feature_dim'],source_data_available=True,original_l3_score_available=True,protocol_ready=True,test_opened=False))
    matrix.extend([
        dict(dataset='HGBl-LastFM',kind='genuine heterogeneous',version='HGB source '+hs+'; raw data bytes and existing validation manifest NOT VERIFIED',target='user -> artist',relation_id=0,primary='native head-group MRR',negative_schema='native typed-tail sampling; legality not passed',attributes='no native attributes',source_data_available=False,original_l3_score_available=False,protocol_ready=False,test_opened=False),
        dict(dataset='HGBl-PubMed',kind='genuine heterogeneous',version='HGB source '+hs+'; raw data bytes and existing validation manifest NOT VERIFIED',target='disease -> disease; type1 -> type1',relation_id=2,primary='native head-group MRR',negative_schema='native typed-tail sampling; legality not passed',attributes='native attributes advertised; per-type dimensions not read',source_data_available=False,original_l3_score_available=False,protocol_ready=False,test_opened=False)])
    putcsv('SIX_DATASET_PROTOCOL_AUDIT.csv',matrix)
    putj('TWO_HETEROGENEOUS_PROTOCOL_CANDIDATES.json',dict(status='SCHEMA_AND_SOURCE_PINNED_NOT_DATA_OR_SPLIT_FROZEN',HGB_source_commit=hs,OpenHGNN_schema_commit=oh,datasets=matrix[-2:],test_closed=True,downloaded_raw_heterogeneous_data=False,changes_to_existing_task=False))
    method=[]
    for d in [r['dataset'] for r in matrix]:
        for arm in ['P0','P1','P2','P3','P4']:
            method.append(dict(dataset=d,method=arm,status='REPLAYED_EXISTING_FIXED20' if arm=='P0' and d in ['cora','citeseer','pubmed','collab'] else 'NOT_RUN_PRECHECK_BLOCKED',reason='available original validation scores' if arm=='P0' and d in ['cora','citeseer','pubmed','collab'] else 'six-network prerequisites not satisfied; no proxy substitution',train_fits=0,test_opened=False))
    putcsv('FAIR_CONTROL_EXECUTION_MATRIX.csv',method)
    putj('WORKSPACE_SOURCE_AND_BOUNDARY.json',dict(workspace=str(REPO),workspace_name='DCDLP-main',workspace_info_available=False,verification='local Git root plus matching source fingerprints of allowed remote deployment copies',local_git_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=str(REPO)).decode().strip(),source_hashes=local,allowed_server_suffixes=['66','78','250'],forbidden_server_suffix='245',forbidden_server_connections=0,execution_output_available=False,review_fallback='Git status + no-index diff + filesystem list/read',test_opened=False,original_architecture_modified=False,split_modified=False,negative_sampler_modified=False,history_overwritten=False))
    put('SIX_DATASET_PROTOCOL_AUDIT.md',r'''
# SIX_DATASET_PROTOCOL_AUDIT

状态：四个历史网络原始 L3 可复算；两个真实异质网络尚不具备可执行协议。六网完整预检未通过。

## 复用范围

- Cora、CiteSeer、Planetoid PubMed：CONTRAST_JOINT20，seeds0/1/2，沿用现有 FINAL train/validation、每正查询20负例、平均并列排名，主指标 MRR。
- ogbl-collab：Proposed20，同三种子，官方时间切分，60084个验证正例及共享100000负例。主指标仍为 Hits@50；全局负例池 MRR 是辅助值。不同协议不平均。
- 选择20轮是因为这四网均有同版本完整原始评分，不以缺失的100轮分数或去头M0混补。100轮宿主及外部基线历史结果不删除、不混入本次固定20轮均值。
- Chameleon 与 Amazon Photo 不填入两个真实异质位置；其历史M0移除了独立L3头，且均无显式类型关系。

具体路径、逐种子复算、候选对齐见 SCORE_ALIGNMENT_AND_REPLAY.csv；数据规模和输入规范见 SIX_DATASET_PROTOCOL_AUDIT.csv。

## 两个真实异质协议审查对象

选定 HGB LP 的 HGBl-LastFM 和 HGBl-PubMed，锁定上游源码提交，见 PINNED_UPSTREAM_COMMITS.json。LastFM目标为(user, relation0, artist)，逆关系artist→user；PubMed目标为(type1, relation2, type1)，语义为disease–disease，另加显式逆关系。后者不是当前19717节点的Planetoid PubMed。

这些是固定的审查对象，**并非已经取得不可变数据版本、完成划分并通过预检的数据集**。本地EXTRA_DATASETS和三个允许服务器的指定DCDLP-main路径扫描未发现对应数据/已冻结划分或完整原始L3评分，范围详见服务器清单，不能据此声称已遍历所有外部磁盘。

已核实障碍：

1. 原生HGB构造器先读link.dat.test，再由它推断目标类型；本次未调用该构造器或任何test读取函数。不能为方便直接运行官方默认loader。
2. 官方get_train_valid_pos在运行时生成validation；没有本项目已有冻结清单。不得将其静默改为新的85/5/10，或把不同loader的随机划分混作原协议。
3. 原生get_train_neg/get_valid_neg仅限定目标节点类型，未排除已知正边。类型合法不等于真负例合法；本任务同时要求不改负采样及合法负例，当前尚无法宣告两者均满足。不得通过查询test标签过滤负例。
4. 原生evaluate按head分组，取该head组中第一个正例排名的倒数，不等于引文网络每正例配20负例的MRR。异质bootstrap单元须按(source,relation)整组重抽，保留组内全部候选及全部种子。
5. LastFM无原生属性。统一常量x使原始L3的cos恒定、r=0，不能算有效的原始L3属性参照。独热ID或训练所得嵌入是额外适配，不能默认为原属性，也不能只给P4。PubMed有原属性的上游声明，但各类型维度及语义尚未通过实际数据核验。
6. 当前GraphDataset只保存无向节点对，canonical_edges会排序端点，不保存r或节点类型，不能原样承担(u,r,v)评分。不存在已验证的原始L3 typed适配与checkpoint。PRECHECK_ONLY不允许以新宿主深度训练填补这一缺口。

源码证据：本目录 HGB_data_loader.py 第19–37、39–67、224–251、293–318行；OpenHGNN_LinkPredictionDataset.py 第336–366行提供独立于隐藏标签的显式schema。读取的是公开实现，不是历史或新增test数据。

## 遮蔽与输入权限

任何未来可执行清单都须从可见训练图生成上下文：移除目标(u,r,v)、其显式逆(v,r_inv,u)、重复记录及依赖它派生的超边/路径，再生成所有P0–P4共用的度数、普通结构、PPR、属性上下文。三元组方向不能由无向端点排序吞掉。异质图不强求同r端点交换对称，仅检查声明逆关系的对应一致性。

collab是时间预测：过去同一作者对的训练事件本身不等于泄漏。应重放既有宿主的候选遮蔽规则，不利用未来事件、权重或test边；不能未经说明转成静态pair-disjoint任务。

源文件固定链接：

- [HGB loader](https://github.com/THUDM/HGB/blob/COMMIT/LP/benchmark/scripts/data_loader.py)
- [OpenHGNN显式schema](https://github.com/BUPT-GAMMA/OpenHGNN/blob/OHCOMMIT/openhgnn/dataset/LinkPredictionDataset.py)
'''.replace('COMMIT',hs).replace('OH'+hs,oh))
    # Replace placeholders explicitly; avoid touching any historical source.
    schema_doc=(B/'SIX_DATASET_PROTOCOL_AUDIT.md').read_text(encoding='utf8')
    assert 'OHCOMMIT' not in schema_doc and 'COMMIT' not in schema_doc
    put('CURRENT_L3_AND_HISTORY_REVIEW.md',r'''
# CURRENT_L3_AND_HISTORY_REVIEW

原始独立L3以训练图上的候选删除邻域计算：行L2归一化属性x，mu_i为剩余邻居属性和的归一化；q=(x_u·mu_v+x_v·mu_u)/2，b=(x_u·mu_u+x_v·mu_v)/2，r=q−b=−(x_u−x_v)·(mu_u−mu_v)/2。

训练统计标准化后的[cos(x_u,x_v),r]进入2→8ReLU→1的33参数加性头，叠加到NCNC+R/G/P+DSR宿主；r也进入DSR。候选原始表示及普通结构已通过宿主使用。raw_star超边来自训练图闭邻域，并非独立采集的超边样本。

证据路径与行号：PAPER_CONTEXT_CONTRAST_20261017/experiment.py:49、62、217；L2_JOINT_OPTIMIZATION_20261019/runner.py:98；SOC_ATTRIBUTION100_20261020/runner.py:74；src/dcdlp/data/loaders.py:12、56。

L3_RESPONSE_GRAPH100_20261021/runner.py:73–75的M0移除原独立33参数头；L3_J_FINAL_TRANSFER_20261023/runner57.py:79也将base.head置零。它们不替代本次原始L3。三台允许服务器的上述关键历史源码指纹与本地一致。

历史审查：

- 58号COSI：普通结构MRR0.926136，结构约束0.925561，双线性0.924911、置乱0.925542；输入代理不是完整宿主。
- 59号互补性：输入代理/结构/加性/约束残差MRR0.847835/0.926136/0.917966/0.884210；后两项相对结构五折均负。完整宿主另有验证诊断，不能与1:3的代理OOF结果混合。
- 60号蒸馏完成24/24，保持全部正负结果；rank-KD未同时超过clean和普通augmentation参照，原结论NO_GO。Cora/PubMed差异不能靠各选一种KD拼成统一机制。
- 未定位到名称精确匹配SORN的源码/独立报告；本次明确标记MISSING，不将59号或其他命名的方法冒充SORN。检索范围是本地当前源码/审计文档和允许服务器的指定工作区路径；不声称证明外部历史从未存在。

完整宿主的既有训练内OOF评分未在当前索引中找到。冻结宿主在其训练边上的in-sample分数仍可用于一种明确声明的固定宿主探针设计，但不能冒充整个流程的OOF结果。拟合g时对g交叉拟合并不自动使宿主变成OOF；若只交叉拟合g，必须明确报告这一范围，不把该缺口本身说成所有冻结探针都绝对不合法。
''')
    put('RESIDUAL_FEATURE_DIAGNOSTICS.md',r'''
# RESIDUAL_FEATURE_DIAGNOSTICS

状态：公式、泄漏与数值预检已完成；六网条件残差判别探针NOT_RUN，不能报告其R²、残差方差、条件标签信息或排名收益。

已复用四网原缓存的CN、候选删除后的端点度数、属性cos及short-path proxy。已执行度数-only、cos-only、CN-only、路径proxy-only和两项固定置乱的只读错误筛查。proxy的5表示“≥5或不可达”，不是精确距离、PPR或完整全局可达性；没有将其标为新增全局特征。AA/RA和原始候选向量未在本次全六网新提取，见执行矩阵NOT_RUN。

## 双向PPR不等于两个独立证据源

定义teleport概率alpha：pi_u=alpha e_u+(1−alpha)P^T pi_u。对同一无向图、正度端点，pi_u(v)/d_v=pi_v(u)/d_u。因此给定度数后双向PPR精确冗余；保留两列也只能作为编码/数值选择。近似误差产生的方向差不能当新机制。真实有向typed转移图不直接套用此结论，但转移权重与关系路径策略必须固定并给所有控制。

PPR_MASK_AND_RESIDUAL_ALGEBRA_CHECK.json在Cora既有训练图首8个满足端点度>1的训练正边上做了精确稀疏求解，只检查代数和遮蔽，不估计排名性能。最大度归一化反向误差1.39e-17。例(1,652)：包含目标时PPR约0.159294，双向删边后为0，说明直接复用未遮蔽全训练图PPR会留下目标捷径。任何实际缓存必须在候选/折的可见图上构建；只从最终特征中删去“边存在”指示无效。

## 残差化的可识别含义

令c包含原始L3分数、原始候选表示和普通结构，e是新增全局/属性证据；r=e−g(c)。g只从训练候选拟合，归一化只在相应训练折拟合，不用验证标签选特征、强度或停止点。训练候选和负例沿用既有schedule，重复候选、同查询/关系及逆边必须保持一致折归属。为宣称整个流程OOF时，还须区分固定宿主in-sample上下文和真正折外宿主上下文；禁止只交叉拟合第二层后改称全流程无泄漏OOF。

如果g(c)=A^T c+a且评分为b_c^T c+b_r^T r+b，则它恰等于(b_c−A b_r)^T c+b_r^T e+b−b_r^T a。线性P3和P4在无约束系数下假设类相同；数值映射最大误差3.55e-15。两者直接使用同样L2罚项会改变隐式正则，不能把由此产生的收益一概归因于新信息。该等价结论不证明任意非线性/约束头的实际性能相同。

给定训练好的g，(c,e)与(c,r)可互相还原；残差化不创造信息。它可以改变归纳偏置，但残差非零、相关性下降或训练拟合更好都不等于独立的标签判别价值。非线性g的参数、训练和推理成本必须计入P4，并与P3公平匹配。

cos已是原始L3显式输入，原始属性与结构也已被宿主使用。真正新增信号必须通过P4相对拥有相同e和c的P3检验，不能仅比较cos-only与P0。
''')
    put('PAIRWISE_RANK_RESCUE_ANALYSIS.md',r'''
# PAIRWISE_RANK_RESCUE_ANALYSIS

复算范围：四网×三原始种子，共12份既有validation分数；无拟合。完整逐种子MRR、Hits@1/3/10、collab Hits@50/100、AUC/AP在P0_AND_FIXED_HEURISTIC_PER_SEED.csv。FIXED_HEURISTIC_RESCUE_DAMAGE.csv给出全部六个固定筛查、ALL/CN0/NON_CN0、逐种子的四格错误重叠、救回/破坏率及MRR差。

## 原始P0固定20轮参照

| 网络 | MRR | 主要指标 | 主要指标查询bootstrap 95%CI |
|---|---:|---:|---|
| Cora | 0.833398 | MRR 0.833398 | [0.800659,0.866607] |
| CiteSeer | 0.912570 | MRR 0.912570 | [0.887207,0.937127] |
| Planetoid PubMed | 0.947292 | MRR 0.947292 | [0.940411,0.953930] |
| ogbl-collab | 0.162154（共享池辅助） | Hits@50 0.634229 | [0.630378,0.637924] |

每个网络2000次重抽，所有方法使用相同查询索引；对每个查询保留三个种子列，先算配对差再对种子求均值。263/227/2216/60084是查询单位数，不乘3。区间条件于现有图、候选池和checkpoint，不是跨图或未知负例总体不确定性；collab共享负例池保持固定。异质的未来分组指标须按(source,r)而非候选行重抽。本次未产生任何异质排名。

## 当前确实存在的互补现象及代价

用固定cos分数替换P0：Cora全体Top1逐种子救回18/12/17，破坏115/120/116（精确数以CSV为准）；PubMed亦大量破坏。不能据“存在救回”宣告融合会成功。

collab的CN0组有21096个查询。cos-only相对P0的Hits@50逐种子差为+0.043373、+0.003508、+0.022611；救回1663/1418/1490，破坏748/1344/1013。这个分组保留为探索性异质性线索：全图cos-only Hits@50仅0.295570，远低于P0的0.634229，不能直接替换。该cos也已在原模型输入中，因此这不是额外证据独立性的证明，不能据此绕过P3强控制。

其余三个引文网络CN0上的cos替换MRR均为负向；没有观察到“同一种固定属性启发式能跨四网统一纠错”的结果。全局PPR、可比异质属性及P4仍未完成，故也不能据这些弱筛查推断RACE必然失败。

不确定性及逐seed差值见FIXED_HEURISTIC_PAIRED_QUERY_INTERVALS.csv。固定启发式只有一套评分，复制对比三种宿主种子不是它的三次独立训练。置乱种子固定20261062，只执行一次，不宣称置乱平均显著性。
''')
    # Populate exact counts from saved arrays rather than typing approximate history.
    exact=[r for r in overlap if r['dataset']=='cora' and r['control']=='ATTRIBUTE_COSINE_ONLY' and r['group']=='ALL']
    text=(B/'PAIRWISE_RANK_RESCUE_ANALYSIS.md').read_text(encoding='utf8')
    typed='115/120/116';actual='/'.join(r['damaged'] for r in exact)
    if actual!=typed:
        # This is a newly-created report correction, not a historical-result overwrite.
        (B/'PAIRWISE_RANK_RESCUE_ANALYSIS.md').write_text(text.replace(typed,actual),encoding='utf8')
    put('FAIR_CONTROL_COMPARISON.md',r'''
# FAIR_CONTROL_COMPARISON

**P0–P4六网匹配实验没有完成，也没有启动。** FAIR_CONTROL_EXECUTION_MATRIX.csv逐格标为：四网P0既有评分REPLAYED；异质P0及全部P1–P4为NOT_RUN_PRECHECK_BLOCKED。度数/CN/cos/路径proxy筛查是固定无训练诊断，不冒充P1直接融合、P2普通结构强控制、P3候选条件融合或P4。

阻断发生在协议准备：两个真实typed网络缺少可直接复用的冻结划分、合法负例审查、原始L3适配与参照；LastFM属性缺失。若为填齐表格重新定义任务、提供新宿主训练、改负采样或用代理替代P0，会违反本任务边界。因此未进行六网特征拟合或启动神经实验。当前不能作出“P4已输给P3”的经验结论。

公平性的必要条件：P3/P4共同获得c和e，参数、优化目标、训练步数、负例schedule、归一化权限匹配；g的可训练参数和拟合预算另计而非免费。P2要有CN/RA/AA及适用普通结构，单独CN-only不足以替代强控制。所有适用方法共享typed目标和逆边mask、合法候选池、相同训练图；分关系共享/投影规则不能只给RACE。若改变输入权限或某分支的支撑覆盖，不能将差异解释成残差机制。

## 本次已完成的扰动控制改变了什么

- DEGREE_PRODUCT_ONLY仅对已有候选删除后的min_degree×max_degree评分；图、度数、候选与标签都不变，不声称它等于完整度数回归强控制。
- ATTRIBUTE_PERMUTED_ONCE在每网全部正/负候选行的cos值上共同置乱，保留候选值的整体边际分布、破坏cos与节点对/标签/度数/局部结构的联合对应；不改图或节点属性本身，也不保持各label组边际。
- SHORT_PATH_PROXY_PERMUTED_ONCE同样置乱已有proxy，保留其整体取值频数，破坏与候选的对应；不代表全局PPR置乱，后者NOT_RUN。
- 上述置乱不按标签分组，不使用验证结果挑选规则，只作为无拟合诊断。它们未进入训练、归一化或特征选择。
- 真正的重连改变路径、CN、谱和常常分量结构；即使保度重连也不保CN/PPR。随机删边会改变度数、CN/RA/AA、支撑覆盖、可达性、PPR及邻域属性均值。本次没有重连/删边增强；Cora小检查只对目标做同步mask，不用于优化或挑指标。

计算成本：NUMERIC_REPLAY_STATUS.json记录四网复算/2000次bootstrap约10.81秒；PPR小检查及代数映射约0.62秒（含Cora输入复制）。三台允许服务器仅只读清单，连接耗时见inventory；GPU训练0、CPU拟合0、宿主前向0。文献检索、传输和报告整理不计作模型训练。无覆盖历史数据，无更改L1/L2/L3源码。最初服务器Git查询失败记录独立保留，随后明确将其识别为非Git部署副本并与本地源码核对。
''')
    put('NOVELTY_COLLISION_REPORT.md',r'''
# NOVELTY_COLLISION_REPORT

结论：已有原理重合风险高；RACE尚无通过P3对照的新增性能证据，不足以宣布新颖性。以下区分已读公式与访问受限部分。

1. **Link-MoE** §4.1 Eq1：Y_uv=sigmoid(sum_o G(h_uv)_o E_o(A,X)_uv)，§4.2将CN/AA/RA、ShortestPath/Katz/PPR及x_u⊙x_v送入双分支门控，§4.3冻结已训练专家后训练融合。其“不同候选需要不同结构/属性信息”与本题高度相邻。RACE的候选条件融合不能当新问题；若有贡献，须由条件残差的具体约束及相对同输入P3的收益支持。本文未声称Link-MoE已有本项目完全相同残差公式。[全文公式](https://arxiv.org/html/2402.08583v1#S4)

2. **ICLR 2024 Revisiting Link Prediction: a data perspective** 主文Eq1分别表达局部结构概率与远距离属性项beta_uv；§3.3讨论全局/局部结构及属性兼容关系，附录B将PPR作为pi_u(v)+pi_v(u)，并比较cosine/Euclidean属性距离；§4.1提出结构和属性分开的SEAL编码。不能宣称首次发现全局结构补足局部缺失或属性/结构不兼容。其潜空间假设不自动证明本项目所有图都满足。[全文](https://arxiv.org/html/2310.00793v3)

3. **PPR扩散**：Lofgren/Banerjee/Goel §2.2 Lemma1给出pi_s(t)=d_t/d_s*pi_t(s)；§2.3的push残差是计算PPR误差/未传播质量，不等于本项目条件解释残差e−g(c)。PPR本身及双向/近似计算不是创新。[原文公式](https://arxiv.org/html/1507.08705v1#S2.SS2)

4. **条件残差学习**：Chernozhukov等DML的PLR设D=m0(X)+V，先用辅助样本拟合m0，再用V_hat=D−m_hat(X)构造正交化估计；§3使用cross-fitting。这说明残差化与交叉拟合为成熟技术，但DML估计因果/结构参数的正交得分不自动成为链接预测排序损失，也不给相关图查询自动提供独立样本渐近保证。本项目不得只换变量名就声称原创或因果去偏。[§1及§4.1](https://arxiv.org/html/1608.00060v7)

5. **QRel**：核实论文为Relation-sensitive QKV Scoring for link prediction in heterogeneous graphs，DOI 10.1016/j.patcog.2026.114502；出版页面介绍关系条件QKV和按(source,relation)合法尾候选做局部softmax、解耦编码与评分。**方法完整公式未取得：出版社全文403，SSRN页面不可访问，未找到可核验的作者代码。** 因此只记录范围相邻，不捏造其Q/K/V投影或断言公式完全相同/完全不同。期刊卷期显示2026年12月，当前可见出版页面不据此倒推未核实的首发日期。[出版社](https://www.sciencedirect.com/science/article/pii/S0031320326014664)

另外，P4的e−g(c)在给定c及固定g时是可逆重参数化，不增加原始输入信息量。对线性解释器与线性融合头，假设类等价已在本地代数检查复现。若未来收益仅由不同惩罚或额外参数引起，贡献应表述为归纳偏置/正则化，而非发现宿主完全无法访问的新信息。

不以摘要完成QRel公式级去重；该项状态UNRESOLVED。本次没有论文原创性通过结论。
''')
    status=dict(state='PRECHECK_FINISHED_WITH_BLOCKERS',decision='NO_GO',decision_scope='do not launch neural training or promote RACE as a six-dataset mechanism with current prerequisites',performance_verdict='NOT_ESTABLISHED_NOT_AN_EMPIRICAL_P4_FAILURE',datasets_with_original_validation=4,desired_genuine_heterogeneous_datasets=2,genuine_heterogeneous_ready=0,P4_vs_P3='NOT_EVALUATED',full_six_dataset_probe='NOT_RUN',QRel_formula_audit='UNRESOLVED_FULL_TEXT_ACCESS',train_fits=0,neural_training=0,test_opened=False,forbidden_server_connections=0,blockers=['no frozen genuine-heterogeneous data/split/negative manifests or original L3 reference','current pair-only core/loader has no verified typed scoring and inverse mask adapter','LastFM lacks native attributes; constant features degenerate original scalar L3','same-input matched P3/P4 has not been instantiated; no independent residual ranking evidence','QRel full formula remains inaccessible'],next_step='resolve protocol/reference prerequisites and return to precheck; no lightweight training plan released')
    putj('GO_NO_GO.json',status)
    put('NEXT_EXPECTED_STEP.md',r'''
# NEXT_EXPECTED_STEP

当前NO_GO：不启动RACE神经训练，不将固定启发式诊断当P4机制证据，也不提交通过预检后的轻量训练计划。

下一步应先解决两套异质LP的可执行协议，而非增加模型：取得可核验的数据版本及既有train/validation候选清单，核实负例合法性，说明不改原L3核心时如何保留r及逆边遮蔽；明确LastFM缺失属性的公平处理。如这些需要新划分、负采样变更或新宿主训练，则须明确作为另一个获准任务处理，不能夹带在本轮预检中。

原始宿主训练分数如果采用已冻结全训练宿主生成，需声明为in-sample固定上下文；g及后续探针的训练内交叉拟合另行保持严格，不能宣传为完整宿主OOF。该问题是设计与解释范围，不以“未存宿主OOF”单独判定所有探针无法运行。

只有六网协议/原始参照均可执行、同输入P3/P4比较确实完成并符合用户门槛后，才讨论下一轮轻量神经计划。当前不需要占用GPU长时间监控。
''')
    put('README_FIRST.md',r'''
# RACE-L3 COMPLEMENTARITY AUDIT — PRECHECK_ONLY

**当前结论：NO_GO（启动条件未通过）；RACE性能结论尚未建立。** 这不等于P4已经实测输给P3。两个真实异质网络未具备冻结协议/原始L3参照，因此没有启动P1–P4拟合或神经训练。

已完成本地DCDLP-main核验、三个允许服务器只读清单、原始L3代码及历史负结果审查、四网12份原评分复算、查询级配对区间、CN0分层错误互补、度数/属性/路径proxy固定置乱筛查、PPR遮蔽与代数检查，以及可取得全文的公式级文献对照。`.245`连接数为0；test数据读取及评分均为0；历史文件保留。

两个有实质意义的发现：

- 无向图双向PPR给定度数后精确冗余；“双向”本身不产生新信息。线性解释函数+线性残差头与同输入直接融合假设类等价，需控制正则化和解释器成本。
- collab CN0组用cos替换原分数有三个种子正向Hits@50差，但全图大幅下降，三个引文网络CN0也没有同类正向。cos已属于原L3输入，这只能保留为探索性排序异质性，不能建立跨六网独立机制。

请求的交付：

1. SIX_DATASET_PROTOCOL_AUDIT.md/.csv
2. RESIDUAL_FEATURE_DIAGNOSTICS.md
3. PAIRWISE_RANK_RESCUE_ANALYSIS.md
4. FAIR_CONTROL_COMPARISON.md
5. NOVELTY_COLLISION_REPORT.md
6. GO_NO_GO.json
7. NEXT_EXPECTED_STEP.md

补充：CURRENT_L3_AND_HISTORY_REVIEW.md、完整逐seed及错误/区间CSV、逐查询排名NPZ、源代码版本、远程失败及成功清单、运行成本与执行矩阵。表格中的NOT_RUN保持缺失状态，不填0或虚构指标。

workspace_info/execution_output未挂载，沿用用户已批准的本地Git+SSH方式。服务器是部署副本，关键源码与唯一指定本地Git工作区一致；通过Git状态、报告diff及文件list/read审查交付。
''')
    for n in ['race62_inventory.py','race62_replay.py','race62_algebra_and_mask.py','race62_reports.py']:
        shutil.copy2(str(Path('E:/Z')/n),str(B/n))
    mirror=REPO/'RACE_L3_COMPLEMENTARITY_AUDIT_20261025'
    assert not mirror.exists();mirror.mkdir()
    # Keep raw input and large per-query numeric artifacts in the local results folder;
    # Git-review mirror carries reports, reproducible scripts and concise CSV/JSON.
    for p in B.iterdir():
        if p.suffix.lower() in ['.md','.csv','.json','.py','.sh']:shutil.copy2(str(p),str(mirror/p.name))
    print(json.dumps(dict(output=str(B),git_review_mirror=str(mirror),decision=status['decision'],files=len(list(B.iterdir()))),ensure_ascii=False))
