# VeriNCN — 论文全部实验数据与中英文投稿包统一归档目录

- **归档日期**：2026-11-27
- **根目录绝对路径**：`E:\Z\VeriNCN`
- **归档属性**：100% 物理实体独立副本（目录内**零 NTFS Junction / 软链接**），可直接整包上传云盘备份或跨机迁移；原始 `E:\我的资料库\Documents\Downloads\DCDLP-main` 与 `E:\Z` 旧目录保持未删未改。
- **实验协议边界**：全篇累计 **`2,047` 次无泄漏验证拟合**，严格保持 **`test=False`**（零官方 Test 集接触）。

---

## 目录结构索引

```text
E:\Z\VeriNCN\
├── README.md                                  # 本索引文件
├── experiments\                               # 全部 2,047 次论文实验数据与原始归档
│   ├── SAVC_NCN_20261124\                     # [198 次] 前置诊断与从头训练 60-epoch 收敛提速（Fig. 6 / Appendix Table C.20）
│   ├── SAVC_V2_FORMAL_20261124\               # [351 + 432 = 783 次] 统一宿主全 9 图正式主实验 + 超参敏感性网格（Tables 3-5, 7, 9, 14-15 / Fig. 3, 7, D.8）
│   ├── P1_1_EXTERNAL_BASELINES_20261126\      # [135 次] 五大 2024-2025 外部强基线同划分无泄漏复现与 OCN 泄漏审计（Tables 3-5, 14 / Appendix E）
│   └── P1_2TO6_SUPPLEMENT_20261126\           # [931 次] 机制强化补充实验（Pure-MLP、纯 BCE 阶梯、7 子项消融、跨 GCN/SAGE/GAT 骨干、密度相变 Fig. 4、10/5-Seed 显著性、9 图参数分布与真实 Case Study Fig. 5）
├── paper_CN\                                  # 中文冻结终稿包（main_CN_FINAL_20261127.{tex,pdf} + 中文矢量图 + 审计报告）
└── paper_EN_Elsevier\                         # 英文爱思唯尔 elsarticle 投稿包（42 页 main.pdf & main_EN_SUBMISSION_SINGLEFILE.pdf + 全 8 张纯英文矢量图）
```
