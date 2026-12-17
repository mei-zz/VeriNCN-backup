"""Frozen LOO plus one matched 33-parameter supplementary response head."""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ.setdefault(k,'3')
os.environ.setdefault('NUMBA_NUM_THREADS','4');os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import argparse,importlib.util,json,sys,time
from pathlib import Path
import numpy as np
import torch
from torch import nn
from scipy.sparse import csr_matrix
import loo_features as f
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
PARENT=ROOT/'L3_TEN_CANDIDATES100_20261021';sys.path.insert(0,str(PARENT))
sp=importlib.util.spec_from_file_location('loo_parent',PARENT/'runner.py');p=importlib.util.module_from_spec(sp);sys.modules[sp.name]=p;sp.loader.exec_module(p)
c=p.c;l=p.l;write=l.write;ah=l.ah;DS=p.DS;NAMES=f.NAMES;ARMS=f.ARMS

def prepare(ds):
 dest=HERE/'cache'/ds;dest.mkdir(parents=True,exist_ok=True)
 if (dest/'READY.json').is_file():return
 start=time.perf_counter();j=l.joint();a=j.f.inputs('FINAL',ds);g=l.buddy().graph(a);x=a['x'].astype(np.float64);x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12);xx=csr_matrix(x);S=g.dot(x);ns=np.linalg.norm(S,axis=1);degree=np.diff(g.indptr);bins=np.floor(np.log2(1+degree)).astype(np.int32);order=np.argsort(bins,kind='stable').astype(np.int32);rng=np.random.RandomState(20261071)
 counts=np.bincount(bins);bp=np.r_[0,np.cumsum(counts)]
 for lo,hi in zip(bp[:-1],bp[1:]):rng.shuffle(order[lo:hi])
 hp=np.arange(len(x),dtype=np.int32)
 for lo,hi in zip(bp[:-1],bp[1:]):ids=order[lo:hi];hp[ids]=np.roll(ids,1)
 assert np.array_equal(bins,bins[hp]);h=ns/np.maximum(degree,1)
 write(dest/'progress.json',dict(stage='REFERENCE_PREPARATION',seconds=time.perf_counter()-start))
 refs,rm,eh,fb=f.references(g.indptr,g.indices,xx.indptr,xx.indices,xx.data,x,S,order,bp,bins)
 args=(g.indptr,g.indices,xx.indptr,xx.indices,xx.data,x,S,ns,h,hp,refs,rm,eh,fb)
 norms={str(s):{} for s in range(3)};meta={}
 for split in ['train','valid']:
  with np.load(j.lm.DATA/ds/(split+'_features.npz')) as z:keys=z['keys'].copy();freq=z['frequency'][:,:3].copy() if split=='train' else None
  raw=np.empty((len(keys),62),np.float32);n=len(x)
  for lo in range(0,len(keys),8192):
   kk=keys[lo:lo+8192];raw[lo:lo+len(kk)]=f.compute(*args,np.c_[kk//n,kk%n]);write(dest/'progress.json',dict(stage='FEATURES',split=split,done=lo+len(kk),total=len(keys),seconds=time.perf_counter()-start))
  assert np.isfinite(raw).all();kk=keys[:64];swap=f.compute(*args,np.c_[kk%n,kk//n]);assert np.array_equal(raw[:64],swap)
  # Legacy LOO statistics are independently implemented; target-edge masking must agree.
  with np.load(PARENT/'cache'/ds/(split+'_LOO_INFLUENCE.npz')) as z:old=z['values']
  err=float(np.abs(raw[:,52:54]-old).max());assert err<2e-5,('LOO_MISMATCH',ds,split,err)
  cos=np.array([f.dotnodes(xx.indptr,xx.indices,xx.data,int(k//n),int(k%n)) for k in keys])
  donor=p.donors(keys,g,x,cos,20261072+DS.index(ds)*101+(split=='valid'));np.savez_compressed(dest/(split+'.npz'),keys=keys,donor=donor,diagnostics=raw[:,54:])
  diagnostics={}
  for name,cols in f.SLICES.items():
   values=raw[:,cols[0]:cols[1]];np.savez_compressed(dest/(split+'_'+name+'.npz'),values=values)
   if split=='train':
    for seed in range(3):norms[str(seed)][name]=p.norm(values.astype(np.float64),freq[:,seed].astype(np.float64),name=='RAW_FOUR')
   if name in NAMES:
    target=f.CONTROLS[name];other=values[donor] if target.endswith('__SHUFFLE') else raw[:,slice(*f.SLICES[target])]
    diagnostics[name]=dict(std=values.std(0).tolist(),nonzero_fraction=float((np.abs(values).max(1)>1e-8).mean()),mechanism_control=target,feature_change_fraction=float((np.abs(values-other).max(1)>1e-7).mean()))
  d=raw[:,54:];meta[split]=dict(candidates=len(keys),keys_hash=ah(keys),raw_hash=ah(raw),legacy_loo_max_error=err,endpoint_swap_exact=True,candidate_diagnostics=diagnostics,shared_at_least_two=float((d[:,1]>=2).mean()),replacement_event_coverage=float(d[:,2].sum()/max(d[:,0].sum(),1)),same_degree_bucket_fraction=float(d[:,3].sum()/max(d[:,2].sum(),1)),proper_coalition_fraction=float((d[:,4]>0).mean()),pair_fraction=float((d[:,5]>0).mean()),ego_edges_fraction=float((d[:,6]>0).mean()))
 write(dest/'norms.json',norms);write(dest/'READY.json',dict(state='COMPLETE',dataset=ds,seconds=time.perf_counter()-start,splits=meta,reference_fallback_fraction=float(fb.mean()),reference_mean_cosine_mismatch=float(rm[:,:,2][refs>=0].mean()),peak_memory_notes='CPU-only exact features; GPU fixed 2/4D lookup',test_opened=False,new_split=False))

class HeadFour(nn.Module):
 def __init__(self,seed,sym):
  super().__init__();self.net=c.oldsoc().Supplement(seed,'FOUR_MOMENT_MLP').net;self.sym=sym
 def forward(self,z):return .5*(self.net(z)+self.net(z[:,[1,0,3,2]])) if self.sym else self.net(z)

class Supplement(nn.Module):
 def __init__(self,base,ds,seed,arm,stores):
  super().__init__();self.base=base;self.arm=arm;self.kind=arm.replace('__SHUFFLE','');self.store=stores['train'];self.values={}
  normal=json.loads((HERE/'cache'/ds/'norms.json').read_text())[str(seed)][self.kind];dim=len(normal['mean']);self.supplement=HeadFour(seed+97,self.kind=='RAW_FOUR') if dim==4 else c.oldsoc().Supplement(seed+97,'SOC')
  for split,store in stores.items():
   with np.load(HERE/'cache'/ds/(split+'.npz')) as z:assert np.array_equal(z['keys'],store.keys.cpu().numpy());donor=z['donor']
   with np.load(HERE/'cache'/ds/(split+'_'+self.kind+'.npz')) as z:v=z['values']
   if arm.endswith('__SHUFFLE'):v=v[donor]
   self.values[id(store)]=torch.tensor(((v.astype(np.float64)-normal['mean'])/normal['std']).astype(np.float32),device='cuda')
 def set_store(self,s):self.store=s;self.base.set_store(s)
 def setalpha(self,a):return self.base.setalpha(a)
 def branch_inputs(self,edge):return self.values[id(self.store)][self.store.lookup(edge.T)]
 def added_delta(self,edge):return self.supplement(self.branch_inputs(edge)).flatten()
 def forward(self,x,adj,edge,*args,**kw):
  out=self.base(x,adj,edge,*args,**kw);return out+self.added_delta(edge).reshape(out.shape)
 def multidomainforward(self,x,adj,edge,*args,**kw):
  out=self.base.multidomainforward(x,adj,edge,*args,**kw);return out+self.added_delta(edge).reshape((-1,)+(1,)*(out.ndim-1))

def make(ds,seed,arm):
 model,base,oldopt,data,tr,scope,a,stores,ev,audit,batch,ref=p.make(ds,seed,'LOO_INFLUENCE');pred=Supplement(base,ds,seed,arm,stores).cuda();pred.set_store(stores['train']);rates=[g['lr'] for g in oldopt.param_groups];opt=torch.optim.Adam([dict(params=model.parameters(),lr=rates[0]),dict(params=pred.parameters(),lr=rates[1])]);extra=sum(z.numel() for z in pred.supplement.parameters());assert extra==33
 audit.update(arm=arm,total_parameters=sum(z.numel() for obj in [model,pred] for z in obj.parameters()),new_supplement_parameters=33,full_added_parameters_over_NCNC=1847,base='frozen definition original L3 + old LOO; trained jointly from init',initial_base_loo_head_hash=c.statehash(base.supplement),initial_new_head_hash=c.statehash(pred.supplement),parameter_match_scope='all27 arms add exactly33 over identical oldLOO model',new_feature_normalization='training occurrence frequency only; RAW_FOUR endpoint tied')
 return model,pred,opt,data,tr,scope,a,stores,ev,audit,batch,ref

def train(ds,seed,arm,smoke=False):
 torch.set_num_threads(3);dest=HERE/('smoke' if smoke else 'results')/ds/arm/('seed%d'%seed);dest.mkdir(parents=True,exist_ok=True);assert not (dest/'result.json').exists();model,pred,opt,data,tr,scope,a,stores,ev,audit,batch,ref=make(ds,seed,arm);write(dest/'PARAMETER_AUDIT.json',audit);edge=torch.tensor(a['train'][:32].T,device='cuda')
 if smoke:
  with torch.no_grad():
   assert torch.equal(pred.added_delta(edge),torch.zeros(32,device='cuda'));last=pred.supplement.net[-1];old=last.weight.clone();last.weight.fill_(.2);assert torch.allclose(pred.added_delta(edge),pred.added_delta(edge.flip(0)),atol=1e-6);last.weight.copy_(old)
 history=[];trace=[];curves={};start=time.perf_counter();torch.cuda.reset_peak_memory_stats()
 for ep,neg in enumerate(l.schedule(ds,seed,a),1):
  if ep>100:break
  assert ah(neg)==ref['trace'][ep-1]['negative_hash'];pred.set_store(stores['train']);scope['negative_sampling']=lambda *args,**kwargs:torch.tensor(neg.T.copy(),device='cuda');before=time.perf_counter();loss=scope['train'](model,pred,data,{'train':{'edge':tr[:min(batch,len(tr))] if smoke else tr}},opt,batch,True,[],None);torch.cuda.synchronize();assert np.isfinite(loss);grad=float(torch.sqrt(sum((z.grad**2).sum() for z in pred.supplement.parameters() if z.grad is not None)));history.append(dict(epoch=ep,loss=float(loss),seconds=time.perf_counter()-before,head_gradient_l2=grad));trace.append(dict(epoch=ep,negative_hash=ah(neg),cpu_rng_hash=ah(torch.get_rng_state().numpy()),cuda_rng_hash=ah(torch.cuda.get_rng_state().cpu().numpy())));write(dest/'progress.json',dict(state='TRAINING',dataset=ds,arm=arm,seed=seed,epoch=ep,epochs=100,loss=float(loss),test_opened=False));print('LOO_TEN_100',ds,arm,seed,ep,float(loss),flush=True)
  if smoke:
   if ep==2:assert grad>0;write(dest/'SMOKE.json',dict(state='PASS',parameters=audit['total_parameters'],new_parameters=33,history=history,swap_nonzero_head=True,test_opened=False));return
   continue
  if ep in ([5]+list(range(10,101,10))):curves[str(ep)]=l.evaluate(ds,arm,model,pred,data,a,stores,None,ev,dest,ep);c.probe(ds,arm,pred,a,stores,dest,ep);write(dest/'validation_curve.json',dict(curve=curves,primary_fixed_epoch=100,test_opened=False))
  if ep%5==0:write(dest/'training_history.json',dict(history=history,trace=trace,test_opened=False))
 l.save_checkpoint(dest,'epoch100',model,pred,opt,100,audit,recovery=False);write(dest/'result.json',dict(state='COMPLETE',dataset=ds,arm=arm,seed=seed,epochs=100,validation=curves,primary_fixed_epoch=100,parameter_audit=audit,history=history,trace=trace,input_hashes={k:ah(v) for k,v in a.items()},seconds=time.perf_counter()-start,peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,test_opened=False,new_split=False));write(dest/'progress.json',dict(state='COMPLETE',epoch=100,test_opened=False))

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('command',choices=['prepare','train','smoke']);ap.add_argument('--dataset',choices=DS,required=True);ap.add_argument('--arm',choices=ARMS,default=NAMES[0]);ap.add_argument('--seed',type=int,default=0);a=ap.parse_args();prepare(a.dataset) if a.command=='prepare' else train(a.dataset,a.seed,a.arm,a.command=='smoke')
