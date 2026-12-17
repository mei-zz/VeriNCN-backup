"""Bounded clean-ranking preservation experiment. No new inference parameters."""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ.setdefault(k,'3')
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
from pathlib import Path
H=Path(__file__).resolve().parent;os.environ.setdefault('NUMBA_CACHE_DIR',str(H/'numba_cache'))
import sys,json,time,gzip,copy,random,hashlib,argparse,gc
import numpy as np
import torch
from torch.nn import functional as F
from torch_sparse import SparseTensor
import runner52_legacy as r
ARMS=['CLEAN_CONTINUE','AUG_CONTINUE','AUG_POINT_KD','AUG_MARGIN_KD'];EPOCHS=20;TEMP=2.;LAMBDA=.25
def write(p,o):
 p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(o,indent=2));os.replace(tmp,p)
def source(ds,seed):return H/'initial'/ds/('seed%d'%seed)
def load(ds,seed):
 model,pred,opt,data,tr,scope,a,ev,audit,batch,ref=r.make(ds,seed,'CLEAN_CAP')
 cp=source(ds,seed)/'epoch100.pt.gz'
 with gzip.open(cp,'rb') as f:state=torch.load(f,map_location='cuda',weights_only=False)
 assert state['epoch']==100 and state['audit']['arm']=='CLEAN_CAP'
 model.load_state_dict(state['model'],strict=True);pred.load_state_dict(state['predictor'],strict=True)
 for group in opt.param_groups:group['lr']*=.1
 audit=state['audit'];del state
 return model,pred,opt,data,tr,scope,a,ev,audit,batch,ref
def param_hash(model,pred):return r.p.c.statehash(model,pred)
def inputs_hash(a):return {k:r.p.ah(v) for k,v in a.items()}
def negatives20(ds,seed):
 # Exact first20 source rows; avoid importing the unrelated BUDDY feature builder.
 plan=np.load(H.parent/'BUDGET20_20261017/schedules'/ds/('negatives_seed%d.npy'%seed),mmap_mode='r')
 assert len(plan)==20
 for neg in plan:yield np.array(neg)
def make_pair(ds,seed):
 assert torch.__version__=='2.5.1+cu124',('UNMATCHED_RUNTIME',torch.__version__)
 torch.set_num_threads(3);s=load(ds,seed);t=load(ds,seed);tmod,tpred,topt,tdata,*_=t;del topt,t
 for p in list(tmod.parameters())+list(tpred.parameters()):p.requires_grad_(False)
 tmod.eval();tpred.eval();outer,_=r.install(tpred,tdata,ds,seed,'CLEAN_CAP','clean','train',s[8]);assert param_hash(s[0],s[1])==param_hash(tmod,tpred)
 return s,(tmod,tpred,tdata,outer)
def bern_kl(student,teacher):
 p=torch.sigmoid(teacher/TEMP).detach();z=student/TEMP
 return TEMP*TEMP*(F.binary_cross_entropy_with_logits(z,p,reduction='none')+p*F.logsigmoid(teacher/TEMP)+(1-p)*F.logsigmoid(-teacher/TEMP)).mean()
def epoch(s,t,outer,neg,arm,limit=None):
 model,pred,opt,data,tr,scope,a,ev,audit,batch,ref=s;tmod,tpred,tdata,touter=t
 model.train();pred.train();negative=torch.as_tensor(neg.T.copy(),device=tr.device);n=data.num_nodes;okey=r.canonical(outer,n);tkey=r.canonical(touter,n)
 rows=[];perms=[];tg=0.;count=0
 for i,perm in enumerate(scope['PermIterator'](tr.device,len(tr),batch)):
  if limit is not None and i>=limit:break
  opt.zero_grad();bk=r.canonical(tr[perm].T,n);visible=outer[:,~torch.isin(okey,bk)];assert not torch.isin(r.canonical(visible,n),bk).any()
  adj=SparseTensor.from_edge_index(visible,sparse_sizes=(n,n)).to_symmetric();h=model(data.x,adj)
  ps=pred.multidomainforward(h,adj,tr[perm].T,cndropprobs=[]);ns=pred.multidomainforward(h,adj,negative[:,perm],cndropprobs=[])
  bce=-F.logsigmoid(ps).mean()-F.logsigmoid(-ns).mean();kd=torch.zeros((),device=ps.device)
  if arm in ['AUG_POINT_KD','AUG_MARGIN_KD']:
   saved=r.rng_state();ta=touter[:,~torch.isin(tkey,bk)];assert not torch.isin(r.canonical(ta,n),bk).any()
   tadj=SparseTensor.from_edge_index(ta,sparse_sizes=(n,n)).to_symmetric();tstart=time.perf_counter()
   with torch.no_grad():
    th=tmod(tdata.x,tadj);pt=tpred.multidomainforward(th,tadj,tr[perm].T,cndropprobs=[]);nt=tpred.multidomainforward(th,tadj,negative[:,perm],cndropprobs=[])
   r.restore(saved);tg+=time.perf_counter()-tstart
   kd=.5*(bern_kl(ps,pt)+bern_kl(ns,nt)) if arm=='AUG_POINT_KD' else bern_kl(ps-ns,pt-nt)
   assert torch.isfinite(kd) and float(kd)>=-1e-5
  loss=bce+LAMBDA*kd;assert torch.isfinite(loss);loss.backward()
  grads=[p.grad for group in opt.param_groups for p in group['params'] if p.grad is not None]
  assert grads and all(torch.isfinite(g).all() for g in grads)
  opt.step();rows.append([float(loss),float(bce),float(kd)]);perms.append(perm.detach().cpu().numpy());count+=1
 assert count==(len(tr)//batch if limit is None else min(limit,len(tr)//batch));assert all(p.grad is None for p in list(tmod.parameters())+list(tpred.parameters()))
 means=np.array(rows).mean(0);return dict(loss=float(means[0]),bce=float(means[1]),kd=float(means[2]),steps=count,permutation_hash=r.p.ah(np.concatenate(perms)),teacher_enqueue_seconds=tg,outer_graph_hash=r.p.ah(outer.cpu().numpy()))
def evaluate(s,ds,seed):
 model,pred,opt,data,tr,scope,a,ev,audit,batch,ref=s
 saved=r.rng_state();r.install(pred,data,ds,seed,'CLEAN_CAP','clean','valid',audit);model.eval();pred.eval()
 with torch.no_grad():_,ps,ns=ev.evaluate(model,pred,data,a)
 r.restore(saved);assert ps.shape==(len(a['valid_pos']),) and ns.shape==a['valid_neg'].shape[:-1]
 with np.load(source(ds,seed)/'clean_scores.npz') as z:oldp=z['positive'].copy();oldn=z['negative'].copy()
 threshold=r.e.metrics.fit_clean_threshold(oldp,oldn)
 return ps,ns,r.e.metrics.compute_metrics(ps,ns,fixed_threshold=threshold,clean_reference=(oldp,oldn))
def preflight(ds,seed):
 out=H/'preflight'/ds/('seed%d.json'%seed)
 if out.exists():assert json.loads(out.read_text())['state']=='PASS';return
 start=time.perf_counter();s,t=make_pair(ds,seed);before=param_hash(s[0],s[1]);frozen=param_hash(t[0],t[1]);ps,ns,m=evaluate(s,ds,seed)
 with np.load(source(ds,seed)/'clean_scores.npz') as z:err=max(float(np.abs(ps-z['positive']).max()),float(np.abs(ns-z['negative']).max()))
 assert err<=2e-5,('SOURCE_CHECKPOINT_REPLAY',err)
 assert before==param_hash(s[0],s[1]);teacher_zero=abs(float(bern_kl(torch.tensor([-.5,0.,1.],device='cuda'),torch.tensor([-.5,0.,1.],device='cuda'))));assert teacher_zero<1e-6
 # Verify complete first20 candidate schedules in all three precomputed views.
 a=s[6];ref=s[-1];negatives=list(negatives20(ds,seed));n=len(a['x']);pos=np.sort(a['train'],axis=1);poskeys=pos[:,0]*n+pos[:,1]
 for view in r.training_views():
  with r.load_cache(ds,view,'train') as z:
   keys=z['keys'];assert np.isin(poskeys,keys).all()
   for ep,neg in enumerate(negatives):
    assert r.p.ah(neg)==ref['trace'][ep]['negative_hash'];ng=np.sort(neg[:len(pos)],axis=1);assert np.isin(ng[:,0]*n+ng[:,1],keys).all()
 outer,_=r.install(s[1],s[3],ds,seed,'CLEAN_CAP','clean','train',s[8]);state=[copy.deepcopy(x.state_dict()) for x in s[:3]];rng=r.rng_state()
 # Replay one historical BCE update exactly, then test each loss from same state.
 loss,trace=r.train_epoch(s[0],s[1],s[3],s[4],outer,negatives[0],s[2],s[9],s[5],limit=1);after=[copy.deepcopy(s[i].state_dict()) for i in [0,1]]
 for x,z in zip(s[:3],state):x.load_state_dict(z)
 r.restore(rng);test=epoch(s,t,outer,negatives[0],'CLEAN_CONTINUE',limit=1)
 errors=[max(float((s[i].state_dict()[k]-v).abs().max()) for k,v in st.items()) for i,st in enumerate(after)]
 assert max(errors)<2e-6 and abs(loss-test['loss'])<2e-6 and trace['permutation_hash']==test['permutation_hash']
 kdchecks={}
 for arm in ['AUG_POINT_KD','AUG_MARGIN_KD']:
  for x,z in zip(s[:3],state):x.load_state_dict(z)
  r.restore(rng);outer,_=r.install(s[1],s[3],ds,seed,'CLEAN_CAP','drop20_seed0','train',s[8]);r.restore(rng);kdchecks[arm]=epoch(s,t,outer,negatives[0],arm,limit=1)
 assert frozen==param_hash(t[0],t[1])
 # Nonzero trained predictor must remain symmetric at inference.
 r.install(s[1],s[3],ds,seed,'CLEAN_CAP','clean','valid',s[8]);s[0].eval();s[1].eval()
 with torch.no_grad():
  edge=torch.as_tensor(a['valid_pos'][:32].T.copy(),device='cuda');h=s[0](s[3].x,s[3].adj_t);sym=float((s[1](h,s[3].adj_t,edge)-s[1](h,s[3].adj_t,edge.flip(0))).abs().max())
 assert sym<2e-5
 peak=torch.cuda.max_memory_allocated()/2**20;total=torch.cuda.get_device_properties(0).total_memory/2**20;assert peak<.8*total
 write(out,dict(state='PASS',source_replay_max_error=err,one_update_param_errors=errors,bce_loss_error=abs(loss-test['loss']),kd_zero_error=teacher_zero,kd_checks=kdchecks,teacher_unchanged=True,target_mask=True,cache_candidates_complete=True,symmetry_error=sym,peak_gpu_mib=peak,hardware=torch.cuda.get_device_name(0),torch=torch.__version__,seconds=time.perf_counter()-start,input_hashes=inputs_hash(a),source_checkpoint_sha256=hashlib.sha256((source(ds,seed)/'epoch100.pt.gz').read_bytes()).hexdigest(),test_opened=False))
def run(ds,seed,arm):
 dest=H/'results'/ds/('seed%d'%seed)/arm
 if (dest/'result.json').exists():assert json.loads((dest/'result.json').read_text())['state']=='COMPLETE';return
 assert json.loads((H/'preflight'/ds/('seed%d.json'%seed)).read_text())['state']=='PASS'
 s,t=make_pair(ds,seed);initial=param_hash(s[0],s[1]);teacher_hash=param_hash(t[0],t[1]);random.seed(20261060+seed);np.random.seed(20261060+seed);torch.manual_seed(20261060+seed);torch.cuda.manual_seed_all(20261060+seed)
 torch.cuda.reset_peak_memory_stats();start=time.perf_counter();history=[];dest.mkdir(parents=True,exist_ok=True)
 for ep,neg in enumerate(negatives20(ds,seed),1):
  if ep>EPOCHS:break
  assert r.p.ah(neg)==s[-1]['trace'][ep-1]['negative_hash'];view='clean' if arm=='CLEAN_CONTINUE' else r.training_views()[(ep-1)%3]
  saved=r.rng_state();outer,_=r.install(s[1],s[3],ds,seed,'CLEAN_CAP',view,'train',s[8]);r.restore(saved);t0=time.perf_counter();trace=epoch(s,t,outer,neg,arm);torch.cuda.synchronize()
  row=dict(epoch=ep,cumulative_epochs=100+ep,view=view,negative_schedule_epoch=ep,negative_hash=r.p.ah(neg),seconds=time.perf_counter()-t0,**trace);history.append(row)
  write(dest/'progress.json',dict(state='TRAINING',dataset=ds,seed=seed,arm=arm,epoch=ep,epochs=EPOCHS,elapsed_seconds=time.perf_counter()-start,loss=row['loss'],test_opened=False));write(dest/'training_history.json',history);print('RANK60',ds,seed,arm,ep,row['loss'],row['kd'],flush=True)
 assert len(history)==EPOCHS and teacher_hash==param_hash(t[0],t[1]);train_seconds=time.perf_counter()-start
 with gzip.open(dest/'epoch120.pt.gz','wb') as f:torch.save(dict(epoch=120,new_epochs=20,model=s[0].state_dict(),predictor=s[1].state_dict(),optimizer=s[2].state_dict(),arm=arm,initial_hash=initial),f)
 ps,ns,m=evaluate(s,ds,seed);np.savez_compressed(dest/'validation_scores.npz',positive=ps,negative=ns)
 write(dest/'result.json',dict(state='COMPLETE',dataset=ds,seed=seed,arm=arm,metrics=m,new_epochs=20,cumulative_epochs=120,initial_hash=initial,teacher_hash=teacher_hash,teacher_unchanged=True,source='CLEAN_CAP100 same paired seed',input_hashes=inputs_hash(s[6]),training_seconds=train_seconds,total_seconds=time.perf_counter()-start,peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,hardware=torch.cuda.get_device_name(0),torch=torch.__version__,model_parameters=sum(x.numel() for x in s[0].parameters())+sum(x.numel() for x in s[1].parameters()),new_inference_parameters=0,teacher_extra_cost=sum(x['teacher_enqueue_seconds'] for x in history),teacher_time_scope='CPU enqueue wall; asynchronous GPU so not pure GPU seconds',test_opened=False))
 write(dest/'progress.json',dict(state='COMPLETE',epoch=20,test_opened=False))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('command',choices=['preflight','train']);ap.add_argument('--dataset',required=True,choices=['cora','pubmed']);ap.add_argument('--seed',required=True,type=int);ap.add_argument('--arm',choices=ARMS,default='CLEAN_CONTINUE');z=ap.parse_args();preflight(z.dataset,z.seed) if z.command=='preflight' else run(z.dataset,z.seed,z.arm)
