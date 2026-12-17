"""Append available saved historical scores/logs to the existing summary folder."""
import csv,json,os,pathlib,re,shutil
ROOT=pathlib.Path(__file__).resolve().parent.parent
DEST=pathlib.Path('E:/Z/论文与实验完整总结_20261017')
status=json.loads((DEST/'整理状态.json').read_text(encoding='utf8'))
assert status['state']=='COMPLETE','WAIT_FOR_BASE_PACKAGE_TO_FINISH'
rows=[];score_count=0;log_count=0
skip={'.git','node_modules','__pycache__','.venv','venv','site-packages','third_party','.pytest_cache','.mypy_cache','.ruff_cache'}
for base,dirs,files in os.walk(str(ROOT)):
    dirs[:]=[d for d in dirs if d not in skip]
    for name in files:
        p=pathlib.Path(base)/name;rel=p.relative_to(ROOT)
        if rel.parts[0]=='PAPER_THREE_INNOVATIONS_FINAL_20261017':continue
        score=p.suffix.lower()=='.npz' and ('scores' in name.lower() or 'validation_epoch' in name.lower())
        log=p.suffix.lower()=='.log' and not re.search('ssh|auth|password|credential|secret',name,re.I)
        if not(score or log):continue
        target=DEST/'06_原始研究资料和代码'/rel;target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(str(p),str(target));assert p.stat().st_size==target.stat().st_size
        score_count+=int(score);log_count+=int(log)
        rows.append(dict(原项目路径=rel.as_posix(),归档路径=target.relative_to(DEST).as_posix(),类型='已保存历史模型评分' if score else '历史运行或编译日志',字节数=p.stat().st_size))
with (DEST/'07_索引与资料范围/历史评分与日志文件索引.csv').open('w',newline='',encoding='utf-8-sig') as f:
    writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
with (DEST/'07_索引与资料范围/资料范围与完整性说明.md').open('a',encoding='utf8') as f:
    f.write('\n\n## 补充：本地已有历史模型输出\n\n另按原路径归档了'+str(score_count)+'个本地历史评分NPZ，以及'+str(log_count)+'个历史运行/编译日志。这里仅复制已有输出，不重跑旧test，也不把重复副本当成独立实验。逐文件来源在“历史评分与日志文件索引.csv”。\n')
with (DEST/'00_从这里开始.md').open('a',encoding='utf8') as f:
    f.write('\n\n## 额外保留的历史输出\n\n原始资料中另保留'+str(score_count)+'个本地历史评分文件和'+str(log_count)+'个历史日志，来源可从07目录的专门索引定位。\n')
files=[p for p in DEST.rglob('*') if p.is_file() and p.name not in ('整理状态.json','文件夹全部文件清单.csv')]
status.update(historical_saved_score_npz=score_count,historical_log_files=log_count,
              total_file_count_excluding_manifest=len(files),total_bytes_excluding_manifest=sum(p.stat().st_size for p in files),
              archive_scope='all available local reports/metrics/scientific sources/paper versions; saved historical scores; current full saved outputs')
(DEST/'整理状态.json').write_text(json.dumps(status,ensure_ascii=False,indent=2),encoding='utf8')
with (DEST/'07_索引与资料范围/文件夹全部文件清单.csv').open('w',newline='',encoding='utf-8-sig') as f:
    writer=csv.DictWriter(f,fieldnames=['文件','字节数']);writer.writeheader()
    for p in files:writer.writerow(dict(文件=p.relative_to(DEST).as_posix(),字节数=p.stat().st_size))
print(json.dumps({k:status[k] for k in ('state','folder','historical_saved_score_npz','historical_log_files','total_file_count_excluding_manifest','total_bytes_excluding_manifest')},ensure_ascii=True))
