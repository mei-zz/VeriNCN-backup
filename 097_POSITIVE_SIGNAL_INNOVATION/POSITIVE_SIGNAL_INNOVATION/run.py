"""Frozen A/B screening protocol. Historical code and caches are read-only."""
import os
from pathlib import Path
TASK=Path(__file__).resolve().parent
os.environ['NUMBA_CACHE_DIR']=str(TASK/'runtime/numba_cache')
for k,v in {'OMP_NUM_THREADS':'2','MKL_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'2','NUMBA_NUM_THREADS':'24','CUBLAS_WORKSPACE_CONFIG':':4096:8'}.items():os.environ.setdefault(k,v)
import sys,json,time,hashlib,importlib.util,subprocess,signal,traceback
import numpy as np
from numba import njit,prange
ROOT=TASK.parent;RUN=TASK/'runtime';PREV=ROOT/'AUTONOMOUS_FAST_INNOVATION_SEARCH'
spec=importlib.util.spec_from_file_location('previous_frozen_search',PREV/'search.py')
old=importlib.util.module_from_spec(spec);sys.modules[spec.name]=old;spec.loader.exec_module(old)
HIST=old.HIST;sha=old.sha;ah=old.ah;read=old.read;write=old.write
ARMS=('M3','MEAN','MAX','SHUFFLE','CAP','COS','GLOBAL_SHUFFLE','ONE_MAX','A','A_RANDOM','A_SHUFFLE','B','B_NORECIP','B_NONULL','B_SHUFFLE')
COL={'MEAN':1,'MAX':2,'SHUFFLE':3,'COS':0,'GLOBAL_SHUFFLE':3,'ONE_MAX':9,'A':4,'A_RANDOM':5,'A_SHUFFLE':4,'B':6,'B_NORECIP':7,'B_NONULL':8,'B_SHUFFLE':6}
def audit():
    x=old.audit();assert sha(PREV/'search.py')=='182876a815fd08749e44f2a00e2ff28d99ad74ea073d923efa8f062427a80bfd'
    for n,h in read(TASK/'SOURCE_FREEZE.json')['files'].items():assert sha(TASK/n)==h,('SOURCE_CHANGED',n)
    return dict(x,new_runner_sha256=sha(__file__),historical_runner_sha256=sha(PREV/'search.py'))
@njit(cache=True)
def mix(x):
    x=np.uint64(x);x=(x^(x>>np.uint64(30)))*np.uint64(0xbf58476d1ce4e5b9);x=(x^(x>>np.uint64(27)))*np.uint64(0x94d049bb133111eb)
    return x^(x>>np.uint64(31))
@njit(cache=True)
def forbidden(z,u,v,anchors):
    if z==u or z==v:return True
    for a in anchors:
        if a==z:return True
    return False
@njit(cache=True)
def draw_node(witness,u,v,anchors,deg,bins,pp,pm,token):
    n=len(deg);bucket=bins[witness]
    # Global rejection has a fixed vertex universe, so deleting the target
    # cannot perturb draws through the excluded endpoints' pool membership.
    for trial in range(64):
        z=np.int64(mix(token+np.uint64(trial))%np.uint64(n))
        if deg[z]>0 and bins[z]==bucket and not forbidden(z,u,v,anchors):return np.int64(z),0
    best=-1;score=np.uint64(0xffffffffffffffff)
    for idx in range(pp[bucket],pp[bucket+1]):
        z=pm[idx]
        if not forbidden(z,u,v,anchors):
            h=mix(token^mix(np.uint64(z)))
            if best<0 or h<score:best=z;score=h
    if best>=0:return np.int64(best),0
    # Preregistered fallback when no legal degree-matched witness exists.
    for z in range(n):
        if deg[z]>0 and not forbidden(z,u,v,anchors):
            h=mix(token^mix(np.uint64(z)))
            if best<0 or h<score:best=z;score=h
    return np.int64(best),1
@njit(cache=True)
def chamfer(s):
    m,n=s.shape;rr=np.empty(m);cc=np.empty(n)
    for i in range(m):rr[i]=np.max(s[i])
    for j in range(n):cc[j]=np.max(s[:,j])
    return .5*(np.mean(rr)+np.mean(cc)),rr,cc
@njit(cache=True)
def coverage(s,threshold,rr,cc):
    m,n=s.shape;ml=np.zeros(m);mr=np.zeros(n);nl=np.zeros(m);nr=np.zeros(n);ul=np.zeros(m);ur=np.zeros(n);hits=np.zeros(m)
    for i in range(m):
        for j in range(n):
            mutual=s[i,j]==rr[i] and s[i,j]==cc[j]
            high=s[i,j]>threshold[i,j]
            if mutual:ul[i]=1.;ur[j]=1.
            if high:nl[i]=1.;nr[j]=1.
            if mutual and high:ml[i]=1.;mr[j]=1.;hits[i]+=1
    total=np.sum(hits);conc=0. if total==0 else np.sum(hits*hits)/(total*total)
    return .5*(np.mean(ml)+np.mean(mr)),.5*(np.mean(nl)+np.mean(nr)),.5*(np.mean(ul)+np.mean(ur)),conc
@njit(parallel=True,cache=True)
def newfeatures(ptr,mem,sim,keys,n,q95,pp,pm):
    deg=np.diff(ptr);bins=np.floor(np.log2(deg+1)).astype(np.int64);out=np.zeros((len(keys),10),np.float32)
    for row in prange(len(keys)):
        u=keys[row]//n;v=keys[row]%n
        if u>v:u,v=v,u
        ll=np.empty(deg[u],np.int64);rl=np.empty(deg[v],np.int64);m=0;q=0
        for z in mem[ptr[u]:ptr[u+1]]:
            if z!=u and z!=v and not old.has(ptr,mem,v,z):ll[m]=z;m+=1
        for z in mem[ptr[v]:ptr[v+1]]:
            if z!=u and z!=v and not old.has(ptr,mem,u,z):rl[q]=z;q+=1
        if m==0 or q==0:continue
        left=ll[:m];right=rl[:q];s=np.empty((m,q));threshold=np.empty((m,q))
        for i in range(m):
            for j in range(q):s[i,j]=sim[left[i],right[j]];threshold[i,j]=max(q95[left[i]],q95[right[j]])
        actual,rr,cc=chamfer(s);cov,norecip,nonull,conc=coverage(s,threshold,rr,cc)
        nulls=np.zeros(8);fallback=0
        for rep in range(8):
            lb=np.empty(m,np.int64);rb=np.empty(q,np.int64)
            root=mix(np.uint64(u*n+v)^np.uint64(440044+rep*1000003))
            for i in range(m):lb[i],f=draw_node(left[i],u,v,right,deg,bins,pp,pm,mix(root^np.uint64(2*i)));fallback+=f
            for j in range(q):rb[j],f=draw_node(right[j],u,v,left,deg,bins,pp,pm,mix(root^np.uint64(2*j+1)));fallback+=f
            sl=np.zeros((m,q));sr=np.zeros((m,q))
            for i in range(m):
                for j in range(q):
                    sl[i,j]=0. if rb[j]<0 else sim[left[i],rb[j]]
                    sr[i,j]=0. if lb[i]<0 else sim[lb[i],right[j]]
            nulls[rep]=.5*(chamfer(sl)[0]+chamfer(sr)[0])
        null=np.mean(nulls)
        du=deg[u]-old.has(ptr,mem,u,v);dv=deg[v]-old.has(ptr,mem,u,v)
        onemax=np.mean(rr) if du<dv else np.mean(cc) if dv<du else actual
        out[row,0]=actual-null;out[row,1]=null;out[row,2]=cov;out[row,3]=norecip;out[row,4]=nonull;out[row,5]=onemax;out[row,6]=conc;out[row,7]=np.std(nulls);out[row,8]=fallback/(8.*(m+q));out[row,9]=actual
    return out
def pools(ptr):
    deg=np.diff(ptr);bins=np.floor(np.log2(deg+1)).astype(np.int64);nb=int(bins.max())+1
    groups=[np.flatnonzero((bins==b)&(deg>0)) for b in range(nb)]
    return np.r_[0,np.cumsum([len(g) for g in groups])].astype(np.int64),np.concatenate(groups).astype(np.int64)
def sanity():
    # Reference coverage enumeration: ties retained, zero evidence excluded by strict >.
    s=np.array([[.9,.8],[.9,.1]])
    _,rr,cc=chamfer(s);z=coverage(s,np.full_like(s,.5),rr,cc)
    assert abs(z[0]-.75)<1e-12 and z[1]==1. and z[2]==.75
    zero=np.zeros((3,4));_,r,c=chamfer(zero);assert coverage(zero,zero,r,c)[0]==0.
    edges=np.array([[0,1],[0,2],[0,3],[1,4],[1,5],[2,6],[3,7]],np.int64);n=10
    rng=np.random.RandomState(440044);x=rng.normal(size=(n,5));x/=np.linalg.norm(x,axis=1)[:,None];sim=(x@x.T).astype(np.float32);threshold=np.quantile(sim,.95,axis=1)
    p,m=old.csr(n,edges);pp,pm=pools(p);keys=np.array([1,n],np.int64)
    a=newfeatures(p,m,sim,keys,n,threshold,pp,pm)
    p2,m2=old.csr(n,edges[1:]);pp2,pm2=pools(p2);b=newfeatures(p2,m2,sim,keys,n,threshold,pp2,pm2)
    assert np.array_equal(a[0],a[1]),'SWAP'
    assert np.array_equal(a,b),('TARGET_DELETION',a,b)
    assert np.isfinite(a).all()
    # Independent direct Python implementation of A on the toy, using identical
    # declared draws; the feature aggregation and directed Chamfer are recomputed.
    L=np.array([2,3]);R=np.array([4,5]);deg=np.diff(p);bins=np.floor(np.log2(deg+1)).astype(np.int64);vals=[]
    for rep in range(8):
        root=np.uint64(mix(np.uint64(1)^np.uint64(440044+rep*1000003)))
        lb=np.array([draw_node(w,0,1,R,deg,bins,pp,pm,np.uint64(mix(root^np.uint64(2*i))))[0] for i,w in enumerate(L)],dtype=np.int64)
        rb=np.array([draw_node(w,0,1,L,deg,bins,pp,pm,np.uint64(mix(root^np.uint64(2*j+1))))[0] for j,w in enumerate(R)],dtype=np.int64)
        def ref(t):return .5*(t.max(0).mean()+t.max(1).mean())
        vals.append(.5*(ref(sim[np.ix_(L,rb)])+ref(sim[np.ix_(lb,R)])))
    expected=ref(sim[np.ix_(L,R)])-np.mean(vals)
    assert abs(expected-a[0,0])<1e-7,(expected,a[0,0])
    return {'state':'PASS','swap_exact':True,'target_deletion_exact':True,'coverage_reference':True,'zero_ties_not_evidence':True,'A_numpy_reference_error':float(abs(expected-a[0,0]))}
def prepare(ds):
    audit();dest=RUN/'features'/ds;dest.mkdir(parents=True,exist_ok=True)
    if (dest/'READY.json').exists():return read(dest/'READY.json')
    import torch
    start=time.time();a=old.inputs('FINAL',ds);n=len(a['x']);ptr,mem=old.csr(n,a['train']);pp,pm=pools(ptr)
    x=torch.as_tensor(a['x'],device='cuda',dtype=torch.float32);x=x/torch.linalg.vector_norm(x,dim=1,keepdim=True).clamp_min(1e-12)
    with torch.no_grad():sim=(x@x.T).cpu().numpy()
    sim=(sim+sim.T)*.5;del x;torch.cuda.empty_cache()
    # Fixed attribute-only null reference: same 256 nodes for all candidates,
    # self excluded from each witness's empirical 95th percentile.
    refs=np.random.RandomState(440044).choice(n,min(256,n),replace=False)
    ref=sim[:,refs].copy();ref[refs,np.arange(len(refs))]=np.nan;q95=np.nanquantile(ref,.95,axis=1)
    records={}
    for sp in ('train','valid'):
        with np.load(PREV/'runtime/features'/ds/f'{sp}.npz') as z:keys=z['keys'];prior=z['raw'];donor=z['donor']
        raw=np.zeros((len(keys),14),np.float32);raw[:,:4]=prior[:,:4]
        for begin in range(0,len(keys),50000):
            end=min(begin+50000,len(keys));raw[begin:end,4:]=newfeatures(ptr,mem,sim,keys[begin:end],n,q95,pp,pm)
            write(dest/'progress.json',{'state':'PREPARING','split':sp,'completed':end,'total':len(keys),'elapsed_seconds':time.time()-start});print('FEATURES',ds,sp,end,len(keys),flush=True)
        assert np.isfinite(raw).all() and np.allclose(raw[:,2],raw[:,13],atol=1e-7),'MAX_REFERENCE_MISMATCH'
        hashes=keys.astype(np.uint64)*np.uint64(6364136223846793005)+np.uint64(1442695040888963407)
        order=np.argsort(hashes);global_donor=np.empty(len(keys),np.int64);global_donor[order]=np.roll(order,-1)
        assert np.array_equal(np.sort(donor),np.arange(len(keys))) and np.array_equal(np.sort(global_donor),np.arange(len(keys)))
        rec={}
        for name,col in [('endpoint',0),('mean',1),('max',2),('OT',3),('A',4),('background',5),('B',6),('B_NORECIP',7),('B_NONULL',8),('ONE_MAX',9),('concentration',10),('null_sd',11),('degree_fallback',12)]:
            v=raw[:,col];rec[name]={'mean':float(v.mean()),'std':float(v.std()),'nonzero':float(np.mean(v!=0)),'quantiles':np.quantile(v,[0,.5,.9,.99,1]).tolist()}
        sample=np.random.RandomState(440044).choice(len(keys),min(100000,len(keys)),replace=False)
        with np.load(HIST/'data/FINAL'/ds/f'{sp}_features.npz') as z:graph=z['graph'];freq=z['frequency'] if sp=='train' else None
        # A/B controls preserve the exact occurrence-weighted marginal for all
        # three paired seeds, in addition to original nuisance strata.
        u=keys//n;v=keys%n;deg=np.diff(ptr)
        present=np.fromiter((old.has(ptr,mem,int(i),int(j)) for i,j in zip(u,v)),bool,count=len(keys))
        db=np.sort(np.floor(np.log2(np.c_[deg[u]-present,deg[v]-present]+1)).astype(np.int64),axis=1)
        strata=np.c_[db,np.floor(graph[:,0]).astype(np.int64),np.floor(raw[:,0]*20).astype(np.int64)]
        if sp=='train':strata=np.c_[strata,freq[:,:3]]
        _,gid=np.unique(strata,axis=0,return_inverse=True);ordr=np.lexsort((hashes,gid));ends=np.r_[gid[ordr][1:]!=gid[ordr][:-1],True];starts=np.r_[0,np.flatnonzero(ends)[:-1]+1]
        mechanism_donor=np.empty(len(keys),np.int64);mechanism_donor[ordr]=np.roll(ordr,-1);mechanism_donor[ordr[ends]]=ordr[starts]
        assert np.array_equal(np.sort(mechanism_donor),np.arange(len(keys)))
        if sp=='train':assert np.array_equal(freq[:,:3],freq[mechanism_donor,:3])
        sx=np.c_[raw[sample,:11],graph[sample]]
        rec['label_free_correlation']=np.nan_to_num(np.corrcoef(sx.T)).tolist()
        rec['shuffle']={}
        for name,ix in [('conditional',donor),('global',global_donor),('mechanism_weight_preserving',mechanism_donor)]:
            rec['shuffle'][name]={'row_changed':float(np.mean(ix!=np.arange(len(keys)))),'endpoint_coordinate_preserved':True,'OT_feature_changed':float(np.mean(raw[:,3]!=raw[ix,3])),'A_changed':float(np.mean(raw[:,4]!=raw[ix,4])),'B_changed':float(np.mean(raw[:,6]!=raw[ix,6])),'OT_donor_correlation':float(np.corrcoef(raw[:,3],raw[ix,3])[0,1])}
        np.savez_compressed(dest/f'{sp}.npz',keys=keys,raw=raw,donor=donor,global_donor=global_donor,mechanism_donor=mechanism_donor)
        records[sp]=rec
        if sp=='train':train_raw=raw;frequency=freq
    norms={}
    for seed in range(3):
        w=frequency[:,seed].astype(np.float64);xx=train_raw.astype(np.float64);mu=(xx*w[:,None]).sum(0)/w.sum();sd=np.sqrt(((xx-mu)**2*w[:,None]).sum(0)/w.sum()).clip(1e-6)
        norms[str(seed)]={'mean':mu.tolist(),'std':sd.tolist()}
    write(dest/'norm.json',norms)
    out={'state':'PASS','dataset':ds,'records':records,'reference_seed':440044,'reference_size':len(refs),'preprocess_seconds':time.time()-start,'labels_used_for_feature_design':False,'test_opened':False}
    write(dest/'READY.json',out);return out

def train(ds,seed,arm):
    audit();v=old.frozen();torch=v.torch;nn=v.nn;torch.set_num_threads(2)
    target=RUN/'training'/ds/f'seed_{seed}'/arm;target.mkdir(parents=True,exist_ok=True)
    if (target/'result.json').exists():return read(target/'result.json')
    stores={sp:v.Store('FINAL',ds,sp,seed) for sp in ('train','valid')}
    extra={};norm=read(RUN/'features'/ds/'norm.json')[str(seed)]
    for sp in stores:
        with np.load(RUN/'features'/ds/f'{sp}.npz') as z:
            assert np.array_equal(z['keys'],stores[sp].keys.cpu().numpy());raw=z['raw'];donor=z['donor'];global_donor=z['global_donor'];mechanism_donor=z['mechanism_donor']
        col=COL.get(arm,3)
        vals=raw[:,[0,col]].astype(np.float64)
        if arm=='SHUFFLE':vals[:,1]=raw[donor,col]
        if arm in ('A_SHUFFLE','B_SHUFFLE'):vals[:,1]=raw[mechanism_donor,col]
        if arm=='GLOBAL_SHUFFLE':vals[:,1]=raw[global_donor,col]
        vals=(vals-np.asarray(norm['mean'])[[0,col]])/np.asarray(norm['std'])[[0,col]]
        extra[sp]=stores[sp].graph if arm=='CAP' else torch.as_tensor(vals.astype(np.float32),device='cuda')
    model,base,_opt,data,tr,scope,a,initial,baseparams,slots=v.make('FINAL',ds,seed,'A6',stores)
    class Augment(nn.Module):
        def __init__(self,base):
            super().__init__();self.base=base;self.store=None;self.values=None
            with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
                torch.manual_seed(350100+seed);self.head=nn.Sequential(nn.Linear(2,8),nn.ReLU(),nn.Linear(8,1)).cuda()
            nn.init.zeros_(self.head[2].weight);nn.init.zeros_(self.head[2].bias)
        def setalpha(self,alpha):return self.base.setalpha(alpha)
        def set_store(self,sp):self.store=stores[sp];self.values=extra[sp];self.base.set_store(self.store)
        def correction(self,edge):return self.head(self.values[self.store.lookup(edge.T)])
        def forward(self,x,adj,edge,*args,**kw):
            ans=self.base(x,adj,edge,*args,**kw);return ans+self.correction(edge).reshape(ans.shape)
        def multidomainforward(self,x,adj,edge,*args,**kw):
            ans=self.base.multidomainforward(x,adj,edge,*args,**kw);return ans+self.correction(edge).reshape(ans.shape)
    pred=base if arm=='M3' else Augment(base)
    adapter_initial_hash=None
    if arm!='M3':
        adapter_initial_hash=ah(np.concatenate([q.detach().cpu().numpy().ravel() for q in pred.head.parameters()]))
        with torch.no_grad():assert torch.count_nonzero(pred.head(extra['train'][:64]))==0,'NONZERO_INITIAL_CORRECTION'
    if arm=='M3':pred.set_store(stores['train'])
    else:pred.set_store('train')
    total=sum(p.numel() for obj in (model,pred) for p in obj.parameters());m3params=sum(p.numel() for obj in (model,base) for p in obj.parameters())
    assert total-m3params==(0 if arm=='M3' else 33)
    opt=torch.optim.Adam([{'params':model.parameters(),'lr':v.p.b.NCFG[ds]['gnnlr']},{'params':pred.parameters(),'lr':v.p.b.NCFG[ds]['prelr']}])
    schedule=np.load(HIST/'data/FINAL'/ds/f'negatives_seed{seed}.npy',mmap_mode='r')
    sampler=scope['negative_sampling'];iterator=scope['PermIterator'];ctx={};trace=[];history=[]
    def checked_neg(*args,**kw):
        z=sampler(*args,**kw);arr=z.T.cpu().numpy();assert np.array_equal(arr,schedule[ctx['epoch']-1]),'NEGATIVE_SCHEDULE_DRIFT';ctx['negative_hash']=ah(arr);return z
    def checked_iter(*args,**kw):
        z=iterator(*args,**kw);ctx['perm_hash']=ah(z.idx.cpu().numpy());return z
    scope['negative_sampling']=checked_neg;scope['PermIterator']=checked_iter
    torch.cuda.reset_peak_memory_stats();start=time.time()
    for epoch in range(1,6):
        ctx['epoch']=epoch
        loss=scope['train'](model,pred,data,{'train':{'edge':tr}},opt,v.p.b.NCFG[ds]['batch'],True,[],None)
        assert np.isfinite(loss),'NONFINITE_LOSS'
        trace.append({'epoch':epoch,'negative_hash':ctx['negative_hash'],'permutation_hash':ctx['perm_hash'],'cpu_rng_hash':ah(torch.get_rng_state().numpy()),'cuda_rng_hash':ah(torch.cuda.get_rng_state().cpu().numpy())})
        history.append({'epoch':epoch,'loss':float(loss),'seconds':time.time()-start})
        write(target/'progress.json',{'state':'RUNNING','dataset':ds,'seed':seed,'arm':arm,'epoch':epoch,'loss':float(loss),'elapsed_seconds':time.time()-start,'test_opened':False})
        print('TRAIN',ds,seed,arm,epoch,float(loss),flush=True)
    if arm=='M3':pred.set_store(stores['valid'])
    else:pred.set_store('valid')
    metrics,ps,ns=v.evaluate(model,pred,data,a)
    np.savez_compressed(target/'validation_scores.npz',positive=ps,negative=ns)
    torch.save({'model':model.state_dict(),'pred':pred.state_dict(),'epoch':5,'arm':arm},target/'final.pt')
    with torch.no_grad():
        edge=torch.as_tensor(a['valid_pos'][:64],device='cuda',dtype=torch.long).T;h=model(data.x,data.adj_t)
        swap=float((pred(h,data.adj_t,edge)-pred(h,data.adj_t,edge.flip(0))).abs().max());assert swap<=1e-5,('SWAP',swap)
    grad={} if arm=='M3' else {k:{'numel':q.numel(),'gradient_nonzero':0 if q.grad is None else int(torch.count_nonzero(q.grad))} for k,q in pred.head.named_parameters()}
    row={'state':'COMPLETE','dataset':ds,'seed':seed,'arm':arm,'epochs':5,'validation':metrics,'trace':trace,'history':history,'backbone_initial_hash':initial,'adapter_initial_hash':adapter_initial_hash,'zero_initial_correction':True,'expert_slot_initial_hashes':slots,'total_parameters':total,'extra_parameters':0 if arm=='M3' else 33,'adapter_gradients':grad,'wall_seconds':time.time()-start,'peak_gpu_mb':torch.cuda.max_memory_allocated()/2**20,'swap_error':swap,'input_hashes':{k:ah(z) for k,z in a.items()},'source_sha256':sha(__file__),'test_opened':False,'old_test_accessed':False}
    write(target/'result.json',row);write(target/'progress.json',{'state':'COMPLETE','epoch':5,'validation':metrics,'test_opened':False});print('COMPLETE',ds,seed,arm,metrics,flush=True);return row

def handoff(state,detail):
    (TASK/'C2C_HANDOFF.md').write_text('# Positive signal innovation handoff\n\nSTATUS: '+state+'\nTASK: POSITIVE_SIGNAL_TO_NOVEL_MECHANISM\nWORKSPACE: DCDLP-main\nWORKSPACE_VERIFICATION: PASS_USER_AUTHORIZED_GIT_REMOTE_HASH\nI1_MODIFIED: NO\nI2_MODIFIED: NO\nOLD_TEST_ACCESSED: NO\nTEST_OPENED: NO\n\n'+detail+'\n',encoding='utf8')
def batch(tasks,deadline,stage):
    pending=[t for t in tasks if not (RUN/'training'/t[0]/f'seed_{t[1]}'/t[2]/'result.json').exists()];active=[]
    while pending or active:
        while pending and len(active)<4 and time.time()<deadline:
            ds,seed,arm=pending.pop(0);log=RUN/'logs'/f'{ds}_{seed}_{arm}.log';log.parent.mkdir(parents=True,exist_ok=True)
            with log.open('w') as f:p=subprocess.Popen([sys.executable,'-u',__file__,'train',ds,str(seed),arm],stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
            active.append((p,ds,seed,arm,time.time(),str(log)))
        for item in active[:]:
            p,ds,seed,arm,start,log=item
            if p.poll() is None and time.time()-start>1800:os.killpg(p.pid,signal.SIGTERM)
            if p.poll() is not None:
                active.remove(item)
                if p.returncode:
                    for q,*_ in active:
                        if q.poll() is None:os.killpg(q.pid,signal.SIGTERM)
                    raise RuntimeError('TRAIN_FAILURE '+log)
        write(RUN/'RUN_STATUS.json',{'state':'RUNNING','stage':stage,'supervisor_pid':os.getpid(),'active':[{'pid':p.pid,'dataset':ds,'seed':seed,'arm':arm,'started':start,'log':log} for p,ds,seed,arm,start,log in active],'queued':len(pending),'complete_results':len(list((RUN/'training').glob('*/*/*/result.json'))),'updated_at':time.time(),'test_opened':False})
        if not active and pending and time.time()>=deadline:
            write(RUN/'RUN_STATUS.json',{'state':'BUDGET_REACHED_RESUMABLE','pending':pending,'test_opened':False});return False
        if active or pending:time.sleep(5)
    return True
def summarize(datasets):
    summary={'datasets':{},'test_opened':False,'old_test_accessed':False,'independent_confirmation':False,'epochs':5}
    generic=('M3','MEAN','MAX','SHUFFLE','CAP','COS','GLOBAL_SHUFFLE','ONE_MAX')
    leads=[]
    for ds in datasets:
        rows=[read(RUN/'training'/ds/f'seed_{seed}'/arm/'result.json') for seed in range(3) for arm in ARMS]
        for seed in range(3):
            group=[r for r in rows if r['seed']==seed];ref=group[0]
            assert all(r['trace']==ref['trace'] and r['backbone_initial_hash']==ref['backbone_initial_hash'] and r['input_hashes']==ref['input_hashes'] for r in group),'PAIRED_DRIFT'
            assert len({r['adapter_initial_hash'] for r in group if r['arm']!='M3'})==1
        means={arm:{k:float(np.mean([r['validation'][k] for r in rows if r['arm']==arm])) for k in ('mrr','ce','hits10','hits20','auc')} for arm in ARMS}
        contrast={};passed={}
        for candidate,controls in [('A',generic+('A_RANDOM','A_SHUFFLE')),('B',generic+('B_NORECIP','B_NONULL','B_SHUFFLE'))]:
            contrast[candidate]={}
            for control in controls:
                cc={}
                for metric in ('mrr','ce','hits10','hits20','auc'):
                    delta=np.array([next(r['validation'][metric] for r in rows if r['seed']==seed and r['arm']==candidate)-next(r['validation'][metric] for r in rows if r['seed']==seed and r['arm']==control) for seed in range(3)])
                    sd=float(delta.std(ddof=1));mu=float(delta.mean());half=4.30265273*sd/np.sqrt(3)
                    cc[metric]={'mean':mu,'per_seed':delta.tolist(),'wins':int(np.sum(delta<0 if metric=='ce' else delta>0)),'sample_sd':sd,'descriptive_t95_interval':[mu-half,mu+half]}
                contrast[candidate][control]=cc
            passed[candidate]=all(contrast[candidate][c]['mrr']['mean']>=.002 and contrast[candidate][c]['mrr']['wins']>=2 for c in controls)
        summary['datasets'][ds]={'means':means,'contrasts':contrast,'screen_gate':passed,'seed_results':rows,'feature_audit':read(RUN/'features'/ds/'READY.json')}
    for candidate in ('A','B'):
        if any(summary['datasets'][d]['screen_gate'][candidate] for d in ('cora','pubmed')) and all(min(summary['datasets'][d]['contrasts'][candidate][c]['mrr']['mean'] for c in generic)>=-.001 for d in ('cora','pubmed')):leads.append(candidate)
    summary['screen_leads']=leads
    summary['decision']='PROVISIONAL_REQUIRES_CONVERGENCE_NEW_SEEDS_FRESH_SPLIT' if leads else 'NO_GO_MECHANISMS_DO_NOT_SURVIVE_STRONG_CONTROLS'
    summary['novelty']='UNCONFIRMED_MATCHING_LOCAL_SCALING_PRIOR_ART_RISK';summary['mechanism']='EXPLORATORY_SCREEN_ONLY' if leads else 'NOT_ESTABLISHED'
    write(RUN/'SUMMARY.json',summary)
    lines=['# Final screen report','',summary['decision'],'','Five-epoch final validation checkpoint. Reused canonical validation is exploratory. No test opened.','']
    for ds,obj in summary['datasets'].items():
        lines+=['## '+ds,'','| Arm | MRR | CE | Hits10 | Hits20 | AUC |','|---|---:|---:|---:|---:|---:|']
        for arm,m in obj['means'].items():lines.append('| '+arm+' | '+' | '.join(f'{m[k]:.8f}' for k in ('mrr','ce','hits10','hits20','auc'))+' |')
        for cand,cc in obj['contrasts'].items():
            lines+=['','### '+cand+' paired MRR differences','','| Control | Mean difference | Wins | Seeds 0/1/2 |','|---|---:|---:|---|']
            for ctrl,x in cc.items():
                d=x['mrr'];lines.append(f"| {ctrl} | {d['mean']:+.8f} | {d['wins']}/3 | {d['per_seed']} |")
    lines+=['','No A+B model was fitted. A/B must each survive controls before a combination can be considered.','If a lead exists, the next required stages are longer convergence, independent seeds and a newly constructed train-derived holdout; these are not represented as completed.','Matching and hubness correction are established concepts. No priority claim is made.']
    report='\n'.join(lines)+'\n';(TASK/'FINAL_REPORT.md').write_text(report,encoding='utf8');(TASK/'EXPERIMENT_LEDGER.md').write_text(report,encoding='utf8')
    (TASK/'BEST_CANDIDATE.md').write_text('# Candidate status\n\n'+summary['decision']+'\n\nScreen leads: '+str(leads)+'\n\nIndependent confirmation: NOT_RUN. Novelty: UNCONFIRMED.\n',encoding='utf8')
    return summary
def supervise():
    try:
        write(RUN/'SOURCE_AUDIT.json',audit());write(RUN/'SANITY.json',sanity())
        budget=RUN/'BUDGET.json'
        if not budget.exists():write(budget,{'started':time.time(),'deadline':time.time()+90*60,'soft_budget_minutes':90})
        deadline=read(budget)['deadline'];handoff('RUNNING','A/B definitions frozen before training. Preparing label-free features; then 90 paired screening jobs. No innovation conclusion yet.')
        for ds in ('cora','pubmed'):prepare(ds)
        if not batch([(ds,seed,arm) for seed in range(3) for ds in ('cora','pubmed') for arm in ARMS],deadline,'SCREEN'):
            handoff('BUDGET_REACHED_RESUMABLE','Preserve results. Screen incomplete. Goal remains unfinished.');return
        summary=summarize(('cora','pubmed'))
        if summary['screen_leads'] and time.time()<deadline:
            prepare('citeseer')
            if not batch([('citeseer',seed,arm) for seed in range(3) for arm in ARMS],deadline,'TRANSFER'):
                handoff('BUDGET_REACHED_RESUMABLE','Screen lead exists; transfer incomplete. Fresh-split and convergence confirmation still pending.');return
            summary=summarize(('cora','pubmed','citeseer'))
        state='SCREEN_COMPLETE_CONFIRMATION_PENDING' if summary['screen_leads'] else 'COMPLETE_NO_GO'
        write(RUN/'RUN_STATUS.json',{'state':state,'supervisor_pid':os.getpid(),'decision':summary['decision'],'complete_results':len(list((RUN/'training').glob('*/*/*/result.json'))),'test_opened':False,'updated_at':time.time()})
        handoff(state,summary['decision']+'; inspect SUMMARY and all controls. No automatic manuscript edit or test evaluation. If provisional: keep full goal pending until convergence/new-seed/fresh-split confirmation.');print('FINAL',state,flush=True)
    except BaseException as e:
        write(RUN/'RUN_STATUS.json',{'state':'FAILED','error':repr(e),'traceback':traceback.format_exc(),'test_opened':False});handoff('FAILED',repr(e));raise
if __name__=='__main__':
    if sys.argv[1]=='sanity':print(sanity())
    elif sys.argv[1]=='prepare':prepare(sys.argv[2])
    elif sys.argv[1]=='train':train(sys.argv[2],int(sys.argv[3]),sys.argv[4])
    elif sys.argv[1]=='supervise':supervise()

