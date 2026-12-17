import csv,json,pathlib,shutil
ROOT=pathlib.Path(__file__).resolve().parent.parent
DEST=pathlib.Path('E:/Z/论文与实验完整总结_20261017')
ARCHIVE=DEST/'06_原始研究资料和代码';INDEX=DEST/'07_索引与资料范围'
state=json.loads((DEST/'整理状态.json').read_text(encoding='utf8'))
assert state['state']=='COMPLETE' and state.get('historical_saved_score_npz')==2329
mapping=INDEX/'原始资料来源映射.csv'
with mapping.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
by_path={r['来源项目相对路径']:r for r in rows}
files=['AGENTS.md','AUTONOMOUS_INNOVATION_3/00_STATE/CURRENT_RESEARCH_STATE.md']
files+=list(json.loads((ROOT/'result/PAPER_THREE_INNOVATIONS_FINAL_20261017/SOURCE_FREEZE.json').read_text())['files'])
files += [p.relative_to(ROOT).as_posix() for p in (ROOT/'PAPER_FAST_TRACK_20261016/lpformer/third_party/LPFormer_official').glob('*') if p.is_file() and (p.name.lower().startswith(('license','notice','readme')) or p.name=='requirements.txt')]
files += [p.relative_to(ROOT).as_posix() for p in (ROOT/'PAPER_THREE_INNOVATIONS_FINAL_20261017').glob('*package*.py')]
for rel in files:
    src=ROOT/rel;target=ARCHIVE/rel;target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(str(src),str(target));assert src.stat().st_size==target.stat().st_size
    by_path[rel]=dict(来源项目相对路径=rel,归档相对路径=target.relative_to(DEST).as_posix(),字节数=src.stat().st_size,类型=src.suffix)
with mapping.open('w',newline='',encoding='utf-8-sig') as f:
    writer=csv.DictWriter(f,fieldnames=['来源项目相对路径','归档相对路径','字节数','类型']);writer.writeheader();writer.writerows(by_path.values())
(DEST/'后续继续写作时的交接说明.md').write_text('''# 后续写作交接

当前630训练和510test均完成；模型不再运行。三项方法为R-HSPE、DSR、邻域语义对比校正，按用户要求保留。不要重新提议默认的新划分/独立holdout，不重训、不重测test来挑结果。用户当前只要求归档，后续再决定写作。

先读00_从这里开始.md、三个创新点说明、正式实验完整结果总结.md。指标依据04目录：全部1140条逐种子指标.csv；六指标均值/标准差/中位数与原run JSON均在，旧协议数据分开保存。

V4是三模块英文工作稿，完整章节/7图/7主表及补充数据已经有基础材料，但PDF只有第一次编译。后续需完成BibTeX引用、修正Pandoc生成的过窄minipage表格列宽（首轮有0.04/0.05 columnwidth导致溢出），再编译并逐页检查。不能直接把当前预览当投稿PDF。V3.1是旧两模块完整稿。

写作须报告CiteSeer N_CONTEXT=.889499高于完整模型.885437，LPFormer100在Cora/PubMed更高，以及R-HSPE/DSR已有机制边界。不要将不同划分、5/20/100epoch、validation/test混成一个排名；不要只选择有利种子。图表复绘使用06原样归档中的PAPER_THREE_INNOVATIONS_FINAL_20261017/build_figures_v4.py及同树CSV/路由诊断，draw.io源在现有figures/scripts下。

所有新写作从这些已有资料出发，等待用户下一次具体指令。原工程E:/我的资料库/Documents/Downloads/DCDLP-main仍保留，服务器数据集与既有结果未删除。本资料夹不包含.env认证配置或完整依赖环境/原始数据集/模型权重。
''',encoding='utf8')
with (INDEX/'资料范围与完整性说明.md').open('a',encoding='utf8') as f:
    f.write('\n\n本轮冻结清单所引用的必要第三方源码及现有许可证/README也已按原路径补充；不是对完整第三方依赖环境的打包。当前AGENTS与研究状态已更新到归档完成、暂停论文写作的要求。\n')
required=['00_从这里开始.md','正式实验完整结果总结.md','论文现状与后续写作说明.md',
          '01_创新点1_R-HSPE/创新点1_完整总结.md','02_创新点2_DSR/创新点2_完整总结.md',
          '03_创新点3_邻域语义对比校正/创新点3_完整总结.md',
          '04_正式实验全量数据/全部1140条逐种子指标.csv',
          '04_正式实验全量数据/正式test全部51个方法数据集组合_6指标均值标准差.csv',
          '05_论文和图表/V4_三创新点工作稿/manuscript.md','05_论文和图表/V4_三创新点工作稿/未校验预览/main.pdf']
assert all((DEST/p).is_file() for p in required)
with (DEST/required[6]).open(encoding='utf-8-sig',newline='') as f:metrics=list(csv.DictReader(f))
assert len(metrics)==1140 and sum(r['split']=='test' for r in metrics)==510
assert len({(r['dataset'],r['host'],r['arm'],r['seed'],r['split']) for r in metrics})==1140
with (DEST/required[7]).open(encoding='utf-8-sig',newline='') as f:assert len(list(csv.DictReader(f)))==51
for i in range(1,8):
    for ext in ('png','pdf','svg'):assert (DEST/'05_论文和图表/V4_三创新点工作稿/figures'/ext/('Figure'+str(i)+'.'+ext)).is_file()
checks=dict(state='PASS',three_innovation_summaries=True,formal_seed_rows=1140,test_rows=510,
            test_method_dataset_summaries=51,seven_figures_three_formats=True,
            paper_pdf_status='UNREVIEWED_FIRST_PASS_NOT_FINAL',paper_writing_paused=True,
            current_saved_score_npz=1200,historical_saved_score_npz=2329,new_model_evaluation=False)
(INDEX/'资料夹校验结果.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf8')
all_files=[p for p in DEST.rglob('*') if p.is_file() and p.name not in ('整理状态.json','文件夹全部文件清单.csv')]
assert not any(p.name=='.env' or p.name.startswith('.env.') for p in all_files)
state.update(state='COMPLETE',archived_source_files=len(by_path),total_file_count_excluding_manifest=len(all_files),
             total_bytes_excluding_manifest=sum(p.stat().st_size for p in all_files),final_package_checks='PASS',paper_writing_paused_by_user=True)
(DEST/'整理状态.json').write_text(json.dumps(state,ensure_ascii=False,indent=2),encoding='utf8')
with (INDEX/'文件夹全部文件清单.csv').open('w',newline='',encoding='utf-8-sig') as f:
    writer=csv.DictWriter(f,fieldnames=['文件','字节数']);writer.writeheader()
    for p in all_files:writer.writerow(dict(文件=p.relative_to(DEST).as_posix(),字节数=p.stat().st_size))
print(json.dumps({k:state[k] for k in ('state','folder','archived_source_files','historical_csv_files','formal_metric_rows','saved_score_npz','historical_saved_score_npz','formal_logs','historical_log_files','total_file_count_excluding_manifest','total_bytes_excluding_manifest','final_package_checks')},ensure_ascii=True))
