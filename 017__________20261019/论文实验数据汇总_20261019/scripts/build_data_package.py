"""Data-only consolidation. No plots, figures, LaTeX or new experiment execution."""
from pathlib import Path
import csv
import hashlib
import json
import shutil
import numpy as np

OUT=Path(__file__).resolve().parents[1]
BASE=Path('E:/Z/后续实验结果_20261018')
ORIGINAL=Path('E:/Z/论文与实验完整总结_20261017')
PROJECT=Path('E:/我的资料库/Documents/Downloads/DCDLP-main')
METRICS=['mrr','ce','hits10','hits20','auc','ap']
DATASETS=['cora','pubmed','citeseer']


def readcsv(path):
    with path.open(encoding='utf-8-sig',newline='') as handle:return list(csv.DictReader(handle))


def writecsv(path,rows,names=None):
    path.parent.mkdir(parents=True,exist_ok=True)
    if names is None:names=list(rows[0])
    with path.open('w',encoding='utf-8-sig',newline='') as handle:
        w=csv.DictWriter(handle,fieldnames=names,extrasaction='ignore');w.writeheader();w.writerows(rows)


def number(x):
    return float(x) if x not in ('',None) else float('nan')


def summarize(rows,group):
    groups={}
    for row in rows:groups.setdefault(tuple(row[k] for k in group),[]).append(row)
    output=[]
    for key,records in sorted(groups.items()):
        result=dict(zip(group,key));result['n']=len(records)
        for metric in METRICS:
            values=np.asarray([r[metric] for r in records],dtype=float);values=values[np.isfinite(values)]
            result[metric+'_mean']=float(np.mean(values)) if len(values) else float('nan')
            result[metric+'_sd']=float(np.std(values,ddof=1)) if len(values)>1 else float('nan')
            result[metric+'_n']=len(values)
        output.append(result)
    return output


sources=[];master=[]
def ingest(path,label,method,epoch=None,filter_row=lambda r:True):
    sources.append(dict(label=label,path=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    for line,row in enumerate(readcsv(path),2):
        if not filter_row(row):continue
        record=dict(dataset=row['dataset'].lower(),method=method(row),seed=int(float(row.get('seed',0))),
            epoch=epoch if epoch is not None else int(float(row.get('epoch',row.get('epochs',0)))),split='test',
            provenance_group=label,source_csv=str(path),source_csv_line=line,
            source_result=row.get('source',''),checkpoint_sha256=row.get('checkpoint_sha256',''))
        record.update({m:number(row.get(m)) for m in METRICS});master.append(record)


legacy_names={'B0':'NCNC20','B3':'LegacyDSR20','D_CONTEXT':'OriginalFull20','D_COS':'LegacyCosine20',
    'N_CONTEXT':'SemanticOnly20','FIXED_CONTEXT':'LegacyFixed20','COUNT_CONTEXT':'LegacyCount20',
    'ROUTER_SHUFFLE_CONTEXT':'LegacyShuffle20','GLOBAL_CAP_CONTEXT':'LegacyGlobal20'}
ingest(BASE/'03_TEST20_20epoch_test/reports/ALL_PER_SEED_TEST_METRICS.csv','historical_test20',lambda r:legacy_names[r['arm']],20)
ingest(BASE/'22_FROZEN_FINAL_TEST_20261019/reports/ALL_PER_SEED_TEST.csv','new_authorized48',lambda r:'Proposed20' if r['method']=='MAIN' else 'ELPH'+r['epoch'])
ingest(BASE/'09_BUDDY_BASELINE_20261018/reports/ALL_PER_SEED_TEST.csv','buddy_existing_test',lambda r:'BUDDY'+r['epoch'])
formal=ORIGINAL/'09_论文机制修订V4_1/tables/source_ALL_PER_SEED_METRICS.csv'
ingest(formal,'formal5_and_lp100',lambda r:'LPFormer100',100,lambda r:r['host']=='LPFORMER' and r['split']=='test')
ingest(BASE/'04_CLASSICAL_TEST_CN_AA_RA/reports/CLASSICAL_TEST_METRICS.csv','deterministic_heuristics',lambda r:r['method'],0)
keys=[(r['dataset'],r['method'],r['seed'],r['epoch']) for r in master]
assert len(keys)==len(set(keys))==417
writecsv(OUT/'01_test/ALL_COMPARABLE_TEST_PER_SEED.csv',master)
summary=summarize(master,['dataset','method','epoch'])
writecsv(OUT/'01_test/ALL_COMPARABLE_TEST_MEAN_SD.csv',summary)
external=['NCNC20','LPFormer100','BUDDY20','BUDDY100','ELPH20','ELPH100','Proposed20','CN','AA','RA']
writecsv(OUT/'01_test/EXTERNAL_TEST_MEAN_SD.csv',[r for r in summary if r['method'] in external])
writecsv(OUT/'01_test/INTERNAL_TEST_MEAN_SD.csv',[r for r in summary if r['method'] not in ['LPFormer100','BUDDY20','BUDDY100','ELPH20','ELPH100','CN','AA','RA']])
writecsv(OUT/'01_test/MAIN48_PER_SEED.csv',[r for r in master if r['provenance_group']=='new_authorized48'])

paired=[]
for ds in DATASETS:
    main={r['seed']:r for r in master if r['dataset']==ds and r['method']=='Proposed20'}
    for name in ['NCNC20','LegacyDSR20','OriginalFull20','BUDDY20','BUDDY100','LPFormer100','ELPH20','ELPH100']:
        ref={r['seed']:r for r in master if r['dataset']==ds and r['method']==name};seeds=sorted(set(main)&set(ref))
        for metric in METRICS:
            d=np.asarray([main[s][metric]-ref[s][metric] for s in seeds]);d=d[np.isfinite(d)]
            oriented=-d if metric=='ce' else d
            paired.append(dict(dataset=ds,control=name,metric=metric,n=len(d),mean_raw_delta=float(d.mean()),
                sd_raw_delta=float(d.std(ddof=1)),mean_improvement=float(oriented.mean()),wins=int((oriented>0).sum()),
                ties=int((oriented==0).sum()),losses=int((oriented<0).sum()),seeds=json.dumps(seeds),raw_deltas=json.dumps(d.tolist()),
                note='raw delta=Proposed-control; lower CE favorable; ELPH common seeds0-2 only'))
writecsv(OUT/'01_test/PAIRED_MAIN_MINUS_CONTROLS_ALL_SIX_METRICS.csv',paired)

exports=[
    ('FORMAL5_LP100_ALL_PER_SEED.csv',formal),
    ('L2_ROUTING_ALL_PER_SEED_VALIDATION.csv',BASE/'18_L2_JOINT_CONFIRM_20261019/reports/ALL_PER_SEED.csv'),
    ('L2_SOURCE_ABLATIONS_ALL_PER_SEED_VALIDATION.csv',BASE/'19_L2_COMPONENT_ABLATION_20261019/reports/ALL_PER_SEED.csv'),
    ('L1_COUNT_ALL_PER_SEED_VALIDATION.csv',BASE/'20_L1_IN_NEW_FUSION_20261019/reports/ALL_PER_SEED.csv'),
    ('L1_COUNT_MEAN_SD.csv',BASE/'20_L1_IN_NEW_FUSION_20261019/reports/SIX_METRIC_MEAN_SD.csv'),
    ('ELPH_ALL_PER_SEED_VALIDATION.csv',BASE/'21_ELPH_EXTERNAL_20261019/reports/ALL_PER_SEED_VALIDATION.csv'),
    ('ELPH_MATCHED_MAIN_VALIDATION_MEAN_SD.csv',BASE/'21_ELPH_EXTERNAL_20261019/reports/MAIN_ELPH_MATCHED_SEEDS_SIX_METRICS.csv')]
for name,p in exports:
    target=OUT/'02_validation'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(str(p),str(target))
    sources.append(dict(label=name,path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest()))

parameter_rows=[]
for ds in DATASETS:
    new=json.loads((BASE/'17_L2_JOINT_OPTIMIZATION_20261019/results'/ds/'seed_0/CONTRAST_JOINT/result.json').read_text())
    buddy=json.loads((BASE/'09_BUDDY_BASELINE_20261018/raw_and_code/training'/ds/'seed_0/result.json').read_text())
    elph=json.loads((BASE/'21_ELPH_EXTERNAL_20261019/results'/ds/'seed_0/ELPH/result.json').read_text())
    for method,count in [('Proposed20',new['parameter_audit']['total_parameters']),('NCNC20',new['parameter_audit']['base_parameters']),
                         ('BUDDY20',buddy['parameters']),('ELPH20',elph['parameter_count'])]:
        parameter_rows.append(dict(dataset=ds,method=method,declared_trainable_parameters=count,
            note='parameter count is not FLOPs/latency; no equal effective capacity claim'))
writecsv(OUT/'03_protocol/MODEL_PARAMETER_COUNTS.csv',parameter_rows)

final=BASE/'22_FROZEN_FINAL_TEST_20261019'
rawdest=OUT/'04_raw_final_test'
for p in (final/'results').glob('*/*/*'):
    if p.is_file() and p.name in ('result.json','scores.npz'):
        dst=rawdest/p.relative_to(final/'results');dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(str(p),str(dst))
assert len(list(rawdest.rglob('result.json')))==48 and len(list(rawdest.rglob('scores.npz')))==48
for name in ['CHECKPOINT_MANIFEST.json','CHECKPOINT_LIST.csv','AUTHORIZATION.json','USER_APPROVAL_20261019.md','SOURCE_FREEZE.json','HASH_CONVENTION_REPAIR.md']:
    p=final/name
    if p.exists():
        target=OUT/'03_protocol'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(str(p),str(target))

sources.append(dict(label='new_raw_final_test',path=str(final/'results'),note='48result/score pairs copied; older score archives unchanged and referenced'))
(OUT/'SOURCE_INDEX.json').write_text(json.dumps(sources,ensure_ascii=False,indent=2),encoding='utf8')

lookup={(r['dataset'],r['method']):r for r in summary}
lines=['# 当前数据保存说明 — 2026-10-19','',
    '**遵照最新要求：仅保存数据，不生成图、不排版正式论文表格。用户还有其它实验未做，不据此宣布实验齐全。**','',
    '本包整合最新48项test及可比历史基线，并保存当前L1/L2组件和ELPH validation数据；不是把V1–V35全部历史重复复制。原始两份大归档及所有旧版本保持不变。','',
    '## 最新主模型20epoch test：10种子','',
    '|数据集|MRR均值±SD|CE|Hits@10|Hits@20|AUC|AP|','|---|---:|---:|---:|---:|---:|---:|']
for ds in DATASETS:
    row=lookup[(ds,'Proposed20')]
    lines.append('|%s|%.6f ± %.6f|%.6f|%.6f|%.6f|%.6f|%.6f|'%(ds,row['mrr_mean'],row['mrr_sd'],row['ce_mean'],row['hits10_mean'],row['hits20_mean'],row['auc_mean'],row['ap_mean']))
lines+=['','## 主模型对照差值：全部来自已有test评分','',
    '|数据集|对照|MRR差|配对胜数|','|---|---|---:|---:|']
for ds in DATASETS:
    for control in ['OriginalFull20','BUDDY20','ELPH20','ELPH100']:
        row=next(r for r in paired if r['dataset']==ds and r['control']==control and r['metric']=='mrr')
        lines.append('|%s|%s|%+.6f|%d/%d|'%(ds,control,row['mean_raw_delta'],row['wins'],row['n']))
lines+=['','## 目录','',
    '- 01_test：417条受控20epoch/外部长预算/确定性基线test记录，均值与种子标准差、48项新test子表、同种子配对六指标差值。',
    '- 02_validation：L2门控对照、源消融、L1计数替代、ELPH5/20/100与早期正式数据的原始CSV。validation不混进test均值。',
    '- 03_protocol：模型参数、固定checkpoint清单、48项授权及来源冻结；没有.env或凭据。',
    '- 04_raw_final_test：本次48项完整原始评分scores.npz与result.json。其它历史评分和权重继续存原归档，SOURCE_INDEX提供入口。',
    '- scripts：仅数据合并脚本，没有绘图或新训练。','',
    '## 使用边界','',
    'MAIN/Proposed20是新语义条件L2完整模型；OriginalFull20/LegacyDSR20等是旧版本，不要混作相同方法。LegacyCount20不是新host的COUNT_NEW_FUSION；后者只有本轮validation证据。',
    'test复用原候选：Cora527/PubMed4432/CiteSeer455查询，每查询20负例。它不是新盲测。48项授权已经执行完毕，不授权后续新checkpoint或重新选择模型。',
    'ELPH n3，其它神经baseline多为n10；配对比较使用共有种子，不用主模型10均值减ELPH3均值冒充配对。确定性CN/AA/RA n1没有seedSD（CSV为NaN），不是SD=0。',
    'ELPH/BUDDY20与100都保留，LPFormer100属于预算/PPR/masking不同的参考。同epoch不等于同计算量，作者模型共享协议适配不等于原论文公开划分复现。',
    'MRR等0–1指标越高越好，CE越低越好。LPFormer采用clipped-probability CE，其它神经模型为raw-logit BCE；经典启发式CE非概率校准，不能由CE列宣称同等校准优势。',
    '当前模型在PubMed/CiteSeer对ELPH与BUDDY有可保留收益，Cora存在不利外部结果；全部保存，不要求全指标获胜，不删负结果。参数量不代表FLOPs或孤立推理延迟。','',
    '后续补实验时，新增独立子文件夹并注明method/version/split/epoch/seed和数据来源；不改原始分数。等用户明确其它实验全部完成后，再统一绘图。']
(OUT/'README_只保存数据_暂不绘图.md').write_text('\n'.join(lines)+'\n',encoding='utf-8-sig')
(OUT/'PACKAGE_STATE.json').write_text(json.dumps(dict(date='2026-10-19',phase='EXPERIMENT_SUPPLEMENTATION_DATA_ONLY',latest_test_complete=48,
    combined_test_rows=len(master),new_score_packages=48,plots_generated=0,new_training=False,new_test_evaluations=False,
    experiments_complete_for_paper=False,next_step='USER_SPECIFIED_REMAINING_EXPERIMENTS_THEN_JOINT_PLOTTING'),indent=2),encoding='utf8')
print(json.dumps({'folder':str(OUT),'test_rows':len(master),'summaries':len(summary),'paired_metric_rows':len(paired),'new_score_packages':48,'plots_generated':0},ensure_ascii=True))
