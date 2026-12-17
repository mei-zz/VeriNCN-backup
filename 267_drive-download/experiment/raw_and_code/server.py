from pathlib import Path
import sys,json,hashlib,subprocess,argparse,shutil
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;OUT=ROOT/'result'/HERE.name
sys.path.insert(0,str(ROOT/'PAPER_BUDDY_BASELINE_20261018'))
from remote import connect,remote_python

def launch(c):
    snapshot=json.loads((OUT/'REFERENCE_SNAPSHOT.json').read_text())
    files=list(HERE.glob('*.py'))+[OUT/'PROTOCOL.md']
    expected={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    expected.update(snapshot['reference_files'])
    frozen=json.loads((ROOT/'result/PAPER_THREE_INNOVATIONS_FINAL_20261017/SOURCE_FREEZE.json').read_text())['files']
    audit=remote_python(c,"""import pathlib,json,hashlib,subprocess,shutil
r=pathlib.Path('/home/ubuntu/DCDLP-main');expected=EXPECTED;frozen=FROZEN
assert not (r/'PAPER_REVIEW_COMPLETION_20261018').exists()
assert all(hashlib.sha256((r/p).read_bytes()).hexdigest()==h for p,h in expected.items())
assert all(hashlib.sha256((r/p).read_bytes()).hexdigest()==h for p,h in frozen.items())
apps=subprocess.check_output(['nvidia-smi','--query-compute-apps=pid,process_name','--format=csv,noheader'],text=True).strip();assert not apps
free=shutil.disk_usage(r).free;assert free>int(2.35*2**30)
print(json.dumps(dict(workspace='DCDLP-main',remote_root=str(r.resolve()),reference_sources_match=True,original_frozen_source_count=len(frozen),free_bytes=free,compute_apps=apps)))
""".replace('EXPECTED',repr(snapshot['reference_files'])).replace('FROZEN',repr(frozen)))
    localgit=subprocess.check_output(['git','rev-parse','--show-toplevel'],cwd=str(ROOT)).decode().strip();assert Path(localgit).resolve()==ROOT.resolve() and ROOT.name=='DCDLP-main'
    audit.update(local_git_root=localgit,local_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=str(ROOT)).decode().strip())
    (OUT/'WORKSPACE_VERIFICATION.json').write_text(json.dumps(audit,indent=2),encoding='utf8')
    lock=dict(files=expected,training_runs=30,test_authorized=False,primary_family='A_minus_D_three_datasets_Holm3')
    (OUT/'SOURCE_FREEZE.json').write_text(json.dumps(lock,indent=2),encoding='utf8')
    s=c.open_sftp();created=set()
    def mkdir(p):
        if p in created:return
        try:s.stat(p)
        except FileNotFoundError:mkdir(p.rsplit('/',1)[0]);s.mkdir(p)
        created.add(p)
    for p in files+list(OUT.glob('*.json')):
        target='/home/ubuntu/DCDLP-main/'+p.relative_to(ROOT).as_posix();mkdir(target.rsplit('/',1)[0]);s.put(str(p),target)
    s.close()
    started=remote_python(c,"""import pathlib,json,subprocess,os
r=pathlib.Path('/home/ubuntu/DCDLP-main');p=r/'PAPER_REVIEW_COMPLETION_20261018';f=(p/'controller.log').open('w');env=os.environ.copy();env.update(OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',MKL_NUM_THREADS='2',NUMBA_NUM_THREADS='8')
proc=subprocess.Popen(['/home/ubuntu/anaconda3/envs/mei_env/bin/python','-u',str(p/'controller.py')],cwd=str(r),env=env,stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,start_new_session=True)
print(json.dumps(dict(pid=proc.pid,planned=30,epochs=20,test_accessed=False)))
""")
    (OUT/'LAUNCH.json').write_text(json.dumps(started,indent=2),encoding='utf8');print(json.dumps(dict(audit=audit,launch=started)))

def fetch(c):
    d=remote_python(c,"""import pathlib,json,subprocess,shutil
r=pathlib.Path('/home/ubuntu/DCDLP-main');p=r/'PAPER_REVIEW_COMPLETION_20261018'
s=json.loads((p/'STATUS.json').read_text()) if (p/'STATUS.json').exists() else dict(state='STARTING')
progress={str(x.relative_to(p)):json.loads(x.read_text()) for x in p.glob('training/*/seed_*/*/progress.json')}
errors={}
for x in list((p/'logs').glob('*.log'))+[p/'controller.log']:
 if x.exists() and 'Traceback' in x.read_text():errors[x.name]=x.read_text()[-2000:]
print(json.dumps(dict(status=s,progress=progress,errors=errors,gpu=subprocess.check_output(['nvidia-smi','--query-gpu=utilization.gpu,memory.used,memory.total','--format=csv,noheader,nounits'],text=True).strip(),free_bytes=shutil.disk_usage(r).free,test_accessed=False)))
""")
    s=c.open_sftp();remote='/home/ubuntu/DCDLP-main/result/PAPER_REVIEW_COMPLETION_20261018'
    for p in s.listdir_attr(remote):
        if p.filename.endswith(('.json','.csv','.md')):s.get(remote+'/'+p.filename,str(OUT/p.filename))
    s.close();(OUT/'LATEST_SERVER_STATUS.json').write_text(json.dumps(d,indent=2),encoding='utf8')
    copy=Path('E:/Z/后续实验结果_20261018/11_REVIEWER_DRIVEN_COMPLETION_20261018/experiment');copy.mkdir(parents=True,exist_ok=True)
    for p in OUT.iterdir():
        if p.is_file():shutil.copy2(str(p),str(copy/p.name))
    print(json.dumps(dict(state=d['status'].get('state'),completed=d['status'].get('completed'),gpu=d['gpu'],free_gib=d['free_bytes']/2**30,errors=d['errors'],progress=d['progress'])))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=['launch','fetch']);args=p.parse_args();c=connect()
    try:globals()[args.command](c)
    finally:c.close()
