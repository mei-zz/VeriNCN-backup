"""Source-linked paper tables; no training or new model forward passes."""
import csv
import itertools
import math
import numpy as np
import common as c

METRICS=tuple(c.PROTOCOL['metrics'])


def csvfile(name,rows):
    path=c.OUT/'11_TABLES'/name;path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def final_report():
    validation=[];test=[];train_sources=[]
    for host,arms in (('NCNC',c.PROTOCOL['ncnc_arms']),('NCN',c.PROTOCOL['ncn_arms'])):
        for ds,seed,arm in itertools.product(c.DS,c.SEEDS,arms):
            p=c.train_path(ds,seed,arm,host)/'result.json';r=c.read(p)
            assert r['state']=='COMPLETE'
            validation.append(dict(dataset=ds,seed=seed,host=host,arm=arm,epochs=5,split='validation',
                                   **r['validation'],source=str(p.relative_to(c.ROOT))))
            train_sources.append((p,r))
    for ds,seed in itertools.product(c.DS,c.SEEDS):
        p=c.HERE/'lpformer/runtime/training'/ds/('seed_'+str(seed))/'result.json';r=c.read(p)
        validation.append(dict(dataset=ds,seed=seed,host='LPFORMER',arm='LPFORMER',epochs=100,split='validation',
                               **r['validation'],source=str(p.relative_to(c.ROOT))))
        train_sources.append((p,r))
    for ds,seed,arm in itertools.product(c.DS,c.SEEDS,list(c.PROTOCOL['ncnc_arms'])+['LPFORMER']):
        p=c.HERE/'test'/ds/('seed_'+str(seed))/arm/'result.json';r=c.read(p)
        assert r['state']=='COMPLETE' and not r['test_used_for_model_selection']
        test.append(dict(dataset=ds,seed=seed,host=r['host'],arm=arm,epochs=r['epochs'],split='test',
                         **r['test'],source=str(p.relative_to(c.ROOT))))
    assert len(validation)==630 and len(test)==510
    csvfile('ALL_PER_SEED_METRICS.csv',validation+test)
    summary=[]
    for rows,split in ((validation,'validation'),(test,'test')):
        groups=sorted(set((r['dataset'],r['host'],r['arm']) for r in rows))
        for ds,host,arm in groups:
            values=[r for r in rows if (r['dataset'],r['host'],r['arm'])==(ds,host,arm)]
            assert len(values)==10
            row=dict(dataset=ds,host=host,arm=arm,split=split,n=10,epochs=values[0]['epochs'])
            for m in METRICS:
                x=np.array([r[m] for r in values]);row.update({m+'_mean':float(x.mean()),m+'_sd':float(x.std(ddof=1)),m+'_median':float(np.median(x))})
            summary.append(row)
    csvfile('ALL_METRIC_SUMMARIES.csv',summary)
    contrasts=[];rng=np.random.RandomState(20261007)
    signs=np.array(list(itertools.product((-1,1),repeat=10)))
    for ds,(a,b) in itertools.product(c.DS,c.PROTOCOL['primary_contrasts']):
        diffs={m:np.array([next(r for r in test if r['dataset']==ds and r['seed']==s and r['arm']==a)[m]-
                          next(r for r in test if r['dataset']==ds and r['seed']==s and r['arm']==b)[m] for s in c.SEEDS]) for m in METRICS}
        d=diffs['mrr'];bootstrap=d[rng.randint(10,size=(10000,10))].mean(1)
        p=float(np.mean(np.abs(signs@d/10)>=abs(d.mean())-1e-15))
        row=dict(dataset=ds,candidate=a,control=b,mean_delta_mrr=float(d.mean()),wins=int((d>0).sum()),
                 ci_low=float(np.quantile(bootstrap,.025)),ci_high=float(np.quantile(bootstrap,.975)),exact_p=p,
                 paired_seed_deltas=d.tolist(),metric_deltas={m:float(x.mean()) for m,x in diffs.items()})
        contrasts.append(row)
    order=np.argsort([r['exact_p'] for r in contrasts]);highest=0
    for i,j in enumerate(order):
        highest=max(highest,min(1.,(len(contrasts)-i)*contrasts[j]['exact_p']));contrasts[j]['holm_p']=highest
    c.write(c.OUT/'PAIRED_CONTRASTS.json',contrasts)
    csvfile('PRIMARY_PAIRED_CONTRASTS.csv',[{k:v for k,v in r.items() if k not in ('paired_seed_deltas','metric_deltas')} for r in contrasts])
    efficiency=[]
    for p,r in train_sources:
        a=r.get('parameter_audit',{})
        efficiency.append(dict(dataset=r['dataset'],seed=r['seed'],host=r['host'],arm=r['arm'],
                               parameters=a.get('total_parameters',r.get('parameters')),
                               added_parameters=a.get('added_parameters'),
                               training_seconds=r.get('train_seconds',sum(r.get('epoch_train_seconds',[]))),
                               validation_seconds=r.get('validation_seconds'),wall_seconds=r['wall_seconds'],
                               peak_cpu_rss_mib=r.get('peak_cpu_rss_mib'),peak_gpu_mib=r.get('peak_gpu_mib',r.get('peak_gpu_mb')),
                               source=str(p.relative_to(c.ROOT))))
    csvfile('TRAINING_EFFICIENCY.csv',efficiency)
    timing=[]
    for ds,arm in itertools.product(c.DS,['B0','B3','D_CONTEXT','LPFORMER']):
        r=c.read(c.OUT/'09_EFFICIENCY'/(ds+'_'+arm+'.json'))
        timing.append(dict(dataset=ds,arm=arm,split='validation',median_seconds=r['median_seconds'],trials=5,
                           min_seconds=min(r['trials']),max_seconds=max(r['trials'])))
    csvfile('ISOLATED_VALIDATION_INFERENCE.csv',timing)
    main=['B0','B1','B2','B3','D_CONTEXT','P_COS','P_COUNT_COS','R_CONTEXT','LPFORMER']
    csvfile('MAIN_TEST_RESULTS.csv',[r for r in summary if r['split']=='test' and r['arm'] in main])
    csvfile('I3_ABLATIONS_TEST.csv',[r for r in summary if r['split']=='test' and r['arm'].startswith('D_')])
    csvfile('HOST_GENERALIZATION_VALIDATION.csv',[r for r in summary if r['host']=='NCN'])
    c.write(c.OUT/'FINAL_RESULTS.json',dict(state='COMPLETE',training=630,test_scores=510,
            primary_contrasts=contrasts,all_results_source_csv='11_TABLES/ALL_PER_SEED_METRICS.csv',
            no_new_split=True,test_used_for_model_selection=False,i1_i2_modified=False))
    positive=[r for r in contrasts if r['candidate']=='D_CONTEXT' and r['control']=='B3' and r['mean_delta_mrr']>0 and r['wins']>=6]
    readiness='READY_FOR_DRAFT_WITH_REPORTED_LIMITATIONS' if len(positive)>=2 else 'RESULTS_REVIEW_REQUIRED_BEFORE_REWRITING_CLAIMS'
    lines=['# Three-module formal paper experiment — final results','','630/630 training trajectories and510/510 fixed-checkpoint test scores complete. No new split; all predeclared datasets, seeds and arms retained.', '',
           '| Dataset | Method | Epochs | MRR mean ± SD | CE | Hits10 | Hits20 | AUC | AP |',
           '|---|---|---:|---:|---:|---:|---:|---:|---:|']
    for ds in c.DS:
        for arm in main:
            r=next(r for r in summary if r['dataset']==ds and r['arm']==arm and r['split']=='test')
            lines.append('| {} | {} | {} | {:.6f} ± {:.6f} | {} |'.format(ds,arm,r['epochs'],r['mrr_mean'],r['mrr_sd'],' | '.join('{:.6f}'.format(r[m+'_mean']) for m in ('ce','hits10','hits20','auc','ap'))))
    lines+=['','## Interpretation boundary','',
            'I3 is retained as the user-authorized practical module. Whether the complete DSR+I3 architecture improves each baseline is determined by the tables, not by its assigned innovation number. CE, ranking and calibration are different questions. Negative CiteSeer/simple-control comparisons remain visible.', '',
            'LPFormer uses100epochs versus5for hosts, with official global PPR and an adapted shared sampler; this is a documented reference comparison rather than identical training semantics or a full public benchmark reproduction. The existing historical test has appeared in prior paper iterations; this is a new authorized frozen evaluation on that test, not fresh blind evidence.', '',
            'No method, seed, epoch or dataset was changed from test results. No new split was created. Paired uncertainty is conditional on fixed graphs and optimizer seeds. No originality or causal-necessity claim follows solely from higher metrics.', '',
            'Paper status: '+readiness+'. Test was not repeated for efficiency. Manuscript writing/figures may use the archived per-seed tables after review; no automatic tuning follows this bundle.']
    (c.OUT/'FINAL_REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
    (c.OUT/'PAPER_READINESS.md').write_text('# Paper readiness\n\n'+readiness+'\n\nAll metrics and adverse controls must accompany any manuscript update. No fresh split is required under the current user instruction. This status is not a novelty guarantee or venue acceptance prediction.\n',encoding='utf8')
    (c.OUT/'C2C_HANDOFF.md').write_text('STATUS: EXECUTED\nTASK: '+c.HERE.name+'\nWORKSPACE: DCDLP-main\nTRAINING_COMPLETE: 630/630\nTEST_COMPLETE: 510/510\nNEW_SPLITS: NO\nI1_MODIFIED: NO\nI2_MODIFIED: NO\nI3: INCLUDED_AS_PRACTICAL_CONTEXT_CONTRAST_MODULE\nTEST_USED_FOR_SELECTION: NO\nPAPER_READINESS: '+readiness+'\nNEXT_EXPECTED_STEP: RESULTS_REVIEW_AND_PAPER_WRITING\n',encoding='utf8')
    return dict(state='COMPLETE',paper_readiness=readiness)
