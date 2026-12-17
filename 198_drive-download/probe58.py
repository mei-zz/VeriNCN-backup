"""CPU-only COSI feasibility probes; no neural models or test access."""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ[k]='1'
from pathlib import Path
import json,time,hashlib,csv
import numpy as np
from scipy.sparse import csr_matrix,diags
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score,average_precision_score
H=Path(__file__).resolve().parent;ROOT=H.parent;K=16;UP=np.triu_indices(4);START=time.time()
def write(n,v):(H/n).write_text(json.dumps(v,indent=2))
def ah(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def csvout(n,rr):
 with (H/n).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
def graph(n,tr):
 a=csr_matrix((np.ones(2*len(tr),np.int64),(np.r_[tr[:,0],tr[:,1]],np.r_[tr[:,1],tr[:,0]])),shape=(n,n));a.sort_indices();adj=[set(a.indices[a.indptr[i]:a.indptr[i+1]]) for i in range(n)];deg=np.diff(a.indptr);inc=a+diags((deg>0).astype(np.int64));co=(inc@inc.T).tocsr();co.sort_indices();return a,adj,deg,co
def row_support(u,v,G):
 a,adj,deg,co=G;u,v=sorted([int(u),int(v)]);ru=co.getrow(u);rv=co.getrow(v);shared=np.intersect1d(ru.indices,rv.indices);shared=shared[(shared!=u)&(shared!=v)];mu=ru.data[np.searchsorted(ru.indices,shared)].copy();mv=rv.data[np.searchsorted(rv.indices,shared)].copy();present=v in adj[u]
 if present:mu-=np.fromiter((w in adj[v] for w in shared),dtype=np.int64,count=len(shared));mv-=np.fromiter((w in adj[u] for w in shared),dtype=np.int64,count=len(shared))
 mask=(mu>0)&(mv>0);return u,v,shared[mask],mu[mask],mv[mask],present
def feature(pair,G,x,sums):
 a,adj,deg,co=G;u,v,ss,mu,mv,present=row_support(*pair,G);nu=adj[u]-{v};nv=adj[v]-{u};cn=sorted(nu&nv);du=len(nu);dv=len(nv)
 su=sums[u]-int(present)*x[v];sv=sums[v]-int(present)*x[u];su=su/max(np.linalg.norm(su),1e-12);sv=sv/max(np.linalg.norm(sv),1e-12);cos=float(x[u]@x[v]);r=.5*((x[u]@sv+x[v]@su)-(x[u]@su+x[v]@sv));base=np.array([cos,r])
 full=len(ss);priority=(ss.astype(np.uint64)*np.uint64(2654435761)+np.uint64(20261024))%np.uint64(4294967296);keep=np.argsort(priority,kind='stable')[:K];s=ss[keep];aa=np.log1p(mu[keep]);bb=np.log1p(mv[keep]);z=np.c_[aa+bb,np.abs(aa-bb),aa*bb,np.log1p(deg[s])]
 additive=np.r_[np.log1p(full),np.log1p(len(s)),z.sum(0),z.mean(0) if len(s) else np.zeros(4),z.max(0) if len(s) else np.zeros(4)]
 R=np.zeros((len(s),len(s)));O=R.copy();sources=[]
 for i,w in enumerate(s):
  cu=(nu&adj[w])|({u,int(w)} if w in nu else set());cv=(nv&adj[w])|({v,int(w)} if w in nv else set());assert len(cu)==mu[keep[i]] and len(cv)==mv[keep[i]];sources.append(cu|cv)
 for i in range(len(s)):
  for j in range(i+1,len(s)):
   R[i,j]=R[j,i]=float(s[j] in adj[s[i]]);union=sources[i]|sources[j];O[i,j]=O[j,i]=len(sources[i]&sources[j])/max(len(union),1)
 pairs=len(s)*(len(s)-1)/2
 def tensor(rho):return ((z.T@rho@z)/2/max(pairs,1))[UP] if len(s) else np.zeros(10)
 allrho=np.ones_like(R)-np.eye(len(s));allpair=tensor(allrho)
 lcl=sum(len(adj[w]&set(cn)) for w in cn)/2;aa_score=sum(1/np.log(max(int(deg[w]),2)) for w in cn);ra_score=sum(1/max(int(deg[w]),1) for w in cn)
 ordinary=np.r_[np.log1p([min(du,dv),max(du,dv),len(cn),aa_score,ra_score,lcl]),np.log1p(R.sum()/2),O.sum()/2/max(pairs,1)]
 rng=np.random.RandomState((u*1000003+v*9176+20261024)&0xffffffff);perm=rng.permutation(len(s));structured=np.r_[tensor(R),tensor(O)];shuffled=np.r_[tensor(R[np.ix_(perm,perm)]),tensor(O[np.ix_(perm,perm)])]
 out=np.r_[base,additive,ordinary,allpair,structured,shuffled];meta=np.array([full,pairs,R.sum()/2,O.sum()/2,len(set().union(*sources)) if sources else 0,float(np.max(np.abs(structured-shuffled))>1e-9)])
 assert np.isfinite(out).all();return out,meta
def features(pairs,G,x):
 sums=G[0].dot(x);out=[];meta=[]
 for i,pair in enumerate(pairs):
  f,m=feature(pair,G,x,sums);out.append(f);meta.append(m)
  if i%4096==0:write('STATUS.json',dict(state='CPU_PRECHECK',rows=i,total=len(pairs),seconds=time.time()-START,gpu_training_started=False,test_opened=False))
 return np.array(out),np.array(meta)
def rankmetrics(sc,y):
 ps=sc[:,0];ns=sc[:,1:];rank=1+.5*((ns>=ps[:,None]).sum(1)+(ns>ps[:,None]).sum(1));return dict(mrr=float((1/rank).mean()),auc=float(roc_auc_score(y,sc.ravel())),ap=float(average_precision_score(y,sc.ravel())))
def run():
 ds='cora'
 with np.load(ROOT/'HYPERGRAPH_RESEARCH/PBD_V30B/sealed_inputs/cora.npz') as z:
  assert set(z.files)=={'x','train','valid_pos','valid_neg'};a={k:z[k].copy() for k in z.files}
 x=a['x'].astype(np.float64);x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12);tr=a['train'].astype(np.int64);n=len(x);G=graph(n,tr)
 # Reuse actual candidates from the original training schedule; never hidden pools.
 plan=np.load(ROOT/'BUDGET20_20261017/schedules/cora/negatives_seed0.npy',mmap_mode='r');assert plan.shape[1]==2*len(tr)
 pos=tr.copy();neg=np.stack([plan[0,:len(tr)],plan[0,len(tr):],plan[1,:len(tr)]],axis=1).astype(np.int64);q=np.concatenate([pos[:,None,:],neg],axis=1).astype(np.int64);Q=len(q)
 positive_keys=set((np.minimum(tr[:,0],tr[:,1])*n+np.maximum(tr[:,0],tr[:,1])).tolist());assert not positive_keys.intersection((np.minimum(neg[:,:,0],neg[:,:,1])*n+np.maximum(neg[:,:,0],neg[:,:,1])).ravel().tolist())
 baseline100=ROOT/'SOC_ATTRIBUTION100_20261020/results/cora/NO_SOC'
 use100=all((baseline100/('seed%d'%s)/'result.json').exists() for s in range(3))
 if use100:
  for seed in range(3):assert json.loads((baseline100/('seed%d'%seed)/'result.json').read_text())['input_hashes']=={k:ah(v) for k,v in a.items()}
 # Join query groups sharing any candidate identity, preventing cross-fold duplicates.
 parent=np.arange(Q)
 def find(i):
  while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
  return i
 seen={}
 for i,row in enumerate(q):
  for u,v in row:
   key=min(u,v)*n+max(u,v)
   if key in seen:parent[find(i)]=find(seen[key])
   else:seen[key]=i
 groups={}
 for i in range(Q):groups.setdefault(find(i),[]).append(i)
 folds=np.zeros(Q,np.int64);counts=np.zeros(5,np.int64);rng=np.random.RandomState(20261024)
 for ids in sorted(groups.values(),key=lambda ids:(-len(ids),rng.random_sample())):
  fold=int(np.argmin(counts));folds[ids]=fold;counts[fold]+=len(ids)
 write('INPUT_AUDIT.json',dict(dataset=ds,nodes=n,train_positive=Q,train_negative_per_query=3,negative_source='originalseed0 epoch0 two blocks plus epoch1 firstblock; no new sampler',original_train_hash=ah(tr),train_negative_hash=ah(neg),probe_folds=5,fold_queries=counts.tolist(),original_l3_baseline='original scalarL3 NO_SOC final100' if use100 else 'CONTRAST_JOINT final20',node_feature_hash=ah(a['x']),test_opened=False))
 # Exact fresh-rebuild and symmetry checks on graph interventions.
 toy=[];sums=G[0].dot(x)
 for u,v in tr[:12]:
  f,m=feature((u,v),G,x,sums);f2,m2=feature((v,u),G,x,sums);g2=graph(n,tr[~np.all(tr==[u,v],axis=1)]);ff,mm=feature((u,v),g2,x,g2[0].dot(x));assert np.allclose(f,ff,atol=1e-9) and np.allclose(m,mm) and np.array_equal(f,f2);toy.append([int(u),int(v)])
 write('MASK_AND_SYMMETRY.json',dict(state='PASS',fresh_rebuild_cases=len(toy),fold_graphs_remove_all_heldout_train_positives=True,normalization='fold-local scaler; native attributes normalized without labels',test_opened=False))
 # Probe dimensions fixed before labels are fitted.
 P={'L3_INPUT_ONLY':np.arange(2),'ADDITIVE':np.arange(16),'CN_AA_RA_CH_AND_COUNTS':np.arange(24),'BILINEAR':np.arange(34),'STRUCTURAL_SECOND_ORDER':np.arange(54),'PAIR_SHUFFLE':np.r_[np.arange(34),np.arange(54,74)]};oof={k:np.zeros((Q,4)) for k in P};cv=[];foldchecks=[]
 for fold in range(5):
  hold=folds==fold;gf=graph(n,tr[~hold]);X,M=features(q.reshape(-1,2),gf,x);assert X.shape[1]==74
  use=np.repeat(~hold,4);yy=np.tile([1,0,0,0],Q);val=np.repeat(hold,4)
  heldkeys=set((np.minimum(tr[hold,0],tr[hold,1])*n+np.maximum(tr[hold,0],tr[hold,1])).tolist());graphkeys=set((np.minimum(tr[~hold,0],tr[~hold,1])*n+np.maximum(tr[~hold,0],tr[~hold,1])).tolist());assert not(heldkeys&graphkeys)
  for name,cols in P.items():
   scaler=StandardScaler().fit(X[use][:,cols]);model=LogisticRegression(C=1.,max_iter=1000,solver='lbfgs',class_weight='balanced').fit(scaler.transform(X[use][:,cols]),yy[use]);pred=model.decision_function(scaler.transform(X[val][:,cols])).reshape(-1,4);oof[name][hold]=pred;cv.append(dict(fold=fold,model=name,queries=int(hold.sum()),**rankmetrics(pred,yy[val])))
  foldchecks.append(dict(fold=fold,graph_edges=int((~hold).sum()),hidden_train_edges_absent=True));write('FOLD_PROGRESS.json',dict(completed_folds=fold+1,total=5,seconds=time.time()-START,test_opened=False));print('FOLD_COMPLETE',fold,flush=True)
 np.savez_compressed(H/'TRAIN_OOF_PROBE_SCORES.npz',pairs=q,folds=folds,**oof);csvout('PROBE_FOLD_RESULTS.csv',cv);summary=[dict(model=name,**rankmetrics(sc,np.tile([1,0,0,0],Q))) for name,sc in oof.items()];csvout('PROBE_OOF_RESULTS.csv',summary)
 # Validation is used only for coverage/oracle diagnostics, never probe fitting.
 vp=a['valid_pos'];vn=a['valid_neg'];assert vn.shape[0]==len(vp);pq=np.concatenate([vp[:,None,:],vn],1);XF,MF=features(pq.reshape(-1,2),G,x);MF=MF.reshape(len(vp),pq.shape[1],-1);np.savez_compressed(H/'VALID_SUPPORT_FEATURES.npz',pairs=pq,features=XF.reshape(len(vp),pq.shape[1],-1),support_meta=MF)
 headroom=[];coverage=[]
 for seed in range(3):
  baseline=baseline100/('seed%d'%seed)/'validation_epoch100.npz' if use100 else ROOT/'L2_JOINT_OPTIMIZATION_20261019/results/cora'/('seed_%d'%seed)/'CONTRAST_JOINT/validation_scores_epoch20.npz'
  with np.load(baseline) as z:ps=z['positive'];ns=z['negative']
  assert ns.shape==vn.shape[:2] and ps.shape==(len(vp),)
  rank=1+.5*((ns>=ps[:,None]).sum(1)+(ns>ps[:,None]).sum(1));hard=np.argmax(ns,axis=1);wrong=rank>1
  for name,eligible in [('two_natural_groups',MF[:,:,0]>=2),('two_groups_with_observed_edge_rho',MF[:,:,2]>0),('two_groups_with_source_overlap_rho',MF[:,:,3]>0)]:
   best=1+.5*(((ns>=ps[:,None])*(~eligible[:,1:])).sum(1)+((ns>ps[:,None])*(~eligible[:,1:])).sum(1));best[eligible[:,0]]=1
   headroom.append(dict(seed=seed,condition=name,baseline_mrr=float((1/rank).mean()),oracle_mrr=float((1/best).mean()),maximum_delta_mrr=float((1/best-1/rank).mean()),oracle_scope='relaxed query-wise oracle; not achievable performance or training labels'))
   coverage.append(dict(seed=seed,condition=name,positive_coverage=float(eligible[:,0].mean()),negative_coverage=float(eligible[:,1:].mean()),wrong_positive_coverage=float(eligible[wrong,0].mean()) if wrong.any() else None,highest_negative_coverage=float(eligible[np.arange(len(vp)),hard+1].mean()),wrong_query_either_side_eligible=float((eligible[wrong,0]|eligible[wrong,1:].any(1)).mean()) if wrong.any() else None))
 csvout('CORRECTABLE_MRR_HEADROOM.csv',headroom);csvout('SUPPORT_COVERAGE.csv',coverage)
 write('SUPPORT_DISTRIBUTION.json',dict(full_group_count_quantiles=np.quantile(MF[:,:,0].ravel(),[0,.25,.5,.75,.9,.99,1]).tolist(),multi_group_fraction=float((MF[:,:,0]>=2).mean()),retained_group_cap=K,retained_pair_cap=K*(K-1)//2,source_overlap_fraction=float((MF[:,:,3]>0).mean()),informative_pair_shuffle_fraction=float(MF[:,:,5].mean()),all_sources_deterministic_raw_star=True,supports_are_actual_vertices_not_feature_splits=True,test_opened=False))
 write('COMPUTE_COMPLETE.json',dict(state='CPU_PRECHECK_COMPLETE',seconds=time.time()-START,gpu_training_started=False,test_opened=False,fold_checks=foldchecks,probe_baseline_note='OOF logistic on original analytic L3 inputs, not claimed identical to frozen full host scores',full_COSI_equation_not_defined=True));print(json.dumps(summary),flush=True)
if __name__=='__main__':run()
