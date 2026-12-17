import os,sys,time,subprocess,shutil,traceback,itertools,csv
import runner as r
import numpy as np

def summarize():
    records=[];contrasts=[];signs=np.array(list(itertools.product((-1,1),repeat=10)))
    for ds in ('cora','pubmed','citeseer'):
        for seed in range(10):
            row=r.read(r.HERE/'training'/ds/('seed_'+str(seed))/'result.json')
            for ep in (5,20,100):records.append(dict(dataset=ds,seed=seed,epoch=ep,**row['curve'][str(ep)]['validation']))
        for ep in (20,100):
            delta=[]
            for seed in range(10):
                full=r.read(r.ROOT/'BUDGET20_20261017/training'/ds/('seed_'+str(seed))/'D_CONTEXT/result.json')['validation']['mrr']
                buddy=next(v['mrr'] for v in records if v['dataset']==ds and v['seed']==seed and v['epoch']==ep)
                delta.append(full-buddy)
            x=np.array(delta);rng=np.random.RandomState(20261018);ci=np.quantile(x[rng.randint(10,size=(10000,10))].mean(1),[.025,.975])
            contrasts.append(dict(dataset=ds,complete_epoch=20,buddy_epoch=ep,delta_mean=float(x.mean()),wins=int(sum(x>0)),per_seed=delta,ci=ci.tolist(),p=float(np.mean(np.abs(signs.dot(x)/10)>=abs(x.mean())-1e-15))))
    order=sorted(range(6),key=lambda i:contrasts[i]['p']);last=0
    for j,i in enumerate(order):last=max(last,min(1.,(6-j)*contrasts[i]['p']));contrasts[i]['holm_p']=last
    with (r.OUT/'ALL_PER_SEED_VALIDATION.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
    r.write(r.OUT/'RESULTS.json',dict(state='TRAINING_COMPLETE_TEST_CLOSED',records=records,paired_contrasts=contrasts,new_test_accessed=False,training_runs=30))

def main():
    r.verify();logs=r.HERE/'logs';logs.mkdir(exist_ok=True);started=time.time();active=[];prep=None
    jobs=[dict(dataset=ds,seed=seed,state='QUEUED') for seed in range(10) for ds in ('cora','pubmed','citeseer')]
    prepared=[];todo=['cora','citeseer','pubmed']
    try:
        with (logs/'sanity.log').open('w') as f:subprocess.check_call([sys.executable,'-u',str(r.HERE/'runner.py'),'sanity'],cwd=str(r.ROOT),stdout=f,stderr=subprocess.STDOUT)
        while todo or prep or active or any(j['state']=='QUEUED' for j in jobs):
            if prep and prep[0].poll() is not None:
                p,f,ds=prep;f.close();assert p.returncode==0,'PREPROCESS_FAILED '+ds;prepared.append(ds);prep=None
            for entry in list(active):
                p,f,j=entry
                if p.poll() is not None:
                    f.close();active.remove(entry);j.update(state='COMPLETE' if p.returncode==0 else 'FAILED',returncode=p.returncode)
                    assert p.returncode==0,'TRAIN_FAILED '+str(j)
            free=shutil.disk_usage(r.ROOT).free;assert free>2*2**30,'DISK_RESERVE_REACHED'
            gpu=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).strip().splitlines()[0])
            if prep is None and todo and gpu>2500:
                ds=todo.pop(0);f=(logs/('prepare_'+ds+'.log')).open('w');p=subprocess.Popen([sys.executable,'-u',str(r.HERE/'runner.py'),'prepare','--dataset',ds],cwd=str(r.ROOT),stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,start_new_session=True);prep=(p,f,ds);gpu-=1500
            cap=3 if prep else 4
            while len(active)<cap and gpu>2500:
                j=next((j for j in jobs if j['state']=='QUEUED' and j['dataset'] in prepared),None)
                if j is None:break
                log=logs/('{dataset}_s{seed}.log'.format(**j));f=log.open('w')
                p=subprocess.Popen([sys.executable,'-u',str(r.HERE/'runner.py'),'train','--dataset',j['dataset'],'--seed',str(j['seed'])],cwd=str(r.ROOT),stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,start_new_session=True)
                j.update(state='RUNNING',pid=p.pid,log=str(log));active.append((p,f,j));gpu-=2000
            r.write(r.HERE/'STATUS.json',dict(state='RUNNING',planned=30,completed=sum(j['state']=='COMPLETE' for j in jobs),jobs=jobs,prepared=prepared,preparing=prep[2] if prep else None,seconds=time.time()-started,free_bytes=free,test_accessed=False))
            assert time.time()-started<3*3600,'THREE_HOUR_BUDGET'
            time.sleep(3)
        summarize();r.write(r.HERE/'STATUS.json',dict(state='TRAINING_COMPLETE_TEST_CLOSED',planned=30,completed=30,jobs=jobs,seconds=time.time()-started,test_accessed=False))
    except BaseException:
        if prep:active.append((prep[0],prep[1],dict(dataset=prep[2])))
        for p,f,j in active:
            if p.poll() is None:
                p.terminate()
                try:p.wait(timeout=10)
                except subprocess.TimeoutExpired:p.kill();p.wait()
            f.close()
        r.write(r.HERE/'STATUS.json',dict(state='FAILED',jobs=jobs,traceback=traceback.format_exc(),test_accessed=False));raise

if __name__=='__main__':main()
