"""Verified SSH deployment; uses existing credential helper only for authentication."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TASK = HERE.name
REMOTE = '/home/ubuntu/DCDLP-main'
OUT = ROOT / 'result/innovation3/CONTEXT_CONTRAST_20261017'
sys.path.insert(0, str(ROOT / 'PAPER_REPRODUCIBILITY_REPLAY_20261017'))
from server_io import remote_python, connect


def launch(client):
    paths = ['pyproject.toml', 'PAPER_FAST_TRACK_20261016/host_reference.py',
             'HYPERGRAPH_RESEARCH/DSR_V32/scripts/run32.py',
             'HYPERGRAPH_RESEARCH/PBD_V30B/scripts/run30b.py',
             'HYPERGRAPH_RESEARCH/PAPER_SPRINT_01/scripts/sprint01.py']
    expected = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in paths}
    arrays = {}
    for ds in ('cora', 'pubmed', 'citeseer'):
        # Local archive contains prior results rather than all large input NPZs.
        # Verify server inputs against those frozen per-array fingerprints.
        record = ROOT/'PAPER_FAST_TRACK_20261016/host_reference/training'/ds/'seed_0/H/result.json'
        arrays[ds] = json.loads(record.read_text(encoding='utf8'))['input_hashes']
        assert set(arrays[ds]) == {'x', 'train', 'valid_pos', 'valid_neg'}
    script = '''import pathlib,hashlib,json,shutil,subprocess,numpy as np
r=pathlib.Path('/home/ubuntu/DCDLP-main')
expected=EXPECTED
actual={p:hashlib.sha256((r/p).read_bytes()).hexdigest() for p in expected}
arrays={}
for ds in ('cora','pubmed','citeseer'):
 with np.load(r/'PAPER_FAST_TRACK_20261016/common_inputs'/(ds+'.npz'),allow_pickle=False) as z:
  assert set(z.files)=={'x','train','valid_pos','valid_neg'}
  arrays[ds]={k:hashlib.sha256(np.ascontiguousarray(z[k]).tobytes()).hexdigest() for k in z.files}
 assert (r/'PAPER_FAST_TRACK_20261016/host_cache'/ds/'READY.json').is_file()
g=subprocess.check_output(['nvidia-smi','--query-gpu=utilization.gpu,memory.used,memory.total','--format=csv,noheader,nounits'],text=True).strip()
apps=subprocess.check_output(['nvidia-smi','--query-compute-apps=pid,process_name','--format=csv,noheader'],text=True).strip()
print(json.dumps(dict(remote_root=str(r.resolve()),source_hashes=actual,arrays=arrays,gpu=g,compute_apps=apps,free_bytes=shutil.disk_usage(r).free,task_exists=(r/'TASK_NAME').exists(),remote_git_metadata=(r/'.git').exists())))
'''.replace('EXPECTED', repr(expected)).replace('TASK_NAME', TASK)
    audit = remote_python(client, script)
    audit['local_git_root'] = subprocess.check_output(['git','rev-parse','--show-toplevel'], cwd=str(ROOT)).decode('utf8').strip()
    audit['local_git_commit'] = subprocess.check_output(['git','rev-parse','HEAD'], cwd=str(ROOT)).decode('ascii').strip()
    audit['source_hashes_match'] = audit['source_hashes'] == expected
    audit['logical_input_hashes_match'] = audit['arrays'] == arrays
    audit['input_hash_reference'] = 'existing locally archived FAST H result per-array fingerprints; large raw input archives are server-side'
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'WORKSPACE_VERIFICATION.json').write_text(json.dumps(audit, indent=2), encoding='utf8')
    assert Path(audit['local_git_root']).resolve() == ROOT.resolve() and ROOT.name == 'DCDLP-main'
    assert audit['remote_root'] == REMOTE and audit['source_hashes_match'] and audit['logical_input_hashes_match']
    assert not audit['task_exists'], 'EXISTING_TASK_NOT_OVERWRITTEN'
    assert audit['free_bytes'] > 3 * 2**30, 'INSUFFICIENT_DISK_RESERVE'
    assert not audit['compute_apps'], 'OTHER_GPU_JOB_ACTIVE'
    sftp = client.open_sftp()
    for path in (REMOTE+'/'+TASK, REMOTE+'/'+TASK+'/runtime'):
        sftp.mkdir(path)
    result_path = REMOTE+'/result/innovation3/CONTEXT_CONTRAST_20261017'
    sftp.mkdir(result_path)
    sftp.put(str(HERE/'experiment.py'), REMOTE+'/'+TASK+'/experiment.py')
    for name in ('PROTOCOL.md','NOVELTY_REVIEW.md','WORKSPACE_VERIFICATION.json'):
        sftp.put(str(OUT/name), result_path+'/'+name)
    local_sha = hashlib.sha256((HERE/'experiment.py').read_bytes()).hexdigest()
    remote_sha = hashlib.sha256(sftp.open(REMOTE+'/'+TASK+'/experiment.py').read()).hexdigest()
    assert local_sha == remote_sha
    sftp.close()
    command = ('cd '+REMOTE+' && OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=8 '
               'nohup /home/ubuntu/anaconda3/envs/mei_env/bin/python -u '+TASK+'/experiment.py supervise > '+TASK+'/runtime/controller.log 2>&1 < /dev/null &')
    _, stdout, stderr = client.exec_command(command, timeout=15)
    assert stdout.channel.recv_exit_status() == 0, stderr.read().decode()
    print(json.dumps(dict(launched=True, task=TASK, source_match=True, logical_input_match=True,
                         source_sha256=local_sha, initial_gpu=audit['gpu'], free_gib=audit['free_bytes']/2**30)))


def fetch(client):
    script = '''import json,pathlib,subprocess,hashlib
r=pathlib.Path('/home/ubuntu/DCDLP-main'); p=r/'TASK_NAME/runtime'
state=json.loads((p/'STATUS.json').read_text()) if (p/'STATUS.json').exists() else dict(state='STARTING')
g=subprocess.check_output(['nvidia-smi','--query-gpu=utilization.gpu,memory.used,memory.total','--format=csv,noheader,nounits'],text=True).strip()
progress=[]
for f in p.glob('*/host_reference/training/*/seed_*/H/progress.json'):
 d=json.loads(f.read_text()); progress.append(dict(path=str(f.relative_to(p)),state=d.get('state'),epoch=d.get('epoch'),loss=d.get('loss')))
logs={f.name:f.read_text()[-1600:] for f in p.glob('*.log') if f.name!='controller_prepare_failure.log' and ('Traceback' in f.read_text() or f.name=='controller.log')}
print(json.dumps(dict(status=state,gpu=g,progress=progress,errors=logs,source_sha256=hashlib.sha256((r/'TASK_NAME/experiment.py').read_bytes()).hexdigest())))
'''.replace('TASK_NAME', TASK)
    status = remote_python(client, script)
    sftp = client.open_sftp()
    directory = REMOTE+'/result/innovation3/CONTEXT_CONTRAST_20261017'
    for f in sftp.listdir_attr(directory):
        if f.filename.endswith(('.json','.md')):
            sftp.get(directory+'/'+f.filename, str(OUT/f.filename))
    sftp.close()
    (OUT/'LATEST_SERVER_STATUS.json').write_text(json.dumps(status, indent=2), encoding='utf8')
    print(json.dumps(dict(state=status['status'].get('state'), completed=status['status'].get('completed'),
                         jobs=status['status'].get('jobs', []), gpu=status['gpu'], progress=status['progress'],
                         errors=status['errors'])))


if __name__ == '__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=('launch','fetch'));args=p.parse_args()
    client=connect()
    try: launch(client) if args.command=='launch' else fetch(client)
    finally: client.close()
