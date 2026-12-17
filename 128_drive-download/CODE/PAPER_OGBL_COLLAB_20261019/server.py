"""Silent designated-server deployment/status. No credentials in outputs."""
import sys,json,hashlib,subprocess,ast,shutil
from pathlib import Path
sys.path.insert(0,'E:/Z')
from v35a_ssh import connect
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;REMOTE='/home/ubuntu/DCDLP-main';ARCH=Path('E:/Z/后续实验结果_20261018/23_OGBL_COLLAB_20261019')
def py(c,source,timeout=120):
    i,o,e=c.exec_command('/home/ubuntu/anaconda3/envs/mei_env/bin/python -',timeout=timeout);i.write(source);i.channel.shutdown_write();out=o.read().decode();err=e.read().decode();assert o.channel.recv_exit_status()==0,err[-3000:];return json.loads(out)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def deploy(c):
    assert ROOT.name=='DCDLP-main' and subprocess.check_output(['git','rev-parse','--show-toplevel'],cwd=str(ROOT)).decode().strip().replace('\\','/')==ROOT.as_posix()
    audit=json.loads(Path('E:/Z/ogbl_collab_preflight.json').read_text());assert audit['source_match']
    # Copy exact frozen function/kernel, without importing old task side effects.
    old=ROOT/'AUTONOMOUS_INNOVATION_3/03_EXPERIMENTS/V34A/local_preflight_snapshot/experiment/v34a.py';txt=old.read_text(encoding='utf-8-sig');tree=ast.parse(txt);node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='make_graph_tokens');(HERE/'frozen_make_graph_tokens.py').write_text('\n'.join(txt.splitlines()[node.lineno-1:node.end_lineno])+'\n',encoding='utf8') if hasattr(node,'end_lineno') else (HERE/'frozen_make_graph_tokens.py').write_text(txt[txt.index('def make_graph_tokens('):txt.index('\ndef source_rank_tokens(')],encoding='utf8')
    shutil.copy2(str(ROOT/'HYPERGRAPH_RESEARCH/HDP2_V27/scripts/hdp_kernel.py'),str(HERE/'frozen_graph_kernel.py'))
    expected=audit['hashes'];snap=py(c,"""import pathlib,json,hashlib,shutil,subprocess
r=pathlib.Path('/home/ubuntu/DCDLP-main');expected=EXPECTED
assert r.name=='DCDLP-main' and (r/'src/dcdlp').is_dir()
print(json.dumps(dict(root=str(r.resolve()),source_match=all(hashlib.sha256((r/k).read_bytes()).hexdigest()==v for k,v in expected.items()),disk_free=shutil.disk_usage(r).free,gpu=subprocess.getoutput('nvidia-smi --query-compute-apps=pid,process_name --format=csv,noheader'))))
""".replace('EXPECTED',repr(expected)))
    assert snap['source_match'];ARCH.mkdir(parents=True,exist_ok=True)
    lock=dict(workspace='DCDLP-main',local_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=str(ROOT)).decode().strip(),remote_git_commit=None,remote_difference='Runtime deployment has no .git; scoped shared source hashes match; no existing source overwritten',remote_path=REMOTE,source_files={p.name:sha(p) for p in HERE.glob('*.py')},protocol_sha256=sha(HERE/'PROTOCOL.md'),dataset_zip_sha256=sha(HERE/'downloads/collab.zip'),shared_hashes=expected,preflight=snap,test_opened=False)
    (HERE/'SOURCE_FREEZE.json').write_text(json.dumps(lock,indent=2),encoding='utf8');s=c.open_sftp();remote=REMOTE+'/'+HERE.name
    for folder in ['logs','reports','cache','results','downloads','third_party','third_party/Link-MoE']:
        try:s.mkdir(remote+'/'+folder)
        except IOError:pass
    for p in list(HERE.glob('*.py'))+[HERE/'PROTOCOL.md',HERE/'SOURCE_FREEZE.json',HERE/'ASSETS.json']:
        s.put(str(p),remote+'/'+p.name);shutil.copy2(str(p),str(ARCH/p.name))
    for p in (HERE/'third_party/Link-MoE').glob('*'):
        if p.is_file():s.put(str(p),remote+'/third_party/Link-MoE/'+p.name)
    print('CODE_STAGED',flush=True)
    if py(c,"import pathlib,json;p=pathlib.Path('"+remote+"/downloads/collab.zip');print(json.dumps(p.exists() and p.stat().st_size==121625147))") is not True:s.put(str(HERE/'downloads/collab.zip'),remote+'/downloads/collab.zip')
    s.close()
    r=py(c,"""import pathlib,json,zipfile,hashlib
r=pathlib.Path('REMOTE');p=r/'downloads/collab.zip';assert hashlib.sha256(p.read_bytes()).hexdigest()=='SHA'
with zipfile.ZipFile(p) as z:
 assert all('..' not in pathlib.PurePosixPath(q.filename).parts for q in z.infolist());z.extractall(r/'data')
print(json.dumps(dict(state='DEPLOYED',zip_bytes=p.stat().st_size,test_deserialized=False)))
""".replace('REMOTE',remote).replace('SHA',lock['dataset_zip_sha256']))
    (ARCH/'WORKSPACE_AND_DEPLOY.json').write_text(json.dumps(lock,indent=2),encoding='utf8');print(json.dumps(r))
def launch(c):
    r=py(c,"""import pathlib,subprocess,os,json,hashlib
r=pathlib.Path('REMOTE');lock=json.loads((r/'SOURCE_FREEZE.json').read_text())
assert all(hashlib.sha256((r/p).read_bytes()).hexdigest()==v for p,v in lock['source_files'].items() if p!='server.py')
if (r/'controller.pid').exists():
 try:os.kill(int((r/'controller.pid').read_text()),0);raise RuntimeError('Controller already alive; do not duplicate')
 except ProcessLookupError:pass
log=open(r/'controller.log','ab',buffering=0);p=subprocess.Popen(['/home/ubuntu/anaconda3/envs/mei_env/bin/python','-u',str(r/'controller.py')],cwd=str(r.parent),stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True,close_fds=True)
(r/'controller.pid').write_text(str(p.pid));print(json.dumps(dict(pid=p.pid,detached=True,task=str(r),test_opened=False)))
""".replace('REMOTE',REMOTE+'/'+HERE.name));(ARCH/'LAUNCH.json').write_text(json.dumps(r,indent=2));print(json.dumps(r))
def status(c):
    r=py(c,"""import pathlib,json,subprocess,os,shutil
r=pathlib.Path('REMOTE');names=['STATUS.json','cache/INPUT_READY.json','cache/proposed_progress.json','cache/buddy_progress.json','reports/SANITY.json','reports/NCNC_SMOKE.json','reports/FEATURE_SCALE_PILOT.json']
out={name:json.loads((r/name).read_text()) for name in names if (r/name).is_file()}
out['progress']={str(p.relative_to(r)):json.loads(p.read_text()) for p in r.glob('results/*/*/progress.json')}
out['gpu']=subprocess.getoutput('nvidia-smi --query-gpu=utilization.gpu,memory.used,memory.total --format=csv,noheader,nounits');out['free_bytes']=shutil.disk_usage(r).free
out['tails']={p.name:p.read_text(errors='replace')[-1800:] for p in (r/'logs').glob('*.log')};print(json.dumps(out))
""".replace('REMOTE',REMOTE+'/'+HERE.name));ARCH.mkdir(exist_ok=True,parents=True);(ARCH/'LATEST_SERVER_STATUS.json').write_text(json.dumps(r,indent=2));print(json.dumps(r))
if __name__=='__main__':
    c=connect();assert c.get_transport().getpeername()[0]=='10.16.126.245'
    try:dict(deploy=deploy,launch=launch,status=status)[sys.argv[1]](c)
    finally:c.close()
