"""Read-only reference capture for the reviewer-driven completion experiment."""
from pathlib import Path
import sys,json,hashlib,subprocess
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT/'PAPER_BUDDY_BASELINE_20261018'))
from remote import connect,remote_python
OUT=ROOT/'result'/HERE.name;OUT.mkdir(parents=True,exist_ok=True)
c=connect()
try:
    d=remote_python(c,"""import pathlib,json,hashlib,subprocess,shutil
r=pathlib.Path('/home/ubuntu/DCDLP-main');p=r/'BUDGET20_20261017'
files={str(x.relative_to(r)):hashlib.sha256(x.read_bytes()).hexdigest() for x in p.glob('*.py')}
print(json.dumps(dict(remote_root=str(r.resolve()),reference_files=files,gpu=subprocess.check_output(['nvidia-smi','--query-gpu=utilization.gpu,memory.used,memory.total','--format=csv,noheader,nounits'],text=True).strip(),compute_apps=subprocess.check_output(['nvidia-smi','--query-compute-apps=pid,process_name','--format=csv,noheader'],text=True).strip(),free_bytes=shutil.disk_usage(r).free)))
""")
    d['local_git_root']=subprocess.check_output(['git','rev-parse','--show-toplevel'],cwd=str(ROOT)).decode().strip()
    assert Path(d['local_git_root']).resolve()==ROOT.resolve() and ROOT.name=='DCDLP-main' and d['remote_root']=='/home/ubuntu/DCDLP-main'
    dest=HERE/'reference_code';dest.mkdir(exist_ok=True);s=c.open_sftp()
    for rel,h in d['reference_files'].items():
        p=dest/Path(rel).name;s.get('/home/ubuntu/DCDLP-main/'+rel,str(p));assert hashlib.sha256(p.read_bytes()).hexdigest()==h
    s.close();(OUT/'REFERENCE_SNAPSHOT.json').write_text(json.dumps(d,indent=2),encoding='utf8');print(json.dumps(d))
finally:c.close()
