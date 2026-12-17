"""Finite 30 fits: all-new stage-local loop, validation only."""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ.setdefault(k,'3')
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import argparse,copy,gc,gzip,json,random,time
from contextlib import contextmanager
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from torch_sparse import SparseTensor
import build52 as b
H=Path(__file__).resolve().parent;p=b.p
ARMS=['CLEAN_CAP','AUG_CAP','AUG_GEOM','AUG_RESP','AUG_PERM']
sp=b.importlib.util.spec_from_file_location('missing52_evaluate51',b.ROOT/'L3_INCOMPLETE_STRUCTURE_20261022/evaluate.py');e=b.importlib.util.module_from_spec(sp);b.sys.modules[sp.name]=e;sp.loader.exec_module(e)

def path(ds,view,split):return H/'views'/ds/view/split/'cache.npz'
def training_views():return ['clean','drop20_seed0','drop20_seed1']
CPU_TRAIN_CACHE={}
CPU_PERM_CACHE={}
@contextmanager
def load_cache(ds,view,split):
 if split=='train':
  key=(ds,view)
  if key not in CPU_TRAIN_CACHE:
   with np.load(path(ds,view,split)) as z:CPU_TRAIN_CACHE[key]={k:z[k] for k in z.files}
  yield CPU_TRAIN_CACHE[key]
 else:
  # Materialize once: indexing a compressed NpzFile inside the permutation loop
  # otherwise decompresses a whole member on every candidate/group access.
  with np.load(path(ds,view,split)) as z:arrays={k:z[k] for k in z.files}
  yield arrays

def vals(z,arm):
 extra=z['geom'] if arm=='AUG_GEOM' else z['resp'] if arm in ['AUG_RESP','AUG_PERM'] else np.zeros((len(z['events']),7),np.float32)
 return np.c_[z['events'][:,:6],extra]
def prepare_norm(ds):
 target=H/'norms'/ds/'norms.json'
 if target.exists():return
 a=b.formal.inputs('FINAL',ds);keys,freq=b.population(ds,a);sums={}
 for seed in range(3):
  sums[str(seed)]={}
  for arm in ARMS:
   total=0.;sx=np.zeros(13);sx2=np.zeros(13)
   for vi,view in enumerate(training_views()):
    if arm=='CLEAN_CAP' and vi:continue
    with load_cache(ds,view,'train') as z:
     x=vals(z,arm).astype(np.float64);assert np.array_equal(keys,z['keys']);w=np.repeat(freq[:,seed].sum(1) if arm=='CLEAN_CAP' else freq[:,seed,vi],np.diff(z['eoff'])).astype(np.float64)
    total+=w.sum();sx+=(x*w[:,None]).sum(0);sx2+=(x*x*w[:,None]).sum(0)
   mean=sx/total;sd=np.maximum(np.sqrt(np.maximum(sx2/total-mean*mean,0)),1e-8)
   sums[str(seed)][arm]=dict(mean=mean.tolist(),std=sd.tolist(),fit='training scheduled occurrence frequencies, 100epochs; no validation')
 p.write(target,sums)

class Head(p.Head):
 def __init__(self,seed):
  super().__init__(seed)
  original=self.input
  with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
   torch.manual_seed(20261061+seed);self.input=nn.Linear(13,16)
  with torch.no_grad():
   self.input.weight[:,:6].copy_(original.weight);self.input.weight[:,6:].zero_();self.input.bias.copy_(original.bias)
  assert sum(q.numel() for q in self.parameters())==1281
def permuted_input(z,ds,view,split):
 key=(ds,view,split)
 if key in CPU_PERM_CACHE:return CPU_PERM_CACHE[key]
 x=vals(z,'AUG_PERM');changed=eligible=single=groups=0
 rng=np.random.RandomState(20261153+['cora','pubmed'].index(ds)*1009+sum(map(ord,view+split)))
 for i in range(len(z['keys'])):
  lo,mid,hi=int(z['eoff'][i]),int(z['eoff'][i]+z['edu'][i]),int(z['eoff'][i+1])
  for start,stop in [(lo,mid),(mid,hi)]:
   common=z['events'][start:stop,4]>0
   for flag in [False,True]:
    ix=start+np.flatnonzero(common==flag)
    if not len(ix):continue
    groups+=1;single+=int(len(ix)==1)
    if len(ix)>1:
     shuffled=rng.permutation(ix);donor=np.roll(shuffled,1);old=x[shuffled,6:].copy();x[shuffled,6:]=x[donor,6:];changed+=int(np.any(x[shuffled,6:]!=old,axis=1).sum());eligible+=len(ix)
 metadata=dict(events=len(x),eligible=eligible,changed=changed,singleton_groups=single,groups=groups)
 x.flags.writeable=False
 CPU_PERM_CACHE[key]=(x,metadata)
 return x,metadata
class Cache(b.cover.Cache):
 def __init__(self,z,norm,arm,ds,view,split):
  self.off=torch.as_tensor(z['eoff'],device='cuda');self.du=torch.as_tensor(z['edu'].astype(np.int64),device='cuda');self.common=torch.as_tensor(z['events'][:,4]>0,device='cuda')
  if arm=='AUG_PERM':
   x,self.permutation=permuted_input(z,ds,view,split)
  else:
   x=vals(z,arm);self.permutation=dict(events=len(x),eligible=0,changed=0,singleton_groups=0,groups=0)
  self.v=torch.as_tensor(((x.astype(np.float64)-norm['mean'])/norm['std']).astype(np.float32),device='cuda')
class Wrapper(b.cover.Wrapper):
 def __init__(self,base,seed,arm):
  nn.Module.__init__(self);self.base=base;self.arm=arm;self.supplement=Head(seed).cuda();self.cache={};self.store=None

def install(pred,data,ds,seed,arm,view,split,audit):
 pred.cache.clear();pred.base.gate_values.clear();gc.collect()
 with load_cache(ds,view,split) as z:
  st=e.Store(z,ds,seed,data.num_nodes);st.context_split=split
  norm=json.loads((H/'norms'/ds/'norms.json').read_text())[str(seed)][arm];cache=Cache(z,norm,arm,ds,view,split)
  gn=audit['gate_norm'];pred.base.gate_values[id(st)]=torch.as_tensor(((z['gate'].astype(np.float64)-gn['mean'])/gn['std']).astype(np.float32),device='cuda');pred.cache[id(st)]=cache
  edges=torch.as_tensor(z['train'].T.copy(),device='cuda',dtype=torch.long)
 data.edge_index=torch.cat((edges,edges.flip(0)),1);data.adj_t=SparseTensor.from_edge_index(data.edge_index,sparse_sizes=(data.num_nodes,data.num_nodes)).to_symmetric().coalesce();pred.set_store(st)
 return edges,cache.permutation

def canonical(edges,n):return edges.min(0).values*n+edges.max(0).values

def train_epoch(model,pred,data,tr,outer,neg,opt,batch,scope,limit=None):
 model.train();pred.train();negative=torch.as_tensor(neg.T.copy(),device=tr.device);n=data.num_nodes;okey=canonical(outer,n);losses=[];perms=[]
 for ix,perm in enumerate(scope['PermIterator'](tr.device,len(tr),batch)):
  if limit is not None and ix>=limit:break
  opt.zero_grad();bk=canonical(tr[perm].T,n);keep=~torch.isin(okey,bk);visible=outer[:,keep]
  assert not torch.isin(canonical(visible,n),bk).any()
  adj=SparseTensor.from_edge_index(visible,sparse_sizes=(n,n)).to_symmetric();h=model(data.x,adj)
  positive=pred.multidomainforward(h,adj,tr[perm].T,cndropprobs=[]);negative_out=pred.multidomainforward(h,adj,negative[:,perm],cndropprobs=[])
  loss=-F.logsigmoid(positive).mean()-F.logsigmoid(-negative_out).mean();loss.backward();opt.step();losses.append(float(loss));perms.append(perm.detach().cpu().numpy())
 assert len(losses)==(len(tr)//batch if limit is None else min(limit,len(tr)//batch))
 return float(np.mean(losses)),dict(steps=len(losses),permutation_hash=p.ah(np.concatenate(perms)),outer_graph_hash=p.ah(outer.cpu().numpy()))

def rng_state():return (random.getstate(),np.random.get_state(),torch.get_rng_state(),torch.cuda.get_rng_state())
def restore(s):random.setstate(s[0]);np.random.set_state(s[1]);torch.set_rng_state(s[2]);torch.cuda.set_rng_state(s[3])

def make(ds,seed,arm):
 obj=p.c.make(ds,seed,'NO_SOC');model,old,oldopt,data,tr,scope,a,stores,ev,audit,batch,ref=obj
 base=old.base;pred=Wrapper(base,seed,arm).cuda();rates=[z['lr'] for z in oldopt.param_groups];opt=torch.optim.Adam([dict(params=model.parameters(),lr=rates[0]),dict(params=pred.parameters(),lr=rates[1])]);stores.clear();base.gate_values.clear();del old,oldopt,obj;gc.collect();torch.cuda.empty_cache()
 return model,pred,opt,data,tr,scope,a,ev,audit,batch,ref

def replay(ds):
 model,pred,opt,data,tr,scope,a,ev,audit,batch,ref=make(ds,0,'CLEAN_CAP');outer,_=install(pred,data,ds,0,'CLEAN_CAP','clean','train',audit)
 assert len(torch.unique(canonical(tr.T,data.num_nodes)))==len(tr)
 neg=next(p.l.schedule(ds,0,a));state=[copy.deepcopy(x.state_dict()) for x in [model,pred,opt]];rng=rng_state()
 scope['negative_sampling']=lambda *args,**kw:torch.as_tensor(neg.T.copy(),device='cuda')
 # One actual update on the same full batch (exact vendor floor iterator).
 original_iterator=scope['PermIterator']
 def first_only(*args,**kw):
  for perm in original_iterator(*args,**kw):yield perm;break
 scope['PermIterator']=first_only
 loss0=scope['train'](model,pred,data,{'train':{'edge':tr}},opt,batch,True,[],None);after=[copy.deepcopy(x.state_dict()) for x in [model,pred]]
 for x,s in zip([model,pred,opt],state):x.load_state_dict(s)
 restore(rng)
 # The official graph is reconstructed from short; replay outer must match it.
 loss1,trace=train_epoch(model,pred,data,tr,outer,neg,opt,batch,scope,limit=1)
 scope['PermIterator']=original_iterator
 errors=[max(float((x.state_dict()[k]-v).abs().max()) for k,v in ss.items()) for x,ss in zip([model,pred],after)]
 assert max(errors)<2e-6 and abs(loss0-loss1)<2e-6,(errors,loss0,loss1)
 # Independent graph-mask tests include already-absent positive and reverse orientation.
 test=torch.tensor([[0,1,2],[1,2,3]],device='cuda');target=torch.tensor([[1,3],[0,4]],device='cuda');ok=canonical(test,5);keep=~torch.isin(ok,canonical(target,5));assert torch.equal(test[:,keep],test[:,1:]);assert torch.equal(keep,~torch.isin(ok,canonical(target.flip(0),5)))
 # Nonzero head decoding shape and endpoint symmetry on validation.
 install(pred,data,ds,0,'CLEAN_CAP','clean','valid',audit);model.eval();pred.eval()
 with torch.no_grad():
  pred.supplement.net[-1].weight.fill_(.2);edge=torch.as_tensor(a['valid_pos'][:32].T.copy(),device='cuda');h=model(data.x,data.adj_t);y=pred(h,data.adj_t,edge);assert y.numel()==32;assert torch.allclose(y,pred(h,data.adj_t,edge.flip(0)),atol=2e-5)
 p.write(H/'preflight'/(ds+'.json'),dict(state='PASS',clean_one_update_errors=errors,loss_error=abs(loss0-loss1),target_mask=True,nonzero_shape_symmetry=True,test_opened=False))

def run(ds,seed,arm):
 torch.set_num_threads(3);dest=H/'results'/ds/arm/('seed%d'%seed);dest.mkdir(parents=True,exist_ok=True)
 if (dest/'result.json').exists():return
 model,pred,opt,data,tr,scope,a,ev,audit,batch,ref=make(ds,seed,arm);audit.update(arm=arm,new_parameters=1281,epochs=100,test_opened=False)
 history=[];started=time.perf_counter();torch.cuda.reset_peak_memory_stats();recovery=None;previous_training_seconds=0.
 checkpoint=dest/'epoch100.pt.gz'
 if checkpoint.exists():
  # A completed fit can resume evaluation; never redo its 100 optimizer epochs.
  with gzip.open(checkpoint,'rb') as f:ck=torch.load(f,map_location='cuda',weights_only=False)
  assert ck['epoch']==100 and ck['audit']['arm']==arm
  model.load_state_dict(ck['model'],strict=True);pred.load_state_dict(ck['predictor'],strict=True);audit=ck['audit']
  history=json.loads((dest/'training_history.json').read_text());assert len(history)==100 and history[-1]['epoch']==100
  assert [x['negative_hash'] for x in history]==[x['negative_hash'] for x in ref['trace']]
  previous_training_seconds=json.loads((dest/'progress.json').read_text()).get('elapsed_seconds',0.)
  recovery=dict(state='RESUMED_EVALUATION_ONLY',checkpoint_epoch=100,optimizer_updates_repeated=0,prior_training_elapsed_seconds=previous_training_seconds,source='same saved epoch100 weights',test_opened=False)
  record=H/'VALID_CACHE_RECOVERY_20261023/RECOVERY_RECORD.json'
  if record.exists():
   attempt=json.loads(record.read_text())
   if attempt.get('job')==[ds,arm,seed]:recovery['prior_aborted_evaluation_wall_seconds']=attempt['aborted_post_checkpoint_wall_seconds']
  p.write(dest/'EVALUATION_RESUME.json',recovery);del ck
 else:
  p.write(dest/'PARAMETER_AUDIT.json',audit)
  for ep,neg in enumerate(p.l.schedule(ds,seed,a),1):
   assert p.ah(neg)==ref['trace'][ep-1]['negative_hash'];view='clean' if arm=='CLEAN_CAP' else training_views()[(ep-1)%3]
   saved=rng_state();outer,perm=install(pred,data,ds,seed,arm,view,'train',audit);restore(saved)
   t=time.perf_counter();loss,trace=train_epoch(model,pred,data,tr,outer,neg,opt,batch,scope);torch.cuda.synchronize();assert np.isfinite(loss)
   row=dict(epoch=ep,view=view,loss=loss,negative_hash=p.ah(neg),seconds=time.perf_counter()-t,permutation=perm,**trace);history.append(row);p.write(dest/'progress.json',dict(state='TRAINING',epoch=ep,epochs=100,dataset=ds,seed=seed,arm=arm,loss=loss,elapsed_seconds=time.perf_counter()-started,test_opened=False));p.write(dest/'training_history.json',history);print('MISSING52',ds,arm,seed,ep,loss,flush=True)
  with gzip.open(checkpoint,'wb') as f:torch.save(dict(epoch=100,model=model.state_dict(),predictor=pred.state_dict(),optimizer=opt.state_dict(),audit=audit),f)
 results=[];clean=None;threshold=None
 for rate,s in [(0.,0)]+[(r,s) for s in range(3) for r in [.1,.2,.3]]:
  view=b.view_id(rate,s);saved=rng_state();install(pred,data,ds,seed,arm,view,'valid',audit);model.eval();pred.eval()
  t=time.perf_counter()
  with torch.no_grad():_,ps,ns=ev.evaluate(model,pred,data,a)
  assert ps.shape==(len(a['valid_pos']),) and ns.shape==a['valid_neg'].shape[:-1],(ps.shape,ns.shape,a['valid_neg'].shape)
  if recovery is not None and rate==0 and (dest/'clean_scores.npz').exists():
   with np.load(dest/'clean_scores.npz') as z:oldp=z['positive'].copy();oldn=z['negative'].copy()
   error=max(float(np.max(np.abs(ps-oldp))),float(np.max(np.abs(ns-oldn))));assert error<2e-6,('CHECKPOINT_EVALUATION_REPLAY_FAILED',error)
   recovery['clean_score_replay_max_error']=error;p.write(dest/'EVALUATION_RESUME.json',recovery)
   # Preserve exactly the prior clean threshold/reference, including roundoff.
   ps,ns=oldp,oldn
  if clean is None:clean=(ps.copy(),ns.copy());threshold=e.metrics.fit_clean_threshold(ps,ns)
  m=e.metrics.compute_metrics(ps,ns,fixed_threshold=threshold,clean_reference=clean);degree=np.bincount(a['train'].ravel(),minlength=len(a['x']));low=degree[a['valid_pos']].min(1)<4
  subgroup={name:e.metrics.compute_metrics(ps[mask],ns[mask],fixed_threshold=threshold,clean_reference=(clean[0][mask],clean[1][mask])) for name,mask in [('clean_degree_lt4',low),('clean_degree_ge4',~low)] if mask.any()}
  np.savez_compressed(dest/(view+'_scores.npz'),positive=ps,negative=ns);row=dict(rate=rate,perturb_seed=s,metrics=m,subgroups=subgroup,inference_seconds=time.perf_counter()-t);results.append(row);p.write(dest/(view+'.json'),row);restore(saved)
 wasted=0. if recovery is None else recovery.get('prior_aborted_evaluation_wall_seconds',0.)
 p.write(dest/'result.json',dict(state='COMPLETE',dataset=ds,arm=arm,seed=seed,epochs=100,views=results,history=history,seconds=previous_training_seconds+wasted+time.perf_counter()-started,peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,peak_gpu_scope='resumed evaluation only; original training peak unavailable' if recovery else 'training and evaluation',evaluation_recovery=recovery,test_opened=False));p.write(dest/'progress.json',dict(state='COMPLETE',epoch=100,test_opened=False))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('command',choices=['norm','preflight','train']);ap.add_argument('--dataset',required=True);ap.add_argument('--seed',type=int,default=0);ap.add_argument('--arm',choices=ARMS,default='AUG_RESP');z=ap.parse_args()
 prepare_norm(z.dataset) if z.command=='norm' else replay(z.dataset) if z.command=='preflight' else run(z.dataset,z.seed,z.arm)
