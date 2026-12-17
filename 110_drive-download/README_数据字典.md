# 正式数据怎么读

全部1140条逐种子指标.csv：dataset/seed/host/arm/epochs/split标识实验，mrr/hits10/hits20/auc/ap越高越好，ce越低越好。test共510行，validation共630行；每个固定数据集/方法10种子。

正式test全部51个方法数据集组合_6指标均值标准差.csv给17配置×3数据集的均值、样本标准差、中位数。18项预声明比较另有完整paired-bootstrap区间与Holm p。

逐次运行与模型评分中包含600个host validation_scores.npz、90个LPFormer辅助/最终validation NPZ、510个test scores.npz。额外6个router_context_diagnostics.npz为validation描述数据。无模型参数权重和原始数据集。
