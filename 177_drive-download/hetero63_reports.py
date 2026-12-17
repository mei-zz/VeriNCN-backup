# coding: utf-8
from pathlib import Path
import csv,json,shutil,subprocess
import numpy as np
from hetero63_acquire import OUT

REPO=Path('E:/我的资料库/Documents/Downloads/DCDLP-main')
MIRROR=REPO/'RACE_HETERO_PROTOCOL_PREPARATION_20261025'
def put(name,s):
    with (OUT/name).open('x',encoding='utf8') as f:f.write(s.strip()+'\n')
def putj(name,v):put(name,json.dumps(v,ensure_ascii=False,indent=2))

if __name__=='__main__':
    assert Path(subprocess.check_output(['git','rev-parse','--show-toplevel'],cwd=str(REPO)).decode().strip()).name=='DCDLP-main'
    checked=json.loads((OUT/'ADAPTER_AND_DRAFT_PROTOCOL_CHECKS.json').read_text(encoding='utf8'))
    assert checked['state']=='PASS_INPUT_ADAPTER_ONLY'
    datasets=[]
    for ds in ['LastFM','PubMed']:
        p=OUT/'draft_protocol_inputs_v2'/ds
        j=json.loads((p/'DRAFT_MANIFEST.json').read_text(encoding='utf8'))
        with np.load(p/'VISIBLE_TYPED_DRAFT.npz',allow_pickle=False) as z:
            graph=z['visible_edges'];train=z['train_positive'];valid=z['valid_positive'];negs=z['valid_negative'];types=z['node_types']
        unique_pairs=np.unique(np.sort(graph[:,[0,2]],axis=1),axis=0);degree=np.bincount(unique_pairs.ravel(),minlength=len(types))
        meta=dict(dataset=ds,node_count=j['node_count'],node_types=len(j['node_type_counts']),relation_types=len(j['relation_schema']),target_relation=j['target_relation'],train_target_triples=len(train),validation_target_triples=len(valid),validation_fact_groups=j['draft_valid_fact_groups'],validation_head_groups=len(np.unique(valid[:,0])),native_attribute_width=j['native_feature_width'],target_self_loops_removed=j['source_target_self_loops_excluded'],source_graph_self_loops_removed=j['source_self_loops'],max_visible_projected_degree=int(degree.max()),isolated_nodes=int((degree==0).sum()),validation_head_without_target_train_edges=int((~np.isin(valid[:,0],np.unique(train[:,0]))).sum()),draft_approved=False,baseline_score_available=False)
        datasets.append(meta)
    config=dict(status='DRAFT_PENDING_EXPLICIT_PROTOCOL_APPROVAL',version='RACE_HETERO_TARGET_FACT_GROUP_V2_20261025',workspace=str(REPO),allowed_servers=['.66','.78','.250'],forbidden_server='.245',test_access=False,source_data_version='Official HGB LP public *_ini.zip; hashes in GOOGLE_ACQUISITION_*.json',split=dict(scope='NEW heterogeneous datasets only; four historical homogeneous splits untouched',target_holdout_fraction=.1,unit='canonical undirected target fact for HGBl-PubMed; directed typed user-artist fact for LastFM',seed=20261063,source='upstream visible training link.dat only',auxiliary_relations='retain source-visible non-target relations',self_loops='exclude source self loops from pair prediction and explicit graph projection; preserve original files',require_one_edge_per_head=False),negative_pool=dict(ratio=1,tail_type_constrained=True,exclude_self=True,unique_tails_per_head=True,excluded_positives='all target facts in public upstream training source, including the DRAFT validation part; reciprocal facts for symmetric target; NO test filtering',validation_seed=20261163,train_seeds=[20261063,20261064,20261065],train_schedule='one stored draw per paired model seed; repeat fixed schedule, no tuning',note='This offline benchmark-construction filter differs from native HGB uniform tails; explicit protocol approval is required.'),features=dict(HGBl_PubMed='native 200-dimensional text-derived attributes, shared by all methods',HGBl_LastFM='fixed unit-normalized Gaussian ID64 with seed20261063; zero learned feature parameters; shared by all methods',LastFM_semantic_attribute_evidence='DISABLED: no semantic native attributes; random IDs cannot count as attribute compatibility',common_policy='supplied native semantic attributes when present; otherwise one frozen label-independent ID convention; availability mask fixed by data schema, not validation outcomes'),scoring=dict(target='fixed single target relation per dataset, plus declared inverse consistency; not a generic relation-sensitive neural decoder',architecture='unchanged original NCNC+L1+L2+scalar L3 formulas; typed input adapter/projected graph outside core',legacy_projection='unweighted simple graph; retain typed triples/schema for query legality and masking',mask='target + explicit inverse + all reciprocal copies of the same symmetric target fact; rebuild derived contexts/caches',ambiguous_parallel_relation='fail, do not silently collapse'),evaluation=dict(primary='native HGB head-group MRR, first positive rank in each (source,relation) group',auxiliary=['group Hits@1/3/10','AUC','AP','candidate-positive reciprocal rank as separately named auxiliary'],ties='use pinned native evaluate ordering/tie convention; preserve identical candidate row order across methods',bootstrap='resample whole (source,relation) groups, same indices across all methods and aligned model seeds; do not multiply group count by seeds'),baseline_reference_budget_proposal=dict(status='NOT_AUTHORIZED_NOT_LAUNCHED',purpose='prerequisite original L3 references only; no RACE residual head training',datasets=2,paired_seeds=[0,1,2],fixed_epochs=20,fits_if_authorized=6,precondition='complete full L1/L2/L3 cache/target mask and one-seed GPU smoke checks before a reference queue'),datasets=datasets,training_enabled=False)
    putj('PROTOCOL_APPROVAL_DRAFT.json',config)
    putj('PREPARATION_STATUS.json',dict(state='DATA_ACQUIRED_AND_INPUT_ADAPTER_CHECKED_PROTOCOL_APPROVAL_PENDING',data_source_acquired=2,draft_protocols=2,input_adapter='PASS',full_host_gpu_smoke='NOT_RUN',original_l3_reference_fits=0,RACE_fits=0,forbidden_server_connections=0,all_ssh_connections_this_preparation=0,test_member_opened=False,protocol_approved=False,draft_v1='preserved, superseded by V2; v1 retained target self loops and native-style anchoring, do not train from it',next='explicit approval of new-data split/negative/input convention, then full-host integration precheck and authorized reference preparation'))
    with (OUT/'TWO_DATASET_PREPARED_INPUTS.csv').open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(datasets[0]));w.writeheader();w.writerows(datasets)
    put('DATA_VERSION_AND_ATTRIBUTE_PROVENANCE.md',r'''
# 数据版本与属性来源

两个真实异质LP数据的原始包已取得，来源为[HGB官方固定README](https://github.com/THUDM/HGB/blob/ca6fd5bb0c1ca32e63b132c8bfe8f11a4a6629fe/README.md)指向的公开LP Drive目录。实际读取node.dat、link.dat，以及LastFM的info.dat；测试边、标签成员只随原ZIP封存，没有打开/解压/参与特征或评分。文件清单中出现测试文件名不等于读取其内容。未调用会自动读test的HGB/DGL构造器。

GOOGLE_ACQUISITION_LastFM.json和GOOGLE_ACQUISITION_PubMed.json分别记录公开文件ID、下载URL、ZIP及每个白名单成员的SHA256。旧cloud.tsinghua地址返回7221字节HTML，两个失败记录及响应保留；没有将它们冒充数据。上游源码版本沿用62号固定提交；数据字节现在另有不可变指纹。

- LastFM：20612节点，user1892、artist17632、tag1088；3个原生关系。训练源122954条记录，目标r0 user→artist共74267条。原生节点文件只有ID/名称/类型，无属性；不是全零向量的“原生属性”。
- HGB-PubMed：63109节点，4类节点、10类关系；训练源236458条记录，所有节点均有200维有限、非零属性。目标r2是type1→type1的disease–disease；type1有20163个节点。不要与19717节点Planetoid PubMed混淆。

HGB论文总图规模与这里link.dat训练源规模不相同：本次没有读取测试成员来补齐论文的总边数。完整关系端点schema、权重范围、重复/自环数量在两个DRAFT_MANIFEST.json。

PubMed属性来源已进一步核实：其上游[HNE数据论文§4.1](https://pmc.ncbi.nlm.nih.gov/articles/PMC10619966/#S23)说明200维属性来自PubMed文本word2vec聚合，跨节点类型共享文本空间；不是本次用完整目标图拟合的嵌入。我们保留随版本提供的原属性，不用验证标签对齐或投影，也不重建未知测试边。这属于已有文本语料的transductive属性设置，不声称语料时间独立确认。

LastFM草案采用固定64维归一化随机ID向量，seed20261063，所有方法、所有训练种子复用同一矩阵，不搜索最优特征seed，不拟合标签，不引入可训练ID参数。其作用是让原有输入层/L3公式可计算；它不是语义属性，LastFM的新增“语义属性兼容”通道须关闭并报告缺失。已有[HNE基准论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC10619966/)也使用随机特征处理无属性场景，但指出该场景会限制部分消息传递模型性能。该选择作为本项目新数据适配约定等待批准，不称创新，也不证明强宿主已充分收敛。
''')
    put('NATIVE_PROTOCOL_OBSTACLES.md',r'''
# 原生协议中的实际适配障碍

以下均只使用上游公开训练源，不是项目历史test或官方排行榜的再评测。

1. 官方训练/验证划分在运行时产生，没有可直接复用的本项目既有验证清单。固定seed20261063后，按源码的逐关系、逐head首边保留及0.9随机划分规则做一次只读诊断：LastFM目标验证7341条；PubMed目标验证2168条，其中2018个正向/反向事实同时落入训练和验证。这个数字针对该模拟、该公开训练源及当前无向宿主的适配风险，不能泛化为“所有HGB论文都泄漏”。
2. 另用同类的类型约束均匀尾采样规则和独立重置的固定seed诊断，分别出现14和100个已知目标正边碰撞。该负例诊断没有复现官方构造器的完整随机调用状态，不能写成官方发布负例恰有这些错误；它确认“仅限定节点类型”不能保证不撞已知正边。
3. PubMed源图有1793个自环，其中565个属于目标r2。现有DCDLP预测不同节点的链路且projection丢弃自环；若不明确处理，就会改变任务或让部分target永远无法合法评分。
4. LastFM没有原生属性；使用相同常量会令原scalar L3的cos恒定、r=0。固定随机ID是待批准输入约定，不作为语义属性证据。

因此准备了独立的新数据专用V2草案。它没有被称为“原封不动复现HGB原划分”。四个历史同质网络完全保留，不重划、不换负例或指标。

第一次数据草案保存在draft_protocol_inputs/：它含目标自环，并沿用首边保留使有效验证比例偏离10%；该版已明确废止，不供训练。V2保存在draft_protocol_inputs_v2/，按无自环目标事实组准确留出ceil(10%)，不按验证效果或度数挑选。保留V1用于追溯，未覆盖历史结果。
''')
    put('NEW_DATA_PROTOCOL_FOR_APPROVAL.md',r'''
# 待批准的新数据适配协议 V2

这是可审阅、可重复的**草案**，尚未发布到训练队列。既有Cora/CiteSeer/Planetoid PubMed/collab不作任何协议变更。

| 项目 | HGB-LastFM | HGB-PubMed |
|---|---|---|
| 固定目标 | user→artist，r0 | disease–disease，r2 |
| 目标正例训练行 | 66840 | 30188 |
| 目标正例验证行 | 7427 | 3356 |
| 验证独立事实组数（非独立图样本） | 7427 | 1678 |
| 验证(source,r)查询组 | 1847 | 2123 |
| 输入属性约定 | 固定随机ID64；无语义属性 | 原生文本属性200 |

1. **划分**：仅在各数据版本给出的link.dat公开训练源中，目标事实组90/10；seed20261063。PubMed正反两行同组；LastFM按有类型的user–artist事实分组。其余原生关系作为可见辅助结构保留。去掉显式自环，源文件原样封存；PubMed排除目标565条自环和源图共1793条自环。
2. **负例**：按目标尾节点类型、1:1数量、每个(source,r)内不重复、排除自身及该版本公开训练源中全部已知目标正边。这里的过滤集合包括后续划入DRAFT验证的源正边；它只定义离线候选总体，不提供模型训练标签、选特征、拟合g或归一化。**这一离线候选构造约定需要明确接受**；没有查询隐藏test来过滤。故可保证“不撞已知源正边”，不能保证未知真实世界/隐藏测试事实都为负。
3. **输入**：LastFM随机ID矩阵已固定保存；所有P0–P4同权访问，不能单独提供P4，也不以ID相似度宣称属性兼容。其真实属性可用性为false，新增语义属性证据项置零。PubMed使用原生文本属性。不同可用性来自数据schema，不根据validation结果切换方法。
4. **关系与遮蔽**：对外接受(u,r,v)，先验证关系及端点类型，再交给原宿主使用的无向图投影。当前每网只评价一个固定目标，r绑定到该任务；该适配不增加关系敏感的神经解码器。目标、生成的逆关系和源文件中的同事实反向副本同时遮蔽，再重建派生上下文。遇到无法保留其他关系的平行边时拒绝适配，不静默丢失关系信息。
5. **评测**：主指标保留HGB按(source,r)分组、组内第一个正例的MRR定义；固定同一候选顺序和上游tie惯例。Hits@K/AUC/AP辅助报告。它与引文每正例20负例、collab共享负例池分别报告。Bootstrap按整查询组重抽，保留跨方法、跨训练seed对应，不按候选行或seed倍增样本。
6. **训练参照的范围**：原始L1/L2/L3数学定义和模型主架构保持；输入宽度按各数据约定配置。拟提请补齐两网各seeds0/1/2、固定20轮原始参照，共6次拟合，不扫描超参。该预算只用于缺失参照；先完成全L1/L2缓存与一个种子的GPU运行检查，再决定是否放行参照队列。RACE残差神经头不在此放行范围。

除输入/遮蔽检查外，完整宿主缓存、GPU数值/显存和原始L3参照分数尚未产生。当前不能报告P4−P3或RACE创新成功。

需要确认的原因来自原任务第12条：“禁止改动……负采样、划分与评估”。这里两个新增数据没有既有本项目validation清单，现有无向宿主还面临逆边/自环问题；本草案涉及新增划分与负例过滤，不能把它们默认为原协议。批准范围将仅限这两个新增版本。
''')
    put('INPUT_ADAPTER_CHECKS.md',r'''
# 输入适配检查

typed_input_adapter.py是独立的新数据输入适配层，没有改动原模型文件，接受typed三元组并拒绝错误关系/类型。它明确绑定每网单个目标r，不伪称已经实现联合多关系神经评分。所有方法未来必须使用相同投影和mask权限。

两网各24个既有源训练正例、DRAFT验证正/负候选完成数值检查：目标及逆边遮蔽通过，反向声明关系一致性误差0。使用历史源码AST单独提取contexts/features函数对照，LastFM/PubMed的原scalar L3特征最大误差分别约1.30e-8、1.08e-8（历史float32输出舍入）；没有导入会跑训练或重建历史缓存的实验模块。固定随机ID下LastFM样本r方差约0.00825，仅证明未恒等退化，不是性能证据。

四组负例数组（validation及3个训练seed）均通过节点类型、自环、重复以及已知源目标正边碰撞检查；train/validation目标事实（含倒序）无交集。原生源图权重存放在源文件，legacy投影使用无权简单图，所有对照一致，未把图权重偷加给RACE。

平行关系歧义玩具检查会拒绝不兼容projection；未知r、LastFM错误方向拒绝；未创建PROTOCOL_RELEASE.json时训练入口会拒绝加载草案。检查总时约84.79秒，CPU模型拟合0，神经训练0。

这些检查只覆盖输入、scalar L3和局部派生上下文。完整L1/R-G-P支撑缓存、L2路由、GPU训练/推理及未来全局PPR/残差缓存尚待真实集成检查；不将输入PASS升级成六网RACE预检PASS。
''')
    put('README_FIRST.md',r'''
# RACE真实异质数据准备：已取得数据，待确认新协议

已把上一轮的“缺数据”推进为可复核的输入与协议草案：两份官方训练源、版本指纹、实际schema/属性、负例与逆边诊断、V2候选数组，以及保持原scalar L3公式的输入适配代码均已保存。当前状态DATA_ACQUIRED_AND_INPUT_ADAPTER_CHECKED_PROTOCOL_APPROVAL_PENDING。

主要材料：

- NEW_DATA_PROTOCOL_FOR_APPROVAL.md：需要确认的具体协议及参照预算。
- DATA_VERSION_AND_ATTRIBUTE_PROVENANCE.md：两个官方包和属性的来源。
- NATIVE_PROTOCOL_OBSTACLES.md：实际逆边、自环、负例碰撞诊断及适用边界。
- INPUT_ADAPTER_CHECKS.md：原始公式、类型、遮蔽和负例检查。
- PROTOCOL_APPROVAL_DRAFT.json / TWO_DATASET_PREPARED_INPUTS.csv：精确配置和规模。
- PREPARATION_STATUS.json：哪些已完成、哪些尚未运行。

原始ZIP、白名单训练源、V1/V2草案NPZ和固定ID矩阵位于：
E:/Z/后续实验结果_20261018/63_RACE_HETEROGENEOUS_PROTOCOL_PREPARATION_20261025

V2是推荐草案；V1已废止保留。四网历史输入、结果和原L1/L2/L3源码保持。没有连接任何服务器，`.245`连接数0；测试成员没有打开/解压，未进行评分或用于构造候选。没有启动神经训练、RACE拟合或长时间监控。

下一步只在明确批准新增协议后，继续完整宿主的接入预检及获准的原始参照补齐。原62号RACE预检NO_GO尚未被改写为方法GO；P4/P3仍未比较。

workspace_info/execution_output仍未挂载，沿用本地Git工作区核验及实际文件list/read/diff检查。62号协议文内的固定提交文件名被占位符替换误写；实际应读62号PINNED_UPSTREAM_COMMITS.json，本目录使用的是该真实文件，数据和提交值不受文内笔误影响。
''')
    for name in ['hetero63_acquire.py','hetero63_google_source.py','hetero63_prepare.py','hetero63_check.py','hetero63_reports.py']:
        shutil.copy2(str(Path('E:/Z')/name),str(OUT/name))
    shutil.copy2(str(MIRROR/'typed_input_adapter.py'),str(OUT/'typed_input_adapter.py'))
    for p in OUT.iterdir():
        if p.is_file() and p.suffix in ['.md','.json','.csv','.py']:shutil.copy2(str(p),str(MIRROR/p.name))
    print(json.dumps(dict(state='PROTOCOL_APPROVAL_PENDING',datasets=datasets,local_artifact_directory=str(OUT),git_review_directory=str(MIRROR)),ensure_ascii=True))
