import os
for key in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ.setdefault(key,'4')
import sys,argparse,json,time,gzip
from pathlib import Path
import numpy as np
import torch
from torch import nn
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;PARENT=ROOT/'PAPER_OGBL_COLLAB_20261019';sys.path.insert(0,str(PARENT));import runner as r
sys.path.insert(0,str(HERE));from moments import ProjectedMoments,derived
ARMS=['SOC','CAPACITY','FOUR_MOMENT_MLP','VARIANCE_MAG','SHUFFLED_AXES']
def write(p,d):r.write(p,d)
def features(raw,arm):
    if arm=='SOC':return derived(raw)
    if arm=='SHUFFLED_AXES':return derived(raw[:,6:10])
    if arm=='FOUR_MOMENT_MLP':return np.asarray(raw[:,:4],dtype=np.float32)
    if arm=='VARIANCE_MAG':return np.c_[np.log1p(raw[:,4]+raw[:,5]),np.log1p(abs(raw[:,4]-raw[:,5]))].astype(np.float32)
    raise ValueError(arm)
def prepare():
    if (HERE/'cache/READY.json').is_file():return
    cache=HERE/'cache';cache.mkdir(exist_ok=True);a=r.inputs();n=len(a['x']);keys=np.load(PARENT/'cache/keys.npy',mmap_mode='r');ptr=np.load(PARENT/'cache/ptr.npy');ix=np.load(PARENT/'cache/ix.npy');degree=np.diff(ptr);x=np.array(a['x'],dtype=np.float64);x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12);perm=np.random.RandomState(20261023).permutation(x.shape[1]);np.save(cache/'coordinate_permutation.npy',perm)
    gpu=ProjectedMoments(x,ptr,ix,perm);raw=np.lib.format.open_memmap(str(cache/'moments.npy'),mode='w+',dtype=np.float32,shape=(len(keys),10));start=time.perf_counter();j=0;torch.cuda.reset_peak_memory_stats()
    while j<len(keys):
        kk=keys[j:j+8192];pp=r.pairs(kk,n);cum=np.cumsum(degree[pp[:,0]]+degree[pp[:,1]]);size=max(1,min(len(kk),int(np.searchsorted(cum,500000,side='right'))));pp=pp[:size]
        out=gpu.compute(pp);assert np.isfinite(out).all();raw[j:j+size]=out.astype(np.float32);j+=size
        if j%65536<8192 or j==len(keys):
            raw.flush();write(cache/'progress.json',dict(state='EXACT_GPU_MOMENT_CACHE',done=j,total=len(keys),seconds=time.perf_counter()-start,peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20));print('MOMENTS',j,len(keys),flush=True)
    raw.flush();del gpu;torch.cuda.empty_cache();source=np.load(PARENT/'cache/raw.npy',mmap_mode='r');diagnostics={}
    for name,kk in [('train_seed0',np.r_[r.keys(a['train'],n),r.keys(np.load(PARENT/'cache/negative_seed0.npy'),n)]),('validation',r.keys(np.r_[a['valid_pos'],a['valid_neg']],n))]:
        idx=np.searchsorted(keys,kk);rr=np.array(raw[idx]);soc=features(rr,'SOC');sh=features(rr,'SHUFFLED_AXES');orig=source[idx,28];cos=source[idx,27]
        def corr(x,y):return float(np.corrcoef(x,y)[0,1]) if np.std(x)>1e-12 and np.std(y)>1e-12 else None
        diagnostics[name]=dict(pairs=len(idx),finite=True,zero_all_covariance_fraction=float((rr[:,:4].sum(1)==0).mean()),nonzero_soc_fraction=float((abs(soc[:,0])>1e-10).mean()),soc_std=soc.std(0).tolist(),norm_ratio_max=float(abs(soc[:,1]).max()),corr_signed_original_r=corr(soc[:,0],orig),corr_signed_cosine=corr(soc[:,0],cos),axis_shuffle_change_fraction=float(np.any(abs(soc-sh)>1e-7,axis=1).mean()))
    assert diagnostics['train_seed0']['soc_std'][0]>1e-10 and diagnostics['train_seed0']['nonzero_soc_fraction']>.001,'NO_MOMENT_FEATURE_VARIATION'
    for seed in range(3):
        occ=np.r_[np.searchsorted(keys,r.keys(a['train'],n)),np.searchsorted(keys,r.keys(np.load(PARENT/'cache'/('negative_seed%d.npy'%seed)),n))];norms={}
        for arm in ARMS:
            if arm=='CAPACITY':continue
            width=4 if arm=='FOUR_MOMENT_MLP' else 2;sm=np.zeros(width);ss=np.zeros(width)
            for j in range(0,len(occ),65536):
                v=features(raw[occ[j:j+65536]],arm).astype(np.float64);sm+=v.sum(0);ss+=(v*v).sum(0)
            mean=sm/len(occ);ex2=ss/len(occ)
            if arm=='FOUR_MOMENT_MLP':
                for pair in [[0,1],[2,3]]:mean[pair]=mean[pair].mean();ex2[pair]=ex2[pair].mean()
            sd=np.sqrt(np.maximum(ex2-mean*mean,0)).clip(min=1e-8);norms[arm]=dict(mean=mean.tolist(),std=sd.tolist(),fit='seed training positive+fixed negative occurrences only',tied_pairs=arm=='FOUR_MOMENT_MLP')
        write(cache/('norm_seed%d.json'%seed),norms)
    write(cache/'READY.json',dict(state='COMPLETE',pairs=len(keys),raw_moments_bytes=(cache/'moments.npy').stat().st_size,feature_dimension=128,random_projection=False,neighbor_sampling=False,diagnostics=diagnostics,seconds=time.perf_counter()-start,test_opened=False))
class Supplement(nn.Module):
    def __init__(self,seed,arm):
        super().__init__();self.arm=arm
        with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
            torch.manual_seed(20261023+seed)
            self.net=(nn.Sequential(nn.Linear(4,4),nn.ReLU(),nn.Linear(4,2),nn.ReLU(),nn.Linear(2,1)) if arm=='FOUR_MOMENT_MLP' else nn.Sequential(nn.Linear(2,8),nn.ReLU(),nn.Linear(8,1))).cuda()
        nn.init.zeros_(self.net[-1].weight);nn.init.zeros_(self.net[-1].bias);assert sum(p.numel() for p in self.parameters())==33
    def forward(self,z):
        if self.arm=='FOUR_MOMENT_MLP':return .5*(self.net(z)+self.net(z[:,[1,0,3,2]]))
        return self.net(z)
class Wrapper(nn.Module):
    def __init__(self,base,seed,arm):
        super().__init__();self.base=base;self.supplement=Supplement(seed,arm);self.arm=arm
        if arm=='CAPACITY':self.value=base.values[:,27:29]
        else:
            norm=json.loads((HERE/'cache'/('norm_seed%d.json'%seed)).read_text())[arm];mu=np.array(norm['mean']);sd=np.array(norm['std']);raw=np.load(HERE/'cache/moments.npy',mmap_mode='r');width=len(mu);self.value=torch.empty((len(raw),width),device='cuda')
            for j in range(0,len(raw),65536):self.value[j:j+65536]=torch.tensor(((features(raw[j:j+65536],arm).astype(np.float64)-mu)/sd).astype(np.float32),device='cuda')
    def setalpha(self,a):return self.base.setalpha(a)
    def delta(self,edge):
        pp=edge.T;k=torch.minimum(pp[:,0],pp[:,1])*self.base.n+torch.maximum(pp[:,0],pp[:,1]);idx=torch.searchsorted(self.base.k,k);assert torch.equal(self.base.k[idx],k);return self.supplement(self.value[idx]).flatten()
    def forward(self,x,adj,edge,*args,**kw):
        z=self.base(x,adj,edge,*args,**kw);return z+self.delta(edge).reshape((-1,)+(1,)*(z.ndim-1))
    def multidomainforward(self,x,adj,edge,*args,**kw):
        z=self.base.multidomainforward(x,adj,edge,*args,**kw);return z+self.delta(edge).reshape((-1,)+(1,)*(z.ndim-1))
def train(seed,arm):
    a=r.inputs();dest=HERE/'results'/arm/('seed%d'%seed);dest.mkdir(exist_ok=True,parents=True);assert not (dest/'result.json').exists();model,base,_,data,tr,scope,initial=r.make_ncnc(a,seed,'Proposed');original_head=hashlib_head(base.head);pred=Wrapper(base,seed,arm).cuda();assert hashlib_head(base.head)==original_head;opt=torch.optim.Adam([dict(params=model.parameters(),lr=.0082),dict(params=pred.parameters(),lr=.0037)]);total=sum(p.numel() for obj in [model,pred] for p in obj.parameters());assert total==39961
    cpu=torch.get_rng_state();gpu=torch.cuda.get_rng_state();edge=torch.tensor(np.array(a['train'][:32]),device='cuda').T
    with torch.no_grad():assert torch.equal(pred.delta(edge),torch.zeros(32,device='cuda'));assert torch.equal(pred.delta(edge),pred.delta(edge.flip(0)))
    torch.set_rng_state(cpu);torch.cuda.set_rng_state(gpu);history=[];curves={};start=time.perf_counter();torch.cuda.reset_peak_memory_stats()
    write(dest/'PARAMETER_AUDIT.json',dict(added_module=33,total=total,original_L3_head_initial_hash=original_head,initial_backbone_hash=initial,initial_added_residual_zero=True,supplement_swap_symmetric=True,old_methods_modified=False))
    for ep in range(1,21):
        before=time.perf_counter();loss=scope['train'](model,pred,data,{'train':{'edge':tr}},opt,8192,True,[],None);torch.cuda.synchronize();assert np.isfinite(loss);history.append(dict(epoch=ep,loss=float(loss),seconds=time.perf_counter()-before));write(dest/'progress.json',dict(state='TRAINING',arm=arm,seed=seed,epoch=ep,loss=float(loss),seconds=time.perf_counter()-start,test_opened=False));print('SOC_EPOCH',arm,seed,ep,loss,flush=True)
        if ep in [5,20]:
            curves[str(ep)],_=r.eval_ncnc(model,pred,data,a,dest,ep)
            with gzip.open(dest/('epoch%d.pt.gz'%ep),'wb',compresslevel=1) as f:torch.save(dict(model=model.state_dict(),predictor=pred.state_dict(),epoch=ep,arm=arm,seed=seed),f)
    write(dest/'result.json',dict(state='COMPLETE',arm=arm,seed=seed,epochs=20,validation=curves,history=history,seconds=time.perf_counter()-start,parameters=total,supplement_parameters=33,added_parameters=1814,initial_backbone_hash=initial,original_L3_initial_hash=original_head,peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,test_opened=False,new_graph_split=False))
def hashlib_head(module):
    import hashlib
    return hashlib.sha256(b''.join(z.detach().cpu().numpy().tobytes() for z in module.state_dict().values())).hexdigest()
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('command',choices=['prepare','train']);ap.add_argument('--arm',choices=ARMS,default='SOC');ap.add_argument('--seed',type=int,default=0);args=ap.parse_args();prepare() if args.command=='prepare' else train(args.seed,args.arm)
