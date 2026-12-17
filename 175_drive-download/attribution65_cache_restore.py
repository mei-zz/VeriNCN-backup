# coding: utf-8
import json
from attribution65_prepare import SRC,OUT
from attribution65_deploy import PY
from converge64_inventory import connect,remote
from fourway_remote import entries
if __name__=='__main__':
    src=entries()[0];assert src['host'].split('.')[-1]=='66'
    c=connect(4)
    try:
        sf=c.open_sftp();p='/home/ubuntu2/DCDLP-main/CONTEXT_ATTRIBUTION_20261025/'
        sf.put(str(SRC/'restore_collab65.py'),p+'restore_collab65.py')
        with sf.open(p+'.restore_source_private.json','w') as f:f.write(json.dumps(src))
        sf.chmod(p+'.restore_source_private.json',0o600);sf.close()
    finally:c.close()
    code=r'''
from pathlib import Path
import subprocess,sys,json
P=Path.home()/'DCDLP-main/CONTEXT_ATTRIBUTION_20261025'
with (P/'cache_restore.log').open('a') as f:p=subprocess.Popen([sys.executable,str(P/'restore_collab65.py')],stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
print(json.dumps(dict(state='RESTORE_DETACHED',pid=p.pid)))
'''
    result=remote(4,code,python=PY[4]);assert result['exit']==0,result
    (OUT/'CACHE_RESTORE_LAUNCH.json').write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps(result))
