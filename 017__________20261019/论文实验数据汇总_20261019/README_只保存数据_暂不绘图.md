# 当前数据保存说明 — 2026-10-19

**遵照最新要求：仅保存数据，不生成图、不排版正式论文表格。用户还有其它实验未做，不据此宣布实验齐全。**

本包整合最新48项test及可比历史基线，并保存当前L1/L2组件和ELPH validation数据；不是把V1–V35全部历史重复复制。原始两份大归档及所有旧版本保持不变。

## 最新主模型20epoch test：10种子

|数据集|MRR均值±SD|CE|Hits@10|Hits@20|AUC|AP|
|---|---:|---:|---:|---:|---:|---:|
|cora|0.815921 ± 0.011087|0.308982|0.988615|0.999810|0.962332|0.688517|
|pubmed|0.944374 ± 0.001392|0.102945|0.999413|0.999977|0.992212|0.897289|
|citeseer|0.913367 ± 0.007431|0.167212|0.996044|1.000000|0.983566|0.872455|

## 主模型对照差值：全部来自已有test评分

|数据集|对照|MRR差|配对胜数|
|---|---|---:|---:|
|cora|OriginalFull20|+0.000768|4/10|
|cora|BUDDY20|-0.019870|1/10|
|cora|ELPH20|-0.002483|1/3|
|cora|ELPH100|+0.003036|3/3|
|pubmed|OriginalFull20|+0.003000|10/10|
|pubmed|BUDDY20|+0.035392|10/10|
|pubmed|ELPH20|+0.036866|3/3|
|pubmed|ELPH100|+0.034220|3/3|
|citeseer|OriginalFull20|+0.001327|5/10|
|citeseer|BUDDY20|+0.034543|10/10|
|citeseer|ELPH20|+0.036770|3/3|
|citeseer|ELPH100|+0.050391|3/3|

## 目录

- 01_test：417条已有test记录（369条历史＋48条本次新增），含受控20epoch/外部长预算/确定性基线，均值与种子标准差、48项新test子表、同种子配对六指标差值。
- 02_validation：L2门控对照、源消融、L1计数替代、ELPH5/20/100与早期正式数据的原始CSV。validation不混进test均值；FORMAL5_LP100_ALL_PER_SEED.csv保留早期两类split，使用时按split列区分。
- 03_protocol：模型参数、固定checkpoint清单、48项授权及来源冻结；没有.env或凭据。
- 04_raw_final_test：本次48项完整原始评分scores.npz与result.json。其它历史评分和权重继续存原归档，SOURCE_INDEX提供入口。
- scripts：仅数据合并脚本，没有绘图或新训练。

## 使用边界

MAIN/Proposed20是新语义条件L2完整模型；OriginalFull20/LegacyDSR20等是旧版本，不要混作相同方法。LegacyCount20不是新host的COUNT_NEW_FUSION；后者只有本轮validation证据。
test复用原候选：Cora527/PubMed4432/CiteSeer455查询，每查询20负例。它不是新盲测。48项授权已经执行完毕，不授权后续新checkpoint或重新选择模型。
ELPH n3，其它神经baseline多为n10；配对比较使用共有种子，不用主模型10均值减ELPH3均值冒充配对。确定性CN/AA/RA n1没有seedSD（CSV为NaN），不是SD=0。
ELPH/BUDDY20与100都保留，LPFormer100属于预算/PPR/masking不同的参考。同epoch不等于同计算量，作者模型共享协议适配不等于原论文公开划分复现。
MRR等0–1指标越高越好，CE越低越好。LPFormer采用clipped-probability CE，其它神经模型为raw-logit BCE；经典启发式CE非概率校准，不能由CE列宣称同等校准优势。
当前模型在PubMed/CiteSeer对ELPH与BUDDY有可保留收益，Cora存在不利外部结果；全部保存，不要求全指标获胜，不删负结果。参数量不代表FLOPs或孤立推理延迟。

后续补实验时，新增独立子文件夹并注明method/version/split/epoch/seed和数据来源；不改原始分数。等用户明确其它实验全部完成后，再统一绘图。
