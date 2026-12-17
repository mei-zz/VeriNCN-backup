"""Train-only, canonical-candidate-cross-fitted geometric response residuals."""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ.setdefault(k,'3')
import sys,json,argparse,importlib.util,time
from pathlib import Path
import numpy as np
import torch
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sp=importlib.util.spec_from_file_location('resid54_parent',ROOT/'L3_RESP_SET_CORA_PUBMED100_20261022/runner.py');q=importlib.util.module_from_spec(sp);sys.modules[sp.name]=q;sp.loader.exec_module(q)
p=q.p
ALPHA=1e-3;FOLDS=5

def geometry(v):return np.c_[v[:,6:8],v[:,2:6]].astype(np.float64)

def moments(z,y,w):
 x=np.c_[np.ones(len(z)),z]
 return x.T@(x*w[:,None]),x.T@(y*w[:,None]),float(w.sum())

def solve(m):
 xx,xy,total=m;mu=xx[0,1:]/total;sd=np.sqrt(np.maximum(np.diag(xx)[1:]/total-mu*mu,0)).clip(min=1e-8)
 # Solve in weighted train-standardized coordinates; intercept unpenalized.
 T=np.eye(7);T[0,1:]=-mu/sd;T[1:,1:]=np.diag(1/sd)
 penalty=np.diag([0]+[ALPHA]*6)
 coef=T@np.linalg.solve(T.T@xx@T/total+penalty,T.T@xy/total)
 return coef

def predict(z,coef):return coef[0]+z@coef[1:]

def permutation(resid,off,du,common,seed):
 out=resid.copy();rng=np.random.default_rng(20261054+seed)
 for i in range(len(du)):
  for a,b in [(off[i],off[i]+du[i]),(off[i]+du[i],off[i+1])]:
   for role in [False,True]:
    idx=np.flatnonzero(common[a:b]==role)+a
    if len(idx)>1:out[idx]=resid[rng.permutation(idx)]
 return out

def prepare(ds):
 dest=HERE/ds/'cache';dest.mkdir(parents=True,exist_ok=True)
 if (dest/'READY.json').exists():return
 start=time.perf_counter();source=ROOT/'L3_RESP_SET_CORA_PUBMED100_20261022'/ds/'cache'
 p.write(dest/'progress.json',dict(stage='SOURCE_EVENTS',dataset=ds,test_opened=False))
 if not (source/'READY.json').exists():q.prepare(ds)
 a=p.l.joint().f.inputs('FINAL',ds);n=a['x'].shape[0]
 with np.load(p.l.joint().lm.DATA/ds/'train_features.npz') as zz:frequency=zz['frequency'][:,:3].copy();fk=zz['keys'].copy()
 with np.load(source/'train.npz') as zz:tr={k:zz[k].copy() for k in ['keys','offset','du','values']}
 assert np.array_equal(fk,tr['keys'])
 keys=tr['keys'].astype(np.int64);u=keys//n;v=keys%n;canonical=np.minimum(u,v)*n+np.maximum(u,v)
 folds=((canonical.astype(np.uint64)*np.uint64(11400714819323198485))>>np.uint64(32))%np.uint64(FOLDS)
 length=np.diff(tr['offset']);ef=np.repeat(folds,length);z=geometry(tr['values']);y=tr['values'][:,:2].astype(np.float64)
 report={};norms={}
 for seed in range(3):
  p.write(dest/'progress.json',dict(stage='RIDGE_CROSS_FIT',dataset=ds,seed=seed,events=len(y),seconds=time.perf_counter()-start,test_opened=False))
  w=np.repeat(frequency[:,seed].astype(np.float64),length);ms=[moments(z[ef==f],y[ef==f],w[ef==f]) for f in range(FOLDS)]
  total=tuple(sum(x[k] for x in ms) for k in range(3));resid=np.empty_like(y);coefs=[]
  for f in range(FOLDS):
   coef=solve(tuple(total[k]-ms[f][k] for k in range(3)));coefs.append(coef.tolist());ix=ef==f;resid[ix]=y[ix]-predict(z[ix],coef)
  coef=solve(total);norms[str(seed)]={};report[str(seed)]={'fold_coefs':coefs,'full_train_coef':coef.tolist(),'fold_candidate_counts':[int((folds==f).sum()) for f in range(FOLDS)],'splits':{}}
  for split in ['train','valid']:
   p.write(dest/'progress.json',dict(stage='RESIDUAL_CACHE',dataset=ds,seed=seed,split=split,seconds=time.perf_counter()-start,test_opened=False))
   if split=='train':d=tr;r=resid
   else:
    with np.load(source/'valid.npz') as zz:d={k:zz[k].copy() for k in ['keys','offset','du','values']}
    r=d['values'][:,:2].astype(np.float64)-predict(geometry(d['values']),coef)
   perm=permutation(r,d['offset'],d['du'],d['values'][:,4]>0,seed)
   changed=np.any(np.abs(perm-r)>1e-10,axis=1)
   report[str(seed)]['splits'][split]={'events':len(r),'response_std':np.std(d['values'][:,:2],axis=0).tolist(),'residual_std':np.std(r,axis=0).tolist(),'nonzero_fraction':np.mean(np.abs(r)>1e-10,axis=0).tolist(),'perm_changed_fraction':float(changed.mean()),'finite':bool(np.isfinite(r).all())}
   assert np.isfinite(r).all() and np.std(r,axis=0).min()>1e-8
   assert changed.mean()>.01,'Role-preserving permutation has insufficient change'
   for arm,rr in [('RESID_RESP',r),('RESID_PERM',perm)]:
    values=np.c_[rr,d['values'][:,2:6]].astype(np.float32)
    if arm=='RESID_RESP':np.savez_compressed(dest/(split+'_residual_seed%d.npz'%seed),residual=rr.astype(np.float32))
    if split=='train':
     vv=values.astype(np.float64);mu=(vv*w[:,None]).sum(0)/w.sum();sd=np.sqrt(np.maximum((vv*vv*w[:,None]).sum(0)/w.sum()-mu*mu,0)).clip(min=1e-8)
     norms[str(seed)][arm]={'mean':mu.tolist(),'std':sd.tolist()}
 p.write(dest/'norms.json',norms);p.write(dest/'PRECHECK.json',dict(state='PASS',per_seed=report,canonical_keys_hash=p.ah(canonical),folds_hash=p.ah(folds),test_opened=False))
 p.write(dest/'READY.json',dict(state='COMPLETE',seconds=time.perf_counter()-start,test_opened=False,source=str(source),ridge_alpha=ALPHA,folds=FOLDS,geometry=['cross_cos','own_cos','log_endpoint_degree','log_witness_degree','common','consistency'],normalization='train occurrence frequency weighted; OOF train residual; full-train g validation residual'))

class Cache(q.Cache):
 def __init__(self,split,seed,arm,store):
  source=ROOT/'L3_RESP_SET_CORA_PUBMED100_20261022'/p.DS/'cache'
  with np.load(ROOT/'L3_RESP_SET_CORA_PUBMED100_20261022'/p.DS/'cache'/(split+'.npz')) as z:
   assert np.array_equal(z['keys'],store.keys.cpu().numpy());off=z['offset'];du=z['du'];v=q.features(z['values'],arm).astype(np.float64);self.off=torch.as_tensor(off,device='cuda');self.du=torch.as_tensor(du.astype(np.int64),device='cuda');self.common=torch.as_tensor(v[:,4]>0,device='cuda')
  if arm in ['RESID_RESP','RESID_PERM']:
   with np.load(p.HERE/'cache'/(split+'_residual_seed%d.npz'%seed)) as z:r=z['residual'].astype(np.float64)
   if arm=='RESID_PERM':r=permutation(r,off,du,v[:,4]>0,seed)
   v[:,:2]=r;normpath=p.HERE/'cache/norms.json'
  else:normpath=source/'norms.json'
  norm=json.loads(normpath.read_text())[str(seed)][arm];self.v=torch.as_tensor(((v-norm['mean'])/norm['std']).astype(np.float32),device='cuda')

def main():
 ap=argparse.ArgumentParser();ap.add_argument('command',choices=['prepare','smoke','train']);ap.add_argument('--dataset',choices=['cora','pubmed'],required=True);ap.add_argument('--arm',choices=['RESP_SET','RAW_SET','RESID_RESP','RESID_PERM'],default='RESID_RESP');ap.add_argument('--seed',type=int,default=0);a=ap.parse_args()
 p.DS=a.dataset;p.HERE=HERE/a.dataset;p.HERE.mkdir(exist_ok=True);p.Cache=Cache;p.Wrapper=q.Wrapper
 if a.command=='prepare':prepare(a.dataset)
 else:p.train(a.seed,a.arm,a.command=='smoke')
if __name__=='__main__':main()
