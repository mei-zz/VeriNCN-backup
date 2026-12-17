import os,shutil,subprocess,sys,time,traceback
import runner as r

def main():
    r.verify();jobs=[dict(dataset=ds,seed=s,arm=a,state='QUEUED') for s in range(10) for ds in r.DATASETS for a in r.ARMS]
    active=[];started=time.time();logs=r.HERE/'logs';logs.mkdir(parents=True,exist_ok=True)
    try:
        while any(j['state'] in ('QUEUED','RUNNING') for j in jobs):
            for item in list(active):
                proc,stream,j=item;code=proc.poll()
                if code is not None:
                    stream.close();active.remove(item);j.update(state='COMPLETE' if code==0 else 'FAILED',returncode=code,finished=time.time())
                    if code:raise RuntimeError('FAILED '+str({k:j[k] for k in ('dataset','seed','arm','log')}))
            assert shutil.disk_usage(r.ROOT).free>2*2**30,'DISK_RESERVE_REACHED'
            free=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).strip().splitlines()[0])
            while len(active)<6 and free>2200:
                j=next((j for j in jobs if j['state']=='QUEUED'),None)
                if j is None:break
                log=logs/('{dataset}_s{seed}_{arm}.log'.format(**j));stream=log.open('ab')
                cmd=[sys.executable,'-u',str(r.HERE/'runner.py'),'train','--dataset',j['dataset'],'--seed',str(j['seed']),'--arm',j['arm']]
                proc=subprocess.Popen(cmd,cwd=str(r.ROOT),stdin=subprocess.DEVNULL,stdout=stream,stderr=subprocess.STDOUT,start_new_session=True)
                j.update(state='RUNNING',pid=proc.pid,started=time.time(),log=str(log));active.append((proc,stream,j));free-=1400
            r.f.write(r.HERE/'STATUS.json',dict(state='RUNNING',pid=os.getpid(),planned=120,
                        completed=sum(j['state']=='COMPLETE' for j in jobs),jobs=jobs,seconds=time.time()-started,test_accessed=False))
            if time.time()-started>7200:raise RuntimeError('TWO_HOUR_BUDGET_NO_AUTO_EXTENSION')
            time.sleep(2)
        r.summarize();r.f.write(r.HERE/'STATUS.json',dict(state='COMPLETE',planned=120,completed=120,seconds=time.time()-started,jobs=jobs,test_accessed=False))
    except BaseException:
        for proc,stream,j in active:
            if proc.poll() is None:
                proc.terminate()
                try:proc.wait(timeout=10)
                except subprocess.TimeoutExpired:proc.kill();proc.wait()
            stream.close()
        r.f.write(r.HERE/'STATUS.json',dict(state='FAILED',jobs=jobs,traceback=traceback.format_exc(),test_accessed=False));raise

if __name__=='__main__':main()
