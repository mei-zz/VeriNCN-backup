"""Read-only checkpoint inference. No optimizer step/backward or model fit.

Training inference masks each positive block and its reverse, matching the
historical minibatch visibility convention. Probe folds do not refit the host.
"""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ.setdefault(k,'2')
os.environ.setdefault('NUMBA_NUM_THREADS','8')
import argparse,hashlib,importlib.util,json,sys,time,traceback,gc
from pathlib import Path
import numpy as np
import torch
from torch_sparse import SparseTensor
P=Path(__file__).resolve().parent;ROOT=P.parent
assert ROOT.name=='DCDLP-main'
def load(name,p):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
def write(p,j):
 p.parent.mkdir(parents=True,exist_ok=True);q=p.with_name(p.name+'.tmp');q.write_text(json.dumps(j,indent=2));os.replace(q,p)
def ah(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()

def context(ds,seed):
 if ds=='lastfm':
  lf=load('review66_lastfm',ROOT/'CONTEXT_ATTRIBUTION_20261025/lastfm/runner65.py');return lf.m,lf.inputs()
 m=load('review66_base',ROOT/'CONTEXT_ATTRIBUTION_20261025/runner65.py');return m,m.r.inputs(ds)

def descriptor(ds,seed,a,m):
 n=len(a['x']);tr=np.asarray(a['train']);ng=m.r.schedule(ds,seed,20)
 if ds in m.r.CIT:
  k=m.r.load('review66_joint',ROOT/'L2_JOINT_OPTIMIZATION_20261019/runner.py')
  sets={}
  for split in ['train','valid']:
   with np.load(k.cache(ds,split),allow_pickle=False) as z:keys=z['keys'].copy();st=z['struct'].copy();cos=z['pair'][:,1].copy()
   with np.load(k.semantic_path(ds,split),allow_pickle=False) as z:
    assert np.array_equal(keys,z['keys']);response=z['raw'][:,4].copy()
   sets[split]=(keys,st,cos,response)
 else:
  host=ROOT/'CONTEXT_ATTRIBUTION_20261025/lastfm/host' if ds=='lastfm' else m.r.HERE/'datasets/hgb_pubmed/host' if ds=='hgb_pubmed' else ROOT/'PAPER_OGBL_COLLAB_20261019'
  keys=np.load(host/'cache/keys.npy',mmap_mode='r');raw=np.load(host/'cache/raw.npy',mmap_mode='r')
  sets={split:(keys,raw[:,15:27],raw[:,5],raw[:,14]) for split in ['train','valid']}
 def get(pairs,split):
  shape=np.asarray(pairs).shape[:-1];pp=np.asarray(pairs).reshape(-1,2);keys,st,cos,response=sets[split]
  kk=pp.min(1)*n+pp.max(1);ix=np.searchsorted(keys,kk);assert np.array_equal(keys[ix],kk)
  z=np.asarray(st[ix]);lo=np.minimum(z[:,3],z[:,4]);hi=np.maximum(z[:,3],z[:,4])
  out=np.column_stack((z[:,0:3],lo,hi,z[:,9],z[:,10],z[:,7],z[:,8],z[:,11],cos[ix],response[ix])).astype(np.float32)
  return out.reshape(shape+(12,))
 out=dict(train_positive=tr.copy(),train_negative=ng.copy(),train_positive_features=get(tr,'train'),train_negative_features=get(ng,'train'),
  valid_positive=np.asarray(a['valid_pos']).copy(),valid_negative=np.asarray(a['valid_neg']).copy(),
  valid_positive_features=get(a['valid_pos'],'valid'),valid_negative_features=get(a['valid_neg'],'valid'),
  feature_names=np.array(['logCN','logAA','logRA','log_degree_min','log_degree_max','log_token_count','log_star_support','logP3','logP4','short_path_proxy','cosine','response_r']))
 if ds in ['hgb_pubmed','lastfm']:
  # Source/target orientation remains the actual typed query, never inferred
  # from the canonical undirected cache key.
  src=ROOT/'CONTEXT_ATTRIBUTION_20261025/lastfm/VISIBLE_TYPED.npz' if ds=='lastfm' else m.r.HERE/'datasets/hgb_pubmed/VISIBLE_TYPED.npz'
  with np.load(src,allow_pickle=False) as z:
   for name in ['node_types','visible_edges','train_positive','train_negative_seed%d'%seed,'valid_positive','valid_negative']:
    out['typed_'+name]=z[name].copy()
  out['train_heads']=out['typed_train_positive'][:,0];out['train_negative_heads']=out['typed_train_negative_seed%d'%seed][:,0]
  out['valid_heads']=a['query_heads'];out['valid_negative_heads']=a['negative_heads']
 return out

class Parts:
 def __init__(self,pred,citation):
  self.values={};self.hooks=[]
  def hook(name):
   def save(module,args,out):self.values[name]=out.detach().reshape(len(out),-1)
   return save
  dsr=pred.base if citation else pred
  self.hooks.append(dsr.base.register_forward_hook(hook('base')))
  self.hooks.append(dsr.router.register_forward_hook(hook('alpha')))
  experts=dsr.branches if citation else dsr.slots
  for i,e in enumerate(experts):self.hooks.append(e.head.register_forward_hook(hook('e%d'%i)))
  self.hooks.append(pred.head.register_forward_hook(hook('head')))
 def collect(self,score):
  v=self.values
  e=torch.cat([v['e%d'%i] for i in range(3)],1);alpha=v['alpha'];base=v['base'].flatten();head=v['head'].flatten()
  total=base+(alpha*e).sum(1)+head
  err=float((total-score.flatten()).abs().max());assert err<2e-4,err
  return torch.cat((base[:,None],e,alpha,head[:,None],score.flatten()[:,None]),1).cpu().numpy()

@torch.no_grad()
def infer(ds,seed,arm,job):
 start=time.time();dest=P/'data'/ds/('seed%d'%seed);dest.mkdir(parents=True,exist_ok=True)
 final=dest/(arm+'_READY.json')
 if final.exists():return json.loads(final.read_text())
 m,a=context(ds,seed);model,pred,opt,data,tr,scope,_,stores,audit=m.build(ds,seed,arm);del opt
 path=Path(job['checkpoint']);ck=torch.load(path,map_location='cuda',weights_only=False)
 assert ck.get('epoch',20)==20
 model.load_state_dict(ck['model'],strict=True);pred.load_state_dict(ck['predictor'],strict=True)
 model.eval();pred.eval();before=m.statehash(model,pred);parts=Parts(pred,ds in m.r.CIT)
 # Inference never calls any legacy training loop.
 def predict(h,adj,pairs,components=False):
  pp=np.asarray(pairs).reshape(-1,2);out=[]
  for lo in range(0,len(pp),1024):
   e=torch.tensor(pp[lo:lo+1024].T.copy(),device='cuda')
   score=pred(h,adj,e).flatten();out.append(parts.collect(score) if components else score.cpu().numpy())
  return np.concatenate(out)
 if stores:pred.set_store(stores['valid'])
 h=model(data.x,data.adj_t)
 vp=predict(h,data.adj_t,a['valid_pos'],True);vn=predict(h,data.adj_t,a['valid_neg'],True)
 np.savez_compressed(dest/(arm+'_VALID_PARTS.npz'),positive=vp,negative=vn,
  part_names=np.array(['backbone','R','G','P','alpha_R','alpha_G','alpha_P','head','score']))
 del h;gc.collect();torch.cuda.empty_cache()
 descpath=dest/'DESCRIPTORS.npz'
 if not descpath.exists():
  temporary=dest/('DESCRIPTORS_%d.npz'%os.getpid());np.savez_compressed(temporary,**descriptor(ds,seed,a,m));os.replace(temporary,descpath)
 neg=m.r.schedule(ds,seed,20);n=len(tr);ps=np.empty(n,np.float32);ns=np.empty(n,np.float32);batch=m.r.cfg(ds)['batch']
 if stores:pred.set_store(stores['train'])
 row,col,_=data.adj_t.coo();allkeys=row*data.num_nodes+col
 for lo in range(0,n,batch):
  hi=min(lo+batch,n);rm=torch.unique(torch.cat((tr[lo:hi,0]*data.num_nodes+tr[lo:hi,1],tr[lo:hi,1]*data.num_nodes+tr[lo:hi,0])))
  ix=torch.searchsorted(rm,allkeys);keep=(ix==len(rm));keep|=rm[ix.clamp(max=len(rm)-1)]!=allkeys
  adj=SparseTensor(row=row[keep],col=col[keep],sparse_sizes=(data.num_nodes,)*2).coalesce()
  # Every occurrence and reverse of every scored training positive is hidden.
  kk=tr[lo:hi,0]*data.num_nodes+tr[lo:hi,1]
  target_positions=torch.searchsorted(allkeys,kk)
  assert bool(torch.equal(allkeys[target_positions],kk)) and not bool(keep[target_positions].any())
  h=model(data.x,adj)
  ps[lo:hi]=predict(h,adj,np.asarray(a['train'])[lo:hi]);ns[lo:hi]=predict(h,adj,neg[lo:hi])
  write(dest/(arm+'_PROGRESS.json'),dict(state='FROZEN_INFERENCE',done=hi,total=n,seconds=time.time()-start,neural_training=0,test_opened=False))
 np.savez_compressed(dest/(arm+'_TRAIN_SCORES.npz'),positive=ps,negative=ns)
 assert m.statehash(model,pred)==before,'Checkpoint parameters changed'
 result=dict(state='COMPLETE',dataset=ds,seed=seed,arm=arm,checkpoint_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
  train_candidates_per_class=n,negative_schedule_epoch=20,training_positive_mask='deterministic original-sized blocks, all duplicate/reverse target arcs removed',
  eval_mode=True,checkpoint_unchanged=True,neural_training_steps=0,seconds=time.time()-start,test_opened=False,
  conditional_probe_limitation='Only CPU probe is cross-fitted; the pretrained host already saw these training labels')
 write(final,result);return result

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--dataset');ap.add_argument('--seed',type=int);ap.add_argument('--arm',choices=['M01','M11']);z=ap.parse_args()
 jobs=json.loads((P/'INFERENCE_JOBS.json').read_text());job=next(j for j in jobs if (j['dataset'],j['seed'],j['arm'])==(z.dataset,z.seed,z.arm))
 try:print(json.dumps(infer(z.dataset,z.seed,z.arm,job)))
 except BaseException:
  write(P/'data'/z.dataset/('seed%d'%z.seed)/(z.arm+'_ERROR.json'),dict(traceback=traceback.format_exc(),neural_training=0,test_opened=False));raise
