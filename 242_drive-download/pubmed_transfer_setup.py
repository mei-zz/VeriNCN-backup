import json,sys,subprocess,hashlib
from pathlib import Path
sys.path.insert(0,'E:/Z')
from v35a_ssh import connect
ROOT=Path('E:/我的资料库/Documents/Downloads/DCDLP-main');A=Path('E:/Z/后续实验结果_20261018/32_L3_WITNESS_PUBMED_TRANSFER_20261020');A.mkdir(parents=True,exist_ok=True)
assert subprocess.check_output(['git','rev-parse','--show-toplevel'],cwd=str(ROOT)).decode().strip().replace('\\','/')==ROOT.as_posix()
rels=['L3_WITNESS_CONTRAST_20261020/runner.py','L3_WITNESS_CONTRAST_20261020/features.py','SOC_ATTRIBUTION100_20261020/runner.py','SOC_EXTERNAL_LONG100_20261020/runner.py','L2_JOINT_OPTIMIZATION_20261019/runner.py'];expected={r:hashlib.sha256((ROOT/r).read_bytes()).hexdigest() for r in rels}
c=connect();assert c.get_transport().getpeername()[0]=='10.16.126.245'
try:
 source='''import pathlib,json,hashlib,shutil,subprocess
r=pathlib.Path('/home/ubuntu/DCDLP-main');ex=EXPECTED
assert r.name=='DCDLP-main' and (r/'src/dcdlp').is_dir() and all(hashlib.sha256((r/k).read_bytes()).hexdigest()==v for k,v in ex.items())
assert json.loads((r/'SOC_ATTRIBUTION100_20261020/STATUS.json').read_text())['state']=='USER_STOPPED'
for arm in ['NO_SOC','CAPACITY']:
 for seed in range(3):assert (r/'SOC_ATTRIBUTION100_20261020/results/pubmed'/arm/('seed%d'%seed)/'result.json').is_file()
assert (r/'SOC_EXTERNAL_LONG100_20261020/cache/pubmed/train.npz').is_file()
print(json.dumps(dict(root=str(r),source_match=True,remote_git_commit=None,note='runtime deployment without.git; localGit and remote path/layout/sourcehash verification',disk_free=shutil.disk_usage(r).free,gpu=subprocess.getoutput('nvidia-smi --query-gpu=name,utilization.gpu,memory.free --format=csv,noheader'),checkpoint_reference_present=True)))
'''.replace('EXPECTED',repr(expected))
 i,o,e=c.exec_command('/home/ubuntu/anaconda3/envs/mei_env/bin/python -',timeout=60);i.write(source);i.channel.shutdown_write();out=o.read().decode();err=e.read().decode();assert o.channel.recv_exit_status()==0,err
 d=json.loads(out);d.update(expected_hashes=expected,local_git_root=ROOT.as_posix(),local_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=str(ROOT)).decode().strip());(A/'WORKSPACE_VERIFICATION.json').write_text(json.dumps(d,indent=2));print(json.dumps(d))
finally:c.close()
text=Path('E:/Z/long100_server.py').read_text(encoding='utf-8').replace('SOC_EXTERNAL_LONG100_20261020','L3_WITNESS_PUBMED_TRANSFER_20261020').replace('28_L3_WITNESS_PUBMED_TRANSFER_20261020','32_L3_WITNESS_PUBMED_TRANSFER_20261020')
text=text.replace('free>5*2**30','free>2*2**30+600*2**20').replace("datasets=['cora','pubmed','citeseer','collab']","datasets=['pubmed']").replace("arms=['SOC','NCNC','BUDDY']","arms=['WITNESS','FOUR_LME']").replace('new_runs=36','new_runs=6,reused_primary=6').replace('total=36','total=6,reused_primary=6')
text=text.replace("r.glob('results/*/*/*/progress.json')","r.glob('confirm/*/*/*/progress.json')").replace("list((r/'results').glob('*/*/*/result.json'))","list((r/'confirm').glob('*/*/*/result.json'))")
Path('E:/Z/pubmed_transfer_server.py').write_text(text,encoding='utf-8')
