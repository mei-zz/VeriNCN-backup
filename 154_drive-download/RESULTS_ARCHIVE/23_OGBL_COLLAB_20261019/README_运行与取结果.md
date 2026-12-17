# ogbl-collab 新数据集实验

任务 PAPER_OGBL_COLLAB_20261019，服务器10.16.126.245，项目/home/ubuntu/DCDLP-main，mei_env。

## 当前任务

- Proposed（当前CONTRAST_JOINT+原始L3）、NCNC、作者BUDDY。
- 首批种子0/1/2，各20epoch，共9次训练，固定保存5/20轮；20轮主预算，无按验证结果救援或挑种子。
- 官方时间划分，共235,868节点；train原始1,179,052条、去重图967,632边；validation60,084正例与100,000个共享负例。
- 官方主指标Hits@50；同时记录Hits10/20/100、global_pool_MRR、CE/AUC/AP。这里的MRR不是原来的20负例MRR，不能直接拼入旧引文图排名。
- 尚无新test授权，test关闭。没有新划分、模型改动、自适应L3、图表或论文改写。

## 稳定性与资源

实际训练与CPU精确特征预处理并行；依据空闲VRAM允许两个训练worker。BUDDY缓存独立锁防并发重复，CPU/GPU并行准备。196个toy候选检查通过；真实NCNC minibatch梯度通过。精确R token多重集以相同token+整数权重压缩，未截断或抽样，池化误差2.384e-7。

首次启动遇到RAM目录软链接目标未创建，修复后重启控制器并接管仍在运行的NCNC seed0，没有重复训练该作业。历史日志保留，旧Traceback不表示修复后的新进程失败。判断当前状态看STATUS.json、实际进程及最新日志行。

派生R token/feature缓存放/dev/shm/DCDLP_COLLAB_20261019，项目cache中是软链接。此缓存重启会消失；原始数据、输入、checkpoint、validation scores留在持久盘。恢复时需重做派生缓存，不可把软链接当备份。记录实际缓存大小后可再决定本地归档，不提前保留全部重复中间文件。

## 空间备份

E:/Z/服务器腾空间备份_20261019_COLLAB/

1015个已完成任务的检查点/可重算PPR缓存逐项SHA256验证后删除服务器副本，共释放7,746,019,524bytes（约7.21GiB）。REMOTE_MANIFEST.json、FULL_BACKUP_AND_REMOVAL.json保留逐文件记录。旧数据集/依赖/源代码/结果指标未删除；不要因为服务器找不到这些旧checkpoint就判断它们丢失，先查本地备份。

## Link-MoE 后续

源码已固定279872bc45776a396fbf22840d6a27d02e68b2f7，位于本轮third_party/Link-MoE。官方完整版本还依赖NCN、GCN、NeoGNN、SEAL、MLP、n2v等专家和启发式预测，不能把本轮3模型直接叫完整Link-MoE。本轮先完成ogbl-collab转移；取回结果后补完整Link-MoE依赖/验证协议。上游main.py默认读test，后续必须在新授权边界内适配，不能直接原命令运行。

## 查询与取回

本地代码：E:/我的资料库/Documents/Downloads/DCDLP-main/PAPER_OGBL_COLLAB_20261019。

使用E:/anaconda/python.exe运行该目录server.py status。服务器STATUS.json、results/模型/seed*/progress.json可读；完成后有reports/ALL_PER_SEED_VALIDATION.csv，各run保留result.json、validation_epoch5/20.npz、epoch5/20.pt.gz。认证通过现有SSH helper静默完成，不输出凭据。

源协议PROTOCOL.md列出官方collab宿主参数、共享batch8192适配、固定训练负例池、BUDDY recipe和纯训练图限制。它是预先冻结的20epoch转移实验，不是官方100epoch最佳模型复现。

下一步：等待本轮完成，返回全部9个run与逐种子配对，再补Link-MoE；若需L3创新，先分析新网络失败候选，不预先实现lambda(u,v)。
