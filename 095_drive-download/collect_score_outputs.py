"""Copy previously saved model outputs and logs; perform no model evaluation."""
import hashlib,json,pathlib,sys,zipfile
ROOT=pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0,'E:/Z')
from v35a_ssh import connect
client=connect()
source='''import pathlib,zipfile,json,hashlib
r=pathlib.Path('/home/ubuntu/DCDLP-main');task=r/'PAPER_THREE_INNOVATIONS_FINAL_20261017'
assert json.loads((task/'STATUS.json').read_text())['state']=='COMPLETE'
paths=list((task/'training').rglob('validation_scores.npz'))+list((task/'test').rglob('scores.npz'))
paths+=list((task/'lpformer/runtime/training').rglob('validation_epoch*.npz'))
paths+=list((task/'logs').rglob('*.log'))
paths+=list((task/'context_cache').rglob('READY.json'))+list((task/'context_cache').rglob('TEST_READY.json'))+list((task/'context_cache').rglob('norm_seed*.json'))
p=task/'saved_score_outputs.zip'
with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED) as z:
 for f in paths:z.write(f,str(f.relative_to(r)))
print(json.dumps(dict(path=str(p),files=len(paths),score_npz=sum(x.suffix=='.npz' for x in paths),log_files=sum(x.suffix=='.log' for x in paths),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),model_evaluated=False)))
'''
try:
    i,o,e=client.exec_command('/home/ubuntu/anaconda3/envs/mei_env/bin/python -',timeout=120)
    i.write(source);i.channel.shutdown_write();content=o.read().decode();code=o.channel.recv_exit_status()
    assert code==0,e.read().decode();record=json.loads(content)
    dest=ROOT/'PAPER_THREE_INNOVATIONS_FINAL_20261017/saved_score_outputs.zip'
    s=client.open_sftp();s.get(record['path'],str(dest));s.close()
finally:client.close()
assert hashlib.sha256(dest.read_bytes()).hexdigest()==record['sha256']
with zipfile.ZipFile(str(dest)) as z:
    assert all(not pathlib.PurePosixPath(n).is_absolute() and '..' not in pathlib.PurePosixPath(n).parts and n.startswith('PAPER_THREE_INNOVATIONS_FINAL_20261017/') for n in z.namelist())
    z.extractall(str(ROOT))
(ROOT/'result/PAPER_THREE_INNOVATIONS_FINAL_20261017/SAVED_OUTPUTS_RETRIEVAL.json').write_text(json.dumps(record,indent=2),encoding='utf8')
print(json.dumps(record));print('Saved outputs copied; no test forward pass')
