"""Fixed100-epoch external comparison; validation only, old code read-only."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ.setdefault(k,'3')
os.environ.setdefault('NUMBA_NUM_THREADS','4')
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import argparse,gzip,hashlib,importlib.util,json,random,sys,time
from pathlib import Path
import numpy as np
import torch
from torch import nn
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
DATASETS=('cora','pubmed','citeseer','collab');EVAL=(5,10,20,30,40,50,60,70,80,90,100)
CKPT=(20,50,100)

def write(p,d):
 p=Path(p);p.parent.mkdir(exist_ok=True,parents=True);tmp=p.with_name(p.name+'.tmp-'+str(os.getpid()));tmp.write_text(json.dumps(d,indent=2,allow_nan=False));os.replace(tmp,p)
def ah(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def load(name,rel):
 if name in sys.modules:return sys.modules[name]
 p=ROOT/rel;sys.path.insert(0,str(p.parent));s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
def collab():return load('long_collab_parent','PAPER_OGBL_COLLAB_20261019/runner.py')
def joint():return load('long_joint_parent','L2_JOINT_OPTIMIZATION_20261019/runner.py')
def buddy():return load('long_buddy_parent','PAPER_BUDDY_BASELINE_20261018/runner.py')
def moment_module():return load('long_moments',HERE.name+'/moments.py')

def schedule(ds,seed,a):
 """Match all methods and match existing BUDDY100 citation recipe exactly."""
 if ds=='collab':
  p=np.load(ROOT/'PAPER_OGBL_COLLAB_20261019/cache'/('negative_seed%d.npy'%seed))
  for ep in range(100):yield np.array(p)
 else:
  b=buddy();s=b.schedule(ds,seed);n=len(a['x']);pool=b.pairs(np.unique(b.keys(s[:5],n)),n)
  rng=np.random.RandomState(20261018+seed*997+DATASETS.index(ds)*1000003)
  for ep in range(100):yield np.array(s[ep]) if ep<20 else pool[rng.randint(len(pool),size=2*len(a['train']))]

def prepare(ds):
 if ds=='collab':
  paths=[ROOT/'L3_SECOND_ORDER_CONTRAST_COLLAB_20261019/cache/moments.npy',ROOT/'PAPER_OGBL_COLLAB_20261019/cache/BUDDY_READY.json']
  assert all(p.is_file() for p in paths)
  write(HERE/'cache/collab/READY.json',dict(state='COMPLETE',reused_exact_soc=True,reused_buddy=True,test_opened=False));return
 ready=HERE/'cache'/ds/'READY.json'
 if ready.is_file():return
 j=joint();a=j.f.inputs('FINAL',ds);b=buddy();g=b.graph(a);n=len(a['x'])
 x=a['x'].astype(np.float64);x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12)
 pm=moment_module().ProjectedMoments(x,g.indptr,g.indices,np.random.RandomState(20261023).permutation(x.shape[1]))
 started=time.perf_counter();splitmeta={};arrays={}
 for split in ['train','valid']:
  with np.load(j.lm.DATA/ds/(split+'_features.npz')) as z:keys=z['keys'].copy();freq=z['frequency'][:,:3].copy() if split=='train' else None
  raw=np.empty((len(keys),10),np.float32)
  for start in range(0,len(keys),512):
   k=keys[start:start+512];p=np.c_[k//n,k%n];raw[start:start+len(k)]=pm.compute(p).astype(np.float32)
   if start%16384==0:write(HERE/'cache'/ds/'progress.json',dict(state='EXACT_SOC_PREPARATION',dataset=ds,split=split,done=start+len(k),total=len(keys),seconds=time.perf_counter()-started,test_opened=False))
  values=moment_module().derived(raw);assert np.isfinite(values).all();arrays[split]=(keys,values)
  writepath=HERE/'cache'/ds/(split+'.npz');writepath.parent.mkdir(parents=True,exist_ok=True)
  np.savez_compressed(writepath,keys=keys,moments=raw,soc=values)
  splitmeta[split]=dict(candidates=len(keys),nonzero_soc_fraction=float((abs(values[:,0])>1e-10).mean()),std=values.std(0).tolist(),sha256=hashlib.sha256(writepath.read_bytes()).hexdigest())
  if split=='train':frequency=freq
 norms={}
 for seed in range(3):
  v=arrays['train'][1].astype(np.float64);w=frequency[:,seed].astype(np.float64);assert w.sum()>0
  mu=(v*w[:,None]).sum(0)/w.sum();sd=np.sqrt(((v-mu)**2*w[:,None]).sum(0)/w.sum()).clip(min=1e-8)
  norms[str(seed)]=dict(mean=mu.tolist(),std=sd.tolist(),fit='original training occurrence frequencies; no validation labels')
 write(HERE/'cache'/ds/'norms.json',norms)
 assert splitmeta['train']['nonzero_soc_fraction']>0
 write(ready,dict(state='COMPLETE',dataset=ds,splits=splitmeta,seconds=time.perf_counter()-started,feature_dimension=x.shape[1],exact_projection=True,no_random_projection=True,test_opened=False))

class Supplement(nn.Module):
 def __init__(self,seed):
  super().__init__()
  with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
   torch.manual_seed(20261023+seed);self.net=nn.Sequential(nn.Linear(2,8),nn.ReLU(),nn.Linear(8,1)).cuda()
  nn.init.zeros_(self.net[-1].weight);nn.init.zeros_(self.net[-1].bias)
  assert sum(p.numel() for p in self.parameters())==33
 def forward(self,z):return self.net(z)

class CitationSOC(nn.Module):
 def __init__(self,base,ds,seed,stores):
  super().__init__();self.base=base;self.supplement=Supplement(seed);self.values={};self.store=None
  norm=json.loads((HERE/'cache'/ds/'norms.json').read_text())[str(seed)]
  for split,store in stores.items():
   with np.load(HERE/'cache'/ds/(split+'.npz')) as z:
    assert np.array_equal(z['keys'],store.keys.cpu().numpy())
    v=((z['soc'].astype(np.float64)-norm['mean'])/norm['std']).astype(np.float32)
   self.values[id(store)]=torch.tensor(v,device='cuda')
 def set_store(self,store):self.store=store;self.base.set_store(store)
 def setalpha(self,a):return self.base.setalpha(a)
 def added_delta(self,edge):return self.supplement(self.values[id(self.store)][self.store.lookup(edge.T)]).flatten()
 def forward(self,x,adj,edge,*args,**kw):
  z=self.base(x,adj,edge,*args,**kw);return z+self.added_delta(edge).reshape(z.shape)
 def multidomainforward(self,x,adj,edge,*args,**kw):
  z=self.base.multidomainforward(x,adj,edge,*args,**kw);return z+self.added_delta(edge).reshape((-1,)+(1,)*(z.ndim-1))

def save_checkpoint(dest,name,model,pred,opt,ep,metadata,recovery=False):
 d=dict(epoch=ep,model=model.state_dict(),metadata=metadata)
 if pred is not None:d['predictor']=pred.state_dict()
 if recovery:d.update(optimizer=opt.state_dict(),cpu_rng=torch.get_rng_state(),cuda_rng=torch.cuda.get_rng_state(),numpy_rng=np.random.get_state(),python_rng=random.getstate())
 path=dest/(name+'.pt.gz');tmp=dest/(name+'.tmp')
 with gzip.open(tmp,'wb',compresslevel=1) as f:torch.save(d,f)
 os.replace(tmp,path)

def citation_metrics(ps,ns):return buddy().metrics(ps,ns)

def evaluate(ds,arm,model,pred,data,a,stores,store,ev,dest,ep):
 # Evaluation is observational: preserve training RNG, parameters (including BN), and mode.
 rng=(random.getstate(),np.random.get_state(),torch.get_rng_state(),torch.cuda.get_rng_state())
 state=[{k:t.detach().clone() for k,t in obj.state_dict().items()} for obj in [model]+([pred] if pred is not None else [])]
 try:
  model.eval()
  if pred is not None:pred.eval()
  if arm=='BUDDY':
   score=[]
   with torch.no_grad():
    for name in ['valid_pos','valid_neg']:
     p=np.asarray(a[name]).reshape(-1,2);out=[]
     for start in range(0,len(p),1024):out.append(store.forward(model,torch.tensor(p[start:start+1024],device='cuda')).cpu().numpy())
     score.append(np.concatenate(out))
   ps,ns=score
   if ds!='collab':ns=ns.reshape(a['valid_neg'].shape[:2])
   metric=collab().metrics(ps,ns) if ds=='collab' else citation_metrics(ps,ns)
  elif ds=='collab':
   metric,_=collab().eval_ncnc(model,pred,data,a,dest,ep)
   with np.load(dest/('validation_epoch%d.npz'%ep)) as z:ps=z['positive'].copy();ns=z['negative'].copy()
  else:
   if stores:pred.set_store(stores['valid'])
   metric,ps,ns=ev.evaluate(model,pred,data,a);metric=joint().f.metric_extras(metric,ps,ns)
  if not (dest/('validation_epoch%d.npz'%ep)).exists():np.savez_compressed(dest/('validation_epoch%d.npz'%ep),positive=ps,negative=ns)
  extras={};g=store.d.detach().cpu().numpy() if arm=='BUDDY' else np.diff(buddy().graph(a).indptr) if ds!='collab' else np.diff(collab().graph(a).indptr)
  low=g[np.asarray(a['valid_pos'])].min(1)<4
  if ds=='collab':
   order=np.sort(ns);rank=1+.5*((len(ns)-np.searchsorted(order,ps,'left'))+(len(ns)-np.searchsorted(order,ps,'right')))
   for label,mask in [('degree_lt4',low),('degree_ge4',~low)]:
    if mask.any():extras[label]=dict(n=int(mask.sum()),global_pool_mrr=float((1/rank[mask]).mean()),hits50=float((ps[mask]>np.partition(ns,-50)[-50]).mean()),hits10=float((ps[mask]>np.partition(ns,-10)[-10]).mean()))
  else:
   for label,mask in [('degree_lt4',low),('degree_ge4',~low)]:
    if mask.any():extras[label]=dict(n=int(mask.sum()),**citation_metrics(ps[mask],ns[mask]))
  if arm=='SOC':
   pp=torch.tensor(np.asarray(a['valid_pos'][:1024]),device='cuda').T
   with torch.no_grad():delta=pred.delta(pp) if ds=='collab' else pred.added_delta(pp)
   extras['soc_probe']=dict(n=len(pp.T),delta_mean=float(delta.mean()),delta_std=float(delta.std()),head_parameter_norm=float(torch.sqrt(sum((p*p).sum() for p in pred.supplement.parameters()))))
   np.savez_compressed(dest/('soc_probe_epoch%d.npz'%ep),pairs=pp.T.cpu().numpy(),soc_delta=delta.cpu().numpy())
  write(dest/('diagnostics_epoch%d.json'%ep),extras)
  return metric
 finally:
  for obj,s in zip([model]+([pred] if pred is not None else []),state):obj.load_state_dict(s);obj.train()
  random.setstate(rng[0]);np.random.set_state(rng[1]);torch.set_rng_state(rng[2]);torch.cuda.set_rng_state(rng[3])

def train(ds,arm,seed,smoke=False):
 torch.set_num_threads(3);dest=HERE/('smoke' if smoke else 'results')/ds/arm/('seed%d'%seed);dest.mkdir(exist_ok=True,parents=True)
 assert not (dest/'result.json').exists(),'COMPLETE_RESULT_EXISTS'
 stores={};pred=data=ev=store=None;audit={};seedfn=lambda:None
 if arm=='BUDDY':
  random.seed(seed);np.random.seed(seed);torch.manual_seed(seed);torch.cuda.manual_seed_all(seed)
  torch.backends.cudnn.deterministic=True;torch.backends.cudnn.benchmark=False
  if ds=='collab':
   r=collab();cls,_,_,c=r.buddy_base()
   # Author README collab recipe, frozen before seeing any new metrics.
   c.lr=.02;c.feature_dropout=.05;c.label_dropout=.1;c.add_normed_features=True
   a=r.inputs();store=r.BuddyStore(a)
  else:
   b=buddy();c=b.config(ds);a=b.arrays(ds);cls=b.BUDDY;store=b.Store(ds)
  model=cls(c,a['x'].shape[1]).cuda();opt=torch.optim.Adam(model.parameters(),lr=c.lr,weight_decay=0.)
  batch=c.batch_size;audit=dict(config=vars(c),initial_model_hash=ah(np.concatenate([p.detach().cpu().numpy().ravel() for p in model.parameters()])))
 else:
  if ds=='collab':
   r=collab();a=r.inputs();model,pred,opt,data,tr,scope,initial=r.make_ncnc(a,seed,'Proposed' if arm=='SOC' else 'NCNC')
   if arm=='SOC':
    old=load('long_soc_parent','L3_SECOND_ORDER_CONTRAST_COLLAB_20261019/runner.py');pred=old.Wrapper(pred,seed,'SOC').cuda()
   opt=torch.optim.Adam([dict(params=model.parameters(),lr=.0082),dict(params=pred.parameters(),lr=.0037)]);batch=8192;audit=dict(initial_host_hash=initial)
  else:
   j=joint()
   ev,model,pred,opt,data,tr,scope,a,stores,audit=j.make(ds,seed,'CONTRAST_JOINT') if arm=='SOC' else j.b.make(ds,seed,'B0')
   if arm=='SOC':pred=CitationSOC(pred,ds,seed,stores).cuda()
   opt=torch.optim.Adam([dict(params=model.parameters(),lr=ev.p.b.NCFG[ds]['gnnlr']),dict(params=pred.parameters(),lr=ev.p.b.NCFG[ds]['prelr'])]);batch=ev.p.b.NCFG[ds]['batch']
 params=sum(p.numel() for obj in [model]+([pred] if pred is not None else []) for p in obj.parameters())
 audit.update(total_parameters=params,soc_added_parameters=33 if arm=='SOC' else 0,model_definition='retained full host plus frozen SOC33 supplement' if arm=='SOC' else 'external author implementation adapted to common protocol')
 if arm=='SOC':
  if stores:pred.set_store(stores['train'])
  ee=torch.tensor(np.asarray(a['train'][:32]),device='cuda').T
  with torch.no_grad():
   delta=pred.delta(ee) if ds=='collab' else pred.added_delta(ee);rev=pred.delta(ee.flip(0)) if ds=='collab' else pred.added_delta(ee.flip(0))
   assert torch.equal(delta,torch.zeros_like(delta)) and torch.equal(delta,rev)
 write(dest/'PARAMETER_AUDIT.json',audit)
 started=time.perf_counter();history=[];trace=[];curves={};best=-float('inf');best_epoch=None;torch.cuda.reset_peak_memory_stats()
 positives=np.asarray(a['train']) if ds=='collab' else np.r_[a['train'],a['train'][:,::-1]]
 for ep,neg in enumerate(schedule(ds,seed,a),1):
  before=time.perf_counter();nsteps=0
  if arm=='BUDDY':
   model.train();p=torch.tensor(np.r_[positives,neg],device='cuda');y=torch.tensor(np.r_[np.ones(len(positives)),np.zeros(len(neg))],dtype=torch.float32,device='cuda');order=torch.randperm(len(p),device='cuda');ls=[]
   for start in range(0,len(p),batch):
    ix=order[start:start+batch]
    if len(ix)<2:ix=torch.cat((ix,order[:1]))
    opt.zero_grad(set_to_none=True);z=store.forward(model,p[ix]);loss=nn.functional.binary_cross_entropy_with_logits(z,y[ix]);assert torch.isfinite(loss);loss.backward();opt.step();ls.append(float(loss.detach()));nsteps+=1
    if smoke:break
   value=float(np.mean(ls))
  else:
   if stores:pred.set_store(stores['train'])
   scope['negative_sampling']=lambda *args,**kwargs:torch.as_tensor(neg.T.copy(),device='cuda',dtype=torch.long)
   value=scope['train'](model,pred,data,{'train':{'edge':tr[:min(batch,len(tr))] if smoke else tr}},opt,batch,True,[],None)
   assert np.isfinite(value);nsteps=int(np.ceil((min(batch,len(tr)) if smoke else len(tr))/batch))
  torch.cuda.synchronize();history.append(dict(epoch=ep,loss=float(value),seconds=time.perf_counter()-before,optimizer_steps=nsteps,learning_rates=[g['lr'] for g in opt.param_groups]))
  trace.append(dict(epoch=ep,negative_hash=ah(neg),negative_count=len(neg),cpu_rng_hash=ah(torch.get_rng_state().numpy()),cuda_rng_hash=ah(torch.cuda.get_rng_state().cpu().numpy())))
  write(dest/'progress.json',dict(state='TRAINING',dataset=ds,arm=arm,seed=seed,epoch=ep,epochs=100,loss=float(value),seconds=time.perf_counter()-started,test_opened=False));print('LONG100_EPOCH',ds,arm,seed,ep,float(value),flush=True)
  if smoke:
   write(dest/'SMOKE.json',dict(state='PASS',loss=float(value),parameters=params,peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,actual_gradient_step=True,test_opened=False));return
  if ep in EVAL:
   curves[str(ep)]=evaluate(ds,arm,model,pred,data,a,stores,store,ev,dest,ep);primary=curves[str(ep)]['hits50' if ds=='collab' else 'mrr']
   if primary>best:
    best=primary;best_epoch=ep;save_checkpoint(dest,'best_validation',model,pred,opt,ep,audit)
   write(dest/'validation_curve.json',dict(curve=curves,best_epoch=best_epoch,selection_metric='hits50' if ds=='collab' else 'mrr',primary_fixed_epoch=100,test_opened=False))
  if ep in CKPT:save_checkpoint(dest,'epoch%d'%ep,model,pred,opt,ep,audit,recovery=True)
  if ep%10==0:write(dest/'training_history.json',dict(history=history,trace=trace,test_opened=False))
 write(dest/'result.json',dict(state='COMPLETE',dataset=ds,arm=arm,seed=seed,epochs=100,validation=curves,primary_fixed_epoch=100,best_validation_epoch=best_epoch,best_validation_metric=best,parameter_audit=audit,history=history,trace=trace,seconds=time.perf_counter()-started,peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,input_hashes={k:ah(v) for k,v in a.items()},test_opened=False,new_split=False))
 write(dest/'progress.json',dict(state='COMPLETE',epoch=100,test_opened=False))

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('command',choices=['prepare','train','smoke']);ap.add_argument('--dataset',choices=DATASETS,required=True);ap.add_argument('--arm',choices=['SOC','NCNC','BUDDY'],default='SOC');ap.add_argument('--seed',type=int,choices=range(3),default=0);a=ap.parse_args()
 prepare(a.dataset) if a.command=='prepare' else train(a.dataset,a.arm,a.seed,a.command=='smoke')
