#!/usr/bin/env python3
"""Reproducible paired analysis for the locked DSR fresh-split confirmation."""
import csv, hashlib, itertools, json, math, os, sys
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
TASK=HERE.parent
RUNTIME=TASK/'remote_run'
ART=RUNTIME/'artifacts'
OUT=TASK
DATASETS=('cora','pubmed','citeseer')
SPLITS=tuple(range(91001,91013))
SEEDS=tuple(range(10))
ARMS={'F0':'A4','F1':'A5','F2':'A6','F3':'A9','F4':'A7'}
CONTROLS=('F0','F1','F3','F4')
METRICS=('ce','mrr','hits10','hits20','auc','ap')
PRIMARY=[(ds,c) for ds in DATASETS for c in CONTROLS]
_METRIC_CACHE={}

def sha_file(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def readj(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def writej(p,obj):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix(p.suffix+'.tmp')
    tmp.write_text(json.dumps(obj,indent=2,allow_nan=False,default=lambda x:x.item() if isinstance(x,np.generic) else x.tolist() if isinstance(x,np.ndarray) else str(x))+'\n',encoding='utf-8');os.replace(tmp,p)
def write_csv(path,rows,fields=None):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    if fields is None:fields=list(rows[0]) if rows else []
    with path.open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
def fitpath(phase,ds,seed,label):return RUNTIME/'runtime'/'training'/phase/ds/f'seed_{seed}'/ARMS[label]
def confpath(phase,ds,seed,label):return ART/'confirmation_scores'/phase/ds/f'seed_{seed}'/label
def oriented_delta(metric,a,b):return (b-a) if metric=='ce' else (a-b)
def metric_value(row,phase,metric):
    key=(phase,row.get('phase'),row.get('dataset'),row.get('seed'),row.get('task_arm'),metric)
    if key in _METRIC_CACHE:return _METRIC_CACHE[key]
    if phase=='confirmation':
        val=float(row['metrics'][metric]);_METRIC_CACHE[key]=val;return val
    if metric!='ap':
        val=float(row['validation'][metric]);_METRIC_CACHE[key]=val;return val
    score=fitpath(row['phase'],row['dataset'],row['seed'],row['task_arm'])/'validation_scores.npz'
    with np.load(score,allow_pickle=False) as z:
        pos=z['positive'];neg=z['negative'].reshape(-1)
    from sklearn.metrics import average_precision_score
    val=float(average_precision_score(np.r_[np.ones(len(pos)),np.zeros(len(neg))],np.r_[pos,neg]));_METRIC_CACHE[key]=val;return val
def exact_signflip(x):
    x=np.asarray(x,dtype=float);obs=abs(float(x.mean()));n=len(x)
    assert n==12
    signs=np.asarray(list(itertools.product((-1.,1.),repeat=n)),dtype=float)
    stats=np.abs((signs*x[None,:]).mean(1))
    return float(np.mean(stats>=obs-1e-15))
def holm(pvalues):
    order=np.argsort(pvalues);m=len(pvalues);adjusted=np.empty(m,dtype=float);running=0.
    for rank,ix in enumerate(order):
        val=min(1.,(m-rank)*float(pvalues[ix]));running=max(running,val);adjusted[ix]=running
    return adjusted.tolist()
def hierarchical_bootstrap(matrix,rng,draws=10000):
    a=np.asarray(matrix,dtype=float);assert a.shape==(12,10)
    split_ix=rng.integers(0,12,size=(draws,12))
    seed_ix=rng.integers(0,10,size=(draws,12,10))
    vals=a[split_ix[:,:,None],seed_ix]
    means=vals.mean(axis=(1,2))
    return np.quantile(means,[.025,.975]).tolist()
def rankdata_average(x):
    from scipy.stats import rankdata
    return rankdata(np.asarray(x),method='average')
def spearman(x,y):
    x=np.asarray(x);y=np.asarray(y)
    if len(x)<3 or np.std(x)==0 or np.std(y)==0:return float('nan')
    return float(np.corrcoef(rankdata_average(x),rankdata_average(y))[0,1])

def audit_complete():
    done=readj(ART/'CONFIRMATION_SCORING_COMPLETE.json')
    assert done['state']=='COMPLETE' and done['fit_count']==1800 and done['historical_test_opened'] is False
    lock=readj(ART/'TRAINING_LOCK.json');assert lock['state']=='LOCKED' and lock['fit_count']==1800 and lock['test_opened'] is False
    assert done['training_lock_sha256']==sha_file(ART/'TRAINING_LOCK.json')
    return lock,done

def load_records():
    records={}
    for ds in DATASETS:
      for split in SPLITS:
       phase=f'S{split}'
       for seed in SEEDS:
        for label in ARMS:
         train=readj(fitpath(phase,ds,seed,label)/'result.json')
         confirm=readj(confpath(phase,ds,seed,label)/'result.json')
         assert train['state']=='COMPLETE' and train['test_opened'] is False
         assert train['historical_test_opened'] is False and train['confirmation_labels_loaded'] is False
         assert confirm['state']=='SCORED_AFTER_LOCK' and confirm['historical_test_opened'] is False
         assert confirm['checkpoint_sha256']==train['checkpoint_sha256']
         records[(ds,split,seed,label)]={'train':train,'confirmation':confirm}
    assert len(records)==1800
    return records

def build_metric_tables(records):
    ledger=[];paired=[];splitrows=[];armrows=[]
    for ds in DATASETS:
        for split in SPLITS:
            phase_id=f'S{split}'
            for seed in SEEDS:
                for arm in ARMS:
                    r=records[(ds,split,seed,arm)]
                    tr=r['train'];co=r['confirmation']
                    base={'split_id':phase_id,'split_seed':split,'dataset':ds,'optimizer_seed':seed,
                          'task_arm':arm,'runtime_arm':ARMS[arm],
                          'epochs':tr['epochs'],'train_state':tr['state'],'confirmation_state':co['state'],
                          'added_parameters':tr.get('added_parameters'),'nominal_parameters':308,
                          'confirmation_positive_count':co.get('confirmation_positive_count'),
                          'confirmation_negative_count':co.get('confirmation_negative_count'),
                          'fit_result_sha256':sha_file(fitpath(phase_id,ds,seed,arm)/'result.json'),
                          'checkpoint_path':str((fitpath(phase_id,ds,seed,arm)/'final.pt').relative_to(RUNTIME)),
                          'checkpoint_sha256':tr['checkpoint_sha256'],'discovery_scores_sha256':tr['scores_sha256'],
                          'confirmation_scores_sha256':co['confirmation_score_sha256'],
                          'route_contribution_sha256':co['route_contribution_sha256'],
                          'source_sha256':tr.get('task_source_freeze'),'config_sha256':tr.get('config_sha256'),
                          'discovery_wall_seconds':tr.get('wall_seconds'),
                          'confirmation_wall_seconds':co.get('confirmation_wall_seconds'),
                          'fit_peak_gpu_mb':tr.get('peak_gpu_mb'),'confirmation_peak_gpu_mb':co.get('peak_gpu_mb'),
                          'confirmation_score_error':co['evaluation_score_path_max_abs_error'],
                          'test_opened':False,'confirmation_scored_after_lock':True}
                    for m in METRICS:
                        base['discovery_'+m]=metric_value(tr,'discovery',m)
                        base['confirmation_'+m]=metric_value(co,'confirmation',m)
                    ledger.append(base)
            # Pair all ten optimizer seeds within this one split; split is the
            # outer unit for inference and must not be duplicated by seed loops.
            for phase in ('discovery','confirmation'):
                record_key='confirmation' if phase=='confirmation' else 'train'
                for m in METRICS:
                    for control in CONTROLS:
                        dsvals=[]
                        for seed in SEEDS:
                            f2=metric_value(records[(ds,split,seed,'F2')][record_key],phase,m)
                            ctrl=metric_value(records[(ds,split,seed,control)][record_key],phase,m)
                            delta=oriented_delta(m,f2,ctrl);dsvals.append(delta)
                            paired.append({'phase':phase,'dataset':ds,'split_id':phase_id,'split_seed':split,
                                           'optimizer_seed':seed,'contrast':f'F2-{control}','metric':m,
                                           'F2_value':f2,'control_value':ctrl,
                                           'oriented_delta_favors_F2':delta,'F2_win':bool(delta>0)})
                        splitrows.append({'phase':phase,'dataset':ds,'split_id':phase_id,'split_seed':split,
                                          'contrast':f'F2-{control}','metric':m,
                                          'paired_mean_delta':float(np.mean(dsvals)),
                                          'paired_seed_sd':float(np.std(dsvals,ddof=1)),
                                          'paired_wins':int(np.sum(np.asarray(dsvals)>0)),
                                          'paired_ties':int(np.sum(np.asarray(dsvals)==0)),
                                          'optimizer_seed_n':len(dsvals)})
    # Per-dataset, per-phase descriptive score summaries; the hierarchical unit is split.
    for ds in DATASETS:
        for phase in ('discovery','confirmation'):
            record_key='confirmation' if phase=='confirmation' else 'train'
            for arm in ARMS:
                for m in METRICS:
                    vals=np.asarray([metric_value(records[(ds,sp,sd,arm)][record_key],phase,m)
                                     for sp in SPLITS for sd in SEEDS])
                    splitmeans=np.asarray([np.mean([metric_value(records[(ds,sp,sd,arm)][record_key],phase,m)
                                                   for sd in SEEDS]) for sp in SPLITS])
                    armrows.append({'phase':phase,'dataset':ds,'arm':arm,'metric':m,
                                    'mean_all_split_seed_runs':float(vals.mean()),
                                    'sd_all_split_seed_runs':float(vals.std(ddof=1)),
                                    'mean_of_12_split_means':float(splitmeans.mean()),
                                    'sd_of_12_split_means':float(splitmeans.std(ddof=1)),
                                    'split_count':12,'optimizer_seeds_per_split':10})
    return ledger,paired,splitrows,armrows

def primary_statistics(paired,splitrows):
    result=[];rng=np.random.default_rng(20261011)
    for ds,control in PRIMARY:
        sr=[r for r in splitrows if r['phase']=='confirmation' and r['dataset']==ds and r['contrast']==f'F2-{control}' and r['metric']=='mrr']
        sr=sorted(sr,key=lambda r:r['split_seed']);means=np.asarray([r['paired_mean_delta'] for r in sr])
        seedrows=[r for r in paired if r['phase']=='confirmation' and r['dataset']==ds and r['contrast']==f'F2-{control}' and r['metric']=='mrr']
        seedrows=sorted(seedrows,key=lambda r:(r['split_seed'],r['optimizer_seed']))
        mat=np.asarray([ [q['oriented_delta_favors_F2'] for q in seedrows if q['split_seed']==sp] for sp in SPLITS ])
        p=exact_signflip(means);ci=hierarchical_bootstrap(mat,rng)
        result.append({'dataset':ds,'control':control,'contrast':f'F2-{control}','metric':'confirmation MRR',
            'mean_equal_split_weighted_delta':float(means.mean()),'sd_across_12_split_means':float(means.std(ddof=1)),
            'split_wins':int(np.sum(means>0)),'split_ties':int(np.sum(means==0)),
            'optimizer_seed_wins':int(sum(x['F2_win'] for x in seedrows)),'optimizer_seed_n':120,
            'ci95_hierarchical_split_seed_bootstrap':ci,'exact_two_sided_signflip_p':p,
            'holm_family_size':12,'holm_adjusted_p':None})
    adjusted=holm([r['exact_two_sided_signflip_p'] for r in result])
    for row,p in zip(result,adjusted):row['holm_adjusted_p']=p
    for row in result:
        row['strict_contrast_pass']=bool(row['mean_equal_split_weighted_delta']>=.002 and row['split_wins']>=10 and row['ci95_hierarchical_split_seed_bootstrap'][0]>0 and row['holm_adjusted_p']<.05)
        row['exploratory_positive']=bool(row['mean_equal_split_weighted_delta']>0 and row['split_wins']>=7)
    # Full 120-run paired arrays remain available in the CSV; summary is conditional on these graphs.
    return {'primary_family':'F2-F0/F1/F3/F4 x Cora/PubMed/CiteSeer confirmation MRR (12 tests)',
        'split_unit':'12 train-derived partitions; optimizer seeds paired and nested within split',
        'exact_signflip_unit':'12 split-level mean paired deltas',
        'bootstrap':'10,000 hierarchical resamples: split IDs outer, paired optimizer seeds inner, RNG=20261011',
        'tests':result}

def route_diagnostics(records):
    import scipy.stats as ss
    out=[];assoc=[];control_rows=[];pair_diagnostics=[]
    feature_names=('logToken','logSupport','logP3','logP4','logdegree_sum','logdegree_absdiff','graph0','graph1','logDmean','logDbalance')
    for ds in DATASETS:
      route_rows={arm:[] for arm in ('F2','F3','F4')}
      corrvals={('F2',expert,feat):[] for expert in range(3) for feat in feature_names}
      for split in SPLITS:
       phase=f'S{split}';feature=ART/'confirmation_features'/phase/ds/'confirmation_features.npz'
       assert feature.is_file(),str(feature)
       with np.load(feature,allow_pickle=False) as z:
        key=z['candidate_keys'];ctx=z['context'];ctxdonor=z['context_donor_raw'];graph=z['graph'];path=z['path'];changed=z['context_changed']
        feats=[ctx[:,0],ctx[:,1],ctx[:,2],ctx[:,3],ctx[:,4],ctx[:,5],graph[:,0],graph[:,1],np.log1p(path[:,3]),np.log1p(path[:,4])]
        feats_donor=[ctxdonor[:,0],ctxdonor[:,1],ctxdonor[:,2],ctxdonor[:,3],ctxdonor[:,4],ctxdonor[:,5],graph[:,0],graph[:,1],np.log1p(path[:,3]),np.log1p(path[:,4])]
        f3_change=float(np.mean(changed))
       for seed in SEEDS:
        alpha_models={};mrr_models={}
        for arm in ('F2','F3','F4'):
         cp=confpath(phase,ds,seed,arm)
         row=readj(cp/'result.json')
         with np.load(cp/'route_contributions.npz',allow_pickle=False) as z:
          alpha=z['alpha'].astype(np.float64);contrib=z['weighted_branch_contributions'].astype(np.float64)
         alpha_models[arm]=alpha;mrr_models[arm]=float(row['metrics']['mrr'])
         assert len(alpha)==len(key)
         ent=-(np.clip(alpha,1e-12,1)*np.log(np.clip(alpha,1e-12,1))).sum(1)
         rec={'dataset':ds,'split_seed':split,'optimizer_seed':seed,'arm':arm,
              'mean_alpha':alpha.mean(0),'std_alpha_within_candidates':alpha.std(0),
              'mean_entropy':float(ent.mean()),'expert_collapse_share':(alpha>.95).mean(0),
              'branch_rms_contribution':np.sqrt(np.mean(contrib**2,axis=0)),
              'context_changed_fraction':f3_change if arm=='F3' else None,
              'mrr':row['metrics']['mrr']}
         route_rows[arm].append(rec)
         if arm=='F2':
          for expert in range(3):
           for fname,fval in zip(feature_names,feats):
            rr=ss.spearmanr(alpha[:,expert],fval,nan_policy='omit').statistic
            if np.isfinite(rr):corrvals[(arm,expert,fname)].append(float(rr))
         control_rows.append({'dataset':ds,'split_seed':split,'optimizer_seed':seed,'arm':arm,
             'MRR':row['metrics']['mrr'],'mean_entropy':float(ent.mean()),'context_changed_unique_fraction':f3_change if arm=='F3' else '',
             **{f'mean_alpha_slot{j}':float(alpha[:,j].mean()) for j in range(3)},
             **{f'candidate_alpha_sd_slot{j}':float(alpha[:,j].std()) for j in range(3)},
             **{f'collapse_share_slot{j}':float((alpha[:,j]>.95).mean()) for j in range(3)},
             **{f'branch_rms_slot{j}':float(np.sqrt(np.mean(contrib[:,j]**2))) for j in range(3)}})
        f2=alpha_models['F2'];f3=alpha_models['F3'];f4=alpha_models['F4']
        pair_diagnostics.append({'dataset':ds,'split_seed':split,'optimizer_seed':seed,
          'F2_minus_F3_confirmation_MRR':mrr_models['F2']-mrr_models['F3'],
          'F2_vs_F3_mean_abs_candidate_alpha_difference':float(np.abs(f2-f3).mean()),
          'F2_vs_F3_candidate_argmax_route_disagreement':float(np.mean(np.argmax(f2,axis=1)!=np.argmax(f3,axis=1))),
          'F2_minus_F4_confirmation_MRR':mrr_models['F2']-mrr_models['F4'],
          'F2_vs_F4_mean_abs_candidate_alpha_difference':float(np.abs(f2-f4).mean()),
          'F2_vs_F4_candidate_argmax_route_disagreement':float(np.mean(np.argmax(f2,axis=1)!=np.argmax(f4,axis=1))),
          'candidate_count':int(len(f2)),
          'interpretation':'descriptive only; separately trained arms can differ in both fitted gate and context intervention'})
      for arm,recs in route_rows.items():
       for expert in range(3):
        almean=np.asarray([r['mean_alpha'][expert] for r in recs]);alstd=np.asarray([r['std_alpha_within_candidates'][expert] for r in recs]);coll=np.asarray([r['expert_collapse_share'][expert] for r in recs]);rms=np.asarray([r['branch_rms_contribution'][expert] for r in recs])
        out.append({'dataset':ds,'arm':arm,'expert_slot':expert,'mean_alpha_across_run_means':float(almean.mean()),
          'sd_alpha_across_run_means':float(almean.std(ddof=1)),'mean_within_run_candidate_alpha_sd':float(alstd.mean()),
          'mean_fraction_candidates_alpha_gt_095':float(coll.mean()),'mean_branch_rms_contribution':float(rms.mean()),
          'run_count':len(recs),'candidate_count_per_run':'see confirmation_features npz'})
      for (arm,expert,feat),vals in corrvals.items():
       if vals:assoc.append({'dataset':ds,'arm':arm,'router_expert_slot':expert,'feature':feat,
          'mean_run_level_spearman':float(np.mean(vals)),'sd_run_level_spearman':float(np.std(vals,ddof=1)),
          'n_model_runs':len(vals),'interpretation':'descriptive association; not causal; repeated split/seed runs share one source graph'})
    return out,assoc,control_rows,pair_diagnostics

def false_negative_audit():
    rows=[]
    manifest=readj(RUNTIME/'split_manifest.json')
    for ds in DATASETS:
      n=int(manifest['datasets'][ds]['x_shape'][0])
      for split in SPLITS:
       phase=f'S{split}';sid=phase
       trpath=RUNTIME/'inputs'/phase/(ds+'.npz');confpath_=RUNTIME/'sealed_confirmation'/phase/(ds+'.npz')
       with np.load(trpath,allow_pickle=False) as z:disc=np.sort(z['valid_pos'],axis=1)
       with np.load(confpath_,allow_pickle=False) as z:confirm=np.sort(z['valid_pos'],axis=1)
       dkeys=np.unique(disc[:,0]*n+disc[:,1]);ckeys=np.unique(confirm[:,0]*n+confirm[:,1])
       cal=RUNTIME/'calibration'/phase/ds
       for seed in SEEDS:
        sched=np.load(cal/f'negatives_seed{seed}.npy',mmap_mode='r')
        total=0;dcount=0;ccount=0;dunique=set();cunique=set();epochrows=[]
        for epoch,arr in enumerate(sched,1):
         e=np.sort(np.asarray(arr,dtype=np.int64),axis=1);keys=np.sort(e[:,0]*n+e[:,1]);
         dm=np.isin(keys,dkeys,assume_unique=False);cm=np.isin(keys,ckeys,assume_unique=False)
         total+=len(keys);dcount+=int(dm.sum());ccount+=int(cm.sum())
         dunique.update(map(int,keys[dm]));cunique.update(map(int,keys[cm]))
         epochrows.append({'epoch':epoch,'scheduled_negative_count':int(len(keys)),
           'discovery_positive_collision_count':int(dm.sum()),'confirmation_positive_collision_count':int(cm.sum()),
           'discovery_collision_rate':float(dm.mean()),'confirmation_collision_rate':float(cm.mean())})
        rows.append({'dataset':ds,'split_id':sid,'split_seed':split,'optimizer_seed':seed,
          'scheduled_negative_count':total,'discovery_collision_occurrences':dcount,'confirmation_collision_occurrences':ccount,
          'discovery_collision_rate':dcount/total if total else 0.,'confirmation_collision_rate':ccount/total if total else 0.,
          'unique_discovery_positive_pairs_sampled_as_negative':len(dunique),'unique_confirmation_positive_pairs_sampled_as_negative':len(cunique),
          'epoch_details_json':json.dumps(epochrows,separators=(',',':')),'action':'retrospective audit only; no filtering or retraining'})
    return rows

def structural_coverage_audit():
    gates=[]
    for ds in DATASETS:
      for split in SPLITS:
       phase=f'S{split}';g=readj(ART/'pretraining_gates'/phase/f'{ds}.json')
       assert g['state']=='PASS'
       row={'dataset':ds,'split_id':phase,'split_seed':split,
         'F3_discovery_context_change_fraction':g['F3_discovery_context_change_fraction'],
         'F3_min_train_occurrence_change_fraction':min(g['F3_train_occurrence_change_fraction_by_seed'].values()),
         'F3_max_train_occurrence_change_fraction':max(g['F3_train_occurrence_change_fraction_by_seed'].values()),
         'F2_context_nonconstant':g['F2_context_nonconstant'],'endpoint_masking':'PASS',
         'P3_bruteforce_checks_train':g['candidate_and_target_masking']['train']['P3_BRUTEFORCE_CHECKS'] if 'P3_BRUTEFORCE_CHECKS' in g['candidate_and_target_masking']['train'] else g['candidate_and_target_masking']['train'].get('P3_bruteforce_checks'),
         'P3_nonzero_train':g['candidate_and_target_masking']['train']['feature_variation']['P3_nonzero_fraction'],
         'P3_nonzero_discovery':g['candidate_and_target_masking']['valid']['feature_variation']['P3_nonzero_fraction'],
         'PBD_Dmean_nonzero_train':g['candidate_and_target_masking']['train']['feature_variation']['PBD_Dmean_nonzero_fraction'],
         'PBD_Dmean_nonzero_discovery':g['candidate_and_target_masking']['valid']['feature_variation']['PBD_Dmean_nonzero_fraction'],
         'context_std_min_discovery':min(g['candidate_and_target_masking']['valid']['feature_variation']['context_std']),
         'candidate_count_discovery':g['candidate_and_target_masking']['valid']['candidate_count']}
       gates.append(row)
    summary={}
    for ds in DATASETS:
      sub=[r for r in gates if r['dataset']==ds]
      summary[ds]={}
      for field in ('F3_discovery_context_change_fraction','F3_min_train_occurrence_change_fraction','P3_nonzero_train','P3_nonzero_discovery','PBD_Dmean_nonzero_train','PBD_Dmean_nonzero_discovery','context_std_min_discovery'):
       a=np.asarray([r[field] for r in sub],float)
       summary[ds][field]={'mean':float(a.mean()),'min':float(a.min()),'median':float(np.median(a)),'max':float(a.max())}
      summary[ds]['pretraining_gate_pass_count']=sum(r['endpoint_masking']=='PASS' and r['F2_context_nonconstant'] for r in sub)
    return gates,summary

def parameter_activity_audit(records):
    rows=[];summary={}
    for key,phases in records.items():
      ds,split,seed,label=key;tr=phases['train'];audit=tr.get('parameter_activity_audit',{})
      row={'dataset':ds,'split_id':f'S{split}','split_seed':split,'optimizer_seed':seed,'task_arm':label,
        'runtime_arm':ARMS[label],'declared_trainable_parameters':tr.get('added_parameters'),
        'initialized_parameter_tensors':audit.get('initialized_parameters'),
        'parameter_tensors_with_any_update':audit.get('parameters_with_any_update'),
        'changed_scalar_parameter_count':audit.get('changed_scalar_parameter_count'),
        'expected_structurally_connected':audit.get('expected_structural_counts',{}).get('structurally_connected'),
        'expected_structurally_disconnected':audit.get('expected_structural_counts',{}).get('structurally_disconnected'),
        'capacity_pad_gradients_none':all(x.get('grad_is_none',False) for x in tr.get('unreadable_capacity_pad_gradient_audit',{}).values())}
      rows.append(row)
    for label in ARMS:
      sub=[r for r in rows if r['task_arm']==label]
      expected=records[(DATASETS[0],SPLITS[0],SEEDS[0],label)]['train'].get('parameter_activity_audit',{}).get('expected_structural_counts',{})
      changed=np.asarray([r['changed_scalar_parameter_count'] for r in sub if r['changed_scalar_parameter_count'] is not None],float)
      summary[label]={'runtime_arm':ARMS[label],'nominal_parameter_count':308,
        'structurally_connected_topological':expected.get('structurally_connected'),
        'structurally_disconnected_topological':expected.get('structurally_disconnected'),
        'fit_count':len(sub),'changed_scalar_parameters_mean':float(changed.mean()) if len(changed) else None,
        'changed_scalar_parameters_min':int(changed.min()) if len(changed) else None,
        'changed_scalar_parameters_max':int(changed.max()) if len(changed) else None,
        'all_unreadable_capacity_pads_have_no_gradient':all(r['capacity_pad_gradients_none'] for r in sub),
        'interpretation':'structural reachability follows frozen wiring; observed parameter updates are separate and do not establish causal use'}
    return rows,summary

def write_reports(stats,arms,route,assoc,fnrows,ledger):
    strict={(r['dataset'],r['control']):r['strict_contrast_pass'] for r in stats['tests']}
    exploratory={(r['dataset'],r['control']):r['exploratory_positive'] for r in stats['tests']}
    classes={}
    for ctrl,name in [('F0','fixed equal fusion'),('F1','global learned fusion'),('F3','shuffled context'),('F4','repeated GRAPH')]:
      nstrict=sum(strict[(ds,ctrl)] for ds in DATASETS);nexp=sum(exploratory[(ds,ctrl)] for ds in DATASETS)
      classes[ctrl]='SUPPORTED' if nstrict>=2 else 'EXPLORATORY' if nexp>=1 else 'UNSUPPORTED'
    relation=[(r['dataset'],r['control'],r['mean_equal_split_weighted_delta'],r['split_wins'],r['ci95_hierarchical_split_seed_bootstrap'],r['holm_adjusted_p']) for r in stats['tests']]
    dsr_performance='SUPPORTED' if sum(strict[(ds,'F0')] for ds in DATASETS)>=2 else 'MIXED' if any(exploratory[(ds,'F0')] for ds in DATASETS) else 'UNSUPPORTED'
    d_context='SUPPORTED' if sum(strict[(ds,'F3')] for ds in DATASETS)>=2 else 'UNRESOLVED' if any(exploratory[(ds,'F3')] for ds in DATASETS) else 'UNSUPPORTED'
    d_complement='SUPPORTED' if sum(strict[(ds,'F4')] for ds in DATASETS)>=2 else 'UNRESOLVED' if any(exploratory[(ds,'F4')] for ds in DATASETS) else 'UNSUPPORTED'
    d_fixed='SUPPORTED' if sum(strict[(ds,'F0')] for ds in DATASETS)>=2 else 'EXPLORATORY' if any(exploratory[(ds,'F0')] for ds in DATASETS) else 'UNSUPPORTED'
    d_global='SUPPORTED' if sum(strict[(ds,'F1')] for ds in DATASETS)>=2 else 'EXPLORATORY' if any(exploratory[(ds,'F1')] for ds in DATASETS) else 'UNSUPPORTED'
    per_control_gate={c:sum(strict[(ds,c)] for ds in DATASETS)>=2 for c in CONTROLS}
    f0_by_ds={ds:next(r['mean_equal_split_weighted_delta'] for r in stats['tests'] if r['dataset']==ds and r['control']=='F0') for ds in DATASETS}
    f0_nonpass=[ds for ds in DATASETS if not strict[(ds,'F0')]]
    remaining_f0_ok=all(f0_by_ds[ds]>=-.002 for ds in f0_nonpass)
    overall_gate=bool(all(per_control_gate.values()) and remaining_f0_ok)
    gate_lines=[]
    for r in stats['tests']:
      gate_lines.append(f"| {r['dataset']} | {r['control']} | {r['mean_equal_split_weighted_delta']:+.6f} | {r['split_wins']}/12 | [{r['ci95_hierarchical_split_seed_bootstrap'][0]:+.6f}, {r['ci95_hierarchical_split_seed_bootstrap'][1]:+.6f}] | {r['exact_two_sided_signflip_p']:.5g} | {r['holm_adjusted_p']:.5g} | {'PASS' if r['strict_contrast_pass'] else 'NO'} |")
    metric_lookup={(r['dataset'],r['arm'],r['metric']):r for r in arms if r['phase']=='confirmation'}
    metric_table=['| Dataset | Arm | CE | MRR | Hits@10 | Hits@20 | AUC | AP |','|---|---|---:|---:|---:|---:|---:|---:|']
    for ds in DATASETS:
      for arm in ARMS:
        cols=[]
        for metric in ('ce','mrr','hits10','hits20','auc','ap'):
          r=metric_lookup[(ds,arm,metric)]
          cols.append(f"{r['mean_all_split_seed_runs']:.6f} ± {r['sd_all_split_seed_runs']:.6f}")
        metric_table.append(f"| {ds} | {arm} | "+' | '.join(cols)+' |')
    audit=readj(ART/'PRETRAIN_GATE_ALL.json')
    cover=readj(TASK/'06_STATISTICS'/'STRUCTURAL_COVERAGE.json')['by_dataset']
    params=readj(TASK/'06_STATISTICS'/'PARAMETER_ACTIVITY_AUDIT.json')['arms']
    param_line='; '.join(f"{a}: {params[a]['structurally_connected_topological']} connected / {params[a]['structurally_disconnected_topological']} disconnected" for a in ARMS)
    pbd_line='; '.join(f"{ds}: train PBD-nonzero mean {cover[ds]['PBD_Dmean_nonzero_train']['mean']:.3%} (range {cover[ds]['PBD_Dmean_nonzero_train']['min']:.3%}–{cover[ds]['PBD_Dmean_nonzero_train']['max']:.3%}), discovery mean {cover[ds]['PBD_Dmean_nonzero_discovery']['mean']:.3%}" for ds in DATASETS)
    report=f'''# DSR Routing — Fresh Split Confirmation Final Report

STATUS: EXECUTED  
WORKSPACE: DCDLP-main  
TRAINING FITS: {len(ledger)} / 1800  
FRESH SPLITS: 12 train-derived partitions per dataset (36 dataset/split audits total)  
OPTIMIZER SEEDS: 10 paired within each split  
EPOCHS / CHECKPOINT: 5 / fixed final epoch  
HISTORICAL TEST ACCESSED: NO  
R-HSPE / DSR / NCNC MODIFIED: NO / NO / NO

## Executive decision

- DSR full-model performance vs fixed equal R/G/P fusion: **{dsr_performance}**.
- Candidate-conditioned routing vs fixed fusion (F2−F0): **{d_fixed}**.
- Candidate-conditioned routing vs global learned weights (F2−F1): **{d_global}**.
- Candidate-context necessity vs shuffled context (F2−F3): **{d_context}**.
- Expert complementarity vs repeated GRAPH experts (F2−F4): **{d_complement}**.
- Overall all-control promotion gate: **{'PASS' if overall_gate else 'NOT PASSED'}**.
- Novelty: **HIGH_OVERLAP_RISK** for general candidate-conditioned link-predictor gating; no priority claim is made. See Link-MoE comparison below.

These confirmatory inferences are conditional on the source graph and the 12 random partitions per dataset. The ten optimizer seeds are paired training replicates nested within a split, not independent graphs.

## Primary confirmation MRR contrasts

Positive Δ means F2/DSR is higher. Each p-value is an exact two-sided sign-flip over the 12 split means; Holm correction covers all 12 dataset-by-control contrasts. The 95% interval resamples split IDs outside and paired optimizer seeds inside (10,000 draws).

| Dataset | F2−control | Mean ΔMRR | Split wins | Hierarchical 95% CI | Exact p | Holm p | Preregistered contrast gate |
|---|---|---:|---:|---:|---:|---:|---|
{chr(10).join(gate_lines)}

Strict gate: mean ΔMRR ≥ 0.002, at least 10/12 split wins, interval lower bound >0 and Holm p<0.05. The aggregate routing claim requires passing on at least two datasets for each critical control; dataset-level estimates are all shown.

## Full metrics and paired results

`arm_metric_summary.csv` contains Discovery and Confirmation CE, MRR, Hits@10, Hits@20, AUC and AP by arm. Means are reported both over 120 split/optimizer-seed runs and as equally weighted means of the 12 split means. AP is recalculated from saved positive/negative score vectors because the frozen evaluator did not emit AP. `paired_seed_contrasts.csv` provides every paired seed value, and `split_contrasts.csv` summarizes within-split pairing. CE contrast is oriented as control CE−F2 CE so positive favors F2.

Confirmation metrics below are descriptive mean ± SD across 120 runs per arm; the SD combines split and optimizer variation and is not a graph-level confidence interval.

{chr(10).join(metric_table)}

## Fresh-split and source audit

All {audit['dataset_split_audits']} dataset/split pretraining gates passed across the 12 new partitions. Source hashes, train-only candidate construction, target masking, endpoint symmetry, exact P3 checks, train-occurrence normalization, branch identities, parameter counts and A9 intervention power are in `00_PROTOCOL`, `01_SOURCE_AUDIT`, and `03_EXPERIMENTS/pretraining_gates`. The split pools partition only the original training-positive population. They share one source graph; they are not independent graph datasets. Original historical validation/test fields were never loaded; confirmation is the task-created seal formed from the reserved portion of original training positives.

PBD coverage is sparse on these candidate pools: {pbd_line}. This limits how often the P expert can receive nonzero dispersion input; it is reported without redesigning the frozen expert.

Nominal added parameters are 308 for every arm. Per-fit changed-scalar and frozen-wire reachability counts are in `06_STATISTICS/PARAMETER_ACTIVITY_AUDIT.json`; the structural connected/disconnected values are input-graph reachability, not an assertion of causal usage.

The nominal match does not imply equal active capacity: {param_line}. The disconnected padding coordinates are intentionally unreadable and their gradients are audited separately. This is a limitation of the capacity-matched controls and is retained in the interpretation.

## Router and expert diagnostics

See `05_ROUTER_DIAGNOSTICS/router_run_summary.csv`, `ROUTER_CONTEXT_ASSOCIATIONS.csv`, and the per-checkpoint `route_contributions.npz` arrays. Router alpha variation, entropy, expert concentration, candidate-feature associations and contribution magnitudes are descriptive. They are not causal evidence. F2−F3 MRR is the preregistered intervention comparison; F2−F4 tests whether the R/G/P result is beyond repeated GRAPH experts.

## Training-negative false-negative audit

`FALSE_NEGATIVE_SENSITIVITY.csv` intersects the exact inner-train-only negative schedules used during training with held-out discovery/confirmation positives, after the training lock. These counts are retrospective sensitivity evidence only: no negative was filtered and no run was changed. Reported rates measure sampled negative occurrences and distinct held-out positives encountered.

## Interpretation, paper and next direction

The frozen DSR router is a candidate-conditioned softmax mixture over structural experts. This family has substantial prior-art overlap: Link-MoE (Ma et al., NeurIPS 2024) uses a per-pair gate over link-prediction/GNN experts informed by pair features and structural heuristics ([official NeurIPS record](https://proceedings.neurips.cc/paper_files/paper/2024/hash/1d0bcb52067128f826c86db234280dce-Abstract-Conference.html)). DSR's exact expert definitions, frozen R-HSPE/PBD features, residual host coupling and training recipe may be an implementation-specific distinction; performance alone cannot establish a distinct gating mechanism or priority.

If the strict controls do not all replicate, present DSR as an auxiliary structural-fusion component, state which particular comparison survives, and avoid claims of routing necessity or expert complementarity where their gates fail. Given V34A's lack of robust R-HSPE structural-necessity evidence and V35A's exploratory/unresolved outcome, stop open-ended innovation-2 searches. The highest-value next scientific direction is to strengthen the paper's evidence boundary and transfer story for frozen R-HSPE/DSR on a genuinely independent graph/hypergraph source under a protocol fixed before labels are exposed, rather than add another correlated statistic. This recommendation does not start an experiment.

## Integrity

Training lock: `{sha_file(ART/'TRAINING_LOCK.json')}`.  
Confirmation scoring manifest: `{sha_file(ART/'CONFIRMATION_SCORING_COMPLETE.json')}`.  
Historical test: untouched. Checkpoints are final epoch only; no validation-driven model selection or tuning occurred.
'''
    (TASK/'FINAL_REPORT.md').write_text(report,encoding='utf-8')
    decision=f'''# Scientific Review and Paper Positioning

## Separate decisions

- DSR full model vs fixed equal fusion: **{dsr_performance}**.
- DSR vs fixed fusion: **{d_fixed}**.
- DSR vs global learned fusion: **{d_global}**.
- Context necessity (F2 vs F3): **{d_context}**.
- Expert complementarity (F2 vs F4): **{d_complement}**.
- Novelty: **HIGH_OVERLAP_RISK**.
- Overall all-control promotion gate: **{'PASS' if overall_gate else 'NOT PASSED'}**.

## Defensible interpretation

The study is confirmation evidence on three source graphs and twelve re-partitions of each source's existing training edges. Split resampling supports sensitivity to the partition process but does not substitute for new graph samples. Ten optimization seeds estimate paired training variability conditional on each partition.

The router weights and branch contribution magnitudes are observational model diagnostics. A high alpha on an expert does not establish a causal mechanism. The strongest mechanism evidence is a reproducible F2 advantage over the relevant controlled arm with the planned paired uncertainty procedure.

## Relationship to Link-MoE

Link-MoE (Ma et al., NeurIPS 2024) already uses pair-dependent gating over link predictors/GNN experts with structural information. DSR may be described precisely as a residual NCNC fusion of frozen R-HSPE, GRAPH and PBD experts using its specified six-coordinate candidate context and shared V32 recipe. Do not claim candidate-conditioned mixture gating itself is novel. The exact relation and observed mechanism results should be explicit in any paper.

## Paper recommendation

Retain DSR as an independent contribution only if F2 clears the preregistered comparisons against the fixed/global/shuffled/repeated-GRAPH controls with the stated uncertainty. Otherwise downgrade it to an auxiliary engineering component and center the paper on the evidence that survives for R-HSPE. Do not rewrite V3.1 automatically.

## Next scientific direction if routing does not confirm

Stop DSR mechanism variants. Prioritize independent-graph transfer and carefully matched comparisons for the frozen R-HSPE contribution, with source graphs whose split protocol and candidate generation are preregistered and whose test labels remain inaccessible until the complete plan is locked. No new experiment is initiated here.
'''
    (TASK/'09_SCIENTIFIC_REVIEW'/'PAPER_POSITIONING_AND_NOVELTY.md').write_text(decision,encoding='utf-8')
    zh=f'''# DSR 新划分确认实验：结果摘要

## 结论

- DSR 相对等权融合 F0：**{d_fixed}**。
- DSR 相对全局可学习权重 F1：**{d_global}**。
- 候选上下文必要性（F2 对打乱上下文 F3）：**{d_context}**。
- R/G/P 专家互补性（F2 对重复 GRAPH F4）：**{d_complement}**。
- 整体对固定融合的结果：**{dsr_performance}**。
- 新颖性风险：**高重叠风险**。Link-MoE 已使用候选对条件门控组合链路预测/GNN 专家；本实验不能证明广义门控机制具有优先权。

## 主指标

确认集 MRR 的全部 12 个数据集×控制臂检验及 Holm 校正见 FINAL_REPORT.md 和 `06_STATISTICS/PRIMARY_CONFIRMATION_TESTS.json`。95%区间以切分为外层、优化种子为内层进行层级 bootstrap。10 个优化种子没有被当成独立图样本。

## 指标和边界

CE、MRR、Hits@10、Hits@20、AUC、AP 的逐种子发现/确认结果可追溯到 `MASTER_EXPERIMENT_LEDGER.csv` 和配对对比 CSV。AP 从保存的原始正负分数向量计算。历史 test 未访问；训练和模型定义未修改。held-out 正边被训练负采样器误采样的概率只在训练锁完成后做了回顾性审计，未用于过滤或改动训练。

V34A 未给出稳健的 R-HSPE 结构必要性证据，V35A 为探索性且机制未决。如果 DSR 未通过其预注册控制，建议将其降为辅助结构融合组件，停止创新点2的开放式变体搜索，并优先评估冻结 R-HSPE/DSR 在独立图来源上的可迁移性。本任务不启动后续实验，也不自动修改论文。
'''
    (TASK/'RESULTS_SUMMARY_ZH.md').write_text(zh,encoding='utf-8')
    table='\n'.join(['# Confirmation Metrics by Arm','',
      'Descriptive mean ± SD across 120 split×optimizer-seed runs per dataset and arm. The SD combines two sources of variation; primary inference uses split-clustered paired statistics.', '',*metric_table,''])
    (TASK/'08_TABLES'/'CONFIRMATION_METRICS.md').write_text(table,encoding='utf-8')
    c2c=f'''STATUS: EXECUTED
TASK: DSR_ROUTING_FRESH_SPLIT_CONFIRMATION
WORKSPACE: DCDLP-main
I1_MODIFIED: NO
I2_MODIFIED: NO
HISTORICAL_TEST_ACCESSED: NO

EXPERIMENTS_COMPLETED: {len(ledger)} / 1800
SPLITS: 12 train-derived partitions per dataset; three datasets
SEEDS: 10 paired optimizer seeds per split
CONTROL_DISPATCH_AUDIT: PASS (F0→A4, F1→A5, F2→A6, F3→A9, F4→A7; 308 nominal parameters each)
PRETRAINING_GATES: PASS ({readj(ART/'PRETRAIN_GATE_ALL.json')['dataset_split_audits']} dataset/split audits)
TRAINING_LOCK: {sha_file(ART/'TRAINING_LOCK.json')}
CONFIRMATION_LOCK: {sha_file(ART/'CONFIRMATION_SCORING_COMPLETE.json')}
F2_VS_F0: {d_fixed}; see split-clustered estimates and Holm family
F2_VS_F1: {d_global}
F2_VS_F3: {d_context}
F2_VS_F4: {d_complement}
CORA_RESULTS: FINAL_REPORT.md and MASTER_EXPERIMENT_LEDGER.csv
PUBMED_RESULTS: FINAL_REPORT.md and MASTER_EXPERIMENT_LEDGER.csv
CITESEER_RESULTS: FINAL_REPORT.md and MASTER_EXPERIMENT_LEDGER.csv
SPLIT_STABILITY: 12 split means per contrast; exact sign-flip; 10,000 hierarchical bootstrap draws; Holm family of 12
ROUTER_CONTEXT_MECHANISM: {d_context}; weight-feature associations are descriptive, not causal
EXPERT_COMPLEMENTARITY: {d_complement}
LINK_MOE_OVERLAP: HIGH_OVERLAP_RISK; Link-MoE (Ma et al., NeurIPS 2024) already uses pair-dependent gating over link-prediction experts
DSR_FINAL_STATUS: {dsr_performance}; all-control gate {'PASS' if overall_gate else 'NOT PASSED'}
RECOMMENDED_PAPER_POSITIONING: {'State only the comparisons that pass; performance does not establish novelty.' if overall_gate else 'Use DSR as an auxiliary structural-fusion component; do not claim routing necessity or expert complementarity where gates fail.'}
P0_ISSUES: {'None identified in locked experiment integrity checks.' if all(r['confirmation_score_error']<=2e-5 for r in ledger) else 'Review confirmation score parity rows above tolerance.'}
P1_ISSUES: Nominal parameter counts match but reachable capacity differs ({param_line}); PBD dispersion is sparse; three source graphs with repeated partitions do not establish independent-graph generalization; general gating novelty overlaps Link-MoE.
NEXT_EXPECTED_STEP: FINAL_I1_I2_RESEARCH_DECISION
'''
    (TASK/'C2C_HANDOFF.md').write_text(c2c,encoding='utf-8')
    return {'classifications':{'DSR_FULL_MODEL_PERFORMANCE':dsr_performance,'DSR_VS_FIXED_FUSION':d_fixed,'DSR_VS_GLOBAL_FUSION':d_global,
      'DSR_CONTEXT_NECESSITY':d_context,'DSR_EXPERT_COMPLEMENTARITY':d_complement,'DSR_NOVELTY':'HIGH_OVERLAP_RISK'},
      'all_control_promotion_gate':overall_gate,'gate_values':relation}

def main():
    audit_complete();records=load_records();ledger,paired,splitrows,armrows=build_metric_tables(records)
    write_csv(OUT/'MASTER_EXPERIMENT_LEDGER.csv',ledger)
    write_csv(HERE/'paired_seed_contrasts.csv',paired)
    write_csv(HERE/'split_contrasts.csv',splitrows)
    write_csv(HERE/'arm_metric_summary.csv',armrows)
    write_csv(TASK/'08_TABLES'/'ARM_METRIC_SUMMARY.csv',armrows)
    parrows,parsummary=parameter_activity_audit(records)
    write_csv(TASK/'06_STATISTICS'/'PARAMETER_ACTIVITY.csv',parrows)
    writej(TASK/'06_STATISTICS'/'PARAMETER_ACTIVITY_AUDIT.json',{'arms':parsummary,'fit_count':len(parrows),'test_opened':False})
    coverage,cover_summary=structural_coverage_audit()
    write_csv(TASK/'06_STATISTICS'/'STRUCTURAL_COVERAGE.csv',coverage)
    writej(TASK/'06_STATISTICS'/'STRUCTURAL_COVERAGE.json',{'by_dataset':cover_summary,'rows':len(coverage),'test_opened':False})
    stats=primary_statistics(paired,splitrows);writej(HERE/'PRIMARY_CONFIRMATION_TESTS.json',stats)
    route,assoc,control,pairroute=route_diagnostics(records)
    write_csv(TASK/'05_ROUTER_DIAGNOSTICS'/'router_run_summary.csv',route)
    write_csv(TASK/'05_ROUTER_DIAGNOSTICS'/'ROUTER_CONTEXT_ASSOCIATIONS.csv',assoc)
    write_csv(TASK/'05_ROUTER_DIAGNOSTICS'/'router_candidate_control_summary.csv',control)
    write_csv(TASK/'05_ROUTER_DIAGNOSTICS'/'ROUTER_PAIRED_CONTEXT_DIAGNOSTICS.csv',pairroute)
    fn=false_negative_audit();write_csv(TASK/'05_ROUTER_DIAGNOSTICS'/'FALSE_NEGATIVE_SENSITIVITY.csv',fn)
    decision=write_reports(stats,armrows,route,assoc,fn,ledger)
    writej(HERE/'ANALYSIS_MANIFEST.json',{'state':'COMPLETE','ledger_rows':len(ledger),'paired_seed_rows':len(paired),
       'split_contrast_rows':len(splitrows),'primary_tests':len(stats['tests']),'router_rows':len(route),
       'router_association_rows':len(assoc),'false_negative_audit_rows':len(fn),'decision':decision,
       'primary_source':'post-lock task confirmation scores and original frozen-runner discovery score vectors',
       'test_opened':False,'innovation1_modified':False,'innovation2_modified':False,
       'analysis_source_sha256':sha_file(__file__)})
    print('ANALYSIS_COMPLETE',json.dumps(decision,indent=2),flush=True)

if __name__=='__main__':main()
