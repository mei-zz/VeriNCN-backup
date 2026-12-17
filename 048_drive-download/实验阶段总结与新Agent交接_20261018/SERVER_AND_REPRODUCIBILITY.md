# 服务器、数据与复现边界

本包未重新连接服务器；以下资源是此前记录，不是当前实时状态。新Agent启动时重新查询。

- 远端 /home/ubuntu/DCDLP-main，无.git。本地真实Git项目见主交接。
- 环境 /home/ubuntu/anaconda3/envs/mei_env/bin/python，使用mei_env。
- 记录硬件V100 16GB、40CPU、约125GB RAM；上次可用盘仅约2.5–2.7GiB，至少保留2GiB。新任务先查df和实际GPU任务，再排并发。
- SSH E:/Z/v35a_ssh.py 的connect()；或项目PAPER_REPRODUCIBILITY_REPLAY_20261017/server_io.py。仅为认证读取.env，不输出任何键值，不把.env复制到交接或Git。
- 数据集保留服务器；任何清理先下载归档并核验。不要删后续任务目录。checkpoint多数仍在服务器，结果本地备份不等于权重已备份。
- 旧共享依赖result/PAPER_FINAL_EXPERIMENTS/runtime/dsr32、HYPERGRAPH_RESEARCH、/home/ubuntu/lchr_v2可能被import/缓存路径使用；目录旧不等于可删。
- E:/anaconda/python.exe为Python3.7，copytree的dirs_exist_ok不可用。服务器Py3.11/Torch2.8；datasketch1.6.5已安装，勿无理由升级。
- Git下载如受旧localhost代理阻塞，单命令git -c http.proxy= -c https.proxy=，不改全局设置。

## 可找回已完成结果的代码入口

PAPER_BUDDY_BASELINE_20261018/collect.py、retrieve_all.py；PAPER_REVIEW_COMPLETION_20261018/retrieve.py。先读脚本确认参数与输出，不盲目运行controller或覆盖已归档结果。BUDDY training状态TRAINING_COMPLETE_TEST_CLOSED与独立test状态COMPLETE60共同判定，不能只看前者。

## 候选语义与已知问题

既有标准LP划分来自历史RandomLinkSplit，准备好的数组为准。validation每正例20负例，train-complement全局无向非自环对池，不是固定source节点替换。seed72200/72201，自己正例检查备用72202；三数据集生成回放哈希一致。

validation过滤train正边和自己的query正边，未排除别的validation正边：Cora0/5260、PubMed2/44320、CiteSeer1/4540负候选为其他validation正例。无train交集/自环/自己正例/重复负边。已用保存分数做去除三条的描述性敏感性分析，方向基本保留；不能改主结果，也不能称新盲验证。见evidence/VALIDATION_COLLISION_SENSITIVITY.json。

历史test候选生成语义与val不同：排除全known positives，固定约1000负例/query；最新只做代码审查，没有重新打开test。不要为本次交接重新扫描test或执行数据加载器。

候选相关特征必须目标边删除；训练组不得复用评估负例；归一化只由训练发生的候选统计拟合。不同baseline要审计相同候选数组、endpoint规范与mask语义。

现有20epoch使用固定候选总体扩展，不是原生逐epoch重采样。现有所有test评估是历史test复用；旧授权仅覆盖列明批次，全部完成，不扩展至下一方法。
