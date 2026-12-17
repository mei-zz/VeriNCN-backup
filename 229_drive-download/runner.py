import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ.setdefault(k,'3')
os.environ.setdefault('NUMBA_NUM_THREADS','4');os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import argparse,gzip,importlib.util,json,random,shutil,sys,time
from pathlib import Path
import numpy as np
import torch
from torch import nn
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
def module(name,path):
 if name in sys.modules:return sys.modules[name]
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
c=module('witness_attribution_parent',ROOT/'SOC_ATTRIBUTION100_20261020/runner.py');l=c.l
f=module('witness_exact_features',HERE/'features.py');ARMS=f.ARMS;DS=['cora','citeseer'];write=l.write;ah=l.ah

def prepare(ds):
 out=HERE/'cache'/ds;out.mkdir(parents=True,exist_ok=True)
 if (out/'READY.json').exists():return
 j=l.joint();a=j.f.inputs('FINAL',ds);g=l.buddy().graph(a);x=a['x'].astype(np.float64);x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12);n=len(x)
 tr=np.unique(np.sort(a['train'],axis=1),axis=0);sim=(x[tr[:,0]]*x[tr[:,1]]).sum(1);tau=float(np.clip(sim.std(),.02,.2));perm=np.random.RandomState(20261023).permutation(x.shape[1]);engine=f.Evidence(x,g,tau,perm)
 meta={};raws={};start=time.perf_counter()
 for split in ['train','valid']:
  with np.load(j.lm.DATA/ds/(split+'_features.npz')) as z:keys=z['keys'].copy();freq=z['frequency'][:,:3].copy() if split=='train' else None
  raw=np.empty((len(keys),22),np.float32)
  for off in range(0,len(keys),512):
   kk=keys[off:off+512];raw[off:off+len(kk)]=engine.compute(np.c_[kk//n,kk%n]).astype(np.float32)
   if off%32768==0:write(out/'progress.json',dict(state='EXACT_WITNESS_CACHE',split=split,done=off+len(kk),total=len(keys),seconds=time.perf_counter()-start,test_opened=False))
  raws[split]=(keys,raw);np.savez_compressed(out/(split+'.npz'),keys=keys,raw=raw)
  if split=='train':frequency=freq
  new=f.feature(raw,'WITNESS');lin=f.feature(raw,'LINEAR_PAIR');sh=f.feature(raw,'SHUFFLED_AXES')
  with np.load(ROOT/'SOC_EXTERNAL_LONG100_20261020/cache'/ds/(split+'.npz')) as z:assert np.array_equal(z['keys'],keys);soc=z['soc'].copy()
  pair=np.c_[keys//n,keys%n];cos=np.empty(len(pair))
  for startrow in range(0,len(pair),4096):
   pp=pair[startrow:startrow+4096];cos[startrow:startrow+len(pp)]=(x[pp[:,0]]*x[pp[:,1]]).sum(1)
  def corr(u,v):return float(np.corrcoef(u,v)[0,1]) if np.std(u)>1e-12 and np.std(v)>1e-12 else None
  idx=np.linspace(0,len(keys)-1,min(len(keys),100000)).astype(np.int64);X=np.c_[np.ones(len(idx)),cos[idx],lin[idx],soc[idx],np.log1p(raw[idx,20:22])];Y=new[idx].astype(np.float64);beta=np.linalg.lstsq(X,Y,rcond=None)[0];res=Y-X@beta
  meta[split]=dict(candidates=len(keys),nonempty_both=float((raw[:,20:22].min(1)>0).mean()),degree_ge2_both=float((raw[:,20:22].min(1)>=2).mean()),new_std=new.std(0).tolist(),nonlinear_minus_linear_std=(new-lin).std(0).tolist(),shuffle_change_rate=float((np.abs(new-sh)>1e-7).any(1).mean()),corr_linear_mean=corr(new[:,0],lin[:,0]),corr_soc_mean=corr(new[:,0],soc[:,0]),corr_cosine=corr(new[:,0],cos),descriptive_feature_regression_residual_fraction=(res.std(0)/np.maximum(Y.std(0),1e-12)).tolist())
 assert max(meta['train']['new_std'])>1e-8 and max(meta['train']['nonlinear_minus_linear_std'])>1e-8,'DEGENERATE_WITNESS_FEATURE_NO_TRAINING'
 norms={str(s):{} for s in range(3)};raw=raws['train'][1]
 for arm in ARMS:
  v=f.feature(raw,arm).astype(np.float64)
  for seed in range(3):
   w=frequency[:,seed].astype(np.float64);mu=(v*w[:,None]).sum(0)/w.sum();ex2=(v*v*w[:,None]).sum(0)/w.sum()
   if arm=='FOUR_LME':
    for pair in [[0,1],[2,3]]:mu[pair]=mu[pair].mean();ex2[pair]=ex2[pair].mean()
   sd=np.sqrt(np.maximum(ex2-mu*mu,0)).clip(min=1e-8);norms[str(seed)][arm]=dict(mean=mu.tolist(),std=sd.tolist(),fit='training occurrence frequencies only')
 write(out/'norms.json',norms);write(out/'READY.json',dict(state='COMPLETE',tau=tau,tau_rule='clip(std(unit-attribute cosine on unique training-visible edges),.02,.2); no sweep',training_edge_cosine_std=float(sim.std()),coordinate_permutation_seed=20261023,diagnostics=meta,seconds=time.perf_counter()-start,test_opened=False))

class Predictor(nn.Module):
 def __init__(self,base,ds,seed,arm,stores):
  super().__init__();self.base=base;self.arm=arm;self.store=None;self.values={};self.supplement=c.oldsoc().Supplement(seed,'FOUR_MOMENT_MLP' if arm=='FOUR_LME' else 'SOC')
  norm=json.loads((HERE/'cache'/ds/'norms.json').read_text())[str(seed)][arm]
  for split,store in stores.items():
   with np.load(HERE/'cache'/ds/(split+'.npz')) as z:assert np.array_equal(z['keys'],store.keys.cpu().numpy());v=f.feature(z['raw'],arm)
   self.values[id(store)]=torch.tensor(((v.astype(np.float64)-norm['mean'])/norm['std']).astype(np.float32),device='cuda')
 def set_store(self,store):self.store=store;self.base.set_store(store)
 def setalpha(self,v):return self.base.setalpha(v)
 def branch_inputs(self,e):return self.values[id(self.store)][self.store.lookup(e.T)]
 def added_delta(self,e):return self.supplement(self.branch_inputs(e)).flatten()
 def forward(self,x,adj,e,*args,**kw):
  z=self.base(x,adj,e,*args,**kw);return z+self.added_delta(e).reshape(z.shape)
 def multidomainforward(self,x,adj,e,*args,**kw):
  z=self.base.multidomainforward(x,adj,e,*args,**kw);return z+self.added_delta(e).reshape((-1,)+(1,)*(z.ndim-1))

def train(ds,seed,arm,epochs,resume=False,smoke=False):
 torch.set_num_threads(3);phase='smoke' if smoke else 'screen' if epochs==20 else 'confirm';dest=HERE/phase/ds/arm/('seed%d'%seed);dest.mkdir(parents=True,exist_ok=True);assert not (dest/'result.json').exists()
 model,base,oldopt,data,tr,scope,a,stores,ev,audit,batch,reference=c.make(ds,seed,'NO_SOC');pred=Predictor(base,ds,seed,arm,stores).cuda();pred.set_store(stores['train'])
 opt=torch.optim.Adam([dict(params=model.parameters(),lr=oldopt.param_groups[0]['lr']),dict(params=pred.parameters(),lr=oldopt.param_groups[1]['lr'])]);total=sum(p.numel() for m in [model,pred] for p in m.parameters());assert total==reference['parameter_audit']['total_parameters']
 edge=torch.tensor(np.asarray(a['train'][:32]),device='cuda').T
 with torch.no_grad():assert torch.equal(pred.added_delta(edge),torch.zeros(32,device='cuda'))
 last=pred.supplement.net[-1];z=last.weight.detach().clone()
 with torch.no_grad():last.weight.fill_(.2);assert torch.allclose(pred.added_delta(edge),pred.added_delta(edge.flip(0)),atol=1e-6);last.weight.copy_(z)
 audit=dict(audit,arm=arm,total_parameters=total,supplement_parameters=33,tau=json.loads((HERE/'cache'/ds/'READY.json').read_text())['tau'],initial_new_head_hash=c.statehash(pred.supplement),screening_datasets_chosen_exploratorily=True)
 write(dest/'PARAMETER_AUDIT.json',audit);history=[];trace=[];curves={};best=-float('inf');best_epoch=None;begin=0;start=time.perf_counter();torch.cuda.reset_peak_memory_stats()
 if resume:
  src=HERE/'screen'/ds/arm/('seed%d'%seed);r=json.loads((src/'result.json').read_text());assert r['epochs']==20
  with gzip.open(src/'epoch20.pt.gz','rb') as fck:ck=torch.load(fck,map_location='cuda',weights_only=False)
  model.load_state_dict(ck['model']);pred.load_state_dict(ck['predictor']);opt.load_state_dict(ck['optimizer']);torch.set_rng_state(ck['cpu_rng'].cpu());torch.cuda.set_rng_state(ck['cuda_rng'].cpu());np.random.set_state(ck['numpy_rng']);random.setstate(ck['python_rng'])
  begin=20;history=r['history'];trace=r['trace'];curves=r['validation'];best=r['best_validation_metric'];best_epoch=r['best_validation_epoch']
  for p in src.glob('validation_epoch*.npz'):shutil.copy2(p,dest/p.name)
  for p in src.glob('diagnostics_epoch*.json'):shutil.copy2(p,dest/p.name)
  shutil.copy2(src/'best_validation.pt.gz',dest/'best_validation.pt.gz')
 for ep,neg in enumerate(l.schedule(ds,seed,a),1):
  if ep<=begin:continue
  if ep>epochs:break
  assert ah(neg)==reference['trace'][ep-1]['negative_hash'];pred.set_store(stores['train']);scope['negative_sampling']=lambda *args,**kw:torch.tensor(neg.T.copy(),device='cuda',dtype=torch.long)
  t=time.perf_counter();loss=scope['train'](model,pred,data,{'train':{'edge':tr[:batch] if smoke else tr}},opt,batch,True,[],None);torch.cuda.synchronize();assert np.isfinite(loss)
  history.append(dict(epoch=ep,loss=float(loss),seconds=time.perf_counter()-t,optimizer_steps=int(np.ceil((min(batch,len(tr)) if smoke else len(tr))/batch)),learning_rates=[g['lr'] for g in opt.param_groups]));trace.append(dict(epoch=ep,negative_hash=ah(neg),negative_count=len(neg),cpu_rng_hash=ah(torch.get_rng_state().numpy()),cuda_rng_hash=ah(torch.cuda.get_rng_state().cpu().numpy())))
  write(dest/'progress.json',dict(state='TRAINING',dataset=ds,arm=arm,seed=seed,epoch=ep,epochs=epochs,phase=phase,loss=float(loss),seconds=time.perf_counter()-start,test_opened=False));print('WITNESS_EPOCH',phase,ds,arm,seed,ep,float(loss),flush=True)
  if smoke:write(dest/'SMOKE.json',dict(state='PASS',loss=float(loss),parameters=total,peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,actual_gradient=True,test_opened=False));return
  if ep in l.EVAL:
   curves[str(ep)]=l.evaluate(ds,arm,model,pred,data,a,stores,None,ev,dest,ep);c.probe(ds,arm,pred,a,stores,dest,ep);v=curves[str(ep)]['mrr']
   if v>best:best=v;best_epoch=ep;l.save_checkpoint(dest,'best_validation',model,pred,opt,ep,audit)
  if ep in l.CKPT:l.save_checkpoint(dest,'epoch%d'%ep,model,pred,opt,ep,audit,recovery=True)
 write(dest/'result.json',dict(state='COMPLETE',dataset=ds,arm=arm,seed=seed,epochs=epochs,phase=phase,resumed_same_optimizer_rng=resume,validation=curves,history=history,trace=trace,parameter_audit=audit,best_validation_epoch=best_epoch,best_validation_metric=best,seconds=time.perf_counter()-start,peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,input_hashes={k:ah(v) for k,v in a.items()},test_opened=False,new_split=False));write(dest/'progress.json',dict(state='COMPLETE',epoch=epochs,test_opened=False))

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('command',choices=['prepare','train','smoke']);ap.add_argument('--dataset',choices=DS,required=True);ap.add_argument('--arm',choices=ARMS,default='WITNESS');ap.add_argument('--seed',type=int,choices=range(3),default=0);ap.add_argument('--epochs',type=int,choices=[20,100],default=20);ap.add_argument('--resume',action='store_true');a=ap.parse_args()
 prepare(a.dataset) if a.command=='prepare' else train(a.dataset,a.seed,a.arm,a.epochs,a.resume,a.command=='smoke')
