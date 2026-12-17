from pathlib import Path
import json,hashlib,csv,re,shutil
HERE=Path(__file__).resolve().parent;P=HERE/'paper_v4_5';R=HERE/'experiment/reports'
read=lambda p:json.loads(p.read_text(encoding='utf8'))
frozen=read(HERE/'REVIEW_FREEZE.json')
assert len(frozen)==3
for name,sha in frozen.items():assert hashlib.sha256((HERE/'reviews'/name).read_bytes()).hexdigest()==sha
manifest=read(HERE/'review_packet/MANIFEST.json')
for name,sha in manifest.items():assert hashlib.sha256((HERE/'review_packet'/name).read_bytes()).hexdigest()==sha
data=read(R/'RESULTS.json');timing=read(R/'ISOLATED_VALIDATION_TIMING.json')['records'];audit=read(R/'CANDIDATE_AND_CACHE_AUDIT.json')
assert data['state']=='COMPLETE' and data['new_training_runs']==30 and not data['test_accessed']
assert len(timing)==12 and all(not x['test_accessed'] for x in timing)
rows=[]
for ds in ('cora','pubmed','citeseer'):
    for cell in 'ABCD':
        rs=[v for v in data['records'] if v['dataset']==ds and v['cell']==cell];row=dict(dataset=ds,cell=cell,n=10,epochs=20,split='validation')
        for m in ('mrr','ce','hits10','hits20','auc','ap'):
            values=[v[m] for v in rs];mean=sum(values)/10;sd=(sum((v-mean)**2 for v in values)/9)**.5;row[m+'_mean']=mean;row[m+'_sd']=sd
        row['cached_latency_seed0_s']=next(x['median_seconds'] for x in timing if x['dataset']==ds and x['cell']==cell);rows.append(row)
with (HERE/'ALL_FACTORIAL_METRIC_SUMMARIES.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
text=(P/'manuscript.md').read_text(encoding='utf8');bib=(P/'references.bib').read_text(encoding='utf8')
assert re.findall(r'\*\*Table (\d+)\.',text)==[str(i) for i in range(1,20)]
assert not set(re.findall(r'@([A-Za-z][A-Za-z0-9]+)',text))-set(re.findall(r'@\w+\{([^,]+),',bib))
for path in re.findall(r'!\[[^\]]*\]\(([^)]+)\)',text):assert (P/path).exists(),path
log=(P/'main.log').read_text(encoding='utf8',errors='replace');assert 'Overfull' not in log and 'Missing character' not in log and 'undefined' not in log.lower()
(P/'tables/INDEX.md').write_text('# Current tables\n\nV45_Table01–19 follow the current manuscript. Earlier numbered tables are provenance inputs. Complete six-metric factorial summaries are in AppendixF, SupplementaryTableS6, and ALL_FACTORIAL_METRIC_SUMMARIES.csv in the parent directory.\n',encoding='utf8')
figfiles=[dict(path=p.relative_to(P/'figures').as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for folder in ('pdf','svg','png','source_data','captions') for p in (P/'figures'/folder).glob('*') if p.is_file()]
(P/'figures/MANIFEST.json').write_text(json.dumps(dict(version='V4.5',new_figure='Figure8',files=figfiles),indent=2),encoding='utf8')
qa=read(HERE/'EXPERIMENT_QA.json');qa.update(review_hashes_unchanged=True,shared_packet_hashes_unchanged=True,independent_review_reports=3,
    isolated_validation_cells=12,warmups_per_cell=1,trials_per_cell=5,new_test_model_evaluations=0,
    validation_generator_replayed_exactly=True,known_other_validation_positive_collisions=[0,2,1],
    primary_candidates_and_scores_changed=False,all_citation_keys_resolved=True,no_overfull_boxes=True,
    pdf_contact_sheets_reviewed=True,figure8_reviewed=True,full_bibliography_metadata_verified=False,journal_template_selected=False)
(HERE/'FINAL_QA.json').write_text(json.dumps(qa,indent=2),encoding='utf8')
(HERE/'README_先读这里.md').write_text('''# 审稿驱动补实验与V4.5完整稿

本轮完成主Agent执行实验、三位子Agent独立模拟审稿、报告冻结后综合、30次补实验、候选与成本审计、论文修订。

1. paper_v4_5/main.pdf：当前完整英文审阅稿，包含19张正文表、8张图及S1–S9附录表，LaTeX/Markdown/参考文献与绘图代码齐备。
2. reviews/：三位审稿人的原报告及SHA256。它们评审的是V4.4，不应误称为对新V4.5的重新背书。
3. EDITOR_SYNTHESIS.md：三份报告冻结后的综合与实验选择。
4. AUTHOR_RESOLUTION_LEDGER.md：主Agent逐项处理记录、结论及仍需作者决定的信息。
5. experiment/reports/FINAL_REPORT.md：联合简化30次新训练，复用90条参考；主比较及全部统计。
6. ALL_FACTORIAL_METRIC_SUMMARIES.csv：四格六指标均值/SD及独立缓存后验证计时；逐种子在experiment/reports/ALL_PER_SEED_VALIDATION.csv。
7. experiment/raw_and_code/：30次新训练记录、60份验证评分NPZ、日志、只含训练/验证的候选fixture和代码。最终权重留在服务器。
8. information_audit/：复用的图可还原理论与历史descriptor反例。
9. FINAL_QA.json：报告冻结、20轮随机轨迹、评分复算、候选复现及稿件检查边界。

关键新结果为full−count/fixed验证MRR，Cora +0.002108（6/10，Holm0.582031），PubMed +0.002584、CiteSeer +0.007708（均9/10，Holm0.029297）。新方案缓存后验证推理约快10.4%–11.2%。不能把这项联合替换的损失说成I1/I2各自必要。

验证负例生成器只排除训练正边及自身query正边，因此存在0/2/1个与其他验证正边重叠的候选。原候选与原成绩保留，敏感性分析单列，没有新test访问。种子72200/72201已逐元素复现三图候选。

当前最强独立增量证据仍属于I3，I2作为具体结构融合架构有实用支持，I1作为具体编码组件有明确信息边界。下一步是作者通读、全量文献核验与具体期刊适配，不再自动增加弱变体或反复开启test。

还需作者提供的最终投稿信息包括期刊、作者/机构与声明、公开代码/数据链接。此稿不是期刊录用保证，模拟审稿也不是真实编辑决定。原V4.4及历史结果未改写。
''',encoding='utf8')
(HERE/'C2C_HANDOFF.md').write_text('STATUS: EXECUTED\nTASK: REVIEWER_DRIVEN_PAPER_COMPLETION\nWORKSPACE: DCDLP-main\nINDEPENDENT_REVIEWERS: 3\nREVIEWS_FROZEN_BEFORE_SYNTHESIS: YES\nNEW_TRAINING: 30/30\nREUSED_REFERENCE_RUNS: 90\nNEW_TEST_EVALUATIONS: 0\nNEW_SPLIT: NO\nI1_ROLE: GRAPH_DERIVED_ENCODING_COMPONENT\nI1_INDEPENDENT_GAIN: NOT_ESTABLISHED\nI2_ROLE: STRUCTURAL_FUSION_ARCHITECTURE\nI2_ROUTING_SPECIFIC_GAIN: UNRESOLVED\nI3_ROLE: PRIMARY_INCREMENTAL_METHOD\nMANUSCRIPT: V4.5\nNEXT_EXPECTED_STEP: AUTHOR_REVIEW_AND_JOURNAL_PREPARATION\n',encoding='utf8')
files=[dict(path=p.relative_to(HERE).as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in HERE.rglob('*') if p.is_file() and p.name!='DELIVERY_MANIFEST.json']
(HERE/'DELIVERY_MANIFEST.json').write_text(json.dumps(dict(files=files),ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(qa))
