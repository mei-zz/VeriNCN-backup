import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ.setdefault(k,'4')
os.environ.setdefault('NUMBA_NUM_THREADS','20')
import ast,argparse,json,sys,time,hashlib,gzip
from pathlib import Path
import numpy as np
import torch
import torch.nn.functional as F
from torch.utils.data import DataLoader
from numba import njit,prange
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;PARENT=ROOT/'PAPER_OGBL_COLLAB_20261019'
sys.path.insert(0,str(PARENT));import runner as collab
# When this script runs as __main__, parent import resolves runner.py from PARENT.
def write(p,d):
 p=Path(p);p.parent.mkdir(exist_ok=True,parents=True);t=p.with_name(p.name+'.tmp-'+str(os.getpid()));t.write_text(json.dumps(d,indent=2,allow_nan=False));os.replace(t,p)
def source_scope():
 sc=dict(torch=torch,F=F,DataLoader=DataLoader)
 for path,names in [(PARENT/'third_party/Link-MoE/gnn_model.py',{'mlp_model'}),(PARENT/'third_party/Link-MoE/main.py',{'mlp_score','train','test_edge'})]:
  tree=ast.parse(path.read_text());nodes=[n for n in tree.body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name in names];assert {n.name for n in nodes}==names;exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),sc)
 return sc
@njit(cache=True,parallel=True)
def structure(ptr,ix,pp):
 out=np.zeros((len(pp),5),np.float32);deg=np.diff(ptr)
 for k in prange(len(pp)):
  u=min(pp[k,0],pp[k,1]);v=max(pp[k,0],pp[k,1]);i=ptr[u];j=ptr[v];end=ptr[u+1];en=ptr[v+1];cn=aa=ra=0.
  while i<end and j<en:
   a=ix[i];b=ix[j]
   if a==b:cn+=1;aa+=1/np.log(deg[a]);ra+=1/deg[a];i+=1;j+=1
   elif a<b:i+=1
   else:j+=1
  vv=ix[ptr[u]:ptr[u+1]];pos=np.searchsorted(vv,v);present=pos<len(vv) and vv[pos]==v
  out[k]=np.array([deg[u]-int(present),deg[v]-int(present),cn,aa,ra],np.float32)
 return out
def prepare():
 if (HERE/'cache/READY.json').is_file():return
 a=collab.inputs();ptr=np.load(PARENT/'cache/ptr.npy');ix=np.load(PARENT/'cache/ix.npy');p=HERE/'cache';p.mkdir(exist_ok=True)
 for split in ['pos','neg']:
  pp=a['valid_'+split];x=a['x'];sf=structure(ptr,ix,pp);feat=np.empty((len(pp),128),np.float32)
  for j in range(0,len(pp),8192):feat[j:j+8192]=x[pp[j:j+8192,0]]*x[pp[j:j+8192,1]]
  np.save(p/(split+'_features.npy'),np.c_[feat,sf]);np.save(p/(split+'_eval_indices.npy'),np.arange(int(len(pp)*.8),len(pp)))
 for seed in range(3):
  for arm in ['NCNC','BUDDY','Proposed']:
   src=PARENT/'results'/arm/('seed%d'%seed)/'validation_epoch20.npz';assert src.is_file()
 write(p/'READY.json',dict(state='COMPLETE',feature_dim=128,struct_dim=5,expert_models=['NCNC20','BUDDY20'],pos_fit=int(len(a['valid_pos'])*.8),neg_fit=int(len(a['valid_neg'])*.8),pos_eval=len(a['valid_pos'])-int(len(a['valid_pos'])*.8),neg_eval=len(a['valid_neg'])-int(len(a['valid_neg'])*.8),new_graph_split=False,test_opened=False))
def scores(seed,arm):
 with np.load(PARENT/'results'/arm/('seed%d'%seed)/'validation_epoch20.npz') as z:return z['positive'].copy(),z['negative'].copy()
def probability_metrics(ps,ns):
 m=collab.metrics(ps,ns);p=np.clip(np.r_[ps,ns].astype(np.float64),1e-15,1-1e-15);y=np.r_[np.ones(len(ps)),np.zeros(len(ns))];m['ce']=float(-(y*np.log(p)+(1-y)*np.log1p(-p)).mean());return m
def run(seed):
 prepare();dest=HERE/'results'/('seed%d'%seed);dest.mkdir(parents=True,exist_ok=True)
 assert not (dest/'result.json').exists(),'EXISTING_RESULT'
 torch.manual_seed(seed);torch.cuda.manual_seed_all(seed);np.random.seed(seed);torch.set_num_threads(4)
 sc=source_scope();fp=np.load(HERE/'cache/pos_features.npy');fn=np.load(HERE/'cache/neg_features.npy');ip=int(len(fp)*.8);ineg=int(len(fn)*.8)
 a=scores(seed,'NCNC');b=scores(seed,'BUDDY');prop=scores(seed,'Proposed');pos=np.stack((a[0],b[0]));neg=np.stack((a[1],b[1]));baselines={}
 for name,(ps,ns) in dict(NCNC=a,BUDDY=b,Proposed=prop,UNIFORM_LOGIT_MEAN=((a[0]+b[0])/2,(a[1]+b[1])/2)).items():baselines[name]=collab.metrics(ps[ip:],ns[ineg:])
 mf=sc['mlp_model'](128,64,64,2,0.).cuda();ms=sc['mlp_model'](5,64,64,2,0.).cuda();gate=sc['mlp_score'](128,64,2,1,0.).cuda()
 torch.manual_seed(seed);torch.cuda.manual_seed_all(seed)
 for m in [mf,ms,gate]:m.reset_parameters()
 opt=torch.optim.Adam([p for m in [mf,ms,gate] for p in m.parameters()],lr=.001,weight_decay=0.)
 trainfp=torch.tensor(fp[:ip],device='cuda');trainfn=torch.tensor(fn[:ineg],device='cuda');trainps=torch.tensor(pos[:,:ip],device='cuda');trainns=torch.tensor(neg[:,:ineg],device='cuda');evfp=torch.tensor(fp[ip:],device='cuda');evfn=torch.tensor(fn[ineg:],device='cuda');evps=torch.tensor(pos[:,ip:],device='cuda');evns=torch.tensor(neg[:,ineg:],device='cuda');hist=[];curve={};start=time.perf_counter();torch.cuda.reset_peak_memory_stats()
 for ep in range(1,801):
  t=time.perf_counter();loss=sc['train'](mf,ms,gate,opt,trainfp,trainfn,trainps,trainns,128,8,device=torch.device('cuda'));assert np.isfinite(loss);hist.append(dict(epoch=ep,loss=float(loss),seconds=time.perf_counter()-t))
  if ep in [200,800]:
   for m in [mf,ms,gate]:m.eval()
   with torch.no_grad():
    ps=sc['test_edge'](mf,ms,gate,evfp,evps,128,16384,device=torch.device('cuda')).flatten().cpu().numpy();ns=sc['test_edge'](mf,ms,gate,evfn,evns,128,16384,device=torch.device('cuda')).flatten().cpu().numpy()
    pw=gate(torch.cat((mf(evfp[:,:128]),ms(evfp[:,128:])),1)).cpu().numpy();nw=gate(torch.cat((mf(evfn[:,:128]),ms(evfn[:,128:])),1)).cpu().numpy()
   assert np.isfinite(ps).all() and np.isfinite(ns).all();curve[str(ep)]=probability_metrics(ps,ns);np.savez_compressed(dest/('calibration_tail_scores_epoch%d.npz'%ep),positive_probability=ps,negative_probability=ns,positive_weights=pw,negative_weights=nw)
   with gzip.open(dest/('epoch%d.pt.gz'%ep),'wb',compresslevel=1) as f:torch.save(dict(feature=mf.state_dict(),structure=ms.state_dict(),gate=gate.state_dict(),epoch=ep,seed=seed),f)
  if ep%10==0:
   write(dest/'progress.json',dict(state='TRAINING',epoch=ep,epochs=800,seed=seed,last_loss=float(loss),seconds=time.perf_counter()-start,test_opened=False));print('LINKMOE_EPOCH',seed,ep,loss,flush=True)
 write(dest/'result.json',dict(state='COMPLETE',model='Link-MoE_NCNC20_BUDDY20_SUBSET',seed=seed,epochs=800,metrics=curve,matched_tail_baselines=baselines,history=hist,seconds=time.perf_counter()-start,parameters=sum(p.numel() for m in [mf,ms,gate] for p in m.parameters()),peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,upstream_objective='pos+10neg',new_graph_split=False,test_opened=False,full_author_expert_roster=False))
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('command',choices=['prepare','train']);ap.add_argument('--seed',type=int,default=0);args=ap.parse_args()
 prepare() if args.command=='prepare' else run(args.seed)
