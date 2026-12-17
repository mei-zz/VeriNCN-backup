# L3 角色背景校正 · 200轮实验

任务：L3_ROLE_BACKGROUND200_20261020。服务器：10.16.126.245，conda环境mei_env。

## 本轮内容

原始 L3 保留。新候选增加共同／独占邻居语义的背景校正特征，检验角色分解是否提供独立增量。

三个数据集 × 三个配对种子 × 五个方法 = 45条轨迹，最终均200轮。18条原版／容量对照从完整100轮状态续训；27条新分支从头200轮。主要终点固定200轮，另保留100轮和150–200轮稳定性证据。

阅读顺序：RESEARCH_DIRECTION.md → PROTOCOL.md → WORKSPACE_VERIFICATION.json → SOURCE_FREEZE.json → STABILITY_SNAPSHOT.json。

## 服务器位置

`/home/ubuntu/DCDLP-main/L3_ROLE_BACKGROUND200_20261020`

STATUS.json 是实时队列状态；STABILITY_SNAPSHOT.json 是带时间戳的启动核验，不能用于判断之后是否完成。

日志：logs/；结果：results/<dataset>/<arm>/seed<seed>/；特征检查：cache/<dataset>/READY.json；自动配对分析：reports/PER_SEED.csv、PAIRED_CONTRASTS.json、ALL_RESULTS.json。

## 本地取结果

E:/Z/role200_server.py 的status查询与fetch下载沿用现有SSH认证程序，不输出凭据。可通过本机Python执行脚本；本机旧Python遇中文编码问题时，按UTF-8读取并compile执行。

完成门槛：STATUS.state=COMPLETE，45/45条result.json，固定200轮分数齐全。届时先报告固定终点各指标与配对差异，再报告100→200及尾段波动；所有数据集和种子保留。不要根据best_validation替换固定200主结果。

本轮不访问test、不新划分、不画图、不改论文、不自动开发下一个变体。旧29队列仍保持USER_STOPPED；仅新任务复用其已完成的18个100轮检查点。

## 空间与修复记录

本地完整归档核验后删除服务器48个重复BUDDY权重，释放1,077,741,915字节。见BUDDY_LOCAL_BACKUP_MANIFEST.json、SERVER_SPACE_RELEASE.json。数据集和当前依赖未删除。

第一次启动在特征准备前因新旧通用模块名features冲突停止；已改名role_features并保留原启动记录，未修改方法公式。见STARTUP_CORRECTION.json及服务器infrastructure_revisions/。后续状态以最新STATUS和快照为准。
