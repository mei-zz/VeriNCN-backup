import sys,json,hashlib,subprocess
from pathlib import Path
sys.path.insert(0,'E:/Z')
from v35a_ssh import connect
ROOT=Path('E:/我的资料库/Documents/Downloads/DCDLP-main');A=Path('E:/Z/后续实验结果_20261018/30_L3_WITNESS_CONTRAST_20261020');A.mkdir(exist_ok=True,parents=True)
assert subprocess.check_output(['git','rev-parse','--show-toplevel'],cwd=str(ROOT)).decode().strip().replace('\\','/')==ROOT.as_posix()
rels=['SOC_ATTRIBUTION100_20261020/runner.py','SOC_EXTERNAL_LONG100_20261020/runner.py','L3_SECOND_ORDER_CONTRAST_COLLAB_20261019/runner.py','L2_JOINT_OPTIMIZATION_20261019/runner.py','PAPER_THREE_INNOVATIONS_FINAL_20261017/common.py'];expected={x:hashlib.sha256((ROOT/x).read_bytes()).hexdigest() for x in rels}
c=connect();assert c.get_transport().getpeername()[0]=='10.16.126.245'
try:
 source='''import pathlib,json,hashlib,shutil,subprocess
r=pathlib.Path('/home/ubuntu/DCDLP-main');ex=EXPECTED
assert r.name=='DCDLP-main' and (r/'src/dcdlp').is_dir() and all(hashlib.sha256((r/k).read_bytes()).hexdigest()==v for k,v in ex.items())
stop=json.loads((r/'SOC_ATTRIBUTION100_20261020/STATUS.json').read_text());assert stop['state']=='USER_STOPPED'
for ds in ['cora','citeseer']:
 for arm in ['NO_SOC','CAPACITY']:
  for seed in range(3):assert (r/'SOC_ATTRIBUTION100_20261020/results'/ds/arm/('seed%d'%seed)/'result.json').exists()
print(json.dumps(dict(root=str(r),source_match=True,remote_git_commit=None,note='runtime deployment without.git; localGit+remote layout/source hashes',disk_free=shutil.disk_usage(r).free,old_task_stopped=True,gpu=subprocess.getoutput('nvidia-smi --query-gpu=name,utilization.gpu,memory.free --format=csv,noheader'))))
'''.replace('EXPECTED',repr(expected))
 i,o,e=c.exec_command('/home/ubuntu/anaconda3/envs/mei_env/bin/python -',timeout=60);i.write(source);i.channel.shutdown_write();out=o.read().decode();err=e.read().decode();assert o.channel.recv_exit_status()==0,err
 d=json.loads(out);d.update(expected_hashes=expected,local_git_root=ROOT.as_posix(),local_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=str(ROOT)).decode().strip());(A/'WORKSPACE_VERIFICATION.json').write_text(json.dumps(d,indent=2));print(json.dumps(d))
finally:c.close()
text=Path('E:/Z/long100_server.py').read_text(encoding='utf-8').replace('SOC_EXTERNAL_LONG100_20261020','L3_WITNESS_CONTRAST_20261020').replace('28_L3_WITNESS_CONTRAST_20261020','30_L3_WITNESS_CONTRAST_20261020')
text=text.replace('free>5*2**30','free>3*2**30+200*2**20').replace("datasets=['cora','pubmed','citeseer','collab']","datasets=['cora','citeseer']").replace("arms=['SOC','NCNC','BUDDY']","arms=['WITNESS','LINEAR_PAIR','FOUR_LME','SHUFFLED_AXES']").replace('epochs=100,new_runs=36','screen_epochs=20,conditional_final_epochs=100,new_trajectories=24,max_same_trajectory_continuations=24').replace('total=36,epochs=100','screen_total=24,screen_epochs=20,conditional_final_epochs=100')
text=text.replace("r.glob('results/*/*/*/progress.json')","list(r.glob('screen/*/*/*/progress.json'))+list(r.glob('confirm/*/*/*/progress.json'))").replace("list((r/'results').glob('*/*/*/result.json'))","list((r/'screen').glob('*/*/*/result.json'))")
Path('E:/Z/witness_server.py').write_text(text,encoding='utf-8')
