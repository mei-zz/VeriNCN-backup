from pathlib import Path
import json,shutil,hashlib
from server import connect,remote_python,ROOT,HERE,OUT
c=connect()
try:
    files=remote_python(c,"""import pathlib,json
r=pathlib.Path('/home/ubuntu/DCDLP-main');p=r/'PAPER_REVIEW_COMPLETION_20261018'
assert json.loads((p/'STATUS.json').read_text())['state']=='COMPLETE'
assert json.loads((p/'TIMING_STATUS.json').read_text())['state']=='COMPLETE'
assert len(list((p/'training').glob('*/seed_*/*/result.json')))==30
print(json.dumps([str(x.relative_to(r)) for x in p.rglob('*') if x.is_file() and x.suffix in ('.json','.npz','.log')]))
""")
    s=c.open_sftp()
    for rel in files:
        dest=ROOT/rel;dest.parent.mkdir(parents=True,exist_ok=True);s.get('/home/ubuntu/DCDLP-main/'+rel,str(dest))
    remote='/home/ubuntu/DCDLP-main/result/PAPER_REVIEW_COMPLETION_20261018'
    for f in s.listdir_attr(remote):
        if f.filename.endswith(('.md','.json','.csv')) and f.filename not in ('VALIDATION_GENERATOR_REPLAY.json','CANDIDATE_AND_CACHE_AUDIT.json','VALIDATION_COLLISION_SENSITIVITY.json'):
            s.get(remote+'/'+f.filename,str(OUT/f.filename))
    s.close()
finally:c.close()
copy=Path('E:/Z/后续实验结果_20261018/11_REVIEWER_DRIVEN_COMPLETION_20261018/experiment')
for src,dest in ((OUT,copy/'reports'),(HERE,copy/'raw_and_code')):
    for p in src.rglob('*'):
        if p.is_file() and p.suffix in ('.py','.md','.json','.npz','.log','.csv') and '__pycache__' not in p.parts:
            q=dest/p.relative_to(src);q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(str(p),str(q))
theory=ROOT/'result/innovation_strengthening/V34A_RHSPE_STRUCTURAL_NECESSITY/01_THEORY';target=copy.parent/'information_audit';target.mkdir(exist_ok=True)
for name in ('GRAPH_REDUCIBILITY_THEORY.md','GRAPH_REDUCIBILITY_AUDIT.json','STRUCTURAL_COUNTEREXAMPLES.json'):shutil.copy2(str(theory/name),str(target/name))
print(json.dumps(dict(downloaded_raw_files=len(files),training_runs=30,test_accessed=False,isolated_validation_cells=12)))
