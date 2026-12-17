"""Actor external transfer: frozen Cora NCNC recipe, count/COS references only."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ.setdefault(k,'2')
os.environ.setdefault('NUMBA_NUM_THREADS','8');os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
from pathlib import Path
import argparse,copy,hashlib,importlib.util,json,random,sys,time,traceback
import numpy as np
from features_backend import prepare,keypairs
TASK=Path(__file__).resolve().parent;ROOT=TASK.parent
sys.path.insert(0,str(ROOT));ARMS=('M0','COS','COUNT','COUNT_COS')
def ah(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def write(p,j):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);q=p.with_suffix(p.suffix+'.tmp');q.write_text(json.dumps(j,indent=2,allow_nan=False));os.replace(q,p)
def inputs(ds='actor',test=False):
 assert ds=='actor' and not test,'ONLY_ACTOR_DISCOVERY_ALLOWED'
 with np.load(TASK/'common_inputs/actor.npz',allow_pickle=False) as z:
  assert set(z.files)=={'x','train','valid_pos','valid_neg'}
  return {k:z[k].copy() for k in z.files}
def statehash(*mods):
 h=hashlib.sha256()
 for m in mods:
  for k,v in m.state_dict().items():h.update(k.encode());h.update(v.detach().cpu().contiguous().numpy().tobytes())
 return h.hexdigest()
def runtime():
 path=ROOT/'HYPERGRAPH_RESEARCH/R_HSPE_STRONG_BACKBONE_V17_4/scripts/strong174.py'
 spec=importlib.util.spec_from_file_location('actor_frozen174',path);s=importlib.util.module_from_spec(spec);spec.loader.exec_module(s)
 # C0 avoids every historical feature/data branch; callback reads only4 allowlisted keys.
 s.input_data=inputs;s.b.NCFG['actor']=copy.deepcopy(s.b.NCFG['cora']);return s
def metrics(p,n):
 from sklearn.metrics import roc_auc_score
 r=1+((n>=p[:,None]).sum(1)+(n>p[:,None]).sum(1))/2;s=np.r_[p,n.ravel()].astype(np.float64);y=np.r_[np.ones(len(p)),np.zeros(n.size)]
 return dict(mrr=float((1/r).mean()),hits10=float((r<=10).mean()),hits20=float((r<=20).mean()),ce=float((np.logaddexp(0,s)-y*s).mean()),auc=float(roc_auc_score(y,s)))
def train(seed,arm):
 assert seed in (0,1,2) and arm in ARMS
 dest=TASK/f'runtime/training/seed_{seed}/{arm}';dest.mkdir(parents=True,exist_ok=True)
 if (dest/'result.json').exists():return json.loads((dest/'result.json').read_text())
 assert (TASK/'runtime/features/READY.json').exists(),'PREPARE_FIRST'
 s=runtime();torch=s.torch;nn=torch.nn;torch.set_num_threads(2)
 torch.use_deterministic_algorithms(True);torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
 model,base,_,_,data,tr,scope,a,initial=s.make_models('actor',seed,'C0');cfg=s.b.NCFG['actor'];baseparams=sum(q.numel() for m in (model,base) for q in m.parameters())
 n=len(a['x']);features=TASK/'runtime/features';norm=json.loads((features/f'norm_seed{seed}.json').read_text());keys=torch.as_tensor(np.load(features/'keys.npy'),device='cuda')
 raw=np.c_[np.log1p(np.load(features/'counts.npy').astype(np.float64)),np.load(features/'cosine.npy').astype(np.float64)];z=torch.as_tensor(((raw-norm['mean'])/norm['std']).astype(np.float32),device='cuda');del raw
 class Residual(nn.Module):
  def __init__(self):
   super().__init__();self.base=base;self.count=arm in ('COUNT','COUNT_COS');self.cos=arm in ('COS','COUNT_COS')
   if self.count:
    with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
     torch.manual_seed(350200+seed);self.encoder1=nn.Linear(2,16).cuda();self.encoder2=nn.Linear(16,8).cuda();self.counthead=nn.Linear(18,1).cuda()
    nn.init.zeros_(self.counthead.weight);nn.init.zeros_(self.counthead.bias)
   if self.cos:
    with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
     torch.manual_seed(350100+seed);self.coshead=nn.Sequential(nn.Linear(2,8),nn.ReLU(),nn.Linear(8,1)).cuda()
    nn.init.zeros_(self.coshead[2].weight);nn.init.zeros_(self.coshead[2].bias)
  def setalpha(self,alpha):return self.base.setalpha(alpha)
  def delta(self,edge):
   u=edge[0];v=edge[1];k=torch.minimum(u,v)*n+torch.maximum(u,v);idx=torch.searchsorted(keys,k)
   assert torch.all(idx<len(keys)) and torch.equal(keys[idx],k),'MISSING_FEATURE_KEYS'
   f=z[idx];delta=torch.zeros((len(idx),1),device=f.device)
   if self.count:
    c=f[:,:2];h=torch.relu(self.encoder2(torch.relu(self.encoder1(c))));delta=delta+self.counthead(torch.cat((h,h,c),1))
   if self.cos:delta=delta+self.coshead(f[:,2:3].expand(-1,2))
   return delta
  def forward(self,x,adj,edge,*args,**kw):
   q=self.base(x,adj,edge,*args,**kw);return q+self.delta(edge).reshape((-1,)+(1,)*(q.ndim-1))
  def multidomainforward(self,x,adj,edge,*args,**kw):
   q=self.base.multidomainforward(x,adj,edge,*args,**kw);return q+self.delta(edge).reshape((-1,)+(1,)*(q.ndim-1))
 pred=base if arm=='M0' else Residual();fullinit=statehash(model,pred);added=sum(q.numel() for m in (model,pred) for q in m.parameters())-baseparams
 assert added=={'M0':0,'COS':33,'COUNT':203,'COUNT_COS':236}[arm]
 opt=torch.optim.Adam([{'params':model.parameters(),'lr':cfg['gnnlr']},{'params':pred.parameters(),'lr':cfg['prelr']}])
 ng=np.load(TASK/f'common_inputs/negatives_seed{seed}.npy',mmap_mode='r');assert ng.shape==(100,len(tr),2)
 hard=np.load(TASK/'common_inputs/hard_neg.npy');assert hard.shape[0]==len(a['valid_pos'])
 ctx={};iterator=scope['PermIterator']
 def fixed_negative(*args,**kw):
  q=np.asarray(ng[ctx['epoch']-1]);ctx['negative_hash']=ah(q);return torch.as_tensor(q.T.copy(),device=tr.device,dtype=torch.long)
 def fixed_iterator(*args,**kw):
  it=iterator(*args,**kw);ctx['permutation_hash']=ah(it.idx.cpu().numpy());return it
 scope['negative_sampling']=fixed_negative;scope['PermIterator']=fixed_iterator
 def evaluate(negative):
  model.eval();pred.eval()
  with torch.no_grad():
   h=model(data.x,data.adj_t)
   def score(e):
    return np.concatenate([pred(h,data.adj_t,torch.as_tensor(e[i:i+512].T.copy(),device='cuda',dtype=torch.long)).flatten().cpu().numpy() for i in range(0,len(e),512)])
   p=score(a['valid_pos']);v=score(negative.reshape(-1,2)).reshape(negative.shape[:2]);return metrics(p,v),p,v
 started=time.time();curve={};trace=[];history=[];best=-float('inf');torch.cuda.reset_peak_memory_stats()
 try:
  for ep in range(1,101):
   ctx['epoch']=ep;t=time.time();loss=scope['train'](model,pred,data,{'train':{'edge':tr}},opt,cfg['batch'],True,[],None);assert np.isfinite(loss)
   trace.append(dict(epoch=ep,negative_hash=ctx['negative_hash'],permutation_hash=ctx['permutation_hash'],cpu_rng_hash=ah(torch.get_rng_state().numpy()),cuda_rng_hash=ah(torch.cuda.get_rng_state().cpu().numpy())))
   row=dict(epoch=ep,loss=float(loss),train_seconds=time.time()-t)
   if ep%5==0:
    py=random.getstate();ns=np.random.get_state();cpu=torch.get_rng_state();gpu=torch.cuda.get_rng_state()
    curve[str(ep)]={}
    for label,negative in [('uniform',a['valid_neg']),('hard',hard)]:
     met,ps,neg=evaluate(negative);curve[str(ep)][label]=met;np.savez_compressed(dest/f'{label}_epoch{ep}.npz',positive=ps,negative=neg)
    if curve[str(ep)]['hard']['mrr']>best:
     best=curve[str(ep)]['hard']['mrr'];bestrow={'epoch':ep,'metrics':curve[str(ep)],'selection':'observed development hard MRR; exploratory'}
     torch.save(dict(epoch=ep,model=model.state_dict(),predictor=pred.state_dict()),dest/'best_hard_development.pt')
    random.setstate(py);np.random.set_state(ns);torch.set_rng_state(cpu);torch.cuda.set_rng_state(gpu);row['validation']=curve[str(ep)]
   history.append(row);write(dest/'progress.json',dict(state='RUNNING',dataset='actor',seed=seed,arm=arm,**row,test_opened=False,sealed_opened=False));print('ACTOR',seed,arm,ep,float(loss),flush=True)
  torch.save(dict(epoch=100,model=model.state_dict(),predictor=pred.state_dict()),dest/'final100.pt')
  result=dict(state='COMPLETE',dataset='actor',seed=seed,arm=arm,epochs=100,curve=curve,validation=curve['100'],best_hard_development=bestrow,history=history,trace=trace,base_initial_hash=initial,full_initial_hash=fullinit,base_parameters=baseparams,added_parameters=added,input_hashes={k:ah(v) for k,v in a.items()},hard_negative_hash=ah(hard),configuration=cfg,recipe='Cora frozen NCNC recipe transferred unchanged; not Actor tuned',target_masking='official NCNC batch propagation masking; count statistic physically masks each own candidate edge',normalization=norm,wall_seconds=time.time()-started,peak_gpu_mb=torch.cuda.max_memory_allocated()/2**20,source_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path(__file__),TASK/'features_backend.py']},test_opened=False,sealed_opened=False)
  write(dest/'result.json',result);write(dest/'progress.json',dict(state='COMPLETE',epoch=100,test_opened=False));return result
 except BaseException:
  write(dest/'progress.json',dict(state='FAILED',traceback=traceback.format_exc(),test_opened=False));raise
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('command',choices=['prepare','train']);p.add_argument('--seed',type=int,choices=[0,1,2],default=0);p.add_argument('--arm',choices=ARMS,default='M0');args=p.parse_args()
 print(json.dumps(prepare(TASK) if args.command=='prepare' else train(args.seed,args.arm)),flush=True)
