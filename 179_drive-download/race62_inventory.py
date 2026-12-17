# coding: utf-8
"""Read-only RACE precheck transport. Never connects to the forbidden server."""
from pathlib import Path
import json, time, base64, concurrent.futures, ipaddress
import fourway_remote

BASE = Path('E:/Z/后续实验结果_20261018/62_RACE_L3_COMPLEMENTARITY_PRECHECK_20261025')
BASE.mkdir(parents=True, exist_ok=True)
def guarded_connect(index):
    entry = fourway_remote.entries()[index-1]
    address = ipaddress.ip_address(entry['host'])
    if address.version != 4 or int(str(address).split('.')[-1]) == 245:
        raise RuntimeError('FORBIDDEN_SERVER: connection refused before SSH construction')
    if str(address).split('.')[-1] not in ('66','78','250'):
        raise RuntimeError('Unknown server: refused')
    return fourway_remote.connect(index)

CODE = r'''
from pathlib import Path
import json, subprocess, os, hashlib
R=Path.home()/'DCDLP-main'
assert R.name=='DCDLP-main' and R.is_dir(), 'WORKSPACE_MISMATCH'
o={'workspace':str(R),'home':str(Path.home()),'test_opened':False}
if (R/'.git').exists():
    o['git_root']=subprocess.check_output(['git','rev-parse','--show-toplevel'],cwd=str(R)).decode().strip()
    assert Path(o['git_root']).name=='DCDLP-main'
    o['git_head']=subprocess.check_output(['git','rev-parse','HEAD'],cwd=str(R)).decode().strip()
else:
    o['git_root']=None;o['git_head']=None;o['deployment_copy_not_git_checkout']=True
o['source_hashes']={}
for name in ['PAPER_CONTEXT_CONTRAST_20261017/experiment.py','L2_JOINT_OPTIMIZATION_20261019/runner.py','PAPER_OGBL_COLLAB_20261019/features.py']:
    q=R/name;o['source_hashes'][name]=hashlib.sha256(q.read_bytes()).hexdigest() if q.is_file() else None
o['typed_named_paths']=[];o['oof_named_paths']=[]
for folder,dirs,files in os.walk(str(R)):
    rel=Path(folder).relative_to(R)
    dirs[:]=[d for d in dirs if not d.startswith('.') and d not in ['__pycache__','vendor','site-packages','node_modules','test','tests'] and len(rel.parts)<6]
    for name in dirs+files:
        low=name.lower()
        if any(w in low for w in ['lastfm','movielens','hgb','heterogene','sorn','race_l3']):o['typed_named_paths'].append(str((Path(folder)/name).relative_to(R)))
        if 'oof' in low and len(o['oof_named_paths'])<120:o['oof_named_paths'].append(str((Path(folder)/name).relative_to(R)))
o['inputs']={}
paths=['HYPERGRAPH_RESEARCH/PBD_V30B/sealed_inputs/cora.npz','HYPERGRAPH_RESEARCH/PBD_V30B/sealed_inputs/pubmed.npz','PAPER_THREE_INNOVATIONS_FINAL_20261017/common_inputs/citeseer.npz']
paths+=['PAPER_OGBL_COLLAB_20261019/cache/'+n+'.npy' for n in ['x','train','valid_pos','valid_neg']]
for p in paths:
    q=R/p;o['inputs'][p]=q.stat().st_size if q.is_file() else None
o['python']=[str(p) for p in [Path.home()/'anaconda3/envs/mei_env/bin/python',Path.home()/'miniconda3/envs/mei_env/bin/python'] if p.exists()]
o['gpu_status']=subprocess.check_output(['nvidia-smi','--query-gpu=name,memory.used,memory.total,utilization.gpu','--format=csv,noheader']).decode().strip()
print(json.dumps(o))
'''
def inspect_one(index):
    started=time.time();c=guarded_connect(index)
    try:
        b=base64.b64encode(CODE.encode()).decode()
        _,out,err=c.exec_command('python3 -c "import base64;exec(base64.b64decode(\''+b+'\'))"',timeout=90)
        raw=out.read().decode();error=err.read().decode();rc=out.channel.recv_exit_status()
        return dict(server_suffix=fourway_remote.entries()[index-1]['host'].split('.')[-1],rc=rc,seconds=time.time()-started,result=json.loads(raw) if rc==0 else None,error=error)
    finally:c.close()

if __name__=='__main__':
    entries=fourway_remote.entries()
    inventory=[dict(index=i+1,suffix=e['host'].split('.')[-1],allowed=e['host'].split('.')[-1]!='245') for i,e in enumerate(entries)]
    # Exercise the denial branch without opening a connection.
    blocked=[i+1 for i,e in enumerate(entries) if e['host'].split('.')[-1]=='245']
    assert len(blocked)==1
    try:guarded_connect(blocked[0])
    except RuntimeError:pass
    else:raise AssertionError('Forbidden-host guard failed')
    ids=[r['index'] for r in inventory if r['allowed']]
    with concurrent.futures.ThreadPoolExecutor(3) as p:results=list(p.map(inspect_one,ids))
    report=dict(server_inventory=inventory,forbidden_guard_exercised=True,forbidden_connections=0,servers=results)
    target=BASE/'ALLOWED_SERVER_READ_ONLY_INVENTORY_ATTEMPT02.json'
    with target.open('x',encoding='utf8') as f:f.write(json.dumps(report,ensure_ascii=False,indent=2))
    for r in results:print(json.dumps(r,ensure_ascii=False))
