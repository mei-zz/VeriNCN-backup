"""CPU-only error complementarity audit, preserving the COSI58 split and candidates."""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ[k]='1'
from pathlib import Path
import sys,json,csv,time
import numpy as np
from scipy.optimize import minimize_scalar
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score,average_precision_score
H=Path(__file__).resolve().parent

def js(n,o):(H/n).write_text(json.dumps(o,indent=2),encoding='utf-8')
def csvout(n,rows):
 if not rows:return
 with (H/n).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def rank(s):return 1+.5*((s[:,1:]>s[:,0,None]).sum(1)+(s[:,1:]>=s[:,0,None]).sum(1))
def metric(s):
 r=rank(s);y=np.tile([1]+[0]*(s.shape[1]-1),len(s))
 return dict(mrr=float(np.mean(1/r)),hits1=float(np.mean(r==1)),hits3=float(np.mean(r<=3)),auc=float(roc_auc_score(y,s.ravel())),ap=float(average_precision_score(y,s.ravel())))
def change(a,b,sel=None):
 ra,rb=rank(a),rank(b)
 if sel is None:sel=np.ones(len(a),bool)
 ra,rb=ra[sel],rb[sel];bad=ra>1;good=ra==1;rescued=bad&(rb==1);damaged=good&(rb>1)
 return dict(queries=int(sel.sum()),baseline_wrong=int(bad.sum()),baseline_correct=int(good.sum()),rescued=int(rescued.sum()),damaged=int(damaged.sum()),rescue_rate=float(rescued.sum()/bad.sum()) if bad.any() else None,damage_rate=float(damaged.sum()/good.sum()) if good.any() else None,rank_improved=int((rb<ra).sum()),rank_worsened=int((rb>ra).sum()),delta_mrr=float((1/rb-1/ra).mean()) if len(ra) else None)

def build():
 start=time.time();import frozen58 as p
 R=H.parent;B=R/'COSI_STRUCTURAL_INTERACTION_AUDIT_20261024'
 with np.load(B/'TRAIN_OOF_PROBE_SCORES.npz') as z:old={k:z[k].copy() for k in z.files}
 with np.load(R/'HYPERGRAPH_RESEARCH/PBD_V30B/sealed_inputs/cora.npz') as z:
  assert set(z.files)=={'x','train','valid_pos','valid_neg'};a={k:z[k].copy() for k in z.files}
 x=a['x'].astype(float);x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12);tr=a['train'].astype(np.int64)
 q=old['pairs'];folds=old['folds'];Q=len(q);y=np.tile([1,0,0,0],Q)
 sc={k:np.zeros((Q,4)) for k in ['M0_INPUT_PROXY','M1_STRUCTURE','M2_FIXED_ADDITIVE','M3_CONSTRAINED_RESIDUAL']}
 Xo=np.zeros((Q,4,74));Mo=np.zeros((Q,4,6));fitrows=[];foldrows=[];maxerr=0.;component_time=0.
 for fold in range(5):
  ft=time.time();hold=folds==fold;G=p.graph(len(x),tr[~hold]);X,M=p.features(q.reshape(-1,2),G,x)
  use=np.repeat(~hold,4);val=np.repeat(hold,4);preds={}
  for name,cols in [('M0_INPUT_PROXY',np.arange(2)),('M1_STRUCTURE',np.arange(24))]:
   scaler=StandardScaler().fit(X[use][:,cols]);lr=LogisticRegression(C=1.,max_iter=1000,solver='lbfgs',class_weight='balanced').fit(scaler.transform(X[use][:,cols]),y[use])
   preds[name]=lr.decision_function(scaler.transform(X[:,cols]));sc[name][hold]=preds[name][val].reshape(-1,4)
  for now,was in [('M0_INPUT_PROXY','L3_INPUT_ONLY'),('M1_STRUCTURE','CN_AA_RA_CH_AND_COUNTS')]:maxerr=max(maxerr,float(np.max(np.abs(sc[now][hold]-old[was][hold]))))
  assert maxerr<1e-8
  s0=preds['M0_INPUT_PROXY'];s1=preds['M1_STRUCTURE'];sc['M2_FIXED_ADDITIVE'][hold]=(.5*(s0+s1))[val].reshape(-1,4)
  # Fixed scalar offset calibration: bounded, nonnegative, zero if <2 supports.
  delta=np.clip(s1-s0,-1.,1.)*(M[:,0]>=2);yt=y[use];wt=np.where(yt==1,.5,.5/3);wt/=wt.sum()
  def loss(alpha):
   logits=s0[use]+alpha*delta[use]
   return float(np.sum(wt*(np.logaddexp(0,logits)-yt*logits))+.01*alpha*alpha)
  fit=minimize_scalar(loss,bounds=(0,1),method='bounded',options={'xatol':1e-10});assert fit.success
  alpha=float(fit.x);sc['M3_CONSTRAINED_RESIDUAL'][hold]=(s0+alpha*delta)[val].reshape(-1,4)
  assert np.max(np.abs(sc['M3_CONSTRAINED_RESIDUAL'][hold]-sc['M0_INPUT_PROXY'][hold]))<=1.+1e-9
  assert np.array_equal(sc['M3_CONSTRAINED_RESIDUAL'][hold].ravel()[M[val,0]<2],sc['M0_INPUT_PROXY'][hold].ravel()[M[val,0]<2])
  Xo[hold]=X[val].reshape(-1,4,74);Mo[hold]=M[val].reshape(-1,4,6)
  fitrows.append(dict(fold=fold,alpha=alpha,training_objective=loss(alpha),queries=int(hold.sum()),seconds=time.time()-ft))
  for name,s in sc.items():foldrows.append(dict(fold=fold,method=name,**metric(s[hold])))
  js('STATUS.json',dict(state='CPU_FOLD_COMPLETE',fold=fold+1,seconds=time.time()-start,test_opened=False));print('FOLD',fold,'alpha',alpha,flush=True)
 np.savez_compressed(H/'OOF_DIAGNOSTIC_SCORES.npz',pairs=q,folds=folds,**sc)
 np.savez_compressed(H/'OOF_CANDIDATE_FEATURES.npz',features=Xo,support_meta=Mo)
 csvout('RESIDUAL_PARAMETERS.csv',fitrows);csvout('RESIDUAL_FOLD_RESULTS.csv',foldrows)
 # Fixed validation diagnostic of actual frozen L3. No fusion fitted/evaluated here.
 ft=time.time();X,M=p.features(q.reshape(-1,2),p.graph(len(x),tr),x);cols=np.arange(24)
 scaler=StandardScaler().fit(X[:,cols]);model=LogisticRegression(C=1.,max_iter=1000,solver='lbfgs',class_weight='balanced').fit(scaler.transform(X[:,cols]),y)
 with np.load(B/'VALID_SUPPORT_FEATURES.npz') as z:VX=z['features'];VM=z['support_meta'];VQ=z['pairs']
 v1=model.decision_function(scaler.transform(VX.reshape(-1,74)[:,cols])).reshape(VQ.shape[:2])
 vdata=dict(M1_STRUCTURE=v1,pairs=VQ,features=VX,support_meta=VM)
 for seed in range(3):
  pp=R/('SOC_ATTRIBUTION100_20261020/results/cora/NO_SOC/seed%d'%seed)
  expected={k:p.ah(v) for k,v in a.items()};assert json.loads((pp/'result.json').read_text())['input_hashes']==expected
  with np.load(pp/'validation_epoch100.npz') as z:vdata['FULL_L3_SEED%d'%seed]=np.c_[z['positive'],z['negative']]
 np.savez_compressed(H/'FIXED_VALIDATION_DIAGNOSTIC.npz',**vdata)
 js('BUILD_COMPLETE.json',dict(state='COMPLETE',cpu_lr_fits=11,scalar_offset_fits=5,new_neural_fits=0,seconds=time.time()-start,validation_structure_fit_seconds=time.time()-ft,exact_old_oof_max_error=maxerr,full_original_L3_OOF_available=False,training_negative_seed=0,probe_optimizer_stochastic=False,original_full_L3_seeds_reused=[0,1,2],test_opened=False))

def overlap(a,b):
 ca=rank(a)==1;cb=rank(b)==1
 return dict(l3_wrong_structure_right=int((~ca&cb).sum()),l3_right_structure_wrong=int((ca&~cb).sum()),both_right=int((ca&cb).sum()),both_wrong=int((~ca&~cb).sum()),queries=len(a),ties_l3=int(((a[:,1:]==a[:,0,None]).any(1)).sum()),ties_structure=int(((b[:,1:]==b[:,0,None]).any(1)).sum()))
def pair_overlap(a,b):
 ca=a[:,0,None]>a[:,1:];cb=b[:,0,None]>b[:,1:]
 return dict(l3_wrong_structure_right=int((~ca&cb).sum()),l3_right_structure_wrong=int((ca&~cb).sum()),both_right=int((ca&cb).sum()),both_wrong=int((~ca&~cb).sum()),comparisons=int(ca.size),ties_l3=int((a[:,0,None]==a[:,1:]).sum()),ties_structure=int((b[:,0,None]==b[:,1:]).sum()))
def bins(X,M,s):
 support=M[:,0,0];cn=np.expm1(X[:,0,18]);degree=np.expm1(X[:,0,16]);cos=X[:,0,0];r=rank(s)
 return [('support_count','0',support==0),('support_count','1',support==1),('support_count','2-3',(support>=2)&(support<4)),('support_count','4-7',(support>=4)&(support<8)),('support_count','8+',support>=8),('CN','0',cn<.5),('CN','1',(cn>=.5)&(cn<1.5)),('CN','2+',cn>=1.5),('min_degree','0',degree<.5),('min_degree','1',(degree>=.5)&(degree<1.5)),('min_degree','2-3',(degree>=1.5)&(degree<3.5)),('min_degree','4+',degree>=3.5),('cosine','<0.1',cos<.1),('cosine','0.1-0.3',(cos>=.1)&(cos<.3)),('cosine','>=0.3',cos>=.3),('L3_rank','1',r==1),('L3_rank','(1,2]',(r>1)&(r<=2)),('L3_rank','(2,3]',(r>2)&(r<=3)),('L3_rank','>3',r>3)]

def oof_analysis():
 with np.load(H/'OOF_DIAGNOSTIC_SCORES.npz') as z:data={k:z[k] for k in z.files}
 with np.load(H/'OOF_CANDIDATE_FEATURES.npz') as z:X=z['features'];M=z['support_meta']
 a=data['M0_INPUT_PROXY'];b=data['M1_STRUCTURE'];rr=[];res=[]
 js('OOF_ERROR_OVERLAP.json',dict(query_top1=overlap(a,b),candidate_comparisons=pair_overlap(a,b),unit='positive vs sampled negative; NOT thresholded binary node-pair classification'))
 for field,label,sel in bins(X,M,a):
  if not sel.any():continue
  r=dict(stratum=field,group=label,**overlap(a[sel],b[sel]));r.update(change(a,b,sel));r['oracle_select_two_mrr']=float(np.maximum(1/rank(a[sel]),1/rank(b[sel])).mean());rr.append(r)
  for name in ['M2_FIXED_ADDITIVE','M3_CONSTRAINED_RESIDUAL']:
   for ref in ['M0_INPUT_PROXY','M1_STRUCTURE']:res.append(dict(stratum=field,group=label,method=name,reference=ref,**change(data[ref],data[name],sel)))
 csvout('OOF_ERROR_OVERLAP_STRATA.csv',rr);csvout('OOF_RESCUE_DAMAGE_STRATA.csv',res)
 qrows=[]
 ranks={k:rank(data[k]) for k in ['M0_INPUT_PROXY','M1_STRUCTURE','M2_FIXED_ADDITIVE','M3_CONSTRAINED_RESIDUAL']}
 for i in range(len(a)):
  hard=int(np.argmax(a[i,1:]))+1
  row=dict(query=i,u=int(data['pairs'][i,0,0]),v=int(data['pairs'][i,0,1]),fold=int(data['folds'][i]),positive_supports=int(M[i,0,0]),hard_negative_supports=int(M[i,hard,0]),positive_cn=int(round(np.expm1(X[i,0,18]))),positive_min_degree=int(round(np.expm1(X[i,0,16]))),cosine=float(X[i,0,0]),M3_positive_shift=float(data['M3_CONSTRAINED_RESIDUAL'][i,0]-a[i,0]),M3_hard_negative_shift=float(data['M3_CONSTRAINED_RESIDUAL'][i,hard]-a[i,hard]))
  row.update({k+'_rank':float(v[i]) for k,v in ranks.items()});qrows.append(row)
 csvout('OOF_QUERY_ERRORS.csv',qrows)
 crows=[]
 for i in range(len(a)):
  for j in range(1,a.shape[1]):
   crows.append(dict(query=i,negative_index=j-1,positive_u=int(data['pairs'][i,0,0]),positive_v=int(data['pairs'][i,0,1]),negative_u=int(data['pairs'][i,j,0]),negative_v=int(data['pairs'][i,j,1]),L3_margin=float(a[i,0]-a[i,j]),structure_margin=float(b[i,0]-b[i,j]),negative_supports=int(M[i,j,0])))
 csvout('OOF_CANDIDATE_ERRORS.csv',crows)
 js('OVERLAP_COMPLETE.json',dict(state='COMPLETE',queries=len(a),seconds_scope='CPU analysis only',test_opened=False))

def stats():
 start=time.time()
 with np.load(H/'OOF_DIAGNOSTIC_SCORES.npz') as z:data={k:z[k] for k in z.files}
 names=['M0_INPUT_PROXY','M1_STRUCTURE','M2_FIXED_ADDITIVE','M3_CONSTRAINED_RESIDUAL'];N=len(data[names[0]]);rng=np.random.RandomState(20261025);draw=rng.randint(0,N,(2000,N))
 csvout('RESIDUAL_PROBE_RESULTS.csv',[dict(method=k,**metric(data[k])) for k in names]);rr=[]
 for name in names[1:]:
  for ref in ['M0_INPUT_PROXY','M1_STRUCTURE']:
   if name==ref:continue
   d=1/rank(data[name])-1/rank(data[ref]);boots=d[draw].mean(1);fold_delta=[float(d[data['folds']==i].mean()) for i in range(5)]
   rr.append(dict(method=name,reference=ref,delta_mrr=float(d.mean()),ci_low=float(np.quantile(boots,.025)),ci_high=float(np.quantile(boots,.975)),positive_folds=sum(v>1e-12 for v in fold_delta),fold_min=min(fold_delta),fold_max=max(fold_delta),conditional_ci='shared query draws; fixed graph and OOF predictions',**{('fold%d'%i):v for i,v in enumerate(fold_delta)}))
 csvout('RESIDUAL_PAIRED_CONTRASTS.csv',rr)
 csvout('RESCUE_AND_DAMAGE.csv',[dict(method=k,reference=ref,**change(data[ref],data[k])) for k in names[1:] for ref in ['M0_INPUT_PROXY','M1_STRUCTURE'] if k!=ref])
 r0=1/rank(data[names[0]]);r1=1/rank(data[names[1]])
 js('COMPLEMENTARITY_ORACLE.json',dict(select_better_of_two_mrr=float(np.maximum(r0,r1).mean()),above_proxy_l3=float((np.maximum(r0,r1)-r0).mean()),above_structure=float((np.maximum(r0,r1)-r1).mean()),oracle_scope='label-informed upper bound, never a trained selector',test_opened=False))
 js('STATS_COMPLETE.json',dict(state='COMPLETE',seconds=time.time()-start,bootstrap_draws=2000,query_count=N,actual_proxy_training_seed_count=1,deterministic_optimizer=True,folds_not_seeds=True,test_opened=False))

def validation():
 start=time.time()
 with np.load(H/'FIXED_VALIDATION_DIAGNOSTIC.npz') as z:data={k:z[k] for k in z.files}
 rr=[];strata=[];mr=[];qrows=[];pairrows=[];b=data['M1_STRUCTURE'];X=data['features'];M=data['support_meta'];rng=np.random.RandomState(20261025);draw=rng.randint(0,len(b),(2000,len(b)));diffs=[]
 for seed in range(3):
  a=data['FULL_L3_SEED%d'%seed];rr.append(dict(seed=seed,oracle_select_two_mrr=float(np.maximum(1/rank(a),1/rank(b)).mean()),**overlap(a,b)));pairrows.append(dict(seed=seed,**pair_overlap(a,b)));mr.extend([dict(seed=seed,method='FULL_L3',**metric(a)),dict(seed=seed,method='M1_STRUCTURE',**metric(b))]);d=1/rank(b)-1/rank(a);diffs.append(d)
  for field,label,sel in bins(X,M,a):
   if sel.any():strata.append(dict(seed=seed,stratum=field,group=label,**{**overlap(a[sel],b[sel]),**change(a,b,sel)}))
  for i in range(len(a)):qrows.append(dict(seed=seed,query=i,u=int(data['pairs'][i,0,0]),v=int(data['pairs'][i,0,1]),full_L3_rank=float(rank(a)[i]),structure_rank=float(rank(b)[i]),positive_supports=int(M[i,0,0]),positive_cn=int(round(np.expm1(X[i,0,18])))))
 csvout('VALIDATION_FULL_L3_ERROR_OVERLAP.csv',rr);csvout('VALIDATION_PAIRWISE_ERROR_OVERLAP.csv',pairrows);csvout('VALIDATION_FULL_L3_METRICS.csv',mr);csvout('VALIDATION_FULL_L3_STRATA.csv',strata);csvout('VALIDATION_QUERY_ERRORS.csv',qrows)
 d=np.array(diffs);boots=d.mean(0)[draw].mean(1)
 js('VALIDATION_PAIRED_DESCRIPTIVE.json',dict(structure_minus_fullL3_mrr_per_seed=d.mean(1).tolist(),mean_delta=float(d.mean()),ci_low=float(np.quantile(boots,.025)),ci_high=float(np.quantile(boots,.975)),queries=len(b),reused_fullL3_seeds=3,structure_fits=1,shared_query_draws_across_seeds=True,not_queries_times_seeds_independent=True,limitations='Only same validation candidate protocol; not matched training budgets or full-L3 OOF fusion evidence',seconds=time.time()-start,test_opened=False))

if __name__=='__main__':{'build':build,'overlap':oof_analysis,'stats':stats,'validation':validation}[sys.argv[1]]()
