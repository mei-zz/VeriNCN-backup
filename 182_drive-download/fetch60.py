# coding: utf-8
from pathlib import Path
import json,concurrent.futures,csv
import numpy as np
from sklearn.metrics import roc_auc_score,average_precision_score
from fourway_remote import connect
B=Path('E:/Z/后续实验结果_20261018/60_L3_CLEAN_RANK_PRESERVATION_20261025');hosts=json.loads((B/'ASSIGNMENTS.json').read_text(encoding='utf-8'));ARMS=['CLEAN_CONTINUE','AUG_CONTINUE','AUG_POINT_KD','AUG_MARGIN_KD']
def fetch(i):
 d=hosts[i-1];c=connect(i);done=[]
 try:
  s=c.open_sftp();task=d['task'];meta=B/('server%d_metadata'%i);meta.mkdir(exist_ok=True)
  for name in ['STATUS60.json','ERROR60.json','preflight60.log','controller60.log','PROTOCOL.md','runner60.py']:
   try:s.get(task+'/'+name,str(meta/name))
   except IOError:pass
  for ds,seed in d['jobs']:
   parent=B/'results'/ds/('seed%d'%seed);parent.mkdir(parents=True,exist_ok=True)
   try:s.get(task+'/preflight/'+ds+'/seed%d.json'%seed,str(parent/'PREFLIGHT.json'))
   except IOError:pass
   init=B/'initial'/ds/('seed%d'%seed);init.mkdir(parents=True,exist_ok=True)
   for name in ['clean_scores.npz','result.json']:
    if not(init/name).exists():
     try:s.get(task+'/initial/'+ds+'/seed%d/'%seed+name,str(init/name))
     except IOError:pass
   for arm in ARMS:
    remote=task+'/results/'+ds+'/seed%d/'%seed+arm;dest=parent/arm
    try:
     with s.open(remote+'/result.json') as f:result=json.load(f)
    except IOError:continue
    assert result['state']=='COMPLETE';dest.mkdir(exist_ok=True)
    for name in ['result.json','validation_scores.npz','training_history.json','epoch120.pt.gz']:
     path=dest/name
     if not path.exists() or path.stat().st_size!=s.stat(remote+'/'+name).st_size:s.get(remote+'/'+name,str(path))
    done.append([ds,seed,arm])
  s.close();return dict(server=i,completed=done)
 finally:c.close()
def rank(p,n):return 1+.5*((n>p[:,None]).sum(1)+(n>=p[:,None]).sum(1))
def output(name,rr):
 if not rr:return
 with (B/name).open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
def analyze():
 metrics=[];scores={};replays=[]
 for p in B.glob('results/*/seed*/*/result.json'):
  r=json.loads(p.read_text());ds=r['dataset'];seed=r['seed'];arm=r['arm']
  with np.load(p.parent/'validation_scores.npz') as z:pos=z['positive'];neg=z['negative']
  scores[ds,seed,arm]=(pos,neg);y=np.r_[np.ones(len(pos)),np.zeros(neg.size)];ss=np.r_[pos,neg.ravel()];rr=rank(pos,neg);m=dict(mrr=float((1/rr).mean()),hits1=float((rr==1).mean()),auc=float(roc_auc_score(y,ss)),ap=float(average_precision_score(y,ss)))
  err=max(abs(m[k]-r['metrics'][k]) for k in m);assert err<1e-10;replays.append(dict(dataset=ds,seed=seed,arm=arm,max_error=err));metrics.append(dict(dataset=ds,seed=seed,arm=arm,**m,seconds=r['total_seconds'],peak_gpu_mib=r['peak_gpu_mib']))
 output('ALL_COMPLETED_SEEDS.csv',metrics);output('SCORE_REPLAY.csv',replays)
 contrasts=[]
 for ds in ['cora','pubmed']:
  for seed in range(3):
   keys=[(ds,seed,a) for a in ARMS]
   if not all(k in scores for k in keys):continue
   with np.load(B/'initial'/ds/('seed%d'%seed)/'clean_scores.npz') as z:scores[ds,seed,'SOURCE100']=(z['positive'],z['negative'])
   for method in ARMS:
    a=scores[ds,seed,method]
    for ref in ['CLEAN_CONTINUE','AUG_CONTINUE','AUG_POINT_KD','SOURCE100']:
     if method==ref:continue
     b=scores[ds,seed,ref];delta=1/rank(*a)-1/rank(*b);contrasts.append(dict(dataset=ds,seed=seed,method=method,reference=ref,delta_mrr=float(delta.mean()),top1_rescued=int(((rank(*b)>1)&(rank(*a)==1)).sum()),top1_damaged=int(((rank(*b)==1)&(rank(*a)>1)).sum())))
 output('PAIRED_SEED_CONTRASTS.csv',contrasts)
 complete=len(metrics)==24;cis=[];decisions={}
 if complete:
  for ds in ['cora','pubmed']:
   N=len(scores[ds,0,ARMS[0]][0]);rng=np.random.RandomState(20261060);draw=rng.randint(0,N,(2000,N))
   for method in ['AUG_CONTINUE','AUG_POINT_KD','AUG_MARGIN_KD']:
    for ref in ['CLEAN_CONTINUE','AUG_CONTINUE','AUG_POINT_KD','SOURCE100']:
     if method==ref:continue
     d=np.array([1/rank(*scores[ds,seed,method])-1/rank(*scores[ds,seed,ref]) for seed in range(3)]);boot=d.mean(0)[draw].mean(1)
     cis.append(dict(dataset=ds,method=method,reference=ref,delta_mrr=float(d.mean()),ci_low=float(np.quantile(boot,.025)),ci_high=float(np.quantile(boot,.975)),seed0=float(d[0].mean()),seed1=float(d[1].mean()),seed2=float(d[2].mean()),seed_wins=int((d.mean(1)>0).sum()),query_count=N))
   primary=[r for r in cis if r['dataset']==ds and r['method']=='AUG_MARGIN_KD' and r['reference'] in ['CLEAN_CONTINUE','AUG_CONTINUE']]
   sr=next(r for r in cis if r['dataset']==ds and r['method']=='AUG_MARGIN_KD' and r['reference']=='SOURCE100');point=next(r for r in cis if r['dataset']==ds and r['method']=='AUG_MARGIN_KD' and r['reference']=='AUG_POINT_KD')
   decisions[ds]=dict(target_met=all(r['delta_mrr']>=.003 and r['seed_wins']>=2 for r in primary) and sr['delta_mrr']>0,positive_vs_both=all(r['delta_mrr']>0 and r['seed_wins']>=2 for r in primary) and sr['delta_mrr']>0,above_initial_checkpoint=sr['delta_mrr']>0,rank_specific_evidence=point['delta_mrr']>0 and point['seed_wins']>=2)
  output('PAIRED_QUERY_CI.csv',cis)
  status='GO_PERFORMANCE' if all(x['target_met'] for x in decisions.values()) else 'LIMITED_GO' if any(x['positive_vs_both'] for x in decisions.values()) else 'NO_GO'
 else:status='INCOMPLETE_NO_FINAL_DECISION'
 report=dict(state='COMPLETE' if complete else 'INCOMPLETE',completed_fits=len(metrics),planned_fits=24,decision=status,datasets=decisions,test_opened=False,new_inference_parameters=0,query_paired_bootstrap_shared_across_seeds=True)
 (B/'ANALYSIS_STATUS.json').write_text(json.dumps(report,indent=2));print(json.dumps(report))
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(4) as p:results=list(p.map(fetch,range(1,5)))
 (B/'FETCH_LEDGER.json').write_text(json.dumps(results,indent=2),encoding='utf-8');analyze()
