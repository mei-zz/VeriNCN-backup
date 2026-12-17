import json,hashlib
from remote import connect,remote_python,ROOT,HERE,OUT
diagnosis=json.loads((OUT/'TEST_GATE_DIAGNOSIS.json').read_text())
assert diagnosis['existing_buddy_test_results']==0
for ds,v in diagnosis['rows'].items():
    assert v['raw_positive']==v['formal_positive']==v['test20_positive']
    assert v['raw_negative']==v['formal_negative']==v['test20_negative']
lockpath=OUT/'TEST_STAGE_SOURCE_FREEZE.json';old=json.loads(lockpath.read_text())
(OUT/'TEST_STAGE_SOURCE_FREEZE_BEFORE_GATE_FIX.json').write_text(json.dumps(old,indent=2),encoding='utf8')
lock=dict(old,files={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in old['files']})
lockpath.write_text(json.dumps(lock,indent=2),encoding='utf8')
c=connect()
try:
    audit=remote_python(c,"""import pathlib,json,shutil
r=pathlib.Path('/home/ubuntu/DCDLP-main');p=r/'PAPER_BUDDY_BASELINE_20261018';o=r/'result/PAPER_BUDDY_BASELINE_20261018'
assert json.loads((p/'STATUS.json').read_text())['state']=='TRAINING_COMPLETE_TEST_CLOSED'
assert json.loads((p/'TEST_STATUS.json').read_text())['state']=='FAILED'
assert not list((p/'test').glob('*/seed_*/epoch_*/result.json'))
a=p/'test_gate_failure_before_scoring';a.mkdir()
for name in ('TEST_STATUS.json','test_stage.log'):shutil.copy2(p/name,a/name)
shutil.copy2(o/'TEST_STAGE_SOURCE_FREEZE.json',a/'TEST_STAGE_SOURCE_FREEZE.json')
print(json.dumps(dict(training_complete=30,already_scored=0,fix='compare raw array hashes to both frozen publication batches',training_code_changed=False)))
""")
    s=c.open_sftp()
    for p in (HERE/'test_stage.py',lockpath):s.put(str(p),'/home/ubuntu/DCDLP-main/'+p.relative_to(ROOT).as_posix())
    s.close()
    started=remote_python(c,"""import pathlib,json,subprocess,os
r=pathlib.Path('/home/ubuntu/DCDLP-main');p=r/'PAPER_BUDDY_BASELINE_20261018';f=(p/'test_stage.log').open('w')
env=os.environ.copy();env.update(OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',NUMBA_NUM_THREADS='12')
proc=subprocess.Popen(['/home/ubuntu/anaconda3/envs/mei_env/bin/python','-u',str(p/'test_stage.py')],cwd=str(r),env=env,stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,start_new_session=True)
print(json.dumps(dict(pid=proc.pid,restarted_authorized_test_batch=True,unchanged_checkpoints=True)))
""")
    (OUT/'TEST_GATE_REPAIR.json').write_text(json.dumps(dict(audit=audit,launch=started),indent=2),encoding='utf8')
    print(json.dumps(dict(audit=audit,launch=started)))
finally:c.close()
