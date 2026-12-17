# coding: utf-8
import json
from attribution65_prepare import SRC,OUT
from attribution65_deploy import PY
from converge64_inventory import connect,remote
if __name__=='__main__':
 c=connect(4)
 try:
  sf=c.open_sftp();sf.put(str(SRC/'recover_queue65.py'),'/home/ubuntu2/DCDLP-main/CONTEXT_ATTRIBUTION_20261025/recover_queue65.py');sf.close()
 finally:c.close()
 code=r'''
from pathlib import Path
import json,subprocess,sys
P=Path.home()/'DCDLP-main/CONTEXT_ATTRIBUTION_20261025'
assert not (P/'RECOVERY65.json').exists()
with (P/'recovery_controller.log').open('a') as f:p=subprocess.Popen([sys.executable,str(P/'recover_queue65.py')],stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
print(json.dumps(dict(state='RECOVERY_DETACHED',pid=p.pid)))
'''
 row=remote(4,code,python=PY[4]);assert row['exit']==0,row
 (OUT/'RECOVERY_LAUNCH_RECORD.json').write_text(json.dumps(row,indent=2),encoding='utf8');print(json.dumps(row))
