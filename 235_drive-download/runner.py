"""Validation-only frozen-checkpoint branch dependence. Zero optimization steps."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ.setdefault(k,'3')
os.environ.setdefault('NUMBA_NUM_THREADS','4');os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import argparse,gzip,hashlib,importlib.util,json,sys,time,types
from pathlib import Path
import numpy as np
import torch
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
s=importlib.util.spec_from_file_location('branch_witness_parent',ROOT/'L3_WITNESS_CONTRAST_20261020/runner.py');w=importlib.util.module_from_spec(s);sys.modules[s.name]=w;s.loader.exec_module(w);c=w.c;l=w.l;write=l.write
MODES=['FULL','BRANCH_OFF','TRAIN_MEAN','CONDITIONAL_SHUFFLE']
def metric(ps,ns):return l.buddy().metrics(ps,ns)
def hashfile(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def groups(a,keys):
 n=len(a['x']);pairs=np.c_[keys//n,keys%n];g=l.buddy().graph(a);degree=np.diff(g.indptr);trainkeys=np.unique(np.minimum(a['train'][:,0],a['train'][:,1])*n+np.maximum(a['train'][:,0],a['train'][:,1]));removed=np.isin(keys,trainkeys).astype(np.int64);dd=degree[pairs]-removed[:,None]
 dg=np.minimum(np.floor(np.log2(1+dd)),6).astype(np.int64);dg.sort(axis=1);x=a['x'].astype(np.float64);x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12);cos=(x[pairs[:,0]]*x[pairs[:,1]]).sum(1);cb=np.digitize(cos,np.array([-.5,0,.125,.25,.5,.75]));return np.c_[dg,cb],degree
def donor_for(bins,seed):
 _,gid=np.unique(bins,axis=0,return_inverse=True);order=np.argsort(gid,kind='stable');cuts=np.r_[0,np.flatnonzero(np.diff(gid[order]))+1,len(order)];rng=np.random.RandomState(20261020+seed);donor=np.arange(len(order))
 for lo,hi in zip(cuts[:-1],cuts[1:]):ii=order[lo:hi];donor[ii]=rng.permutation(ii)
 assert np.array_equal(bins,bins[donor]);return donor,dict(buckets=len(cuts)-1,singleton_candidates=int(sum(hi-lo for lo,hi in zip(cuts[:-1],cuts[1:]) if hi-lo==1)),moved_fraction=float((donor!=np.arange(len(donor))).mean()))
def run(ds,arm,seed):
 start=time.perf_counter();dest=HERE/'results'/ds/arm/('seed%d'%seed);dest.mkdir(parents=True,exist_ok=True);assert not (dest/'result.json').exists()
 model,base,_,data,tr,scope,a,stores,ev,audit,batch,reference=c.make(ds,seed,'NO_SOC');pred=w.Predictor(base,ds,seed,arm,stores).cuda();ckpath=ROOT/'L3_WITNESS_CONTRAST_20261020/confirm'/ds/arm/('seed%d'%seed)/'epoch100.pt.gz'
 with gzip.open(ckpath,'rb') as f:ck=torch.load(f,map_location='cuda',weights_only=False)
 assert ck['epoch']==100;model.load_state_dict(ck['model']);pred.load_state_dict(ck['predictor']);del ck
 for obj in [model,pred]:obj.eval();obj.requires_grad_(False)
 initial=c.statehash(model,pred);pred.set_store(stores['train'])
 with np.load(l.joint().lm.DATA/ds/'train_features.npz') as z:assert np.array_equal(z['keys'],stores['train'].keys.cpu().numpy());freq=z['frequency'][:,seed].astype(np.float64)
 trainvalues=pred.values[id(stores['train'])];sm=0.;den=float(freq.sum());assert den>0
 with torch.no_grad():
  for j in range(0,len(freq),65536):delta=pred.supplement(trainvalues[j:j+65536]).flatten().cpu().numpy().astype(np.float64);sm+=float((delta*freq[j:j+65536]).sum())
 trainmean=sm/den;pred.set_store(stores['valid']);keys=stores['valid'].keys.cpu().numpy();base_cache=np.full(len(keys),np.nan,np.float32);delta_cache=np.full(len(keys),np.nan,np.float32)
 def capture(self,method,x,adj,edge,*args,**kw):
  z=getattr(self.base,method)(x,adj,edge,*args,**kw);delta=self.added_delta(edge);idx=self.store.lookup(edge.T).cpu().numpy();assert z.numel()==len(idx),'UNEXPECTED_EVAL_DOMAIN_SHAPE';base_cache[idx]=z.detach().flatten().cpu().numpy();delta_cache[idx]=delta.detach().cpu().numpy();return z+delta.reshape(z.shape)
 def captured(self,x,adj,edge,*args,**kw):return capture(self,'forward',x,adj,edge,*args,**kw)
 def captured_multi(self,x,adj,edge,*args,**kw):return capture(self,'multidomainforward',x,adj,edge,*args,**kw)
 pred.forward=types.MethodType(captured,pred);pred.multidomainforward=types.MethodType(captured_multi,pred)
 with torch.no_grad():_,ps,ns=ev.evaluate(model,pred,data,a)
 torch.cuda.synchronize();assert np.isfinite(base_cache).all() and np.isfinite(delta_cache).all();assert initial==c.statehash(model,pred),'FROZEN_STATE_CHANGED'
 with np.load(ckpath.parent/'validation_epoch100.npz') as z:oldps=z['positive'];oldns=z['negative']
 err=max(float(np.abs(ps-oldps).max()),float(np.abs(ns-oldns).max()));assert err<1e-4,('FULL_REPLAY_FAILED',err)
 n=len(a['x'])
 def indices(pp):
  pp=np.asarray(pp).reshape(-1,2);k=np.minimum(pp[:,0],pp[:,1])*n+np.maximum(pp[:,0],pp[:,1]);ix=np.searchsorted(keys,k);assert np.array_equal(keys[ix],k);return ix
 pi=indices(a['valid_pos']);ni=indices(a['valid_neg']);bins,degree=groups(a,keys);donor,bucketmeta=donor_for(bins,seed);bucketmeta['branch_output_changed_fraction']=float((np.abs(delta_cache-delta_cache[donor])>1e-7).mean())
 scores=dict(FULL=(ps.astype(np.float64),ns.astype(np.float64)),BRANCH_OFF=(base_cache[pi].astype(np.float64),base_cache[ni].astype(np.float64).reshape(ns.shape)),TRAIN_MEAN=(base_cache[pi].astype(np.float64)+trainmean,(base_cache[ni].astype(np.float64)+trainmean).reshape(ns.shape)),CONDITIONAL_SHUFFLE=(base_cache[pi].astype(np.float64)+delta_cache[donor[pi]].astype(np.float64),(base_cache[ni].astype(np.float64)+delta_cache[donor[ni]].astype(np.float64)).reshape(ns.shape)))
 low=degree[np.asarray(a['valid_pos'])].min(1)<4;metrics={};subgroup={};perquery={};classce={}
 for mode,(p,q) in scores.items():
  metrics[mode]=metric(p,q);np.savez_compressed(dest/(mode+'_validation.npz'),positive=p,negative=q);rank=1+.5*((q>=p[:,None]).sum(1)+(q>p[:,None]).sum(1));perquery[mode+'_rr']=1/rank
  subgroup[mode]={label:dict(n=int(mask.sum()),**metric(p[mask],q[mask])) for label,mask in [('degree_lt4',low),('degree_ge4',~low)] if mask.any()}
  classce[mode]=dict(positive_ce=float(np.logaddexp(0,-p).mean()),negative_ce=float(np.logaddexp(0,q).mean()),aggregate_ce=metrics[mode]['ce'])
 np.savez_compressed(dest/'BRANCH_SOURCE_DATA.npz',keys=keys,base_logit=base_cache,branch_delta=delta_cache,donor=donor,bins=bins,positive_index=pi,negative_index=ni,positive_pairs=a['valid_pos'],low_degree=low,**perquery)
 refpath=ROOT/'SOC_ATTRIBUTION100_20261020/results'/ds/'NO_SOC'/('seed%d'%seed)/'result.json';ref=json.loads(refpath.read_text())['validation']['100'];decomposition={}
 for m in metrics['FULL']:
  direct=metrics['FULL'][m]-metrics['BRANCH_OFF'][m];host=metrics['BRANCH_OFF'][m]-ref[m];total=metrics['FULL'][m]-ref[m];assert abs(direct+host-total)<1e-12
  decomposition[m]=dict(direct_branch_difference=direct,trained_host_difference=host,total_vs_historical_NO_SOC=total,full_minus_constant=metrics['FULL'][m]-metrics['TRAIN_MEAN'][m],full_minus_shuffle=metrics['FULL'][m]-metrics['CONDITIONAL_SHUFFLE'][m])
 original=metric(oldps,oldns);replay_metric_diff={m:metrics['FULL'][m]-original[m] for m in original}
 write(dest/'result.json',dict(state='COMPLETE',dataset=ds,arm=arm,seed=seed,checkpoint_epoch=100,checkpoint_path=str(ckpath),checkpoint_sha256=hashfile(ckpath),metrics=metrics,original_cached_metrics=original,full_replay_max_error=err,full_replay_metric_difference=replay_metric_diff,frozen_state_unchanged=True,train_mean_branch_delta=trainmean,train_mean_fit='original first-five training occurrence frequency used by feature normalization; not claimed actual100epoch frequency',shuffle=bucketmeta,class_ce=classce,subgroups=subgroup,decomposition=decomposition,seconds=time.perf_counter()-start,new_optimizer_steps=0,test_opened=False,new_split=False,interpretation='frozen-model reliance diagnostic, not retrained ablation or causal proof; TRAIN_MEAN preserves host ordering by construction'))
 print('INTERVENTION_COMPLETE',ds,arm,seed,err,flush=True)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--dataset',choices=['cora','citeseer'],required=True);ap.add_argument('--arm',choices=['WITNESS','FOUR_LME'],required=True);ap.add_argument('--seed',type=int,choices=range(3),required=True);a=ap.parse_args();run(a.dataset,a.arm,a.seed)
