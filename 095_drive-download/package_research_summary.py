"""Assemble a portable research summary from existing records; no fitting/scoring."""
import csv
import json
import os
from pathlib import Path
import re
import shutil
import time
from collections import Counter
import numpy as np

ROOT=Path(__file__).resolve().parent.parent
DEST=Path('E:/Z/论文与实验完整总结_20261017')
FORMAL=ROOT/'result/PAPER_THREE_INNOVATIONS_FINAL_20261017'
TASK=ROOT/'PAPER_THREE_INNOVATIONS_FINAL_20261017'
ARCHIVE=DEST/'06_原始研究资料和代码'
DATA=DEST/'04_正式实验全量数据'
PAPERS=DEST/'05_论文和图表'
INDEX=DEST/'07_索引与资料范围'
DS=('cora','pubmed','citeseer');DSNAME={'cora':'Cora','pubmed':'PubMed','citeseer':'CiteSeer'}
LABEL={'B0':'NCNC','B1':'NCNC＋R-HSPE','B2':'固定R/G/P融合','B3':'DSR','D_CONTEXT':'完整模型：DSR＋创新点3',
 'P_COS':'NCNC＋余弦','P_COUNT_COS':'COUNT＋余弦','R_COS':'R-HSPE＋余弦','R_CONTEXT':'R-HSPE＋创新点3',
 'D_COS':'DSR＋余弦','D_MEAN':'DSR＋邻域均值','D_CROSS':'DSR＋未校正交叉匹配',
 'D_SHUFFLE':'DSR＋打乱对比','D_SELF':'DSR＋自身匹配','D_NO_COS':'DSR＋对比（去掉直接余弦）',
 'N_CONTEXT':'NCNC＋创新点3','LPFORMER':'LPFormer（100 epoch）'}


def text(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);path.write_text(value,encoding='utf8')


def copy(src,dst):
    dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(str(src),str(dst))
    assert src.stat().st_size==dst.stat().st_size


def csvread(path):
    with Path(path).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))


def csvwrite(path,rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def mdtable(headers,rows):
    return '| '+' | '.join(headers)+' |\n| '+' | '.join('---' for _ in headers)+' |\n'+'\n'.join('| '+' | '.join(map(str,r))+' |' for r in rows)


def main():
    status=json.loads((TASK/'STATUS.json').read_text(encoding='utf8'))
    assert status['state']=='COMPLETE' and status['training']==630 and status['test']==510
    retrieval=json.loads((FORMAL/'SAVED_OUTPUTS_RETRIEVAL.json').read_text(encoding='utf8'))
    assert retrieval['score_npz']==1200
    DEST.mkdir(parents=True,exist_ok=True)
    text(DEST/'整理状态.json',json.dumps(dict(state='ASSEMBLING',source=str(ROOT),scope='summary_and_archive_only'),ensure_ascii=False,indent=2))
    summary=csvread(FORMAL/'11_TABLES/ALL_METRIC_SUMMARIES.csv')
    records=csvread(FORMAL/'11_TABLES/ALL_PER_SEED_METRICS.csv')
    contrasts=json.loads((FORMAL/'PAIRED_CONTRASTS.json').read_text(encoding='utf8'))
    assert len(records)==1140 and sum(r['split']=='test' for r in records)==510
    def metric(ds,arm,field='mrr_mean',split='test',host=None):
        return float(next(r[field] for r in summary if r['dataset']==ds and r['arm']==arm and r['split']==split and (host is None or r['host']==host)))
    # Preserve all available text reports, metric tables and scientific code.
    # Paper artifacts retain their complete project-relative structure as well.
    skip={'.git','node_modules','__pycache__','.venv','venv','site-packages','third_party','.pytest_cache','.mypy_cache','.ruff_cache'}
    report_ext={'.md','.csv','.json','.bib','.tex'}
    paper_ext=report_ext|{'.pdf','.docx','.drawio','.svg','.png','.py','.bbl'}
    manifest=[];csv_index=[];by_root=Counter()
    for base,dirs,files in os.walk(str(ROOT)):
        dirs[:]=[d for d in dirs if d not in skip]
        for name in files:
            source=Path(base)/name;rel=source.relative_to(ROOT);ext=source.suffix.lower()
            if name.lower() in ('.env','credentials.json','secrets.json') or name.startswith('.env.'):continue
            allowed=ext in report_ext or ext=='.py' or (rel.parts[0]=='PAPER_PREP' and ext in paper_ext)
            if not allowed:continue
            target=ARCHIVE/rel;copy(source,target);by_root[rel.parts[0]]+=1
            manifest.append(dict(来源项目相对路径=rel.as_posix(),归档相对路径=target.relative_to(DEST).as_posix(),字节数=source.stat().st_size,类型=ext))
            if ext=='.csv':
                try:
                    with source.open(encoding='utf-8-sig',newline='') as f:
                        reader=csv.reader(f);headers=next(reader,[]);count=sum(1 for _ in reader)
                    csv_index.append(dict(来源=rel.as_posix(),归档路径=target.relative_to(DEST).as_posix(),数据行数=count,
                                          列名=' | '.join(headers),统计说明='文件行数，不等同于新增独立实验数；不同协议不可直接混算'))
                except (UnicodeError,csv.Error) as error:
                    csv_index.append(dict(来源=rel.as_posix(),归档路径=target.relative_to(DEST).as_posix(),数据行数='未解析',列名='',统计说明=str(type(error).__name__)))
    # Current formal outputs include all saved scores, run JSONs and logs.
    score_count=0;log_count=0;formal_count=0
    for source in TASK.rglob('*'):
        if not source.is_file() or '__pycache__' in source.parts:continue
        rel=source.relative_to(TASK);name=source.name
        score=(source.suffix=='.npz' and (name in ('validation_scores.npz','scores.npz','router_context_diagnostics.npz') or name.startswith('validation_epoch')))
        wanted=score or source.suffix in ('.json','.log')
        if not wanted:continue
        target=DATA/'逐次运行与模型评分'/rel;copy(source,target);formal_count+=1
        if score and name!='router_context_diagnostics.npz':score_count+=1
        if source.suffix=='.log':log_count+=1
        if name=='router_context_diagnostics.npz':copy(source,ARCHIVE/source.relative_to(ROOT))
    assert score_count==1200 and log_count==1161
    shutil.copytree(str(FORMAL),str(DATA/'正式报告与全量CSV'),dirs_exist_ok=True) if sys_version_at_least38() else copy_tree(FORMAL,DATA/'正式报告与全量CSV')
    # Human-facing innovation documents and frozen handbook.
    I1=DEST/'01_创新点1_R-HSPE';I2=DEST/'02_创新点2_DSR';I3=DEST/'03_创新点3_邻域语义对比校正'
    for p in (ROOT/'result/innovation1').glob('*'):
        if p.is_file():copy(p,I1/'原冻结手册'/p.name)
    for source in (ROOT/'HYPERGRAPH_RESEARCH/PAPER_PREP/INNOVATION_1_R_HSPE').glob('*'):
        if source.is_file():copy(source,I1/'原冻结手册'/source.name)
    for folder,target in ((ROOT/'result/innovation_strengthening/DSR_ROUTING_FRESH_SPLIT_CONFIRMATION',I2/'已有路由验证'),
                          (ROOT/'result/innovation3/CONTEXT_CONTRAST_20261017',I3/'前期45次筛选结果')):
        for p in folder.iterdir():
            if p.is_file() and p.suffix in report_ext:copy(p,target/p.name)
    mainrows=[]
    for arm in ('B0','B1','B2','B3','D_CONTEXT','P_COS','P_COUNT_COS','R_CONTEXT','N_CONTEXT','LPFORMER'):
        mainrows.append([LABEL[arm]]+['{:.6f} ± {:.6f}'.format(metric(d,arm),metric(d,arm,'mrr_sd')) for d in DS])
    main_table=mdtable(['方法']+[DSNAME[d] for d in DS],mainrows)
    contrast_table=mdtable(['数据集','对照','ΔMRR','配对胜数','95%配对区间','Holm p'],
        [[DSNAME[r['dataset']],LABEL[r['control']],'{:+.6f}'.format(r['mean_delta_mrr']),str(r['wins'])+'/10',
          '[{:+.6f}, {:+.6f}]'.format(r['ci_low'],r['ci_high']),'{:.6f}'.format(r['holm_p'])]
         for r in contrasts if r['candidate']=='D_CONTEXT'])
    allmetrics=[];test_csv=[]
    for ds in DS:
        rows=[]
        for r in sorted([r for r in summary if r['dataset']==ds and r['split']=='test'],key=lambda r:r['arm']):
            rows.append([LABEL[r['arm']]]+['{:.6f}'.format(float(r[m+'_mean'])) for m in ('mrr','ce','hits10','hits20','auc','ap')])
            row={'数据集':DSNAME[ds],'方法代码':r['arm'],'方法':LABEL[r['arm']],'训练epoch':r['epochs'],'种子数':10}
            for m in ('mrr','ce','hits10','hits20','auc','ap'):
                row[m+'_均值']=r[m+'_mean'];row[m+'_样本标准差']=r[m+'_sd'];row[m+'_中位数']=r[m+'_median']
            test_csv.append(row)
        allmetrics.append('## '+DSNAME[ds]+'\n\n'+mdtable(['方法','MRR','CE','Hits@10','Hits@20','AUC','AP'],rows))
    csvwrite(DATA/'正式test全部51个方法数据集组合_6指标均值标准差.csv',test_csv)
    copy(FORMAL/'11_TABLES/ALL_PER_SEED_METRICS.csv',DATA/'全部1140条逐种子指标.csv')
    copy(FORMAL/'11_TABLES/PRIMARY_PAIRED_CONTRASTS.csv',DATA/'18项预声明配对对照统计.csv')
    text(DATA/'全部正式test指标.md','# 正式test：全部17种配置×3数据集\n\n每项均使用10个配对优化种子。MRR/Hits/AUC/AP越高越好，CE越低越好。以下是均值；完整标准差、中位数和逐种子值见同目录CSV。\n\n'+'\n\n'.join(allmetrics))
    text(I1/'创新点1_完整总结.md',r'''# 创新点1：R-HSPE 候选超边对编码

## 具体做法

由训练图的闭邻域构建 raw-star 超图。针对候选(u,v)删除目标边，在共享支撑节点w上枚举满足端点角色的入射超边对(e,f)，保留多重性。使用训练星大小的经验CDF，把有效超边大小变成秩；形成对称描述[r_e+r_f, |r_e-r_f|, r_e*r_f,0,0,0]。共享6→8编码器后作mean/max池化，拼接log(1+token数量)与log(1+support数量)，经18→1零初始化残差头加到主干logit。

声明参数75；其中部分零填充输入对应参数不活跃。该超图由原训练图确定，属于表示方式和归纳偏置，不是额外采集的原生高阶观测。交换端点时描述保持对称。

## 在当前论文中的地位

作为第一项具体方法设计保留，结构定义冻结。正式五epoch结果：NCNC→NCNC+R-HSPE，Cora0.671256→0.689313，PubMed0.829356→0.859280，CiteSeer0.844403→0.825316。前两项提高，CiteSeer下降必须保留。

## 机制证据与边界

既有组件消融中去掉显式计数的损失最一致；完整rank token相对更强图/计数控制的不可替代性尚未建立。V34A及后续对照不支持“获得原图无法恢复的新超图信息”或“所有收益只能来自完整rank编码”。这不删除已有性能贡献，也不把数据修复或缓存工作算作创新。

原冻结手册、时间线、所有指标表和论文措辞边界位于本目录“原冻结手册”。最新整套方法的数据以04目录的正式实验为准。
''')
    text(I2/'创新点2_完整总结.md',r'''# 创新点2：DSR 候选自适应结构融合

## 具体做法

在同一NCNC主干上保留三个残差专家：R-HSPE、GRAPH投影共同邻居描述、PBD路径分支分散度。六维对称上下文为log(1+token数)、log(1+support数)、log(1+P3)、log(1+P4)、log(1+d_u+d_v)、log(1+|d_u-d_v|)。6→8→3网络加softmax输出三个权重，作残差加权和。主干分数不被路由，而是继续直接加到输出。

三个专家各声明75参数，共225；路由器83；DSR共增加308参数。DSR已包含R-HSPE，不应再额外加一次75参数。定义冻结，训练中权重仍正常联合优化。“冻结”不是把全部模型权重设为不训练。

## 当前正式结果

固定融合→DSR：Cora0.689022→0.689095，PubMed0.864744→0.869229，CiteSeer0.828867→0.832935。DSR单独在CiteSeer仍低于NCNC。DSR+创新点3达到0.735255/0.901430/0.885437。

## 机制和文献边界

Link-MoE等已有候选级专家混合工作，因此不能写成“首次提出候选自适应路由”。可写为面向这三个小型结构残差的具体融合架构。旧的大规模路由验证有PubMed正向收益，也有打乱上下文/重复专家控制未完全成立及CiteSeer负迁移，原报告保留在本目录。当前完整模型相对R-HSPE+创新点3的收益是“融合包”增量，未单独隔离“固定融合+创新点3”与路由的差异。

用户已取消今后新增独立划分的要求；本目录旧报告中的旧建议属于历史记录，不再作为下一步默认门槛。
''')
    text(I3/'创新点3_完整总结.md',r'''# 创新点3：邻域语义对比校正（Context Contrast Residual）

## 解决的问题和公式

仅使用端点余弦无法直接描述端点与双方局部语义背景的相对关系。先L2归一化原始节点属性，分别对候选目标边删除后的邻居属性求和再L2归一化，得到m_u和m_v；空或零邻域取0。定义：

- c = x_u·x_v：直接余弦；
- q = (x_u·m_v + x_v·m_u)/2：交叉邻域匹配；
- b = (x_u·m_u + x_v·m_v)/2：自身邻域匹配；
- r = q-b：相对语义对比。

恒等式r=-0.5*(x_u-x_v)·(m_u-m_v)，且交换端点保持不变。将[c,r]按该种子实际训练候选发生频次标准化，送入2→8 ReLU→1零输出初始化残差头。新增33参数。定义与前期筛选完全一致，不在看test后改公式。

## 与前两个创新点结合

完整logit = NCNC logit + DSR的R/G/P加权残差 + 本语义对比残差。

因此完整模型相对NCNC声明新增308+33=341参数，不是75+308+33。I1包含在DSR的R分支中。

## 已完成的实验

前期：3数据集×3种子×5方法×20epoch，共45次发现集筛选。相对余弦在9/9配对上MRR提高；Cora/PubMed超过简单邻域对照，CiteSeer当时未超过MEAN/CROSS，部分CE变差。

正式：既有论文划分、10种子、固定5epoch；纳入完整模型、余弦、邻域均值、未校正交叉匹配、自身匹配、条件打乱、无直接余弦，以及去掉R/DSR的模型。正式完整test MRR为Cora0.735255、PubMed0.901430、CiteSeer0.885437；相对DSR增量+0.046160/+0.032202/+0.052503，均10/10胜出。相对DSR+余弦增量+0.010823/+0.010959/+0.018167，胜数9/10、10/10、10/10。其余完整对照见04目录。

## 保留结论

按用户明确的实用标准，纳入第三项方法贡献。局部归一化、邻域聚合和双线性比较有已有工作，具体组合/残差实现尚不能被表述为“无任何撞车风险”或理论首创；可以围绕具体实现差异和本协议下的增益展开论述。

## 必须保留的不利结果

NCNC+创新点3在CiteSeer达到0.889499，高于完整模型0.885437；去掉直接余弦在PubMed略高0.901734；100epoch LPFormer在Cora/PubMed高于5epoch完整模型。不能写所有组合和所有指标都最优。前期20epoch发现集与本次5epoch正式test是不同协议，绝对分数不可直接比较。
''')
    text(DEST/'00_从这里开始.md',f'''# 论文与实验完整总结

日期：2026-10-17（Asia/Shanghai）。原工程：`{ROOT}`。

## 你现在的研究状态

已按你的决定保留三项方法贡献：**R-HSPE候选超边对编码、DSR多源结构融合、邻域语义对比校正**。正式实验全部完成：630次训练、510次固定checkpoint的test评分，共1,140条逐种子六指标记录。服务器实验已经结束。本轮仅总结归档，论文写作和排版由你之后再推进。

## 最重要的正式结果

{main_table}

完整模型相对DSR的MRR增量：Cora **+0.046160**、PubMed **+0.032202**、CiteSeer **+0.052503**，均为**10/10配对胜出**。正式18项预声明配对比较均报告了Holm校正结果；详细区间、p值和逐种子数据全部保留。

## 文件夹怎么用

- `01_创新点1_R-HSPE/`：当前完整说明＋原冻结手册、指标和边界。
- `02_创新点2_DSR/`：融合方法说明＋已有路由验证报告。
- `03_创新点3_邻域语义对比校正/`：公式、实现、45次筛选和正式结论。
- `04_正式实验全量数据/`：全部正式CSV、完整报告、每次运行JSON、已保存模型评分NPZ、运行日志和效率记录。
- `05_论文和图表/`：V4三模块工作稿、7张图、7张主表及补充表；V3.1旧版完整PDF供参考。**V4首轮PDF存在未完成的引用/表格排版检查，不能作为定稿。**
- `06_原始研究资料和代码/`：按原项目相对路径保存历轮报告、全部可用文本指标、论文历史版本和科学代码；旧失败/阴性结果不删改。
- `07_索引与资料范围/`：来源映射、历史CSV行数/列名、研究目录索引和打包范围说明。

建议先读本文件，再读 `论文现状与后续写作说明.md` 和 `正式实验完整结果总结.md`。具体实验数据优先查看04目录的“全部1140条逐种子指标.csv”和“正式test全部51个方法数据集组合_6指标均值标准差.csv”。

## 阅读时避免混淆

本次主结果是**既有正式划分、5epoch、10种子、test**；旧筛选很多是20epoch、发现集或其他旧协议，不能直接混成一个排行榜。NCN迁移只在validation评分。LPFormer是100epoch参考，预算和PPR语义与5epoch主干不同。

旧文档里的RUNNING文件是阶段快照，旧的“建议另建独立划分”已被你取消。当前以本汇总和本次最终结果为准。不利结果也保留：CiteSeer的“NCNC+创新点3”优于完整模型；LPFormer在Cora/PubMed更高；前两个模块的独立必要性不能仅由新完整模型反推。
''')
    text(DEST/'正式实验完整结果总结.md',f'''# 正式实验完整结果总结

## 规模和协议

630次训练=480次NCNC主实验/消融＋120次NCN迁移＋30次LPFormer参考。510次test=全部480个NCNC配置checkpoint＋30个LPFormer checkpoint。另有630条validation指标，合计1,140条逐种子记录。种子0–9全部保留。沿用原论文划分，没有新划分。主干固定5epoch最终checkpoint，外部LPFormer固定100epoch。

原始评分输出另已取回：**1,200个评分NPZ、1,161个运行日志**，加上6个路由诊断NPZ。保存评分的复制不涉及重新前向计算test。test一次统一评分授权仅适用于已冻结的本轮任务，不意味着无限制重测。

## 主结果（test MRR，均值±样本标准差）

{main_table}

## 完整模型相对匹配对照

{contrast_table}

剩余3项R-HSPE+context相对R-HSPE+cosine比较，与全部18项的每种子值，都在04目录。参数量/初始化/负采样前缀和checkpoint审计已完成。种子不代表独立图样本；本次是既有test的冻结再评估，不是全新盲测。

## 结果如何解释

1. 第三模块在本次协议下提供明确增量：完整模型对DSR、DSR+COS、邻域均值、未校正交叉匹配、打乱特征的正式平均MRR均更高。
2. 前两个模块保持为具体方法设计。旧的完整token必要性、候选级路由必要性、跨数据集一致性问题仍应如实表述。
3. 完整模型对NCNC的MRR增量为+0.063999/+0.072074/+0.041032，三个数据集每个都是10/10胜出。
4. 完整模型并非全部配置中处处最高：CiteSeer N_CONTEXT=0.889499；PubMed D_NO_COS=0.901734；LPFormer在Cora/PubMed更高。所有17种配置均保留在“全部正式test指标.md”。
5. 与上轮发现集相比，本轮完整模型对DSR的CE也下降，但不能因此声称对所有方法/所有概率指标都更好。

## 计算与效率

整套控制器耗时约82.2分钟。完整模型参数：Cora830553、PubMed591705、CiteSeer1477977；相对DSR增加33。独立validation推理中，相对DSR额外时延约3.2%、2.3%、5.1%。训练时间是在并发任务中记录，不能称为隔离训练延迟。完整CPU/GPU、耗时和预处理数据见04目录原CSV及09_EFFICIENCY。
''')
    text(DEST/'论文现状与后续写作说明.md',r'''# 论文现状与后续写作说明

## 三项贡献的推荐组织

论文目标仍是二区/三区期刊的结构与语义联合链路预测研究。具体期刊尚未确定，不能仅凭分区目标推断投稿准备完毕。

1. R-HSPE：候选入射超边对的结构编码设计。
2. DSR：三个小型结构残差的候选级融合架构。
3. 邻域语义对比校正：交叉匹配相对自身背景的33参数残差。

推荐故事顺序：问题和强主干→结构表示→多源融合→相对语义校正→正式共同协议结果→消融和效率→适用边界。三项是具体方法设计，避免拆分同一个模块凑数，避免把已有通用GNN/混合专家/余弦原理说成首创。

## 现有论文版本

- V1：早期R-HSPE单模块版本，保留作历史参考。
- V2：R-HSPE＋DSR版本。
- V3 / V3.1：已有两模块完整稿和此前修订。其引用、历史结果和部分图可复用，但缺少当前第三模块主线。
- V4：本轮已生成三模块英文工作稿、LaTeX源、补充表和7张图。**排版工作被你的归档请求中止；PDF仅是首轮编译，存在引用尚未完成及部分表格宽度问题。** 文本中的数值应继续以本包正式CSV为准。05目录的V4 PDF放在“未校验预览”中，不能当成可投稿成品。

## 已有写作材料

英文工作稿已覆盖摘要、引言、相关工作、方法定义、算法流程、实验设置、主结果、配对比较、消融、NCN迁移、路由分析、效率、讨论、结论和补充指标。图1为原冻结R-HSPE示意，图2为三模块架构（含draw.io），图3主MRR、图4配对增益、图5语义头消融、图6路由描述、图7性能/时延。图和表的原始数据及脚本均已归档。

## 后续需要你决定/完成的事项

先决定论文最终题目、期刊、作者信息、篇幅及模板；再修订V4文字并完成引用/表格/图浮动排版。补足期刊要求的数据/代码声明和参考文献源数据集引用。重点检查“完整模型最好”的措辞，因为CiteSeer存在更强的N_CONTEXT配置，且外部LPFormer在两数据集更高。

当前没有安排新训练或新划分，也不要求再做独立划分。若你只继续写论文，可以直接使用已保存指标和评分输出。不要把当前test结果用于默默换公式、换epoch或筛种子后重测；当前的指标和模型设置已固定。

## 需要保留的科学事实

R-HSPE是由原训练图派生的表示；DSR与Link-MoE等通用思路相关；新对比特征是已知邻域/双线性组件的具体组合，不能保证零文献重叠。创新写法可强调具体设计、可解释动机、适配强主干和本协议下的实测改进，不必反复自我否定，也不能删除决定性的反例。

本次只整理归档，没有继续扩写论文、编译定稿或重跑实验。
''')
    # Convenience copy of newest writing assets; deliberately label the unreviewed PDF.
    v4=ROOT/'PAPER_PREP/SUBMISSION_DRAFT_V4'
    for source in v4.rglob('*'):
        if not source.is_file() or source.suffix not in paper_ext:continue
        rel=source.relative_to(v4)
        if rel.as_posix()=='main.pdf':target=PAPERS/'V4_三创新点工作稿/未校验预览/main.pdf'
        else:target=PAPERS/'V4_三创新点工作稿'/rel
        copy(source,target)
    mature=ROOT/'PAPER_PREP/SUBMISSION_DRAFT_V3_1/MANUSCRIPT_V3_1.pdf'
    if mature.exists():copy(mature,PAPERS/'V3.1_旧两模块完整稿.pdf')
    text(PAPERS/'README.md','''# 论文和图表导航\n\nV4为三模块工作稿，尚未完成最终引用/表格排版；优先读manuscript.md和正式数据。未校验预览/main.pdf是首轮PDF，不是定稿。V3.1 PDF是旧两模块稿，不能替代新指标。\n\n全部V1/V2/V3/V3.1/V4源文件在../06_原始研究资料和代码/PAPER_PREP/。复绘的主要脚本在该原样归档中的PAPER_THREE_INNOVATIONS_FINAL_20261017/build_figures_v4.py，数据为result/PAPER_THREE_INNOVATIONS_FINAL_20261017/11_TABLES/及已复制的路由诊断。\n''')
    # Source-level historical project index: keep old statuses as historical snapshots.
    projects=[]
    roots=[ROOT/'result/innovation2',ROOT/'result/innovation3',ROOT/'result/innovation_strengthening',ROOT/'HYPERGRAPH_RESEARCH']
    candidates=[]
    for parent in roots:
        if parent.exists():candidates += [p for p in parent.iterdir() if p.is_dir()]
    candidates += [p for p in ROOT.iterdir() if p.is_dir() and p.name.startswith(('AUTONOMOUS_','PAPER_','COS_','POSITIVE_'))]
    for project in candidates:
        preferred=[]
        for name in ('RESEARCH_CLOSEOUT.md','FINAL_RESEARCH_CLOSEOUT.md','FINAL_RESEARCH_REPORT.md','FINAL_REPORT.md','C2C_HANDOFF.md','PROTOCOL.md'):
            preferred += [p for p in project.glob(name) if p.is_file()]
        if not preferred:preferred=[p for p in project.glob('*.md')][:3]
        if not preferred:continue
        ref=preferred[0];lines=ref.read_text(encoding='utf-8-sig',errors='replace').splitlines()
        excerpt=' | '.join(s.strip() for s in lines[:35] if s.strip())[:1200]
        projects.append(dict(研究项目=project.name,原项目路径=project.relative_to(ROOT).as_posix(),
                            优先报告=(ARCHIVE/ref.relative_to(ROOT)).relative_to(DEST).as_posix(),原报告开头摘要=excerpt,
                            注意='历史原文；旧门槛/阶段状态不自动等于当前结论'))
    csvwrite(INDEX/'原始资料来源映射.csv',manifest);csvwrite(INDEX/'全部历史CSV数据索引.csv',csv_index);csvwrite(INDEX/'历轮研究项目报告索引.csv',projects)
    text(INDEX/'资料范围与完整性说明.md',f'''# 资料范围与完整性

本包基于当前本地DCDLP-main可用资料，补取本轮已保存服务器评分与运行日志。归档了{len(manifest)}个文本报告/表格/科学代码/论文材料文件；按原项目相对路径保存在06目录。不同历史目录可能重复引用同一试验，不把文件数或CSV总行数当成独立训练次数。

CSV索引记录每个来源CSV的真实数据行数和列名。不同划分、epoch、采样负例、主干及validation/test角色不强行合并成一个跨版本排行榜。对缺失的历史原始输出不生成虚构数值；当前所有已存在文本记录均可在来源映射中查找。

本轮正式实验1140条逐种子指标、全部51组test均值/标准差/中位数、18项预声明比较、效率记录及源JSON均保存。另有1200个已保存评分NPZ、6个路由诊断NPZ和1161个日志。这些是模型输出；不包含训练数据集、原始test候选数据集、模型权重或.env认证文件。服务器数据和既有结果没有删除。

评分说明：NCNC/NCN保存logit，LPFormer保存概率；positive为每查询正样本分数，negative为对应20个负例分数。LPFormer的epoch5/20为辅助checkpoint输出，epoch100才是正式参考结果，不可据此挑最好epoch冒充最终结果。

已记录当前正式评分/报告下载包的校验信息；这里复制文件按文件大小核对，不再重评模型。V4的未完成PDF已单独标注，旧快照RUNNING/旧独立划分建议均原样归档为历史记录。

本地原工程：{ROOT}。资料文件夹：{DEST}。认证配置没有被打包。正式实验与评分已结束，之后的写作由用户决定。
''')
    timeline='''# 历轮研究路线与当前地位

| 研究阶段 | 当前应如何使用 |
|---|---|
| LCHR、V2–V5超图结构/构造/互补性 | 保留历史结果与失败对照，不作为现有三个方法的额外独立创新 |
| V6–V10.1负采样、QTHS、CPTS | 作为既有优化/采样探索记录，不把普通困难负例方法重新命名为第三创新 |
| V12–V16自主搜索、ECR、HMC、NHMC | 原始记录完整留档；J与旧NHMC通道有等价关系，原生输入审计不是新预测算法 |
| V17–V17.5 R-HSPE冻结/协议核对 | 第一方法的来源、定义和早期性能证据；以冻结手册和当前统一正式结果表述 |
| V18–V29 CHRI/FCI/RCP/ERDR/MERI/GSIR/CRM/HDP等 | 多轮机制探索，保留阴性/未决结果；不追溯重写历史状态 |
| V30A/B/C与V31 | 路径、分支分散/碰撞、K2,2结构可行性和对照资料 |
| V32 DSR与论文初稿 | 第二方法架构来源；其单独机制和跨数据集收益仍有边界 |
| V34A必要性审计、V35A SCLR | 前者不支持全token独立必要性；后者探索性收益不足以成立第三方法 |
| DSR大规模旧划分验证 | 已完成旧研究记录；用户现已取消今后默认新增独立划分要求 |
| FAST45、条件R、Actor、原生Enron审计 | 常规COS/COUNT有效性与边界、外部候选负例人口差异；不把J或普通时间活动算成新独立机制 |
| 邻域语义对比45次筛选 | 当前第三方法的正向发现依据，20epoch发现集，不能与5epoch正式test混算 |
| 当前630训练＋510test | 三模块论文的最新主指标来源；本包04目录，全部种子和不利对照保留 |

各阶段确切数值以07目录“历轮研究项目报告索引”和“全部历史CSV数据索引”指向的原报告/原表为准；这张表是路线导航，不人为补齐不存在的数值。更早阶段的完整源报告存放在06目录的HYPERGRAPH_RESEARCH和AUTONOMOUS_*树中。
'''
    text(DEST/'历轮实验路线总结.md',timeline)
    text(DATA/'README_数据字典.md','''# 正式数据怎么读\n\n全部1140条逐种子指标.csv：dataset/seed/host/arm/epochs/split标识实验，mrr/hits10/hits20/auc/ap越高越好，ce越低越好。test共510行，validation共630行；每个固定数据集/方法10种子。\n\n正式test全部51个方法数据集组合_6指标均值标准差.csv给17配置×3数据集的均值、样本标准差、中位数。18项预声明比较另有完整paired-bootstrap区间与Holm p。\n\n逐次运行与模型评分中包含600个host validation_scores.npz、90个LPFormer辅助/最终validation NPZ、510个test scores.npz。额外6个router_context_diagnostics.npz为validation描述数据。无模型参数权重和原始数据集。\n''')
    # Package-level inventory after summaries and convenience copies exist.
    items=[p for p in DEST.rglob('*') if p.is_file() and p.name!='整理状态.json']
    total=sum(p.stat().st_size for p in items)
    result=dict(state='COMPLETE',folder=str(DEST),created_date='2026-10-17 Asia/Shanghai',
                files_before_final_manifest=len(items),total_bytes_before_manifest=total,
                archived_source_files=len(manifest),historical_csv_files=len(csv_index),indexed_research_projects=len(projects),
                formal_metric_rows=1140,formal_training_runs=630,formal_test_scores=510,
                saved_score_npz=1200,router_diagnostic_npz=6,formal_logs=1161,
                manuscript_status='V4_WORKING_DRAFT_LAYOUT_NOT_FINAL',new_training=False,new_model_evaluation=False,
                paper_writing_paused_by_user=True,by_project_root=dict(by_root))
    text(DEST/'整理状态.json',json.dumps(result,ensure_ascii=False,indent=2))
    csvwrite(INDEX/'文件夹全部文件清单.csv',[dict(文件=p.relative_to(DEST).as_posix(),字节数=p.stat().st_size) for p in items])
    print(json.dumps({k:v for k,v in result.items() if k!='by_project_root'},ensure_ascii=True))


def sys_version_at_least38():
    import sys
    return sys.version_info >= (3,8)


def copy_tree(source,dest):
    for p in source.rglob('*'):
        if p.is_file():copy(p,dest/p.relative_to(source))


if __name__=='__main__':main()
