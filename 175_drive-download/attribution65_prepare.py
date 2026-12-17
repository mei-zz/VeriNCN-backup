# coding: utf-8
from pathlib import Path
import csv,json,hashlib,shutil,subprocess
from converge64_inventory import OUT as OLD
REPO=Path('E:/我的资料库/Documents/Downloads/DCDLP-main')
NAME='CONTEXT_ATTRIBUTION_20261025';SRC=REPO/NAME
OUT=OLD.parent/'65_CONTEXT_ATTRIBUTION_20261025'
OUT.mkdir(exist_ok=True)
DS=['cora','citeseer','pubmed','collab','hgb_pubmed']

def dump(name,data):
    for base in [SRC,OUT]:(base/name).write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf8')

def main():
    assert REPO.name=='DCDLP-main'
    root=subprocess.check_output(['git','-C',str(REPO),'rev-parse','--show-toplevel']).decode().strip()
    assert Path(root).resolve()==REPO.resolve()
    reused=[];refs={d:{str(s):[] for s in range(3)} for d in DS};citation_checks=[]
    inv=json.loads((OLD/'final_analysis/FINAL_REMOTE_INVENTORY.json').read_text(encoding='utf8'))
    records={}
    for host in inv:
        for e in host['snapshot']['results']:
            r=e['result'];records[r['dataset'],r['arm'],r['seed']]=r
    for row in json.loads((OLD/'REUSE_MANIFEST.json').read_text(encoding='utf8')):
        key=(row['dataset'],row['arm'],row['seed'])
        records[key]=json.loads((OLD/'reused'/key[0]/key[1]/('seed%d'%key[2])/'result.json').read_text(encoding='utf8'))
    for row in csv.DictReader((OLD/'final_analysis/RESULT_SOURCE_INDEX.csv').open(encoding='utf-8-sig')):
        if row['arm'] not in ['FULL','COS_CONTEXT']:continue
        d,s,arm=row['dataset'],int(row['seed']),('M11' if row['arm']=='FULL' else 'M00')
        score=Path(row['score_path']);r=records[d,row['arm'],s]
        assert r['state']=='COMPLETE' and r['epochs']==20 and r.get('test_opened') is False and score.is_file()
        dest=OUT/'reused'/d/arm/('seed%d'%s);dest.mkdir(parents=True,exist_ok=True)
        (dest/'result.json').write_text(json.dumps(r,indent=2),encoding='utf8')
        shutil.copy2(str(score),str(dest/'validation_epoch20.npz'))
        reused.append(dict(dataset=d,arm=arm,seed=s,historical_arm=row['arm'],result=str(dest/'result.json'),score=str(dest/'validation_epoch20.npz'),source_score=str(score),source_score_sha256=hashlib.sha256(score.read_bytes()).hexdigest()))
        neg=[x.get('negative_hash',x.get('negative_sha256')) for x in r.get('trace',[])]
        neg=neg if neg and all(x is not None for x in neg) else []
        params=r.get('parameters',r.get('parameter_audit',{}).get('total_parameters'))
        assert params is not None,(d,s,row['arm'])
        refs[d][str(s)].append(dict(arm=arm,parameters=params,input_hashes=r.get('input_hashes',{}),negative_trace=neg))
    stage17=OLD.parent/'17_L2_JOINT_OPTIMIZATION_20261019/results'
    for d in DS[:3]:
        for s in range(3):
            base=stage17/d/('seed_%d'%s);rich=json.loads((base/'RICH_JOINT/result.json').read_text(encoding='utf8'));full=json.loads((base/'CONTRAST_JOINT/result.json').read_text(encoding='utf8'))
            checks=dict(dataset=d,seed=s,input_equal=rich['input_hashes']==full['input_hashes'],schedule_equal=rich['schedule_sha256']==full['schedule_sha256'],initial_equal=rich['parameter_audit']['initial_full_state_sha256']==full['parameter_audit']['initial_full_state_sha256'],training_trace_equal=rich['trace']==full['trace'],all20=rich['epochs']==full['epochs']==20,test_closed=rich['test_opened'] is full['test_opened'] is False)
            assert all(v for k,v in checks.items() if k not in ['dataset','seed']),checks
            citation_checks.append(checks)
            score=base/'RICH_JOINT/validation_scores_epoch20.npz';dest=OUT/'reused'/d/'M01'/('seed%d'%s);dest.mkdir(parents=True,exist_ok=True)
            shutil.copy2(str(score),str(dest/'validation_epoch20.npz'));shutil.copy2(str(base/'RICH_JOINT/result.json'),str(dest/'result.json'))
            reused.append(dict(dataset=d,arm='M01',seed=s,historical_arm='RICH_JOINT',result=str(dest/'result.json'),score=str(dest/'validation_epoch20.npz'),source_score=str(score),source_score_sha256=hashlib.sha256(score.read_bytes()).hexdigest()))
    assert len(reused)==39
    # Pair the two newly trained arms on one runtime per seed. Smaller citation
    # work uses existing caches; no copies/rebuilds of the large event caches.
    queues={1:dict(max_workers=2,jobs=[]),3:dict(max_workers=2,jobs=[]),4:dict(max_workers=2,jobs=[])}
    for d,i in [('cora',1),('citeseer',1),('pubmed',3)]:
        queues[i]['jobs'] += [dict(dataset=d,arm='M10',seed=s) for s in range(3)]
    for s,i in [(0,1),(1,3),(2,4)]:
        queues[i]['jobs'] += [dict(dataset='collab',arm=a,seed=s) for a in ['M10','M01']]
    for s,i in [(0,4),(1,3),(2,1)]:
        queues[i]['jobs'] += [dict(dataset='hgb_pubmed',arm=a,seed=s) for a in ['M10','M01']]
    # Heavy dataset alternation permits graph/cache CPU and GPU overlap.
    for i in queues:
        j=queues[i]['jobs'];small=[q for q in j if q['dataset'] not in ['collab','hgb_pubmed']]
        co=[q for q in j if q['dataset']=='collab'];hg=[q for q in j if q['dataset']=='hgb_pubmed']
        queues[i]['jobs']=small+[x for pair in zip(co,hg) for x in pair]
    assert sum(len(x['jobs']) for x in queues.values())==21
    expected={(d,a,s) for d in DS for a in ['M00','M10','M01','M11'] for s in range(3)}
    present={(j['dataset'],j['arm'],j['seed']) for j in reused}
    assigned={(j['dataset'],j['arm'],j['seed']) for q in queues.values() for j in q['jobs']}
    assert not present&assigned and present|assigned==expected
    protocol=dict(task='CONTEXT_2X2_ATTRIBUTION_STAGE_A',datasets=DS,epochs=20,seeds=[0,1,2],expected_cells=60,reused=39,new_fits=21,
        factor_router=dict(off='replace scalar r with endpoint cosine; preserve other router inputs',on='original r'),factor_head=dict(off='[cos,cos]',on='[cos,r]'),
        primary=dict(cora='MRR',citeseer='MRR',pubmed='MRR',collab='Hits@50',hgb_pubmed='fixed source-relation head-group MRR'),
        effects=dict(router='((M10-M00)+(M11-M01))/2',head='((M01-M00)+(M11-M10))/2',interaction='M11-M10-M01+M00'),
        inference='paired query bootstrap; same indices for all arms; keep all3seed columns; never pool queries xseeds; pointwise descriptive95%CIs',
        gates_or_rank_loss_training=False,test_opened=False,forbidden_server='.245',lastfm='deferred; not a six-network confirmation',
        stopping='stop foreground after detached stability; report all adverse results; no automatic StageB/C')
    dump('PROTOCOL65.json',protocol);dump('REUSE_MANIFEST.json',reused);dump('MATCHING_REFERENCES.json',refs);dump('RICH_JOINT_REUSE_CHECK.json',citation_checks);dump('JOB_MANIFEST.json',queues)
    files=[SRC/'runner65.py',SRC/'controller65.py',REPO/'FIXED_MODEL_CONVERGENCE_20261025/runner64.py',REPO/'L2_JOINT_OPTIMIZATION_20261019/runner.py',REPO/'PAPER_THREE_INNOVATIONS_FINAL_20261017/common.py',REPO/'PAPER_OGBL_COLLAB_20261019/runner.py']
    dump('SOURCE_FREEZE.json',dict(files={str(p.relative_to(REPO)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}))
    dump('WORKSPACE_VERIFICATION.json',dict(expected='DCDLP-main',observed=root,head=subprocess.check_output(['git','-C',str(REPO),'rev-parse','HEAD']).decode().strip(),test_opened=False))
    for p in SRC.glob('*.py'):shutil.copy2(str(p),str(OUT/p.name))
    print(json.dumps(dict(workspace='DCDLP-main',expected=60,reused=39,new=21,queue_sizes={str(k):len(v['jobs']) for k,v in queues.items()})))

if __name__=='__main__':main()
