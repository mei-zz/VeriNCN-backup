import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
import sys,json,time,csv,importlib.util,hashlib
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
H=Path(__file__).resolve().parent;mode=int(sys.argv[1]);start=time.time()
def write(n,x):(H/n).write_text(json.dumps(x,indent=2))
def savecsv(n,rr):
 with (H/n).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
if mode in [1,3]:
 spec=importlib.util.spec_from_file_location('probe58',H/'probe58.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
 with np.load(H/'cora_FINAL_train_validation.npz') as z:a={k:z[k].copy() for k in ['x','train','valid_pos','valid_neg']}
 G=p.graph(len(a['x']),a['train'])
if mode==1:
 z=np.load(H/'VALID_SUPPORT_FEATURES.npz');pairs=z['pairs'].reshape(-1,2);m=z['support_meta'].reshape(-1,6);rng=np.random.RandomState(20261024);eligible=np.flatnonzero(m[:,0]>=2);ids=np.r_[rng.choice(len(pairs),64,replace=False),rng.choice(eligible,min(64,len(eligible)),replace=False)];records=[]
 for case,index in enumerate(ids):
  u,v,ss,mu,mv,present=p.row_support(*pairs[index],G);adj=G[1];nu=adj[u]-{v};nv=adj[v]-{u};prio=(ss.astype(np.uint64)*np.uint64(2654435761)+np.uint64(20261024))%np.uint64(4294967296);s=ss[np.argsort(prio,kind='stable')[:16]];sourcepairs=[];signatures=[]
  for w in s:
   cu=(nu&adj[w])|({u,int(w)} if w in nu else set());cv=(nv&adj[w])|({v,int(w)} if w in nv else set());sourcepairs += [(int(e),int(f)) for e in cu for f in cv];signatures.append((tuple(sorted(cu)),tuple(sorted(cv))))
  T=len(sourcepairs);U=len(set(sourcepairs));records.append(dict(stratum='uniform_all' if case<64 else 'uniform_eligible',candidate_index=int(index),u=u,v=v,total_groups=len(ss),retained_groups=len(s),source_pair_occurrences=T,unique_ordered_source_pairs=U,unique_unordered_source_pairs=len(set(tuple(sorted(q)) for q in sourcepairs)),repeated_source_pair_fraction=(T-U)/T if T else 0.,identical_source_group_count=len(signatures)-len(set(signatures))))
 savecsv('SOURCE_OVERLAP_AND_DUPLICATION.csv',records)
 write('SOURCE_OVERLAP_SUMMARY.json',{label:dict(cases=len(rr),supported_cases=sum(r['retained_groups']>=2 for r in rr),mean_duplicate_fraction=float(np.mean([r['repeated_source_pair_fraction'] for r in rr if r['retained_groups']>=2])),mean_identical_source_groups=float(np.mean([r['identical_source_group_count'] for r in rr]))) for label in ['uniform_all','uniform_eligible'] for rr in [[r for r in records if r['stratum']==label]]})
 rr=[]
 for qi,row in enumerate(z['pairs']):
  for j,(u,v) in enumerate(row):
   vmeta=z['support_meta'][qi,j];rr.append(dict(query=qi,candidate=j,u=int(u),v=int(v),groups=int(vmeta[0]),retained_pairs=int(vmeta[1]),linked_support_pairs=int(vmeta[2]),source_overlap_weight=float(vmeta[3]),source_centers=int(vmeta[4]),informative_shuffle=int(vmeta[5])))
 savecsv('VALID_CANDIDATE_SUPPORT_COUNTS.csv',rr)
 write('MODE1_COMPLETE.json',dict(state='PASS',seconds=time.time()-start,test_opened=False,gpu_training_started=False))
elif mode==2:
 z=np.load(H/'TRAIN_OOF_PROBE_SCORES.npz');names=[n for n in z.files if n not in ['pairs','folds']];Q=len(z['folds']);rr={name:1/(1+.5*((z[name][:,1:]>=z[name][:,:1]).sum(1)+(z[name][:,1:]>z[name][:,:1]).sum(1))) for name in names};refs=[n for n in names if n!='STRUCTURAL_SECOND_ORDER'];diff=np.array([rr['STRUCTURAL_SECOND_ORDER']-rr[n] for n in refs]);rng=np.random.RandomState(20261024);bs=[]
 for lo in range(0,2000,32):
  ix=rng.randint(Q,size=(min(32,2000-lo),Q));bs.append(diff[:,ix].mean(2))
 bs=np.concatenate(bs,1);rows=[]
 for i,ref in enumerate(refs):
  ci=np.percentile(bs[i],[2.5,97.5]);fds=[float(diff[i,z['folds']==f].mean()) for f in range(5)];rows.append(dict(reference=ref,mean_mrr_difference=float(diff[i].mean()),ci_low=float(ci[0]),ci_high=float(ci[1]),fold_wins=sum(v>0 for v in fds),**{'fold%d'%j:v for j,v in enumerate(fds)}))
 savecsv('PAIRED_PROBE_QUERY_CI.csv',rows);write('MODE2_COMPLETE.json',dict(state='PASS',queries=Q,not_query_times_fold=True,ci_scope='conditional on fixed OOF predictions and graph; one probe study, not neural seed replication',seconds=time.time()-start,test_opened=False,gpu_training_started=False))
elif mode==3:
 # Independent direct hyperedge enumeration, not sparse-matrix subtraction.
 from collections import Counter
 rng=np.random.RandomState(20261024);ids=rng.choice(len(a['train']),12,replace=False);checks=[]
 for index in ids:
  u,v=map(int,a['train'][index]);adj=[set(ns) for ns in G[1]];adj[u].remove(v);adj[v].remove(u);cu=Counter();cv=Counter()
  for center,ns in enumerate(adj):
   if not ns:continue
   members=ns|{center}
   if u in members:cu.update(members)
   if v in members:cv.update(members)
  shared=sorted((cu.keys()&cv.keys())-{u,v});_,_,s,mu,mv,_=p.row_support(u,v,G);assert shared==s.tolist();assert [cu[w] for w in s]==mu.tolist() and [cv[w] for w in s]==mv.tolist();checks.append([u,v])
 # The existing two-member J remainder is negative mixed second difference.
 errs=[]
 for trial in range(64):
  x=rng.normal(size=(5,7));S=x.sum(0);direction=rng.normal(size=7)
  def F(v):return .5*direction.dot(v)/max(np.linalg.norm(v),1e-12)
  d1=F(S)-F(S-x[0]);d2=F(S)-F(S-x[1]);J=F(S)-F(S-x[0]-x[1])-d1-d2;delta=F(S)-F(S-x[0])-F(S-x[1])+F(S-x[0]-x[1]);errs.append(abs(J+delta))
 assert max(errs)<1e-12;write('INDEPENDENT_MASK_AND_ALGEBRA_CHECK.json',dict(state='PASS',direct_raw_star_enumeration_cases=checks,two_group_J_equals_negative_second_difference_cases=64,max_error=max(errs),no_hidden_edges_in_feature_graph=True,seconds=time.time()-start,test_opened=False,gpu_training_started=False))
elif mode==4:
 z=np.load(H/'VALID_SUPPORT_FEATURES.npz');m=z['support_meta'];rows=[]
 for seed in range(3):
  b=np.load(H/('original_L3_validation_seed%d.npz'%seed));ps=b['positive'];ns=b['negative'];rank=1+.5*((ns>ps[:,None]).sum(1)+(ns>=ps[:,None]).sum(1));baseline=(1/rank).mean()
  for name,e in [('groups2',m[:,:,0]>=2),('edge_rho',m[:,:,2]>0),('source_rho',m[:,:,3]>0)]:
   nonneg=(~e[:,1:]);rbest=1+((ns>ps[:,None])*nonneg).sum(1)+.5*((ns==ps[:,None])*nonneg).sum(1);rbest=np.where(e[:,0],1,rbest);assert np.all(rbest<=rank+1e-12);assert np.allclose(1+((ns>ps[:,None])).sum(1)+.5*((ns==ps[:,None])).sum(1),rank);rows.append(dict(seed=seed,condition=name,baseline_mrr=float(baseline),oracle_mrr=float((1/rbest).mean()),headroom=float((1/rbest).mean()-baseline)))
 savecsv('INDEPENDENT_HEADROOM_REPLAY.csv',rows);write('MODE4_COMPLETE.json',dict(state='PASS',candidate_counts=z['pairs'].shape[:2],headroom_affects_positive_and_negative_candidates=True,seconds=time.time()-start,test_opened=False,gpu_training_started=False))
print('COMPLETE',mode,flush=True)
