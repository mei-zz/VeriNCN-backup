# coding: utf-8
"""Candidate/query rank rescue, fixed-score decomposition and CPU-probe audit."""
from pathlib import Path
import csv,json,importlib.util,collections,hashlib
import numpy as np
import scipy.sparse as sp
from audit66_prepare import OUT,SRC,DS
from attribution65_prepare import OUT as OLD
spec=importlib.util.spec_from_file_location('stats66',SRC/'probe66.py');st=importlib.util.module_from_spec(spec);spec.loader.exec_module(st)
A=OUT/'analysis';A.mkdir(exist_ok=True)
def csvout(name,rows):
 if not rows:return
 with (A/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)));w.writeheader();w.writerows(rows)
def js(name,j):(A/name).write_text(json.dumps(j,indent=2,ensure_ascii=False),encoding='utf8')
def score_index():
 rows=csv.DictReader((OLD/'analysis/RESULT_SOURCES.csv').open(encoding='utf-8-sig'));return {(x['dataset'],x['arm'],int(x['seed'])):Path(x['score']) for x in rows}

def query_view(ds,p,n,pf,heads=None,nh=None):
 n=np.asarray(n);np0=len(p);flat=np.r_[p,n.ravel()]
 if ds in ['hgb_pubmed','lastfm']:
  ids=np.unique(heads);ip=[];ineg=[];features=[];cn0=[]
  for h in ids:
   pp=np.flatnonzero(heads==h);nn=np.flatnonzero(nh==h)
   ip.append(pp[np.argmax(p[pp])]);ineg.append(np0+nn[np.argmax(n[nn])]);features.append(pf[pp].mean(0));cn0.append(bool(np.all(pf[pp,0]==0)))
  return ids,np.array(ip),np.array(ineg),np.array(features),np.array(cn0)
 if ds=='collab':
  threshold=np.argpartition(n,-50)[-50];ineg=np.repeat(np0+threshold,len(p))
 else:ineg=np0+np.arange(len(p))*n.shape[1]+np.argmax(n,1)
 return np.arange(len(p)),np.arange(len(p)),ineg,pf,pf[:,0]==0

def groups(features,cn0,cuts):
 # These are explanatory validation strata, never a fitted gate.
 return [('CN','0',cn0),('CN','non0',~cn0),('support','0',features[:,6]<1e-6),('support','1',(features[:,6]>0)&(features[:,6]<np.log(2.5))),('support','2+',features[:,6]>=np.log(2.5)),
  ('degree_min','low',features[:,3]<=cuts[0]),('degree_min','middle',(features[:,3]>cuts[0])&(features[:,3]<=cuts[1])),('degree_min','high',features[:,3]>cuts[1]),
  ('P3','zero',features[:,7]==0),('P3','nonzero',features[:,7]>0),('ALL','ALL',np.ones(len(cn0),bool))]

def typed_paths(d):
 edges=d['typed_visible_edges'];types=d['typed_node_types'];n=len(types);R=int(edges[:,1].max())+1;graphs={};schema={};aliases=[]
 for r in np.unique(edges[:,1]):
  e=edges[edges[:,1]==r];a,b=int(types[e[0,0]]),int(types[e[0,2]])
  assert np.all(types[e[:,0]]==a) and np.all(types[e[:,2]]==b)
  for inv in [False,True]:
   pair=e[:,[2,0]] if inv else e[:,[0,2]];key=(int(r),'inverse' if inv else 'forward')
   g=sp.csr_matrix((np.ones(len(pair)),(pair[:,0],pair[:,1])),shape=(n,n));g.sum_duplicates();g.data[:]=1;g.sort_indices()
   if inv and a==b and (g-graphs[(int(r),'forward')]).nnz==0:
    aliases.append(dict(relation=int(r),inverse_aliases_forward=True));continue
   graphs[key]=g;schema[key]=(b,a) if inv else (a,b)
 vp=d['typed_valid_positive'];vn=d['typed_valid_negative'];pp=np.r_[vp[:,[0,2]],vn[:,[0,2]]];target=int(vp[0,1]);ht,tt=int(types[vp[0,0]]),int(types[vp[0,2]])
 assert np.all(vp[:,1]==target) and np.all(vn[:,1]==target)
 assert np.all(types[pp[:,0]]==ht) and np.all(types[pp[:,1]]==tt)
 names=[];cols=[]
 for a,ga in graphs.items():
  if schema[a][0]!=ht:continue
  for b,gb in graphs.items():
   if schema[b]!=(schema[a][1],tt):continue
   reverse=gb.T.tocsr();reverse.sort_indices();counts=[]
   for u,v in pp:
    x=ga.indices[ga.indptr[u]:ga.indptr[u+1]];y=reverse.indices[reverse.indptr[v]:reverse.indptr[v+1]]
    counts.append(len(np.intersect1d(x,y,assume_unique=True)))
   names.append('%s:%s>%s:%s'%(a[0],a[1],b[0],b[1]));cols.append(counts)
 return np.asarray(cols,dtype=np.int32).T,names,dict(target_relation=target,head_type=ht,tail_type=tt,legal_two_step_paths=len(names),inverse_aliases=aliases,all_candidates_type_legal=True,source='visible training typed triples only',not_new_semantic_encoder=True)

def main():
 idx=score_index();summary=[];strata=[];margins=[];components=[];swap=[];replay=[];stability=[];probe=[];predict=[];redun=[];typed=[];calibration=[];boot=[]
 perquery=[];all_raw_metrics=[];probe_models=[];probe_warnings=[]
 for ds in DS:
  dataset_delta=[];allprobe={};all_swap={};typed_cache=None
  for seed in range(3):
   D=OUT/'data'/ds/('seed%d'%seed)
   with np.load(D/'DESCRIPTORS.npz',allow_pickle=False) as z:d={k:z[k] for k in z.files}
   pf=d['valid_positive_features'];nf=d['valid_negative_features'];h=d.get('valid_heads');hn=d.get('valid_negative_heads')
   raw={};parts={};contrib={};metric={}
   for arm in ['M00','M10','M01','M11']:
    with np.load(idx[ds,arm,seed],allow_pickle=False) as z:p=z['positive'].reshape(-1);n=z['negative'];raw[arm]=(p,n)
    mm,qq,ids=st.metric(p,n,ds,h,hn);metric[arm]=mm;contrib[arm]=qq;all_raw_metrics.append(dict(dataset=ds,arm=arm,seed=seed,**mm))
    if arm in ['M01','M11']:
     with np.load(D/(arm+'_VALID_PARTS.npz'),allow_pickle=False) as z:parts[arm]=np.r_[z['positive'],z['negative']]
     new=parts[arm][:,8];old=np.r_[p,n.ravel()];err=float(np.max(np.abs(new-old)))
     mm_new,_,_=st.metric(new[:len(p)],new[len(p):].reshape(n.shape),ds,h,hn)
     replay.append(dict(dataset=ds,arm=arm,seed=seed,max_abs_score_error=err,max_metric_error=max(abs(mm_new[k]-mm[k]) for k in mm),neural_parameters_unchanged=True))
   p,n=raw['M01'];ids,ip,ineg,qf,cn0=query_view(ds,p,n,pf,h,hn);cuts=np.quantile(d['train_positive_features'][:,3],[1/3,2/3]);gg=groups(qf,cn0,cuts)
   # Main comparison and all four scientific arms, preserving original ranking.
   for a,b in [('M11','M01'),('M11','M00'),('M01','M00'),('M10','M00'),('M11','M10')]:
    da=contrib[a]-contrib[b];aa=metric[a];bb=metric[b]
    if ds=='collab':ha=contrib[a];hb=contrib[b]
    else:ha=(contrib[a]==1).astype(float);hb=(contrib[b]==1).astype(float)
    for field,label,mask in gg:
     count=int(mask.sum())
     if not count:continue
     rescued=int(((ha>hb)&mask).sum());damaged=int(((ha<hb)&mask).sum());wrong=int(((hb==0)&mask).sum());correct=int(((hb==1)&mask).sum())
     strata.append(dict(dataset=ds,seed=seed,method=a,reference=b,field=field,group=label,queries=count,primary_delta=float(da[mask].mean()),
      rank_improved=int(((da>1e-12)&mask).sum()),rank_worsened=int(((da< -1e-12)&mask).sum()),rescued=rescued,damaged=damaged,
      rescue_rate=rescued/wrong if wrong else None,damage_rate=damaged/correct if correct else None))
     if field=='ALL':summary.append(strata[-1])
   delta=contrib['M11']-contrib['M01'];dataset_delta.append(delta)
   F,H=parts['M11'],parts['M01'];eF,eH=F[:,1:4],H[:,1:4];aF,aH=F[:,4:7],H[:,4:7]
   terms=dict(backbone=F[:,0]-H[:,0],head=F[:,7]-H[:,7],route=.5*((aF-aH)*(eF+eH)).sum(1),experts=.5*((aF+aH)*(eF-eH)).sum(1))
   original_delta=np.r_[raw['M11'][0]-p,raw['M11'][1].ravel()-n.ravel()]
   remainder=original_delta-sum(terms.values());margin_terms={k:v[ip]-v[ineg] for k,v in terms.items()}
   for label,mask in [('RESCUED_RANK',delta>1e-12),('DAMAGED_RANK',delta< -1e-12),('UNCHANGED',np.abs(delta)<=1e-12),('ALL',np.ones(len(delta),bool))]:
    if not mask.any():continue
    components.append(dict(dataset=ds,seed=seed,group=label,queries=int(mask.sum()),
     **{k+'_margin_delta':float(v[mask].mean()) for k,v in margin_terms.items()},
     fixed_witness_margin_delta=float((original_delta[ip]-original_delta[ineg])[mask].mean()),
     max_component_sum_error=float(np.abs(remainder).max())))
   # Raw score shifts versus normalized same-model margins distinguish scale
   # change from rank change; score moments are fitted on training scores only.
   train={}
   for arm in ['M01','M11']:
    with np.load(D/(arm+'_TRAIN_SCORES.npz'),allow_pickle=False) as z:train[arm]=np.r_[z['positive'],z['negative']]
   normH=max(float(train['M01'].std()),1e-6);normF=max(float(train['M11'].std()),1e-6)
   smH=np.r_[p,n.ravel()];smF=np.r_[raw['M11'][0],raw['M11'][1].ravel()]
   oldmargin=smH[ip]-smH[ineg];newmargin=smF[ip]-smF[ineg]
   for field,label,mask in gg:
    if not mask.any():continue
    margins.append(dict(dataset=ds,seed=seed,field=field,group=label,queries=int(mask.sum()),
     positive_score_shift=float((smF[ip]-smH[ip])[mask].mean()),reference_hard_negative_shift=float((smF[ineg]-smH[ineg])[mask].mean()),
     raw_fixed_witness_margin_delta=float((newmargin-oldmargin)[mask].mean()),
     train_scale_normalized_margin_delta=float((newmargin/normF-oldmargin/normH)[mask].mean())))
   for name,cf in [('HEAD_WITH_FULL_ALPHA',smH+((aF-aH)*eH).sum(1)),('FULL_WITH_HEAD_ALPHA',smF+((aH-aF)*eF).sum(1))]:
    mm,qq,_=st.metric(cf[:len(p)],cf[len(p):].reshape(n.shape),ds,h,hn);base='M01' if name.startswith('HEAD') else 'M11'
    swap.append(dict(dataset=ds,seed=seed,intervention=name,reference=base,primary_delta=float((qq-contrib[base]).mean()),**mm));all_swap.setdefault(name,[]).append(qq)
   # Score calibration alone (strictly increasing map) cannot change the
   # individual model's within-query ranks. Record actual affine moments.
   for arm in ['M01','M11']:
    pp,nn=raw[arm];calibration.append(dict(dataset=ds,seed=seed,arm=arm,train_score_mean=float(train[arm].mean()),train_score_std=float(train[arm].std()),
     valid_positive_mean=float(pp.mean()),valid_negative_mean=float(nn.mean()),positive_negative_mean_gap=float(pp.mean()-nn.mean()),
     monotone_calibration_preserves_individual_ranking=True))
   if ds in ['hgb_pubmed','lastfm']:
    if typed_cache is None:
     pathmat,pathnames,meta=typed_paths(d);typed_cache=(pathmat,pathnames,meta);np.savez_compressed(A/('LEGAL_TYPED_PATH_COUNTS_'+ds+'.npz'),counts=pathmat,names=np.array(pathnames));js('TYPED_PATH_SCHEMA_'+ds+'.json',meta)
    pathmat,pathnames,meta=typed_cache
    for c,name in enumerate(pathnames):
     covered=pathmat[ip,c]>0
     for tag,mask in [('covered',covered),('absent',~covered)]:
      if mask.any():typed.append(dict(dataset=ds,seed=seed,path=name,group=tag,queries=int(mask.sum()),FULL_minus_HEAD_primary=float(delta[mask].mean()),rank_improved=int(((delta>0)&mask).sum()),rank_damaged=int(((delta<0)&mask).sum())))
   cp=D/'CPU_PROBE';result=json.loads((cp/'RESULT.json').read_text());predict.append(dict(dataset=ds,seed=seed,**result['benefit_predictability']));redun.append(dict(dataset=ds,seed=seed,**result['response_redundancy']))
   for model in result['models']:probe_models.append(dict(dataset=ds,seed=seed,**model))
   if result['warnings']:probe_warnings.append(dict(dataset=ds,seed=seed,warnings=result['warnings']))
   for name,mm in result['methods'].items():probe.append(dict(dataset=ds,seed=seed,method=name,primary=float(mm['hits50' if ds=='collab' else 'mrr']),**mm))
   with np.load(cp/'VALID_QUERY_CONTRIBUTIONS.npz',allow_pickle=False) as z:
    assert np.array_equal(z['query_ids'],ids)
    for name in st.METHODS:allprobe.setdefault(name,[]).append(z[name].copy())
   perquery.append(dict(dataset=ds,seed=seed,queries=len(delta),cn0=int(cn0.sum())))
  arr=np.stack(dataset_delta);sgn=np.sign(np.where(np.abs(arr)<1e-12,0,arr))
  for field,mask in [('ALL',np.ones(arr.shape[1],bool)),('CN0',cn0),('NON_CN0',~cn0)]:
   stability.append(dict(dataset=ds,group=field,queries=int(mask.sum()),all3_improved=int(((sgn>0).all(0)&mask).sum()),all3_damaged=int(((sgn<0).all(0)&mask).sum()),
    signs_conflict=int(((sgn>0).any(0)&(sgn<0).any(0)&mask).sum()),all3_unchanged=int(((sgn==0).all(0)&mask).sum()),
    mean_delta=float(arr[:,mask].mean()) if mask.any() else None))
  allprobe={k:np.stack(v) for k,v in allprobe.items()};pairs=[('CONDITIONAL_DELTA_X_STATE',b) for b in ['PLAIN_LOGISTIC','ADDITIVE_STATE','PERMUTED_STATE_CONTROL','HEAD_ONLY','FULL','FIXED_MEAN']]+[('PLAIN_LOGISTIC',b) for b in ['HEAD_ONLY','FULL']]
  vec=np.stack([(allprobe[a]-allprobe[b]).mean(0) for a,b in pairs],1);rng=np.random.RandomState(20261066+DS.index(ds));draw=[]
  for lo in range(0,2000,16):
   ix=rng.randint(0,vec.shape[0],size=(min(16,2000-lo),vec.shape[0]));draw.append(vec[ix].mean(1))
  low,high=np.percentile(np.concatenate(draw),[2.5,97.5],axis=0)
  for j,(a,b) in enumerate(pairs):
   seedmeans=(allprobe[a]-allprobe[b]).mean(1);boot.append(dict(dataset=ds,method=a,reference=b,mean_delta=float(seedmeans.mean()),seed0=float(seedmeans[0]),seed1=float(seedmeans[1]),seed2=float(seedmeans[2]),positive_seeds=int((seedmeans>1e-12).sum()),ci95_low=float(low[j]),ci95_high=float(high[j]),queries=vec.shape[0],pointwise_unadjusted=True,seed_columns_preserved=True))
  print(json.dumps(dict(dataset=ds,probe_primary_means={k:float(v.mean()) for k,v in allprobe.items()},full_head_signs=stability[-3:])),flush=True)
 for name,rows in [('BASELINE_72_METRIC_REPLAY.csv',all_raw_metrics),('CONTEXT_RANK_RESCUE_ANALYSIS.csv',summary),('CONTEXT_DAMAGE_AND_STRATA.csv',strata),('SCORE_MARGIN_ANALYSIS.csv',margins),('FROZEN_COMPONENT_MARGIN_DECOMPOSITION.csv',components),('FROZEN_ROUTER_SWAP.csv',swap),('COMPONENT_REPLAY_AUDIT.csv',replay),('CROSS_SEED_QUERY_STABILITY.csv',stability),('TRAIN_ONLY_CONDITIONAL_PROBE_PER_SEED.csv',probe),('PROBE_PAIRED_QUERY_CI.csv',boot),('BENEFIT_SIGN_PREDICTABILITY.csv',predict),('RESPONSE_REDUNDANCY.csv',redun),('LEGAL_TYPED_PATH_STRATA.csv',typed),('SCORE_SCALE_AND_CALIBRATION.csv',calibration)]:csvout(name,rows)
 js('CPU_PROBE_MODEL_RECORDS.json',probe_models);js('CPU_FIT_WARNINGS.json',probe_warnings);js('QUERY_COUNTS.json',perquery)
 js('NUMERIC_COMPLETION.json',dict(original_models=72,frozen_checkpoint_passes=36,cpu_seed_blocks=18,test_opened=False,neural_training=0,
  component_score_max_error=max(r['max_abs_score_error'] for r in replay),component_metric_max_error=max(r['max_metric_error'] for r in replay),bootstrap_replicates=2000))
if __name__=='__main__':main()
