# V30B 稳定启动记录

状态：RUNNING，正式 PHASE_A 已启动；不是最终实验结论。

- 正确服务器：10.16.15.66，zhoulihui-ProLiant-DL380-Gen9。
- 认证配置：E:\Z\.env，仅用于 SSH 认证，凭据未输出。
- 服务器项目：/home/zhoulihui/DCDLP-main。使用独立部署，原 /home/zhoulihui/lchr_v2 未覆盖；209 个迁移文件哈希已核验，原有同路径文件未发现内容差异。
- 环境：conda activate mei_env；Python /home/zhoulihui/anaconda3/envs/mei_env/bin/python。
- PyTorch 2.8.0+cu128、PyG 2.5.3、NumPy 1.26.4、SciPy 1.15.2，与原实验环境一致。
- 原环境 torch_sparse 0.6.18、torch_scatter 2.1.2 已迁入项目专属 .deps，保持现有 conda 环境及冻结方法源码不变。
- 路径校验：PASS，独立 DFS、分支计数、目标边排除、交换对称性及新种子枚举内核检查通过。
- 确定性预检查：Cora、PubMed 分别两次独立进程，验证分数逐位一致，最大差异 0。
- 架构：采用用户批准的 R/GRAPH/X 三个 75 参数槽；A1–A4 共新增 225 参数，A0 参考组新增 75 参数。
- 启动确认时正式任务完成 7/30，其他任务继续训练，无当前执行错误；最大六任务并行，GPU 利用率 100%，显存约 6.5GB，磁盘剩余约 26GB。
- 后续根据预注册门槛自动决定新种子 8–12 复验及一次训练集派生内部验证，结束后自动写入全部指标、配对对照、审计和 FINAL_REPORT.md。
- 测试集未开启，创新点 1 未修改。

旧登录助手曾连接到另一台机器。仅本次误启动的 V30B supervisor 及子进程已终止，其他任务未终止；该机器上的技术预检查不进入正确服务器的正式结果。正确服务器重新执行了独立预检查。冻结清单中的旧绝对路径仅由 V30B 的部署适配器重定位，原源码和清单字节保持不变。

遵照用户要求，完成稳定启动确认后停止会话，不持续监控。后续取结果时使用 E:\Z\pbd30b_remote.ps1，并读取正确服务器 /home/zhoulihui/DCDLP-main/result/innovation2/PBD_V30B/RUN_STATUS.json 和 FINAL_REPORT.md。
