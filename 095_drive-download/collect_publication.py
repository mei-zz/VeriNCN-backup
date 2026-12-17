import hashlib,json,pathlib,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0,'E:/Z')
from v35a_ssh import connect
client=connect()
source='''import pathlib,zipfile,json,hashlib
r=pathlib.Path('/home/ubuntu/DCDLP-main');task=r/'PAPER_THREE_INNOVATIONS_FINAL_20261017';result=r/'result/PAPER_THREE_INNOVATIONS_FINAL_20261017'
paths=[p for p in result.rglob('*') if p.is_file() and p.suffix in ('.json','.csv','.md')]
paths+=list((task/'training').rglob('result.json'))+list((task/'training').rglob('router_context_diagnostics.npz'))+list((task/'test').rglob('result.json'))+list((task/'lpformer/runtime/training').rglob('result.json'))
paths+=[task/'STATUS.json']
p=task/'publication_delivery.zip'
with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED) as z:
 for f in paths:z.write(f,str(f.relative_to(r)))
print(json.dumps(dict(path=str(p),files=len(paths),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())))
'''
try:
    i,o,e=client.exec_command('/home/ubuntu/anaconda3/envs/mei_env/bin/python -')
    i.write(source);i.channel.shutdown_write();content=o.read().decode();code=o.channel.recv_exit_status()
    assert code==0,e.read().decode()
    record=json.loads(content)
    dest=ROOT/'PAPER_THREE_INNOVATIONS_FINAL_20261017/publication_delivery.zip'
    s=client.open_sftp();s.get(record['path'],str(dest));s.close()
finally:client.close()
assert hashlib.sha256(dest.read_bytes()).hexdigest()==record['sha256']
with zipfile.ZipFile(str(dest)) as z:
    assert all(not pathlib.PurePosixPath(n).is_absolute() and '..' not in pathlib.PurePosixPath(n).parts and
               (n.startswith('result/PAPER_THREE_INNOVATIONS_FINAL_20261017/') or n.startswith('PAPER_THREE_INNOVATIONS_FINAL_20261017/')) for n in z.namelist())
    z.extractall(str(ROOT))
(ROOT/'result/PAPER_THREE_INNOVATIONS_FINAL_20261017/LOCAL_RETRIEVAL.json').write_text(json.dumps(record,indent=2),encoding='utf8')
print(json.dumps(record));print('Verified publication outputs downloaded; no model reevaluation')
