import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ.setdefault(k,'3')
os.environ.setdefault('NUMBA_NUM_THREADS','8');os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import sys,importlib.util,json,time,argparse,gc
from pathlib import Path
import numpy as np
import torch
import member_ops
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(ROOT/'L3_RESPONSE_ROLE_COALITION100_20261022'))
sp=importlib.util.spec_from_file_location('role46_frozen',ROOT/'L3_RESPONSE_ROLE_COALITION100_20261022/runner.py');r=importlib.util.module_from_spec(sp);sys.modules[sp.name]=r;sp.loader.exec_module(r)
p=r.p;q=r.q;ARMS=['MEMBER_K','MEMBER_PERM','SAME_ROLE_SIZE','REMAINDER_COS'];COLS={a:slice(i*2,i*2+2) for i,a in enumerate(ARMS)}

def prepare(ds):
 dest=HERE/ds/'cache';dest.mkdir(parents=True,exist_ok=True)
 if (dest/'READY.json').exists():return
 a=p.l.joint().f.inputs('FINAL',ds);g=p.l.buddy().graph(a);x=a['x'].astype(np.float64);x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12);sums=g.dot(x);norms={str(s):{} for s in range(3)};stats={};start=time.perf_counter()
 for split in ['train','valid']:
  with np.load(ROOT/'L3_RESP_SET_CORA_PUBMED100_20261022'/ds/'cache'/(split+'.npz')) as z:keys=z['keys'];off=z['offset'];du=z['du'];values=z['values']
  out,info=member_ops.build(g.indptr,g.indices,x,keys,off,du,values,sums,len(x));assert np.isfinite(out).all()
  lengths=np.diff(off);event_change=(np.abs(out[:,:2]-out[:,2:4]).max(1)>1e-7);cs=np.r_[0,np.cumsum(event_change)]
  stats[split]=dict(candidates=len(keys),events=len(values),proper_ge3_candidate_fraction=float((info[:,0]>0).mean()),proper_ge3_events=int(info[:,1].sum()),near_zero_remainder_events=int(info[:,2].sum()),role2_fallback_events=int(info[:,3].sum()),permutation_changed_candidate_fraction=float(((cs[off[1:]]-cs[off[:-1]])>0).mean()),permutation_changed_event_fraction=float(event_change.mean()),keys_hash=p.ah(keys),features_hash=p.ah(out))
  np.savez_compressed(dest/(split+'.npz'),keys=keys,values=out,info=info)
  if split=='train':
   with np.load(p.l.joint().lm.DATA/ds/'train_features.npz') as z:freq=z['frequency'][:,:3].copy()
   base_norm=json.loads((ROOT/'L3_RESP_SET_CORA_PUBMED100_20261022'/ds/'cache/norms.json').read_text());moment_error=0.
   for seed in range(3):
    weights=np.repeat(freq[:,seed].astype(np.float64),lengths);total=weights.sum();mom={}
    for arm in ARMS:
     v=out[:,COLS[arm]].astype(np.float64);mu=(v*weights[:,None]).sum(0)/total;second=(v*v*weights[:,None]).sum(0)/total;sd=np.sqrt(np.maximum(second-mu*mu,0)).clip(min=1e-8);mom[arm]=(mu,second)
     norms[str(seed)][arm]=dict(mean=base_norm[str(seed)]['RESP_SET']['mean']+mu.tolist(),std=base_norm[str(seed)]['RESP_SET']['std']+sd.tolist(),raw_zero_normalized=(-mu/sd).tolist())
    moment_error=max(moment_error,float(np.abs(mom['MEMBER_K'][0]-mom['MEMBER_PERM'][0]).max()),float(np.abs(mom['MEMBER_K'][1]-mom['MEMBER_PERM'][1]).max()))
    assert moment_error<1e-9;norms[str(seed)]['MEMBER_PERM']=dict(norms[str(seed)]['MEMBER_K'])
   stats[split]['permutation_weighted_moment_max_error']=moment_error
   # Small real training-only power sample; preserve order/counts and common mask.
   eligible=np.flatnonzero((info[:,0]>0)&(freq.sum(1)>0));sel=eligible[np.linspace(0,len(eligible)-1,min(512,len(eligible))).astype(int)];idx=np.concatenate([np.arange(off[i],off[i+1]) for i in sel])
   np.savez_compressed(dest/'POWER_SAMPLE.npz',original=values[idx],context=out[idx,:4],lengths=lengths[sel],du=du[sel])
  p.write(dest/'progress.json',dict(split=split,state='COMPLETE',seconds=time.perf_counter()-start,test_opened=False));del out,values;gc.collect()
 p.write(dest/'norms.json',norms);p.write(dest/'READY.json',dict(state='PASS',seconds=time.perf_counter()-start,statistics=stats,test_opened=False,labels_used_for_design=False))

class Cache(q.Cache):
 def __init__(self,split,seed,arm,store):
  with np.load(ROOT/'L3_RESP_SET_CORA_PUBMED100_20261022'/p.DS/'cache'/(split+'.npz')) as z:
   assert np.array_equal(z['keys'],store.keys.cpu().numpy());self.off=torch.as_tensor(z['offset'],device='cuda');self.du=torch.as_tensor(z['du'].astype(np.int64),device='cuda');orig=z['values'];self.common=torch.as_tensor(orig[:,4]>0,device='cuda');orig=orig[:,:6].copy()
  with np.load(HERE/p.DS/'cache'/(split+'.npz')) as z:assert np.array_equal(z['keys'],store.keys.cpu().numpy());extra=z['values'][:,COLS[arm]].copy()
  v=np.c_[orig,extra].astype(np.float64);n=json.loads((HERE/p.DS/'cache/norms.json').read_text())[str(seed)][arm];self.v=torch.as_tensor(((v-n['mean'])/n['std']).astype(np.float32),device='cuda')

def power(ds):
 with np.load(HERE/ds/'cache/POWER_SAMPLE.npz') as z:orig=z['original'];v=z['context'];length=z['lengths'];du=z['du']
 norm=json.loads((HERE/ds/'cache/norms.json').read_text())['0']['MEMBER_K'];bid=np.repeat(np.arange(len(length)),length);local=np.arange(len(bid))-np.repeat(np.r_[0,np.cumsum(length)[:-1]],length);endpoint=bid*2+(local>=du[bid]);counts=np.c_[du,length-du].ravel()
 b=dict(B=len(length),common=torch.as_tensor(orig[:,4]>0,device='cuda'),batch=torch.as_tensor(bid,device='cuda'),endpoint=torch.as_tensor(endpoint,device='cuda'),counts=torch.as_tensor(counts,device='cuda'))
 with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
  head=r.Head(0).cuda();torch.manual_seed(20261092)
  with torch.no_grad():
   head.input.weight[:,6:].normal_(0,.3);head.net[-1].weight.normal_(0,.3);head.net[-1].bias.fill_(.1);ys=[]
   for j in [0,2]:
    z=np.c_[orig[:,:6],v[:,j:j+2]].astype(np.float64);b['tokens']=torch.as_tensor(((z-norm['mean'])/norm['std']).astype(np.float32),device='cuda');ys.append(head(b,'RESP_SET').cpu().numpy())
 diff=np.abs(ys[0]-ys[1]);assert diff.max()>1e-7
 p.write(HERE/ds/'PERMUTATION_POWER.json',dict(state='PASS',real_training_candidates=len(length),nonzero_auxiliary_and_output_weights=True,output_changed_fraction=float((diff>1e-7).mean()),max_output_difference=float(diff.max()),formal_initialization_changed=False,test_opened=False))

def main():
 ap=argparse.ArgumentParser();ap.add_argument('command',choices=['prepare','power','smoke','train']);ap.add_argument('--dataset',choices=['cora','pubmed'],required=True);ap.add_argument('--arm',choices=ARMS,default=ARMS[0]);ap.add_argument('--seed',type=int,default=0);z=ap.parse_args();p.DS=z.dataset;p.HERE=HERE/z.dataset;p.HERE.mkdir(exist_ok=True);p.Cache=Cache;p.Wrapper=q.Wrapper;p.Head=r.Head;p.make=r.make;p.l.evaluate=r.evaluate
 if z.command=='prepare':prepare(z.dataset)
 elif z.command=='power':power(z.dataset)
 else:p.train(z.seed,z.arm,z.command=='smoke')
if __name__=='__main__':main()
