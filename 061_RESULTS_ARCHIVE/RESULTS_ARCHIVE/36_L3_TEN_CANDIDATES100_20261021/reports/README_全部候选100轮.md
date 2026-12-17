# 全部十候选：固定100轮统一比较

用户最新要求：全部10个L3候选按100轮完成，不按20轮成绩筛除。服务器10.16.126.245，mei_env，任务L3_TEN_CANDIDATES100_20261021。

## 矩阵与预算

- Cora/PubMed/CiteSeer；配对种子0/1/2。
- 10个审核后的候选×9cohort=90条。
- 各候选对应打乱90条，4个通用强对照36条。
- 共216条**从相同初始化开始的100轮**训练，原版/旧CAPACITY100共18条参考复用。
- 固定第100轮为主要终点；5、10及20至100每10轮的分数均保存。

20轮阶段已完成216/216。其checkpoint无Adam/RNG，因此本轮不声称20→100精确续训。没有根据20轮排名修改候选、学习率或模型结构。Feature_ops与20轮原版字节一致，缓存按84文件哈希核验并引用原缓存，不再拟合特征。

100轮是本轮预先声明的统一预算，不是所有论文通用的充分性标准。程序不按bestepoch替换固定100结果，不访问test或新划分，不画图、不改论文、不自动开始下一个算法或200轮。

## 并发与存储

小图最多10进程、PubMed最多6进程，按实时显存余量分批并行。单卡显存不足时排队，不承诺任何时刻全部10个方法都占用GPU。所有10个候选均在完整队列内，方法启动记录见STABILITY_SNAPSHOT.json。

216个20轮模型和结果已完整归档至相邻35目录，逐文件SHA256与服务器一致后，仅删除服务器重复的epoch20权重，释放779,370,304字节。原35缓存是当前任务依赖，**100轮结束前不得删除或移动**；新cache/<dataset>是指向它的symlink。数据集未删除。清单TEN20_VERIFIED_LOCAL_CHECKPOINTS.json、STORAGE_RELEASE.json。

维持2GiB磁盘余量；预计新最终模型及11点分数/探针约1GiB。只保存最终100轮model-only权重，不承诺优化器中途恢复。

## 读取与取结果

服务器 `/home/ubuntu/DCDLP-main/L3_TEN_CANDIDATES100_20261021`。

- STATUS.json：实时进度，完成要求216/216。
- results/<dataset>/<arm>/seed<seed>/：epoch100.pt.gz、每轮损失/负例/RNG记录、11点validation与探针。
- reports/ALL_PER_SEED.csv、ALL_MEAN_SD.csv、PAIRED_CONTRASTS.csv、CLASS_CE.csv。
- reports/UNIFIED_CANDIDATE_REVIEW.json和FINAL_REPORT.md：全部完成后自动分析，探索领先不等于新颖/机制成立。

本地 E:/Z/ten100_server.py status / fetch，E:/Z/ten100_snapshot.py简洁状态。旧Python可按UTF-8读取脚本再compile执行；认证静默使用既有helper。

源码身份与缓存：WORKSPACE_VERIFICATION.json、CACHE_REFERENCE_MANIFEST.json、BUILD_AUDIT.json、SOURCE_FREEZE.json。主agent确认稳定运行及10方法已启动后停止前台监控，等用户通知取结果。
