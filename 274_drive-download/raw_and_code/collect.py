"""Fetch current pipeline/report state without changing the frozen experiment code."""
import json,shutil
from pathlib import Path
from remote import connect,remote_python,ROOT,HERE,OUT
c=connect()
try:
    state=remote_python(c,"""import pathlib,json,time,subprocess
r=pathlib.Path('/home/ubuntu/DCDLP-main');p=r/'PAPER_BUDDY_BASELINE_20261018'
def read(q):return json.loads(q.read_text()) if q.exists() else None
status=read(p/'STATUS.json');test=read(p/'TEST_STATUS.json');progress={str(x.relative_to(p)):read(x) for x in p.glob('training/*/seed_*/progress.json')}
cache={str(x.relative_to(p)):read(x) for x in p.glob('cache/*/progress.json')}
errors={}
for x in list((p/'logs').glob('*.log'))+[p/'controller.log',p/'test_stage.log']:
 if x.exists() and 'Traceback' in x.read_text():errors[x.name]=x.read_text()[-2000:]
inputs={}
for ds in ('cora','pubmed','citeseer'):
 q=p/'cache'/ds/'READY.json'
 if q.exists():
  ref=read(r/'PAPER_THREE_INNOVATIONS_FINAL_20261017/training/NCNC'/ds/'seed_0/D_CONTEXT/result.json')
  inputs[ds]=read(q)['input_hashes']==ref['input_hashes']
print(json.dumps(dict(training=status,test_stage=test,progress=progress,cache=cache,errors=errors,canonical_input_hash_match=inputs,
      baseline_test20_reference_records=len(list((r/'TEST20_20261018/test').glob('*/seed_*/D_CONTEXT/result.json'))),
      gpu=subprocess.check_output(['nvidia-smi','--query-gpu=utilization.gpu,memory.used,memory.total','--format=csv,noheader,nounits'],text=True).strip(),
      free_bytes=__import__('shutil').disk_usage(r).free,controller_status_age_seconds=time.time()-(p/'STATUS.json').stat().st_mtime)))
""")
    s=c.open_sftp();remote='/home/ubuntu/DCDLP-main/result/PAPER_BUDDY_BASELINE_20261018'
    for p in s.listdir_attr(remote):
        if p.filename.endswith(('.json','.csv','.md')):s.get(remote+'/'+p.filename,str(OUT/p.filename))
    s.close();(OUT/'LATEST_PIPELINE_STATE.json').write_text(json.dumps(state,indent=2),encoding='utf8')
    copy=Path('E:/Z/后续实验结果_20261018/09_BUDDY_BASELINE_20261018');copy.mkdir(parents=True,exist_ok=True)
    for p in OUT.iterdir():
        if p.is_file():shutil.copy2(str(p),str(copy/p.name))
    minimal=dict(training_state=state['training']['state'],completed=state['training'].get('completed'),
                 preparing=state['training'].get('preparing'),test_stage=state['test_stage'],gpu=state['gpu'],
                 free_gib=state['free_bytes']/2**30,input_hash_match=state['canonical_input_hash_match'],
                 baseline_test20_reference_records=state['baseline_test20_reference_records'],errors=state['errors'],
                 active_progress=[dict(path=k,epoch=v.get('epoch')) for k,v in state['progress'].items() if v.get('epoch')!=100],cache=state['cache'])
    print(json.dumps(minimal))
finally:c.close()
