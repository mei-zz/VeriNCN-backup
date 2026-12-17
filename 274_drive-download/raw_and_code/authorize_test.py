"""Record the user's explicit authorization; install a separate frozen scoring stage."""
import json,hashlib
from remote import ROOT,HERE,OUT,connect,remote_python
auth=dict(authorized=True,date='2026-10-18',user_reply='授权60个固定检查点一次统一test评估',
          datasets=['cora','pubmed','citeseer'],seeds=list(range(10)),epochs=[20,100],checkpoint_count=60,
          all_checkpoints_reported=True,no_outcome_selection=True,test_reuse=True)
(OUT/'TEST_AUTHORIZATION.json').write_text(json.dumps(auth,ensure_ascii=False,indent=2),encoding='utf8')
paths=[HERE/'test_stage.py',OUT/'TEST_AUTHORIZATION.json',OUT/'SOURCE_FREEZE.json']
lock=dict(files={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
(OUT/'TEST_STAGE_SOURCE_FREEZE.json').write_text(json.dumps(lock,indent=2),encoding='utf8')
c=connect()
try:
    s=c.open_sftp()
    for p in paths+[OUT/'TEST_STAGE_SOURCE_FREEZE.json']:
        s.put(str(p),'/home/ubuntu/DCDLP-main/'+p.relative_to(ROOT).as_posix())
    s.close()
    state=remote_python(c,"""import pathlib,json,subprocess,os
r=pathlib.Path('/home/ubuntu/DCDLP-main');p=r/'PAPER_BUDDY_BASELINE_20261018'
assert not (p/'TEST_STATUS.json').exists()
f=(p/'test_stage.log').open('w');env=os.environ.copy();env.update(OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',NUMBA_NUM_THREADS='12')
proc=subprocess.Popen(['/home/ubuntu/anaconda3/envs/mei_env/bin/python','-u',str(p/'test_stage.py')],cwd=str(r),env=env,stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,start_new_session=True)
print(json.dumps(dict(launched=True,pid=proc.pid,authorized_test_checkpoints=60,waiting_for_all_training=True)))
""")
    (OUT/'TEST_STAGE_LAUNCH.json').write_text(json.dumps(state,indent=2),encoding='utf8');print(json.dumps(state))
finally:c.close()
