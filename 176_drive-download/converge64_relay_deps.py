from pathlib import Path
import requests,hashlib,json
from converge64_inventory import OUT,connect,remote
SRC=Path('E:/我的资料库/Documents/Downloads/DCDLP-main/FIXED_MODEL_CONVERGENCE_20261025')
if __name__=='__main__':
 wheels=OUT/'relay_wheels';wheels.mkdir(exist_ok=True);names=[]
 for package,version in [('paramiko','3.5.1'),('PyNaCl','1.5.0')]:
  response=requests.get('https://pypi.org/pypi/'+package+'/'+version+'/json',timeout=25);response.raise_for_status();urls=response.json()['urls']
  pick=next(x for x in urls if x['filename'].endswith('py3-none-any.whl')) if package=='paramiko' else next(x for x in urls if 'cp36-abi3-manylinux' in x['filename'] and 'x86_64' in x['filename'])
  data=requests.get(pick['url'],timeout=30).content;assert hashlib.sha256(data).hexdigest()==pick['digests']['sha256'];(wheels/pick['filename']).write_bytes(data);names.append(pick['filename'])
 c=connect(4);s=c.open_sftp();base='/home/ubuntu2/DCDLP-main/FIXED_MODEL_CONVERGENCE_20261025'
 try:
  try:s.mkdir(base+'/relay_wheels')
  except IOError:pass
  for name in names:s.put(str(wheels/name),base+'/relay_wheels/'+name)
  s.put(str(SRC/'relay64.py'),base+'/relay64.py')
 finally:s.close();c.close()
 code="""
from pathlib import Path
import subprocess,sys,json
P=Path.home()/'DCDLP-main/FIXED_MODEL_CONVERGENCE_20261025'
r=subprocess.run([sys.executable,'-m','pip','install','--no-index','--no-deps','--target',str(P/'relay_runtime')]+[str(p) for p in (P/'relay_wheels').glob('*.whl')],capture_output=True,text=True)
assert r.returncode==0,r.stderr
sys.path.insert(0,str(P/'relay_runtime'));import paramiko
print(json.dumps(dict(state='PASS_ISOLATED_RELAY_IMPORT',paramiko=paramiko.__version__)))
"""
 r=remote(4,code,python='/home/ubuntu2/anaconda3/envs/mei_env/bin/python');assert r['exit']==0,r['stderr'];print(r['stdout']);(OUT/'RELAY_DEPENDENCY_CHECK.json').write_text(r['stdout'],encoding='utf8')
