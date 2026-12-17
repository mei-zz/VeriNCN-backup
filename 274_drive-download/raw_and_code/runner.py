import os
for key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ.setdefault(key,'2')
os.environ.setdefault('NUMBA_NUM_THREADS','12')
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import sys,json,time,hashlib,random,argparse,resource
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import torch
import scipy.sparse as sp
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;OUT=ROOT/'result'/HERE.name
sys.path.insert(0,str(HERE/'third_party/BUDDY_official'))
from src.models.elph import BUDDY
import src.hashing as hashing
from masking import masked_sketches
hashing.tqdm=lambda x,*a,**k:x
torch.set_num_threads(2)

def read(p):return json.loads(Path(p).read_text(encoding='utf8'))
def write(p,d):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_name(p.name+'.tmp-'+str(os.getpid()))
    tmp.write_text(json.dumps(d,indent=2,allow_nan=False),encoding='utf8');os.replace(tmp,p)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def ah(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def config(ds):
    return SimpleNamespace(**read(HERE/'protocol.json')['official_config'],max_hash_hops=3 if ds=='pubmed' else 2,
                           feature_dropout=.2 if ds=='pubmed' else .5)
def verify():
    for p,h in read(OUT/'SOURCE_FREEZE.json')['files'].items():assert sha(ROOT/p)==h,'SOURCE_CHANGED '+p
def arrays(ds):
    with np.load(ROOT/'PAPER_THREE_INNOVATIONS_FINAL_20261017/common_inputs'/(ds+'.npz')) as z:
        assert set(z.files)=={'x','train','valid_pos','valid_neg'}
        return {k:z[k].copy() for k in z.files}
def keys(pairs,n):
    p=np.asarray(pairs).reshape(-1,2);return np.minimum(p[:,0],p[:,1])*n+np.maximum(p[:,0],p[:,1])
def pairs(k,n):return np.column_stack((k//n,k%n)).astype(np.int64)
def schedule(ds,seed):return np.load(ROOT/'BUDGET20_20261017/schedules'/ds/('negatives_seed'+str(seed)+'.npy'),mmap_mode='r')
def graph(a):
    n=len(a['x']);t=np.asarray(a['train']);row=np.r_[t[:,0],t[:,1]];col=np.r_[t[:,1],t[:,0]]
    g=sp.csr_matrix((np.ones(len(row),np.float32),(row,col)),shape=(n,n));g.data[:]=1;g.sort_indices()
    return g
def official_tables(g,c):
    h=hashing.ElphHashes(c);r,col=g.nonzero();edge=torch.tensor(np.stack((r,col)),dtype=torch.long)
    # Upstream's add_self_loops infers node count from edges; explicitly include
    # every vertex so high-index isolated vertices retain their closed-ball sketch.
    loops=torch.arange(g.shape[0]).repeat(2,1);edge=torch.cat((edge,loops),1)
    tab,cards=h.build_hash_tables(g.shape[0],edge)
    return h,tab,cards
def to_gpu_table(tab):return {k:{name:t.cuda() for name,t in value.items()} for k,value in tab.items()}
def masked_table(mm,hh,hasher,device):
    tab={k:dict(minhash=torch.as_tensor(mm[k],device=device),hll=torch.as_tensor(hh[k],device=device)) for k in range(len(mm))}
    cards=torch.stack([hasher.hll_count(tab[k]['hll']) for k in range(1,len(mm))],1)
    return tab,cards

def sanity():
    verify();a=dict(x=np.arange(24,dtype=np.float32).reshape(8,3)/24,
                   train=np.array([[0,1],[0,2],[1,2],[1,3],[2,4],[3,5],[4,5],[5,6]],np.int64))
    g=graph(a);positive=np.array([[0,1],[1,3],[5,6]],np.int64);tests=[]
    for hops in (2,3):
        c=config('cora');c.max_hash_hops=hops;h,tab,_=official_tables(g,c)
        mm,hh=masked_sketches(positive,g.indptr,g.indices,tab[0]['minhash'].numpy(),tab[0]['hll'].numpy(),tab[1]['minhash'].numpy(),tab[1]['hll'].numpy(),hops)
        for j,(u,v) in enumerate(positive):
            tr=a['train'];keep=np.any(tr!=[u,v],axis=1);b=dict(a,train=tr[keep]);gg=graph(b);_,ref,_=official_tables(gg,c)
            for k in range(hops+1):
                assert np.array_equal(mm[k,2*j:2*j+2],ref[k]['minhash'][[u,v]].numpy())
                assert np.array_equal(hh[k,2*j:2*j+2],ref[k]['hll'][[u,v]].numpy())
            deg=np.asarray(g.sum(1)).ravel();x=a['x'];S=g.dot(x/np.sqrt(deg[:,None]+1))
            got=np.stack([x[u]/deg[u]+(S[u]-x[v]/np.sqrt(deg[v]+1))/np.sqrt(deg[u]),
                          x[v]/deg[v]+(S[v]-x[u]/np.sqrt(deg[u]+1))/np.sqrt(deg[v])])
            dd=np.asarray(gg.sum(1)).ravel();refx=(gg+sp.eye(len(x))).dot(x/np.sqrt(dd[:,None]+1))/np.sqrt(dd[:,None]+1)
            assert np.allclose(got,refx[[u,v]],rtol=1e-5,atol=1e-6)
        tests.append(dict(hops=hops,masked_edges=3,all_registers_exact=True,gcn_target_deletion_exact=True))
    # Real official predictor smoke, gradients, canonical endpoint ordering.
    c=config('cora');model=BUDDY(c,3).cuda();opt=torch.optim.Adam(model.parameters(),lr=c.lr)
    x=torch.rand(8,2,3,device='cuda');sf=torch.rand(8,8,device='cuda')
    opt.zero_grad();loss=torch.nn.functional.binary_cross_entropy_with_logits(model(sf,x).view(-1),torch.arange(8,device='cuda').float()%2)
    loss.backward();assert all(torch.isfinite(p.grad).all() for p in model.parameters() if p.grad is not None);opt.step()
    assert np.array_equal(keys(positive,8),keys(positive[:,::-1],8))
    write(OUT/'SANITY.json',dict(state='PASS',tests=tests,official_predictor_gradient_finite=True,
          canonical_endpoint_swap=True,test_accessed=False,new_split=False))

def prepare(ds):
    verify();dest=HERE/'cache'/ds
    if (dest/'READY.json').exists():return read(dest/'READY.json')
    start=time.perf_counter();a=arrays(ds);n=len(a['x']);g=graph(a);c=config(ds)
    trkeys=keys(a['train'],n);chunks=[trkeys,keys(a['valid_pos'],n),keys(a['valid_neg'],n)]
    plans={}
    for seed in range(10):
        s=schedule(ds,seed);assert s.shape==(20,2*len(a['train']),2)
        sk=keys(s[:5],n);assert not np.isin(sk,trkeys).any()
        assert np.isin(keys(s,n),sk).all(),'20EPOCH_OUTSIDE_FROZEN_POOL'
        chunks.append(sk);plans[str(seed)]=dict(source_sha256=sha(ROOT/'BUDGET20_20261017/schedules'/ds/('negatives_seed'+str(seed)+'.npy')),first20_exact=True)
    allkeys=np.unique(np.concatenate(chunks));del chunks
    present=np.isin(allkeys,trkeys);assert int(present.sum())==len(trkeys)
    assert not np.isin(keys(a['valid_pos'],n),trkeys).any()
    h,tab,cards=official_tables(g,c);gpu=to_gpu_table(tab);gc=cards.cuda()
    dest.mkdir(parents=True,exist_ok=True);np.save(dest/'keys.npy',allkeys)
    sf=np.lib.format.open_memmap(str(dest/'features.tmp.npy'),mode='w+',dtype=np.float32,shape=(len(allkeys),c.max_hash_hops*(c.max_hash_hops+2)))
    ordinary=np.flatnonzero(~present);block=2048
    for j in range(0,len(ordinary),block):
        ix=ordinary[j:j+block];pp=pairs(allkeys[ix],n)
        value=h.get_subgraph_features(torch.tensor(pp,device='cuda'),gpu,gc,batch_size=block)
        sf[ix]=value.cpu().numpy()
        if j%(block*40)==0:write(dest/'progress.json',dict(state='UNMASKED_CANDIDATES',done=j,total=len(ordinary),seconds=time.perf_counter()-start))
    positive=np.flatnonzero(present)
    for j in range(0,len(positive),256):
        ix=positive[j:j+256];pp=pairs(allkeys[ix],n)
        mm,hh=masked_sketches(pp,g.indptr,g.indices,tab[0]['minhash'].numpy(),tab[0]['hll'].numpy(),tab[1]['minhash'].numpy(),tab[1]['hll'].numpy(),c.max_hash_hops)
        mt,mc=masked_table(mm,hh,h,'cuda');links=torch.arange(2*len(ix),device='cuda').reshape(-1,2)
        sf[ix]=h.get_subgraph_features(links,mt,mc,batch_size=256).cpu().numpy()
        write(dest/'progress.json',dict(state='TARGET_MASKED_POSITIVES',done=j+len(ix),total=len(positive),seconds=time.perf_counter()-start))
    assert np.isfinite(sf).all();sf.flush();del sf;os.replace(dest/'features.tmp.npy',dest/'features.npy')
    # One-hop official SIGN=0 preprocessing, computed algebraically per target at training.
    degree=np.asarray(g.sum(1)).ravel().astype(np.float32)
    sums=g.dot(a['x']/np.sqrt(degree[:,None]+1)).astype(np.float32)
    np.save(dest/'degree.npy',degree);np.save(dest/'neighbor_sums.npy',sums)
    result=dict(state='COMPLETE',dataset=ds,candidates=len(allkeys),target_masked_candidates=int(present.sum()),
                seconds=time.perf_counter()-start,feature_sha256=sha(dest/'features.npy'),input_hashes={k:ah(v) for k,v in a.items()},
                config=vars(c),schedules=plans,labels_used_for_features=False,test_accessed=False,
                target_masking='candidate-local deletion, exact closed-ball sketch registers and one-hop GCN normalization',
                upstream_graph_preprocessing_adapted=True)
    write(dest/'READY.json',result);return result

class Store:
    def __init__(self,ds):
        self.ds=ds;self.a=arrays(ds);self.n=len(self.a['x']);p=HERE/'cache'/ds
        ready=read(p/'READY.json');assert ready['feature_sha256']==sha(p/'features.npy')
        self.k=torch.tensor(np.load(p/'keys.npy'),device='cuda')
        self.sf=torch.tensor(np.load(p/'features.npy'),device='cuda')
        self.x=torch.tensor(self.a['x'],device='cuda');self.d=torch.tensor(np.load(p/'degree.npy'),device='cuda')
        self.sums=torch.tensor(np.load(p/'neighbor_sums.npy'),device='cuda')
        self.trkeys=torch.tensor(np.sort(keys(self.a['train'],self.n)),device='cuda')
        self.base=(self.x/(self.d[:,None]+1)+self.sums/torch.sqrt(self.d[:,None]+1))
    def forward(self,model,pp):
        pp=torch.sort(pp,dim=1).values;u,v=pp[:,0],pp[:,1];k=u*self.n+v
        ix=torch.searchsorted(self.k,k);assert torch.all(ix<len(self.k)) and torch.equal(self.k[ix],k)
        ti=torch.searchsorted(self.trkeys,k);present=self.trkeys[ti.clamp(max=len(self.trkeys)-1)]==k
        xx=self.base[pp].clone()
        if present.any():
            p=pp[present];a,b=p[:,0],p[:,1];da,db=self.d[a],self.d[b]
            xx[present,0]=self.x[a]/da[:,None]+(self.sums[a]-self.x[b]/torch.sqrt(db[:,None]+1))/torch.sqrt(da[:,None])
            xx[present,1]=self.x[b]/db[:,None]+(self.sums[b]-self.x[a]/torch.sqrt(da[:,None]+1))/torch.sqrt(db[:,None])
        removed=present.to(self.d.dtype)
        return model(self.sf[ix],xx,self.d[u]-removed,self.d[v]-removed).view(-1)

def metrics(ps,ns):
    from sklearn.metrics import roc_auc_score,average_precision_score
    ranks=1.+((ns>=ps[:,None]).sum(1)+(ns>ps[:,None]).sum(1))/2.
    score=np.r_[ps,ns.ravel()].astype(np.float64);label=np.r_[np.ones(ps.size),np.zeros(ns.size)]
    return dict(mrr=float(np.mean(1/ranks)),hits10=float(np.mean(ranks<=10)),hits20=float(np.mean(ranks<=20)),
                ce=float((np.logaddexp(0,score)-label*score).mean()),auc=float(roc_auc_score(label,score)),ap=float(average_precision_score(label,score)))
def evaluate(model,store,dest,epoch):
    model.eval();t=time.perf_counter()
    def score(pp):
        pp=np.asarray(pp).reshape(-1,2);result=[]
        with torch.no_grad():
            for j in range(0,len(pp),1024):result.append(store.forward(model,torch.tensor(pp[j:j+1024],device='cuda')).cpu().numpy())
        return np.concatenate(result)
    ps=score(store.a['valid_pos']);ns=score(store.a['valid_neg']).reshape(store.a['valid_neg'].shape[:2]);torch.cuda.synchronize()
    out=metrics(ps,ns);np.savez_compressed(dest/('validation_epoch'+str(epoch)+'.npz'),positive=ps,negative=ns)
    return out,time.perf_counter()-t

def train(ds,seed):
    verify();dest=HERE/'training'/ds/('seed_'+str(seed));dest.mkdir(parents=True,exist_ok=True)
    assert not (dest/'result.json').exists(),'EXISTING_RESULT_DO_NOT_RETRAIN'
    random.seed(seed);np.random.seed(seed);torch.manual_seed(seed);torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic=True;torch.backends.cudnn.benchmark=False
    store=Store(ds);c=config(ds);model=BUDDY(c,store.x.shape[1]).cuda();opt=torch.optim.Adam(model.parameters(),lr=c.lr,weight_decay=0.)
    torch.cuda.reset_peak_memory_stats();s=schedule(ds,seed)
    pool=pairs(np.unique(keys(s[:5],store.n)),store.n);rng=np.random.RandomState(20261018+seed*997+('cora','pubmed','citeseer').index(ds)*1000003)
    start=time.perf_counter();history=[];trace=[];curves={};checkpoints={}
    positives=np.concatenate((store.a['train'],store.a['train'][:,::-1]))
    for epoch in range(1,101):
        epstart=time.perf_counter();neg=np.asarray(s[epoch-1]).copy() if epoch<=20 else pool[rng.randint(len(pool),size=len(positives))]
        pp=np.concatenate((positives,neg));label=torch.cat((torch.ones(len(positives)),torch.zeros(len(neg)))).cuda()
        data=torch.tensor(pp,device='cuda');model.train();perm=torch.randperm(len(pp),device='cuda');losses=[]
        for j in range(0,len(pp),c.batch_size):
            ix=perm[j:j+c.batch_size]
            if len(ix)<2:ix=torch.cat((ix,perm[:1]))
            opt.zero_grad(set_to_none=True);logits=store.forward(model,data[ix]);loss=torch.nn.functional.binary_cross_entropy_with_logits(logits,label[ix]);assert torch.isfinite(loss)
            loss.backward();opt.step();losses.append(float(loss.detach()))
        torch.cuda.synchronize();history.append(dict(epoch=epoch,loss=float(np.mean(losses)),seconds=time.perf_counter()-epstart))
        trace.append(dict(epoch=epoch,negative_hash=ah(neg),negative_count=len(neg)))
        if epoch in (5,20,100):
            metric,secs=evaluate(model,store,dest,epoch);curves[str(epoch)]=dict(validation=metric,seconds=secs)
            ck=dest/('epoch'+str(epoch)+'.pt');torch.save(dict(epoch=epoch,model=model.state_dict(),config=vars(c)),ck);checkpoints[str(epoch)]=sha(ck)
        write(dest/'progress.json',dict(state='TRAINING',dataset=ds,seed=seed,epoch=epoch,planned_epochs=100,seconds=time.perf_counter()-start,last_loss=history[-1]['loss'],validation=curves,test_accessed=False))
    row=dict(state='COMPLETE',dataset=ds,seed=seed,arm='BUDDY_OFFICIAL_TARGET_MASKED',epochs=100,
             validation=curves['100']['validation'],curve=curves,config=vars(c),history=history,trace=trace,
             checkpoint_hashes=checkpoints,parameters=sum(p.numel() for p in model.parameters()),
             seconds=time.perf_counter()-start,peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,
             peak_cpu_rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,
             schedule_source='BUDGET20 first20 exact;21-100 fixed first5 unique pool',test_accessed=False,new_split=False,
             official_source_commit=read(HERE/'protocol.json')['official_source_commit'],target_masking='candidate-local, not host minibatch deletion')
    write(dest/'result.json',row)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=['sanity','prepare','train']);p.add_argument('--dataset',choices=['cora','pubmed','citeseer']);p.add_argument('--seed',type=int);a=p.parse_args()
    sanity() if a.command=='sanity' else prepare(a.dataset) if a.command=='prepare' else train(a.dataset,a.seed)
