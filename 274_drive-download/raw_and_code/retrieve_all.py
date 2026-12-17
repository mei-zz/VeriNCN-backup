"""Download raw completed metrics, scores and logs; leave checkpoints on server."""
from pathlib import Path
import json,hashlib,shutil
from remote import connect,remote_python,ROOT,HERE,OUT
c=connect()
try:
    listing=remote_python(c,"""import pathlib,json
r=pathlib.Path('/home/ubuntu/DCDLP-main');p=r/'PAPER_BUDDY_BASELINE_20261018'
assert json.loads((p/'TEST_STATUS.json').read_text())['state']=='COMPLETE'
assert len(list((p/'training').glob('*/seed_*/result.json')))==30
assert len(list((p/'test').glob('*/seed_*/epoch_*/result.json')))==60
files=[x for x in p.rglob('*') if x.is_file() and (x.suffix in ('.json','.log','.npz') or x.name=='protocol.json') and not any(s in x.parts for s in ('third_party','__pycache__'))]
print(json.dumps([str(x.relative_to(r)) for x in files]))
""")
    s=c.open_sftp()
    for rel in listing:
        dest=ROOT/rel;dest.parent.mkdir(parents=True,exist_ok=True);s.get('/home/ubuntu/DCDLP-main/'+rel,str(dest))
    s.close()
finally:c.close()
copy=Path('E:/Z/后续实验结果_20261018/09_BUDDY_BASELINE_20261018')
for source,target in ((OUT,copy/'reports'),(HERE,copy/'raw_and_code')):
    for p in source.rglob('*'):
        if p.is_file() and p.suffix in ('.py','.md','.json','.log','.npz','.csv') and not any(s in p.parts for s in ('.git','__pycache__')):
            dest=target/p.relative_to(source);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(str(p),str(dest))
manifest=[dict(path=p.relative_to(copy).as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in copy.rglob('*') if p.is_file() and p.name!='RAW_RETRIEVAL_MANIFEST.json']
(copy/'RAW_RETRIEVAL_MANIFEST.json').write_text(json.dumps(dict(files=manifest,checkpoint_weights_downloaded=False),ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(dict(remote_files_downloaded=len(listing),local_archived_files=len(manifest),checkpoint_weights_downloaded=False)))
