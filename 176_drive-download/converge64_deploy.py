# coding: utf-8
from pathlib import Path
import json,concurrent.futures,shutil,hashlib
from converge64_inventory import connect,OUT,remote
REPO=Path('E:/我的资料库/Documents/Downloads/DCDLP-main');SRC=REPO/'FIXED_MODEL_CONVERGENCE_20261025'
B63=OUT.parent/'63_RACE_HETEROGENEOUS_PROTOCOL_PREPARATION_20261025/draft_protocol_inputs_v2/PubMed'
NAME=SRC.name;INDEX={1:('zhoulihui','66'),3:('ubuntu','78'),4:('ubuntu2','250')}
def jobs(ds,arms,seeds=(0,1,2)):
 return [dict(dataset=ds,arm=a,seed=s) for a in arms for s in seeds]

def one(i,queue):
 user,suffix=INDEX[i];base='/home/'+user+'/DCDLP-main/'+NAME;c=connect(i)
 try:
  sf=c.open_sftp()
  def mkdir(p):
   try:sf.stat(p)
   except IOError:mkdir(str(Path(p).parent).replace('\\','/'));sf.mkdir(p)
  mkdir(base)
  for p in SRC.glob('*.py'):sf.put(str(p),base+'/'+p.name)
  with sf.open(base+'/LOCAL_QUEUE.json','w') as f:f.write(json.dumps(queue))
  with sf.open(base+'/PROTOCOL64.json','w') as f:f.write((SRC/'PROTOCOL64.json').read_text(encoding='utf8'))
  if i==4:
   p=base+'/datasets/hgb_pubmed';mkdir(p);sf.put(str(B63/'VISIBLE_TYPED_DRAFT.npz'),p+'/VISIBLE_TYPED.npz')
   release=dict(approved=True,authority='User2026-10-25: 按照上诉要求开始实验推进; prior concrete V2 protocol plus narrowed HGB-PubMed convergence plan',scope='HGB-PubMed only; LastFM deferred',source_draft_sha256=hashlib.sha256((B63/'VISIBLE_TYPED_DRAFT.npz').read_bytes()).hexdigest(),test_access=False)
   with sf.open(p+'/PROTOCOL_RELEASE.json','w') as f:f.write(json.dumps(release,ensure_ascii=True,indent=2))
  sf.close()
 finally:c.close()
 # Prepare only native arrays, no feature fitting or test read.
 code='''
from pathlib import Path
import sys,json,numpy as np
P=Path.home()/'DCDLP-main'/'FIXED_MODEL_CONVERGENCE_20261025';sys.path.insert(0,str(P))
if (P/'datasets/hgb_pubmed/VISIBLE_TYPED.npz').exists():
 from runner64 import inputs,schedule,write
 a=inputs('hgb_pubmed');cache=P/'datasets/hgb_pubmed/host/cache';cache.mkdir(parents=True,exist_ok=True)
 for name in ['x','train','valid_pos','valid_neg']:np.save(cache/(name+'.npy'),a[name])
 for seed in range(3):np.save(cache/('negative_seed%d.npy'%seed),schedule('hgb_pubmed',seed,1))
print(json.dumps(dict(state='DEPLOYED_NOT_YET_LAUNCHED',directory=str(P))))
'''
 py='/home/'+user+'/anaconda3/envs/mei_env/bin/python'
 r=remote(i,code,python=py,timeout=120);assert r['exit']==0,r['stderr']
 return dict(server=suffix,directory=base,queue=queue,deploy_result=r)

if __name__=='__main__':
 reuse=json.loads((OUT/'REUSE_MANIFEST.json').read_text(encoding='utf8'))
 expected=jobs('cora',['FULL','COUNT','COS_CONTEXT','NCNC','HGNN_STAR'])+jobs('citeseer',['FULL','COUNT','COS_CONTEXT','NCNC','HGNN_STAR'])+jobs('pubmed',['FULL','COUNT','COS_CONTEXT','NCNC','HGNN_STAR'])+jobs('collab',['FULL','COUNT','COS_CONTEXT','NCNC','HGNN_STAR'])+jobs('hgb_pubmed',['FULL','COUNT','COS_CONTEXT','NCNC','HGNN_STAR'])
 present={(r['dataset'],r['arm'],r['seed']) for r in reuse};missing=[r for r in expected if (r['dataset'],r['arm'],r['seed']) not in present]
 protocol=dict(task='FIXED_MODEL_CONVERGENCE',model='original scalar L3 with CONTRAST_JOINT20 / collab Proposed20',epochs=20,paired_seeds=[0,1,2],datasets=['cora','citeseer','pubmed','collab','hgb_pubmed'],methods=['NCNC','FULL','COUNT','COS_CONTEXT','HGNN_STAR'],primary=dict(citation='MRR_1pos20neg',collab='Hits@50 shared100000 negatives',hgb_pubmed='native head-group MRR; single target r2'),cos_control='same-capacity endpoint cosine replaces r in BOTH gate context and independent33head; no added parameters',count='reuse existing75parameter CountExpert replacement; active-function-class caveat retained',hypergraph_baseline='HGNN normalized closed-neighborhood incidence, two64layers and symmetric LP decoder; original convolution adapted to LP, not official NSLR/DHGNN results',training_input_mask='preserve historical per-minibatch masking for citation/collab; typed auxiliary training edges retained and all target/inverse copies masked for HGB',negative_schedules='original frozen schedules on four historical datasets; approved prepared V2 schedules on HGB only',fitting_uses_validation_labels=False,test_opened=False,forbidden_server='.245',historical_reused=len(reuse),new_fits=len(missing),expected_cells=len(expected),stopping='no new innovation modules or hyperparameter sweeps; record failures and adverse results; foreground stops after detached stability')
 (SRC/'PROTOCOL64.json').write_text(json.dumps(protocol,indent=2),encoding='utf8');(OUT/'PROTOCOL64.json').write_text(json.dumps(protocol,indent=2),encoding='utf8')
 # Heavy jobs with most disk/cache headroom on .250; paired triples stay together.
 queues={1:dict(max_workers=2,jobs=jobs('cora',['COS_CONTEXT','HGNN_STAR'])+jobs('citeseer',['COS_CONTEXT','HGNN_STAR'])+jobs('collab',['COS_CONTEXT'])),3:dict(max_workers=2,jobs=jobs('pubmed',['COS_CONTEXT','HGNN_STAR'])+jobs('collab',['COUNT'])),4:dict(max_workers=2,prepare_hgb=True,jobs=jobs('hgb_pubmed',['NCNC','HGNN_STAR'])+jobs('collab',['HGNN_STAR'])+jobs('hgb_pubmed',['FULL','COUNT','COS_CONTEXT']))}
 assigned=[q for v in queues.values() for q in v['jobs']];assert {(r['dataset'],r['arm'],r['seed']) for r in missing}=={(r['dataset'],r['arm'],r['seed']) for r in assigned}
 (OUT/'JOB_MANIFEST.json').write_text(json.dumps(dict(reused=reuse,new_jobs=queues),indent=2),encoding='utf8')
 with concurrent.futures.ThreadPoolExecutor(3) as p:result=list(p.map(lambda i:one(i,queues[i]),[1,3,4]))
 (OUT/'DEPLOYMENT_RECORD.json').write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps(dict(deployed=[r['server'] for r in result],historical_reused=len(reuse),new_jobs=len(assigned),test_opened=False)))
