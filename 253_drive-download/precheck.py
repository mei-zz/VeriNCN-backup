"""Label-free SCESC feasibility gate before any neural training."""
import os
for key in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ.setdefault(key,'1')
import sys,json,time,csv,traceback
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
import numpy as np
import scipy.sparse as sp
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;PARENT=ROOT/'PAPER_OGBL_COLLAB_20261019';sys.path.insert(0,str(HERE));from null_reference import NullReference,unit
def write(name,value):
 p=HERE/name;p.parent.mkdir(exist_ok=True,parents=True);tmp=p.with_name(p.name+'.tmp');tmp.write_text(json.dumps(value,indent=2,allow_nan=False));os.replace(tmp,p)
def make_graph(n,edges):
 g=sp.csr_matrix((np.ones(2*len(edges)),(np.r_[edges[:,0],edges[:,1]],np.r_[edges[:,1],edges[:,0]])),shape=(n,n));g.sum_duplicates();g.data[:]=1;g.sort_indices();return g.indptr.astype(np.int64),g.indices.astype(np.int64)
def toy():
 n=48;rng=np.random.RandomState(20261021);angle=rng.uniform(0,2*np.pi,n);x=np.c_[np.ones(n),.2*np.cos(angle),.2*np.sin(angle)];x/=np.linalg.norm(x,axis=1,keepdims=True);edges=np.array([(i,(i+1)%40) for i in range(40)],np.int64);ptr,ix=make_graph(n,edges);ref=NullReference(x,ptr,ix);checks=supported=draws=0;error=0.
 pairs=[(0,1),(0,39),(1,2),(0,2),(0,10),(3,17),(11,27),(40,41),(0,40)]
 for u,v in pairs:
  z=ref.pair(u,v,True);zz=ref.pair(v,u,True);assert z['supported']==zz['supported'] and z['r']==zz['r']
  if z['supported']:
   supported+=1;assert z['correction']==zz['correction'] and z['excess']==zz['excess']
   cu,cv=z['contexts'];direct=-.5*(x[u]-x[v])@((cu['m']-cu['mu'])-(cv['m']-cv['mu']));error=max(error,abs(direct-z['excess']));assert abs(direct-z['excess'])<1e-12
   if u==40 and v==41:assert not np.any(cu['mu']) and not np.any(cv['mu'])
  removed=edges[~(((edges[:,0]==u)&(edges[:,1]==v))|((edges[:,0]==v)&(edges[:,1]==u)))];p2,i2=make_graph(n,removed);fresh=NullReference(x,p2,i2).pair(u,v,True);assert z['supported']==fresh['supported']
  if z['supported']:
   assert np.array_equal(z['contexts'][0]['mu'],fresh['contexts'][0]['mu']) and np.array_equal(z['contexts'][1]['mu'],fresh['contexts'][1]['mu'])
   for c1,c2 in zip(z['contexts'],fresh['contexts']):assert c1['reference_ids']==c2['reference_ids']
  draws+=sum(c['checks'] for c in z['contexts']);checks+=1
 assert supported>=5
 return dict(state='PASS',pairs=checks,supported=supported,exact_reference_draw_checks=draws,max_formula_error=error,target_edge_fresh_rebuild_exact=True,endpoint_swap_exact=True,zero_degree_exact=True,no_test=True)
def regression(train_x,train_y,valid_x,valid_y):
 if len(train_y)<30 or len(valid_y)<30:return dict(available=False)
 mu=train_x.mean(0);sd=train_x.std(0).clip(min=1e-8);tx=np.c_[np.ones(len(train_x)),(train_x-mu)/sd];vx=np.c_[np.ones(len(valid_x)),(valid_x-mu)/sd];coef=np.linalg.lstsq(tx,train_y,rcond=None)[0];pred=vx@coef;res=valid_y-pred;variance=np.mean((valid_y-valid_y.mean())**2)
 return dict(available=True,validation_r2=float(1-np.mean(res*res)/max(variance,1e-30)),relative_residual_rms=float(np.sqrt(np.mean(res*res))/max(np.std(valid_y),1e-15)),coefficients=coef.tolist(),fit='training feature values only; no link labels')
def main():
 (HERE/'reports').mkdir(exist_ok=True);t=time.perf_counter();write('STATUS.json',dict(state='FEASIBILITY_TOY',test_opened=False));sanity=toy();write('reports/TOY_SANITY.json',sanity)
 x=np.load(PARENT/'cache/x.npy').astype(np.float64);x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12);n=len(x);ptr=np.load(PARENT/'cache/ptr.npy');ix=np.load(PARENT/'cache/ix.npy');train=np.load(PARENT/'cache/train.npy');neg=np.load(PARENT/'cache/negative_seed0.npy');vp=np.load(PARENT/'cache/valid_pos.npy');vn=np.load(PARENT/'cache/valid_neg.npy')
 def key(pp):return np.minimum(pp[:,0],pp[:,1])*n+np.maximum(pp[:,0],pp[:,1])
 rng=np.random.RandomState(20261021);sets={}
 for name,pop in [('train',np.unique(np.r_[key(train),key(neg)])),('validation',np.unique(np.r_[key(vp),key(vn)]))]:sets[name]=pop[rng.choice(len(pop),2048,replace=False)]
 ref=NullReference(x,ptr,ix);items=[(name,int(k)) for name in ['train','validation'] for k in sets[name]];rows=[];examples=[];mu_u=[];mu_v=[];progress=0;failures=Counter();shuffle_perm=np.random.RandomState(20261021).permutation(x.shape[1])
 def work(item):
  name,k=item;u,v=divmod(k,n);return name,k,ref.pair(u,v,False)
 with ThreadPoolExecutor(max_workers=20) as ex:
  for name,k,z in ex.map(work,items):
   cu,cv=z['contexts'];ok=z['supported'];du=z['degree_u'];dv=z['degree_v'];base=[z['cos'],z['r'],np.log1p(du),np.log1p(dv),np.log1p(du+dv),np.log1p(abs(du-dv)),np.log1p(z['cn'])];row=dict(split=name,key=k,supported=ok,degree_u=du,degree_v=dv,cos=z['cos'],r=z['r'],correction=z['correction'],excess=z['excess'],bank1=z['bank1'],bank2=z['bank2'],base=base,four=z['four'].tolist())
   if ok:
    bg_u=cu['mu'];bg_v=cv['mu'];row['shuffled_correction']=float(.5*(x[z['u']]-x[z['v']])@(bg_u[shuffle_perm]-bg_v[shuffle_perm]));mu_u.append(bg_u.astype(np.float32));mu_v.append(bg_v.astype(np.float32))
   else:
    row['shuffled_correction']=None;mu_u.append(np.full(x.shape[1],np.nan,np.float32));mu_v.append(np.full(x.shape[1],np.nan,np.float32))
    for c in [cu,cv]:
     if not c['supported']:
      for reason in c['reason']:failures[(reason['degree_bin'],reason['similarity_bin'])]+=1
    if len(examples)<30:examples.append(dict(split=name,key=k,degree_u=du,degree_v=dv,u_reason=cu['reason'],v_reason=cv['reason']))
   rows.append(row);progress+=1
   if progress%128==0:write('STATUS.json',dict(state='FEATURE_PRECHECK',completed=progress,total=len(items),seconds=time.perf_counter()-t,test_opened=False));print('SCESC_PRECHECK',progress,len(items),flush=True)
 splitrows={name:[r for r in rows if r['split']==name] for name in sets};diagnostics={}
 for name,rr in splitrows.items():
  ok=[r for r in rr if r['supported']];a=np.array([r['bank1'] for r in ok]);b=np.array([r['bank2'] for r in ok]);e=np.array([r['correction'] for r in ok]);sh=np.array([r['shuffled_correction'] for r in ok]);noise=np.var(a-b)/4 if len(a) else 0.
  corr=float(np.corrcoef(a,b)[0,1]) if len(a)>1 and a.std()>1e-15 and b.std()>1e-15 else None
  diagnostics[name]=dict(pairs=len(rr),supported=len(ok),coverage=len(ok)/len(rr),correction_std=float(e.std()) if len(e) else 0.,bank_correlation=corr,mean_correction=float(e.mean()) if len(e) else None,estimated_full16_mc_noise_variance=float(noise),noise_fraction_of_full_variance=float(noise/max(np.var(e),1e-30)) if len(e) else None,coordinate_shuffle_changed_fraction=float(np.mean(abs(e-sh)>max(1e-7,.01*e.std()))) if len(e) else 0.,low_degree_pairs=sum(min(r['degree_u'],r['degree_v'])<4 for r in rr),low_degree_supported=sum(min(r['degree_u'],r['degree_v'])<4 for r in ok))
 tr=[r for r in splitrows['train'] if r['supported']];va=[r for r in splitrows['validation'] if r['supported']];reg={}
 for label,include_four in [('simple_r_cos_degree',False),('simple_plus_four_inner_products',True)]:
  tx=np.array([r['base']+(r['four'] if include_four else []) for r in tr]);vx=np.array([r['base']+(r['four'] if include_four else []) for r in va]);reg[label]=regression(tx,np.array([r['correction'] for r in tr]),vx,np.array([r['correction'] for r in va]))
 gate=dict(toy_pass=sanity['state']=='PASS',train_support=diagnostics['train']['coverage']>=.95,validation_support=diagnostics['validation']['coverage']>=.95,nonzero_correction=diagnostics['train']['correction_std']>1e-6,mc_stability=diagnostics['train']['bank_correlation'] is not None and diagnostics['train']['bank_correlation']>=.5,nonredundant=not any(v.get('available',False) and v['validation_r2']>=.9999 and v['relative_residual_rms']<=.01 for v in reg.values()))
 result=dict(state='COMPLETE',feature_precheck='PASS' if all(gate.values()) else 'NO_GO',gates=gate,diagnostics=diagnostics,redundancy=reg,unmatched_examples=examples,unmatched_stratum_counts=[dict(degree_bin=k[0],similarity_bin=k[1],failed_contexts=v) for k,v in failures.most_common(30)],seconds=time.perf_counter()-t,source='original train graph/node attributes only, candidate-local deletion',link_labels_used=False,test_opened=False,new_graph_split=False,neural_training_started=False)
 write('reports/FEATURE_PRECHECK.json',result);write('reports/SAMPLED_FEATURES.json',rows)
 np.savez_compressed(HERE/'reports/SAMPLED_NULL_VECTORS.npz',keys=np.array([r['key'] for r in rows]),mu_u=np.array(mu_u),mu_v=np.array(mu_v),coordinate_permutation=shuffle_perm)
 write('STATUS.json',dict(state='PRECHECK_PASS_AWAIT_EXECUTION' if all(gate.values()) else 'NO_GO_STOPPED_BEFORE_TRAINING',test_opened=False,completed_neural_runs=0));print(json.dumps(result))
if __name__=='__main__':
 try:main()
 except Exception:write('STATUS.json',dict(state='FAILED_IMPLEMENTATION',error=traceback.format_exc(),test_opened=False));raise
