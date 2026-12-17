"""One frozen implementation for ten exploratory L3 hypotheses, fixed100 only."""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ.setdefault(k,'3')
os.environ.setdefault('NUMBA_NUM_THREADS','4');os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import argparse,hashlib,importlib.util,json,sys,time
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from scipy.sparse import csr_matrix
import feature_ops as f
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sp=importlib.util.spec_from_file_location('ten_parent',ROOT/'SOC_ATTRIBUTION100_20261020/runner.py');c=importlib.util.module_from_spec(sp);sys.modules[sp.name]=c;sp.loader.exec_module(c);l=c.l;write=l.write;ah=l.ah
DS=['cora','pubmed','citeseer'];NAMES=f.NAMES;ARMS=NAMES+[z+'__SHUFFLE' for z in NAMES]+['COMMON_FOUR','METRIC_GENERIC','COV_GENERIC','BRIDGE_GENERIC']
def node_data(g,x):
 d=np.diff(g.indptr);S1=g.dot(x);T2=np.zeros((1,1));rows=np.repeat(np.arange(len(x)),d);edgecos=np.sum(x[rows]*x[g.indices],axis=1);SW=np.zeros((1,1));cohsum=np.asarray(csr_matrix((edgecos,g.indices,g.indptr),shape=g.shape).sum(1)).ravel();rng=np.random.RandomState(20261041);W=rng.choice(np.array([-1.,1.]),size=(x.shape[1],16))/4;Z=x.dot(W);SZ=g.dot(Z);Q=g.dot(np.einsum('ni,nj->nij',Z,Z).reshape(len(x),-1)).reshape(len(x),16,16);Pinv=np.linalg.inv(np.eye(16)[None]+Q)
 sigma=None;R=np.zeros((1,1));SR=R;xx=csr_matrix(x)
 args=(g.indptr,g.indices,edgecos,xx.indptr,xx.indices,xx.data,x,S1,np.linalg.norm(S1,axis=1),T2,np.linalg.norm(T2,axis=1),SW,np.linalg.norm(SW,axis=1),cohsum,Z,SZ,Q,Pinv,R,SR)
 return args,dict(Z=(Z[:,:8]*np.sqrt(2)).astype(np.float32),SZ=(SZ[:,:8]*np.sqrt(2)).astype(np.float32),degree=d,raw_sigma=sigma)
def initial_metric(seed):
 rng=np.random.RandomState(20261044+seed);z=rng.normal(size=8).astype(np.float32);return z/np.linalg.norm(z)
def metric_four(raw,keys,nodes,seed):
 n=len(nodes['Z']);u=keys//n;v=keys%n;z=nodes['Z'].astype(np.float64);sz=nodes['SZ'].astype(np.float64);a=initial_metric(seed).astype(np.float64);p=z.dot(a);s=sz.dot(a);du=nodes['degree'][u];dv=nodes['degree'][v]
 # A training edge is equivalent to the masked norm differing; use separately supplied edge flags.
 edge=nodes['is_edge'];mu=np.divide(s[u]-edge*p[v],raw[:,20],out=np.zeros(len(keys)),where=raw[:,20]>1e-12);mv=np.divide(s[v]-edge*p[u],raw[:,21],out=np.zeros(len(keys)),where=raw[:,21]>1e-12)
 return raw[:,22:26].astype(np.float64)+np.c_[p[u]*mv,p[v]*mu,p[u]*mu,p[v]*mv]
def centered(four):
 du=four[:,1]-four[:,2];dv=four[:,0]-four[:,3];return np.c_[.5*(du+dv),np.abs(du-dv)]
def norm(v,w,tied=False):
 mu=(v*w[:,None]).sum(0)/w.sum();ex=(v*v*w[:,None]).sum(0)/w.sum()
 if tied:
  for ix in ([[0,1],[2,3]] if tied is True else tied):mu[ix]=mu[ix].mean();ex[ix]=ex[ix].mean()
 sd=np.sqrt(np.maximum(ex-mu*mu,0)).clip(min=1e-8);return dict(mean=mu.tolist(),std=sd.tolist())
def donors(keys,g,x,cos,seed):
 n=len(x);u=keys//n;v=keys%n;d=np.diff(g.indptr);deg=np.c_[np.floor(np.log1p(d[u])/np.log(2)),np.floor(np.log1p(d[v])/np.log(2))].astype(np.int32);deg.sort(axis=1);bins=np.c_[deg,np.floor(cos*8).astype(np.int32)];_,gr=np.unique(bins,axis=0,return_inverse=True);order=np.argsort(gr,kind='stable');bounds=np.r_[0,np.flatnonzero(np.diff(gr[order]))+1,len(keys)];donor=np.arange(len(keys),dtype=np.int32);rng=np.random.RandomState(seed)
 for lo,hi in zip(bounds[:-1],bounds[1:]):
  ids=rng.permutation(order[lo:hi]);donor[ids]=np.roll(ids,1)
 assert np.array_equal(bins,bins[donor]);return donor
def prepare(ds):
 dest=HERE/'cache'/ds;dest.mkdir(parents=True,exist_ok=True)
 if (dest/'READY.json').exists():return
 started=time.perf_counter();j=l.joint();a=j.f.inputs('FINAL',ds);g=l.buddy().graph(a);x=a['x'].astype(np.float64);x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12);args,nodes=node_data(g,x);n=len(x);np.savez_compressed(dest/'nodes.npz',Z=nodes['Z'],SZ=nodes['SZ'],degree=nodes['degree']);norms={str(s):{} for s in range(3)};meta={}
 training_keys=np.unique(np.minimum(a['train'][:,0],a['train'][:,1])*n+np.maximum(a['train'][:,0],a['train'][:,1]))
 for split in ['train','valid']:
  with np.load(j.lm.DATA/ds/(split+'_features.npz')) as z:keys=z['keys'].copy();freq=z['frequency'][:,:3].copy() if split=='train' else None
  raw=np.empty((len(keys),34),np.float32)
  for lo in range(0,len(keys),16384):
   kk=keys[lo:lo+16384];raw[lo:lo+len(kk)]=f.compute(*args,np.c_[kk//n,kk%n]);write(dest/'progress.json',dict(split=split,done=lo+len(kk),total=len(keys),seconds=time.perf_counter()-started))
  assert np.isfinite(raw).all();assert np.allclose(raw[:,0]-raw[:,1],.5*(raw[:,22]+raw[:,23]-raw[:,24]-raw[:,25]),atol=2e-6)
  kk=keys[:128];swap=f.compute(*args,np.c_[kk%n,kk//n]);assert np.array_equal(raw[:128],swap)
  ix=np.searchsorted(training_keys,keys);is_edge=training_keys[ix.clip(max=len(training_keys)-1)]==keys;donor=donors(keys,g,x,raw[:,7],20261045+DS.index(ds)*101+(split=='valid'));nodes['is_edge']=is_edge;np.savez_compressed(dest/(split+'.npz'),keys=keys,norms=raw[:,20:22],four=raw[:,22:26],donor=donor,is_edge=is_edge)
  for i,name in enumerate(NAMES):
   if name!='IDENTITY_RESIDUAL_METRIC':np.savez_compressed(dest/(split+'_'+name+'.npz'),values=raw[:,2*i:2*i+2])
  for name,cols in [('COV_GENERIC',(26,30)),('BRIDGE_GENERIC',(30,34))]:np.savez_compressed(dest/(split+'_'+name+'.npz'),values=raw[:,cols[0]:cols[1]])
  change={}
  for i,name in enumerate(NAMES):
   if name=='IDENTITY_RESIDUAL_METRIC':v=centered(metric_four(raw,keys,nodes,0))
   else:v=raw[:,2*i:2*i+2].astype(np.float64)
   change[name]=dict(std=v.std(0).tolist(),nonzero_fraction=float((np.abs(v).max(1)>1e-8).mean()),shuffle_change=float((np.abs(v-v[donor]).max(1)>1e-7).mean()))
  if split=='train':
   for seed in range(3):
    w=freq[:,seed].astype(np.float64)
    for i,name in enumerate(NAMES):
     v=centered(metric_four(raw,keys,nodes,seed)) if name=='IDENTITY_RESIDUAL_METRIC' else raw[:,2*i:2*i+2].astype(np.float64);norms[str(seed)][name]=norm(v,w)
    norms[str(seed)]['COMMON_FOUR']=norm(raw[:,22:26].astype(np.float64),w,True);norms[str(seed)]['METRIC_GENERIC']=norm(metric_four(raw,keys,nodes,seed),w,True);norms[str(seed)]['COV_GENERIC']=norm(raw[:,26:30].astype(np.float64),w);norms[str(seed)]['BRIDGE_GENERIC']=norm(raw[:,30:34].astype(np.float64),w,[[2,3]])
  meta[split]=dict(n=len(keys),keys_hash=ah(keys),raw_hash=ah(raw),candidate_diagnostics=change,endpoint_swap=True)
 write(dest/'norms.json',norms);write(dest/'READY.json',dict(state='COMPLETE',dataset=ds,seconds=time.perf_counter()-started,splits=meta,projections='fixed Rademacher16 seed20261041; no search; no RFF/MMD trial',test_opened=False))

class GenericFour(nn.Module):
 def __init__(self,seed,bridge):
  super().__init__();self.net=c.oldsoc().Supplement(seed,'FOUR_MOMENT_MLP').net;self.bridge=bridge
 def forward(self,z):return .5*(self.net(z)+self.net(z[:,[0,1,3,2]])) if self.bridge else self.net(z)

class Supplement(nn.Module):
 def __init__(self,base,ds,seed,arm,stores):
  super().__init__();self.base=base;self.arm=arm;self.sham=arm.endswith('__SHUFFLE');self.kind=arm.replace('__SHUFFLE','');self.metric=self.kind in ['IDENTITY_RESIDUAL_METRIC','METRIC_GENERIC'];self.store=None;self.values={};self.tables={};self.donors={};self.keys={};self.store=stores['train'];self.n=None
  head='FOUR_MOMENT_MLP' if self.kind in ['COMMON_FOUR','METRIC_GENERIC'] else 'SOC';self.supplement=GenericFour(seed,self.kind=='BRIDGE_GENERIC') if self.kind in ['COV_GENERIC','BRIDGE_GENERIC'] else c.oldsoc().Supplement(seed,head);normal=json.loads((HERE/'cache'/ds/'norms.json').read_text())[str(seed)][self.kind];self.register_buffer('mu',torch.tensor(normal['mean'],device='cuda'),persistent=False);self.register_buffer('sd',torch.tensor(normal['std'],device='cuda'),persistent=False)
  if self.metric:
   with np.load(HERE/'cache'/ds/'nodes.npz') as z:self.register_buffer('Z',torch.tensor(z['Z'],device='cuda'),persistent=False);self.register_buffer('SZ',torch.tensor(z['SZ'],device='cuda'),persistent=False);self.n=len(z['Z'])
   self.metric_vector=nn.Parameter(torch.tensor(initial_metric(seed),device='cuda'))
  for split,store in stores.items():
   with np.load(HERE/'cache'/ds/(split+'.npz')) as z:
    assert np.array_equal(z['keys'],store.keys.cpu().numpy());self.donors[id(store)]=torch.tensor(z['donor'].astype(np.int64),device='cuda')
    if self.metric:self.tables[id(store)]=torch.tensor(np.c_[z['norms'],z['four'],z['is_edge'].astype(np.float32)],device='cuda');self.keys[id(store)]=store.keys
    else:
     if self.kind=='COMMON_FOUR':v=z['four']
     else:
      with np.load(HERE/'cache'/ds/(split+'_'+self.kind+'.npz')) as zz:v=zz['values']
     v=v[z['donor']] if self.sham else v;self.values[id(store)]=torch.tensor(((v.astype(np.float64)-normal['mean'])/normal['std']).astype(np.float32),device='cuda')
 def set_store(self,store):self.store=store;self.base.set_store(store)
 def setalpha(self,a):return self.base.setalpha(a)
 def branch_inputs(self,edge):
  ix=self.store.lookup(edge.T)
  if not self.metric:return self.values[id(self.store)][ix]
  if self.sham:ix=self.donors[id(self.store)][ix]
  key=self.keys[id(self.store)][ix];u=key//self.n;v=key%self.n;row=self.tables[id(self.store)][ix];a=F.normalize(self.metric_vector,dim=0,eps=1e-8);pu=self.Z[u].matmul(a);pv=self.Z[v].matmul(a);mu=torch.where(row[:,0]>1e-12,(self.SZ[u].matmul(a)-row[:,6]*pv)/row[:,0].clamp(min=1e-12),torch.zeros_like(pu));mv=torch.where(row[:,1]>1e-12,(self.SZ[v].matmul(a)-row[:,6]*pu)/row[:,1].clamp(min=1e-12),torch.zeros_like(pv));four=row[:,2:6]+torch.stack([pu*mv,pv*mu,pu*mu,pv*mv],1)
  if self.kind=='METRIC_GENERIC':value=four
  else:
   du=four[:,1]-four[:,2];dv=four[:,0]-four[:,3];value=torch.stack([.5*(du+dv),(du-dv).abs()],1)
  return (value-self.mu)/self.sd
 def added_delta(self,edge):return self.supplement(self.branch_inputs(edge)).flatten()
 def forward(self,x,adj,edge,*args,**kw):
  out=self.base(x,adj,edge,*args,**kw);return out+self.added_delta(edge).reshape(out.shape)
 def multidomainforward(self,x,adj,edge,*args,**kw):
  out=self.base.multidomainforward(x,adj,edge,*args,**kw);return out+self.added_delta(edge).reshape((-1,)+(1,)*(out.ndim-1))
def make(ds,seed,arm):
 model,base,oldopt,data,tr,scope,a,stores,ev,audit,batch,ref=c.make(ds,seed,'NO_SOC');pred=Supplement(base,ds,seed,arm,stores).cuda();pred.set_store(stores['train']);rates=[g['lr'] for g in oldopt.param_groups];opt=torch.optim.Adam([dict(params=model.parameters(),lr=rates[0]),dict(params=pred.parameters(),lr=rates[1])]);extra=41 if pred.metric else 33;audit.update(arm=arm,total_parameters=sum(p.numel() for obj in [model,pred] for p in obj.parameters()),new_supplement_parameters=extra,full_added_parameters_over_NCNC=1781+extra,initial_new_head_hash=c.statehash(pred.supplement),parameter_match_scope='33-head all fixed candidates; identity metric and metric-generic add same8parameter vector',new_feature_normalization='training occurrence frequency only; FOUR endpoint-pair tied');return model,pred,opt,data,tr,scope,a,stores,ev,audit,batch,ref
def train(ds,seed,arm,smoke=False):
 torch.set_num_threads(3);dest=HERE/('smoke' if smoke else 'results')/ds/arm/('seed%d'%seed);dest.mkdir(parents=True,exist_ok=True);assert not (dest/'result.json').exists();model,pred,opt,data,tr,scope,a,stores,ev,audit,batch,ref=make(ds,seed,arm);write(dest/'PARAMETER_AUDIT.json',audit);edge=torch.tensor(a['train'][:32].T,device='cuda')
 if smoke:
  with torch.no_grad():
   assert torch.equal(pred.added_delta(edge),torch.zeros(32,device='cuda'));last=pred.supplement.net[-1];old=last.weight.clone();last.weight.fill_(.2);assert torch.allclose(pred.added_delta(edge),pred.added_delta(edge.flip(0)),atol=1e-6);last.weight.copy_(old)
 history=[];trace=[];curves={};start=time.perf_counter();torch.cuda.reset_peak_memory_stats()
 for ep,neg in enumerate(l.schedule(ds,seed,a),1):
  if ep>100:break
  assert ah(neg)==ref['trace'][ep-1]['negative_hash'];pred.set_store(stores['train']);scope['negative_sampling']=lambda *args,**kwargs:torch.tensor(neg.T.copy(),device='cuda');before=time.perf_counter();loss=scope['train'](model,pred,data,{'train':{'edge':tr[:min(batch,len(tr))] if smoke else tr}},opt,batch,True,[],None);torch.cuda.synchronize();assert np.isfinite(loss);grad=float(torch.sqrt(sum((p.grad**2).sum() for p in pred.supplement.parameters() if p.grad is not None)));history.append(dict(epoch=ep,loss=float(loss),seconds=time.perf_counter()-before,head_gradient_l2=grad));trace.append(dict(epoch=ep,negative_hash=ah(neg),cpu_rng_hash=ah(torch.get_rng_state().numpy()),cuda_rng_hash=ah(torch.cuda.get_rng_state().cpu().numpy())))
  if pred.metric:history[-1]['metric_gradient_l2']=float(pred.metric_vector.grad.norm())
  write(dest/'progress.json',dict(state='TRAINING',dataset=ds,arm=arm,seed=seed,epoch=ep,epochs=100,loss=float(loss),test_opened=False));print('TEN_L3_100_EPOCH',ds,arm,seed,ep,float(loss),flush=True)
  if smoke:
   if ep==2:
    assert grad>0
    if pred.metric:assert history[-1]['metric_gradient_l2']>0
    write(dest/'SMOKE.json',dict(state='PASS',parameters=audit['total_parameters'],new_parameters=audit['new_supplement_parameters'],history=history,swap_nonzero_head=True,test_opened=False));return
   continue
  if ep in ([5]+list(range(10,101,10))):curves[str(ep)]=l.evaluate(ds,arm,model,pred,data,a,stores,None,ev,dest,ep);c.probe(ds,arm,pred,a,stores,dest,ep);write(dest/'validation_curve.json',dict(curve=curves,primary_fixed_epoch=100,test_opened=False))
  if ep%5==0:write(dest/'training_history.json',dict(history=history,trace=trace,test_opened=False))
 l.save_checkpoint(dest,'epoch100',model,pred,opt,100,audit,recovery=False);write(dest/'result.json',dict(state='COMPLETE',dataset=ds,arm=arm,seed=seed,epochs=100,validation=curves,primary_fixed_epoch=100,parameter_audit=audit,history=history,trace=trace,input_hashes={k:ah(v) for k,v in a.items()},seconds=time.perf_counter()-start,peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,test_opened=False,new_split=False));write(dest/'progress.json',dict(state='COMPLETE',epoch=100,test_opened=False))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('command',choices=['prepare','train','smoke']);ap.add_argument('--dataset',choices=DS,required=True);ap.add_argument('--arm',choices=ARMS,default=NAMES[0]);ap.add_argument('--seed',type=int,default=0);a=ap.parse_args();prepare(a.dataset) if a.command=='prepare' else train(a.dataset,a.seed,a.arm,a.command=='smoke')
