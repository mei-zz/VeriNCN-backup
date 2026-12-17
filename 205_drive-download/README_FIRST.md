# ROLE聚焦消融正在后台运行

先读EXISTING_EVIDENCE_AND_MISSING_CONTROLS.md：108份已有内部/外部记录复用、不重复FULL或NCNC/BUDDY训练。只补两个缺失机制对照（单删响应角色求和、角色大小），三数据集三种子各100轮，共18次。已有Cora/AP支持保留ROLE，新增两对照决定“非加性项必要”是否有证据。

ROLE_COST_MEASUREMENTS.md已有本轮独立成本测量；不将旧十候选联合预处理归到ROLE。LAUNCH_STABILITY_CONFIRMED.json记录稳定启动。C2C_HANDOFF.md与SOURCE_FREEZE.json/PROTOCOL.md定义本轮。

服务器/home/ubuntu/DCDLP-main/ROLE_COALITION_FOCUSED100_20261021，10.16.126.245，mei_env；取回E:/Z/role38_server.py status/fetch。完成后自动产出reports/ALL_PER_SEED.csv、ALL_MEAN_SD.csv、FULL_ROLE_PAIRED_CONTRASTS.csv、ALL_RESULTS.json、COST_ALL.json、FINAL_REPORT.md。固定100终点与尾段均报告；验证每正样本20负候选。无test、新划分、画图或论文更改。前台在稳定后停止，由用户后续要求取结果。
