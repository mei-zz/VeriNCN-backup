# coding: utf-8
from pathlib import Path
import concurrent.futures,ipaddress,json,paramiko,base64,time
from fourway_remote import entries
OUT=Path('E:/Z/后续实验结果_20261018/64_FIXED_MODEL_CONVERGENCE_20261025');OUT.mkdir(parents=True,exist_ok=True)
def connect(index):
    e=entries()[index-1];ip=ipaddress.ip_address(e['host'])
    if str(ip).split('.')[-1]=='245':raise RuntimeError('Forbidden .245: refused before SSH')
    assert str(ip).split('.')[-1] in ('66','78','250')
    c=paramiko.SSHClient();c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect(e['host'],username=e['user'],password=e['password'],timeout=20,auth_timeout=20,look_for_keys=False,allow_agent=False);return c
def remote(index,code,python='python3',timeout=120):
    c=connect(index)
    try:
        b=base64.b64encode(code.encode()).decode();_,o,e=c.exec_command(python+' -c "import base64;exec(base64.b64decode(\''+b+'\'))"',timeout=timeout)
        s=o.read().decode('utf8','replace');error=e.read().decode('utf8','replace');rc=o.channel.recv_exit_status();return dict(server=index,suffix=entries()[index-1]['host'].split('.')[-1],exit=rc,stdout=s,stderr=error)
    finally:c.close()
CODE=r'''
from pathlib import Path
import json,subprocess,shutil,os
R=Path.home()/'DCDLP-main';assert R.is_dir() and R.name=='DCDLP-main'
mem={l.split(':')[0]:l.split(':')[1].strip() for l in Path('/proc/meminfo').read_text().splitlines() if l.startswith(('MemTotal:','MemAvailable:'))}
o=dict(root=str(R),gpu=subprocess.check_output(['nvidia-smi','--query-gpu=name,memory.total,memory.used,utilization.gpu','--format=csv,noheader']).decode().strip(),gpu_processes=subprocess.check_output(['nvidia-smi','--query-compute-apps=pid,process_name,used_memory','--format=csv,noheader']).decode().strip(),cpu_count=os.cpu_count(),memory=mem,disk_free_gib=shutil.disk_usage(R).free/2**30,shm_free_gib=shutil.disk_usage('/dev/shm').free/2**30,paths={},matches=[])
for rel in ['L2_JOINT_OPTIMIZATION_20261019/cache','L2_COMPONENT_ABLATION_20261019/results','I1_ATTRIBUTION_20261018','PAPER_THREE_INNOVATIONS_FINAL_20261017/common_inputs','PAPER_THREE_INNOVATIONS_FINAL_20261017/common_features','PAPER_OGBL_COLLAB_20261019/cache','PAPER_OGBL_COLLAB_20261019/results','SOC_ATTRIBUTION100_20261020','PAPER_FAST_TRACK_20261016','HYPERGRAPH_RESEARCH/PBD_V30B/sealed_inputs','PAPER_EXTERNAL_ACTOR_20261017','L3_COALITION_COVERAGE_20261023/p100_runtime']:
 p=R/rel;o['paths'][rel]=[q.name for q in p.iterdir()][:24] if p.is_dir() else None
for experiment in ['L2_JOINT_OPTIMIZATION_20261019','L2_COMPONENT_ABLATION_20261019','I1_ATTRIBUTION_20261018','PAPER_THREE_INNOVATIONS_FINAL_20261017','PAPER_OGBL_COLLAB_20261019','PAPER_CONTEXT_CONTRAST_20261017']:
 p=R/experiment
 if not p.is_dir():continue
 for folder,dirs,files in os.walk(str(p)):
  rel=Path(folder).relative_to(p);dirs[:]=[d for d in dirs if len(rel.parts)<6 and d not in ['vendor','third_party','test','tests','__pycache__']]
  for name in files:
   if name in ['result.json','READY.json','INPUT_READY.json','PROPOSED_READY.json'] or name.startswith('validation'):
    o['matches'].append(str((Path(folder)/name).relative_to(R)))
print(json.dumps(o))
'''
if __name__=='__main__':
    blocked=[i+1 for i,e in enumerate(entries()) if e['host'].split('.')[-1]=='245'];assert len(blocked)==1
    try:connect(blocked[0])
    except RuntimeError:pass
    else:raise AssertionError('Guard failed')
    with concurrent.futures.ThreadPoolExecutor(3) as p:raw=list(p.map(lambda i:remote(i,CODE),[1,3,4]))
    parsed=[]
    for r in raw:
        assert r['exit']==0,r['stderr'];j=json.loads(r['stdout']);j['server_index']=r['server'];j['server_suffix']=r['suffix'];parsed.append(j)
    with (OUT/'ALLOWED_SERVER_INVENTORY.json').open('x',encoding='utf8') as f:json.dump(parsed,f,indent=2)
    for j in parsed:print(json.dumps({k:v for k,v in j.items() if k not in ['matches','paths']}))
