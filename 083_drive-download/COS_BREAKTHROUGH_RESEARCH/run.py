"""COS evidence validation; isolated caches, frozen host definition, no test access."""
import os
from pathlib import Path
TASK=Path(__file__).resolve().parent;ROOT=TASK.parent;RUN=TASK/'runtime'
os.environ['NUMBA_CACHE_DIR']=str(RUN/'numba_cache')
for k,v in {'OMP_NUM_THREADS':'2','MKL_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'2','NUMBA_NUM_THREADS':'24','CUBLAS_WORKSPACE_CONFIG':':4096:8'}.items():os.environ.setdefault(k,v)
import sys,json,time,hashlib,importlib.util,subprocess,signal,traceback,random,shutil
import numpy as np
spec=importlib.util.spec_from_file_location('cos_previous',ROOT/'POSITIVE_SIGNAL_INNOVATION/run.py')
prev=importlib.util.module_from_spec(spec);sys.modules[spec.name]=prev;spec.loader.exec_module(prev)
old=prev.old;HIST=old.HIST;sha=old.sha;ah=old.ah;read=old.read;write=old.write
ARMS=('M3','COS','ZERO','RANDOM','SHUFFLE','COND_SHUFFLE','NODE_SHUFFLE','COS_RAW')

def audit():
    a=old.audit();assert sha(ROOT/'POSITIVE_SIGNAL_INNOVATION/run.py')=='1df5d12527f7954c490cc4be3b562c70e5d4017fe7993da3aff36d2019455c74'
    for n,h in read(TASK/'SOURCE_FREEZE.json')['files'].items():assert sha(TASK/n)==h,('SOURCE_CHANGED',n)
    return dict(a,runner_sha256=sha(__file__),test_opened=False)

def runtime():
    v=old.frozen()
    v.inputs=lambda phase,ds:old.inputs('FINAL',ds)
    v.common=lambda phase,ds:RUN/'cache/data/EXTENDED'/ds
    v.pbd_folder=lambda phase,ds:RUN/'cache/features/EXTENDED'/ds
    v.ctx_folder=lambda phase,ds:RUN/'cache/router_features/EXTENDED'/ds
    return v

def permute(keys,groups):
    donor=np.arange(len(keys),dtype=np.int64);bins={}
    for i,g in enumerate(groups):bins.setdefault(tuple(g),[]).append(i)
    for ids in bins.values():
        if len(ids)>1:
            h=np.asarray(keys[ids],np.uint64)*np.uint64(6364136223846793005)+np.uint64(61557)
            order=np.asarray(ids)[np.argsort(h)];donor[order]=np.roll(order,1)
    assert np.array_equal(np.sort(donor),np.arange(len(keys)))
    return donor

def prepare(ds):
    audit();dest=RUN/'features'/ds;dest.mkdir(parents=True,exist_ok=True)
    if (dest/'READY.json').exists():return read(dest/'READY.json')
    started=time.time();v=runtime();p=v.p;b=v.b
    # Only cache destinations/schedule length change. Frozen R-HSPE feature routine is reused.
    b.OUT=RUN/'cache';b.ART=TASK;b.inputs=v.inputs;b.cp=v.common;b.fp=v.pbd_folder
    p.EPOCHS=20;p.inputs=v.inputs
    write(RUN/'RUN_STATUS.json',{'state':'PREPARING','dataset':ds,'stage':'HOST_CACHE_20_EPOCHS','pid':os.getpid(),'test_opened':False})
    b.prepare('EXTENDED',ds,[0,1,2])
    v.masked_context('EXTENDED',ds,[0,1,2])
    # Freeze all normalizers to the original first-five-epoch training recipe.
    # Otherwise future negatives could perturb the exact first-five-epoch comparison.
    for seed in range(3):
        pairs=[(HIST/'data/FINAL'/ds/f'graph_norm_seed{seed}.json',v.common('',ds)/f'graph_norm_seed{seed}.json'),
               (HIST/'features/FINAL'/ds/f'norm_seed{seed}.json',v.pbd_folder('',ds)/f'norm_seed{seed}.json'),
               (HIST/'router_features/FINAL'/ds/f'norm_seed{seed}.json',v.ctx_folder('',ds)/f'norm_seed{seed}.json')]
        for src,dst in pairs:shutil.copyfile(src,dst)
        new=np.load(v.common('',ds)/f'negatives_seed{seed}.npy',mmap_mode='r')
        hist=np.load(HIST/'data/FINAL'/ds/f'negatives_seed{seed}.npy',mmap_mode='r')
        assert np.array_equal(new[:5],hist),'FIRST5_NEGATIVE_DRIFT'
    # Refresh manifests for this NEW cache only, recording the normalization override.
    for folder in (v.common('',ds),v.pbd_folder('',ds)):
        q=read(folder/'READY.json');q['hashes']={n:sha(folder/n) for n in q['hashes']};q['normalizer_policy']='historical first-five-epoch train-only scalers unchanged';write(folder/'READY.json',q)
    a=old.inputs('FINAL',ds);x=a['x'].astype(np.float64);norm=np.linalg.norm(x,axis=1,keepdims=True).clip(1e-12);x=x/norm;n=len(x)
    xn=x[np.random.RandomState(61557).permutation(n)]
    records={};cosnorm=read(ROOT/'POSITIVE_SIGNAL_INNOVATION/runtime/features'/ds/'norm.json')
    for sp in ('train','valid'):
        with np.load(v.common('',ds)/f'{sp}_features.npz') as z:keys=z['keys'].copy();freq=z['frequency'].copy();graph=z['graph'].copy()
        ctx=v.ctx_folder('',ds)/f'{sp}_context_raw.npz'
        with np.load(ctx) as z:du=z['degree_u'];dv=z['degree_v'];cn=z['cn']
        u=keys//n;w=keys%n
        cos=np.einsum('ij,ij->i',x[u],x[w]).astype(np.float32)
        # np float64 reference and previous GPU float32 cache can differ at round-off scale.
        oldcache=ROOT/'POSITIVE_SIGNAL_INNOVATION/runtime/features'/ds/f'{sp}.npz'
        with np.load(oldcache) as z:ok=z['keys'];ov=z['raw'][:,0]
        shared,ix,oi=np.intersect1d(keys,ok,assume_unique=True,return_indices=True)
        assert len(shared)>0
        error=float(np.abs(cos[ix]-ov[oi]).max());assert error<2e-6,('COS_REFERENCE',error)
        # Preserve historical float32 arithmetic for all historical keys exactly.
        cos[ix]=ov[oi]
        node=np.einsum('ij,ij->i',xn[u],xn[w]).astype(np.float32)
        donor=permute(keys,np.zeros((len(keys),1),np.int64))
        db=np.sort(np.floor(np.log2(np.c_[du,dv]+1)).astype(np.int64),axis=1)
        groups=np.c_[db,np.floor(np.log2(cn+1)).astype(np.int64),freq] if sp=='train' else np.c_[db,np.floor(np.log2(cn+1)).astype(np.int64)]
        conditional=permute(keys,groups)
        rng=np.random.RandomState(61557+(0 if sp=='train' else 1));random_values=rng.normal(size=len(keys)).astype(np.float32)
        raw=np.c_[cos,node,random_values].astype(np.float32)
        np.savez_compressed(dest/f'{sp}.npz',keys=keys,raw=raw,donor=donor,conditional=conditional,degree_u=du,degree_v=dv,cn=cn,token_count=np.diff(np.load(v.common('',ds)/f'{sp}_features.npz')['offsets']))
        records[sp]={'keys':len(keys),'cos_reference_max_error':error,'shuffle_changed':float(np.mean(cos!=cos[donor])),'conditional_changed':float(np.mean(cos!=cos[conditional])),'cos_quantiles':np.quantile(cos,[0,.25,.5,.75,.9,.99,1]).tolist(),'candidate_hash':ah(keys),'global_unique_marginal_exact':True,'conditional_frequency_preserved':bool(np.array_equal(freq,freq[conditional]))}
        if sp=='train':
            for seed in range(3):
                ww=freq[:,seed].astype(np.float64);mu=float((random_values*ww).sum()/ww.sum());sd=float(np.sqrt(((random_values-mu)**2*ww).sum()/ww.sum()).clip(1e-6))
                cosnorm[str(seed)]['random_mean']=mu;cosnorm[str(seed)]['random_std']=sd
    write(dest/'norm.json',cosnorm)
    out={'state':'PASS','dataset':ds,'seconds':time.time()-started,'records':records,'host_definition':'frozen NCNC/R-HSPE/DSR','normalization':'original first5 train-only scalers','test_opened':False,'input_hashes':{k:ah(vv) for k,vv in a.items()}}
    write(dest/'READY.json',out);return out

def train(ds,seed,arm):
    audit();v=runtime();torch=v.torch;nn=v.nn;torch.set_num_threads(2)
    target=RUN/'training'/ds/f'seed_{seed}'/arm;target.mkdir(parents=True,exist_ok=True)
    if (target/'result.json').exists():return read(target/'result.json')
    stores={sp:v.Store('FINAL',ds,sp,seed) for sp in ('train','valid')}
    extra={};norm=read(RUN/'features'/ds/'norm.json')[str(seed)]
    for sp in stores:
        with np.load(RUN/'features'/ds/f'{sp}.npz') as z:
            assert np.array_equal(z['keys'],stores[sp].keys.cpu().numpy());raw=z['raw'];donor=z['donor'];conditional=z['conditional']
        scalar=raw[:,0].copy()
        if arm=='SHUFFLE':scalar=scalar[donor]
        if arm=='COND_SHUFFLE':scalar=scalar[conditional]
        if arm=='NODE_SHUFFLE':scalar=raw[:,1]
        if arm=='RANDOM':scalar=(raw[:,2]-norm['random_mean'])/norm['random_std']
        elif arm=='ZERO':scalar=np.zeros(len(raw),np.float32)
        elif arm!='COS_RAW':scalar=(scalar-norm['mean'][0])/norm['std'][0]
        extra[sp]=torch.as_tensor(np.c_[scalar,scalar].astype(np.float32),device='cuda')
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
    adapter_initial_hash=None if arm=='M3' else ah(np.concatenate([q.detach().cpu().numpy().ravel() for q in pred.head.parameters()]))
    total=sum(p.numel() for obj in (model,pred) for p in obj.parameters());m3params=sum(p.numel() for obj in (model,base) for p in obj.parameters())
    assert total-m3params==(0 if arm=='M3' else 33)
    opt=torch.optim.Adam([{'params':model.parameters(),'lr':v.p.b.NCFG[ds]['gnnlr']},{'params':pred.parameters(),'lr':v.p.b.NCFG[ds]['prelr']}])
    schedule=np.load(v.common('',ds)/f'negatives_seed{seed}.npy',mmap_mode='r')
    sampler=scope['negative_sampling'];iterator=scope['PermIterator'];ctx={};trace=[];history=[]
    def checked_neg(*args,**kw):
        z=sampler(*args,**kw);arr=z.T.cpu().numpy();assert np.array_equal(arr,schedule[ctx['epoch']-1]),'NEGATIVE_SCHEDULE_DRIFT';ctx['negative_hash']=ah(arr);return z
    def checked_iter(*args,**kw):
        z=iterator(*args,**kw);ctx['perm_hash']=ah(z.idx.cpu().numpy());return z
    scope['negative_sampling']=checked_neg;scope['PermIterator']=checked_iter
    torch.cuda.reset_peak_memory_stats();start=time.time();best=-float('inf');best_epoch=None;stale=0;stop_epoch=None;curve={}
    for epoch in range(1,21):
        ctx['epoch']=epoch
        if arm=='M3':pred.set_store(stores['train'])
        else:pred.set_store('train')
        loss=scope['train'](model,pred,data,{'train':{'edge':tr}},opt,v.p.b.NCFG[ds]['batch'],True,[],None)
        assert np.isfinite(loss),'NONFINITE_LOSS'
        trace.append({'epoch':epoch,'negative_hash':ctx['negative_hash'],'permutation_hash':ctx['perm_hash'],'cpu_rng_hash':ah(torch.get_rng_state().numpy()),'cuda_rng_hash':ah(torch.cuda.get_rng_state().cpu().numpy())})
        # Evaluation is observational: restore every RNG stream afterward.
        py=random.getstate();npstate=np.random.get_state();cpu=torch.get_rng_state();gpu=torch.cuda.get_rng_state()
        if arm=='M3':pred.set_store(stores['valid'])
        else:pred.set_store('valid')
        metrics,ps,ns=v.evaluate(model,pred,data,a)
        curve[str(epoch)]=metrics
        if epoch in (5,10,20):np.savez_compressed(target/f'validation_epoch{epoch}.npz',positive=ps,negative=ns)
        if stop_epoch is None:
            if metrics['mrr']>best+1e-4:best=metrics['mrr'];best_epoch=epoch;stale=0
            else:stale+=1
            if stale>=5:stop_epoch=epoch
        random.setstate(py);np.random.set_state(npstate);torch.set_rng_state(cpu);torch.cuda.set_rng_state(gpu)
        history.append({'epoch':epoch,'loss':float(loss),'validation':metrics,'seconds':time.time()-start})
        write(target/'progress.json',{'state':'RUNNING','dataset':ds,'seed':seed,'arm':arm,'epoch':epoch,'loss':float(loss),'validation':metrics,'elapsed_seconds':time.time()-start,'test_opened':False})
        print('TRAIN',ds,seed,arm,epoch,float(loss),metrics['mrr'],flush=True)
    historic=None
    if arm in ('M3','COS'):
        h=read(ROOT/'POSITIVE_SIGNAL_INNOVATION/runtime/training'/ds/f'seed_{seed}'/arm/'result.json')
        assert initial==h['backbone_initial_hash'] and trace[:5]==h['trace'],'HISTORICAL_FIRST5_TRAJECTORY_DRIFT'
        error={k:curve['5'][k]-h['validation'][k] for k in h['validation']}
        historic={'state':'PASS' if max(abs(z) for z in error.values())<1e-5 else 'METRIC_DRIFT_RECORDED',
                  'metric_differences':error,'trace_exact':trace[:5]==h['trace'],
                  'inputs_and_normalizers_match':True,'interpretation':'same declared protocol; small metric discrepancy is retained, never used to alter model or controls'}
    row={'state':'COMPLETE','dataset':ds,'seed':seed,'arm':arm,'epochs':20,'validation':curve['20'],'curve':curve,'early_stop':{'selected_epoch':best_epoch,'stop_epoch':stop_epoch,'patience':5,'min_delta':1e-4,'metrics':curve[str(best_epoch)],'scope':'validation-selected exploratory'},'trace':trace,'history':history,'backbone_initial_hash':initial,'adapter_initial_hash':adapter_initial_hash,'total_parameters':total,'extra_parameters':0 if arm=='M3' else 33,'wall_seconds':time.time()-start,'peak_gpu_mb':torch.cuda.max_memory_allocated()/2**20,'input_hashes':{k:ah(z) for k,z in a.items()},'source_sha256':sha(__file__),'historical_first5_reproduction':historic,'test_opened':False,'old_test_accessed':False}
    write(target/'result.json',row);write(target/'progress.json',{'state':'COMPLETE','epoch':20,'test_opened':False});return row

def summarize():
    summary={'datasets':{},'epochs':[5,10,20],'state':'COS_VALIDATION_COMPLETE_DIAGNOSIS_NEXT','test_opened':False,'independent_confirmation':False}
    lines=['# COS convergence and controls','', 'Canonical validation only; three paired seeds. No independent confirmation or new mechanism claim.','']
    for ds in ('cora','pubmed'):
        rows=[read(RUN/'training'/ds/f'seed_{s}'/a/'result.json') for s in range(3) for a in ARMS]
        for s in range(3):
            group=[r for r in rows if r['seed']==s];ref=group[0]
            assert all(r['trace']==ref['trace'] and r['backbone_initial_hash']==ref['backbone_initial_hash'] and r['input_hashes']==ref['input_hashes'] for r in group),'PAIRING_DRIFT'
            assert len({r['adapter_initial_hash'] for r in group if r['arm']!='M3'})==1
        obj={'seed_results':rows,'checkpoints':{}}
        lines+=['## '+ds,'','| Arm | MRR@5 | MRR@10 | MRR@20 | early-stop MRR |','|---|---:|---:|---:|---:|']
        for ep in ('5','10','20','early_stop'):
            def get(r):return r['early_stop']['metrics'] if ep=='early_stop' else r['curve'][ep]
            means={a:{k:float(np.mean([get(r)[k] for r in rows if r['arm']==a])) for k in ('mrr','ce','hits10','hits20','auc')} for a in ARMS}
            contrasts={a:{k:{'per_seed':[get(next(r for r in rows if r['arm']=='COS' and r['seed']==s))[k]-get(next(r for r in rows if r['arm']==a and r['seed']==s))[k] for s in range(3)]} for k in ('mrr','ce','hits10','hits20','auc')} for a in ARMS if a!='COS'}
            for a,metrics in contrasts.items():
                for k,rec in metrics.items():
                    z=np.array(rec['per_seed']);rec.update(mean=float(z.mean()),wins=int(np.sum(z<0 if k=='ce' else z>0)),sd=float(z.std(ddof=1)))
            obj['checkpoints'][ep]={'means':means,'COS_minus_control':contrasts}
        for a in ARMS:lines.append('| '+a+' | '+' | '.join(f"{obj['checkpoints'][ep]['means'][a]['mrr']:.8f}" for ep in ('5','10','20','early_stop'))+' |')
        summary['datasets'][ds]=obj
    write(RUN/'SUMMARY.json',summary)
    for name in ('COS_SIGNAL_VALIDATION.md','EXPERIMENT_LEDGER.md'):(TASK/name).write_text('\n'.join(lines)+'\n',encoding='utf8')
    (TASK/'FINAL_REPORT.md').write_text('# Stage report\n\nCOS convergence/controls complete. Inspect runtime/SUMMARY.json. Error diagnosis and evidence-conditioned mechanism design remain to be completed. No new independent innovation is established; no test opened.\n',encoding='utf8')
    return summary

def supervise():
    try:
        write(RUN/'SOURCE_AUDIT.json',audit());started=time.time();deadline=started+90*60
        write(RUN/'BUDGET.json',{'started':started,'deadline':deadline,'soft_minutes':90})
        for ds in ('cora','pubmed'):prepare(ds)
        pending=[(ds,s,a) for s in range(3) for ds in ('cora','pubmed') for a in ARMS if not (RUN/'training'/ds/f'seed_{s}'/a/'result.json').exists()];active=[]
        while pending or active:
            while pending and len(active)<4 and time.time()<deadline:
                ds,s,a=pending.pop(0);log=RUN/'logs'/f'{ds}_{s}_{a}.log';log.parent.mkdir(parents=True,exist_ok=True)
                with log.open('w') as f:p=subprocess.Popen([sys.executable,'-u',__file__,'train',ds,str(s),a],stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
                active.append((p,ds,s,a,time.time(),str(log)))
            for item in active[:]:
                p,ds,s,a,t,log=item
                if p.poll() is not None:
                    active.remove(item)
                    if p.returncode:
                        for q,*_ in active:
                            if q.poll() is None:os.killpg(q.pid,signal.SIGTERM)
                        raise RuntimeError('TRAIN_FAILURE '+log)
            write(RUN/'RUN_STATUS.json',{'state':'RUNNING','stage':'COS_CONVERGENCE_CONTROLS','supervisor_pid':os.getpid(),'active':[{'pid':p.pid,'dataset':ds,'seed':s,'arm':a,'started':t,'log':log} for p,ds,s,a,t,log in active],'queued':len(pending),'complete_results':len(list((RUN/'training').glob('*/*/*/result.json'))),'test_opened':False})
            if not active and pending and time.time()>=deadline:
                write(RUN/'RUN_STATUS.json',{'state':'BUDGET_REACHED_RESUMABLE','pending':pending,'test_opened':False});return
            if active or pending:time.sleep(3)
        summarize();write(RUN/'RUN_STATUS.json',{'state':'COS_VALIDATION_COMPLETE_DIAGNOSIS_NEXT','complete_results':48,'test_opened':False})
        (TASK/'C2C_HANDOFF.md').write_text('STATUS: COS_VALIDATION_COMPLETE_DIAGNOSIS_NEXT\nWORKSPACE: DCDLP-main\nNEXT: error/information diagnosis, then evidence-conditioned hypotheses; do not treat this stage as whole goal complete\nTEST_OPENED: NO\nI1_MODIFIED: NO\nI2_MODIFIED: NO\n',encoding='utf8')
    except BaseException as e:
        write(RUN/'RUN_STATUS.json',{'state':'FAILED','error':repr(e),'traceback':traceback.format_exc(),'test_opened':False});raise

if __name__=='__main__':
    if sys.argv[1]=='prepare':prepare(sys.argv[2])
    elif sys.argv[1]=='train':train(sys.argv[2],int(sys.argv[3]),sys.argv[4])
    elif sys.argv[1]=='supervise':supervise()
