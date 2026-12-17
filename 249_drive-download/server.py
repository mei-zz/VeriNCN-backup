"""Prepare without test access; authorize only after explicit user approval."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
REMOTE='/home/ubuntu/DCDLP-main'
TASK=HERE.name
OUT=Path('E:/Z/后续实验结果_20261018/22_FROZEN_FINAL_TEST_20261019')
ARCHIVE=Path('E:/Z/后续实验结果_20261018')
sys.path.insert(0,'E:/Z')
from v35a_ssh import connect


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def remote(client,source):
    i,o,e=client.exec_command('/home/ubuntu/anaconda3/envs/mei_env/bin/python -',timeout=60)
    i.write(source);i.channel.shutdown_write();out=o.read().decode();err=e.read().decode()
    assert o.channel.recv_exit_status()==0,err[-2500:]
    return json.loads(out)


def build_manifest():
    jobs=[]
    for ds in ('cora','pubmed','citeseer'):
        for seed in range(10):
            folder='17_L2_JOINT_OPTIMIZATION_20261019' if seed<3 else '18_L2_JOINT_CONFIRM_20261019'
            task='L2_JOINT_OPTIMIZATION_20261019' if seed<3 else 'L2_JOINT_CONFIRM_20261019'
            rel=Path('results')/ds/('seed_'+str(seed))/'CONTRAST_JOINT'
            source=ARCHIVE/folder/rel
            record=json.loads((source/'result.json').read_text())
            checkpoint=source/'final.pt';assert sha(checkpoint)==record['checkpoint_sha256']
            jobid='MAIN_'+ds+'_s'+str(seed)+'_e20'
            jobs.append(dict(id=jobid,method='MAIN',dataset=ds,seed=seed,epoch=20,local_checkpoint=str(checkpoint),
                remote_checkpoint='/dev/shm/DCDLP_FINAL_TEST_20261019/checkpoints/'+jobid+'.pt',checkpoint_sha256=record['checkpoint_sha256'],
                gate_norm=record['parameter_audit']['gate_norm'],validation_reference=REMOTE+'/'+task+'/'+rel.as_posix()+'/validation_scores_epoch20.npz',
                expected_validation_metrics=record['validation']))
        for seed in range(3):
            rel=Path('results')/ds/('seed_'+str(seed))/'ELPH'
            source=ARCHIVE/'21_ELPH_EXTERNAL_20261019'/rel
            record=json.loads((source/'result.json').read_text())
            for epoch in (20,100):
                ck=source/('epoch'+str(epoch)+'.pt.gz');assert sha(ck)==record['checkpoint_sha256'][str(epoch)]
                jobs.append(dict(id='ELPH_'+ds+'_s'+str(seed)+'_e'+str(epoch),method='ELPH',dataset=ds,seed=seed,epoch=epoch,
                    local_checkpoint=str(ck),remote_checkpoint=REMOTE+'/PAPER_ELPH_BASELINE_20261019/'+rel.as_posix()+'/'+ck.name,
                    checkpoint_sha256=record['checkpoint_sha256'][str(epoch)],
                    validation_reference=REMOTE+'/PAPER_ELPH_BASELINE_20261019/'+rel.as_posix()+'/validation_epoch'+str(epoch)+'.npz',
                    expected_validation_metrics=record['curve'][str(epoch)]['validation']))
    assert len(jobs)==48 and len({j['id'] for j in jobs})==48
    canonical=json.loads((ROOT/'HYPERGRAPH_RESEARCH/R_HSPE_BENCHMARK_V17_3/FROZEN_AUDIT.json').read_text())['datasets']
    metadata={ds:{k:v for k,v in row.items() if k in ('test_positive_hash','test_negative_hash','test_queries','test_negatives')} for ds,row in canonical.items()}
    assert all(x['test_negatives']==20 for x in metadata.values())
    return dict(task=TASK,date='2026-10-19',jobs=jobs,count=48,scope='MAIN30_ELPH18',canonical_test_metadata=metadata,
        no_training=True,no_tuning=True,test_reuse=True,requires_new_explicit_user_authorization=True)


def prepare(client):
    assert client.get_transport().getpeername()[0]=='10.16.126.245'
    assert subprocess.check_output(['git','rev-parse','--show-toplevel'],cwd=str(ROOT)).decode().strip().replace('\\','/')==ROOT.as_posix()
    OUT.mkdir(parents=True,exist_ok=True)
    m=build_manifest();p=HERE/'CHECKPOINT_MANIFEST.json';p.write_text(json.dumps(m,indent=2),encoding='utf8')
    expected={rel:sha(ROOT/rel) for rel in ('PAPER_THREE_INNOVATIONS_FINAL_20261017/common.py','HYPERGRAPH_RESEARCH/DSR_V32/scripts/run32.py',
        'PAPER_CONTEXT_CONTRAST_20261017/experiment.py','PAPER_ELPH_BASELINE_20261019/runner.py','PAPER_ELPH_BASELINE_20261019/config.json',
        'HYPERGRAPH_RESEARCH/R_HSPE_BENCHMARK_V17_3/FROZEN_AUDIT.json')}
    expected['TEST20_20261018/test20_common.py']=sha(HERE/'reference_code/test20_common.py')
    snapshot=remote(client,'''import pathlib,json,hashlib,subprocess,shutil
r=pathlib.Path('/home/ubuntu/DCDLP-main');expected=EXPECTED
print(json.dumps(dict(root=str(r.resolve()),source_match=all(hashlib.sha256((r/k).read_bytes()).hexdigest()==h for k,h in expected.items()),apps=subprocess.check_output(['nvidia-smi','--query-compute-apps=pid,process_name','--format=csv,noheader'],text=True).strip(),task_exists=(r/'PAPER_FROZEN_TEST_20261019').exists(),ram_free=shutil.disk_usage('/dev/shm').free,disk_free=shutil.disk_usage(r).free)))
'''.replace('EXPECTED',repr(expected)))
    assert snapshot['root']==REMOTE and snapshot['source_match'] and not snapshot['apps'] and not snapshot['task_exists']
    assert snapshot['ram_free']>1024*2**20 and snapshot['disk_free']>2*2**30+20*2**20
    expected.update({q.relative_to(ROOT).as_posix():sha(q) for q in (HERE/'runner.py',HERE/'controller.py',HERE/'PROTOCOL.md')})
    lock=dict(files=expected,manifest_sha256=sha(p),test_opened=False)
    (HERE/'SOURCE_FREEZE.json').write_text(json.dumps(lock,indent=2),encoding='utf8')
    remote(client,'''import pathlib,json
r=pathlib.Path('/home/ubuntu/DCDLP-main/PAPER_FROZEN_TEST_20261019');r.mkdir()
for name in ('logs','reports','results','validation_sanity'):(r/name).mkdir()
ram=pathlib.Path('/dev/shm/DCDLP_FINAL_TEST_20261019/checkpoints');ram.mkdir(parents=True)
print(json.dumps(dict(prepared=True,test_opened=False)))
''')
    sftp=client.open_sftp()
    for name in ('runner.py','controller.py','PROTOCOL.md','CHECKPOINT_MANIFEST.json','SOURCE_FREEZE.json'):
        sftp.put(str(HERE/name),REMOTE+'/'+TASK+'/'+name)
    for j in m['jobs']:
        if j['method']=='MAIN':sftp.put(j['local_checkpoint'],j['remote_checkpoint'])
    sftp.close()
    check=remote(client,'''import pathlib,json,hashlib
r=pathlib.Path('/home/ubuntu/DCDLP-main/PAPER_FROZEN_TEST_20261019');m=json.loads((r/'CHECKPOINT_MANIFEST.json').read_text())
assert all(hashlib.sha256(pathlib.Path(j['remote_checkpoint']).read_bytes()).hexdigest()==j['checkpoint_sha256'] for j in m['jobs'])
(r/'STATUS.json').write_text(json.dumps(dict(state='PREPARED_AWAITING_AUTHORIZATION',planned=48,test_opened=False)))
print(json.dumps(dict(checkpoints_ready=48,authorization_exists=(r/'AUTHORIZATION.json').exists(),test_opened=False)))
''')
    for name in ('PROTOCOL.md','CHECKPOINT_MANIFEST.json','SOURCE_FREEZE.json','runner.py','controller.py','server.py'):
        import shutil
        shutil.copy2(str(HERE/name),str(OUT/name))
    (OUT/'PREPARATION.json').write_text(json.dumps(dict(workspace=snapshot,prepared=check),indent=2),encoding='utf8')
    print(json.dumps(check))


def validation(client):
    # Two implementation checks on already-public validation arrays, never TEST.
    result=remote(client,'''import pathlib,subprocess,json
r=pathlib.Path('/home/ubuntu/DCDLP-main/PAPER_FROZEN_TEST_20261019');rows=[]
assert not (r/'AUTHORIZATION.json').exists(),'Use this preauthorization command only before test opens'
for job in ('MAIN_cora_s0_e20','ELPH_cora_s0_e20'):
 with (r/'logs'/('validation_'+job+'.log')).open('w') as handle:
  proc=subprocess.run(['/home/ubuntu/anaconda3/envs/mei_env/bin/python','-u',str(r/'runner.py'),'score','--mode','validation','--job',job],stdout=handle,stderr=subprocess.STDOUT)
 assert proc.returncode==0,'VALIDATION_LOAD_FAILED '+job
 rows.append(json.loads((r/'validation_sanity/cora'/job/'result.json').read_text()))
print(json.dumps(dict(state='PASS',checks=rows,test_opened=False)))
''')
    (OUT/'VALIDATION_LOADING_CHECK.json').write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps(result))


def authorize(client,approval_file):
    assert approval_file,'Explicit user approval file is required; do not infer from old authorizations'
    content=Path(approval_file).read_text(encoding='utf-8-sig');assert content.strip()
    m=json.loads((HERE/'CHECKPOINT_MANIFEST.json').read_text())
    authorization=dict(scope='FROZEN_48_CHECKPOINTS_ONCE',count=48,job_ids=[j['id'] for j in m['jobs']],
        manifest_sha256=sha(HERE/'CHECKPOINT_MANIFEST.json'),test_driven_tuning=False,user_approval=content)
    result=remote(client,'''import pathlib,json,subprocess,os
r=pathlib.Path('/home/ubuntu/DCDLP-main/PAPER_FROZEN_TEST_20261019');a=APPROVAL
assert not (r/'AUTHORIZATION.json').exists(),'Authorization already exists; inspect status/resume rather than reopen'
(r/'AUTHORIZATION.json').write_text(json.dumps(a,indent=2))
log=open(r/'controller.log','ab',buffering=0)
env=os.environ.copy();env.update(OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',NUMBA_NUM_THREADS='4',PYTHONUNBUFFERED='1')
p=subprocess.Popen(['/home/ubuntu/anaconda3/envs/mei_env/bin/python','-u',str(r/'controller.py')],cwd=str(r.parent),env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
(r/'controller.pid').write_text(str(p.pid));print(json.dumps(dict(launched=True,pid=p.pid,planned=48)))
'''.replace('APPROVAL',repr(authorization)))
    (OUT/'AUTHORIZATION.json').write_text(json.dumps(authorization,indent=2),encoding='utf8');print(json.dumps(result))


def status(client):
    result=remote(client,'''import pathlib,json,subprocess
r=pathlib.Path('/home/ubuntu/DCDLP-main/PAPER_FROZEN_TEST_20261019')
print(json.dumps(dict(status=json.loads((r/'STATUS.json').read_text()),authorization_exists=(r/'AUTHORIZATION.json').exists(),gpu=subprocess.check_output(['nvidia-smi','--query-gpu=utilization.gpu,memory.used,memory.total','--format=csv,noheader,nounits'],text=True).strip(),errors={p.name:p.read_text(errors='replace')[-2000:] for p in (r/'logs').glob('*.log') if 'Traceback' in p.read_text(errors='replace')},controller_tail=(r/'controller.log').read_text(errors='replace')[-1500:])))
''')
    (OUT/'LATEST_SERVER_STATUS.json').write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps(result))


def fetch(client):
    import stat
    sftp=client.open_sftp()
    def walk(source,dest):
        dest.mkdir(parents=True,exist_ok=True)
        for info in sftp.listdir_attr(source):
            name=source+'/'+info.filename
            if stat.S_ISDIR(info.st_mode):walk(name,dest/info.filename)
            elif stat.S_ISREG(info.st_mode):sftp.get(name,str(dest/info.filename))
    walk(REMOTE+'/'+TASK,OUT);sftp.close()
    print(json.dumps(dict(archive=str(OUT),files=sum(p.is_file() for p in OUT.rglob('*')))))


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('command',choices=('prepare','validation','authorize','status','fetch'));ap.add_argument('--approval-file');args=ap.parse_args()
    c=connect()
    try:
        if args.command=='prepare':prepare(c)
        elif args.command=='validation':validation(c)
        elif args.command=='authorize':authorize(c,args.approval_file)
        elif args.command=='status':status(c)
        else:fetch(c)
    finally:c.close()
