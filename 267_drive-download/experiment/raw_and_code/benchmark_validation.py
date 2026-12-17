"""Isolated cached validation latency for the four declared cells; never accesses test."""
import time,json,traceback
import numpy as np
import runner as r

def main():
    wait=time.time()
    while True:
        state=r.f.read(r.HERE/'STATUS.json')
        assert state['state']!='FAILED','TRAINING_FAILED'
        if state['state']=='COMPLETE':break
        r.f.write(r.HERE/'TIMING_STATUS.json',dict(state='WAITING_FOR_TRAINING',test_accessed=False))
        assert time.time()-wait<7200;time.sleep(10)
    r.verify();rows=[]
    for ds in ('cora','pubmed','citeseer'):
        for cell,arm in (('A','D_CONTEXT'),('B','COUNT_CONTEXT'),('C','FIXED_CONTEXT'),('D','COUNT_FIXED_CONTEXT')):
            made=r.make(ds,0) if cell=='D' else r.b.make(ds,0,arm)
            v,model,pred,opt,data,tr,scope,a,stores,audit=made;torch=v.torch
            path=r.location(ds,0) if cell=='D' else r.ROOT/'BUDGET20_20261017/training'/ds/'seed_0'/arm
            result=r.f.read(path/'result.json');assert r.f.sha(path/'final.pt')==result['checkpoint_sha256']
            state=torch.load(path/'final.pt',map_location='cuda',weights_only=True)
            model.load_state_dict(state['model']);pred.load_state_dict(state['predictor'])
            trials=[]
            for trial in range(6):
                met,ps,ns,seconds=r.b._evaluate(v,model,pred,data,a,stores,arm)
                assert max(abs(met[m]-result['validation'][m]) for m in ('mrr','ce','hits10','hits20','auc','ap'))<1e-7,'CHECKPOINT_VALIDATION_MISMATCH'
                if trial:trials.append(seconds)
            rows.append(dict(dataset=ds,cell=cell,arm=arm,epochs=20,seed=0,warmups=1,trials=trials,
                             median_seconds=float(np.median(trials)),parameters=sum(p.numel() for m in (model,pred) for p in m.parameters()),
                             scope='isolated cached validation; excludes feature preprocessing and initialization',test_accessed=False))
            del made,v,model,pred,opt,data,tr,scope,a,stores;torch.cuda.empty_cache()
            r.f.write(r.HERE/'TIMING_STATUS.json',dict(state='RUNNING',completed=len(rows),planned=12,test_accessed=False))
    r.f.write(r.OUT/'ISOLATED_VALIDATION_TIMING.json',dict(state='COMPLETE',records=rows,test_accessed=False))
    r.f.write(r.HERE/'TIMING_STATUS.json',dict(state='COMPLETE',completed=12,planned=12,test_accessed=False))

if __name__=='__main__':
    try:main()
    except BaseException:r.f.write(r.HERE/'TIMING_STATUS.json',dict(state='FAILED',traceback=traceback.format_exc(),test_accessed=False));raise
