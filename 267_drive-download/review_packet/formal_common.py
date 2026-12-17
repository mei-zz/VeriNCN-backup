import os
for _key in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):
    os.environ.setdefault(_key,'2')
os.environ.setdefault('NUMBA_NUM_THREADS','8')
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import time
from types import SimpleNamespace
import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
OUT=ROOT/'result'/HERE.name
OLD=ROOT/'result/PAPER_FINAL_EXPERIMENTS/runtime/dsr32'
PROTOCOL=json.loads((HERE/'protocol.json').read_text())
DS=tuple(PROTOCOL['datasets']);SEEDS=tuple(PROTOCOL['seeds'])
_V=None;_C=None;_HOST=None


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def ah(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def write(p,d):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_name(p.name+'.tmp-'+str(os.getpid()))
    tmp.write_text(json.dumps(d,indent=2,allow_nan=False),encoding='utf8');os.replace(tmp,p)
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
    sys.modules[name]=m;spec.loader.exec_module(m);return m


def verify_lock():
    lock=read(OUT/'SOURCE_FREEZE.json')
    for p,h in lock['files'].items():assert sha(ROOT/p)==h,'SOURCE_CHANGED '+p
    assert sha(HERE/'protocol.json')==lock['protocol_sha256']
    return lock


def runtime(host='NCNC'):
    global _V,_C,_HOST
    if _V is not None:
        assert host==_HOST;return _V
    c=load('three_i_original_inputs',ROOT/'HYPERGRAPH_RESEARCH/PAPER_FINAL_EXPERIMENTS/scripts/campaign.py')
    c.TASK=OUT;c.OUT=OLD
    v=c.import_v32()
    c.V=v;_C=c;_V=v;_HOST=host
    v.inputs=inputs
    v.common=lambda phase,ds:OLD/'data'/phase/ds
    v.pbd_folder=lambda phase,ds:OLD/'features'/phase/ds
    v.ctx_folder=lambda phase,ds:OLD/'router_features'/phase/ds
    if host=='NCN':
        original=v.s.make_models
        v.s.make_models=lambda ds,seed,arm:original(ds,seed,'N0')
    assert host in ('NCN','NCNC')
    v.torch.set_num_threads(2)
    return v


def inputs(phase,ds):
    if _C is None:runtime()
    if phase=='TEST':
        assert (OUT/'TEST_OPEN_STARTED.json').is_file(),'TEST_NOT_AUTHORIZED_YET'
        return _C.input_arrays('TEST',ds)
    return _C.input_arrays('FINAL',ds)


def context_module():
    return load('frozen_context_definition',ROOT/'PAPER_CONTEXT_CONTRAST_20261017/experiment.py')


def cache(ds,split):return HERE/'context_cache'/ds/(split+'.npz')


def prepare_context(ds,test=False):
    started=time.perf_counter();v=runtime();a=inputs('TEST' if test else 'FINAL',ds)
    definition=context_module();visible={'x':a['x'],'train':np.sort(a['train'],axis=1)}
    x,sums,degree,edgekeys,_=definition.contexts(visible)
    summary={}
    for split in (('test',) if test else ('train','valid')):
        phase='TEST' if split=='test' else 'FINAL';source_split='valid' if split=='test' else split
        with np.load(OLD/'data'/phase/ds/(source_split+'_features.npz'),allow_pickle=False) as z:
            keys=z['keys'].copy();freq=z['frequency'].copy()
            counts=np.column_stack((np.log1p(np.diff(z['offsets'])),np.log1p(z['support'])))
        raw=np.column_stack((definition.features(keys,x,sums,degree,edgekeys),counts)).astype(np.float32)
        u,w=keys//len(x),keys%len(x);present=np.isin(keys,edgekeys)
        lo=np.minimum(degree[u]-present,degree[w]-present);hi=np.maximum(degree[u]-present,degree[w]-present)
        bins=np.column_stack((np.minimum(np.floor(np.log2(lo+1)),6),np.minimum(np.floor(np.log2(hi+1)),6),np.floor(raw[:,0]*4))).astype(np.int64)
        _,g=np.unique(bins,axis=0,return_inverse=True);order=np.argsort(g,kind='stable')
        bounds=np.r_[0,1+np.flatnonzero(np.diff(g[order])),len(order)]
        rng=np.random.RandomState(20261017+DS.index(ds)*10+{'train':0,'valid':1,'test':2}[split])
        donor=np.arange(len(keys))
        for l,r in zip(bounds[:-1],bounds[1:]):
            ix=order[l:r];donor[ix]=rng.permutation(ix)
        assert np.array_equal(bins,bins[donor])
        p=cache(ds,split);p.parent.mkdir(parents=True,exist_ok=True)
        np.savez_compressed(p,keys=keys,raw=raw,donor=donor)
        if split=='train':
            assert freq.shape[1]==10
            for j,seed in enumerate(SEEDS):
                wgt=freq[:,j].astype(np.float64);values=raw.astype(np.float64)
                mean=(values*wgt[:,None]).sum(0)/wgt.sum()
                std=np.maximum(np.sqrt(((values-mean)**2*wgt[:,None]).sum(0)/wgt.sum()),1e-6)
                write(p.parent/('norm_seed'+str(seed)+'.json'),dict(mean=mean.tolist(),std=std.tolist(),occurrences=int(wgt.sum()),fit='canonical5epoch training occurrences only'))
        summary[split]=dict(keys=len(keys),sha256=sha(p),contrast_std=float(raw[:,4].std()),
                            shuffle_changed_fraction=float((np.abs(raw[:,4]-raw[donor,4])>1e-7).mean()),
                            target_masking='individual training candidate deletion; heldouts absent',labels_used=False)
    if not test:
        cp=HERE/'common_inputs';cp.mkdir(parents=True,exist_ok=True)
        np.savez_compressed(cp/(ds+'.npz'),**a)
    result=dict(state='COMPLETE',dataset=ds,test_phase=test,seconds=time.perf_counter()-started,
                source_input_hashes={k:ah(z) for k,z in a.items()},summary=summary)
    write(HERE/'context_cache'/ds/('TEST_READY.json' if test else 'READY.json'),result)
    write(OUT/'01_DATASETS'/(ds+('_test' if test else '')+'_context.json'),result)
    return result


def statehash(torch,*modules):
    h=hashlib.sha256()
    for module in modules:
        for k,z in module.state_dict().items():h.update(k.encode());h.update(z.detach().cpu().numpy().tobytes())
    return h.hexdigest()


def definitions(arm):
    base={'B0':'A0','B1':'A1','B2':'A4','B3':'A6','P_COS':'A0','P_COUNT_COS':'A0',
          'R_COS':'A1','R_CONTEXT':'A1','N_CONTEXT':'A0'}.get(arm,'A6')
    feature={'P_COS':'COS','P_COUNT_COS':'COS','R_COS':'COS','D_COS':'COS','R_CONTEXT':'CONTRAST',
             'D_CONTEXT':'CONTRAST','N_CONTEXT':'CONTRAST','D_MEAN':'MEAN','D_CROSS':'CROSS',
             'D_SHUFFLE':'SHUFFLE','D_SELF':'SELF','D_NO_COS':'NO_COS'}.get(arm)
    return base,feature


def make(ds,seed,arm,host='NCNC',test=False):
    v=runtime(host);torch=v.torch;nn=v.nn;a=inputs('FINAL',ds);base_arm,feature=definitions(arm)
    class KeyStore:
        def __init__(self,split):
            with np.load(cache(ds,split),allow_pickle=False) as z:self.keys=torch.as_tensor(z['keys'],device='cuda')
            self.n=len(a['x'])
        def lookup(self,pairs):
            key=torch.minimum(pairs[:,0],pairs[:,1])*self.n+torch.maximum(pairs[:,0],pairs[:,1])
            ix=torch.searchsorted(self.keys,key);assert torch.all(ix<len(self.keys)) and torch.equal(self.keys[ix],key)
            return ix
    stores={}
    if base_arm!='A0' or feature is not None:
        for tag,split in (('train','train'),('valid','test' if test else 'valid')):
            stores[tag]=(v.Store('TEST' if split=='test' else 'FINAL',ds,'valid' if split=='test' else split,seed)
                         if base_arm!='A0' else KeyStore(split))
            stores[tag].context_split=split
    model,pred,opt,data,tr,scope,a,initial,baseparams,slots=v.make('FINAL',ds,seed,base_arm,stores)
    base_hash=statehash(torch,model,pred)
    norm=read(cache(ds,'train').parent/('norm_seed'+str(seed)+'.json'))
    mean,std=np.array(norm['mean']),np.array(norm['std'])
    raw={};normalized={}
    if feature is not None:
        for tag,store in stores.items():
            with np.load(cache(ds,store.context_split),allow_pickle=False) as z:
                assert np.array_equal(z['keys'],store.keys.cpu().numpy())
                raw[tag]=z['raw'].astype(np.float64);donor=z['donor']
            columns={'COS':[0,0],'MEAN':[0,1],'CROSS':[0,2],'CONTRAST':[0,4],'SHUFFLE':[0,4],
                     'SELF':[0,3],'NO_COS':[4,4]}[feature]
            values=raw[tag][:,columns].copy()
            if feature=='SHUFFLE':values[:,1]=raw[tag][donor,4]
            normalized[tag]=torch.as_tensor(((values-mean[columns])/std[columns]).astype(np.float32),device='cuda')
    if arm=='P_COUNT_COS':
        count_values={tag:torch.as_tensor(((r[:,5:7]-mean[5:7])/std[5:7]).astype(np.float32),device='cuda') for tag,r in raw.items()}
        class Count(nn.Module):
            def __init__(self,base):
                super().__init__();self.base=base
                with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
                    torch.manual_seed(350200+seed);self.encoder1=nn.Linear(2,16).cuda();self.encoder2=nn.Linear(16,8).cuda();self.head=nn.Linear(18,1).cuda()
                nn.init.zeros_(self.head.weight);nn.init.zeros_(self.head.bias)
            def setalpha(self,alpha):return self.base.setalpha(alpha)
            def set_store(self,store):
                self.store=store;tag=next(k for k,s in stores.items() if s is store);self.values=count_values[tag]
            def delta(self,edge):
                c=self.values[self.store.lookup(edge.T)];h=torch.relu(self.encoder2(torch.relu(self.encoder1(c))))
                return self.head(torch.cat((h,h,c),1))
            def forward(self,x,adj,edge,*args,**kwargs):
                out=self.base(x,adj,edge,*args,**kwargs);return out+self.delta(edge).reshape(out.shape)
            def multidomainforward(self,x,adj,edge,*args,**kwargs):
                out=self.base.multidomainforward(x,adj,edge,*args,**kwargs);return out+self.delta(edge).reshape(out.shape)
        pred=Count(pred);pred.set_store(stores['valid'])
    if feature is not None:
        class Context(nn.Module):
            def __init__(self,base):
                super().__init__();self.base=base
                with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
                    torch.manual_seed(350100+seed);self.head=nn.Sequential(nn.Linear(2,8),nn.ReLU(),nn.Linear(8,1)).cuda()
                nn.init.zeros_(self.head[2].weight);nn.init.zeros_(self.head[2].bias)
            def setalpha(self,alpha):return self.base.setalpha(alpha)
            def set_store(self,store):
                self.store=store;tag=next(k for k,s in stores.items() if s is store);self.values=normalized[tag]
                if hasattr(self.base,'set_store'):self.base.set_store(store)
            def delta(self,edge):return self.head(self.values[self.store.lookup(edge.T)])
            def forward(self,x,adj,edge,*args,**kwargs):
                out=self.base(x,adj,edge,*args,**kwargs);return out+self.delta(edge).reshape(out.shape)
            def multidomainforward(self,x,adj,edge,*args,**kwargs):
                out=self.base.multidomainforward(x,adj,edge,*args,**kwargs);return out+self.delta(edge).reshape(out.shape)
        pred=Context(pred);pred.set_store(stores['valid'])
    opt=torch.optim.Adam([{'params':model.parameters(),'lr':v.p.b.NCFG[ds]['gnnlr']},{'params':pred.parameters(),'lr':v.p.b.NCFG[ds]['prelr']}])
    total=sum(p.numel() for m in (model,pred) for p in m.parameters())
    expected={'A0':0,'A1':75,'A4':308,'A6':308}[base_arm]+(33 if feature else 0)+(203 if arm=='P_COUNT_COS' else 0)
    assert total-baseparams==expected,(arm,total-baseparams,expected)
    audit=dict(base_arm=base_arm,feature=feature,host=host,initial_backbone_hash=initial,
               initial_base_model_hash=base_hash,initial_full_model_hash=statehash(torch,model,pred),
               total_parameters=total,added_parameters=expected,base_parameters=baseparams,slots=slots)
    return v,model,pred,opt,data,tr,scope,a,stores,audit


def metric_extras(metrics,positive,negative,probabilities=False):
    from sklearn.metrics import average_precision_score,roc_auc_score
    scores=np.r_[positive.ravel(),negative.ravel()].astype(np.float64)
    labels=np.r_[np.ones(positive.size),np.zeros(negative.size)]
    assert np.isfinite(scores).all()
    metrics=dict(metrics);metrics['ap']=float(average_precision_score(labels,scores));metrics['auc']=float(roc_auc_score(labels,scores))
    if not probabilities:metrics['ce']=float((np.logaddexp(0,scores)-labels*scores).mean())
    return metrics


def train_path(ds,seed,arm,host='NCNC'):return HERE/'training'/host/ds/('seed_'+str(seed))/arm


def train(ds,seed,arm,host='NCNC'):
    import random,resource
    verify_lock();dest=train_path(ds,seed,arm,host)
    if (dest/'result.json').exists():
        r=read(dest/'result.json');assert r['state']=='COMPLETE' and sha(dest/'final.pt')==r['checkpoint_sha256'];return r
    v,model,pred,opt,data,tr,scope,a,stores,audit=make(ds,seed,arm,host)
    torch=v.torch;torch.cuda.reset_peak_memory_stats();start=time.perf_counter();ctx={};trace=[];history=[]
    plan=np.load(OLD/'data/FINAL'/ds/('negatives_seed'+str(seed)+'.npy'),mmap_mode='r')
    assert len(plan)==5
    original_iterator=scope['PermIterator']
    def negatives(*args,**kwargs):
        values=np.asarray(plan[ctx['epoch']-1]);ctx['negative_hash']=ah(values)
        return torch.as_tensor(values.T.copy(),dtype=torch.long,device=tr.device)
    def iterator(*args,**kwargs):
        it=original_iterator(*args,**kwargs);ctx['permutation_hash']=ah(it.idx.cpu().numpy());return it
    scope['negative_sampling']=negatives;scope['PermIterator']=iterator
    for epoch in range(1,6):
        ctx['epoch']=epoch
        if stores and hasattr(pred,'set_store'):pred.set_store(stores['train'])
        before=time.perf_counter();loss=scope['train'](model,pred,data,{'train':{'edge':tr}},opt,v.p.b.NCFG[ds]['batch'],True,[],None)
        torch.cuda.synchronize();assert np.isfinite(loss)
        trace.append(dict(epoch=epoch,negative_hash=ctx['negative_hash'],permutation_hash=ctx['permutation_hash'],
                          cpu_rng_hash=ah(torch.get_rng_state().numpy()),cuda_rng_hash=ah(torch.cuda.get_rng_state().cpu().numpy())))
        history.append(dict(epoch=epoch,loss=float(loss),seconds=time.perf_counter()-before))
        write(dest/'progress.json',dict(state='RUNNING',epoch=epoch,arm=arm,dataset=ds,seed=seed,host=host,loss=float(loss)))
        print('FORMAL_TRAIN',host,ds,seed,arm,epoch,float(loss),flush=True)
    training_seconds=time.perf_counter()-start
    if stores and hasattr(pred,'set_store'):pred.set_store(stores['valid'])
    before=time.perf_counter();metrics,ps,ns=v.evaluate(model,pred,data,a);torch.cuda.synchronize();validation_seconds=time.perf_counter()-before
    metrics=metric_extras(metrics,ps,ns)
    dest.mkdir(parents=True,exist_ok=True);np.savez_compressed(dest/'validation_scores.npz',positive=ps,negative=ns)
    checkpoint=dest/'final.pt';torch.save(dict(epoch=5,model=model.state_dict(),predictor=pred.state_dict()),checkpoint)
    if seed==0 and arm in ('B3','D_CONTEXT'):
        routed=pred.base if arm=='D_CONTEXT' else pred
        store=stores['valid'];alpha=[]
        model.eval();pred.eval()
        with torch.no_grad():
            for j in range(0,len(store.keys),2048):
                k=store.keys[j:j+2048];pairs=torch.stack((k//len(a['x']),k%len(a['x'])),1)
                alpha.append(routed.alpha(pairs).cpu().numpy())
        with np.load(cache(ds,'valid'),allow_pickle=False) as z:
            np.savez_compressed(dest/'router_context_diagnostics.npz',keys=z['keys'],semantic=z['raw'],router_alpha=np.concatenate(alpha),structural_context=store.raw_context)
    result=dict(state='COMPLETE',dataset=ds,seed=seed,arm=arm,host=host,epochs=5,validation=metrics,
                history=history,trace=trace,parameter_audit=audit,train_seconds=training_seconds,
                validation_seconds=validation_seconds,wall_seconds=time.perf_counter()-start,
                peak_cpu_rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,
                peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,checkpoint_sha256=sha(checkpoint),
                schedule_hash=ah(plan),input_hashes={k:ah(x) for k,x in a.items()},test_scored=False)
    write(dest/'result.json',result);write(dest/'progress.json',dict(state='COMPLETE',epoch=5))
    return result


def test_score(ds,seed,arm):
    verify_lock();assert (OUT/'TEST_OPEN_STARTED.json').exists()
    dest=HERE/'test'/ds/('seed_'+str(seed))/arm
    if (dest/'result.json').exists():return read(dest/'result.json')
    trainrow=read(train_path(ds,seed,arm)/'result.json')
    assert sha(train_path(ds,seed,arm)/'final.pt')==trainrow['checkpoint_sha256']
    v,model,pred,opt,data,tr,scope,a,stores,audit=make(ds,seed,arm,test=True)
    state=v.torch.load(train_path(ds,seed,arm)/'final.pt',map_location='cuda',weights_only=True)
    model.load_state_dict(state['model']);pred.load_state_dict(state['predictor'])
    if stores and hasattr(pred,'set_store'):pred.set_store(stores['valid'])
    a=inputs('TEST',ds);before=time.perf_counter();metrics,ps,ns=v.evaluate(model,pred,data,a);v.torch.cuda.synchronize()
    seconds=time.perf_counter()-before;metrics=metric_extras(metrics,ps,ns)
    dest.mkdir(parents=True,exist_ok=True);np.savez_compressed(dest/'scores.npz',positive=ps,negative=ns)
    result=dict(state='COMPLETE',dataset=ds,seed=seed,arm=arm,host='NCNC',epochs=5,test=metrics,
                inference_seconds=seconds,checkpoint_sha256=trainrow['checkpoint_sha256'],
                test_positive_hash=ah(a['valid_pos']),test_negative_hash=ah(a['valid_neg']),
                selection='predeclared fixed checkpoint; all arms scored regardless of validation direction',test_used_for_model_selection=False)
    write(dest/'result.json',result);return result


def timing(ds,arm):
    import resource
    v,model,pred,opt,data,tr,scope,a,stores,audit=make(ds,0,arm)
    state=v.torch.load(train_path(ds,0,arm)/'final.pt',map_location='cuda',weights_only=True)
    model.load_state_dict(state['model']);pred.load_state_dict(state['predictor'])
    if stores and hasattr(pred,'set_store'):pred.set_store(stores['valid'])
    times=[]
    for repeat in range(6):
        v.torch.cuda.synchronize();start=time.perf_counter();v.evaluate(model,pred,data,a);v.torch.cuda.synchronize()
        if repeat:times.append(time.perf_counter()-start)
    result=dict(dataset=ds,arm=arm,host='NCNC',seed=0,split='validation',warmups=1,trials=times,
                median_seconds=float(np.median(times)),parameters=audit['total_parameters'],
                peak_cpu_rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,
                peak_gpu_mib=v.torch.cuda.max_memory_allocated()/2**20,isolated_gpu_job=True,test_repeated=False)
    write(OUT/'09_EFFICIENCY'/(ds+'_'+arm+'.json'),result);return result
