from pathlib import Path
import sys,json,hashlib
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;OUT=ROOT/'result'/HERE.name
sys.path.insert(0,str(ROOT/'PAPER_BUDDY_BASELINE_20261018'))
from remote import connect,remote_python
c=connect()
try:
    s=c.open_sftp();p=HERE/'benchmark_validation.py';s.put(str(p),'/home/ubuntu/DCDLP-main/'+p.relative_to(ROOT).as_posix())
    manifest=dict(benchmark_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),training_definition_changed=False,test_accessed=False)
    (OUT/'ANCILLARY_ANALYSIS_FREEZE.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
    d=remote_python(c,"""import pathlib,json,subprocess,os,numpy as np
r=pathlib.Path('/home/ubuntu/DCDLP-main');p=r/'PAPER_REVIEW_COMPLETION_20261018';dest=p/'validation_fixtures';dest.mkdir(exist_ok=True)
for ds in ('cora','pubmed','citeseer'):
 with np.load(r/'PAPER_THREE_INNOVATIONS_FINAL_20261017/common_inputs'/(ds+'.npz')) as z:
  np.savez_compressed(dest/(ds+'.npz'),train=z['train'],valid_pos=z['valid_pos'],valid_neg=z['valid_neg'],num_nodes=np.array(len(z['x'])))
assert not (p/'TIMING_STATUS.json').exists()
env=os.environ.copy();env.update(OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',NUMBA_NUM_THREADS='8');f=(p/'validation_timing.log').open('w')
proc=subprocess.Popen(['/home/ubuntu/anaconda3/envs/mei_env/bin/python','-u',str(p/'benchmark_validation.py')],cwd=str(r),env=env,stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,start_new_session=True)
print(json.dumps(dict(pid=proc.pid,validation_only=True,scopes='12 fixed seed0 cell/dataset checkpoints, one warmup and5 isolated validation trials each; no test')))
""")
    dest=HERE/'validation_fixtures';dest.mkdir(exist_ok=True)
    for ds in ('cora','pubmed','citeseer'):s.get('/home/ubuntu/DCDLP-main/PAPER_REVIEW_COMPLETION_20261018/validation_fixtures/'+ds+'.npz',str(dest/(ds+'.npz')))
    s.close();(OUT/'ANCILLARY_LAUNCH.json').write_text(json.dumps(d,indent=2),encoding='utf8');print(json.dumps(d))
finally:c.close()
