"""Frozen 200-epoch role-background experiment; validation only."""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ.setdefault(k,'3')
os.environ.setdefault('NUMBA_NUM_THREADS','4');os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import argparse,gzip,importlib.util,json,random,sys,time,shutil
from pathlib import Path
import numpy as np
import torch
from torch import nn
from scipy.sparse import csr_matrix
import role_features as f
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sp=importlib.util.spec_from_file_location('role_parent',ROOT/'SOC_ATTRIBUTION100_20261020/runner.py');c=importlib.util.module_from_spec(sp);sys.modules[sp.name]=c;sp.loader.exec_module(c);l=c.l
ARMS=['NO_SOC','CAPACITY','ROLE','RAW_ROLE','ROLE_SHUFFLE'];DS=['cora','pubmed','citeseer'];write=l.write;ah=l.ah
EVAL=[5]+list(range(10,201,10));TAIL=[150,160,170,180,190,200]

def prepare(ds):
 dest=HERE/'cache'/ds;dest.mkdir(parents=True,exist_ok=True)
 if (dest/'READY.json').exists():return
 started=time.perf_counter();j=l.joint();a=j.f.inputs('FINAL',ds);g=l.buddy().graph(a);n=len(a['x']);x=a['x'].astype(np.float64);x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12);xx=csr_matrix(x);norms={str(s):{} for s in range(3)};audit={}
 for split in ['train','valid']:
  with np.load(j.lm.DATA/ds/(split+'_features.npz')) as z:keys=z['keys'].copy();freq=z['frequency'][:,:3].copy() if split=='train' else None
  raw=np.empty((len(keys),9),np.float32)
  for start in range(0,len(keys),32768):
   kk=keys[start:start+32768];pairs=np.c_[kk//n,kk%n];raw[start:start+len(kk)]=f.many(g.indptr,g.indices,xx.indptr,xx.indices,xx.data,x,pairs)
   write(dest/'progress.json',dict(split=split,done=start+len(kk),total=len(keys),seconds=time.perf_counter()-started))
  assert np.isfinite(raw).all();assert np.allclose(raw[:64,:4],f.brute(g,x,np.c_[keys[:64]//n,keys[:64]%n]),atol=2e-6)
  rev=np.c_[keys[:64]%n,keys[:64]//n];assert np.array_equal(raw[:64],f.many(g.indptr,g.indices,xx.indptr,xx.indices,xx.data,x,rev))
  np.savez_compressed(dest/(split+'.npz'),keys=keys,raw=raw)
  audit[split]=dict(n=len(keys),common_nonempty_fraction=float((raw[:,6]>0).mean()),role_std=raw[:,:6].std(0).tolist(),sham_changed_fraction=float((np.abs(raw[:,:2]-raw[:,4:6]).max(1)>1e-7).mean()),raw_sha256=ah(raw),keys_sha256=ah(keys),exactness_and_swap=True)
  if split=='train':
   for arm in f.ARMS:
    v=f.values(raw,arm).astype(np.float64)
    for seed in range(3):
     w=freq[:,seed].astype(np.float64);mu=(v*w[:,None]).sum(0)/w.sum();sd=np.sqrt(np.maximum((v*v*w[:,None]).sum(0)/w.sum()-mu*mu,0)).clip(min=1e-8);assert np.all(sd>1e-7);norms[str(seed)][arm]=dict(mean=mu.tolist(),std=sd.tolist(),fit='training occurrence frequency only')
 write(dest/'norms.json',norms);write(dest/'READY.json',dict(state='COMPLETE',dataset=ds,splits=audit,seconds=time.perf_counter()-started,test_opened=False))

class Role(c.CitationControl):
 def __init__(self,base,ds,seed,arm,stores):
  nn.Module.__init__(self);self.base=base;self.arm=arm;self.supplement=c.oldsoc().Supplement(seed,'SOC');self.values={};self.store=None
  norm=json.loads((HERE/'cache'/ds/'norms.json').read_text())[str(seed)][arm]
  for split,store in stores.items():
   with np.load(HERE/'cache'/ds/(split+'.npz')) as z:assert np.array_equal(z['keys'],store.keys.cpu().numpy());v=f.values(z['raw'],arm).astype(np.float64)
   self.values[id(store)]=torch.tensor(((v-norm['mean'])/norm['std']).astype(np.float32),device='cuda')

def make(ds,seed,arm):
 model,pred,opt,data,tr,scope,a,stores,ev,audit,batch,ref=c.make(ds,seed,arm if arm in ['NO_SOC','CAPACITY'] else 'NO_SOC')
 if arm in f.ARMS:
  pred=Role(pred,ds,seed,arm,stores).cuda();pred.set_store(stores['train']);rates=[g['lr'] for g in opt.param_groups];opt=torch.optim.Adam([dict(params=model.parameters(),lr=rates[0]),dict(params=pred.parameters(),lr=rates[1])]);audit.update(arm=arm,total_parameters=sum(p.numel() for obj in [model,pred] for p in obj.parameters()),supplement_parameters=33,initial_added_head_hash=c.statehash(pred.supplement))
  audit['full_added_parameters_over_NCNC']=1814
  assert audit['total_parameters']==ref['parameter_audit']['total_parameters'];assert c.statehash(pred.supplement)==c.statehash(c.oldsoc().Supplement(seed,'SOC'))
  edge=torch.as_tensor(a['train'][:32].T,device='cuda');last=pred.supplement.net[-1];old=last.weight.detach().clone()
  with torch.no_grad():
   assert torch.equal(pred.added_delta(edge),torch.zeros(32,device='cuda'));last.weight.fill_(.2);assert torch.allclose(pred.added_delta(edge),pred.added_delta(edge.flip(0)),atol=1e-6);last.weight.copy_(old)
 return model,pred,opt,data,tr,scope,a,stores,ev,audit,batch,ref

def schedule(ds,seed,a):
 b=l.buddy();s=b.schedule(ds,seed);n=len(a['x']);pool=b.pairs(np.unique(b.keys(s[:5],n)),n);rng=np.random.RandomState(20261018+seed*997+DS.index(ds)*1000003)
 for ep in range(200):yield np.array(s[ep]) if ep<20 else pool[rng.randint(len(pool),size=2*len(a['train']))]

def train(ds,seed,arm,smoke=False):
 torch.set_num_threads(3);dest=HERE/('smoke' if smoke else 'results')/ds/arm/('seed%d'%seed);dest.mkdir(parents=True,exist_ok=True);assert not (dest/'result.json').exists();model,pred,opt,data,tr,scope,a,stores,ev,audit,batch,ref=make(ds,seed,arm)
 history=[];trace=[];curves={};resume=0;best=-1.;bestep=None
 if arm in ['NO_SOC','CAPACITY']:
  src=ROOT/'SOC_ATTRIBUTION100_20261020/results'/ds/arm/('seed%d'%seed);old=json.loads((src/'result.json').read_text());checkpoint=src/'epoch100.pt.gz'
  with gzip.open(checkpoint,'rb') as z:state=torch.load(z,map_location='cuda',weights_only=False)
  assert state['epoch']==100;model.load_state_dict(state['model']);pred.load_state_dict(state['predictor']);opt.load_state_dict(state['optimizer']);history=old['history'];trace=old['trace'];curves=old['validation'];resume=100;best=old['best_validation_metric'];bestep=old['best_validation_epoch'];audit.update(resumed_from=str(checkpoint),resume_epoch=100,optimizer_and_rng_restored=True)
  if not smoke:
   for source in [src/'best_validation.pt.gz']+list(src.glob('validation_epoch*.npz')):shutil.copy2(source,dest/source.name)
  torch.set_rng_state(state['cpu_rng'].cpu());torch.cuda.set_rng_state(state['cuda_rng'].cpu());np.random.set_state(state['numpy_rng']);random.setstate(state['python_rng']);del state
 write(dest/'PARAMETER_AUDIT.json',audit);started=time.perf_counter();torch.cuda.reset_peak_memory_stats()
 for ep,neg in enumerate(schedule(ds,seed,a),1):
  if ep<=100:assert ah(neg)==ref['trace'][ep-1]['negative_hash']
  if ep<=resume:continue
  pred.set_store(stores['train']);scope['negative_sampling']=lambda *args,**kwargs:torch.as_tensor(neg.T.copy(),device='cuda',dtype=torch.long);before=time.perf_counter();loss=scope['train'](model,pred,data,{'train':{'edge':tr[:min(batch,len(tr))] if smoke else tr}},opt,batch,True,[],None);torch.cuda.synchronize();assert np.isfinite(loss)
  grad=float(torch.sqrt(sum((p.grad.detach().float()**2).sum() for obj in [model,pred] for p in obj.parameters() if p.grad is not None)))
  history.append(dict(epoch=ep,loss=float(loss),seconds=time.perf_counter()-before,last_batch_gradient_l2=grad,learning_rates=[g['lr'] for g in opt.param_groups]));trace.append(dict(epoch=ep,negative_hash=ah(neg),negative_count=len(neg),cpu_rng_hash=ah(torch.get_rng_state().numpy()),cuda_rng_hash=ah(torch.cuda.get_rng_state().cpu().numpy())))
  write(dest/'progress.json',dict(state='TRAINING',dataset=ds,arm=arm,seed=seed,epoch=ep,epochs=200,loss=float(loss),seconds=time.perf_counter()-started,test_opened=False));print('ROLE200_EPOCH',ds,arm,seed,ep,float(loss),flush=True)
  if smoke:write(dest/'SMOKE.json',dict(state='PASS',epoch=ep,loss=float(loss),gradient_l2=grad,parameters=audit['total_parameters'],resume_epoch=resume,peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,test_opened=False));return
  if ep in EVAL:
   curves[str(ep)]=l.evaluate(ds,arm,model,pred,data,a,stores,None,ev,dest,ep);c.probe(ds,arm,pred,a,stores,dest,ep);value=curves[str(ep)]['mrr']
   if value>best:best=value;bestep=ep;l.save_checkpoint(dest,'best_validation',model,pred,opt,ep,audit)
   write(dest/'validation_curve.json',dict(curve=curves,best_epoch=bestep,primary_fixed_epoch=200,test_opened=False))
  if ep in [100,150,200]:l.save_checkpoint(dest,'epoch%d'%ep,model,pred,opt,ep,audit,recovery=ep!=150)
  if ep%10==0:write(dest/'training_history.json',dict(history=history,trace=trace,test_opened=False))
 write(dest/'result.json',dict(state='COMPLETE',dataset=ds,arm=arm,seed=seed,epochs=200,validation=curves,primary_fixed_epoch=200,best_validation_epoch=bestep,best_validation_metric=best,parameter_audit=audit,history=history,trace=trace,tail_epochs=TAIL,seconds=time.perf_counter()-started,peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,input_hashes={k:ah(v) for k,v in a.items()},test_opened=False,new_split=False));write(dest/'progress.json',dict(state='COMPLETE',epoch=200,test_opened=False))

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('command',choices=['prepare','train','smoke']);ap.add_argument('--dataset',choices=DS,required=True);ap.add_argument('--arm',choices=ARMS,default='ROLE');ap.add_argument('--seed',type=int,default=0);args=ap.parse_args();prepare(args.dataset) if args.command=='prepare' else train(args.dataset,args.seed,args.arm,args.command=='smoke')
