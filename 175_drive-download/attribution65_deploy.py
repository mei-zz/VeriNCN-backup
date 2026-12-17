# coding: utf-8
import concurrent.futures,json,hashlib
from pathlib import Path
from attribution65_prepare import SRC,OUT,NAME
from converge64_inventory import connect,remote
INDEX={1:'zhoulihui',3:'ubuntu',4:'ubuntu2'}
PY={i:'/home/'+u+'/anaconda3/envs/mei_env/bin/python' for i,u in INDEX.items()}

def one(i):
    plan=json.loads((SRC/'JOB_MANIFEST.json').read_text(encoding='utf8'))[str(i)]
    base='/home/'+INDEX[i]+'/DCDLP-main/'+NAME;c=connect(i)
    try:
        sf=c.open_sftp()
        try:sf.stat(base)
        except IOError:sf.mkdir(base)
        for name in ['runner65.py','controller65.py','PROTOCOL65.json','SOURCE_FREEZE.json','MATCHING_REFERENCES.json']:
            content=(SRC/name).read_bytes();target=base+'/'+name
            try:
                with sf.open(target,'rb') as f:old=f.read()
            except IOError:old=None
            if old is not None:assert old==content,'Existing experiment file differs; refusing overwrite: '+name
            else:
                with sf.open(target,'wb') as f:f.write(content)
        target=base+'/LOCAL_QUEUE.json';content=json.dumps(plan,indent=2).encode()
        try:
            with sf.open(target,'rb') as f:old=f.read()
        except IOError:old=None
        if old is not None:assert old==content
        else:
            with sf.open(target,'wb') as f:f.write(content)
        sf.close()
    finally:c.close()
    code=r'''
from pathlib import Path
import hashlib,json,subprocess,sys,shutil,ast
P=Path.home()/'DCDLP-main/CONTEXT_ATTRIBUTION_20261025';assert P.parent.name=='DCDLP-main'
lock=json.loads((P/'SOURCE_FREEZE.json').read_text())
for rel,h in lock['files'].items():assert hashlib.sha256((P.parent/rel).read_bytes()).hexdigest()==h,rel
for name in ['runner65.py','controller65.py']:ast.parse((P/name).read_text())
assert shutil.disk_usage(P).free>2*2**30
print(json.dumps(dict(state='SOURCE_PREFLIGHT_PASS',root=str(P.parent),python=sys.executable,queue=json.loads((P/'LOCAL_QUEUE.json').read_text()),free_gib=shutil.disk_usage(P).free/2**30,test_opened=False)))
'''
    result=remote(i,code,python=PY[i]);assert result['exit']==0,result
    return result

if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(3) as p:rows=list(p.map(one,[1,3,4]))
    (OUT/'DEPLOYMENT_PREFLIGHT.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
    for row in rows:print(json.dumps(row))
