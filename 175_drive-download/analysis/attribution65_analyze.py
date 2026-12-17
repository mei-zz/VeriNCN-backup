# coding: utf-8
"""Fixed2x2 paired-query effects; aligned seeds are never pooled as subjects."""
from pathlib import Path
import csv,json,importlib.util,collections,numpy as np
from attribution65_prepare import OUT,SRC,OLD
spec=importlib.util.spec_from_file_location('attrib65_metrics',OLD/'final_analysis/analyze64_final.py')
stats=importlib.util.module_from_spec(spec);spec.loader.exec_module(stats)
DS=['cora','citeseer','pubmed','collab','hgb_pubmed','lastfm'];ARMS=['M00','M10','M01','M11']
P=OUT/'analysis'
def csvout(name,rows):
 with (P/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for row in rows for k in row)));w.writeheader();w.writerows(rows)

def main():
 entries={}
 for row in json.loads((OUT/'REUSE_MANIFEST.json').read_text(encoding='utf8')):
  entries[row['dataset'],row['arm'],row['seed']]=dict(result=json.loads(Path(row['result']).read_text(encoding='utf8')),score=Path(row['score']),reused=True)
 for host in json.loads((OUT/'FETCHED_INVENTORY.json').read_text(encoding='utf8')):
  for cell in host['cells']:
   r=cell['result'];key=(r['dataset'],r['arm'],r['seed']);assert key not in entries
   score=next(x for x in cell['files'] if x['path'].endswith('.npz'))
   entries[key]=dict(result=r,score=OUT/('server'+host['server'])/score['path'],reused=False)
 expected={(d,a,s) for d in DS for a in ARMS for s in range(3)}
 assert set(entries)==expected,dict(missing=sorted(expected-set(entries)),unexpected=sorted(set(entries)-expected))
 P.mkdir(exist_ok=True);per=[];means=[];effects=[];seedrows=[];audit=[];sources=[];damage=[]
 coefficients=dict(router=np.array([-.5,.5,-.5,.5]),head=np.array([-.5,-.5,.5,.5]),
  interaction=np.array([1.,-1.,-1.,1.]),router_without_head=np.array([-1.,1.,0.,0.]),
  router_with_head=np.array([0.,0.,-1.,1.]),head_without_router=np.array([-1.,0.,1.,0.]),
  head_with_router=np.array([0.,-1.,0.,1.]),full_vs_cos=np.array([-1.,0.,0.,1.]))
 for ds in DS:
  arrays={};query_ids=None;inputs_by_seed=collections.defaultdict(list)
  for arm in ARMS:
   arrays[arm]={}
   for seed in range(3):
    item=entries[ds,arm,seed];r=item['result'];assert r['epochs']==20 and r['state']=='COMPLETE' and not r['test_opened']
    with np.load(item['score'],allow_pickle=False) as z:
     p,n=z['positive'],z['negative'];h=z['query_heads'] if 'query_heads' in z.files else None;hn=z['negative_heads'] if 'negative_heads' in z.files else None
    metric,contrib,ids=stats.contributions(p,n,'hgb_pubmed' if ds=='lastfm' else ds,h,hn)
    assert np.isfinite(p).all() and np.isfinite(n).all()
    if query_ids is None:query_ids=ids
    else:assert np.array_equal(ids,query_ids)
    reference=r['validation'];reference=reference.get('20',reference)
    err=max(abs(float(metric[k])-float(v)) for k,v in reference.items() if k in metric)
    assert err<1e-10,(ds,arm,seed,err)
    audit.append(dict(dataset=ds,arm=arm,seed=seed,max_replay_error=err))
    per.append(dict(dataset=ds,arm=arm,seed=seed,primary=metric['hits50' if ds=='collab' else 'mrr'],**metric))
    sources.append(dict(dataset=ds,arm=arm,seed=seed,reused=item['reused'],score=str(item['score'])))
    inputs_by_seed[seed].append(r.get('input_hashes',{}))
    for k,v in contrib.items():arrays[arm].setdefault(k,[]).append(v)
   arrays[arm]={k:np.stack(v) for k,v in arrays[arm].items()}
   block=[x for x in per if x['dataset']==ds and x['arm']==arm]
   for k in metric:
    vals=np.array([x[k] for x in block]);means.append(dict(dataset=ds,arm=arm,metric=k,mean=float(vals.mean()),sd=float(vals.std(ddof=1))))
  for seed,blocks in inputs_by_seed.items():
   common=set.intersection(*[set(x) for x in blocks])
   for key in common:assert len({x[key] for x in blocks})==1,(ds,seed,key)
  vectors=[];labels=[]
  for metric in ['primary','mrr','hits1']:
   cube=np.stack([arrays[a][metric] for a in ARMS])
   for name,coef in coefficients.items():
    diff=(cube*coef[:,None,None]).sum(0);sm=diff.mean(1)
    vectors.append(diff.mean(0));labels.append((metric,name,sm))
    for seed in range(3):seedrows.append(dict(dataset=ds,metric=metric,effect=name,seed=seed,value=float(sm[seed])))
  mat=np.stack(vectors,axis=1);rng=np.random.RandomState(20261065+DS.index(ds));draws=[]
  for lo in range(0,2000,16):
   ix=rng.randint(0,len(query_ids),size=(min(16,2000-lo),len(query_ids)));draws.append(mat[ix].mean(1))
  low,high=np.percentile(np.concatenate(draws),[2.5,97.5],axis=0)
  for j,(metric,name,sm) in enumerate(labels):
   effects.append(dict(dataset=ds,metric=metric,effect=name,value=float(sm.mean()),seed0=float(sm[0]),seed1=float(sm[1]),seed2=float(sm[2]),
    positive_seeds=int((sm>1e-12).sum()),sd_seed_deltas=float(sm.std(ddof=1)),ci95_low=float(low[j]),ci95_high=float(high[j]),queries=len(query_ids),
    bootstrap_replicates=2000,seed_columns_preserved=True,shared_query_draws=True,pointwise_descriptive_ci=True))
  hit='hits50' if ds=='collab' else 'hits1'
  for arm in ARMS[1:]:
   for seed in range(3):
    a,b=arrays[arm][hit][seed],arrays['M00'][hit][seed]
    damage.append(dict(dataset=ds,arm=arm,reference='M00',seed=seed,criterion=hit,rescued=int((a>b).sum()),damaged=int((a<b).sum()),queries=len(query_ids)))
  np.savez_compressed(str(P/('QUERY_CONTRIBUTIONS_'+ds+'.npz')),query_ids=query_ids,**{a+'__'+k:v for a,d in arrays.items() for k,v in d.items()})
  print(json.dumps(dict(dataset=ds,primary_effects=[e for e in effects if e['dataset']==ds and e['metric']=='primary'])),flush=True)
 csvout('ALL_PER_SEED_METRICS.csv',per);csvout('MEAN_SD_METRICS.csv',means);csvout('FACTORIAL_EFFECTS_PAIRED_QUERY_CI.csv',effects);csvout('PER_SEED_EFFECTS.csv',seedrows)
 csvout('SCORE_REPLAY_AUDIT.csv',audit);csvout('RESULT_SOURCES.csv',sources);csvout('RESCUE_AND_DAMAGE.csv',damage)
 (P/'COMPLETION.json').write_text(json.dumps(dict(cells=72,reused=39,new=33,test_opened=False,
  interpretation='same-split descriptive validation attribution; not independent datasets per seed, not a causal novelty proof',
  next='Review all main/simple/interaction effects before considering StageB; no automatic additional training'),indent=2),encoding='utf8')
 mirror=SRC/'analysis';mirror.mkdir(exist_ok=True)
 import shutil
 for f in P.iterdir():
  if f.suffix in ['.json','.csv']:shutil.copy2(str(f),str(mirror/f.name))
if __name__=='__main__':main()
