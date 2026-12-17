"""OGB temporal validation transfer: three frozen model definitions, no test."""
import os
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ.setdefault(key,'4')
os.environ.setdefault('NUMBA_NUM_THREADS','20')
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import argparse,ast,hashlib,importlib.util,json,random,sys,time,gzip,resource
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import scipy.sparse as sp
import torch
from torch import nn
from torch.nn import functional as F
from torch_sparse import SparseTensor
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
sys.path.insert(0,str(HERE));import features as fk
SEEDS=range(3);EPOCHS=20;CHUNK=4096
def write(p,d):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_name(p.name+'.tmp-'+str(os.getpid()));tmp.write_text(json.dumps(d,indent=2,allow_nan=False));os.replace(tmp,p)
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for z in iter(lambda:f.read(8*2**20),b''):h.update(z)
    return h.hexdigest()
def ah(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def keys(p,n):
    p=np.asarray(p).reshape(-1,2);return np.minimum(p[:,0],p[:,1]).astype(np.int64)*n+np.maximum(p[:,0],p[:,1])
def pairs(k,n):return np.column_stack((k//n,k%n)).astype(np.int64)
def load_module(name,path):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
def inputs():
    return {name:np.load(HERE/'cache'/(name+'.npy'),mmap_mode='r') for name in ['x','train','valid_pos','valid_neg']}
def graph(a):
    n=len(a['x']);p=a['train'];g=sp.csr_matrix((np.ones(2*len(p),np.float32),(np.r_[p[:,0],p[:,1]],np.r_[p[:,1],p[:,0]])),shape=(n,n));g.sum_duplicates();g.data[:]=1;g.sort_indices();return g
def prepare_inputs():
    if (HERE/'cache/INPUT_READY.json').is_file():return
    import pandas as pd
    raw=HERE/'data/collab/raw';split=HERE/'data/collab/split/time'
    assert raw.is_dir() and split.is_dir(), 'DATASET_DOWNLOAD_NOT_READY'
    # Open only official train and valid files. No test split deserialization.
    tr=torch.load(split/'train.pt',map_location='cpu',weights_only=False)
    va=torch.load(split/'valid.pt',map_location='cpu',weights_only=False)
    x=pd.read_csv(raw/'node-feat.csv.gz',header=None).values.astype(np.float32)
    a=dict(x=x,train=np.sort(np.asarray(tr['edge'],np.int64),axis=1),valid_pos=np.asarray(va['edge'],np.int64),valid_neg=np.asarray(va['edge_neg'],np.int64))
    assert a['valid_neg'].ndim==2 and a['valid_neg'].shape[1]==2
    p=HERE/'cache';p.mkdir(exist_ok=True)
    for k,v in a.items():np.save(p/(k+'.npy'),v)
    n=len(x);tk=np.unique(keys(a['train'],n))
    for seed in SEEDS:
        rng=np.random.RandomState(20261019+seed);out=np.empty(0,np.int64)
        while len(out)<len(a['train']):
            pp=rng.randint(n,size=(len(a['train'])-len(out)+4096,2));kk=keys(pp,n)
            kk=kk[(pp[:,0]!=pp[:,1])&(~np.isin(kk,tk))];out=np.r_[out,kk]
        out=out[:len(a['train'])];np.save(p/('negative_seed%d.npy'%seed),pairs(out,n))
    allkeys=np.unique(np.concatenate([tk,keys(a['valid_pos'],n),keys(a['valid_neg'],n)]+[keys(np.load(p/('negative_seed%d.npy'%s)),n) for s in SEEDS]))
    np.save(p/'keys.npy',allkeys)
    g=graph(a);np.save(p/'ptr.npy',g.indptr.astype(np.int64));np.save(p/'ix.npy',g.indices.astype(np.int64))
    write(p/'INPUT_READY.json',dict(state='COMPLETE',nodes=n,train_occurrences=len(a['train']),train_unique_edges=len(tk),valid_positive=len(a['valid_pos']),valid_global_negatives=len(a['valid_neg']),all_cached_candidates=len(allkeys),input_hashes={k:ah(v) for k,v in a.items()},test_deserialized=False,official_time_split=True,weighted_graph=False,multigraph_collapsed_for_message_passing=True,negative_pool='one uniform train-nonedge per train occurrence per seed; fixed across20epochs, paired across three methods; not filtered using heldout labels'))
def semantic(a):
    module=load_module('frozen_collab_context',ROOT/'PAPER_CONTEXT_CONTRAST_20261017/experiment.py')
    xx,sums,degree,edgekeys,g=module.contexts(a)
    return module,xx,sums,degree,edgekeys
def prepare_proposed():
    if (HERE/'cache/PROPOSED_READY.json').is_file():return
    a=inputs();n=len(a['x']);k=np.load(HERE/'cache/keys.npy',mmap_mode='r');ptr=np.load(HERE/'cache/ptr.npy');ix=np.load(HERE/'cache/ix.npy');degree=np.diff(ptr);dist=np.sort(degree[degree>0]+1)
    module,xx,sums,deg,edgekeys=semantic(a)
    lm_path=ROOT/'LINKMOE_ROUTING_20261018/linkmoe_routing.py'
    scope={'np':np};tree=ast.parse(lm_path.read_text());node=next(z for z in tree.body if isinstance(z,ast.FunctionDef) and z.name=='pair_summary');scope['PAIR_NAMES']=tuple(range(10));exec(compile(ast.Module(body=[node],type_ignores=[]),str(lm_path),'exec'),scope)
    import shutil
    # RAM-backed derived arrays only, dataset and checkpoints remain persistent.
    ram=Path(os.environ['J57_HOST_RAM']);ram.mkdir(exist_ok=True)
    assert shutil.disk_usage(ram).free>12*2**30,'RAM_CACHE_RESERVE'
    (ram/'proposed_chunks').mkdir(exist_ok=True)
    for name in ['proposed_chunks','raw.npy','offsets.npy','tokens.npy','weights.npy']:
        p=HERE/'cache'/name;target=ram/name
        if not p.is_symlink() and not p.exists():p.symlink_to(target,target_is_directory=name=='proposed_chunks')
    chunks=HERE/'cache/proposed_chunks';chunks.mkdir(exist_ok=True);start=time.perf_counter();tot=0;unique=0
    raw_path=HERE/'cache/raw.npy';off_path=HERE/'cache/offsets.npy'
    raw=np.lib.format.open_memmap(str(raw_path),mode='w+',dtype=np.float32,shape=(len(k),31));offs=np.zeros(len(k)+1,np.int64)
    for j in range(0,len(k),CHUNK):
        path=chunks/('%06d.npz'%(j//CHUNK));pp=pairs(k[j:j+CHUNK],n)
        if path.exists():
            with np.load(path) as z:vals={q:z[q].copy() for q in z.files}
        else:
            rr=fk.many(ptr,ix,pp,n,degree,dist);o=np.r_[0,np.cumsum([len(r[0]) for r in rr])]
            st=np.array([r[4] for r in rr]);G=np.array([r[2] for r in rr]);P=np.array([r[3] for r in rr]);counts=np.array([r[5] for r in rr])
            sem=module.features(k[j:j+len(pp)],xx,sums,deg,edgekeys);pair=scope['pair_summary'](a['x'],pp)
            # raw: G2,P2,gate23,L3[c,r]2,counts[T,S]2 =31.
            raw_here=np.column_stack((G,P,pair,sem[:,4],st,sem[:,[0,4]],np.log1p(counts))).astype(np.float32)
            vals=dict(offsets=o,tokens=np.concatenate([r[0] for r in rr]) if o[-1] else np.empty((0,6),np.float32),weights=np.concatenate([r[1] for r in rr]) if o[-1] else np.empty(0,np.int64),raw=raw_here,token_count=counts[:,0])
            np.savez_compressed(path,**vals)
        raw[j:j+len(pp)]=vals['raw'];offs[j:j+len(pp)+1]=unique+vals['offsets'];unique+=int(vals['offsets'][-1]);tot+=int(vals['token_count'].sum())
        raw.flush();write(HERE/'cache/proposed_progress.json',dict(state='PREPARING_EXACT_FEATURES',done=j+len(pp),total=len(k),seconds=time.perf_counter()-start,compressed_unique_tokens=unique,original_token_multiplicity=tot,test_opened=False))
        if j==0:
            estimated=unique*32*len(k)/len(pp)+len(k)*132
            write(HERE/'reports/FEATURE_SCALE_PILOT.json',dict(pairs=len(pp),unique_tokens=unique,multiplicity=tot,seconds=time.perf_counter()-start,chunk_bytes=path.stat().st_size,estimated_compressed_cache_bytes=path.stat().st_size*len(k)/len(pp),estimated_flat_bytes=estimated,no_token_or_path_cap=True,storage='RAM derived cache; dataset/checkpoints persistent'))
        assert shutil.disk_usage(ram).free>4*2**30,'RAM_CACHE_RESERVE_STOP_WITHOUT_FEATURE_APPROXIMATION'
        print('FEATURE_CHUNK',j+len(pp),len(k),'unique',unique,'T',tot,flush=True)
    np.save(off_path,offs)
    tok=np.lib.format.open_memmap(str(HERE/'cache/tokens.npy'),mode='w+',dtype=np.float32,shape=(unique,6));wgt=np.lib.format.open_memmap(str(HERE/'cache/weights.npy'),mode='w+',dtype=np.int64,shape=(unique,))
    pos=0
    for path in sorted(chunks.glob('*.npz')):
        with np.load(path) as z:tt=z['tokens'];ww=z['weights'];tok[pos:pos+len(tt)]=tt;wgt[pos:pos+len(tt)]=ww;pos+=len(tt)
    tok.flush();wgt.flush();raw.flush();del tok,wgt,raw
    for seed in SEEDS:
        trix=np.searchsorted(k,keys(a['train'],n));ngix=np.searchsorted(k,keys(np.load(HERE/'cache'/('negative_seed%d.npy'%seed)),n));idx=np.r_[trix,ngix]
        arr=np.load(raw_path,mmap_mode='r');mu=np.zeros(31);sq=np.zeros(31)
        for j in range(0,len(idx),65536):
            x=arr[idx[j:j+65536]].astype(np.float64);mu+=x.sum(0);sq+=(x*x).sum(0)
        mu/=len(idx);sd=np.maximum(np.sqrt(np.maximum(sq/len(idx)-mu*mu,0)),1e-6)
        write(HERE/'cache'/('norm_seed%d.json'%seed),dict(mean=mu.tolist(),std=sd.tolist(),fit='training positive+seed-matched negative occurrence population only'))
    write(HERE/'cache/PROPOSED_READY.json',dict(state='COMPLETE',pairs=len(k),compressed_tokens=unique,full_multiplicity=tot,seconds=time.perf_counter()-start,compression='exact identical-token multiplicity weights; unchanged learned encoder/weighted mean/max',test_opened=False))
    # Chunk files are duplicate intermediates of the validated flattened arrays.
    for path in chunks.glob('*.npz'):path.unlink()

class Gate(nn.Module):
    def __init__(self):
        super().__init__();self.feat=nn.Sequential(nn.Linear(11,16),nn.ReLU(),nn.Linear(16,16),nn.ReLU());self.struct=nn.Sequential(nn.Linear(12,16),nn.ReLU(),nn.Linear(16,16),nn.ReLU());self.score=nn.Sequential(nn.Linear(32,16),nn.ReLU(),nn.Linear(16,3));nn.init.zeros_(self.score[2].weight);nn.init.zeros_(self.score[2].bias)
    def forward(self,x):return torch.softmax(self.score(torch.cat((self.feat(x[:,:11]),self.struct(x[:,11:])),1)),1)
class Slot(nn.Module):
    def __init__(self,seed,slot):
        super().__init__()
        with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
            torch.manual_seed(3100100+100*seed+slot);self.encoder=nn.Linear(6,8);self.head=nn.Linear(18,1)
        nn.init.zeros_(self.head.weight);nn.init.zeros_(self.head.bias)
    def simple(self,x):
        h=torch.relu(self.encoder(F.pad(x,(0,4))));return self.head(torch.cat((h,h,h.new_zeros((len(h),2))),1)).flatten()
class Proposed(nn.Module):
    def __init__(self,base,seed,n):
        super().__init__();self.base=base;self.n=n;self.slots=nn.ModuleList([Slot(seed,i) for i in range(3)])
        with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
            torch.manual_seed(20261019+seed);self.router=Gate()
            torch.manual_seed(350100+seed);self.head=nn.Sequential(nn.Linear(2,8),nn.ReLU(),nn.Linear(8,1))
        nn.init.zeros_(self.head[2].weight);nn.init.zeros_(self.head[2].bias)
        self.k=torch.as_tensor(np.load(HERE/'cache/keys.npy'),device='cuda');self.offset=np.load(HERE/'cache/offsets.npy',mmap_mode='r');self.tokens=np.load(HERE/'cache/tokens.npy',mmap_mode='r');self.weights=np.load(HERE/'cache/weights.npy',mmap_mode='r')
        norm=json.loads((HERE/'cache'/('norm_seed%d.json'%seed)).read_text());raw=np.load(HERE/'cache/raw.npy',mmap_mode='r');mu=np.array(norm['mean']);sd=np.array(norm['std'])
        self.raw=torch.as_tensor(np.array(raw[:,29:31]),device='cuda');self.values=torch.empty((len(raw),29),device='cuda')
        for j in range(0,len(raw),65536):self.values[j:j+65536]=torch.as_tensor(((raw[j:j+65536,:29]-mu[:29])/sd[:29]).astype(np.float32),device='cuda')
        assert sum(p.numel() for name,p in self.named_parameters() if not name.startswith('base.'))==1781
    def setalpha(self,a):return self.base.setalpha(a)
    def delta(self,pp):
        kk=torch.minimum(pp[:,0],pp[:,1])*self.n+torch.maximum(pp[:,0],pp[:,1]);idx=torch.searchsorted(self.k,kk);assert torch.equal(self.k[idx],kk)
        vals=self.values[idx];raw=self.raw[idx];ix=idx.cpu().numpy();lengths=self.offset[ix+1]-self.offset[ix];total=int(lengths.sum())
        mean=torch.zeros((len(ix),8),device='cuda');maximum=torch.zeros_like(mean)
        if total:
            off=np.r_[0,np.cumsum(lengths)];rows_np=np.repeat(np.arange(len(ix)),lengths);loc=np.arange(total)-np.repeat(off[:-1],lengths)+np.repeat(self.offset[ix],lengths)
            # Transfer only requested token segments, preserving all multiplicities.
            tokens=torch.as_tensor(np.asarray(self.tokens[loc]),device='cuda');weights=torch.as_tensor(np.asarray(self.weights[loc]),device='cuda',dtype=torch.float32);rows=torch.as_tensor(rows_np,device='cuda')
            emb=torch.relu(self.slots[0].encoder(tokens));mean.index_add_(0,rows,emb*weights[:,None]);den=torch.zeros(len(ix),device='cuda');den.index_add_(0,rows,weights);mean/=den.clamp(min=1)[:,None]
            maximum.scatter_reduce_(0,rows[:,None].expand(-1,8),emb,reduce='amax',include_self=True)
        r=self.slots[0].head(torch.cat((mean,maximum,raw),1)).flatten();g=self.slots[1].simple(vals[:,:2]);p=self.slots[2].simple(vals[:,2:4]);alpha=self.router(vals[:,4:27]);return (alpha*torch.stack((r,g,p),1)).sum(1)+self.head(vals[:,27:29]).flatten()
    def forward(self,x,adj,edge,*args,**kw):
        z=self.base(x,adj,edge,*args,**kw);return z+self.delta(edge.T).reshape((-1,)+(1,)*(z.ndim-1))
    def multidomainforward(self,x,adj,edge,*args,**kw):
        z=self.base.multidomainforward(x,adj,edge,*args,**kw);return z+self.delta(edge.T).reshape((-1,)+(1,)*(z.ndim-1))

def official():
    vendor=next((ROOT/'HYPERGRAPH_RESEARCH/R_HSPE_BENCHMARK_V17_3/vendor').glob('NeuralCommonNeighbor-*'));sys.path.insert(0,str(vendor));u=load_module('utils',vendor/'utils.py');m=load_module('model',vendor/'model.py')
    sc=dict(torch=torch,np=np,F=F,SparseTensor=SparseTensor,PermIterator=u.PermIterator,Iterable=__import__('typing').Iterable)
    tree=ast.parse((vendor/'NeighborOverlap.py').read_text());nodes=[z for z in tree.body if isinstance(z,ast.FunctionDef) and z.name in ('train','set_seed')];exec(compile(ast.Module(body=nodes,type_ignores=[]),str(vendor/'NeighborOverlap.py'),'exec'),sc)
    return m,sc
def make_ncnc(a,seed,arm):
    m,scope=official();scope['set_seed'](seed);random.seed(seed);torch.set_num_threads(4);n=len(a['x'])
    tr=torch.as_tensor(np.array(a['train']),device='cuda');ei=torch.cat((tr.T,tr.T.flip(0)),1);adj=SparseTensor.from_edge_index(ei,sparse_sizes=(n,n)).to_symmetric().coalesce();x=torch.as_tensor(np.array(a['x']),device='cuda')
    model=m.GCN(x.shape[1],64,64,1,.1,True,True,-1,'gcn',False,.25,xdropout=.25,taildropout=.05,noinputlin=False).cuda()
    pred=m.predictor_dict['incn1cn1'](64,64,1,3,.3,0.,True,cndeg=-1,use_xlin=True,tailact=True,twolayerlin=False,beta=1.,depth=1,splitsize=131072,scale=2.5,offset=6.,trainresdeg=-1,testresdeg=-1,pt=.1,learnablept=False,alpha=1.05).cuda()
    initial=hashlib.sha256(b''.join(p.detach().cpu().numpy().tobytes() for obj in [model,pred] for p in obj.parameters())).hexdigest()
    if arm=='Proposed':pred=Proposed(pred,seed,n).cuda()
    opt=torch.optim.Adam([dict(params=model.parameters(),lr=.0082),dict(params=pred.parameters(),lr=.0037)])
    data=SimpleNamespace(x=x,edge_index=ei,adj_t=adj,num_nodes=n);neg=torch.as_tensor(np.load(HERE/'cache'/('negative_seed%d.npy'%seed)),device='cuda').T
    scope['negative_sampling']=lambda *args,**kwargs:neg
    return model,pred,opt,data,tr,scope,initial
def metrics(ps,ns):
    from sklearn.metrics import roc_auc_score,average_precision_score
    from ogb.linkproppred import Evaluator
    out={};ev=Evaluator(name='ogbl-collab')
    for k in [10,20,50,100]:ev.K=k;out['hits'+str(k)]=float(ev.eval(dict(y_pred_pos=torch.from_numpy(ps),y_pred_neg=torch.from_numpy(ns)))['hits@'+str(k)])
    ordered=np.sort(ns);rank=1.+.5*((len(ns)-np.searchsorted(ordered,ps,side='left'))+(len(ns)-np.searchsorted(ordered,ps,side='right')))
    score=np.r_[ps,ns].astype(np.float64);lab=np.r_[np.ones(len(ps)),np.zeros(len(ns))]
    out.update(global_pool_mrr=float((1./rank).mean()),ce=float((np.logaddexp(0,score)-lab*score).mean()),auc=float(roc_auc_score(lab,score)),ap=float(average_precision_score(lab,score)))
    return out
def eval_ncnc(model,pred,data,a,dest,ep):
    model.eval();pred.eval();start=time.perf_counter()
    with torch.no_grad():
        h=model(data.x,data.adj_t);scores=[]
        for p in [a['valid_pos'],a['valid_neg']]:
            rr=[]
            for j in range(0,len(p),1024):rr.append(pred(h,data.adj_t,torch.as_tensor(np.array(p[j:j+1024]),device='cuda').T).flatten().cpu().numpy())
            scores.append(np.concatenate(rr))
    np.savez_compressed(dest/('validation_epoch%d.npz'%ep),positive=scores[0],negative=scores[1]);return metrics(*scores),time.perf_counter()-start
def train_ncnc(arm,seed,smoke=False):
    # Exact token batches vary in memory; waiting Proposed jobs allocate no model.
    if arm=='Proposed':
        import fcntl
        gpu_lock=(HERE/'cache/proposed_gpu.lock').open('a');fcntl.flock(gpu_lock,fcntl.LOCK_EX)
    a=inputs();dest=HERE/'results'/arm/('seed%d'%seed);dest.mkdir(parents=True,exist_ok=True);assert not (dest/'result.json').exists()
    model,pred,opt,data,tr,scope,initial=make_ncnc(a,seed,arm);history=[];curves={};start=time.perf_counter();torch.cuda.reset_peak_memory_stats()
    if smoke:
        # One real minibatch at the declared microbatch size, full graph/masking.
        r=scope['train'](model,pred,data,{'train':{'edge':tr[:8192]}},opt,8192,False,[],None)
        assert np.isfinite(r);write(HERE/'reports'/(arm+'_SMOKE.json'),dict(state='PASS',loss=float(r),peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,parameter_count=sum(p.numel() for obj in [model,pred] for p in obj.parameters()),test_opened=False));return
    for epoch in range(1,EPOCHS+1):
        t=time.perf_counter();loss=scope['train'](model,pred,data,{'train':{'edge':tr}},opt,8192,True,[],None);torch.cuda.synchronize();assert np.isfinite(loss)
        history.append(dict(epoch=epoch,loss=float(loss),seconds=time.perf_counter()-t));write(dest/'progress.json',dict(state='TRAINING',arm=arm,seed=seed,epoch=epoch,epochs=EPOCHS,loss=float(loss),seconds=time.perf_counter()-start,test_opened=False));print('EPOCH',arm,seed,epoch,loss,flush=True)
        if epoch in [5,20]:
            curves[str(epoch)],_=eval_ncnc(model,pred,data,a,dest,epoch);path=dest/('epoch%d.pt.gz'%epoch)
            with gzip.open(path,'wb',compresslevel=1) as out:torch.save(dict(model=model.state_dict(),predictor=pred.state_dict(),epoch=epoch,arm=arm,seed=seed),out)
            write(dest/'progress.json',dict(state='TRAINING',arm=arm,seed=seed,epoch=epoch,validation=curves,test_opened=False))
    write(dest/'result.json',dict(state='COMPLETE',arm=arm,seed=seed,epochs=EPOCHS,validation=curves,history=history,seconds=time.perf_counter()-start,initial_backbone_sha256=initial,parameters=sum(p.numel() for obj in [model,pred] for p in obj.parameters()),peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,test_opened=False))

def buddy_base():
    p=ROOT/'PAPER_BUDDY_BASELINE_20261018';sys.path.insert(0,str(p));sys.path.insert(0,str(p/'third_party/BUDDY_official'))
    from src.models.elph import BUDDY
    import src.hashing as hashing
    from masking import masked_sketches
    hashing.tqdm=lambda x,*a,**kw:x
    c=SimpleNamespace(hidden_channels=1024,batch_size=1024,lr=.0001,weight_decay=0.,use_feature=True,label_dropout=.5,sign_dropout=.5,sign_k=0,propagate_embeddings=False,add_normed_features=False,use_RA=False,minhash_num_perm=128,hll_p=8,floor_sf=False,use_zero_one=False,max_hash_hops=2,feature_dropout=.5)
    return BUDDY,hashing,masked_sketches,c
def prepare_buddy():
    import fcntl
    lock=(HERE/'cache/buddy_preparation.lock').open('a')
    fcntl.flock(lock,fcntl.LOCK_EX)
    if (HERE/'cache/BUDDY_READY.json').is_file():return
    BUDDY,hashing,masked_sketches,c=buddy_base();a=inputs();g=graph(a);n=len(a['x']);k=np.load(HERE/'cache/keys.npy',mmap_mode='r');trkeys=np.unique(keys(a['train'],n));hasher=hashing.ElphHashes(c)
    row,col=g.nonzero();edge=torch.as_tensor(np.stack((row,col)),dtype=torch.long);edge=torch.cat((edge,torch.arange(n).repeat(2,1)),1)
    tab,cards=hasher.build_hash_tables(n,edge);gpu={q:{name:t.cuda() for name,t in d.items()} for q,d in tab.items()};gc=cards.cuda();start=time.perf_counter()
    feature=np.lib.format.open_memmap(str(HERE/'cache/buddy_sf.npy'),mode='w+',dtype=np.float32,shape=(len(k),8))
    # Single-candidate target deletion exact closed-ball registers; unmasked negatives in larger blocks.
    for j in range(0,len(k),2048):
        kk=k[j:j+2048];pp=pairs(kk,n);present=np.isin(kk,trkeys);out=np.zeros((len(pp),8),np.float32)
        if (~present).any():out[~present]=hasher.get_subgraph_features(torch.as_tensor(pp[~present],device='cuda'),gpu,gc,batch_size=2048).cpu().numpy()
        for ix0 in range(0,int(present.sum()),64):
            ids=np.flatnonzero(present)[ix0:ix0+64];p=pp[ids]
            mm,hh=masked_sketches(p,g.indptr,g.indices,tab[0]['minhash'].numpy(),tab[0]['hll'].numpy(),tab[1]['minhash'].numpy(),tab[1]['hll'].numpy(),2)
            mt={q:dict(minhash=torch.as_tensor(mm[q],device='cuda'),hll=torch.as_tensor(hh[q],device='cuda')) for q in range(3)};mc=torch.stack([hasher.hll_count(mt[q]['hll']) for q in [1,2]],1);links=torch.arange(2*len(p),device='cuda').reshape(-1,2)
            out[ids]=hasher.get_subgraph_features(links,mt,mc,batch_size=64).cpu().numpy()
        assert np.isfinite(out).all();feature[j:j+len(pp)]=out;feature.flush()
        write(HERE/'cache/buddy_progress.json',dict(state='TARGET_MASKED_SKETCH_PREPARATION',done=j+len(pp),total=len(k),seconds=time.perf_counter()-start,test_opened=False))
        print('BUDDY_CACHE',j+len(pp),len(k),flush=True)
    d=np.asarray(g.sum(1)).ravel().astype(np.float32);sums=g.dot(a['x']/np.sqrt(d[:,None]+1)).astype(np.float32);np.save(HERE/'cache/buddy_degree.npy',d);np.save(HERE/'cache/buddy_sums.npy',sums)
    write(HERE/'cache/BUDDY_READY.json',dict(state='COMPLETE',pairs=len(k),seconds=time.perf_counter()-start,official_class=True,target_deleted=True,test_opened=False))
class BuddyStore:
    def __init__(self,a):
        self.n=len(a['x']);self.k=torch.as_tensor(np.load(HERE/'cache/keys.npy'),device='cuda');self.sf=torch.as_tensor(np.load(HERE/'cache/buddy_sf.npy'),device='cuda');self.x=torch.as_tensor(np.array(a['x']),device='cuda');self.d=torch.as_tensor(np.load(HERE/'cache/buddy_degree.npy'),device='cuda');self.sums=torch.as_tensor(np.load(HERE/'cache/buddy_sums.npy'),device='cuda');self.trkeys=torch.as_tensor(np.unique(keys(a['train'],self.n)),device='cuda');self.base=self.x/(self.d[:,None]+1)+self.sums/torch.sqrt(self.d[:,None]+1)
    def forward(self,model,pp):
        pp=pp.sort(1).values;u,v=pp[:,0],pp[:,1];k=u*self.n+v;ix=torch.searchsorted(self.k,k);assert torch.equal(self.k[ix],k)
        ti=torch.searchsorted(self.trkeys,k);present=self.trkeys[ti.clamp(max=len(self.trkeys)-1)]==k;xx=self.base[pp].clone()
        if present.any():
            p=pp[present];a,b=p[:,0],p[:,1];da,db=self.d[a],self.d[b];xx[present,0]=self.x[a]/da[:,None]+(self.sums[a]-self.x[b]/torch.sqrt(db[:,None]+1))/torch.sqrt(da[:,None]);xx[present,1]=self.x[b]/db[:,None]+(self.sums[b]-self.x[a]/torch.sqrt(da[:,None]+1))/torch.sqrt(db[:,None])
        removed=present.to(self.d.dtype);return model(self.sf[ix],xx,self.d[u]-removed,self.d[v]-removed).view(-1)
def train_buddy(seed):
    BUDDY,_,_,c=buddy_base();a=inputs();random.seed(seed);np.random.seed(seed);torch.manual_seed(seed);torch.cuda.manual_seed_all(seed);store=BuddyStore(a);model=BUDDY(c,a['x'].shape[1]).cuda();opt=torch.optim.Adam(model.parameters(),lr=c.lr);dest=HERE/'results/BUDDY'/('seed%d'%seed);dest.mkdir(parents=True,exist_ok=True);assert not (dest/'result.json').exists()
    tr=np.array(a['train']);neg=np.load(HERE/'cache'/('negative_seed%d.npy'%seed));p=torch.as_tensor(np.r_[tr,neg],device='cuda');y=torch.as_tensor(np.r_[np.ones(len(tr)),np.zeros(len(neg))],dtype=torch.float32,device='cuda');start=time.perf_counter();history=[];curves={};torch.cuda.reset_peak_memory_stats()
    for ep in range(1,EPOCHS+1):
        model.train();order=torch.randperm(len(p),device='cuda');losses=[];t=time.perf_counter()
        for j in range(0,len(p),1024):
            idx=order[j:j+1024]
            if len(idx)<2:idx=torch.cat((idx,order[:1]))
            opt.zero_grad(set_to_none=True);z=store.forward(model,p[idx]);loss=F.binary_cross_entropy_with_logits(z,y[idx]);assert torch.isfinite(loss);loss.backward();opt.step();losses.append(float(loss.detach()))
        history.append(dict(epoch=ep,loss=float(np.mean(losses)),seconds=time.perf_counter()-t));write(dest/'progress.json',dict(state='TRAINING',arm='BUDDY',seed=seed,epoch=ep,loss=history[-1]['loss'],test_opened=False));print('EPOCH','BUDDY',seed,ep,history[-1]['loss'],flush=True)
        if ep in [5,20]:
            model.eval();ss=[]
            with torch.no_grad():
                for pp in [a['valid_pos'],a['valid_neg']]:ss.append(np.concatenate([store.forward(model,torch.as_tensor(np.array(pp[j:j+4096]),device='cuda')).cpu().numpy() for j in range(0,len(pp),4096)]))
            curves[str(ep)]=metrics(*ss);np.savez_compressed(dest/('validation_epoch%d.npz'%ep),positive=ss[0],negative=ss[1])
            with gzip.open(dest/('epoch%d.pt.gz'%ep),'wb',compresslevel=1) as out:torch.save(dict(model=model.state_dict(),config=vars(c),epoch=ep,seed=seed),out)
    write(dest/'result.json',dict(state='COMPLETE',arm='BUDDY',seed=seed,epochs=EPOCHS,validation=curves,history=history,seconds=time.perf_counter()-start,parameters=sum(p.numel() for p in model.parameters()),peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,test_opened=False,upstream_class='BUDDY',budget='20epoch transfer, not official best-checkpoint published-score reproduction'))
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('command',choices=['inputs','features','buddy_features','train','smoke']);ap.add_argument('--arm',choices=['NCNC','Proposed','BUDDY'],default='NCNC');ap.add_argument('--seed',type=int,default=0);args=ap.parse_args()
    if args.command=='inputs':prepare_inputs()
    elif args.command=='features':prepare_proposed()
    elif args.command=='buddy_features':prepare_buddy()
    elif args.arm=='BUDDY':train_buddy(args.seed)
    else:train_ncnc(args.arm,args.seed,args.command=='smoke')
