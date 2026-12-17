# JSC-NCN v3 状态恢复

2026-11-10，Asia/Shanghai。JSC 的工作区为 V100 上 /home/collaborator/jsc_ncn_v2。本机可见 E:/Z 与 DCDLP-main，未找到单独的 JSC_NCN_v2_CODEX_HANDOFF.md。D:/ncnc提升 未挂载。复用服务器的 run_jsc.py、jsc_model.py、jsc_data.py、正式配置与验证快照，副本位于 ../source_v2 和 ../recovery。历史 DCDLP 结果单独管理。

- 旧队列在 21:37 的状态为 15/60，未生成测试锁及测试完成文件。原控制器 PID 947087 带 --test，迁移证据包含完整 argv、脚本哈希、原因和完成数。暂停控制器，保留正在执行的训练子进程。Pubmed_B8_s0 自然结束后，以相同脚本、相同 run 目录和无 --test 参数恢复，已观测新控制器 PID 962759 正在运行 Pubmed_B2_s0。原始日志、训练和检查点均保留。
- V2 B0/B6 使用同 seed 划分与逐批目标、图、负例。不同 seed 的划分不同。B0 继承 NCNC 编码器与补全打分。B6 使用预热、5 轮恢复、主干 0.25 倍 LR 和恢复辅助损失。B1 一阶残差，B2 独立方差，B4 仅链接损失，B5 恢复阶段，B7 合法交换，B8 关闭链接残差但保留恢复与日程。
- V3 复用对应 B0 checkpoint 与原划分哈希。旧 runner 的数据构造返回 test split，V3 仅消费训练/验证张量。V3 入口无测试评估分支。试跑和正式对照均按验证 Hits@100 比较。
- V100 16 GiB，预检时旧作业约占 1.6 GiB，磁盘约剩 56 GiB。V3 每次只运行一个训练 fit，和旧队列共享设备。服务器环境 mei_env 有 PyTorch、CUDA、PyArrow。保留旧队列和已有负结果。

