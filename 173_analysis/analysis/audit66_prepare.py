# coding: utf-8
from pathlib import Path
import concurrent.futures,gzip,hashlib,json,shutil,subprocess
from attribution65_prepare import REPO,OUT as OLD65,OLD as OLD64
from attribution65_deploy import PY,INDEX
from converge64_inventory import connect,remote
SRC=REPO/'CONTEXT_INTERFERENCE_AUDIT_20261025';OUT=OLD65.parent/'66_CONTEXT_INTERFERENCE_AUDIT_20261025'
DS=['cora','citeseer','pubmed','collab','hgb_pubmed','lastfm']
def dump(name,j):
 for p in [SRC,OUT]:(p/name).write_text(json.dumps(j,indent=2,ensure_ascii=False),encoding='utf8')
def owner(ds,s):
 if ds in ['cora','citeseer']:return 1
 if ds=='pubmed':return 3
 if ds in ['collab','lastfm']:return [1,3,4][s]
 return [4,3,1][s]

def main():
 OUT.mkdir(exist_ok=True)
 observed=subprocess.check_output(['git','-C',str(REPO),'rev-parse','--show-toplevel']).decode().strip();assert Path(observed).resolve()==REPO.resolve() and REPO.name=='DCDLP-main'
 dump('WORKSPACE_VERIFICATION.json',dict(expected='DCDLP-main',observed=observed,head=subprocess.check_output(['git','-C',str(REPO),'rev-parse','HEAD']).decode().strip()))
 (OUT/'GIT_STATUS.txt').write_bytes(subprocess.check_output(['git','-C',str(REPO),'status','--short']))
 inv=json.loads((OLD65/'FETCHED_INVENTORY.json').read_text(encoding='utf8'));new={}
 for h in inv:
  for cell in h['cells']:
   r=cell['result'];pt=next(x['path'] for x in cell['files'] if x['path'].endswith('final.pt'))
   new[r['dataset'],r['arm'],r['seed']]=OLD65/('server'+h['server'])/pt
 jobs=[];local={}
 for ds in DS:
  for s in range(3):
   for arm in ['M01','M11']:
    job=dict(dataset=ds,seed=s,arm=arm,server=owner(ds,s));filename=ds+'_'+arm+'_seed%d.pt'%s
    job['filename']=filename
    if ds in DS[:3]:p=OLD65.parent/'17_L2_JOINT_OPTIMIZATION_20261019/results'/ds/('seed_%d'%s)/('RICH_JOINT' if arm=='M01' else 'CONTRAST_JOINT')/'final.pt'
    elif (ds,arm,s) in new:p=new[ds,arm,s]
    elif ds=='collab':
     p=OUT/'checkpoints'/filename;p.parent.mkdir(exist_ok=True)
     source=OLD65.parent/'23_OGBL_COLLAB_20261019/results/Proposed'/('seed%d'%s)/'epoch20.pt.gz'
     if not p.exists():
      with gzip.open(str(source),'rb') as a,p.open('xb') as b:shutil.copyfileobj(a,b)
     job['compressed_checkpoint_source']=str(source)
    else:
     assert ds=='hgb_pubmed' and arm=='M11';p=None
     job['remote_existing_checkpoint']='FIXED_MODEL_CONVERGENCE_20261025/results/hgb_pubmed/FULL/seed%d/final.pt'%s
    if p is not None:
     assert p.exists(),str(p);local[filename]=p;job['local_checkpoint']=str(p);job['sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
    jobs.append(job)
 protocol=dict(task='CONTEXT_INTERFERENCE_AND_RANK_RESCUE_AUDIT',mode='REVIEW_ONLY',neural_training_disabled=True,test_closed=True,excluded_server='.245',
  original_scores='72 fixed20 validation results retained; no epoch selection',
  extra_inference='36 frozen M01/FULL checkpoints only; validation component replay and train original epoch20 pos/neg schedule',
  train_graph_mask='original batch sizes; deterministic positive blocks remove ALL target duplicates/reverse arcs; typed auxiliary edges retained',
  fitting_authority='User points7/8 authorize CPU diagnostic cross-fitting, not neural optimization',
  folds=3,fold_group='canonical candidate identity for candidate probes; typed source for typed graphs; query-positive identity for rank diagnostics; never split repeated identities',
  conditioning_features=['logCN','logAA','logRA','log_degree_min','log_degree_max','log_token_count','log_star_support','logP3','logP4','short_path_proxy','cosine'],
  probe_methods=['HEAD_ONLY','FULL','FIXED_MEAN','PLAIN_LOGISTIC','ADDITIVE_STATE','CONDITIONAL_DELTA_X_STATE','PERMUTED_STATE_CONTROL'],
  optimizer='CPU sklearn L2 LogisticRegression, C=1, fixed3folds; no validation tuning; same algorithm/features on all6',
  conditional_form='linear_logit(head,full,state,(full-head)*state); ordinary feature-weighted stacking family, not assumed novel',
  rank_diagnostic='train-only help-vs-harm prediction from label-blind top-score/aggregate candidate states; not an oracle gate',
  probe_scope='Only probe is out-of-fold. Frozen host was trained on these training labels; no full-host OOF claim.',
  decision='NO_GO if candidate conditional correction has no repeatable heldout increment over plain fusion and additive state. Any proposed mechanism remains exploratory, with all datasets/seeds reported.',
  forbidden='no test reads, no new neural model optimization, no validation-label feature/threshold selection, no history overwrite')
 dump('PROBE_PROTOCOL66.json',protocol);dump('CHECKPOINT_MANIFEST.json',jobs)
 def deploy(i):
  c=connect(i);base='/home/'+INDEX[i]+'/DCDLP-main/'+SRC.name
  try:
   sf=c.open_sftp()
   for d in [base,base+'/checkpoints']:
    try:sf.stat(d)
    except IOError:sf.mkdir(d)
   for p in SRC.glob('*.py'):sf.put(str(p),base+'/'+p.name)
   subset=[]
   for j in jobs:
    if j['server']!=i:continue
    x=j.copy()
    if j['filename'] in local:
     target=base+'/checkpoints/'+j['filename'];sf.put(str(local[j['filename']]),target);x['checkpoint']=target
    else:x['checkpoint']='/home/'+INDEX[i]+'/DCDLP-main/'+j['remote_existing_checkpoint']
    subset.append(x)
   for name,data in [('INFERENCE_JOBS.json',subset),('PROBE_PROTOCOL66.json',protocol)]:
    with sf.open(base+'/'+name,'w') as f:f.write(json.dumps(data))
   sf.close();return dict(server=i,jobs=len(subset),directory=base)
  finally:c.close()
 with concurrent.futures.ThreadPoolExecutor(3) as pool:rows=list(pool.map(deploy,[1,3,4]))
 dump('DEPLOYMENT.json',rows)
 print(json.dumps(dict(workspace='DCDLP-main',frozen_checkpoint_passes=36,servers=rows,neural_training=0)))
if __name__=='__main__':main()
