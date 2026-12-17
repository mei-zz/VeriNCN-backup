"""Official-source external reference on the frozen publication candidates."""
import inspect
import time
import numpy as np
import common as c


def adapter():
    old=c.ROOT/'PAPER_FAST_TRACK_20261016/lpformer'
    import sys
    sys.path.insert(0,str(old))
    m=c.load('three_i_lpformer',old/'run.py')
    m.BASE=c.HERE;m.HERE=c.HERE/'lpformer'
    original_sha=m.sha
    m.sha=lambda path:original_sha(old/'compatibility.py' if c.Path(path)==m.HERE/'compatibility.py' else path)
    def negatives(ds,a,seed,epochs):
        values=np.load(c.HERE/'lpformer_negatives'/ds/('seed_'+str(seed)+'.npy'),mmap_mode='r')
        assert len(values)>=epochs
        return values[:epochs]
    m.negatives=negatives
    return m


def prepare(ds):
    c.verify_lock();started=time.perf_counter();v=c.runtime();a=c.inputs('FINAL',ds)
    original_epochs=v.p.EPOCHS;v.p.EPOCHS=100
    try:plans=v.p.schedules(a,list(c.SEEDS))
    finally:v.p.EPOCHS=original_epochs
    audits={}
    for seed,values in plans.items():
        old=np.load(c.OLD/'data/FINAL'/ds/('negatives_seed'+str(seed)+'.npy'),allow_pickle=False)
        assert np.array_equal(values[:5],old),'EXTERNAL_NEGATIVE_PREFIX_MISMATCH'
        out=c.HERE/'lpformer_negatives'/ds/('seed_'+str(seed)+'.npy');out.parent.mkdir(parents=True,exist_ok=True)
        np.save(out,values);audits[str(seed)]=dict(first5_exact=True,full100_hash=c.ah(values))
    m=adapter();ready=m.prepare(ds)
    result=dict(state='COMPLETE',dataset=ds,seconds=time.perf_counter()-started,
                schedules=audits,ppr=ready,adaptation='official model/HeaRT config, shared fixed nonedges and batch propagation masking; global PPR unchanged')
    c.write(c.OUT/'02_BASELINES'/(ds+'_LPFORMER_PREPARE.json'),result);return result


def train(ds,seed):
    import resource
    c.verify_lock();m=adapter();source=inspect.getsource(m.train)
    before="    result=dict(state='SMOKE_PASS' if smoke else 'COMPLETE'"
    assert source.count(before)==1
    source=source.replace(before,"    torch.save(dict(epoch=epochs,model=m.state_dict(),predictor=score.state_dict()),dest/'final.pt')\n"+before)
    exec(compile(source,str(c.Path(__file__)),'exec'),m.__dict__)
    result=m.train(ds,seed,epochs=100)
    dest=m.HERE/'runtime/training'/ds/('seed_'+str(seed))
    with np.load(dest/'validation_epoch100.npz',allow_pickle=False) as z:
        result['validation']=c.metric_extras(result['curve']['100'],z['positive'],z['negative'],True)
    result.update(host='LPFORMER',arm='LPFORMER',checkpoint_sha256=c.sha(dest/'final.pt'),
                  peak_cpu_rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,
                  source_scope='official model, custom shared publication candidates; not original public benchmark reproduction',
                  protocol_differences=['fixed100epochs versus5epoch hosts; not equal compute',
                  'batch propagation target deletion; official global training PPR unchanged',
                  'pre-generated PyG train-only negatives with exact canonical5epoch prefix',
                  'final100checkpoint only; no validation-selected best checkpoint'],test_scored=False)
    c.write(dest/'result.json',result);return result


def make(ds,seed):
    import torch
    from compatibility import LinkTransformer
    from models.other_models import mlp_score
    m=adapter();a,data=m.load_data(ds,'cuda');conf=m.config(ds)
    model=LinkTransformer(conf,data,device='cuda').cuda()
    pred=mlp_score(model.out_dim,model.out_dim,1,2,conf['pred_dropout']).cuda()
    path=m.HERE/'runtime/training'/ds/('seed_'+str(seed))
    assert c.sha(path/'final.pt')==c.read(path/'result.json')['checkpoint_sha256']
    state=torch.load(path/'final.pt',map_location='cuda',weights_only=True)
    model.load_state_dict(state['model']);pred.load_state_dict(state['predictor']);model.eval();pred.eval()
    return torch,m,model,pred,a


def score_arrays(torch,model,pred,a):
    def score(edges):
        values=[]
        with torch.no_grad():
            for j in range(0,len(edges),256):
                values.append(pred(model(torch.tensor(edges[j:j+256],device='cuda').t())).view(-1).cpu().numpy())
        return np.concatenate(values)
    ps=score(a['valid_pos']);ns=score(a['valid_neg'].reshape(-1,2)).reshape(a['valid_neg'].shape[:2])
    return ps,ns


def test_score(ds,seed):
    c.verify_lock();assert (c.OUT/'TEST_OPEN_STARTED.json').exists()
    dest=c.HERE/'test'/ds/('seed_'+str(seed))/'LPFORMER'
    if (dest/'result.json').exists():return c.read(dest/'result.json')
    c.runtime();a=c.inputs('TEST',ds)
    # Establish official imports before constructing the reference.
    adapter();torch,m,model,pred,_=make(ds,seed)
    before=time.perf_counter();ps,ns=score_arrays(torch,model,pred,a);torch.cuda.synchronize()
    seconds=time.perf_counter()-before
    metrics=c.metric_extras(m.metrics(ps,ns),ps,ns,True)
    dest.mkdir(parents=True,exist_ok=True);np.savez_compressed(dest/'scores.npz',positive=ps,negative=ns)
    result=dict(state='COMPLETE',dataset=ds,seed=seed,arm='LPFORMER',host='LPFORMER',epochs=100,test=metrics,
                inference_seconds=seconds,test_positive_hash=c.ah(a['valid_pos']),test_negative_hash=c.ah(a['valid_neg']),
                checkpoint_sha256=c.read(m.HERE/'runtime/training'/ds/('seed_'+str(seed))/'result.json')['checkpoint_sha256'],
                test_used_for_model_selection=False)
    c.write(dest/'result.json',result);return result


def timing(ds):
    adapter();torch,m,model,pred,a=make(ds,0);times=[]
    for i in range(6):
        torch.cuda.synchronize();before=time.perf_counter();score_arrays(torch,model,pred,a);torch.cuda.synchronize()
        if i:times.append(time.perf_counter()-before)
    result=dict(dataset=ds,arm='LPFORMER',seed=0,split='validation',warmups=1,trials=times,
                median_seconds=float(np.median(times)),isolated_gpu_job=True,test_repeated=False)
    c.write(c.OUT/'09_EFFICIENCY'/(ds+'_LPFORMER.json'),result);return result
