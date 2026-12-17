"""Anchored deletion-response experiment: frozen validated 33-parameter prior +
learned deletion-response set residual. Validation only; no test access."""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ.setdefault(k,'3')
os.environ.setdefault('NUMBA_NUM_THREADS','4');os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import sys,importlib.util,json,time,argparse
from pathlib import Path
import numpy as np
import torch
from torch import nn
import event_ops as f
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;sys.path.insert(0,str(ROOT/'SOC_ATTRIBUTION100_20261020'))
sp=importlib.util.spec_from_file_location('response_parent',ROOT/'SOC_ATTRIBUTION100_20261020/runner.py');c=importlib.util.module_from_spec(sp);sys.modules[sp.name]=c;sp.loader.exec_module(c)
l=c.l;write=l.write;ah=l.ah;DS=os.environ.get('ANCHOR_DS','pubmed');ARMS=['M0','ANCHOR_ONLY','RESP_SET','ANCHOR_SET'];CHUNK=256
SET_ARMS={'RESP_SET','ANCHOR_SET'};ANCHOR_ARMS={'ANCHOR_ONLY','ANCHOR_SET'}

def features(v,arm):return v[:,:6]
def prepare():
 dest=HERE/'cache';dest.mkdir(exist_ok=True)
 if (dest/'READY.json').exists():return
 start=time.perf_counter();a=l.joint().f.inputs('FINAL',DS);g=l.buddy().graph(a);x=a['x'].astype(np.float64);x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12);normal={str(s):{} for s in range(3)};stats={}
 for split in ['train','valid']:
  with np.load(l.joint().lm.DATA/DS/(split+'_features.npz')) as z:keys=z['keys'].copy();freq=z['frequency'][:,:3].copy() if split=='train' else None
  write(dest/'progress.json',dict(stage='BUILD_EVENTS',split=split,candidates=len(keys)));cache=f.build(g,x,keys);np.savez_compressed(dest/(split+'.npz'),**cache);length=np.diff(cache['offset']);stats[split]=dict(candidates=len(keys),events=len(cache['values']),keys_hash=ah(keys),values_hash=ah(cache['values']))
  if split=='train':
   for seed in range(3):
    w=np.repeat(freq[:,seed].astype(np.float64),length);total=w.sum()
    vals=cache['values'][:,:6].astype(np.float64);mu=(vals*w[:,None]).sum(0)/total;sd=np.sqrt(np.maximum((vals*vals*w[:,None]).sum(0)/total-mu*mu,0)).clip(min=1e-8);normal[str(seed)]['RG']=dict(mean=mu.tolist(),std=sd.tolist())
 write(dest/'norms.json',normal);write(dest/'READY.json',dict(state='COMPLETE',seconds=time.perf_counter()-start,splits=stats,normalization='training event occurrences only,weighted by frozen training candidate frequency',test_opened=False))

def aggregate(h,group,count):
 return torch.zeros((len(count),h.shape[1]),device=h.device,dtype=h.dtype).index_add(0,group,h)/count.clamp(min=1).to(h.dtype)[:,None]

class Head(nn.Module):
 def __init__(self,seed):
  super().__init__()
  with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
   torch.manual_seed(20261061+seed);self.input=nn.Linear(6,16);self.self_map=nn.Linear(16,16,bias=False);self.ego=nn.Linear(16,16,bias=False);self.identity=nn.Linear(16,16,bias=False);self.bias=nn.Parameter(torch.zeros(16));self.net=nn.Sequential(nn.Linear(32,8),nn.ReLU(),nn.Linear(8,1))
  nn.init.zeros_(self.net[-1].weight);nn.init.zeros_(self.net[-1].bias);assert sum(p.numel() for p in self.parameters())==1169
 def forward(self,b,mode):
  z=torch.relu(self.input(b['tokens']));cnt=b['counts'];pool0=aggregate(z,b['endpoint'],cnt)
  ego=pool0[b['endpoint']];common=b['common'];cc=torch.zeros(b['B'],device=z.device,dtype=z.dtype).index_add(0,b['batch'],common.to(z.dtype));sc=aggregate(z*common[:,None],b['batch'],cc);identity=sc[b['batch']]*common[:,None]
  y=torch.relu(self.self_map(z)+self.ego(ego)+self.identity(identity)+self.bias);pool=aggregate(y,b['endpoint'],cnt).reshape(b['B'],2,16);return self.net(torch.cat((pool.sum(1),(pool[:,0]-pool[:,1]).abs()),1)).flatten()

class Cache:
 def __init__(self,split,seed,arm,store):
  with np.load(HERE/'cache'/(split+'.npz')) as a:
   assert np.array_equal(a['keys'],store.keys.cpu().numpy());self.off=torch.tensor(a['offset'],device='cuda');self.du=torch.tensor(a['du'].astype(np.int64),device='cuda');self.ep=torch.tensor(a['ego_ptr'],device='cuda');self.ei=torch.tensor(a['ego_index'],device='cuda');self.identity=torch.tensor(a['identity'],device='cuda');v=features(a['values'],arm).astype(np.float64);common=a['values'][:,4]>0
  norm=json.loads((HERE/'cache/norms.json').read_text())[str(seed)]['RG'];self.v=torch.tensor(((v-norm['mean'])/norm['std']).astype(np.float32),device='cuda');self.common=torch.tensor(common,device='cuda')
 def batch(self,ix):
  B=len(ix);start=self.off[ix];length=self.off[ix+1]-start;before=torch.cumsum(length,0)-length;bid=torch.repeat_interleave(torch.arange(B,device='cuda'),length);local=torch.arange(len(bid),device='cuda');glob=start[bid]+local-before[bid];degree=self.ep[glob+1]-self.ep[glob];source=torch.repeat_interleave(local,degree);ebefore=torch.cumsum(degree,0)-degree;eslot=self.ep[glob][source]+torch.arange(len(source),device='cuda')-ebefore[source];edge_to=self.ei[eslot]-start[bid[source]]+before[bid[source]];ident=self.identity[glob];ident=torch.where(ident>=0,ident-start[bid]+before[bid],ident);endpoint=bid*2+(local-before[bid]>=self.du[ix][bid]).to(torch.long);counts=torch.stack((self.du[ix],length-self.du[ix]),1).flatten()
  return dict(B=B,tokens=self.v[glob],common=self.common[glob],batch=bid,endpoint=endpoint,counts=counts,degree=degree,edge_from=source,edge_to=edge_to,identity=ident)


class Anchor(nn.Module):
 """The validated 33-parameter L3 head design: [cos, r] -> 8 -> 1, zero-init output."""
 def __init__(self,seed,stores,ds):
  super().__init__();self.stores=stores
  with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
   torch.manual_seed(350100+seed);self.head=nn.Sequential(nn.Linear(2,8),nn.ReLU(),nn.Linear(8,1)).cuda()
  nn.init.zeros_(self.head[2].weight);nn.init.zeros_(self.head[2].bias)
  norm=json.loads((ROOT/'PAPER_THREE_INNOVATIONS_FINAL_20261017/context_cache'/ds/('norm_seed%d.json'%seed)).read_text())
  self.values={}
  for tag,store in stores.items():
   with np.load(ROOT/'PAPER_THREE_INNOVATIONS_FINAL_20261017/context_cache'/ds/(tag+'.npz'),allow_pickle=False) as z:
    raw=z['raw'][:,[0,4]].astype(np.float64)
   if norm is None:
    mu=raw.mean(0);sd=raw.std(0).clip(min=1e-8)
   else:
    mu=np.array(norm['mean'])[[0,4]];sd=np.array(norm['std'])[[0,4]].clip(min=1e-8)
   self.values[id(store)]=torch.tensor(((raw-mu)/sd).astype(np.float32),device='cuda')
  self.store=stores['train']
 def set_store(self,s):self.store=s
 def delta(self,edge):return self.head(self.values[id(self.store)][self.store.lookup(edge.T)]).flatten()

class Wrapper(nn.Module):
 def __init__(self,base,seed,arm,stores,anchor_ctx):
  super().__init__();self.base=base;self.arm=arm;self.store=stores['train'];self.cache={}
  self.supplement=Head(seed).cuda() if arm in SET_ARMS else None
  self.anchor=Anchor(seed,stores,DS) if arm in ANCHOR_ARMS else None
  if self.supplement is not None:self.cache={id(store):Cache(split,seed,arm,store) for split,store in stores.items()}
 def set_store(self,s):
  self.store=s;self.base.set_store(s)
  if self.anchor is not None:self.anchor.set_store(s)
 def setalpha(self,a):return self.base.setalpha(a)
 def anchor_delta(self,edge):
  return self.anchor.delta(edge).flatten()
 def added_delta(self,edge):
  if self.supplement is None:return torch.zeros(edge.shape[1],device=edge.device)
  ix=self.store.lookup(edge.T);return torch.cat([self.supplement(self.cache[id(self.store)].batch(ix[lo:lo+CHUNK]),'RESP_SET') for lo in range(0,len(ix),CHUNK)])
 def forward(self,x,adj,edge,*args,**kw):
  y=self.base(x,adj,edge,*args,**kw)
  if self.anchor is not None:y=y+self.anchor_delta(edge).reshape(y.shape)
  return y+self.added_delta(edge).reshape(y.shape)
 def multidomainforward(self,x,adj,edge,*args,**kw):
  y=self.base.multidomainforward(x,adj,edge,*args,**kw)
  if self.anchor is not None:y=y+self.anchor_delta(edge).reshape((-1,)+(1,)*(y.ndim-1))
  return y+self.added_delta(edge).reshape((-1,)+(1,)*(y.ndim-1))

def make(seed,arm):
 model,old,oldopt,data,tr,scope,a,stores,ev,audit,batch,ref=c.make(DS,seed,'NO_SOC');oldhash=c.statehash(model,old);base=old.base;assert sum(p.numel() for p in old.head.parameters())==33
 anchor_ctx=old
 pred=Wrapper(base,seed,arm,stores,None).cuda();pred.set_store(stores['train']);rates=[z['lr'] for z in oldopt.param_groups];opt=torch.optim.Adam([dict(params=model.parameters(),lr=rates[0]),dict(params=[p for p in pred.parameters() if p.requires_grad],lr=rates[1])]);total=sum(p.numel() for obj in [model,pred] for p in obj.parameters());extra=(1169 if arm in SET_ARMS else 0)+(33 if arm in ANCHOR_ARMS else 0);expected=audit['total_parameters']-33+extra;assert total==expected,(total,expected)
 audit.update(arm=arm,pre_strip_original_hash=oldhash,initial_actual_host_hash=c.statehash(model,base),initial_new_head_hash=c.statehash(pred.supplement) if pred.supplement is not None else None,anchor_source='validated 33-parameter L3 head design [cos,r]->8->1, zero-init output, trained jointly',anchor_hash=c.statehash(pred.anchor.head) if pred.anchor is not None else None,total_parameters=total,new_parameters=extra,anchor_parameters=33 if arm in ANCHOR_ARMS else 0,total_parameters_including_frozen_anchor=total+(33 if arm in ANCHOR_ARMS else 0),old_independent_l3_removed=arm not in ANCHOR_ARMS,gate_original_r_preserved=True,decoder_chunk=CHUNK,optimizer_batch=batch)
 del oldopt,old;return model,pred,opt,data,tr,scope,a,stores,ev,audit,batch,ref

def train(seed,arm,smoke=False):
 torch.set_num_threads(3);dest=HERE/('smoke' if smoke else 'results')/arm/('seed%d'%seed);dest.mkdir(parents=True,exist_ok=True);assert not (dest/'result.json').exists();model,pred,opt,data,tr,scope,a,stores,ev,audit,batch,ref=make(seed,arm);write(dest/'PARAMETER_AUDIT.json',audit);torch.cuda.reset_peak_memory_stats();edge=torch.tensor(a['train'][:32].T,device='cuda')
 if smoke and pred.supplement is not None:
  with torch.no_grad():
   assert torch.equal(pred.added_delta(edge),torch.zeros(32,device='cuda'));last=pred.supplement.net[-1];oldw=last.weight.clone();last.weight.fill_(.2);assert torch.allclose(pred.added_delta(edge),pred.added_delta(edge.flip(0)),atol=1e-6);last.weight.copy_(oldw)
 if smoke and pred.anchor is not None:
  with torch.no_grad():
   assert torch.equal(pred.anchor_delta(edge),torch.zeros(32,device='cuda'))
   last=pred.anchor.head[2];w=last.weight.clone();last.weight.fill_(.2);d=pred.anchor_delta(edge)
   assert torch.isfinite(d).all() and d.abs().max()>0 and (d.abs().max()<1e3)
   last.weight.copy_(w)
 history=[];trace=[];curves={};start=time.perf_counter()
 for ep,neg in enumerate(l.schedule(DS,seed,a),1):
  if ep>100:break
  assert ah(neg)==ref['trace'][ep-1]['negative_hash'];pred.set_store(stores['train']);scope['negative_sampling']=lambda *args,**kw:torch.tensor(neg.T.copy(),device='cuda');before=time.perf_counter();loss=scope['train'](model,pred,data,{'train':{'edge':tr[:min(batch,len(tr))] if smoke else tr}},opt,batch,True,[],None);torch.cuda.synchronize();assert np.isfinite(loss);grad=float(torch.sqrt(sum((z.grad**2).sum() for z in pred.supplement.parameters() if z.grad is not None))) if pred.supplement is not None else 0.;history.append(dict(epoch=ep,loss=float(loss),seconds=time.perf_counter()-before,head_gradient=grad));trace.append(dict(epoch=ep,negative_hash=ah(neg)));write(dest/'progress.json',dict(state='TRAINING',arm=arm,seed=seed,epoch=ep,epochs=100,loss=float(loss),test_opened=False));print('ANCHOR_SET100',arm,seed,ep,float(loss),flush=True)
  if smoke:
   if ep==2:
    if pred.supplement is not None:assert grad>0
    metric=l.evaluate(DS,arm,model,pred,data,a,stores,None,ev,dest,2);write(dest/'SMOKE.json',dict(state='PASS',arm=arm,parameters=audit['total_parameters'],new_parameters=audit['new_parameters'],history=history,validation=metric,peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,seconds=time.perf_counter()-start,test_opened=False));return
   continue
  if ep in ([5]+list(range(10,101,10))):
   curves[str(ep)]=l.evaluate(DS,arm,model,pred,data,a,stores,None,ev,dest,ep);write(dest/'validation_curve.json',dict(curve=curves,primary_fixed_epoch=100,test_opened=False))
  if ep%5==0:write(dest/'training_history.json',dict(history=history,trace=trace,test_opened=False))
 l.save_checkpoint(dest,'epoch100',model,pred,opt,100,audit,recovery=False);write(dest/'result.json',dict(state='COMPLETE',dataset=DS,arm=arm,seed=seed,epochs=100,validation=curves,primary_fixed_epoch=100,parameter_audit=audit,history=history,trace=trace,seconds=time.perf_counter()-start,peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,test_opened=False,new_split=False));write(dest/'progress.json',dict(state='COMPLETE',epoch=100,test_opened=False))

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('command',choices=['prepare','train','smoke']);ap.add_argument('--arm',choices=ARMS,default='ANCHOR_SET');ap.add_argument('--seed',type=int,default=0);z=ap.parse_args();prepare() if z.command=='prepare' else train(z.seed,z.arm,z.command=='smoke')
