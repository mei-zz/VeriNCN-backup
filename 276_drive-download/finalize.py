from pathlib import Path
import json,csv,re,hashlib,shutil

HERE=Path(__file__).resolve().parent;BASE=HERE.parent;P=HERE/'manuscript'
B=BASE/'09_BUDDY_BASELINE_20261018/reports'
d=json.loads((B/'TEST_RESULTS.json').read_text(encoding='utf8'))
old=json.loads((BASE/'03_TEST20_20epoch_test/reports/RESULTS.json').read_text(encoding='utf8'))
with (BASE/'06_V4_2_manuscript/tables/source_ALL_PER_SEED_METRICS.csv').open(encoding='utf-8-sig') as f:formal=list(csv.DictReader(f))
rows=[]
for r in d['records']:rows.append(dict(dataset=r['dataset'],method='BUDDY',epoch=r['epoch'],seed=r['seed'],**r['test']))
for r in old['records']:
    if r['arm']=='D_CONTEXT':rows.append(dict(dataset=r['dataset'],method='Complete',epoch=20,seed=r['seed'],**{m:r[m] for m in ('mrr','ce','hits10','hits20','auc','ap')}))
for r in formal:
    if r['split']=='test' and r['arm']=='LPFORMER':rows.append(dict(dataset=r['dataset'],method='LPFormer',epoch=100,seed=int(r['seed']),**{m:float(r[m]) for m in ('mrr','ce','hits10','hits20','auc','ap')}))
assert len(rows)==120
with (HERE/'EXTERNAL_COMPARISON_ALL_PER_SEED.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
text=(P/'manuscript.md').read_text(encoding='utf8');bib=(P/'references.bib').read_text(encoding='utf8')
keys=set(re.findall(r'@\w+\{([^,]+),',bib));cited=set(re.findall(r'@([A-Za-z][A-Za-z0-9]+)',text));assert not cited-keys
labels=re.findall(r'\*\*Table (\d+)\.',text);assert labels==[str(i) for i in range(1,17)]
assert not any(s in text for s in ('LPFormer is the only learned external','No SEAL, BUDDY','No SEAL/BUDDY'))
log=(P/'main.log').read_text(encoding='utf8',errors='replace')
assert 'Overfull' not in log and 'Missing character' not in log and 'undefined' not in log.lower()
(P/'tables/INDEX.md').write_text('# Current table numbering\n\nV44_Table01–16 follow the current manuscript. Older Table*/V43_Table* names are inherited provenance, not the current manuscript table numbering. BUDDY_source* contains all new raw report data.\n',encoding='utf8')
ff=[]
for sub in ('pdf','svg','png','source_data','captions'):
    for p in (P/'figures'/sub).glob('*'):
        if p.is_file():ff.append(dict(path=p.relative_to(P/'figures').as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
(P/'figures/MANIFEST.json').write_text(json.dumps(dict(version='V4.4',figure3_includes_all_predeclared_buddy_budgets=True,files=ff),indent=2),encoding='utf8')
shutil.copy2(str(HERE/'实验结果与论文影响.md'),str(BASE/'09_BUDDY_BASELINE_20261018/实验结果与论文影响.md'))
(HERE/'README_先读这里.md').write_text('''# BUDDY完成后的论文材料

- 实验结果与论文影响.md：中文结论，包含Cora负向结果及全部预算。
- manuscript/main.pdf：完整英文V4.4审阅稿；加入BUDDY方法、六项配对比较、六指标附录及资源说明。
- manuscript/manuscript.md、main.tex、references.bib、build_pdf.py：正文与可编译源。
- manuscript/figures：Figure3增加BUDDY20和100，PDF/SVG/600dpiPNG及全部420条绘图种子记录。
- manuscript/tables/V44_Table01–16：对应当前正文表号；S4/S5位于正文附录。
- EXTERNAL_COMPARISON_ALL_PER_SEED.csv：完整模型20、BUDDY20/100、LPFormer100的全部120条六指标记录。
- VERIFIED_BUDDY_PAIRED_CONTRASTS.csv、RESULT_QA.json：重算配对与评分完整性。

主要结论：完整模型20在PubMed/CiteSeer上超过BUDDY20，Cora上低于BUDDY20；三个差异均通过本次六项Holm校正。BUDDY100在三图均低于BUDDY20，两个预算均保留。模型与参数没有按结果调整。

原09目录保留30次训练、60次test及150份评分NPZ和日志。模型权重仍在服务器。原V4.3及更早归档未改写。

当前稿件可供作者通读，仍需目标期刊格式、作者与声明、代码/数据公开地址以及全部参考文献逐字段复核。下一步优先收敛这些材料；本轮没有自动启动新的算法探索或额外test。
''',encoding='utf8')
qa=json.loads((HERE/'RESULT_QA.json').read_text(encoding='utf8'))
qa.update(manuscript_version='V4.4',main_tables=16,all_citation_keys_resolved=True,citation_keys=len(cited),
          no_overfull_boxes=True,no_missing_characters=True,figure3_visually_reviewed=True,
          full_pdf_contact_sheets_reviewed=True,journal_specific_submission_ready=False,
          bibliography_metadata_fully_reverified=False)
(HERE/'FINAL_QA.json').write_text(json.dumps(qa,indent=2),encoding='utf8')
(HERE/'C2C_HANDOFF.md').write_text('STATUS: EXECUTED\nWORKSPACE: DCDLP-main\nTASK: BUDDY_CLOSEOUT_AND_PAPER_V4_4\nTRAINING: 30/30\nAUTHORIZED_TEST: 60/60\nALL_SCORES_RETRIEVED: YES\nCORA_RESULT: BUDDY20_HIGHER\nPUBMED_RESULT: COMPLETE20_HIGHER\nCITESEER_RESULT: COMPLETE20_HIGHER\nI1_ROLE: COMPONENT\nI2_ROLE: STRUCTURAL_FUSION_ARCHITECTURE\nI3_ROLE: PRIMARY_INCREMENTAL_METHOD\nNEXT_EXPECTED_STEP: MANUSCRIPT_REVIEW_AND_JOURNAL_FORMATTING\n',encoding='utf8')
files=[dict(path=p.relative_to(HERE).as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in HERE.rglob('*') if p.is_file() and p.name!='DELIVERY_MANIFEST.json']
(HERE/'DELIVERY_MANIFEST.json').write_text(json.dumps(dict(files=files),ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(qa))
