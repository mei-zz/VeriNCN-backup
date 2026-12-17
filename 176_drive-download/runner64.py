"""Fixed20 convergence: historical scalar L3, matched controls, sparse HGNN LP.

Every input reader is train/validation only. Historical runners are read-only.
"""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ.setdefault(k,'2')
os.environ.setdefault('NUMBA_NUM_THREADS','12')
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import argparse,ast,hashlib,importlib.util,json,random,sys,time,types,traceback
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import scipy.sparse as sp
import torch
from torch import nn
from torch.nn import functional as F
from torch_sparse import SparseTensor
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
CIT=('cora','citeseer','pubmed');ARMS=('FULL','COUNT','COS_CONTEXT','NCNC','HGNN_STAR')

def write(p,d):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_name(p.name+'.tmp-'+str(os.getpid()));tmp.write_text(json.dumps(d,indent=2,allow_nan=False),encoding='utf8');os.replace(tmp,p)
def ah(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def load(name,path):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
def ccore():return load('converge64_collab',ROOT/'PAPER_OGBL_COLLAB_20261019/runner.py')
def inputs(ds):
    if ds in CIT:
        p=ROOT/'PAPER_THREE_INNOVATIONS_FINAL_20261017/common_inputs'/(ds+'.npz')
        with np.load(p,allow_pickle=False) as z:
            assert set(z.files)=={'x','train','valid_pos','valid_neg'}
            return {k:z[k].copy() for k in z.files}
    if ds=='collab':
        return {k:np.load(ROOT/'PAPER_OGBL_COLLAB_20261019/cache'/(k+'.npy'),mmap_mode='r') for k in ['x','train','valid_pos','valid_neg']}
    assert ds=='hgb_pubmed'
    p=HERE/'datasets/hgb_pubmed';release=json.loads((p/'PROTOCOL_RELEASE.json').read_text());assert release['approved'] is True
    with np.load(p/'VISIBLE_TYPED.npz',allow_pickle=False) as z:
        assert not any('test' in k.lower() for k in z.files)
        return dict(x=z['native_x'].copy(),train=np.sort(z['train_positive'][:,[0,2]],axis=1),valid_pos=z['valid_positive'][:,[0,2]].copy(),valid_neg=z['valid_negative'][:,[0,2]].copy(),visible=np.sort(z['visible_edges'][:,[0,2]],axis=1),query_heads=z['valid_positive'][:,0].copy(),negative_heads=z['valid_negative'][:,0].copy())
def schedule(ds,seed,epoch):
    if ds in CIT:
        copied=HERE/'datasets'/ds/('negatives_seed%d.npy'%seed)
        path=copied if copied.exists() else ROOT/'BUDGET20_20261017/schedules'/ds/('negatives_seed%d.npy'%seed)
        return np.asarray(np.load(path,mmap_mode='r')[epoch-1])
    if ds=='collab':return np.load(ROOT/'PAPER_OGBL_COLLAB_20261019/cache'/('negative_seed%d.npy'%seed))
    with np.load(HERE/'datasets/hgb_pubmed/VISIBLE_TYPED.npz',allow_pickle=False) as z:return np.sort(z['train_negative_seed%d'%seed][:,[0,2]],axis=1)
def cfg(ds):
    base={'cora':dict(gnnlr=.0043,prelr=.0024,batch=1152),'citeseer':dict(gnnlr=.0085,prelr=.0078,batch=384),'pubmed':dict(gnnlr=.0097,prelr=.002,batch=2048)}
    if ds=='hgb_pubmed':return dict(gnnlr=.0082,prelr=.0037,batch=2048)
    return base.get(ds,dict(gnnlr=.0082,prelr=.0037,batch=8192))

def change_context_citation(k,ds,seed,pred,stores):
    # Replace BOTH the router context and the scalar-head context, no extra parameters.
    pred.base.gate_values,gnorm=k.gate_arrays(ds,seed,'RICH_JOINT',stores)
    norm=k.f.read(k.f.cache(ds,'train').parent/('norm_seed%d.json'%seed));mu=float(norm['mean'][0]);sd=float(norm['std'][0]);values={}
    for tag,store in stores.items():
        with np.load(k.f.cache(ds,store.context_split),allow_pickle=False) as z:
            assert np.array_equal(z['keys'],store.keys.cpu().numpy());cos=z['raw'][:,0].astype(np.float64)
        values[id(store)]=torch.tensor(np.column_stack(((cos-mu)/sd,(cos-mu)/sd)).astype(np.float32),device='cuda')
    def set_store(self,st):self.store=st;self.values=values[id(st)];self.base.set_store(st)
    pred.set_store=types.MethodType(set_store,pred)
    return dict(router_context='endpoint cosine replacing r',head='[cos,cos] replacing [cos,r]',head_cos_mean=mu,head_cos_std=sd,gate_norm=gnorm)

def build_original(ds,seed,arm):
    audit={};stores=None
    if ds in CIT:
        k=load('converge64_joint',ROOT/'L2_JOINT_OPTIMIZATION_20261019/runner.py')
        if arm=='NCNC':v,model,pred,opt,data,tr,scope,a,stores,audit=k.b.make(ds,seed,'B0')
        elif arm=='COUNT':
            co=load('converge64_count',ROOT/'L1_IN_NEW_FUSION_20261019/runner.py');v,model,pred,opt,data,tr,scope,a,stores,audit=co.make(ds,seed,'COUNT_NEW_FUSION')
        else:
            v,model,pred,opt,data,tr,scope,a,stores,audit=k.make(ds,seed,'CONTRAST_JOINT')
            if arm=='COS_CONTEXT':audit=dict(audit,cos_control=change_context_citation(k,ds,seed,pred,stores))
        return model,pred,opt,data,tr,scope,a,stores,audit
    c=ccore();a=inputs(ds)
    if ds=='hgb_pubmed':c.HERE=HERE/'datasets/hgb_pubmed/host'
    c.inputs=lambda:a
    model,pred,opt,data,tr,scope,initial=c.make_ncnc(a,seed,'NCNC' if arm=='NCNC' else 'Proposed')
    if ds=='hgb_pubmed':
        # Original vendor train rebuilds adjacency from supervision only; typed
        # auxiliary relations must instead remain visible in the shared loop.
        ei=torch.tensor(np.asarray(a['visible']).T.copy(),device='cuda');data.adj_t=SparseTensor.from_edge_index(ei,sparse_sizes=(len(a['x']),)*2).to_symmetric().coalesce()
    audit=dict(initial_backbone_sha256=initial,added_parameters=0 if arm=='NCNC' else 1781)
    if arm=='COS_CONTEXT':
        raw=np.load(c.HERE/'cache/raw.npy',mmap_mode='r');norm=json.loads((c.HERE/'cache'/('norm_seed%d.json'%seed)).read_text());mu=np.asarray(norm['mean']);sd=np.asarray(norm['std'])
        # Raw columns: G/P4, pair10, r, struct12, [cos,r], counts2.
        pred.values[:,14]=torch.as_tensor(((raw[:,5].astype(np.float64)-mu[5])/sd[5]).astype(np.float32),device='cuda')
        pred.values[:,28]=pred.values[:,27]
        audit['cos_control']=dict(router='raw pair cosine column5 instead of raw r14',head='[cos,cos]')
    if arm=='COUNT':
        class Count(nn.Module):
            def __init__(self):
                super().__init__()
                with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
                    torch.manual_seed(3100100+100*seed);self.encoder1=nn.Linear(2,6);self.encoder2=nn.Linear(6,7);self.head=nn.Linear(7,1)
                nn.init.zeros_(self.head.weight);nn.init.zeros_(self.head.bias)
            def forward(self,x):return self.head(F.relu(self.encoder2(F.relu(self.encoder1(x))))).flatten()
        count=Count().cuda();assert sum(p.numel() for p in count.parameters())==75
        del pred.slots[0];pred.add_module('count_expert',count)
        raw=np.load(c.HERE/'cache/raw.npy',mmap_mode='r');norm=json.loads((c.HERE/'cache'/('norm_seed%d.json'%seed)).read_text());mu=np.asarray(norm['mean']);sd=np.asarray(norm['std']);ct=torch.tensor(((raw[:,29:31].astype(np.float64)-mu[29:31])/sd[29:31]).astype(np.float32),device='cuda')
        def delta(self,pp):
            idx=torch.searchsorted(self.k,torch.minimum(pp[:,0],pp[:,1])*self.n+torch.maximum(pp[:,0],pp[:,1]));vals=self.values[idx]
            scores=torch.stack((self.count_expert(ct[idx]),self.slots[0].simple(vals[:,:2]),self.slots[1].simple(vals[:,2:4])),1)
            return (self.router(vals[:,4:27])*scores).sum(1)+self.head(vals[:,27:29]).flatten()
        pred.delta=types.MethodType(delta,pred);audit['R_replacement']='same historical 75parameter CountExpert; log1p(T),log1p(S)'
    opt=torch.optim.Adam([dict(params=model.parameters(),lr=cfg(ds)['gnnlr']),dict(params=pred.parameters(),lr=cfg(ds)['prelr'])])
    return model,pred,opt,data,tr,scope,a,stores,audit

class HGNNStar(nn.Module):
    """Feng HGNN normalized incidence propagation, not NSLR/DHGNN reproduction."""
    def __init__(self,d):
        super().__init__();self.l1=nn.Linear(d,64);self.l2=nn.Linear(64,64)
    def forward(self,x,adj):
        row,col,_=adj.coo();n=len(x);diag=torch.arange(n,device=x.device)
        row=torch.cat((row,diag));col=torch.cat((col,diag));de=torch.bincount(col,minlength=n).float();dv=torch.bincount(row,minlength=n).float()
        v=(dv[row]*de[col]).rsqrt();H=SparseTensor(row=row,col=col,value=v,sparse_sizes=(n,n)).coalesce()
        x=self.l1(x);x=H.matmul(H.t().matmul(x));x=F.dropout(F.relu(x),p=.1,training=self.training)
        x=self.l2(x);return H.matmul(H.t().matmul(x))
class SymmetricDecoder(nn.Module):
    def __init__(self):super().__init__();self.net=nn.Sequential(nn.Linear(64,64),nn.ReLU(),nn.Linear(64,1))
    def forward(self,h,adj,e):return self.net(h[e[0]]*h[e[1]]).flatten()
    def multidomainforward(self,h,adj,e,**kw):return self(h,adj,e)

def build_hgnn(ds,seed):
    c=ccore();_,scope=c.official();scope['set_seed'](seed);random.seed(seed);a=inputs(ds);n=len(a['x'])
    model=HGNNStar(a['x'].shape[1]).cuda();pred=SymmetricDecoder().cuda();x=torch.tensor(np.asarray(a['x']).copy(),device='cuda');tr=torch.tensor(np.asarray(a['train']).copy(),device='cuda')
    graphrows=a.get('visible',a['train']);ei=torch.tensor(np.asarray(graphrows).T.copy(),device='cuda');adj=SparseTensor.from_edge_index(ei,sparse_sizes=(n,n)).to_symmetric().coalesce()
    data=SimpleNamespace(x=x,adj_t=adj,num_nodes=n);opt=torch.optim.Adam([dict(params=model.parameters(),lr=cfg(ds)['gnnlr']),dict(params=pred.parameters(),lr=cfg(ds)['prelr'])])
    return model,pred,opt,data,tr,scope,a,None,dict(baseline='HGNN normalized star incidence + symmetric LP decoder',hidden=64,layers=2,dropout=.1,same_native_x=True,original_HGNN_task_adapted=True,not_NSLR_or_DHGNN=True)

def hgb_adj(data,tr,perm):
    n=data.num_nodes;row,col,_=data.adj_t.coo();kk=row*n+col;e=tr[perm];rm=torch.unique(torch.cat((e[:,0]*n+e[:,1],e[:,1]*n+e[:,0])))
    ix=torch.searchsorted(rm,kk);keep=(ix==len(rm));keep|=rm[ix.clamp(max=len(rm)-1)]!=kk
    return SparseTensor(row=row[keep],col=col[keep],sparse_sizes=(n,n)).coalesce()

def common_train(model,pred,opt,data,tr,scope,neg,batch,ds,smoke=False):
    model.train();pred.train();ng=torch.tensor(np.asarray(neg).T.copy(),device='cuda');losses=[]
    count=len(tr)
    for perm in scope['PermIterator'](tr.device,count,min(batch,count),True):
        opt.zero_grad()
        if ds=='hgb_pubmed':adj=hgb_adj(data,tr,perm)
        else:
            mask=torch.ones(len(tr),dtype=torch.bool,device='cuda');mask[perm]=False
            adj=SparseTensor.from_edge_index(tr[mask].T,sparse_sizes=(data.num_nodes,)*2).to_symmetric().coalesce()
        h=model(data.x,adj);ps=pred.multidomainforward(h,adj,tr[perm].T,cndropprobs=[]);ns=pred.multidomainforward(h,adj,ng[:,perm],cndropprobs=[])
        loss=-F.logsigmoid(ps).mean()-F.logsigmoid(-ns).mean();assert torch.isfinite(loss)
        loss.backward();opt.step();losses.append(float(loss.detach()))
        if smoke:break
    return float(np.mean(losses))

def metrics(p,n,ds,a):
    from sklearn.metrics import average_precision_score,roc_auc_score
    p=np.asarray(p).reshape(-1);n=np.asarray(n);y=np.r_[np.ones(len(p)),np.zeros(n.size)];s=np.r_[p,n.reshape(-1)];out=dict(auc=float(roc_auc_score(y,s)),ap=float(average_precision_score(y,s)))
    if ds=='hgb_pubmed':
        heads=np.r_[a['query_heads'],a['negative_heads']];rr=[];hits={k:[] for k in [1,3,10]}
        for h in np.unique(heads):
            ix=np.where(heads==h)[0];order=np.argsort(-s[ix]);labels=y[ix][order];rank=int(np.where(labels==1)[0][0])+1;rr.append(1/rank)
            for k in hits:hits[k].append(rank<=k)
        out.update(mrr=float(np.mean(rr)),query_groups=len(rr),**{'hits%d'%k:float(np.mean(v)) for k,v in hits.items()});return out
    if n.ndim==1:
        v=np.sort(n);rank=1+len(v)-.5*(np.searchsorted(v,p,'left')+np.searchsorted(v,p,'right'))
        out.update(global_pool_mrr=float(np.mean(1/rank)),**{'hits%d'%k:float((p>np.partition(n,-k)[-k]).mean()) for k in [10,20,50,100]})
    else:
        rank=1+.5*((n>p[:,None]).sum(1)+(n>=p[:,None]).sum(1));out.update(mrr=float((1/rank).mean()),**{'hits%d'%k:float((rank<=k).mean()) for k in [1,3,10]})
    return out

@torch.no_grad()
def evaluate(model,pred,data,a,ds,stores,dest,epoch,limit=None):
    model.eval();pred.eval()
    if stores:pred.set_store(stores['valid'])
    h=model(data.x,data.adj_t);scores=[]
    for name in ['valid_pos','valid_neg']:
        pp=np.asarray(a[name]);cap=max(limit,1000) if limit and ds=='collab' and name=='valid_neg' else limit
        pp=pp[:cap] if cap else pp;shape=pp.shape[:-1];pp=pp.reshape(-1,2);rr=[]
        for lo in range(0,len(pp),256):rr.append(pred(h,data.adj_t,torch.tensor(pp[lo:lo+256].T.copy(),device='cuda')).flatten().cpu().numpy())
        scores.append(np.concatenate(rr).reshape(shape))
    p,n=scores
    if limit and ds=='hgb_pubmed':a=dict(a,query_heads=a['query_heads'][:limit],negative_heads=a['negative_heads'][:limit])
    result=metrics(p,n,ds,a)
    if not limit:np.savez_compressed(dest/('validation_epoch%d.npz'%epoch),positive=p,negative=n,query_pairs=a['valid_pos'],**(dict(query_heads=a['query_heads'],negative_heads=a['negative_heads']) if ds=='hgb_pubmed' else {}))
    return result

def run(ds,seed,arm,smoke=False):
    assert arm in ARMS;started=time.time();dest=HERE/('smokes' if smoke else 'results')/ds/arm/('seed%d'%seed);dest.mkdir(parents=True,exist_ok=True)
    if (dest/'result.json').exists():return json.loads((dest/'result.json').read_text())
    assigned=dest/'REMOTE_ASSIGNMENT.json'
    if assigned.exists():
        # The central queue retains this cell while an allowed peer computes it.
        # Waiting here allocates no model/GPU tensors; relay publishes result last.
        while not (dest/'result.json').exists():
            if (dest/'REMOTE_OWNER_FAILED.json').exists():raise RuntimeError('Assigned peer failed; see preserved owner failure')
            time.sleep(5)
        return json.loads((dest/'result.json').read_text())
    torch.set_num_threads(2)
    model,pred,opt,data,tr,scope,a,stores,audit=build_hgnn(ds,seed) if arm=='HGNN_STAR' else build_original(ds,seed,arm)
    torch.cuda.reset_peak_memory_stats();params=sum(q.numel() for obj in [model,pred] for q in obj.parameters());history=[];trace=[]
    batch=cfg(ds)['batch']
    for epoch in range(1,2 if smoke else 21):
        neg=schedule(ds,seed,epoch);trace.append(dict(epoch=epoch,negative_hash=ah(neg)))
        if stores:pred.set_store(stores['train'])
        t=time.time()
        if smoke or arm=='HGNN_STAR' or ds=='hgb_pubmed':loss=common_train(model,pred,opt,data,tr,scope,neg,batch,ds,smoke)
        else:
            scope['negative_sampling']=lambda *args,**kw:torch.tensor(neg.T.copy(),device='cuda')
            loss=scope['train'](model,pred,data,{'train':{'edge':tr[:batch] if smoke else tr}},opt,batch,True,[],None)
        torch.cuda.synchronize();assert np.isfinite(loss);history.append(dict(epoch=epoch,loss=float(loss),seconds=time.time()-t))
        write(dest/'progress.json',dict(state='TRAINING',dataset=ds,arm=arm,seed=seed,epoch=epoch,epochs=1 if smoke else 20,loss=float(loss),elapsed_seconds=time.time()-started,test_opened=False));print('EPOCH64',ds,arm,seed,epoch,float(loss),flush=True)
    metric=evaluate(model,pred,data,a,ds,stores,dest,epoch,limit=64 if smoke else None)
    if not smoke:torch.save(dict(model=model.state_dict(),predictor=pred.state_dict(),dataset=ds,arm=arm,seed=seed,epoch=20),dest/'final.pt')
    result=dict(state='PASS' if smoke else 'COMPLETE',dataset=ds,arm=arm,seed=seed,epochs=1 if smoke else 20,validation=metric,history=history,trace=trace,parameters=params,parameter_audit=audit,seconds=time.time()-started,training_batch=batch,smoke_uses_full_graph_and_full_declared_batch=smoke,peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,torch_version=torch.__version__,gpu=torch.cuda.get_device_name(),input_hashes={k:ah(v) for k,v in a.items()},test_opened=False,original_architecture_modified=False)
    write(dest/'result.json',result);return result

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--dataset',required=True);ap.add_argument('--arm',choices=ARMS,required=True);ap.add_argument('--seed',type=int,default=0);ap.add_argument('--smoke',action='store_true');z=ap.parse_args()
    try:print(json.dumps(run(z.dataset,z.seed,z.arm,z.smoke)))
    except BaseException:
        d=HERE/('smokes' if z.smoke else 'results')/z.dataset/z.arm/('seed%d'%z.seed);write(d/'ERROR.json',dict(state='FAILED',traceback=traceback.format_exc(),test_opened=False));raise
