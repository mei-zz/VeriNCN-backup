"""Finite SOC attribution controls; old models and results remain read-only."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ.setdefault(k,'3')
os.environ.setdefault('NUMBA_NUM_THREADS','4');os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import argparse,hashlib,importlib.util,json,sys,time
from pathlib import Path
import numpy as np
import torch
from torch import nn
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
spec=importlib.util.spec_from_file_location('attribution_long_parent',ROOT/'SOC_EXTERNAL_LONG100_20261020/runner.py');l=importlib.util.module_from_spec(spec);sys.modules[spec.name]=l;spec.loader.exec_module(l)
ARMS=['NO_SOC','CAPACITY','SHUFFLED_AXES','FOUR_MOMENT_MLP','VARIANCE_MAG'];DS=['cora','pubmed','citeseer','collab']
write=l.write;ah=l.ah
def oldsoc():return l.load('attribution_legacy_soc','L3_SECOND_ORDER_CONTRAST_COLLAB_20261019/runner.py')
def statehash(*models):return hashlib.sha256(b''.join(z.detach().cpu().numpy().tobytes() for m in models for z in m.state_dict().values())).hexdigest()
def reference(ds,seed):return json.loads((ROOT/'SOC_EXTERNAL_LONG100_20261020/results'/ds/'SOC'/('seed%d'%seed)/'result.json').read_text())

def prepare(ds):
 ready=HERE/'cache'/ds/'READY.json'
 if ready.exists():return
 dest=ready.parent;dest.mkdir(parents=True,exist_ok=True)
 if ds=='collab':
  root=ROOT/'L3_SECOND_ORDER_CONTRAST_COLLAB_20261019/cache'
  assert (root/'moments.npy').is_file() and all((root/('norm_seed%d.json'%s)).is_file() for s in range(3))
  write(ready,dict(state='COMPLETE',reuse_old_control_cache=True,test_opened=False));return
 j=l.joint();o=oldsoc();source=ROOT/'SOC_EXTERNAL_LONG100_20261020/cache'/ds
 with np.load(source/'train.npz') as z:raw=z['moments'].copy();keys=z['keys'].copy()
 with np.load(j.lm.DATA/ds/'train_features.npz') as z:assert np.array_equal(z['keys'],keys);frequency=z['frequency'][:,:3].copy()
 norms={str(s):{} for s in range(3)};diagnostics={}
 for arm in ARMS:
  if arm in ['NO_SOC','CAPACITY']:continue
  v=o.features(raw,arm).astype(np.float64)
  for seed in range(3):
   w=frequency[:,seed].astype(np.float64);total=w.sum();mu=(v*w[:,None]).sum(0)/total;ex2=(v*v*w[:,None]).sum(0)/total
   if arm=='FOUR_MOMENT_MLP':
    for pair in [[0,1],[2,3]]:mu[pair]=mu[pair].mean();ex2[pair]=ex2[pair].mean()
   sd=np.sqrt(np.maximum(ex2-mu*mu,0)).clip(min=1e-8)
   norms[str(seed)][arm]=dict(mean=mu.tolist(),std=sd.tolist(),fit='original training occurrence frequency only',tied_endpoint_pairs=arm=='FOUR_MOMENT_MLP')
  diagnostics[arm]=dict(std=v.std(0).tolist(),finite=bool(np.isfinite(v).all()))
  # A nonzero random head tests invariance beyond the trivial zero initial output.
  nnorm=norms['0'][arm];rr=raw[:64];sw=rr[:,[1,0,3,2,5,4,7,6,9,8]]
  z=(o.features(rr,arm).astype(np.float64)-nnorm['mean'])/nnorm['std'];zz=(o.features(sw,arm).astype(np.float64)-nnorm['mean'])/nnorm['std']
  if arm=='FOUR_MOMENT_MLP':assert np.allclose(zz,z[:,[1,0,3,2]],atol=1e-7)
  else:assert np.allclose(zz,z,atol=1e-7)
 write(dest/'norms.json',norms);write(ready,dict(state='COMPLETE',dataset=ds,reuse_exact_moments=str(source),training_candidates=len(keys),diagnostics=diagnostics,endpoint_swap_transformation=True,test_opened=False))

class CitationControl(nn.Module):
 def __init__(self,base,ds,seed,arm,stores):
  super().__init__();self.base=base;self.arm=arm;self.supplement=oldsoc().Supplement(seed,arm);self.values={};self.store=None
  if arm=='CAPACITY':return
  norm=json.loads((HERE/'cache'/ds/'norms.json').read_text())[str(seed)][arm]
  for split,store in stores.items():
   with np.load(ROOT/'SOC_EXTERNAL_LONG100_20261020/cache'/ds/(split+'.npz')) as z:
    assert np.array_equal(z['keys'],store.keys.cpu().numpy());v=oldsoc().features(z['moments'],arm)
   self.values[id(store)]=torch.tensor(((v.astype(np.float64)-norm['mean'])/norm['std']).astype(np.float32),device='cuda')
 def set_store(self,store):self.store=store;self.base.set_store(store)
 def setalpha(self,a):return self.base.setalpha(a)
 def branch_inputs(self,edge):
  ix=self.store.lookup(edge.T)
  return self.base.values[ix] if self.arm=='CAPACITY' else self.values[id(self.store)][ix]
 def added_delta(self,edge):return self.supplement(self.branch_inputs(edge)).flatten()
 def forward(self,x,adj,edge,*args,**kw):
  z=self.base(x,adj,edge,*args,**kw);return z+self.added_delta(edge).reshape(z.shape)
 def multidomainforward(self,x,adj,edge,*args,**kw):
  z=self.base.multidomainforward(x,adj,edge,*args,**kw);return z+self.added_delta(edge).reshape((-1,)+(1,)*(z.ndim-1))

def make(ds,seed,arm):
 ref=reference(ds,seed);stores={};ev=None
 if ds=='collab':
  r=l.collab();a=r.inputs();model,base,_,data,tr,scope,initial=r.make_ncnc(a,seed,'Proposed');audit=dict(initial_host_hash=initial,initial_full_host_hash=statehash(model,base))
  assert initial==ref['parameter_audit']['initial_host_hash']
  pred=base if arm=='NO_SOC' else oldsoc().Wrapper(base,seed,arm).cuda();rates=(.0082,.0037);batch=8192
 else:
  j=l.joint();ev,model,base,_,data,tr,scope,a,stores,audit=j.make(ds,seed,'CONTRAST_JOINT')
  assert audit['initial_full_state_sha256']==ref['parameter_audit']['initial_full_state_sha256']
  audit=dict(audit,initial_full_host_hash=statehash(model,base));pred=base if arm=='NO_SOC' else CitationControl(base,ds,seed,arm,stores).cuda();rates=(ev.p.b.NCFG[ds]['gnnlr'],ev.p.b.NCFG[ds]['prelr']);batch=ev.p.b.NCFG[ds]['batch']
 total=sum(p.numel() for m in [model,pred] for p in m.parameters());assert total==ref['parameter_audit']['total_parameters']-(33 if arm=='NO_SOC' else 0)
 assert {k:ah(v) for k,v in a.items()}==ref['input_hashes']
 if stores:pred.set_store(stores['train'])
 opt=torch.optim.Adam([dict(params=model.parameters(),lr=rates[0]),dict(params=pred.parameters(),lr=rates[1])])
 if arm!='NO_SOC':
  pp=torch.tensor(np.asarray(a['train'][:32]),device='cuda').T
  delta=lambda edge:pred.delta(edge) if ds=='collab' else pred.added_delta(edge)
  with torch.no_grad():assert torch.equal(delta(pp),torch.zeros(32,device='cuda')) and torch.equal(delta(pp),delta(pp.flip(0)))
  last=pred.supplement.net[-1];original=last.weight.detach().clone()
  with torch.no_grad():
   last.weight.fill_(.2);assert torch.allclose(delta(pp),delta(pp.flip(0)),atol=1e-6);last.weight.copy_(original)
  headhash=statehash(pred.supplement)
  if arm!='FOUR_MOMENT_MLP':
   tmp=oldsoc().Supplement(seed,'SOC');assert headhash==statehash(tmp);del tmp
 else:headhash=None
 audit.update(dataset=ds,arm=arm,seed=seed,total_parameters=total,full_added_parameters_over_NCNC=1781 if arm=='NO_SOC' else 1814,supplement_parameters=0 if arm=='NO_SOC' else 33,initial_added_head_hash=headhash,reference_initial_host_match=True,original_methods_modified=False,endpoint_swap_checked=True,reference_task='SOC_EXTERNAL_LONG100_20261020',four_moment_init_note='same33parameter count, different layer shapes; shared host initialization matches exactly' if arm=='FOUR_MOMENT_MLP' else None)
 return model,pred,opt,data,tr,scope,a,stores,ev,audit,batch,ref

def probe(ds,arm,pred,a,stores,dest,ep):
 path=dest/('diagnostics_epoch%d.json'%ep);d=json.loads(path.read_text())
 if arm=='NO_SOC':d['supplement_probe']=dict(applicable=False,reason='no added branch; original L3 is not a SOC output')
 else:
  if stores:pred.set_store(stores['valid'])
  pp=np.r_[np.asarray(a['valid_pos'])[:1024],np.asarray(a['valid_neg']).reshape(-1,2)[:1024]];edge=torch.tensor(pp,device='cuda').T
  with torch.no_grad():
   if ds=='collab':
    kk=torch.minimum(edge[0],edge[1])*pred.base.n+torch.maximum(edge[0],edge[1]);ix=torch.searchsorted(pred.base.k,kk);z=pred.value[ix];delta=pred.supplement(z).flatten()
   else:z=pred.branch_inputs(edge);delta=pred.added_delta(edge)
   norm=float(torch.sqrt(sum((p.detach()*p.detach()).sum() for p in pred.supplement.parameters())))
  np.savez_compressed(dest/('branch_probe_epoch%d.npz'%ep),pairs=pp,positive_prefix_count=min(1024,len(a['valid_pos'])),normalized_input=z.cpu().numpy(),branch_delta=delta.cpu().numpy())
  d['supplement_probe']=dict(applicable=True,n=len(pp),positive_prefix_count=min(1024,len(a['valid_pos'])),parameter_norm=norm,delta_mean=float(delta.mean()),delta_std=float(delta.std()))
 if ds=='collab':
  r=l.collab();n=len(a['x']);seen=np.isin(r.keys(a['valid_pos'],n),np.unique(r.keys(a['train'],n)))
  with np.load(dest/('validation_epoch%d.npz'%ep)) as z:ps=z['positive'];ns=z['negative']
  order=np.sort(ns);rank=1+.5*((len(ns)-np.searchsorted(order,ps,'left'))+(len(ns)-np.searchsorted(order,ps,'right')))
  for label,mask in [('seen_training_pair',seen),('not_seen_training_pair',~seen)]:d[label]=dict(n=int(mask.sum()),hits50=float((ps[mask]>np.partition(ns,-50)[-50]).mean()),hits10=float((ps[mask]>np.partition(ns,-10)[-10]).mean()),global_pool_mrr=float((1/rank[mask]).mean()))
 write(path,d)

def train(ds,seed,arm,smoke=False):
 torch.set_num_threads(3);dest=HERE/('smoke' if smoke else 'results')/ds/arm/('seed%d'%seed);dest.mkdir(parents=True,exist_ok=True);assert not (dest/'result.json').exists()
 model,pred,opt,data,tr,scope,a,stores,ev,audit,batch,ref=make(ds,seed,arm);write(dest/'PARAMETER_AUDIT.json',audit)
 started=time.perf_counter();history=[];trace=[];curves={};best=-float('inf');best_epoch=None;torch.cuda.reset_peak_memory_stats()
 for ep,neg in enumerate(l.schedule(ds,seed,a),1):
  assert ah(neg)==ref['trace'][ep-1]['negative_hash'],'NEGATIVE_SEQUENCE_CHANGED'
  if stores:pred.set_store(stores['train'])
  scope['negative_sampling']=lambda *args,**kwargs:torch.as_tensor(neg.T.copy(),device='cuda',dtype=torch.long)
  before=time.perf_counter();loss=scope['train'](model,pred,data,{'train':{'edge':tr[:min(batch,len(tr))] if smoke else tr}},opt,batch,True,[],None);torch.cuda.synchronize();assert np.isfinite(loss)
  with torch.no_grad():gradnorm=float(torch.sqrt(sum((p.grad.detach().float()**2).sum() for m in [model,pred] for p in m.parameters() if p.grad is not None)))
  history.append(dict(epoch=ep,loss=float(loss),seconds=time.perf_counter()-before,optimizer_steps=int(np.ceil((min(batch,len(tr)) if smoke else len(tr))/batch)),last_batch_gradient_l2=gradnorm,learning_rates=[x['lr'] for x in opt.param_groups]))
  trace.append(dict(epoch=ep,negative_hash=ah(neg),negative_count=len(neg),cpu_rng_hash=ah(torch.get_rng_state().numpy()),cuda_rng_hash=ah(torch.cuda.get_rng_state().cpu().numpy())))
  write(dest/'progress.json',dict(state='TRAINING',dataset=ds,arm=arm,seed=seed,epoch=ep,epochs=100,loss=float(loss),seconds=time.perf_counter()-started,test_opened=False));print('ATTRIBUTION_EPOCH',ds,arm,seed,ep,float(loss),flush=True)
  if smoke:write(dest/'SMOKE.json',dict(state='PASS',loss=float(loss),parameters=audit['total_parameters'],peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,initial_host_match=True,nonzero_head_swap_check=True,gradient_l2=gradnorm,test_opened=False));return
  if ep in l.EVAL:
   curves[str(ep)]=l.evaluate(ds,arm,model,pred,data,a,stores,None,ev,dest,ep);probe(ds,arm,pred,a,stores,dest,ep);value=curves[str(ep)]['hits50' if ds=='collab' else 'mrr']
   if value>best:best=value;best_epoch=ep;l.save_checkpoint(dest,'best_validation',model,pred,opt,ep,audit)
   write(dest/'validation_curve.json',dict(curve=curves,best_epoch=best_epoch,primary_fixed_epoch=100,test_opened=False))
  if ep in l.CKPT:l.save_checkpoint(dest,'epoch%d'%ep,model,pred,opt,ep,audit,recovery=True)
  if ep%10==0:write(dest/'training_history.json',dict(history=history,trace=trace,test_opened=False))
 write(dest/'result.json',dict(state='COMPLETE',dataset=ds,arm=arm,seed=seed,epochs=100,validation=curves,primary_fixed_epoch=100,best_validation_epoch=best_epoch,best_validation_metric=best,parameter_audit=audit,history=history,trace=trace,seconds=time.perf_counter()-started,peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,input_hashes={k:ah(v) for k,v in a.items()},test_opened=False,new_split=False))
 write(dest/'progress.json',dict(state='COMPLETE',epoch=100,test_opened=False))

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('command',choices=['prepare','train','smoke']);ap.add_argument('--dataset',choices=DS,required=True);ap.add_argument('--arm',choices=ARMS,default='NO_SOC');ap.add_argument('--seed',type=int,choices=range(3),default=0);a=ap.parse_args()
 prepare(a.dataset) if a.command=='prepare' else train(a.dataset,a.seed,a.arm,a.command=='smoke')
