# coding: utf-8
from pathlib import Path
import json,hashlib,shutil,subprocess,time
from converge64_inventory import OUT
REPO=Path('E:/我的资料库/Documents/Downloads/DCDLP-main');P=REPO/'FIXED_MODEL_CONVERGENCE_20261025'
def put(n,s):(P/n).write_text(s.strip()+'\n',encoding='utf8')
if __name__=='__main__':
 put('USER_AUTHORIZATION.md',r'''
# 执行范围

用户2026-10-25：“按照上诉要求开始实验推进（同样不要使用我的.245服务器，其他三台服务器充分利用性能，以最快速度完成）”。据此启动固定主版本的收敛实验：复用四网匹配历史结果，补COUNT/COS控制和直接超图卷积基线，扩展HGB-PubMed。此前63号已准备的具体V2新数据协议用于HGB-PubMed；LastFM暂缓。没有启动RACE/J/COSI/KD新模块。

主工作区本地Git根为DCDLP-main，服务器也是其同名部署目录。所有入口只允许.66/.78/.250，.245在创建SSH连接前拒绝。test保持关闭，历史文件和原模型源码保留。本轮新增定义、配置、代码和结果位于独立64号目录。
''')
 put('METHOD_AND_FAIRNESS.md',r'''
# 固定方法与公平性

五数据集：Cora、CiteSeer、Planetoid PubMed、ogbl-collab、HGB-PubMed。前三网主指标MRR（每正例20负例）；collab主Hits@50（共享100000负例池）；HGB-PubMed为既定head-group MRR。不得跨协议平均MRR。

五方法：

1. FULL：原始scalar L3的CONTRAST_JOINT/Proposed完整模型，20轮。
2. COUNT：已有75参数COUNT_NEW_FUSION对照，R细粒度token替换为log1p(T)/log1p(S)计数头，保留G/P、23维情境路由和33参数原L3。原R声明75、结构活跃51，COUNT为75活跃，不宣称有效函数类严格等容。
3. COS_CONTEXT：本轮新冻结的强语义控制；在路由情境和独立33头两处，将r同时换成端点cosine，各自仅使用训练统计标准化。参数数量不增加。它比只更换独立头的旧D_COS作用范围更广，名称/结果不混报；不得据单个对照宣称原始语义因果机制已确立。
4. NCNC：同协议原始宿主。
5. HGNN_STAR：HGNN归一化超图关联传播，两层64维、dropout0.1、对称乘积链接解码器，使用同一原生属性和训练图闭邻域超边。计算G=Dv^(-1/2) H De^(-1) H^T Dv^(-1/2)，稀疏分解执行；数值检查与稠密公式相差5.96e-8。它是HGNN到当前LP任务的明确适配，**不是NSLR-HMANN或DHGNN作者结果的重现**。

作者代码审查与版本保留在third_party及UPSTREAM_BASELINE_SOURCES.json。NSLR作者实现涉及N×N稠密求逆；DHGNN公开代码涉及稠密图处理及不同输入/评分约定，未为填表强行改成新模型。当前采用可在完整图上按共同遮蔽规则运行的稀疏HGNN基线；若未来需要最接近的NSLR正式比较，须另列准确适配范围，不能把本批HGNN分数冠以NSLR名称。

历史33组直接复用（FULL12、COUNT9、NCNC12），75个固定单元中补42组。额外保留已归档RICH/SUM/SHUFFLE情境控制，结果均在RUNTIME_AND_EXISTING_RESULTS.json；它们不按数据集选择后替换主方法。复用FULL/COUNT的9个引文配对已核对输入与逐epoch负例哈希一致。CiteSeer在.66缺失的20轮schedule从.250复制，60个epoch/seed数组哈希均与历史FULL trace一致。

历史四网划分、候选、负例schedule保持。HGB仅使用已准备V2：公开训练源中目标事实组90/10、seed20261063，正反同组，r2 disease–disease，原生文本属性200维，1:1类型合法负例并排除公开源已知正边，不使用test过滤。离线候选过滤范围包括拟划入validation的公开源正事实；其身份不用于拟合模型、选特征或归一化。该适配协议与官方随机tail HGB设置有差别，报告为本项目适配验证，不能对照官方排行榜直接声称胜出。

HGB使用2048训练batch，其余沿用1152/384/2048/8192。HGB的15组共同使用该预算与负例。训练时保留可见辅助关系，移除整个batch的目标及逆/重复事实；原vendor loop从监督边重建图会丢辅助关系，因此HGB采用显式共享训练loop。原L1/L2/L3计算定义保持；mask后重新构建图上下文，结构缓存采用原冻结kernel、无token/path截断。

输入层只为固定单目标关系提供三元组合法性和逆关系一致性；宿主仍是原无向投影，不将其称为新关系敏感神经编码器。

软件版本分别记录为.66 Torch2.8/cu128、.78 Torch2.6/cu124、.250 Torch2.5/cu124，设备V100/P100。HGB FULL/COUNT/COS按种子成组在同一设备执行；NCNC/HGNN外部参照与部分受控组可能在不同设备，保留版本/设备/耗时，不宣称跨设备逐位数值重放。
''')
 put('RUNNING_HANDOFF.md',r'''
# 固定模型收敛实验：后台执行

唯一训练目录：各允许服务器的DCDLP-main/FIXED_MODEL_CONVERGENCE_20261025。
本地结果根：E:/Z/后续实验结果_20261018/64_FIXED_MODEL_CONVERGENCE_20261025。

主队列：

- .66：Cora/CiteSeer COS与HGNN，以及collab COS；V100承担较重的R token对照。
- .78：Planetoid PubMed COS/HGNN、collab COUNT。
- .250：HGB全部可见结构缓存，NCNC/HGNN参照，collab HGNN，以及HGB seed0的FULL/COUNT/COS。

为加快收尾，HGB seed2的FULL/COUNT/COS成组交给.66，seed1成组交给.78。通过相同缓存副本和自治结果回传协调，中央队列等待这些单元的真实COMPLETE结果，不重复拟合。后台助手受GPU剩余显存准入控制，不打断其他训练；所有失败保留。

主进度STATUS64.json，助手HELPER_STATUS64.json，CiteSeer恢复队列RECOVERY_STATUS64.json，跨服务器结果RELAY_STATUS.json，逐拟合results/<dataset>/<arm>/seed*/result.json和validation_epoch20.npz。主队列中最初CiteSeer blocked记录作为历史保留，其后由恢复队列补齐，不据历史blocked重复拟合。主状态显示COMPLETE但存在failed/blocked时不能宣布全部完成；先检查恢复队列、错误清单及实际75单元覆盖。

预检使用完整可见训练图和完整声明batch的一步梯度检查，通过后才跑正式20轮。mini validation只供数值/显存检查，不用于模型选择；正式验证完整候选保存。CiteSeer部署缺schedule/旧输入与PBD情境缓存，以及collab mini池不足Hits100的启动错误已修复并存档；恢复来自允许服务器上的既有同协议数据，完成的正式拟合没有重训或覆盖。大缓存使用服务器内网直传；最初桌面中转已取消，未中断任何服务器训练。

下次取结果：读取三台状态和逐拟合原评分，按REUSE_MANIFEST/补齐清单去重，重新计算MRR/Hits/AUC/AP、逐seed差值、查询级配对区间。异质以(source,r)整组bootstrap，跨seed保留列，不倍增样本；citation按原正查询；collab固定共享负池。源论文/历史test不读取，无新test授权。

执行后停止前台长期监控，待用户要求时取结果。阶段状态不等于性能GO；不按提前返回的validation分数改变队列。稳定确认与实际进度以STABLE_HANDOFF_CONFIRMED.json为准。
''')
 put('README_FIRST.md',r'''
# 64号固定主版本收敛实验

目标：判断候选超边对与语义上下文的具体设计，相对普通结构/语义控制及超图卷积基线是否有实际、可重复的增量。固定原始scalar L3完整模型，不继续增加创新模块。

五网络×五方法×三种子，共75单元；历史匹配结果33组复用，新拟合42组，固定20轮。三台允许服务器并行，.245连接数0，test关闭。

先读PROTOCOL64.json、METHOD_AND_FAIRNESS.md、RUNNING_HANDOFF.md。全部已有结果和复用来源在本地64号REUSE_MANIFEST.json、reused/及配对核验文件；新结果保存在服务器results/，取回后再作性能判断。

HGB-PubMed使用已准备的独立适配协议与原生200维文本属性；LastFM暂缓。HGNN_STAR是明确的LP适配基线，不标为NSLR/DHGNN官方重现。软件、参数、输入权限、开销及对照边界均单独记录。

截至启动阶段，已有新拟合完成，但实验没有全部结束。当前不作论文创新GO/NO_GO或投稿保证。原始失败记录保留；后台稳定后停止前台监控。
''')
 files={str(p.relative_to(P)):hashlib.sha256(p.read_bytes()).hexdigest() for p in P.glob('*.py')}
 for rel in ['PAPER_CONTEXT_CONTRAST_20261017/experiment.py','L2_JOINT_OPTIMIZATION_20261019/runner.py','L1_IN_NEW_FUSION_20261019/runner.py','PAPER_OGBL_COLLAB_20261019/runner.py','PAPER_OGBL_COLLAB_20261019/features.py']:
  files['original/'+rel]=hashlib.sha256((REPO/rel).read_bytes()).hexdigest()
 (P/'SOURCE_FREEZE64.json').write_text(json.dumps(dict(files=files,note='Bug-fix versions preserved by attempt records; no change to model equations or completed fits',test_opened=False),indent=2),encoding='utf8')
 for p in P.glob('*'):
  if p.is_file() and p.suffix in ['.md','.json','.py']:shutil.copy2(str(p),str(OUT/p.name))
 for name in ['converge64_inventory.py','converge64_probe.py','converge64_collect.py','converge64_deploy.py','converge64_launch.py','converge64_repair.py','converge64_balance.py','converge64_relay_deps.py','converge64_compact.py','converge64_numeric.py','converge64_stability.py','converge64_handoff.py']:
  shutil.copy2(str(Path('E:/Z')/name),str(OUT/name))
 print(json.dumps(dict(output=str(OUT),code=str(P),historical_reused=33,new_fits=42,total_cells=75,forbidden_server_connections=0,test_opened=False),ensure_ascii=True))
