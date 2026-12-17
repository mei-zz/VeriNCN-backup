"""Campaign-scoped frozen NCNC/R-HSPE/DSR reference, shared sampling only."""
import os
from pathlib import Path
TASK=Path(__file__).resolve().parent;ROOT=TASK.parent;CACHE=TASK/'host_cache'
for k,v in {'OMP_NUM_THREADS':'2','MKL_NUM_THREADS':'2','OPENBLAS_NUM_THREADS':'2','NUMBA_NUM_THREADS':'8','CUBLAS_WORKSPACE_CONFIG':':4096:8','NUMBA_CACHE_DIR':str(CACHE/'numba')}.items():os.environ.setdefault(k,v)
import sys,json,time,random,hashlib,importlib.util,traceback,shutil
import numpy as np

def ah(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,o):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);t=p.with_suffix(p.suffix+'.tmp');t.write_text(json.dumps(o,indent=2)+'\n',encoding='utf8');os.replace(t,p)
def inputs(phase,ds):
    assert ds in ('cora','pubmed','citeseer')
    with np.load(TASK/'common_inputs'/f'{ds}.npz',allow_pickle=False) as z:
        assert set(z.files)=={'x','train','valid_pos','valid_neg'}
        return {k:z[k].copy() for k in z.files}
def shared(ds,seed):return TASK/'common_inputs'/f'{ds}_negatives_seed{seed}.npy'

_V=None
def runtime():
    global _V
    if _V is not None:return _V
    path=ROOT/'HYPERGRAPH_RESEARCH/DSR_V32/scripts/run32.py'
    spec=importlib.util.spec_from_file_location('paper_fast_frozen32',path);v=importlib.util.module_from_spec(spec);sys.modules[spec.name]=v;spec.loader.exec_module(v)
    v.inputs=inputs;v.common=lambda phase,ds:CACHE/'data'/ds
    v.pbd_folder=lambda phase,ds:CACHE/'features'/ds
    v.ctx_folder=lambda phase,ds:CACHE/'router_features'/ds
    v.OUT=CACHE;v.ART=TASK/'host_reference';b=v.b;p=v.p
    b.OUT=CACHE;b.ART=TASK/'host_reference';b.inputs=inputs;b.cp=v.common;b.fp=v.pbd_folder
    p.OUT=CACHE;p.ART=TASK/'host_reference';p.inputs=inputs;p.phasepath=v.common;p.EPOCHS=20
    def schedule(a,seeds):
        # The exact pre-generated schedule is copied before any frozen builder.
        assert _PREPARING_DATASET[0] is not None
        ds=_PREPARING_DATASET[0];result={}
        for s in seeds:
            result[s]=np.load(shared(ds,s),allow_pickle=False)
            assert result[s].shape==(20,len(a['train']),2)
            local=v.common('',ds)/f'negatives_seed{s}.npy'
            assert local.exists() and ah(np.load(local))==ah(result[s])
        return result
    p.schedules=schedule
    original_make_features=p.f.make_features
    def bounded_features(*args,**kwargs):
        # Resource-only override: three simultaneous preparations use 24 pool
        # workers total, rather than each spawning the frozen literal 24.
        if len(args)>=6:
            args=list(args);args[5]=min(int(args[5]),8)
        else:kwargs['workers']=min(int(kwargs.get('workers',8)),8)
        return original_make_features(*args,**kwargs)
    p.f.make_features=bounded_features
    _V=v;return v
_PREPARING_DATASET=[None]

def provenance():
    rels=['HYPERGRAPH_RESEARCH/DSR_V32/scripts/run32.py','HYPERGRAPH_RESEARCH/PBD_V30B/scripts/run30b.py','HYPERGRAPH_RESEARCH/PAPER_SPRINT_01/scripts/sprint01.py']
    return {'sources':{r:sha(ROOT/r) for r in rels},'runner':sha(__file__),'root':str(ROOT),'test_opened':False}

def prepare(ds):
    v=runtime();folder=v.common('',ds);folder.mkdir(parents=True,exist_ok=True);marker=CACHE/ds/'READY.json'
    if marker.exists():
        r=json.loads(marker.read_text());assert r['state']=='COMPLETE'
        for s in range(3):assert ah(np.load(folder/f'negatives_seed{s}.npy'))==ah(np.load(shared(ds,s)))
        return r
    assert shutil.disk_usage(TASK).free>5*1024**3,'DISK_HEADROOM_BELOW_5GB'
    started=time.time();write(CACHE/ds/'STATUS.json',{'state':'PREPARING','pid':os.getpid(),'test_opened':False})
    a=inputs('FAST',ds)
    for s in range(3):
        src=shared(ds,s);neg=np.load(src,allow_pickle=False);assert neg.shape==(20,len(a['train']),2)
        assert neg.dtype.kind in 'iu'
        dst=folder/f'negatives_seed{s}.npy'
        if dst.exists():assert ah(np.load(dst))==ah(neg),'SHARED_NEGATIVE_MISMATCH'
        else:shutil.copyfile(src,dst)
    _PREPARING_DATASET[0]=ds
    try:
        v.b.prepare('FAST',ds,[0,1,2]);v.masked_context('FAST',ds,[0,1,2])
        for s in range(3):assert ah(np.load(folder/f'negatives_seed{s}.npy'))==ah(np.load(shared(ds,s)))
        r={'state':'COMPLETE','dataset':ds,'seconds':time.time()-started,'input_hashes':{k:ah(z) for k,z in a.items()},'negative_hashes':{str(s):ah(np.load(shared(ds,s))) for s in range(3)},'provenance':provenance(),'epochs':20,'normalizers':'20 epoch train occurrence weighted, seed specific','test_opened':False}
        write(marker,r);write(CACHE/ds/'STATUS.json',r);return r
    except BaseException:
        write(CACHE/ds/'STATUS.json',{'state':'FAILED','traceback':traceback.format_exc(),'test_opened':False});raise
    finally:_PREPARING_DATASET[0]=None

def statehash(objects):
    return hashlib.sha256(b''.join(k.encode()+q.detach().cpu().numpy().tobytes() for obj in objects for k,q in obj.state_dict().items())).hexdigest()

def train(ds,seed,arm,pred_factory=None):
    assert arm in ('M0','M1','M3','H') and seed in (0,1,2)
    v=runtime();torch=v.torch;torch.set_num_threads(2)
    target=TASK/'host_reference/training'/ds/f'seed_{seed}'/arm
    target.mkdir(parents=True,exist_ok=True)
    if (target/'result.json').exists():return json.loads((target/'result.json').read_text())
    assert (CACHE/ds/'READY.json').exists(),'RUN_PREPARE_FIRST'
    stores={} if arm=='M0' else {sp:v.Store('FAST',ds,sp,seed) for sp in ('train','valid')}
    mapping={'M0':'A0','M1':'A1','M3':'A6','H':'A1'}
    model,pred,opt,data,tr,scope,a,initial,baseparams,slots=v.make('FAST',ds,seed,mapping[arm],stores)
    base_hash=statehash([model,pred]);base_total=sum(q.numel() for obj in (model,pred) for q in obj.parameters())
    if pred_factory is not None:
        pred=pred_factory(pred,stores,v,seed,a)
        opt=torch.optim.Adam([{'params':model.parameters(),'lr':v.p.b.NCFG[ds]['gnnlr']},{'params':pred.parameters(),'lr':v.p.b.NCFG[ds]['prelr']}])
    full_hash=statehash([model,pred]);total=sum(q.numel() for obj in (model,pred) for q in obj.parameters())
    schedule=np.load(shared(ds,seed),mmap_mode='r');ctx={};history=[];trace=[];curve={};start=time.time()
    iterator=scope['PermIterator']
    def fixed_neg(*args,**kwargs):
        arr=np.asarray(schedule[ctx['epoch']-1]);ctx['negative_hash']=ah(arr)
        return torch.as_tensor(arr.T.copy(),dtype=torch.long,device=tr.device)
    def checked_iter(*args,**kw):
        it=iterator(*args,**kw);ctx['perm_hash']=ah(it.idx.cpu().numpy());return it
    scope['negative_sampling']=fixed_neg;scope['PermIterator']=checked_iter
    def setstore(sp):
        if hasattr(pred,'set_store'):pred.set_store(stores[sp])
    try:
        torch.cuda.reset_peak_memory_stats()
        for epoch in range(1,21):
            ctx['epoch']=epoch;setstore('train')
            loss=scope['train'](model,pred,data,{'train':{'edge':tr}},opt,v.p.b.NCFG[ds]['batch'],True,[],None)
            assert np.isfinite(loss),'NONFINITE_LOSS'
            trace.append({'epoch':epoch,'negative_hash':ctx['negative_hash'],'permutation_hash':ctx['perm_hash'],'cpu_rng_hash':ah(torch.get_rng_state().numpy()),'cuda_rng_hash':ah(torch.cuda.get_rng_state().cpu().numpy())})
            row={'epoch':epoch,'loss':float(loss),'seconds':time.time()-start}
            if epoch in (5,20):
                py=random.getstate();ns=np.random.get_state();cpu=torch.get_rng_state();gpu=torch.cuda.get_rng_state();setstore('valid')
                metrics,ps,ng=v.evaluate(model,pred,data,a);curve[str(epoch)]=metrics;row['validation']=metrics
                np.savez_compressed(target/f'validation_epoch{epoch}.npz',positive=ps,negative=ng)
                random.setstate(py);np.random.set_state(ns);torch.set_rng_state(cpu);torch.cuda.set_rng_state(gpu)
            history.append(row);write(target/'progress.json',{'state':'RUNNING','dataset':ds,'seed':seed,'arm':arm,**row,'test_opened':False})
            print('HOST_REFERENCE',ds,seed,arm,epoch,float(loss),curve.get(str(epoch),{}),flush=True)
        torch.save({'epoch':20,'model':model.state_dict(),'predictor':pred.state_dict(),'dataset':ds,'seed':seed,'arm':arm},target/'final.pt')
        r={'state':'COMPLETE','dataset':ds,'seed':seed,'arm':arm,'frozen_mapping':mapping[arm],'epochs':20,'curve':curve,'validation':curve['20'],'history':history,'trace':trace,'initial_backbone_hash':initial,'initial_base_model_hash':base_hash,'initial_full_model_hash':full_hash,'base_total_parameters':base_total,'total_parameters':total,'base_host_parameters':baseparams,'expert_initializations':slots,'cos_audit':getattr(pred,'cos_audit',None),'wall_seconds':time.time()-start,'peak_gpu_mb':torch.cuda.max_memory_allocated()/2**20,'input_hashes':{k:ah(z) for k,z in a.items()},'schedule_hash':ah(schedule),'configuration':v.p.b.NCFG[ds],'provenance':provenance(),'test_opened':False,'old_test_accessed':False}
        write(target/'result.json',r);write(target/'progress.json',{'state':'COMPLETE','epoch':20,'test_opened':False});return r
    except BaseException:
        write(target/'progress.json',{'state':'FAILED','traceback':traceback.format_exc(),'test_opened':False});raise

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('command',choices=('prepare','train'));p.add_argument('--dataset',required=True,choices=('cora','pubmed','citeseer'));p.add_argument('--seed',type=int,default=0);p.add_argument('--arm',choices=('M0','M1','M3'),default='M0');args=p.parse_args()
    if args.command=='prepare':prepare(args.dataset)
    else:train(args.dataset,args.seed,args.arm)
