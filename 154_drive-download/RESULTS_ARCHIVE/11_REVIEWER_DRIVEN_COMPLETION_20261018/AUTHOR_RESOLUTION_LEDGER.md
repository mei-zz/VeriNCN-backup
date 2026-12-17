# Author-side resolution after independent simulated review

本表由主Agent在三份报告冻结之后撰写，表示作者侧处理，不是审稿人重新背书。原报告和SHA256未修改。

|审稿意见|主Agent处理|证据和状态|
|---|---|---|
|R1-M1 信息边界及近邻区别|加入m(x,w)=2A_xw+(A²)_xw、S/T普通图表达、同秩退化、历史同标量不同descriptor例子及模块证据表|V4.5 AppendixE与主文贡献表；已完成。没有宣称新原生高阶观测或token独立性能增量|
|R1-M2 联合简化与语义归因|补COUNT_FIXED_CONTEXT30次验证轨迹，四格共120条结果；固定减法只保持具体配方效用主张|新主要A−D三项Holm；PubMed/CiteSeer正向，Cora未建立；未补自由q/b头，不主张减法优于全部联合读出|
|R1-m1、R3-m1 历史R编号不自解释|从冻结实现补R0–R8干预定义，R2/R5同实现，R6去重也改显式token count|V4.5 AppendixB；已完成，无重跑|
|R1-m2、R3-m2 validation范围不清|限定表中validation统计，另指既有test批次；注明LPFormer始终100epoch|V4.5§7.5；已完成|
|R1-m3、R3-M3 完整结构成本|新增四格12个固定seed0独立验证计时，每个1次预热、5次计时；读取共享缓存物理字节与已有构建时长|V4.5§8.1、AppendixF；R/GRAPH历史构建时间未记录，标NR；不虚构全流程预处理节省|
|R2-M1 候选和split复现|找回原验证生成器与seed72200/72201，逐元素复现三份数组；导出只含train/validation的固定fixture|VALIDATION_GENERATOR_REPLAY.json全部true，validation_fixtures提供数组；原split源为standard seed0、RandomLinkSplit0.05/0.10，冻结prepared arrays权威，不重划分|
|R2-M1 已知正边排除范围|识别validation只排除train及自身query正边，发现0/2/1个其他验证正边重叠；历史test排除all-known positives的规则另述|保留全部主候选和成绩；只从已有验证评分做敏感性诊断，不新开test；V4.5§5.1和S7披露|
|R2-m1 分批Holm条件性|明确每批族内校正不是整个探索历史统一FWER保证|V4.5§5.3；不事后重分族追显著|
|R2-m2 query二项p依赖问题|删除二项p，保留query计数、比例及描述性解释|V4.5§6.2；不使用query×seed伪扩大样本量|
|R2-m3 参数与容量控制|统一为declared parameter count，零context的失活权重与shuffle保留信息继续披露|V4.5§7.2/7.5；不再用名义参数数推断等有效容量|
|R3-M1 设计与独立增量层次|主文贡献边界表，I1组件、I2架构、I3直接增量证据最强|不把新联合损失推导成I1/I2分别必要|
|R3-M2 缺失四格之一|复用A/B/C90条，仅新增D30条|RESULTS.json与原始评分/轨迹；所有20epoch随机轨迹对齐，全部结果保留|

## 当前科学判断

完整模型相对联合简化，在PubMed和CiteSeer的validation MRR分别+0.002584/+0.007708（均9/10，Holm0.029297），Cora+0.002108（6/10，Holm0.582031）。联合简化缓存后验证推理约快10.4%–11.2%。这是明确的性能/成本折中，不能宣称等价或单个机制因果必要。

I1的表示内容已经说明，完整token的额外预测价值仍未确立。I2的整体融合组合具有更多实用对照证据，但候选路由特异性仍受全局/打乱对照约束。I3保留原同尺寸语义头比较所支持的增量。三者不应被写成三个同等充分确认的独立机制突破。

## 完稿仍需作者决策的信息

具体期刊及模板、作者/机构/贡献与利益声明、最终公开代码/数据链接，以及全部参考文献逐字段复核。未发现需要再追加同类训练才能支持当前有限主张的审稿共识。本轮之后不自动开启新候选、原生负采样扩展或更多test。
