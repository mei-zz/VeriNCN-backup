"""One missing cell of the encoding x fusion factorial. Validation only."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ.setdefault(k,'2')
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import sys,time,json,csv,itertools,resource,importlib.util
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent;OUT=ROOT/'result'/HERE.name
spec=importlib.util.spec_from_file_location('review_frozen_budget20',ROOT/'BUDGET20_20261017/budget20_common.py')
b=importlib.util.module_from_spec(spec);sys.modules[spec.name]=b;spec.loader.exec_module(b);f=b.f

def verify():
    for rel,h in f.read(OUT/'SOURCE_FREEZE.json')['files'].items():assert f.sha(ROOT/rel)==h,'REVIEW_SOURCE_CHANGED '+rel
    b.verify_sources()
def ref(ds,seed,arm):return f.read(ROOT/'BUDGET20_20261017/training'/ds/('seed_'+str(seed))/arm/'result.json')
def location(ds,seed):return HERE/'training'/ds/('seed_'+str(seed))/'COUNT_FIXED_CONTEXT'

def make(ds,seed):
    verify();v,model,pred,opt,data,tr,scope,a,stores,audit=b.make(ds,seed,'COUNT_CONTEXT')
    reference=ref(ds,seed,'COUNT_CONTEXT');assert audit['initial_full_model_hash']==reference['parameter_audit']['initial_full_model_hash']
    assert {k:f.ah(x) for k,x in a.items()}==reference['input_hashes']
    torch=v.torch;before=[f.statehash(torch,model),f.statehash(torch,pred.base.base),f.statehash(torch,pred.head)]+[f.statehash(torch,e) for e in pred.base.branches]
    del pred.base.router;pred.base.arm='A4';pred.set_store(stores['valid'])
    after=[f.statehash(torch,model),f.statehash(torch,pred.base.base),f.statehash(torch,pred.head)]+[f.statehash(torch,e) for e in pred.base.branches]
    assert before==after
    total=sum(p.numel() for m in (model,pred) for p in m.parameters());assert total-audit['base_parameters']==258
    opt=torch.optim.Adam([{'params':model.parameters(),'lr':v.p.b.NCFG[ds]['gnnlr']},{'params':pred.parameters(),'lr':v.p.b.NCFG[ds]['prelr']}])
    audit.update(arm='COUNT_FIXED_CONTEXT',initial_count_routed_hash=audit['initial_full_model_hash'],
                 initial_full_model_hash=f.statehash(torch,model,pred),added_parameters=258,total_parameters=total,
                 unchanged_component_hashes=after,reference_count_routed_initial_match=True,
                 sanity=b._sanity(v,pred,stores,'FIXED_CONTEXT'),effective_capacity_note='CountMLP and originalR differ; no equivalence claim')
    return v,model,pred,opt,data,tr,scope,a,stores,audit

def smoke():
    v,model,pred,opt,data,tr,scope,a,stores,audit=make('cora',0)
    f.write(OUT/'SANITY.json',dict(state='PASS',added_parameters=258,initial_count_reference_match=True,
        unchanged_host_graph_path_semantic_count_states=True,sanity=audit['sanity'],test_accessed=False))

def train(ds,seed):
    dest=location(ds,seed);assert not (dest/'result.json').exists(),'EXISTING_RESULT'
    v,model,pred,opt,data,tr,scope,a,stores,audit=make(ds,seed);torch=v.torch
    reference=ref(ds,seed,'COUNT_CONTEXT');plan=np.load(ROOT/'BUDGET20_20261017/schedules'/ds/('negatives_seed'+str(seed)+'.npy'),mmap_mode='r')
    assert f.ah(plan)==reference['schedule_hash'];torch.cuda.reset_peak_memory_stats();started=time.perf_counter()
    ctx={};trace=[];history=[];curve={};seconds={};original_iterator=scope['PermIterator']
    def negatives(*args,**kwargs):
        z=np.asarray(plan[ctx['epoch']-1]);ctx['negative_hash']=f.ah(z);return torch.as_tensor(z.T.copy(),dtype=torch.long,device=tr.device)
    def iterator(*args,**kwargs):
        it=original_iterator(*args,**kwargs);ctx['permutation_hash']=f.ah(it.idx.cpu().numpy());return it
    scope['negative_sampling']=negatives;scope['PermIterator']=iterator
    try:
        for epoch in range(1,21):
            ctx['epoch']=epoch;pred.set_store(stores['train']);before=time.perf_counter()
            loss=scope['train'](model,pred,data,{'train':{'edge':tr}},opt,v.p.b.NCFG[ds]['batch'],True,[],None)
            torch.cuda.synchronize();assert np.isfinite(loss)
            row=dict(epoch=epoch,negative_hash=ctx['negative_hash'],permutation_hash=ctx['permutation_hash'],cpu_rng_hash=f.ah(torch.get_rng_state().numpy()),cuda_rng_hash=f.ah(torch.cuda.get_rng_state().cpu().numpy()))
            assert all(row[k]==reference['trace'][epoch-1][k] for k in ('negative_hash','permutation_hash','cpu_rng_hash','cuda_rng_hash')),'PAIRED_STOCHASTIC_TRACE_CHANGED'
            trace.append(row);history.append(dict(epoch=epoch,loss=float(loss),seconds=time.perf_counter()-before))
            f.write(dest/'progress.json',dict(state='RUNNING',dataset=ds,seed=seed,epoch=epoch,epochs=20,seconds=time.perf_counter()-started,test_accessed=False))
            if epoch in (5,20):
                met,ps,ns,t=b._evaluate(v,model,pred,data,a,stores,'COUNT_FIXED_CONTEXT');curve[str(epoch)]=met;seconds[str(epoch)]=t
                np.savez_compressed(dest/('validation_epoch'+str(epoch)+'.npz'),positive=ps,negative=ns)
        ck=dest/'final.pt';torch.save(dict(epoch=20,model=model.state_dict(),predictor=pred.state_dict(),arm='COUNT_FIXED_CONTEXT'),ck)
        row=dict(state='COMPLETE',dataset=ds,seed=seed,arm='COUNT_FIXED_CONTEXT',epochs=20,validation=curve['20'],validation_epoch5=curve['5'],
                 history=history,trace=trace,parameter_audit=audit,train_seconds=sum(r['seconds'] for r in history),validation_seconds=seconds,
                 wall_seconds=time.perf_counter()-started,peak_gpu_mib=torch.cuda.max_memory_allocated()/2**20,
                 peak_cpu_rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,checkpoint_sha256=f.sha(ck),
                 schedule_hash=f.ah(plan),input_hashes={k:f.ah(x) for k,x in a.items()},all20_trace_match=True,test_accessed=False,new_split=False)
        f.write(dest/'result.json',row);return row
    finally:scope['PermIterator']=original_iterator

def paired(values,seed):
    x=np.array(values,dtype=np.float64);rng=np.random.RandomState(seed);ci=np.quantile(x[rng.randint(10,size=(10000,10))].mean(1),[.025,.975])
    signs=np.array(list(itertools.product((-1,1),repeat=10)))
    return dict(mean=float(x.mean()),wins=int(sum(x>0)),n=10,ci=ci.tolist(),p=float(np.mean(np.abs(signs.dot(x)/10)>=abs(x.mean())-1e-15)),per_seed=x.tolist())

def summarize():
    records=[];primary=[];secondary=[]
    for ds in ('cora','pubmed','citeseer'):
        cells={k:[] for k in ('A','B','C','D')}
        for seed in range(10):
            for cell,arm in (('A','D_CONTEXT'),('B','COUNT_CONTEXT'),('C','FIXED_CONTEXT'),('D','COUNT_FIXED_CONTEXT')):
                row=f.read(location(ds,seed)/'result.json') if cell=='D' else ref(ds,seed,arm)
                assert row['state']=='COMPLETE';met=row['validation'];cells[cell].append(met)
                records.append(dict(dataset=ds,seed=seed,cell=cell,arm=arm,epochs=20,split='validation',new_fit=cell=='D',**met))
        delta=[cells['A'][i]['mrr']-cells['D'][i]['mrr'] for i in range(10)]
        primary.append(dict(dataset=ds,contrast='A_minus_D',**paired(delta,20261018)))
        for name,terms in [('A_minus_B',{'A':1,'B':-1}),('A_minus_C',{'A':1,'C':-1}),('B_minus_D',{'B':1,'D':-1}),('C_minus_D',{'C':1,'D':-1}),('interaction_A_minus_B_minus_C_plus_D',{'A':1,'B':-1,'C':-1,'D':1})]:
            item=dict(dataset=ds,contrast=name,role='descriptive',metrics={})
            for m in ('mrr','ce','hits10','hits20','auc','ap'):
                v=[sum(w*cells[k][i][m] for k,w in terms.items()) for i in range(10)];p=paired(v,20261018)
                item['metrics'][m]={k:p[k] for k in ('mean','wins','ci','per_seed')}
            secondary.append(item)
    last=0
    for j,i in enumerate(sorted(range(3),key=lambda i:primary[i]['p'])):last=max(last,min(1.,(3-j)*primary[i]['p']));primary[i]['holm_p']=last
    with (OUT/'ALL_PER_SEED_VALIDATION.csv').open('w',encoding='utf-8-sig',newline='') as stream:w=csv.DictWriter(stream,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
    f.write(OUT/'RESULTS.json',dict(state='COMPLETE',new_training_runs=30,reused_reference_runs=90,records=records,primary=primary,secondary=secondary,test_accessed=False,new_split=False))
    lines=['# Joint simplification validation results','','All10seeds, fixed20epochs, existing split. A=R/routed, B=count/routed, C=R/fixed, D=count/fixed. OnlyD newly trained.','',
           '|Dataset|A full|B count/routed|C R/fixed|D count/fixed|A−D|Wins|Holm3 p|','|---|---:|---:|---:|---:|---:|---:|---:|']
    for p in primary:
        vals=[np.mean([r['mrr'] for r in records if r['dataset']==p['dataset'] and r['cell']==cell]) for cell in ('A','B','C','D')]
        lines.append('|'+p['dataset']+'|'+'|'.join(f'{v:.6f}' for v in vals)+f"|{p['mean']:+.6f}|{p['wins']}/10|{p['holm_p']:.6f}|")
    lines+=['','No equivalence/non-inferiority margin was declared. Non-significance is not equivalence. A joint loss or interaction does not prove either detailed encoder or routing independently necessary. The legacy feature cache is reused, including dormant token arrays; no end-to-end preprocessing savings are claimed.']
    (OUT/'FINAL_REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf8')

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('command',choices=['smoke','train','summarize']);p.add_argument('--dataset');p.add_argument('--seed',type=int);a=p.parse_args()
    smoke() if a.command=='smoke' else train(a.dataset,a.seed) if a.command=='train' else summarize()
