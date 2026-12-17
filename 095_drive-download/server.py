"""Source/data identity verification and detached publication-campaign I/O."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;REMOTE='/home/ubuntu/DCDLP-main';OUT=ROOT/'result'/HERE.name
sys.path.insert(0,str(ROOT/'PAPER_REPRODUCIBILITY_REPLAY_20261017'))
from server_io import remote_python,connect


def launch(client):
    old_sources=['pyproject.toml','HYPERGRAPH_RESEARCH/PAPER_FINAL_EXPERIMENTS/scripts/campaign.py',
      'HYPERGRAPH_RESEARCH/DSR_V32/scripts/run32.py','HYPERGRAPH_RESEARCH/PBD_V30B/scripts/run30b.py',
      'HYPERGRAPH_RESEARCH/PAPER_SPRINT_01/scripts/sprint01.py',
      'HYPERGRAPH_RESEARCH/R_HSPE_STRONG_BACKBONE_V17_4/scripts/strong174.py',
      'PAPER_CONTEXT_CONTRAST_20261017/experiment.py','PAPER_FAST_TRACK_20261016/lpformer/run.py',
      'PAPER_FAST_TRACK_20261016/lpformer/compatibility.py']
    old_sources += [p.relative_to(ROOT).as_posix() for p in (ROOT/'PAPER_FAST_TRACK_20261016/lpformer/third_party/LPFormer_official/src').rglob('*.py')]
    expected={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in old_sources}
    with (ROOT/'result/PAPER_FINAL_EXPERIMENTS/MASTER_EXPERIMENT_LEDGER.csv').open(encoding='utf-8-sig',newline='') as f:ledger=list(csv.DictReader(f))
    arrays={ds:json.loads(next(r for r in ledger if r['phase']=='FINAL' and r['dataset']==ds and r['seed']=='0' and r['variant']=='B0')['input_hashes']) for ds in ('cora','pubmed','citeseer')}
    script='''import pathlib,json,hashlib,shutil,subprocess,numpy as np
r=pathlib.Path('/home/ubuntu/DCDLP-main');old=r/'result/PAPER_FINAL_EXPERIMENTS/runtime/dsr32'
expected=EXPECTED
actual={p:hashlib.sha256((r/p).read_bytes()).hexdigest() for p in expected}
arrays={};sizes={}
def array_hash(value):
 value=np.ascontiguousarray(value);h=hashlib.sha256();h.update(str(value.dtype).encode('ascii'));h.update(json.dumps(value.shape).encode('ascii'));h.update(value.tobytes());return h.hexdigest()
for ds in ('cora','pubmed','citeseer'):
 source=old/'sealed_inputs/citeseer.npz' if ds=='citeseer' else r/'HYPERGRAPH_RESEARCH/PBD_V30B/sealed_inputs'/(ds+'.npz')
 with np.load(source,allow_pickle=False) as z:
  arrays[ds]={k:array_hash(z[k]) for k in ('x','train','valid_pos','valid_neg')}
  sizes[ds]=dict(nodes=len(z['x']),train=len(z['train']),validation=len(z['valid_pos']),feature_dim=z['x'].shape[1])
 ready=json.loads((old/'data/FINAL'/ds/'READY.json').read_text());assert ready['seeds']==list(range(10))
 for phase in ('FINAL','TEST'):
  for kind in ('data','features','router_features'):assert (old/kind/phase/ds/'READY.json').is_file()
apps=subprocess.check_output(['nvidia-smi','--query-compute-apps=pid,process_name','--format=csv,noheader'],text=True).strip()
g=subprocess.check_output(['nvidia-smi','--query-gpu=utilization.gpu,memory.used,memory.total','--format=csv,noheader,nounits'],text=True).strip()
print(json.dumps(dict(remote_root=str(r.resolve()),sources=actual,arrays=arrays,sizes=sizes,compute_apps=apps,gpu=g,free_bytes=shutil.disk_usage(r).free,task_exists=(r/'TASK_NAME').exists(),remote_git_metadata=(r/'.git').exists())))
'''.replace('EXPECTED',repr(expected)).replace('TASK_NAME',HERE.name)
    audit=remote_python(client,script)
    audit['local_git_root']=subprocess.check_output(['git','rev-parse','--show-toplevel'],cwd=str(ROOT)).decode('utf8').strip()
    audit['local_git_commit']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=str(ROOT)).decode('ascii').strip()
    audit.update(sources_match=audit['sources']==expected,canonical_input_hashes_match=audit['arrays']==arrays,input_reference='locally archived original publication ledger; no new split')
    OUT.mkdir(parents=True,exist_ok=True);(OUT/'WORKSPACE_VERIFICATION.json').write_text(json.dumps(audit,indent=2),encoding='utf8')
    assert Path(audit['local_git_root']).resolve()==ROOT.resolve() and ROOT.name=='DCDLP-main'
    assert audit['remote_root']==REMOTE and audit['sources_match'] and audit['canonical_input_hashes_match']
    assert not audit['task_exists'] and not audit['compute_apps']
    assert audit['free_bytes']>6*2**30,'INSUFFICIENT_INITIAL_SPACE_REQUIRES_BACKUP_BEFORE_LAUNCH'
    files=dict(expected)
    for p in HERE.glob('*.py'):files[p.relative_to(ROOT).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
    files[(HERE/'protocol.json').relative_to(ROOT).as_posix()]=hashlib.sha256((HERE/'protocol.json').read_bytes()).hexdigest()
    lock=dict(files=files,protocol_sha256=files[(HERE/'protocol.json').relative_to(ROOT).as_posix()],
              frozen_at_unix=time.time(),canonical_inputs=arrays,workspace='DCDLP-main',test_authorization='explicit user reply2026-10-17',new_split=False)
    (OUT/'SOURCE_FREEZE.json').write_text(json.dumps(lock,indent=2),encoding='utf8')
    s=client.open_sftp();s.mkdir(REMOTE+'/'+HERE.name);s.mkdir(REMOTE+'/result/'+HERE.name)
    for p in list(HERE.glob('*.py'))+[HERE/'protocol.json']:s.put(str(p),REMOTE+'/'+HERE.name+'/'+p.name)
    for p in OUT.iterdir():
        if p.is_file():s.put(str(p),REMOTE+'/result/'+HERE.name+'/'+p.name)
    s.close()
    command='cd '+REMOTE+' && OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=8 nohup /home/ubuntu/anaconda3/envs/mei_env/bin/python -u '+HERE.name+'/supervise.py > '+HERE.name+'/controller.log 2>&1 < /dev/null &'
    _,stdout,stderr=client.exec_command(command,timeout=15);assert stdout.channel.recv_exit_status()==0
    print(json.dumps(dict(launched=True,workspace_verified=True,sources_verified=len(expected),existing_splits_verified=True,
                         host_runs=600,external_runs=30,planned_test_scores=510,free_gib=audit['free_bytes']/2**30)))


def fetch(client):
    script='''import json,pathlib,subprocess
r=pathlib.Path('/home/ubuntu/DCDLP-main');p=r/'TASK_NAME';status=json.loads((p/'STATUS.json').read_text()) if (p/'STATUS.json').exists() else dict(state='STARTING')
jobs=status.get('jobs',[]);running=[j for j in jobs if j['state']=='RUNNING'];failed=[j for j in jobs if j['state']=='FAILED']
g=subprocess.check_output(['nvidia-smi','--query-gpu=utilization.gpu,memory.used,memory.total','--format=csv,noheader,nounits'],text=True).strip()
progress=[]
for f in p.glob('training/*/*/seed_*/*/progress.json'):
 d=json.loads(f.read_text());progress.append(dict(path=str(f.relative_to(p)),**d))
errors={}
for j in failed:
 f=pathlib.Path(j['log']);errors[j['id']]=f.read_text()[-3000:]
if (p/'controller.log').exists() and 'Traceback' in (p/'controller.log').read_text():errors['controller']=(p/'controller.log').read_text()[-3500:]
print(json.dumps(dict(state=status.get('state'),stage=status.get('stage'),completed=status.get('completed'),planned=status.get('planned'),test_opened=status.get('test_opened'),gpu=g,running=running,failed=failed,progress=progress,errors=errors,pid=status.get('pid'))))
'''.replace('TASK_NAME',HERE.name)
    info=remote_python(client,script);s=client.open_sftp()
    for entry in s.listdir_attr(REMOTE+'/result/'+HERE.name):
        if entry.filename.endswith(('.json','.md')):s.get(REMOTE+'/result/'+HERE.name+'/'+entry.filename,str(OUT/entry.filename))
    s.close();(OUT/'LATEST_SERVER_STATUS.json').write_text(json.dumps(info,indent=2),encoding='utf8')
    print(json.dumps(info))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=('launch','fetch'));args=p.parse_args();client=connect()
    try:launch(client) if args.command=='launch' else fetch(client)
    finally:client.close()
