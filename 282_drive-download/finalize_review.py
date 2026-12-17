from pathlib import Path
import json,csv,re,hashlib,shutil

HERE=Path(__file__).resolve().parent;P=HERE/'manuscript'
text=(P/'manuscript.md').read_text(encoding='utf8')
tables=[]
for m in re.finditer(r'\*\*Table (\d+)\.[^\n]*\*\*\s*\n\n((?:\|[^\n]*\n)+)',text):
    n=m.group(1);block=m.group(2);lines=block.strip().splitlines()
    records=[[x.strip() for x in line.strip().strip('|').split('|')] for line in lines]
    current=P/'tables'/('V43_Table'+n.zfill(2))
    current.with_suffix('.md').write_text(m.group(0)+'\n',encoding='utf8')
    with current.with_suffix('.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(records[0]);w.writerows(records[2:])
    tables.append(int(n))
assert tables==list(range(1,16)),tables
(P/'tables/INDEX.md').write_text('# Table versions\n\nV43_Table01–V43_Table15 are extracted from the current manuscript and follow its new numbering. Other inherited Table*.md/.csv files retain V4.2 source numbering and are provenance inputs, not the current numbered tables. TABLE_NUMBER_MAP.json in the parent directory maps old labels to new labels.\n',encoding='utf8')
# Keep the inherited figure manifest as provenance; write a current manifest.
old=P/'figures/MANIFEST.json'
if old.exists() and not (P/'figures/INHERITED_V4_MANIFEST.json').exists():
    shutil.copy2(str(old),str(P/'figures/INHERITED_V4_MANIFEST.json'))
ff=[]
for folder in ('pdf','svg','png','source_data','captions'):
    for p in (P/'figures'/folder).glob('*'):
        if p.is_file():ff.append(dict(path=p.relative_to(P/'figures').as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
(P/'figures/MANIFEST.json').write_text(json.dumps(dict(version='V4.3',figure3_redrawn=True,figures_1_2_4_5_6_7_inherited=True,files=ff),indent=2),encoding='utf8')
log=(P/'main.log').read_text(encoding='utf8',errors='replace')
assert 'Overfull' not in log and 'Missing character' not in log and 'undefined' not in log.lower()
qa=dict(status='REVIEW_DRAFT_RENDERED',raw_records_verified=270,paired_tests_recomputed=21,
    new_training=False,new_model_test_evaluation=False,new_split=False,
    current_tables=tables,citation_keys_resolved=True,pdf_pages=19,
    overfull_boxes=0,missing_characters=0,all_rendered_pages_inspected_in_contact_sheets=True,
    detailed_pages_inspected=[9,14],figure3_visually_inspected=True,figure3_grayscale_available=True,
    reference_core_metadata_checked=6,full_bibliography_verification=False,
    journal_specific_template=False,authors_and_declarations_pending=True)
(HERE/'FINAL_QA.json').write_text(json.dumps(qa,indent=2),encoding='utf8')
(HERE/'README_先读这里.md').write_text('''# 最新实验判断与V4.3审阅稿

当前结论：I3的独立增量证据最充分；I2可作为三源结构残差融合架构保留，候选路由的特异性贡献仍未确立；I1放入结构专家实现与消融。

- RESEARCH_DECISION_ZH.md：完整科学判断、正反证据、论文定位和下一步优先级。
- manuscript/manuscript.md：完整英文V4.3，212词摘要，收敛为架构、上下文校正、受控实证三项贡献。
- manuscript/main.pdf：19页英文审阅PDF，已渲染检查；不是已完成期刊适配的投稿终稿。
- manuscript/main.tex / references.bib / build_pdf.py：编译源与可重建脚本。
- manuscript/figures：Figure3新增5/20 epoch六面板，PDF/SVG/600dpi PNG及全部逐种子绘图数据；其余图继承且保留预算范围说明。
- manuscript/tables/V43_Table01–15：随当前正文编号的表；旧名称表保留作源数据。
- VERIFIED_TEST20_CONTRASTS.csv / VERIFIED_TEST20_ALL_METRICS.csv：重算的21项配对统计和全部六指标。
- RECORD_RECONCILIATION.json / FINAL_QA.json：数据核对与稿件检查边界。

核心修正：保留PubMed上旧DSR对固定融合的探索性正向信号；移除“不显著等于等价”的措辞；注明GLOBAL_CAP零输入只匹配声明参数量；5/20 epoch分开报告，LPFormer不是等算力比较。

原06_V4_2_manuscript及此前归档未改写。所有操作都基于现有保存记录，没有新训练或模型test评估。

下一项研究资源优先用于一项不同技术路线的现代外部基线比较；本轮完成判断和可审阅稿，不自动开启新的评估批次。文献仍需全量逐字段核验，作者信息、数据/代码发布地址与具体期刊声明待确定。
''',encoding='utf8')
print(json.dumps(qa))

if __name__=='__main__':
    files=[]
    for p in HERE.rglob('*'):
        if p.is_file() and p.name!='DELIVERY_MANIFEST.json':
            files.append(dict(path=p.relative_to(HERE).as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    (HERE/'DELIVERY_MANIFEST.json').write_text(json.dumps(dict(files=files),ensure_ascii=False,indent=2),encoding='utf8')
