# L3自适应背景校正：本轮依据与运行

## 最新状态：已完成并分析

9/9训练已完成，完整结果、18个checkpoint和18个评分文件已取回。20epoch自适应版Hits50为0.626778，原始lambda1为0.634229；本版本不替换原始L3。阅读本目录“完整结果与研究判定.md”和reports/内八指标/配对/实际lambda分布。没有启动后续救援或新test；下方“正在执行”是启动时的历史记录。

## 已完成并取回

23_OGBL_COLLAB_20261019：9/9原始训练，全部checkpoint/validation score已取回；20epoch Proposed Hits50=.634229，对NCNC=.640298为−.006069，但Hits10+0.167260、AUC+0.006796，均3/3。

24_LINKMOE_COLLAB_20261019：3/3门控训练，800epoch主预算。明确是NCNC+BUDDY两专家作者架构适配版，不是完整专家集复现。同校准尾部Hits50：Proposed.722809、Link-MoE.729023、固定专家均值.737095。尾部负例20000，不与完整验证100000负例混比。作者完整多专家/启发式外部覆盖仍待补，不能因为有这个版本就删掉待办。

固定原checkpoint移除加性L3（不重训，router仍有r），总体Hits50下降.013276，三种子一致；但min_degree=2–3组加性头作用−.011563，4–6组−.004616，>=7组+.028756，均三种子同向。b最低组−.020716，三种子同向。事后分组是探索性证据，不是新盲确认；它说明原L3总体有用、但可靠性异质性值得一次有强对照的小筛选。

原始L3保留，只有新候选在本轮接受筛选。q−lambda*b不是已经成立的新创新。

## 正在执行

服务器10.16.126.245，/home/ubuntu/DCDLP-main/L3_ADAPTIVE_BACKGROUND_COLLAB_20261019，mei_env。

3个新版本×种子0/1/2=9次20epoch训练，原lambda1的3个参考训练复用。固定5/20checkpoint，20为主；原图划分/训练负例/评估总体/NCNC及R/G/P/router不变。三对照语义模块均54参数，无padding；原始语义头33参数。

- ADAPTIVE：21参数lambda网络，lambda=2sigmoid(g(z))，z=[log最小度、logCN、b]训练标准化；初始lambda1。加原33参数L3head。
- ORDINARY_MLP：同样五个独立信息变量c/q/b/log度/logCN，5→3→7→1，54参数，检验普通非线性与加参数效应。
- SHUFFLED_CONDITION：与ADAPTIVE相同54参数，只在相似度桶中联合打乱可靠性向量；q/b保持原候选对应。训练与验证分别置换，不互移数据。

预处理28秒完成；条件打乱改变约99.996%的训练出现次、约99.988%的验证候选，控制不是几乎不动的弱shuffle。

新模型总39949参数（原39928），新增语义21；ADAPTIVE/MLP/SHUFFLE同容量，原lambda1不是排除容量效应的对照。所有方法重训完整模型，L1/L2结构定义保持不变，历史模型权重不动。L2仍用原r，故仅研究加性L3背景强度。

test关闭，不画图、不写稿，不新增独立图划分，不按test选方法；不自动扩种子或救援调参。对原lambda1有收益但不胜MLP/shuffle，只能保留性能线索，不能声称结构条件必要性。新颖性尚未确认。

## 查询与取回

本地代码：E:/我的资料库/Documents/Downloads/DCDLP-main/L3_ADAPTIVE_BACKGROUND_COLLAB_20261019。

状态：使用E:/anaconda/python.exe执行E:/Z/adaptive_collab_status.py；保存STABILITY_SNAPSHOT.json。

完成后取回results/各arm/seed*/result.json、validation_epoch5/20.npz、epoch5/20.pt.gz及logs。参考数据在23目录results/Proposed/seed*。已有父任务精确R/P缓存位于/dev/shm，重启后需重新生成；原始数据和最终结果在持久盘。

协议PROTOCOL.md、SOURCE_FREEZE.json、LAUNCH.json保留工作区/源码/固定设置。服务器当前约8GiB空闲；本轮新增约200–300MiB衍生输入/结果，未继续删除旧数据，未删除数据集。

下一步只在结果取回后评估各预算/种子/全部指标；不能把当前候选称为已确认创新。其他外部实验待办、最终图表仍保留。
