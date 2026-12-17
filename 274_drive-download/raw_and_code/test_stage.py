"""Authorized, fixed 60-checkpoint test batch after all training is complete."""
import time,sys,traceback,csv,itertools,hashlib
import numpy as np
import torch
import runner as r

def gate():
    auth=r.read(r.OUT/'TEST_AUTHORIZATION.json');assert auth['authorized'] and auth['epochs']==[20,100] and auth['checkpoint_count']==60
    lock=r.read(r.OUT/'TEST_STAGE_SOURCE_FREEZE.json')
    for p,h in lock['files'].items():assert r.sha(r.ROOT/p)==h,'TEST_STAGE_SOURCE_CHANGED '+p
    r.verify()

def test_arrays(ds):
    gate();a=r.arrays(ds)
    path=r.ROOT/'HYPERGRAPH_RESEARCH/HSPE_V17_2/candidates/citeseer_test.npz' if ds=='citeseer' else r.Path('/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/R_HSPE_BENCHMARK_V17_3/input_cache')/(ds+'.npz')
    with np.load(path) as z:
        ps=z['positive' if ds=='citeseer' else 'test_pos'].copy();ns=z['negative' if ds=='citeseer' else 'test_neg'].copy()
    # The historical V17 audit uses a different hash convention. Compare the
    # current raw-array-byte hashes to both actual publication scoring batches.
    for reference in (r.ROOT/'PAPER_THREE_INNOVATIONS_FINAL_20261017/test'/ds/'seed_0/D_CONTEXT/result.json',
                      r.ROOT/'TEST20_20261018/test'/ds/'seed_0/D_CONTEXT/result.json'):
        expected=r.read(reference)
        assert r.ah(ps)==expected['test_positive_hash'] and r.ah(ns)==expected['test_negative_hash']
    a.update(valid_pos=ps,valid_neg=ns);return a

def test_store(ds):
    a=test_arrays(ds);g=r.graph(a);n=len(a['x']);dest=r.HERE/'test_cache'/ds;dest.mkdir(parents=True,exist_ok=True)
    kk=np.unique(np.r_[r.keys(a['valid_pos'],n),r.keys(a['valid_neg'],n)])
    assert not np.isin(kk,r.keys(a['train'],n)).any(),'TEST_CANDIDATE_IN_TRAIN_GRAPH'
    c=r.config(ds);h,tab,cards=r.official_tables(g,c);gt=r.to_gpu_table(tab);gc=cards.cuda()
    sf=np.zeros((len(kk),c.max_hash_hops*(c.max_hash_hops+2)),np.float32)
    for j in range(0,len(kk),2048):
        pp=r.pairs(kk[j:j+2048],n);sf[j:j+len(pp)]=h.get_subgraph_features(torch.tensor(pp,device='cuda'),gt,gc,batch_size=2048).cpu().numpy()
    np.save(dest/'keys.npy',kk);np.save(dest/'features.npy',sf)
    store=r.Store(ds);store.a=a;store.k=torch.tensor(kk,device='cuda');store.sf=torch.tensor(sf,device='cuda')
    r.write(dest/'READY.json',dict(state='COMPLETE',test_positive_hash=r.ah(a['valid_pos']),test_negative_hash=r.ah(a['valid_neg']),
                                  candidate_count=len(kk),training_edges_used=True,validation_edges_used=False,labels_used_for_features=False))
    return store

def summarize(records):
    out=r.OUT;signs=np.array(list(itertools.product((-1,1),repeat=10)));contrasts=[];means=[]
    for ds in ('cora','pubmed','citeseer'):
        for ep in (20,100):
            rr=[v for v in records if v['dataset']==ds and v['epoch']==ep]
            assert len(rr)==10
            means.append(dict(dataset=ds,epoch=ep,**{m:dict(mean=float(np.mean([v['test'][m] for v in rr])),sd=float(np.std([v['test'][m] for v in rr],ddof=1))) for m in ('mrr','ce','hits10','hits20','auc','ap')}))
            xx=[]
            for seed in range(10):
                full=r.read(r.ROOT/'TEST20_20261018/test'/ds/('seed_'+str(seed))/'D_CONTEXT/result.json')['test']['mrr']
                buddy=next(v['test']['mrr'] for v in rr if v['seed']==seed);xx.append(full-buddy)
            x=np.array(xx);rng=np.random.RandomState(20261018);ci=np.quantile(x[rng.randint(10,size=(10000,10))].mean(1),[.025,.975])
            contrasts.append(dict(dataset=ds,complete_epoch=20,buddy_epoch=ep,delta_mean=float(x.mean()),wins=int(sum(x>0)),per_seed=xx,ci=ci.tolist(),p=float(np.mean(np.abs(signs.dot(x)/10)>=abs(x.mean())-1e-15))))
    last=0
    for j,i in enumerate(sorted(range(6),key=lambda k:contrasts[k]['p'])):last=max(last,min(1.,(6-j)*contrasts[i]['p']));contrasts[i]['holm_p']=last
    r.write(out/'TEST_RESULTS.json',dict(state='COMPLETE',checkpoints=60,records=records,means=means,paired_contrasts=contrasts,test_reuse=True,no_selection=True))
    flat=[dict(dataset=v['dataset'],seed=v['seed'],epoch=v['epoch'],**v['test']) for v in records]
    with (out/'ALL_PER_SEED_TEST.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(flat[0]));w.writeheader();w.writerows(flat)
    report=['# BUDDY external baseline results','',
            'Official author-source BUDDY with candidate-target-deleted sketches and one-hop features. Same existing split and ten seeds. Epochs1–20 share the host negative schedule;21–100 extend the fixed pool. No parameter or checkpoint selection.','',
            '|Dataset|BUDDY epochs|MRR mean ± SD|CE|Hits@10|Hits@20|AUC|AP|','|---|---:|---:|---:|---:|---:|---:|---:|']
    for v in means:
        report.append('|'+v['dataset']+'|'+str(v['epoch'])+'|'+f"{v['mrr']['mean']:.6f} ± {v['mrr']['sd']:.6f}"+'|'+ '|'.join(f"{v[m]['mean']:.6f}" for m in ('ce','hits10','hits20','auc','ap'))+'|')
    report+=['','## Complete20 minus BUDDY test MRR','',
             '|Dataset|BUDDY epochs|Mean difference|Wins|95% paired bootstrap CI|Holm p (6)|','|---|---:|---:|---:|---|---:|']
    for v in contrasts:report.append(f"|{v['dataset']}|{v['buddy_epoch']}|{v['delta_mean']:+.6f}|{v['wins']}/10|{v['ci']}|{v['holm_p']:.6f}|")
    report+=['','## Boundaries','',
             'The20-vs20 comparison matches epoch count, not architecture, optimizer, minibatch compute or preprocessing. BUDDY100 is a longer-budget reference. The fixed test set is reused under explicit authorization. Seeds repeat optimization on fixed graphs. Target-local deletion is an adaptation to the upstream global-precomputation method; these scores do not reproduce the original public benchmark. All60 declared checkpoints are reported.']
    (out/'FINAL_REPORT.md').write_text('\n'.join(report)+'\n',encoding='utf8')
    (out/'C2C_HANDOFF.md').write_text('STATUS: EXECUTED\nTASK: PAPER_BUDDY_BASELINE_20261018\nWORKSPACE: DCDLP-main\nTRAINING_RUNS: 30/30\nTEST_CHECKPOINTS: 60/60\nTEST_AUTHORIZED: YES\nTEST_REUSE: YES\nNEW_SPLIT: NO\nHISTORICAL_METHODS_MODIFIED: NO\nNEXT_EXPECTED_STEP: EXTERNAL_BASELINE_REVIEW\n',encoding='utf8')

def main():
    started=time.time();gate()
    while True:
        p=r.HERE/'STATUS.json';state=r.read(p) if p.exists() else dict(state='STARTING')
        assert state['state']!='FAILED','TRAINING_CONTROLLER_FAILED'
        if state['state']=='TRAINING_COMPLETE_TEST_CLOSED':break
        r.write(r.HERE/'TEST_STATUS.json',dict(state='WAITING_FOR_TRAINING',training_completed=state.get('completed',0),test_accessed=False))
        assert time.time()-started<4*3600,'TRAINING_WAIT_BUDGET';time.sleep(15)
    for ds in ('cora','pubmed','citeseer'):
        for seed in range(10):assert r.read(r.HERE/'training'/ds/('seed_'+str(seed))/'result.json')['state']=='COMPLETE'
    gate();records=[]
    for ds in ('cora','pubmed','citeseer'):
        store=test_store(ds);c=r.config(ds)
        for seed in range(10):
            tr=r.HERE/'training'/ds/('seed_'+str(seed));source=r.read(tr/'result.json')
            for ep in (20,100):
                dest=r.HERE/'test'/ds/('seed_'+str(seed))/('epoch_'+str(ep));dest.mkdir(parents=True,exist_ok=True)
                if (dest/'result.json').exists():
                    row=r.read(dest/'result.json');assert row['state']=='COMPLETE';records.append(row);continue
                ck=tr/('epoch'+str(ep)+'.pt');assert r.sha(ck)==source['checkpoint_hashes'][str(ep)]
                model=r.BUDDY(c,store.x.shape[1]).cuda();weights=torch.load(ck,map_location='cuda',weights_only=True);assert weights['epoch']==ep
                model.load_state_dict(weights['model']);metric,secs=r.evaluate(model,store,dest,ep)
                # evaluate writes a scores file with validation naming; this folder and result explicitly label it test.
                scores=dest/('validation_epoch'+str(ep)+'.npz');scores.rename(dest/'scores.npz')
                row=dict(state='COMPLETE',dataset=ds,seed=seed,epoch=ep,split='test',test=metric,
                         checkpoint_sha256=r.sha(ck),test_positive_hash=r.ah(store.a['valid_pos']),test_negative_hash=r.ah(store.a['valid_neg']),
                         seconds=secs,test_authorized=True,test_used_for_model_selection=False)
                r.write(dest/'result.json',row);records.append(row);del model
                r.write(r.HERE/'TEST_STATUS.json',dict(state='SCORING',completed=len(records),planned=60,test_accessed=True))
        del store;torch.cuda.empty_cache()
    summarize(records);r.write(r.HERE/'TEST_STATUS.json',dict(state='COMPLETE',completed=60,planned=60,test_accessed=True,seconds=time.time()-started))

if __name__=='__main__':
    try:main()
    except BaseException:
        r.write(r.HERE/'TEST_STATUS.json',dict(state='FAILED',traceback=traceback.format_exc()));raise
