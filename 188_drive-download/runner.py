"""Stage 53: same pretrained M0, residual-only versus joint continuation; no test."""
import os
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ.setdefault(key,'3')
os.environ.setdefault('NUMBA_NUM_THREADS','4')
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import argparse,gzip,importlib.util,json,sys,time,types,hashlib
from pathlib import Path
import numpy as np
import torch
from torch import nn
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sp=importlib.util.spec_from_file_location('frozen53_events',ROOT/'L3_RESP_SET_CORA_PUBMED100_20261022/runner.py');r=importlib.util.module_from_spec(sp);sys.modules[sp.name]=r;sp.loader.exec_module(r)
p=r.p;l=p.l;c=p.c;write=l.write;ARMS=('FROZEN_RAW','FROZEN_RESP','JOINT_RESP')

class Wrapper(r.Wrapper):
 def train(self,mode=True):
  super().train(mode)
  if getattr(self,'frozen_host',False):self.base.eval()
  return self
 def _host(self,method,x,adj,edge,*args,**kw):
  if self.frozen_host:
   with torch.no_grad():return getattr(self.base,method)(x,adj,edge,*args,**kw)
  return getattr(self.base,method)(x,adj,edge,*args,**kw)
 def forward(self,x,adj,edge,*args,**kw):
  y=self._host('forward',x,adj,edge,*args,**kw);d=self.added_delta(edge)
  assert y.numel()==edge.shape[1] and d.numel()==y.numel()
  return y+d.reshape(y.shape)
 def multidomainforward(self,x,adj,edge,*args,**kw):
  y=self._host('multidomainforward',x,adj,edge,*args,**kw);d=self.added_delta(edge)
  assert y.shape[0]==edge.shape[1]
  return y+d.reshape((-1,)+(1,)*(y.ndim-1))

def make(ds,seed,arm):
 p.DS=ds;p.HERE=ROOT/'L3_RESP_SET_CORA_PUBMED100_20261022'/ds;p.Cache=r.Cache;p.Wrapper=Wrapper
 mapped='RAW_SET' if arm=='FROZEN_RAW' else 'RESP_SET'
 model,pred,oldopt,data,tr,scope,a,stores,ev,audit,batch,ref=p.make(seed,mapped)
 ckpath=p.HERE/'results/M0'/('seed%d'%seed)/'epoch100.pt.gz'
 with gzip.open(ckpath,'rb') as f:ck=torch.load(f,map_location='cuda',weights_only=False)
 assert ck['epoch']==100
 model.load_state_dict(ck['model'],strict=True)
 state=ck['predictor'];assert all(k.startswith('base.') for k in state)
 pred.base.load_state_dict({k[5:]:v for k,v in state.items()},strict=True)
 pred.frozen_host=arm.startswith('FROZEN_')
 if pred.frozen_host:
  model.requires_grad_(False);pred.base.requires_grad_(False)
  # Official train() calls model.train(); keep all host BN/dropout states fixed.
  original_train=model.train
  def keep_eval(self,mode=True):return original_train(False)
  model.train=types.MethodType(keep_eval,model);model.eval();pred.base.eval()
 rates=[x['lr'] for x in oldopt.param_groups]
 params=([dict(params=pred.supplement.parameters(),lr=rates[1])] if pred.frozen_host else
         [dict(params=model.parameters(),lr=rates[0]),dict(params=pred.parameters(),lr=rates[1])])
 opt=torch.optim.Adam(params);del oldopt,ck
 audit.update(arm=arm,initial_actual_host_hash=c.statehash(model,pred.base),initial_new_head_hash=c.statehash(pred.supplement),checkpoint=str(ckpath),checkpoint_sha256=hashlib.sha256(ckpath.read_bytes()).hexdigest(),pretrained_epochs=100,additional_epochs=100,cumulative_epochs=200,trainable_parameters=sum(z.numel() for obj in (model,pred) for z in obj.parameters() if z.requires_grad),host_mode='eval; no gradients; BN and dropout fixed' if pred.frozen_host else 'train; BN/dropout active',optimizer_state='fresh Adam for stage2 in every arm',stage2_schedule='replay original fixed100 negative schedule; not fresh epochs101-200 sampling',mask='official minibatch-positive maskinput=True for host; per-target mask for event cache')
 return model,pred,opt,data,tr,scope,a,stores,ev,audit,batch,ref

def train(ds,seed,arm,smoke=False):
 torch.set_num_threads(3);dest=HERE/ds/('smoke' if smoke else 'results')/arm/('seed%d'%seed);dest.mkdir(parents=True,exist_ok=True)
 assert not (dest/'result.json').exists()
 model,pred,opt,data,tr,scope,a,stores,ev,audit,batch,ref=make(ds,seed,arm);write(dest/'PARAMETER_AUDIT.json',audit)
 initial=c.statehash(model,pred.base);start=time.perf_counter();history=[];trace=[];curves={};torch.cuda.reset_peak_memory_stats()
 # Replay existing M0 validation, and verify exactly-zero residual before training.
 pred.set_store(stores['train']);edge=torch.tensor(a['train'][:32].T,device='cuda')
 with torch.no_grad():assert torch.equal(pred.added_delta(edge),torch.zeros(32,device='cuda'))
 if smoke:
  metric=l.evaluate(ds,arm,model,pred,data,a,stores,None,ev,dest,0)
  with np.load(Path(audit['checkpoint']).parent/'validation_epoch100.npz') as z:oldp=z['positive'];oldn=z['negative']
  with np.load(dest/'validation_epoch0.npz') as z:err=max(float(abs(z['positive']-oldp).max()),float(abs(z['negative']-oldn).max()))
  assert err<1e-4,('M0_REPLAY_FAILED',err)
  write(dest/'M0_REPLAY.json',dict(max_error=err,validation=metric,test_opened=False))
 original_iterator=scope['PermIterator'];iteration={}
 def paired_iterator(*args,**kw):
  it=original_iterator(*args,**kw);iteration['permutation_hash']=l.ah(it.idx.cpu().numpy());return it
 scope['PermIterator']=paired_iterator
 for ep,neg in enumerate(l.schedule(ds,seed,a),1):
  assert l.ah(neg)==ref['trace'][ep-1]['negative_hash']
  # Same epoch-start seed makes minibatch ordering paired despite host dropout differences.
  torch.manual_seed(20261053+seed*1000+ep);torch.cuda.manual_seed_all(20261053+seed*1000+ep)
  pred.set_store(stores['train']);scope['negative_sampling']=lambda *args,**kw:torch.tensor(neg.T.copy(),device='cuda')
  before=time.perf_counter();loss=scope['train'](model,pred,data,{'train':{'edge':tr[:min(batch,len(tr))] if smoke else tr}},opt,batch,True,[],None);torch.cuda.synchronize();assert np.isfinite(loss)
  grad=float(pred.supplement.input.weight.grad.norm());headgrad=float(torch.sqrt(sum((v.grad**2).sum() for v in pred.supplement.parameters() if v.grad is not None)))
  if pred.frozen_host:assert initial==c.statehash(model,pred.base),'FROZEN_HOST_STATE_CHANGED'
  history.append(dict(epoch=ep,loss=float(loss),seconds=time.perf_counter()-before,input_gradient=grad,head_gradient=headgrad));trace.append(dict(epoch=ep,negative_hash=l.ah(neg),permutation_hash=iteration['permutation_hash']))
  write(dest/'progress.json',dict(state='TRAINING',dataset=ds,arm=arm,seed=seed,epoch=ep,epochs=100,cumulative_epoch=100+ep,loss=float(loss),test_opened=False));print('FROZEN53',ds,arm,seed,ep,float(loss),flush=True)
  if smoke:
   if ep==2:
    assert grad>0 and headgrad>0
    metric=l.evaluate(ds,arm,model,pred,data,a,stores,None,ev,dest,2)
    write(dest/'SMOKE.json',dict(state='PASS',history=history,validation=metric,host_state_unchanged=initial==c.statehash(model,pred.base),seconds=time.perf_counter()-start,peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,test_opened=False));return
   continue
  if ep in l.EVAL:
   curves[str(ep)]=l.evaluate(ds,arm,model,pred,data,a,stores,None,ev,dest,ep);write(dest/'validation_curve.json',dict(curve=curves,primary_fixed_epoch=100,test_opened=False))
  if ep%5==0:write(dest/'training_history.json',dict(history=history,trace=trace,test_opened=False))
 l.save_checkpoint(dest,'epoch100',model,pred,opt,100,audit,recovery=True)
 write(dest/'result.json',dict(state='COMPLETE',dataset=ds,arm=arm,seed=seed,epochs=100,cumulative_epochs=200,validation=curves,primary_fixed_epoch=100,parameter_audit=audit,history=history,trace=trace,seconds=time.perf_counter()-start,peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,test_opened=False,new_split=False))
 write(dest/'progress.json',dict(state='COMPLETE',epoch=100,test_opened=False))

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('command',choices=['smoke','train']);ap.add_argument('--dataset',choices=['cora','pubmed'],required=True);ap.add_argument('--arm',choices=ARMS,required=True);ap.add_argument('--seed',type=int,choices=range(3),default=0);z=ap.parse_args();train(z.dataset,z.seed,z.arm,z.command=='smoke')
