"""Bounded learned-context calibration screen; old methods and test untouched."""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ.setdefault(k,'3')
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8');os.environ.setdefault('NUMBA_NUM_THREADS','4')
import argparse,gzip,importlib.util,json,random,sys,time
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sp=importlib.util.spec_from_file_location('learned_context_parent',ROOT/'SOC_ATTRIBUTION100_20261020/runner.py');c=importlib.util.module_from_spec(sp);sys.modules[sp.name]=c;sp.loader.exec_module(c);l=c.l;write=l.write;ah=l.ah
DS=['cora','pubmed','citeseer'];ARMS=['LEARNED_CONTRAST','LEARNED_RAW','LEARNED_FOUR','LEARNED_SHUFFLE'];EVAL=[5,10,20,30,40,50]

class Learned(nn.Module):
 def __init__(self,base,a,seed,arm):
  super().__init__();self.base=base;self.arm=arm;self.store=None;n,d=a['x'].shape
  x=a['x'].astype(np.float32);x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12);g=l.buddy().graph(a).astype(np.float32);rows=np.repeat(np.arange(n),np.diff(g.indptr));adj=torch.sparse_coo_tensor(torch.tensor(np.stack([rows,g.indices]),device='cuda'),torch.ones(len(rows),device='cuda'),(n,n)).coalesce()
  self.register_buffer('attrs',torch.tensor(x,device='cuda'),persistent=False);self.register_buffer('adjacency',adj,persistent=False)
  kk=np.unique(np.minimum(a['train'][:,0],a['train'][:,1])*n+np.maximum(a['train'][:,0],a['train'][:,1]));self.register_buffer('training_keys',torch.tensor(kk,device='cuda'),persistent=False);self.n=n
  sums=g.dot(x);sums/=np.maximum(np.linalg.norm(sums,axis=1,keepdims=True),1e-12);coherence=np.sum(x*sums,axis=1);bins=np.c_[np.diff(g.indptr),np.floor(coherence*4).astype(int)];_,groups=np.unique(bins,axis=0,return_inverse=True);donor=np.arange(n);rng=np.random.RandomState(20261030+seed)
  for group in np.unique(groups):
   ix=np.flatnonzero(groups==group)
   if len(ix)>1:
    ix=rng.permutation(ix);donor[ix]=np.roll(ix,1)
  assert np.array_equal(bins,bins[donor]);self.register_buffer('donor',torch.tensor(donor,device='cuda'),persistent=False);self.donor_change=float((donor!=np.arange(n)).mean())
  with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
   torch.manual_seed(20261030+seed);self.encoder=nn.Sequential(nn.Linear(d,16),nn.ReLU(),nn.Linear(16,8)).cuda();nn.init.zeros_(self.encoder[0].bias);nn.init.zeros_(self.encoder[2].bias)
  self.supplement=c.oldsoc().Supplement(seed,'FOUR_MOMENT_MLP' if arm=='LEARNED_FOUR' else 'SOC')
 def set_store(self,store):self.store=store;self.base.set_store(store)
 def setalpha(self,a):return self.base.setalpha(a)
 def latent(self):
  z=F.normalize(self.encoder(self.attrs),dim=1,eps=1e-8);return z,torch.sparse.mm(self.adjacency,z)
 def contexts(self,z,sums,edge,sham=False):
  u,v=edge;n=self.n;key=torch.minimum(u,v)*n+torch.maximum(u,v);ix=torch.searchsorted(self.training_keys,key);present=self.training_keys[ix.clamp(max=len(self.training_keys)-1)]==key
  def get(node):
   correction=((node==u)&present).unsqueeze(1)*z[v]+((node==v)&present).unsqueeze(1)*z[u];return F.normalize(sums[node]-correction,dim=1,eps=1e-8)
  return get(self.donor[u] if sham else u),get(self.donor[v] if sham else v)
 def branch_inputs(self,edge):
  z,sums=self.latent();u,v=edge;mu,mv=self.contexts(z,sums,edge,self.arm=='LEARNED_SHUFFLE');crossuv=(z[u]*mv).sum(1);crossvu=(z[v]*mu).sum(1);ownu=(z[u]*mu).sum(1);ownv=(z[v]*mv).sum(1)
  if self.arm=='LEARNED_FOUR':return torch.stack([crossuv,crossvu,ownu,ownv],1)
  du=crossvu-ownu;dv=crossuv-ownv
  return torch.stack([.5*(crossuv+crossvu),(crossuv-crossvu).abs()],1) if self.arm=='LEARNED_RAW' else torch.stack([.5*(du+dv),(du-dv).abs()],1)
 def added_delta(self,edge):return self.supplement(self.branch_inputs(edge)).flatten()
 def forward(self,x,adj,edge,*args,**kw):
  out=self.base(x,adj,edge,*args,**kw);return out+self.added_delta(edge).reshape(out.shape)
 def multidomainforward(self,x,adj,edge,*args,**kw):
  out=self.base.multidomainforward(x,adj,edge,*args,**kw);return out+self.added_delta(edge).reshape((-1,)+(1,)*(out.ndim-1))

def make(ds,seed,arm):
 model,base,oldopt,data,tr,scope,a,stores,ev,audit,batch,ref=c.make(ds,seed,'NO_SOC');pred=Learned(base,a,seed,arm).cuda();pred.set_store(stores['train']);rates=[g['lr'] for g in oldopt.param_groups];opt=torch.optim.Adam([dict(params=model.parameters(),lr=rates[0]),dict(params=pred.parameters(),lr=rates[1])]);enc=sum(p.numel() for p in pred.encoder.parameters());assert enc==16*a['x'].shape[1]+152
 audit.update(arm=arm,total_parameters=sum(p.numel() for obj in [model,pred] for p in obj.parameters()),encoder_parameters=enc,supplement_parameters=33,full_added_parameters_over_NCNC=1781+enc+33,encoder_init_hash=c.statehash(pred.encoder),head_init_hash=c.statehash(pred.supplement),initial_added_head_hash=c.statehash(pred.supplement),donor_changed_fraction=pred.donor_change,parameter_match_scope='all four learned arms; NO_SOC and CAPACITY are smaller performance references',frozen_definitions_unchanged=True)
 return model,pred,opt,data,tr,scope,a,stores,ev,audit,batch,ref

def sanity(ds,seed,arm):
 model,pred,opt,data,tr,scope,a,stores,ev,audit,batch,ref=make(ds,seed,arm);edge=torch.tensor(a['train'][:32].T,device='cuda');dest=HERE/'smoke'/ds/arm/('seed%d'%seed);dest.mkdir(parents=True,exist_ok=True)
 with torch.no_grad():
  assert torch.equal(pred.added_delta(edge),torch.zeros(32,device='cuda'));last=pred.supplement.net[-1];old=last.weight.clone();last.weight.fill_(.2);assert torch.allclose(pred.added_delta(edge),pred.added_delta(edge.flip(0)),atol=1e-6);last.weight.copy_(old)
  z,sums=pred.latent();mu,mv=pred.contexts(z,sums,edge);g=l.buddy().graph(a)
  for k,(u,v) in enumerate(a['train'][:32]):
   for node,other,m in [(u,v,mu),(v,u,mv)]:
    ids=g.getrow(node).indices;ids=ids[ids!=other];expected=F.normalize(z[torch.tensor(ids.copy(),device='cuda')].sum(0),dim=0,eps=1e-8);assert torch.allclose(m[k],expected,atol=2e-6),'TARGET_MASK_MISMATCH'
  if arm=='LEARNED_SHUFFLE':
   sham=pred.contexts(z,sums,edge,True)
   for k,(u,v) in enumerate(a['train'][:32]):
    for node,m in [(int(pred.donor[u]),sham[0]),(int(pred.donor[v]),sham[1])]:
     ids=g.getrow(node).indices;ids=ids[ids!=v] if node==u else ids[ids!=u] if node==v else ids;expected=F.normalize(z[torch.tensor(ids.copy(),device='cuda')].sum(0),dim=0,eps=1e-8);assert torch.allclose(m[k],expected,atol=2e-6)
  actual=pred.branch_inputs(edge);audit['nonzero_feature_std']=actual.std(0).cpu().tolist();audit['swap_and_exact_target_mask']=True
 grads=[]
 for ep,neg in enumerate(l.schedule(ds,seed,a),1):
  scope['negative_sampling']=lambda *args,**kwargs:torch.tensor(neg.T.copy(),device='cuda');loss=scope['train'](model,pred,data,{'train':{'edge':tr[:min(batch,len(tr))]}},opt,batch,True,[],None);grad=float(torch.sqrt(sum((p.grad**2).sum() for p in pred.encoder.parameters() if p.grad is not None)));grads.append(grad);assert np.isfinite(loss)
  if ep==2:break
 assert grads[1]>0,'ENCODER_NOT_LEARNING';audit.update(state='PASS',encoder_gradient_steps=grads,test_opened=False);write(dest/'SMOKE.json',audit)

def train(ds,seed,arm,epochs,resume):
 torch.set_num_threads(3);phase='screen' if epochs==20 else 'extended';dest=HERE/phase/ds/arm/('seed%d'%seed);dest.mkdir(parents=True,exist_ok=True);assert not (dest/'result.json').exists();model,pred,opt,data,tr,scope,a,stores,ev,audit,batch,ref=make(ds,seed,arm);history=[];trace=[];curves={};start_ep=0;best=-1.;bestep=None
 if resume:
  src=HERE/'screen'/ds/arm/('seed%d'%seed)
  with gzip.open(src/'epoch20.pt.gz','rb') as f:s=torch.load(f,map_location='cuda',weights_only=False)
  old=json.loads((src/'result.json').read_text());model.load_state_dict(s['model']);pred.load_state_dict(s['predictor']);opt.load_state_dict(s['optimizer']);history=old['history'];trace=old['trace'];curves=old['validation'];start_ep=20;best=old['best_validation_metric'];bestep=old['best_validation_epoch'];torch.set_rng_state(s['cpu_rng'].cpu());torch.cuda.set_rng_state(s['cuda_rng'].cpu());np.random.set_state(s['numpy_rng']);random.setstate(s['python_rng']);del s
 write(dest/'PARAMETER_AUDIT.json',audit);started=time.perf_counter();torch.cuda.reset_peak_memory_stats()
 for ep,neg in enumerate(l.schedule(ds,seed,a),1):
  if ep>epochs:break
  assert ah(neg)==ref['trace'][ep-1]['negative_hash']
  if ep<=start_ep:continue
  pred.set_store(stores['train']);scope['negative_sampling']=lambda *args,**kwargs:torch.tensor(neg.T.copy(),device='cuda');before=time.perf_counter();loss=scope['train'](model,pred,data,{'train':{'edge':tr}},opt,batch,True,[],None);torch.cuda.synchronize();assert np.isfinite(loss);grad=float(torch.sqrt(sum((p.grad**2).sum() for p in pred.encoder.parameters() if p.grad is not None)));history.append(dict(epoch=ep,loss=float(loss),seconds=time.perf_counter()-before,encoder_gradient_l2=grad));trace.append(dict(epoch=ep,negative_hash=ah(neg),cpu_rng_hash=ah(torch.get_rng_state().numpy()),cuda_rng_hash=ah(torch.cuda.get_rng_state().cpu().numpy())))
  write(dest/'progress.json',dict(state='TRAINING',dataset=ds,arm=arm,seed=seed,epoch=ep,epochs=epochs,loss=float(loss),encoder_gradient_l2=grad,test_opened=False));print('LEARNED_CONTEXT_EPOCH',ds,arm,seed,ep,float(loss),grad,flush=True)
  if ep in EVAL:
   curves[str(ep)]=l.evaluate(ds,arm,model,pred,data,a,stores,None,ev,dest,ep);c.probe(ds,arm,pred,a,stores,dest,ep)
   with torch.no_grad():
    z,_=pred.latent();diag=dict(dimension_std=z.std(0).cpu().tolist(),embedding_sha256=ah(z.cpu().numpy()),parameter_hash=c.statehash(pred.encoder),test_opened=False)
    if arm=='LEARNED_SHUFFLE':
     pp=np.r_[a['valid_pos'][:2048],a['valid_neg'].reshape(-1,2)[:2048]];edge=torch.tensor(pp.T,device='cuda');sham=pred.branch_inputs(edge);pred.arm='LEARNED_CONTRAST';true=pred.branch_inputs(edge);pred.arm=arm;diag['actual_shuffle_input_change_fraction']=float(((true-sham).abs().max(1).values>1e-6).float().mean());diag['probe_size']=len(pp)
    write(dest/('encoder_epoch%d.json'%ep),diag)
   val=curves[str(ep)]['mrr']
   if val>best:best=val;bestep=ep;l.save_checkpoint(dest,'best_validation',model,pred,opt,ep,audit)
   write(dest/'validation_curve.json',dict(curve=curves,primary_fixed_epoch=epochs,test_opened=False))
  if ep in [10,20,50]:l.save_checkpoint(dest,'epoch%d'%ep,model,pred,opt,ep,audit,recovery=True)
  if ep%5==0:write(dest/'training_history.json',dict(history=history,trace=trace,test_opened=False))
 write(dest/'result.json',dict(state='COMPLETE',dataset=ds,arm=arm,seed=seed,epochs=epochs,validation=curves,primary_fixed_epoch=epochs,best_validation_epoch=bestep,best_validation_metric=best,parameter_audit=audit,history=history,trace=trace,input_hashes={k:ah(v) for k,v in a.items()},seconds=time.perf_counter()-started,peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,test_opened=False,new_split=False));write(dest/'progress.json',dict(state='COMPLETE',epoch=epochs,test_opened=False))

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('command',choices=['smoke','train']);ap.add_argument('--dataset',choices=DS,required=True);ap.add_argument('--arm',choices=ARMS,default='LEARNED_CONTRAST');ap.add_argument('--seed',type=int,default=0);ap.add_argument('--epochs',type=int,choices=[20,50],default=20);ap.add_argument('--resume',action='store_true');args=ap.parse_args();sanity(args.dataset,args.seed,args.arm) if args.command=='smoke' else train(args.dataset,args.seed,args.arm,args.epochs,args.resume)
