"""Isolated real-training probe of exclusive semantic witness transport."""
import os
os.environ.setdefault('NUMBA_CACHE_DIR',os.path.join(os.path.dirname(os.path.abspath(__file__)),'runtime','numba_cache'))
for k,v in {'OMP_NUM_THREADS':'2','MKL_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'2','NUMBA_NUM_THREADS':'24','PYTHONDONTWRITEBYTECODE':'1','CUBLAS_WORKSPACE_CONFIG':':4096:8'}.items():os.environ.setdefault(k,v)
from pathlib import Path
import sys,json,time,hashlib,importlib.util,random,subprocess,traceback,signal
import numpy as np
from numba import njit,prange
ROOT=Path(__file__).resolve().parent.parent
TASK=Path(__file__).resolve().parent
RUN=TASK/'runtime'
HIST=ROOT/'result/PAPER_FINAL_EXPERIMENTS/runtime/dsr32'
ARMS=('M3','OT','MEAN','MAX','CAP','SHUFFLE')
DATASETS=('cora','pubmed')
STARTED=1791868650
DEADLINE=STARTED+90*60
EXPECTED={'HYPERGRAPH_RESEARCH/DSR_V32/scripts/run32.py':'ebc70ac5a954019c5a67822c4e6274fcd8abf27f9936d4aaa5532918f16a21ed','HYPERGRAPH_RESEARCH/PAPER_SPRINT_01/scripts/sprint01.py':'8a8e002c51891679b8cad2fc6f55de3342e93af39b0221ffa50d5ecc4072534d','src/dcdlp/models/dcdlp.py':'b0fcdb74e6c81f05bc45f82b3dcc15d2a0e606706475324be0c5ef94144baea0'}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def ah(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    t=p.with_name(p.name+'.tmp-'+str(os.getpid()))
    t.write_text(json.dumps(x,indent=2,allow_nan=False,default=lambda z:z.tolist() if isinstance(z,np.ndarray) else z.item() if isinstance(z,np.generic) else str(z))+'\n',encoding='utf8');os.replace(t,p)
def audit():
    assert ROOT.name=='DCDLP-main' and (ROOT/'pyproject.toml').is_file()
    assert all(sha(ROOT/k)==v for k,v in EXPECTED.items()),'FROZEN_SOURCE_CHANGED'
    freeze=TASK/'SOURCE_FREEZE.json'
    if freeze.exists():
        for name,digest in read(freeze)['files'].items():assert sha(TASK/name)==digest,'NEW_PROTOCOL_OR_SOURCE_CHANGED '+name
    free=__import__('shutil').disk_usage(ROOT).free
    assert free>2*1024**3,'DISK_HEADROOM_STOP'
    return {'workspace':'DCDLP-main','source_hashes':EXPECTED,'runner_sha256':sha(__file__),'disk_free_bytes':free,'test_opened':False}
def handoff(state,detail):
    (TASK/'C2C_HANDOFF.md').write_text('# Fast innovation search handoff\n\nC2C|HANDOFF\n\nSTATUS: '+state+'\nTASK: FAST_EVIDENCE_BASED_INNOVATION_DISCOVERY\nWORKSPACE: DCDLP-main\nWORKSPACE_VERIFICATION: LOCAL_GIT_AND_REMOTE_PATH_AUTHORIZED\nREMOTE_ROOT: /home/ubuntu/DCDLP-main\nENVIRONMENT: mei_env\nRUNNER: AUTONOMOUS_FAST_INNOVATION_SEARCH/search.py\nRUNTIME_STATUS: AUTONOMOUS_FAST_INNOVATION_SEARCH/runtime/RUN_STATUS.json\nI1_MODIFIED: NO\nI2_MODIFIED: NO\nOLD_TEST_ACCESSED: NO\nTEST_EVALUATED: NO\n\n'+detail+'\n\nResume only after inspecting actual supervisor/child PIDs and result files. Do not restart from a stale status file or timeout alone. Runner resume command: python -u AUTONOMOUS_FAST_INNOVATION_SEARCH/search.py supervise (in mei_env); completed result.json jobs and READY feature caches are reused.\n',encoding='utf8')
def inputs(phase,ds):
    assert ds in ('cora','pubmed','citeseer') and phase=='FINAL'
    folder='DSR_V32' if ds=='citeseer' else 'PBD_V30B'
    with np.load(ROOT/'HYPERGRAPH_RESEARCH'/folder/'sealed_inputs'/f'{ds}.npz',allow_pickle=False) as z:
        return {k:z[k].copy() for k in ('x','train','valid_pos','valid_neg')}
def frozen():
    path=ROOT/'HYPERGRAPH_RESEARCH/DSR_V32/scripts/run32.py'
    spec=importlib.util.spec_from_file_location('fast_frozen32',path)
    v=importlib.util.module_from_spec(spec);sys.modules[spec.name]=v;spec.loader.exec_module(v)
    v.inputs=inputs
    v.common=lambda phase,ds:HIST/'data/FINAL'/ds
    v.pbd_folder=lambda phase,ds:HIST/'features/FINAL'/ds
    v.ctx_folder=lambda phase,ds:HIST/'router_features/FINAL'/ds
    return v
def csr(n,edges):
    from scipy.sparse import coo_matrix
    ij=np.concatenate((edges,edges[:,::-1]),axis=0)
    a=coo_matrix((np.ones(len(ij)),(ij[:,0],ij[:,1])),shape=(n,n)).tocsr();a.sort_indices()
    return a.indptr.astype(np.int64),a.indices.astype(np.int64)
@njit(cache=True)
def has(ptr,mem,u,v):
    lo=ptr[u];hi=ptr[u+1]
    while lo<hi:
        mid=(lo+hi)//2
        if mem[mid]<v:lo=mid+1
        else:hi=mid
    return lo<ptr[u+1] and mem[lo]==v
@njit(cache=True)
def ot_direction(s):
    m,n=s.shape;k=np.exp(s/.2);u=np.ones(m);v=np.ones(n)
    for step in range(200):
        for i in range(m):
            t=0.
            for j in range(n):t+=k[i,j]*v[j]
            u[i]=(1./m)/max(t,1e-30)
        for j in range(n):
            t=0.
            for i in range(m):t+=k[i,j]*u[i]
            v[j]=(1./n)/max(t,1e-30)
        if step>=5:
            err=0.
            for i in range(m):
                rowmass=0.
                for j in range(n):rowmass+=u[i]*k[i,j]*v[j]
                err=max(err,abs(rowmass-1./m))
            if err<1e-8:break
    value=0.;error=0.;columns=np.zeros(n)
    for i in range(m):
        mass=0.
        for j in range(n):
            p=u[i]*k[i,j]*v[j];mass+=p;columns[j]+=p;value+=p*s[i,j]
        error=max(error,abs(mass-1./m))
    for j in range(n):error=max(error,abs(columns[j]-1./n))
    return value,error
@njit(cache=True)
def transport(s):
    a,e=ot_direction(s);b,f=ot_direction(s.T.copy());return .5*(a+b),max(e,f)
@njit(parallel=True,cache=True)
def features(ptr,mem,similarity,keys,n):
    out=np.zeros((len(keys),6),np.float32)
    for row in prange(len(keys)):
        u=keys[row]//n;v=keys[row]%n;out[row,0]=similarity[u,v]
        left=np.empty(ptr[u+1]-ptr[u],np.int64);right=np.empty(ptr[v+1]-ptr[v],np.int64);m=0;q=0
        for k in range(ptr[u],ptr[u+1]):
            a=mem[k]
            if a!=u and a!=v and not has(ptr,mem,v,a):left[m]=a;m+=1
        for k in range(ptr[v],ptr[v+1]):
            b=mem[k]
            if b!=u and b!=v and not has(ptr,mem,u,b):right[q]=b;q+=1
        if m==0 or q==0:continue
        s=np.empty((m,q),np.float64);mean=0.;rmax=0.;cmax=0.
        for i in range(m):
            best=-1.
            for j in range(q):
                s[i,j]=similarity[left[i],right[j]];mean+=s[i,j];best=max(best,s[i,j])
            rmax+=best
        for j in range(q):
            best=-1.
            for i in range(m):best=max(best,s[i,j])
            cmax+=best
        val,err=transport(s)
        out[row,1]=mean/(m*q);out[row,2]=.5*(rmax/m+cmax/q);out[row,3]=val;out[row,4]=1.;out[row,5]=err
    return out
def sanity():
    a=np.array([[1.,0,0],[1,0,0],[0,1,1]])
    b=np.array([[1.,1,0],[0,1,0],[0,0,1]])
    av,ae=transport(a);bv,be=transport(b)
    assert a.mean()==b.mean() and np.all(a.max(0)==b.max(0)) and np.all(a.max(1)==b.max(1))
    assert bv-av>.1 and max(ae,be)<1e-5,(av,bv,ae,be)
    n=7;edges=np.array([[0,1],[0,2],[1,2],[0,3],[0,4],[1,5],[1,6]],np.int64)
    x=np.random.RandomState(3401).normal(size=(n,5));x/=np.linalg.norm(x,axis=1,keepdims=True);s=(x@x.T).astype(np.float32)
    ptr,mem=csr(n,edges);keys=np.array([1,n],np.int64)
    z=features(ptr,mem,s,keys,n)
    p2,m2=csr(n,edges[1:]);deleted=features(p2,m2,s,keys,n)
    assert np.allclose(z,z[::-1],rtol=0,atol=1e-7) and np.array_equal(z,deleted)
    perm=np.array([4,2,6,1,5,0,3]);ep=perm[edges];sp=np.empty_like(s);sp[np.ix_(perm,perm)]=s
    pp,mp=csr(n,ep);zp=features(pp,mp,sp,np.array([perm[0]*n+perm[1]],np.int64),n)
    assert np.allclose(z[0],zp[0],atol=1e-7,rtol=0)
    # Independent NumPy Sinkhorn reference, with more iterations.
    K=np.exp(b/.2);u=np.ones(3);v=np.ones(3)
    for _ in range(1000):u=(1/3)/(K@v);v=(1/3)/(K.T@u)
    ref=float(np.sum((u[:,None]*K*v)*b));assert abs(ref-bv)<1e-5
    return {'state':'PASS','endpoint_swap_error':float(abs(z[0]-z[1]).max()),'target_deletion_exact':True,'node_permutation_tolerance':1e-7,'toy_A_transport':av,'toy_B_transport':bv,'same_mean_and_chamfer':True,'reference_error':abs(ref-bv)}
def prepare(ds):
    audit();dest=RUN/'features'/ds;dest.mkdir(parents=True,exist_ok=True)
    if (dest/'READY.json').exists():return read(dest/'READY.json')
    import torch
    start=time.time();a=inputs('FINAL',ds);n=len(a['x']);ptr,mem=csr(n,a['train']);deg=np.diff(ptr)
    x=torch.as_tensor(a['x'],device='cuda',dtype=torch.float32)
    x=x/torch.linalg.vector_norm(x,dim=1,keepdim=True).clamp_min(1e-12)
    with torch.no_grad():s=(x@x.T).cpu().numpy()
    s=(s+s.T)*.5;del x;torch.cuda.empty_cache()
    records={};train_raw=None;frequency=None
    for split in ('train','valid'):
        with np.load(HIST/'data/FINAL'/ds/f'{split}_features.npz') as z:
            keys=z['keys'];graph=z['graph'];freq=z['frequency'] if split=='train' else None
        raw=np.empty((len(keys),6),np.float32)
        for begin in range(0,len(keys),100000):
            end=min(begin+100000,len(keys));raw[begin:end]=features(ptr,mem,s,keys[begin:end],n)
            write(dest/'progress.json',{'state':'FEATURES_RUNNING','split':split,'completed':end,'total':len(keys),'elapsed_seconds':time.time()-start})
            print('FEATURES',ds,split,end,len(keys),time.time()-start,flush=True)
        assert np.isfinite(raw).all()
        assert float(raw[:,5].max())<1e-5,'TRANSPORT_MARGINAL_ACCURACY_FAILURE'
        # Fixed label-free conditional permutation: masked degree, GRAPH and endpoint cosine.
        u=keys//n;v=keys%n;present=np.fromiter((has(ptr,mem,int(i),int(j)) for i,j in zip(u,v)),bool,count=len(keys))
        du=deg[u]-present;dv=deg[v]-present;db=np.sort(np.floor(np.log2(np.c_[du,dv]+1)).astype(np.int64),axis=1)
        strata=np.c_[db,np.floor(graph[:,0]).astype(np.int64),np.floor(raw[:,0]*20).astype(np.int64)]
        _,gid=np.unique(strata,axis=0,return_inverse=True)
        h=keys.astype(np.uint64)*np.uint64(6364136223846793005)+np.uint64(1442695040888963407)
        order=np.lexsort((h,gid));endgroup=np.r_[gid[order][1:]!=gid[order][:-1],True];starts=np.r_[0,np.flatnonzero(endgroup)[:-1]+1]
        donor=np.empty(len(keys),np.int64);donor[order]=np.roll(order,-1);donor[order[endgroup]]=order[starts]
        assert np.array_equal(np.sort(donor),np.arange(len(keys)))
        changed=raw[:,3]!=raw[donor,3];eligible=raw[:,4]>0
        records[split]={'rows':len(keys),'eligible_fraction':float(eligible.mean()),'transport_std':float(raw[:,3].std()),'transport_quantiles':np.quantile(raw[:,3],[0,.5,.9,.99,1]).tolist(),'max_marginal_error':float(raw[:,5].max()),'shuffle_changed_fraction':float(changed.mean()),'shuffle_changed_informative_fraction':float(changed[eligible].mean()) if eligible.any() else 0.,'labels_used':False}
        np.savez_compressed(dest/f'{split}.npz',keys=keys,raw=raw,donor=donor)
        if split=='train':train_raw=raw;frequency=freq
    norms={}
    for seed in range(3):
        w=frequency[:,seed].astype(np.float64);xx=train_raw[:,:4].astype(np.float64)
        mu=np.sum(xx*w[:,None],axis=0)/w.sum();sd=np.sqrt(np.sum((xx-mu)**2*w[:,None],axis=0)/w.sum()).clip(1e-6)
        norms[str(seed)]={'mean':mu.tolist(),'std':sd.tolist(),'training_occurrences':float(w.sum())}
    write(dest/'norm.json',norms)
    ready={'state':'PASS','dataset':ds,'records':records,'normalization':'seed-specific train occurrences only','preprocess_seconds':time.time()-start,'input_hashes':{k:ah(a[k]) for k in ('x','train')},'test_opened':False,'validation_labels_for_feature_design':False}
    write(dest/'READY.json',ready);return ready
def train(ds,seed,arm):
    audit();v=frozen();torch=v.torch;nn=v.nn;torch.set_num_threads(2)
    target=RUN/'training'/ds/f'seed_{seed}'/arm;target.mkdir(parents=True,exist_ok=True)
    if (target/'result.json').exists():return read(target/'result.json')
    stores={sp:v.Store('FINAL',ds,sp,seed) for sp in ('train','valid')}
    extra={};norm=read(RUN/'features'/ds/'norm.json')[str(seed)]
    for sp in stores:
        with np.load(RUN/'features'/ds/f'{sp}.npz') as z:
            assert np.array_equal(z['keys'],stores[sp].keys.cpu().numpy());raw=z['raw'];donor=z['donor']
        col={'MEAN':1,'MAX':2,'OT':3,'SHUFFLE':3}.get(arm,3)
        vals=raw[:,[0,col]].astype(np.float64)
        if arm=='SHUFFLE':vals[:,1]=raw[donor,3]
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
def summarize(datasets):
    result={'state':'SCREEN_COMPLETE','datasets':{},'test_opened':False,'new_training':True,'independent_confirmation':False}
    for ds in datasets:
        rows=[read(RUN/'training'/ds/f'seed_{seed}'/arm/'result.json') for seed in range(3) for arm in ARMS]
        means={arm:{k:float(np.mean([r['validation'][k] for r in rows if r['arm']==arm])) for k in ('mrr','ce','hits10','hits20','auc')} for arm in ARMS}
        paired={}
        for seed in range(3):
            rr=[r for r in rows if r['seed']==seed];ref=next(r for r in rr if r['arm']=='M3')
            assert all(r['trace']==ref['trace'] and r['backbone_initial_hash']==ref['backbone_initial_hash'] and r['input_hashes']==ref['input_hashes'] for r in rr),'PAIRED_TRAJECTORY_DRIFT'
            assert len({r['adapter_initial_hash'] for r in rr if r['arm']!='M3'})==1,'ADAPTER_INITIALIZATION_DRIFT'
        for control in ARMS:
            if control=='OT':continue
            delta=[next(r['validation']['mrr'] for r in rows if r['seed']==seed and r['arm']=='OT')-next(r['validation']['mrr'] for r in rows if r['seed']==seed and r['arm']==control) for seed in range(3)]
            paired[control]={'mean':float(np.mean(delta)),'sample_sd':float(np.std(delta,ddof=1)),'wins':int(np.sum(np.asarray(delta)>0)),'per_seed':delta}
        lead=all(x['mean']>0 for x in paired.values()) and paired['M3']['wins']>=2
        result['datasets'][ds]={'means':means,'paired_OT_minus_control_MRR':paired,'seed_results':rows,'lead':lead,'preprocessing':read(RUN/'features'/ds/'READY.json')}
    result['lead_on_screen']=any(result['datasets'][ds]['lead'] for ds in DATASETS)
    result['decision']='PROVISIONAL_SCREEN_SIGNAL_REQUIRES_FRESH_CONFIRMATION' if result['lead_on_screen'] else 'NO_VALIDATED_INNOVATION_FOUND'
    result['mechanism']='UNRESOLVED' if result['lead_on_screen'] else 'NOT_ESTABLISHED_IN_THIS_SCREEN'
    result['external_dataset']='NOT_RUN';result['novelty']='NOT_CONFIRMED_OT_PRIOR_ART_RISK'
    result['elapsed_wall_seconds_since_goal_start']=time.time()-STARTED
    write(RUN/'SUMMARY.json',result)
    lines=['# Real-training results','',f"Decision: {result['decision']}",'','Validation only; canonical split reused, not blind confirmation. No formal test opened.','', '| Dataset | Arm | MRR | CE | Hits10 | Hits20 | AUC |','|---|---|---:|---:|---:|---:|---:|']
    for ds,obj in result['datasets'].items():
        for arm,m in obj['means'].items():lines.append('| '+ds+' | '+arm+' | '+' | '.join(f'{m[k]:.8f}' for k in ('mrr','ce','hits10','hits20','auc'))+' |')
        lines.extend(['',f'## {ds} paired OT minus controls','', '| Control | Mean ΔMRR | Paired wins | Per-seed ΔMRR |','|---|---:|---:|---|'])
        for arm,d in obj['paired_OT_minus_control_MRR'].items():lines.append(f"| {arm} | {d['mean']:.8f} | {d['wins']}/3 | {d['per_seed']} |")
    lines.extend(['','All adapter arms have33extra connected parameters with identical initial weights and head zero initialization. M3 has no extra head. All paired negative schedules, input hashes, optimizer RNG states and minibatch order were checked.','', 'Mechanism and originality require separate judgement. A score improvement alone cannot establish OT novelty. Any lead must be rechecked on a fresh train-derived split and preferably an independent graph; no external-data generalization is established.'])
    text='\n'.join(lines)+'\n';(TASK/'EXPERIMENT_LEDGER.md').write_text(text,encoding='utf8');(TASK/'FINAL_REPORT.md').write_text(text,encoding='utf8')
    (TASK/'BEST_CANDIDATE.md').write_text('# F1 status\n\n'+result['decision']+'\n\n'+result['mechanism']+'\n\nSee HYPOTHESES.md for frozen operator, runtime/SUMMARY.json for complete per-seed real-training evidence. No new method is declared paper-ready.\n',encoding='utf8')
    return result
def batch(tasks,label):
    pending=[t for t in tasks if not (RUN/'training'/t[0]/f'seed_{t[1]}'/t[2]/'result.json').exists()];active=[];done=0
    while pending or active:
        while pending and len(active)<4 and time.time()<DEADLINE:
            ds,seed,arm=pending.pop(0);log=RUN/'logs'/f'{ds}_{seed}_{arm}.log';log.parent.mkdir(parents=True,exist_ok=True)
            with log.open('w') as f:proc=subprocess.Popen([sys.executable,'-u',str(Path(__file__)),'train',ds,str(seed),arm],stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
            active.append((proc,ds,seed,arm,time.time(),str(log)))
        failures=[]
        for item in active[:]:
            proc,ds,seed,arm,started,log=item
            if proc.poll() is None and time.time()-started>1800:os.killpg(proc.pid,signal.SIGTERM)
            if proc.poll() is not None:
                active.remove(item);done+=1
                if proc.returncode!=0:failures.append({'dataset':ds,'seed':seed,'arm':arm,'exit':proc.returncode,'log':log})
        if failures:
            write(RUN/'FAILURES.json',failures)
            for proc,*_ in active:
                if proc.poll() is None:os.killpg(proc.pid,signal.SIGTERM)
            raise RuntimeError('TRAINING_JOB_FAILURE_SEE_FAILURES_JSON')
        write(RUN/'RUN_STATUS.json',{'state':'RUNNING','stage':label,'supervisor_pid':os.getpid(),'finished_this_launch':done,'queued':len(pending),'active':[{'pid':p.pid,'dataset':ds,'seed':seed,'arm':arm,'started_at':st,'log':log} for p,ds,seed,arm,st,log in active],'updated_at':time.time(),'deadline':DEADLINE,'test_opened':False})
        if not active and pending and time.time()>=DEADLINE:
            write(RUN/'RUN_STATUS.json',{'state':'BUDGET_REACHED_RESUMABLE','pending':pending,'updated_at':time.time(),'test_opened':False});return False
        if active or pending:time.sleep(10)
    return True
def supervise():
    try:
        handoff('RUNNING','Background supervisor preparing exact features, then36paired five-epoch real-training jobs. No claim of effectiveness yet. User asked to stop the session after stable launch; no long-term monitoring promised.')
        write(RUN/'SOURCE_AUDIT.json',audit());write(RUN/'SANITY.json',sanity())
        for ds in DATASETS:prepare(ds)
        tasks=[(ds,seed,arm) for seed in range(3) for ds in DATASETS for arm in ARMS]
        if not batch(tasks,'PAIRED_SCREEN'):
            handoff('BUDGET_REACHED_RESUMABLE','Screen incomplete; preserve finished jobs and inspect runtime/RUN_STATUS.json pending list. No innovation decision. Original first-round deadline is fixed; continuation requires an explicitly recorded new budget, not silent extension.');return
        result=summarize(DATASETS)
        if result['lead_on_screen'] and time.time()<DEADLINE:
            prepare('citeseer')
            if not batch([('citeseer',seed,arm) for seed in range(3) for arm in ARMS],'FIXED_TRANSFER'):
                handoff('SCREEN_COMPLETE_TRANSFER_BUDGET_REACHED','Screen results in runtime/SUMMARY.json; CiteSeer transfer incomplete, fresh confirmation and external validation not run.');return
            result=summarize(('cora','pubmed','citeseer'))
        write(RUN/'RUN_STATUS.json',{'state':'COMPLETE','decision':result['decision'],'supervisor_pid':os.getpid(),'updated_at':time.time(),'test_opened':False,'next_step':'REVIEW_RESULTS_AND_PREREGISTER_FRESH_CONFIRMATION' if result['lead_on_screen'] else 'REVIEW_NEGATIVE_SCREEN'})
        handoff('SCREEN_COMPLETE',result['decision']+'; review real per-seed results, matching controls and feature audits. No external graph or fresh-split confirmation yet. No automatic test evaluation.')
        print('C2C|STAGE1_EXECUTED',result['decision'],flush=True)
    except BaseException as exc:
        handoff('FAILED',repr(exc)+'; inspect runtime/RUN_STATUS.json and job logs. Failure is not an algorithmic negative result.')
        write(RUN/'RUN_STATUS.json',{'state':'FAILED','error':repr(exc),'traceback':traceback.format_exc(),'updated_at':time.time(),'test_opened':False});raise
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='sanity':print(sanity())
    elif mode=='prepare':prepare(sys.argv[2])
    elif mode=='train':train(sys.argv[2],int(sys.argv[3]),sys.argv[4])
    elif mode=='supervise':supervise()
