"""Frozen validation under observation loss; never fit or access test."""
from runtime import *
import argparse,gzip,json,time,gc,hashlib
import numpy as np
import torch
from torch_sparse import SparseTensor
from build_view import view_id
sp=importlib.util.spec_from_file_location('reliability51_metrics',HERE/'metrics.py');metrics=importlib.util.module_from_spec(sp);sys.modules[sp.name]=metrics;sp.loader.exec_module(metrics)
VERSIONS=['NCNC','M0','RESP_SET','COALITION','MEMBER_K','REMAINDER_COS']
def source(ds,version,seed):
 stage='SOC_EXTERNAL_LONG100_20261020' if version=='NCNC' else 'L3_RESP_SET_CORA_PUBMED100_20261022' if version in ['M0','RESP_SET'] else 'L3_RESPONSE_ROLE_COALITION100_20261022' if version=='COALITION' else 'L3_MEMBER_CONDITIONAL100_20261022'
 return (ROOT/stage/'results'/ds/version/('seed%d'%seed) if version=='NCNC' else ROOT/stage/ds/'results'/version/('seed%d'%seed))

def factory(ds,version,seed):
 p.DS=ds;p.Wrapper=cover.Wrapper
 if version=='NCNC':
  ev,model,pred,opt,data,tr,scope,a,stores,audit=j.lm.b.make(ds,seed,'B0');return model,pred,data,a,stores,ev,audit
 if version in ['M0','RESP_SET']:
  p.HERE=ROOT/'L3_RESP_SET_CORA_PUBMED100_20261022'/ds;p.Cache=cover.Cache;p.Head=role.OLD_HEAD;obj=make45(seed,version)
 else:
  p.HERE=ROOT/('L3_RESPONSE_ROLE_COALITION100_20261022' if version=='COALITION' else 'L3_MEMBER_CONDITIONAL100_20261022')/ds;p.Cache=role.Cache if version=='COALITION' else member.Cache;p.Head=role.Head;obj=role.make(seed,version)
 model,pred,opt,data,tr,scope,a,stores,ev,audit,batch,ref=obj
 return model,pred,data,a,stores,ev,audit

class Store:
 def __init__(self,z,ds,seed,n):
  self.n=n;self.context_split='valid'
  for k in ['keys','offsets','tokens_rank','support']:setattr(self,k,torch.as_tensor(z[k],device='cuda'))
  gn=json.loads((formal.OLD/'data/FINAL'/ds/('graph_norm_seed%d.json'%seed)).read_text());pn=json.loads((formal.OLD/'features/FINAL'/ds/('norm_seed%d.json'%seed)).read_text())['pbd'];cn=json.loads((formal.OLD/'router_features/FINAL'/ds/('norm_seed%d.json'%seed)).read_text())
  def norm(val,stat):return torch.as_tensor(((val.astype(np.float64)-stat['mean'])/stat['std']).astype(np.float32),device='cuda')
  self.graph=norm(z['graph'],gn);self.path=norm(z['path'],pn);self.context=norm(z['legacy'],cn);self.raw_context=z['legacy'];self.donor_context=torch.arange(len(self.keys),device='cuda');self.donor_R=self.donor_G=self.donor_context
 def lookup(self,pairs):
  key=pairs.min(1).values*self.n+pairs.max(1).values;ix=torch.searchsorted(self.keys,key);assert torch.all(ix<len(self.keys)) and torch.equal(self.keys[ix],key);return ix

class EventCache(cover.Cache):
 def __init__(self,z,ds,version,seed):
  self.off=torch.as_tensor(z['eoff'],device='cuda');self.du=torch.as_tensor(z['edu'].astype(np.int64),device='cuda');self.common=torch.as_tensor(z['events'][:,4]>0,device='cuda')
  stage='L3_RESP_SET_CORA_PUBMED100_20261022' if version=='RESP_SET' else 'L3_RESPONSE_ROLE_COALITION100_20261022' if version=='COALITION' else 'L3_MEMBER_CONDITIONAL100_20261022'
  normal=json.loads((ROOT/stage/ds/'cache/norms.json').read_text())[str(seed)][version]
  val=z['events'][:,:6] if version=='RESP_SET' else np.c_[z['events'][:,:6],z[dict(COALITION='coalition',MEMBER_K='member',REMAINDER_COS='remainder_cos')[version]]]
  self.v=torch.as_tensor(((val.astype(np.float64)-normal['mean'])/normal['std']).astype(np.float32),device='cuda')

def install(pred,data,z,ds,version,seed,audit):
 tr=torch.as_tensor(z['train'],device='cuda',dtype=torch.long);ei=torch.cat((tr.T,tr.T.flip(0)),1);data.edge_index=ei;data.adj_t=SparseTensor.from_edge_index(ei,sparse_sizes=(data.num_nodes,data.num_nodes)).to_symmetric().coalesce()
 if version=='NCNC':return None
 pred.cache.clear();pred.base.gate_values.clear();st=Store(z,ds,seed,data.num_nodes)
 gn=audit['gate_norm'];pred.base.gate_values[id(st)]=torch.as_tensor(((z['gate'].astype(np.float64)-gn['mean'])/gn['std']).astype(np.float32),device='cuda')
 if version!='M0':pred.cache[id(st)]=EventCache(z,ds,version,seed)
 pred.set_store(st);return st

def run(ds,version,seed,check=False):
 torch.set_num_threads(3);dest=HERE/('checks' if check else 'results')/ds/version/('seed%d'%seed);dest.mkdir(parents=True,exist_ok=True)
 if (dest/'COMPLETE.json').exists():return
 src=source(ds,version,seed);ref=json.loads((src/'result.json').read_text());assert ref['state']=='COMPLETE' and ref['epochs']==100
 model,pred,data,a,stores,ev,audit=factory(ds,version,seed);assert {k:p.ah(val) for k,val in a.items()}==ref['input_hashes']
 checkpoint=src/'epoch100.pt.gz';digest=hashlib.sha256(checkpoint.read_bytes()).hexdigest()
 with gzip.open(checkpoint,'rb') as f:state=torch.load(f,map_location='cuda',weights_only=False)
 assert state['epoch']==100;model.load_state_dict(state['model'],strict=True);pred.load_state_dict(state['predictor'],strict=True);del state
 model.eval();pred.eval();before=p.c.statehash(model,pred)
 with np.load(src/'validation_epoch100.npz') as z:clean_p=z['positive'];clean_n=z['negative']
 # First replay the original factory, then reconstruct all zero-deletion features.
 if version!='NCNC':pred.set_store(stores['valid'])
 with torch.no_grad():_,ps,ns=ev.evaluate(model,pred,data,a)
 err=max(float(np.abs(ps-clean_p).max()),float(np.abs(ns-clean_n).max()));assert err<=2e-5,('ORIGINAL_CHECKPOINT_REPLAY',version,err)
 threshold=metrics.fit_clean_threshold(clean_p,clean_n);clean_degree=np.bincount(np.asarray(a['train']).ravel(),minlength=len(a['x']));low=clean_degree[a['valid_pos']].min(1)<4
 if version!='NCNC':pred.cache.clear();pred.base.gate_values.clear()
 stores.clear();gc.collect();torch.cuda.empty_cache();torch.cuda.reset_peak_memory_stats()
 views=[(0.,0)]+([(r,c) for c in range(3) for r in [.1,.2,.3]] if not check else [(.3,0)])
 records=[];start=time.perf_counter()
 for rate,corrupt in views:
  name=view_id(rate,corrupt);folder=HERE/'views'/ds/name
  waited=time.monotonic()
  while not (folder/'READY.json').exists():
   if check:raise RuntimeError('CHECK_VIEW_NOT_READY '+str(folder))
   p.write(dest/'progress.json',dict(state='WAITING_VIEW',completed=len(records),total=len(views),view=name,test_opened=False))
   if (HERE/'ERROR.json').exists():raise RuntimeError('CONTROLLER_FAILED_DURING_VIEW_WAIT')
   if time.monotonic()-waited>3600:raise RuntimeError('VIEW_WAIT_TIMEOUT '+name)
   time.sleep(5)
  with np.load(folder/'cache.npz') as z:store=install(pred,data,z,ds,version,seed,audit)
  model.eval();pred.eval()
  with torch.no_grad():_,ps,ns=ev.evaluate(model,pred,data,a)
  assert ps.shape==clean_p.shape and ns.shape==clean_n.shape
  if rate==0:
   zeroerr=max(float(np.abs(ps-clean_p).max()),float(np.abs(ns-clean_n).max()));assert zeroerr<=2e-5,('REBUILT_CLEAN_REPLAY',ds,version,zeroerr)
  m=metrics.compute_metrics(ps,ns,fixed_threshold=threshold,clean_reference=(clean_p,clean_n));np.savez_compressed(dest/(name+'_scores.npz'),positive=ps,negative=ns)
  subgroup={tag:metrics.compute_metrics(ps[mask],ns[mask],fixed_threshold=threshold,clean_reference=(clean_p[mask],clean_n[mask])) for tag,mask in [('clean_degree_lt4',low),('clean_degree_ge4',~low)] if mask.any()}
  record=dict(state='COMPLETE',dataset=ds,version=version,model_seed=seed,rate=rate,perturb_seed=corrupt,metrics=m,subgroups=subgroup,view_metadata=json.loads((folder/'READY.json').read_text()),checkpoint_sha256=digest,test_opened=False)
  p.write(dest/(name+'.json'),record);records.append(record);p.write(dest/'progress.json',dict(state='RUNNING',completed=len(records),total=len(views),view=name,test_opened=False));print('ROBUST_VIEW',ds,version,seed,name,m['ap'],flush=True)
 assert before==p.c.statehash(model,pred),'CHECKPOINT_MUTATED'
 p.write(dest/'COMPLETE.json',dict(state='PASS' if check else 'COMPLETE',dataset=ds,version=version,seed=seed,views=len(views),seconds=time.perf_counter()-start,peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,original_checkpoint_max_score_error=err,rebuilt_clean_max_score_error=zeroerr,parameters_unchanged=True,checkpoint_sha256=digest,test_opened=False,new_training=False))

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--dataset',choices=['cora','pubmed'],required=True);ap.add_argument('--version',choices=VERSIONS,required=True);ap.add_argument('--seed',type=int,default=0);ap.add_argument('--check',action='store_true');a=ap.parse_args();run(a.dataset,a.version,a.seed,a.check)
