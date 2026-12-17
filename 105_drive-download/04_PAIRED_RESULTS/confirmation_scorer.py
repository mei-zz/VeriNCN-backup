#!/usr/bin/env python3
"""Score the sealed fresh confirmation pools after the immutable 1,800-fit lock."""
import hashlib, importlib.util, json, os, sys, traceback, gc
import time
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
TASK=HERE.parent
RUNTIME=TASK/'remote_run'
ART=RUNTIME/'artifacts'
FITROOT=RUNTIME/'runtime'
ARM_MAP={'F0':'A4','F1':'A5','F2':'A6','F3':'A9','F4':'A7'}
DATASETS=('cora','pubmed','citeseer')
SPLITS=tuple(range(91001,91013))
SEEDS=tuple(range(10))

def sha_file(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for chunk in iter(lambda:f.read(1<<20),b''):h.update(chunk)
    return h.hexdigest()
def digest_array(a):
    a=np.ascontiguousarray(a);h=hashlib.sha256()
    h.update(str(a.dtype).encode());h.update(str(a.shape).encode());h.update(a.tobytes())
    return h.hexdigest()
def readj(path):return json.loads(Path(path).read_text(encoding='utf-8'))
def writej(path,obj):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(path.suffix+'.tmp')
    tmp.write_text(json.dumps(obj,indent=2,allow_nan=False,default=lambda x:x.item() if isinstance(x,np.generic) else x.tolist() if isinstance(x,np.ndarray) else str(x))+'\n',encoding='utf-8')
    os.replace(tmp,path)
def atomic_npz(outfile,**arrays):
    outfile=Path(outfile);outfile.parent.mkdir(parents=True,exist_ok=True)
    tmp=outfile.with_suffix(outfile.suffix+'.tmp.npz');np.savez_compressed(tmp,**arrays);os.replace(tmp,outfile)

def verify_training_lock():
    """No sealed confirmation path is touched before this function passes."""
    lockpath=ART/'TRAINING_LOCK.json'
    if not lockpath.is_file():raise RuntimeError('TRAINING_LOCK_MISSING')
    lock=readj(lockpath)
    assert lock.get('state')=='LOCKED' and lock.get('fit_count')==1800 and len(lock.get('fits',[]))==1800,'TRAINING_LOCK_INCOMPLETE'
    assert lock.get('test_opened') is False and lock.get('confirmation_read') is False,'TRAINING_LOCK_BOUNDARY_FAILURE'
    assert lock.get('task_runner_sha256')==sha_file(TASK/'03_EXPERIMENTS'/'experiment_runner.py'),'TASK_RUNNER_FREEZE_MISMATCH'
    assert lock.get('config_sha256')==sha_file(TASK/'00_PROTOCOL'/'PROTOCOL_LOCK.json'),'PROTOCOL_LOCK_HASH_MISMATCH'
    expected={(f'S{sp}',ds,seed,label) for sp in SPLITS for ds in DATASETS for seed in SEEDS for label in ARM_MAP}
    observed=set()
    for rec in lock['fits']:
        key=(rec['phase'],rec['dataset'],int(rec['optimizer_seed']),rec['task_arm'])
        assert key not in observed,'DUPLICATE_LOCK_ROW';observed.add(key)
        assert key in expected,'UNEXPECTED_LOCK_ROW'
        arm=ARM_MAP[rec['task_arm']]
        job=FITROOT/'training'/rec['phase']/rec['dataset']/f"seed_{rec['optimizer_seed']}"/arm
        row=readj(job/'result.json')
        assert row.get('state')=='COMPLETE' and row.get('test_opened') is False
        assert row.get('historical_test_opened') is False and row.get('confirmation_labels_loaded') is False
        assert sha_file(job/'final.pt')==rec['checkpoint_sha256']==row['checkpoint_sha256']
        assert sha_file(job/'validation_scores.npz')==rec['discovery_scores_sha256']==row['scores_sha256']
        assert sha_file(job/'result.json')==rec['result_sha256']
    assert observed==expected,'LOCK_SCHEDULE_NOT_EXACT'
    return lock

def import_runner():
    spec=importlib.util.spec_from_file_location('dsr_task_runner',TASK/'03_EXPERIMENTS'/'experiment_runner.py')
    mod=importlib.util.module_from_spec(spec);sys.modules[spec.name]=mod;spec.loader.exec_module(mod)
    return mod

def make_confirm_inputs(er,phase,ds,manifest):
    split_seed=int(str(phase)[1:]);sid='S'+str(split_seed)
    inp=RUNTIME/'inputs'/sid/(ds+'.npz')
    sealed=RUNTIME/'sealed_confirmation'/sid/(ds+'.npz')
    base=RUNTIME/'base_features'/(ds+'.npy')
    assert sha_file(sealed)==manifest['datasets'][ds]['splits'][sid]['sealed_confirmation_file_sha256'],'SEALED_CONFIRMATION_FILE_HASH_DRIFT'
    with np.load(inp,allow_pickle=False) as z:
        assert set(z.files)=={'train','valid_pos','valid_neg'}
        train=np.asarray(z['train'],dtype=np.int64).copy()
    with np.load(sealed,allow_pickle=False) as z:
        assert set(z.files)=={'valid_pos','valid_neg'}
        pos=np.asarray(z['valid_pos'],dtype=np.int64).copy();neg=np.asarray(z['valid_neg'],dtype=np.int64).copy()
    x=np.load(base,allow_pickle=False).copy()
    assert neg.shape==(len(pos),20,2)
    rec=manifest['datasets'][ds]['splits'][sid]
    assert digest_array(pos)==rec['confirmation_positive_sha256']
    assert digest_array(neg)==rec['confirmation_negative_sha256']
    return {'x':x,'train':train,'valid_pos':pos,'valid_neg':neg}

def calibration_audit(er,v,phase,ds,cphase):
    oldcal=RUNTIME/'calibration'/phase/ds
    new_folders=(v.common(cphase,ds),v.pbd_folder(cphase,ds),v.ctx_folder(cphase,ds))
    checks=[]
    for seed in SEEDS:
        for folder in new_folders:
            # The confirmation cache is rebuilt under C<split>, while its
            # paired training calibration snapshot was saved under S<split>.
            # Map only this phase token; the underlying split and dataset are
            # identical and the file contents are still compared byte-for-byte.
            folder_label=str(folder.relative_to(RUNTIME)).replace('/','_').replace('\\','_').replace(cphase,phase)
            for f in folder.glob(f'*norm_seed{seed}.json'):
                target=oldcal/(folder_label+'_'+f.name)
                assert target.is_file(),('TRAIN_CALIBRATION_MISSING',str(target))
                assert sha_file(target)==sha_file(f),('CONFIRMATION_NORMALIZATION_DRIFT',str(target),str(f))
                checks.append({'seed':seed,'name':target.name,'state':'MATCH'})
        sched=oldcal/f'negatives_seed{seed}.npy'
        current=v.common(cphase,ds)/f'negatives_seed{seed}.npy'
        assert sched.is_file() and current.is_file(),('NEGATIVE_SCHEDULE_MISSING',str(sched))
        assert sha_file(sched)==sha_file(current),'TRAIN_NEGATIVE_SCHEDULE_DRIFT'
    return {'state':'PASS','normalization_file_comparisons':len(checks),'negative_schedules':'10/10 exact match'}

def candidate_diagnostics(er,v,cphase,ds,seed,stores,a,metric_path):
    """Save label-free features plus per-checkpoint routes/residual contributions."""
    n=len(a['x']);pairs=np.vstack((a['valid_pos'],a['valid_neg'].reshape(-1,2))).astype(np.int64)
    pairs=np.sort(pairs,axis=1);keys=pairs[:,0]*n+pairs[:,1]
    st=stores['valid'];idx=torch_searchsorted(st.keys,keys)
    # NumPy's comparison against a CUDA tensor can return False even when the
    # displayed values are equal. Compare an explicit CPU array instead.
    assert np.array_equal(st.keys[idx].detach().cpu().numpy(),keys),'CONFIRMATION_CANDIDATE_KEY_MISMATCH'
    feature_path=ART/'confirmation_features'/f'S{cphase[1:]}'/ds/'confirmation_features.npz'
    if not feature_path.is_file():
        cp=v.common(cphase,ds);pp=v.pbd_folder(cphase,ds);rp=v.ctx_folder(cphase,ds)
        with np.load(cp/'valid_features.npz',allow_pickle=False) as z:
            graph=z['graph'][idx].copy();tokens=np.diff(z['offsets'])[idx].astype(np.int64);support=z['support'][idx].copy()
        with np.load(pp/'valid.npz',allow_pickle=False) as z:path=z['raw'][idx].copy()
        with np.load(rp/'valid_context_raw.npz',allow_pickle=False) as z:
            all_context=z['context'];all_donor=z['donor']
            context=all_context[idx].copy();context_donor=all_context[all_donor[idx]].copy()
            p3=z['P3'][idx].copy();p4=z['P4'][idx].copy()
            changed=z['changed'][idx].copy();donor=all_donor[idx].copy()
            degree_u=z['degree_u'][idx].copy();degree_v=z['degree_v'][idx].copy()
        labels=np.r_[np.ones(len(a['valid_pos']),dtype=np.uint8),np.zeros(len(a['valid_neg'].reshape(-1,2)),dtype=np.uint8)]
        atomic_npz(feature_path,candidate_keys=keys,labels=labels,context=context,P3=p3,P4=p4,graph=graph,path=path,
                   support=support,token_count=tokens,context_changed=changed,context_donor=donor,
                   context_donor_raw=context_donor,
                   degree_u=degree_u,degree_v=degree_v,positive_count=np.asarray([len(a['valid_pos'])],np.int64))
    else:
        with np.load(feature_path,allow_pickle=False) as z:
            assert np.array_equal(z['candidate_keys'],keys)
    return pairs,keys,idx,feature_path

def torch_searchsorted(tensor,keys):
    # GPU-backed Store keys; use its exact sorted-key order without moving the
    # large feature matrix back to CPU repeatedly.
    import torch
    q=torch.as_tensor(keys,dtype=tensor.dtype,device=tensor.device)
    return torch.searchsorted(tensor,q).detach().cpu().numpy()

def route_and_contribution(pred,model,data,pairs,device):
    import torch
    pred.eval();model.eval();pred.set_store(pred.store)
    h=model(data.x,data.adj_t)
    alpha=[];values=[];weighted=[];base=[];full=[]
    with torch.no_grad():
        for start in range(0,len(pairs),2048):
            chunk=pairs[start:start+2048]
            edge=torch.as_tensor(chunk,dtype=torch.long,device=device).T
            pair=edge.T
            aa=pred.alpha(pair)
            vv=torch.stack([branch(pair) for branch in pred.branches],dim=1)
            bb=pred.base(h,data.adj_t,edge).flatten()
            ff=pred(h,data.adj_t,edge).flatten()
            alpha.append(aa.float().cpu().numpy());values.append(vv.float().cpu().numpy())
            weighted.append((aa*vv).float().cpu().numpy());base.append(bb.float().cpu().numpy());full.append(ff.float().cpu().numpy())
    return tuple(np.concatenate(x,axis=0) for x in (alpha,values,weighted,base,full))

def score_all():
    # This gate precedes even opening a sealed confirmation archive.
    lock=verify_training_lock()
    lock_sha=sha_file(ART/'TRAINING_LOCK.json')
    readlog=ART/'CONFIRMATION_ACCESS_LEDGER.json'
    if readlog.is_file():
        access=readj(readlog)
        assert access.get('training_lock_sha256')==lock_sha and access.get('historical_test_opened') is False
    else:
        writej(readlog,{'state':'LOCK_VERIFIED_NOT_READ','training_lock_fit_count':lock['fit_count'],
          'training_lock_sha256':lock_sha,'confirmation_read':False,'historical_test_opened':False,
          'events':[]})
    import torch
    er=import_runner();manifest=readj(RUNTIME/'split_manifest.json')
    assert manifest.get('test_opened') is False
    overall=[]
    for split_seed in SPLITS:
        phase=f'S{split_seed}';cphase=f'C{split_seed}'
        for ds in DATASETS:
            er.task_inputs=lambda p,d,er=er,m=manifest: make_confirm_inputs(er,p,d,m)
            v=er.set_phase(cphase,ds)
            v.inputs=er.task_inputs;v.p.inputs=er.task_inputs;v.b.inputs=er.task_inputs
            # prepare() calls the input provider to construct confirmation
            # candidate caches, so record the post-lock boundary transition
            # before entering it, not after the cache and normalization audits.
            access=readj(readlog)
            if access.get('state')=='LOCK_VERIFIED_NOT_READ':
                access.update({'state':'OPENED_AFTER_TRAINING_LOCK','confirmation_read':True,
                  'first_confirmation_read_at':time.time(),'first_phase':phase,
                  'first_confirmation_phase':cphase,'first_dataset':ds,
                  'source_fields':['sealed_confirmation valid_pos','sealed_confirmation valid_neg'],
                  'historical_test_opened':False})
                access.setdefault('events',[]).append({'event':'FIRST_CONFIRMATION_READ','phase':phase,
                  'confirmation_phase':cphase,'dataset':ds,'timestamp':access['first_confirmation_read_at']})
                writej(readlog,access)
            v.prepare(cphase,ds,list(SEEDS))
            cal=calibration_audit(er,v,phase,ds,cphase)
            split_manifest=manifest['datasets'][ds]['splits'][phase]
            a=er.task_inputs(cphase,ds)
            if lock.get('confirmation_read') is not False:
                raise AssertionError('TRAINING_LOCK_CONFIRMATION_BOUNDARY_FAILURE')
            records=[]
            for seed in SEEDS:
                stores={sp:v.Store(cphase,ds,sp,seed) for sp in ('train','valid')}
                pairs,keys,idx,feature_path=candidate_diagnostics(er,v,cphase,ds,seed,stores,a,None)
                for label,arm in ARM_MAP.items():
                    train_job=FITROOT/'training'/phase/ds/f'seed_{seed}'/arm
                    trainrow=readj(train_job/'result.json');checkpoint=train_job/'final.pt'
                    outdir=ART/'confirmation_scores'/phase/ds/f'seed_{seed}'/label;outdir.mkdir(parents=True,exist_ok=True)
                    result_path=outdir/'result.json';score_path=outdir/'confirmation_scores.npz';diag_path=outdir/'route_contributions.npz'
                    if result_path.is_file():
                        prior=readj(result_path)
                        assert prior['checkpoint_sha256']==sha_file(checkpoint) and prior['confirmation_feature_sha256']==sha_file(feature_path)
                        records.append(prior);continue
                    model,pred,opt,data,tr,scope,aa,initial,baseparams,shashes=v.make(cphase,ds,seed,arm,stores)
                    assert initial==trainrow['base_initial_state_sha256'],'CONFIRMATION_BACKBONE_INITIALIZATION_DRIFT'
                    ck=torch.load(checkpoint,map_location='cpu',weights_only=False)
                    model.load_state_dict(ck['model']);pred.load_state_dict(ck['pred']);pred.eval();model.eval()
                    if arm!='A0':pred.set_store(stores['valid'])
                    torch.cuda.reset_peak_memory_stats();started=time.perf_counter()
                    metrics,ps,ns=v.evaluate(model,pred,data,aa)
                    from sklearn.metrics import average_precision_score
                    confirm_labels=np.r_[np.ones(len(ps),dtype=np.uint8),np.zeros(ns.size,dtype=np.uint8)]
                    metrics['ap']=float(average_precision_score(confirm_labels,np.r_[ps,ns.reshape(-1)]))
                    alpha,branch,contribution,base,full=route_and_contribution(pred,model,data,pairs,torch.device('cuda'))
                    metric_scores=np.r_[ps,ns.reshape(-1)]
                    score_error=float(np.max(np.abs(metric_scores-full)))
                    assert score_error<=2e-5,('CONFIRMATION_SCORE_PATH_DRIFT',label,score_error)
                    atomic_npz(score_path,positive=ps,negative=ns,candidate_keys=keys)
                    atomic_npz(diag_path,candidate_keys=keys,alpha=alpha.astype(np.float32),branch_values=branch.astype(np.float32),
                                weighted_branch_contributions=contribution.astype(np.float32),base_score=base,full_score=full)
                    ent=-(np.clip(alpha,1e-12,1)*np.log(np.clip(alpha,1e-12,1))).sum(1)
                    row={'state':'SCORED_AFTER_LOCK','phase':phase,'confirmation_phase':cphase,'dataset':ds,'optimizer_seed':seed,
                         'task_arm':label,'runtime_arm':arm,'metrics':metrics,
                         'confirmation_positive_count':int(len(ps)),'confirmation_negative_count':int(ns.size),
                         'router_alpha_mean':alpha.mean(0).tolist(),'router_alpha_std':alpha.std(0).tolist(),
                         'router_entropy_mean':float(ent.mean()),'router_fraction_alpha_gt_095':(alpha>.95).mean(0).tolist(),
                         'branch_mean_abs_contribution':np.mean(np.abs(contribution),axis=0).tolist(),
                         'branch_rms_contribution':np.sqrt(np.mean(contribution**2,axis=0)).tolist(),
                         'base_mean_abs_score':float(np.mean(np.abs(base))),'full_mean_abs_score':float(np.mean(np.abs(full))),
                         'evaluation_score_path_max_abs_error':score_error,
                         'confirmation_wall_seconds':time.perf_counter()-started,
                         'peak_gpu_mb':float(torch.cuda.max_memory_allocated()/2**20),
                         'checkpoint_sha256':sha_file(checkpoint),'result_sha256':sha_file(train_job/'result.json'),
                         'confirmation_score_sha256':sha_file(score_path),'route_contribution_sha256':sha_file(diag_path),
                         'confirmation_feature_sha256':sha_file(feature_path),'normalization_audit':cal,
                         'historical_test_opened':False,'confirmation_read_only_after_lock':True}
                    writej(result_path,row);records.append(row)
                    print('CONFIRMATION_SCORED',phase,ds,seed,label,metrics,flush=True)
                    del model,pred,opt,data,tr,scope,aa,ck,alpha,branch,contribution,base,full
                    gc.collect();torch.cuda.empty_cache()
                del stores;gc.collect();torch.cuda.empty_cache()
            writej(ART/'confirmation_scores'/phase/ds/'DATASET_COMPLETE.json',{'state':'COMPLETE','split_seed':split_seed,'dataset':ds,'fits':len(records),'confirmation_candidates':len(pairs),'features_sha256':sha_file(feature_path),'normalization_audit':cal,'historical_test_opened':False})
            overall.extend(records)
            er.cache_manifest_and_cleanup(cphase,ds)
    assert len(overall)==1800
    writej(ART/'CONFIRMATION_SCORING_COMPLETE.json',{'state':'COMPLETE','fit_count':len(overall),'training_lock_sha256':sha_file(ART/'TRAINING_LOCK.json'),
       'confirmation_access_ledger_sha256':sha_file(ART/'CONFIRMATION_ACCESS_LEDGER.json'),'historical_test_opened':False})
    return overall

if __name__=='__main__':
    score_all()
