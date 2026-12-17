import argparse,hashlib,json,pathlib,subprocess,sys,time
HERE=pathlib.Path(__file__).resolve().parent;ROOT=HERE.parent
OUT=ROOT/'result/innovation3/MECHANISM_120_20261017';REMOTE='/home/ubuntu/DCDLP-main'
sys.path.insert(0,str(ROOT/'PAPER_REPRODUCIBILITY_REPLAY_20261017'))
from server_io import connect,remote_python


def launch(client):
    original=json.loads((ROOT/'result/PAPER_THREE_INNOVATIONS_FINAL_20261017/SOURCE_FREEZE.json').read_text())
    expected=original['files']
    assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in expected.items()),'LOCAL_FROZEN_SOURCE_CHANGED'
    baseline={ds:json.loads((ROOT/'PAPER_THREE_INNOVATIONS_FINAL_20261017/training/NCNC'/ds/'seed_0/D_CONTEXT/result.json').read_text())['input_hashes'] for ds in ('cora','pubmed','citeseer')}
    source='''import pathlib,json,hashlib,shutil,subprocess,numpy as np
r=pathlib.Path('/home/ubuntu/DCDLP-main');base=r/'PAPER_THREE_INNOVATIONS_FINAL_20261017'
expected=EXPECTED
actual={p:hashlib.sha256((r/p).read_bytes()).hexdigest() for p in expected}
arrays={}
for ds in ('cora','pubmed','citeseer'):
 with np.load(base/'common_inputs'/(ds+'.npz'),allow_pickle=False) as z:
  assert set(z.files)=={'x','train','valid_pos','valid_neg'}
  arrays[ds]={k:hashlib.sha256(np.ascontiguousarray(z[k]).tobytes()).hexdigest() for k in z.files}
 ready=json.loads((base/'context_cache'/ds/'READY.json').read_text())
 for split in ('train','valid'):
  assert hashlib.sha256((base/'context_cache'/ds/(split+'.npz')).read_bytes()).hexdigest()==ready['summary'][split]['sha256']
 for seed in range(10):
  p=base/'training/NCNC'/ds/('seed_'+str(seed))/'D_CONTEXT/result.json';row=json.loads(p.read_text());assert row['state']=='COMPLETE' and row['epochs']==5
g=subprocess.check_output(['nvidia-smi','--query-gpu=utilization.gpu,memory.used,memory.total','--format=csv,noheader,nounits'],text=True).strip()
apps=subprocess.check_output(['nvidia-smi','--query-compute-apps=pid,process_name','--format=csv,noheader'],text=True).strip()
print(json.dumps(dict(remote_root=str(r.resolve()),sources_match=actual==expected,source_count=len(expected),arrays=arrays,gpu=g,compute_apps=apps,free_bytes=shutil.disk_usage(r).free,task_exists=(r/'TASK_NAME').exists(),baseline_validation_rows=30,cache_verified=True,remote_git_metadata=(r/'.git').exists())))
'''.replace('EXPECTED',repr(expected)).replace('TASK_NAME',HERE.name)
    audit=remote_python(client,source)
    audit['local_git_root']=subprocess.check_output(['git','rev-parse','--show-toplevel'],cwd=str(ROOT)).decode('utf8').strip()
    audit['local_git_commit']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=str(ROOT)).decode('ascii').strip()
    audit['canonical_validation_input_match']=audit['arrays']==baseline
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'WORKSPACE_VERIFICATION.json').write_text(json.dumps(audit,indent=2),encoding='utf8')
    assert pathlib.Path(audit['local_git_root']).resolve()==ROOT.resolve() and ROOT.name=='DCDLP-main'
    assert audit['remote_root']==REMOTE and audit['sources_match'] and audit['canonical_validation_input_match']
    assert not audit['task_exists'] and not audit['compute_apps'] and audit['free_bytes']>3*2**30
    files={p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in HERE.glob('*.py')}
    files['result/innovation3/MECHANISM_120_20261017/PROTOCOL.md']=hashlib.sha256((OUT/'PROTOCOL.md').read_bytes()).hexdigest()
    lock=dict(files=files,original_source_freeze_sha256=hashlib.sha256((ROOT/'result/PAPER_THREE_INNOVATIONS_FINAL_20261017/SOURCE_FREEZE.json').read_bytes()).hexdigest(),
              workspace='DCDLP-main',frozen_unix=time.time(),training_runs=120,test_access=False,new_split=False)
    (OUT/'SOURCE_FREEZE.json').write_text(json.dumps(lock,indent=2),encoding='utf8')
    s=client.open_sftp();s.mkdir(REMOTE+'/'+HERE.name);s.mkdir(REMOTE+'/result/innovation3/MECHANISM_120_20261017')
    for p in HERE.glob('*.py'):s.put(str(p),REMOTE+'/'+HERE.name+'/'+p.name)
    for p in OUT.glob('*'):
        if p.is_file():s.put(str(p),REMOTE+'/result/innovation3/MECHANISM_120_20261017/'+p.name)
    s.close()
    cmd='cd '+REMOTE+' && OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=8 nohup /home/ubuntu/anaconda3/envs/mei_env/bin/python -u '+HERE.name+'/controller.py > '+HERE.name+'/controller.log 2>&1 < /dev/null &'
    _,o,e=client.exec_command(cmd,timeout=15);assert o.channel.recv_exit_status()==0
    print(json.dumps(dict(launched=True,workspace_verified=True,original_sources_verified=audit['source_count'],
                         validation_inputs_and_caches_verified=True,planned_new_fits=120,reused_baselines=30,
                         new_test=False,free_gib=audit['free_bytes']/2**30)))


def fetch(client):
    source='''import pathlib,json,subprocess
r=pathlib.Path('/home/ubuntu/DCDLP-main');p=r/'TASK_NAME'
status=json.loads((p/'STATUS.json').read_text()) if (p/'STATUS.json').exists() else dict(state='STARTING')
jobs=status.get('jobs',[]);progress=[]
for f in p.glob('training/*/seed_*/*/progress.json'):
 d=json.loads(f.read_text());progress.append(dict(path=str(f.relative_to(p)),**d))
errors={}
for j in jobs:
 if j['state']=='FAILED':errors[j['arm']+'_'+j['dataset']]=pathlib.Path(j['log']).read_text()[-3000:]
if (p/'controller.log').exists() and 'Traceback' in (p/'controller.log').read_text():errors['controller']=(p/'controller.log').read_text()[-3500:]
g=subprocess.check_output(['nvidia-smi','--query-gpu=utilization.gpu,memory.used,memory.total','--format=csv,noheader,nounits'],text=True).strip()
print(json.dumps(dict(state=status.get('state'),completed=status.get('completed'),planned=120,pid=status.get('pid'),gpu=g,
 running=[j for j in jobs if j['state']=='RUNNING'],progress=progress,errors=errors,new_test_accessed=False,seconds=status.get('seconds'))))
'''.replace('TASK_NAME',HERE.name)
    state=remote_python(client,source);s=client.open_sftp();remote=REMOTE+'/result/innovation3/MECHANISM_120_20261017'
    for file in s.listdir_attr(remote):
        if file.filename.endswith(('.json','.md','.csv')):s.get(remote+'/'+file.filename,str(OUT/file.filename))
    s.close();(OUT/'LATEST_SERVER_STATUS.json').write_text(json.dumps(state,indent=2),encoding='utf8')
    print(json.dumps(state))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=('launch','fetch'));args=p.parse_args();client=connect()
    try:launch(client) if args.command=='launch' else fetch(client)
    finally:client.close()
