import os,sys,json,time,subprocess,traceback,shutil
from pathlib import Path
H=Path(__file__).resolve().parent;os.chdir(H.parent)
def write(name,obj):
 t=H/(name+'.tmp');t.write_text(json.dumps(obj,indent=2));t.replace(H/name)
def command(script,args,log):
 with (H/log).open('a') as f:
  pr=subprocess.Popen([sys.executable,str(H/script)]+args,stdout=f,stderr=subprocess.STDOUT)
  write('STATUS.json',dict(state='PREPARING',controller_pid=os.getpid(),worker_pid=pr.pid,script=script,args=args,log=log,test_opened=False));code=pr.wait()
 if code:raise RuntimeError('FAILED '+script+' '+str(args)+' see '+log)
def main():
 trainviews=['clean','drop20_seed0','drop20_seed1'];validviews=['clean']+['drop%d_seed%d'%(r,s) for s in range(3) for r in [10,20,30]]
 prepared=(H/'PRECHECK.json').exists() and json.loads((H/'PRECHECK.json').read_text()).get('state')=='PASS'
 prepared=prepared and all((H/'views'/ds/view/split/'cache.npz').exists() for ds in ['cora','pubmed'] for split,views in [('train',trainviews),('valid',validviews)] for view in views)
 prepared=prepared and all((H/'norms'/ds/'norms.json').exists() for ds in ['cora','pubmed'])
 if not prepared:
  command('tests_distribution.py',[],'distribution_tests.log')
  for ds in ['cora','pubmed']:
   for view in [(0.,0),(.2,0),(.2,1)]:
    for split in ['train','valid']:command('build52.py',['--dataset',ds,'--rate',str(view[0]),'--seed',str(view[1]),'--split',split],ds+'_build.log')
   command('runner52.py',['norm','--dataset',ds],ds+'_norm.log')
   command('runner52.py',['preflight','--dataset',ds],ds+'_preflight.log')
  write('PRECHECK.json',dict(state='PASS',datasets=2,checks=['dense_distribution','target_mask','clean_one_update_replay','nonzero_shape_symmetry','all100epoch_schedule_membership'],test_opened=False))
  for ds in ['cora','pubmed']:
   for seed in range(3):
    for rate in [.1,.2,.3]:command('build52.py',['--dataset',ds,'--rate',str(rate),'--seed',str(seed),'--split','valid'],ds+'_valid_build.log')
 jobs=[(ds,arm,seed) for seed in range(3) for arm in ['CLEAN_CAP','AUG_CAP','AUG_GEOM','AUG_RESP','AUG_PERM'] for ds in ['cora','pubmed']]
 completed=[]
 for ds,arm,seed in jobs:
  dest=H/'results'/ds/arm/('seed%d'%seed)
  if (dest/'result.json').exists():completed.append([ds,arm,seed]);continue
  log=H/('%s_%s_seed%d.log'%(ds,arm,seed))
  with log.open('a') as f:
   pr=subprocess.Popen([sys.executable,str(H/'runner52.py'),'train','--dataset',ds,'--arm',arm,'--seed',str(seed)],stdout=f,stderr=subprocess.STDOUT)
   write('STATUS.json',dict(state='TRAINING',controller_pid=os.getpid(),worker_pid=pr.pid,job=[ds,arm,seed],completed=completed,total=30,test_opened=False))
   code=pr.wait()
  if code:raise RuntimeError('TRAIN_FAILED '+str([ds,arm,seed])+' see '+str(log))
  completed.append([ds,arm,seed])
 command('summarize52.py',[],'summary.log')
 write('STATUS.json',dict(state='COMPLETE',completed=completed,total=30,test_opened=False))
if __name__=='__main__':
 try:main()
 except Exception:
  write('ERROR.json',dict(state='FAILED',traceback=traceback.format_exc(),test_opened=False));raise
