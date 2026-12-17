from pathlib import Path
import json,concurrent.futures
from fourway_remote import run
B=Path('E:/Z/后续实验结果_20261018/60_L3_CLEAN_RANK_PRESERVATION_20261025');hosts=json.loads((B/'ASSIGNMENTS.json').read_text(encoding='utf-8'))
def inspect(i):
 d=hosts[i-1]
 code=r'''import pathlib,json,subprocess
H=pathlib.Path(TASK);out={}
for name in ['STATUS60.json','ERROR60.json']:
 if (H/name).exists():out[name]=json.loads((H/name).read_text())
for p in H.glob('preflight/*/*.json'):out[str(p.relative_to(H))]=json.loads(p.read_text())
out['results']=[json.loads(p.read_text()) for p in H.glob('results/*/*/*/result.json')]
out['progress']=[json.loads(p.read_text()) for p in H.glob('results/*/*/*/progress.json')]
if (H/'preflight60.log').exists():out['preflight_log_tail']=(H/'preflight60.log').read_text()[-2400:]
out['gpu']=subprocess.run(['nvidia-smi','--query-gpu=name,memory.used,utilization.gpu','--format=csv,noheader'],stdout=subprocess.PIPE).stdout.decode();print(json.dumps(out))
'''.replace('TASK',repr(d['task']))
 result=run(i,code);return dict(server=i,exit=result['exit'],data=json.loads(result['stdout']) if result['exit']==0 else result)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(4) as p:results=list(p.map(inspect,range(1,5)))
 (B/'LATEST_STATUS.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
 for r in results:
  data=r['data'];pf={k:v for k,v in data.items() if k.startswith('preflight/')};print(json.dumps(dict(server=r['server'],state=data.get('STATUS60.json',{}).get('state'),gpu=data.get('gpu'),preflight={k:{tag:v[tag] for tag in ['state','source_replay_max_error','one_update_param_errors','peak_gpu_mib','seconds']} for k,v in pf.items()},preflight_log_tail=data.get('preflight_log_tail') if not pf else 'historical preflight logs retained',error=data.get('ERROR60.json'),completed=len(data.get('results',[])),progress=data.get('progress',[]))))
