import sys,subprocess,time,shutil,os,traceback
import runner as r

def main():
    r.verify();logs=r.HERE/'logs';logs.mkdir(exist_ok=True);active=[];started=time.time()
    jobs=[dict(dataset=ds,seed=s,state='QUEUED') for s in range(10) for ds in ('cora','pubmed','citeseer')]
    try:
        with (logs/'sanity.log').open('w') as stream:subprocess.check_call([sys.executable,'-u',str(r.HERE/'runner.py'),'smoke'],cwd=str(r.ROOT),stdout=stream,stderr=subprocess.STDOUT)
        while active or any(j['state']=='QUEUED' for j in jobs):
            for entry in list(active):
                p,stream,j=entry
                if p.poll() is not None:
                    stream.close();active.remove(entry);j.update(state='COMPLETE' if p.returncode==0 else 'FAILED',returncode=p.returncode)
                    assert p.returncode==0,'FIT_FAILED '+str(j)
            assert shutil.disk_usage(r.ROOT).free>2*2**30,'DISK_RESERVE'
            free=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).strip().splitlines()[0])
            while len(active)<4 and free>2200:
                j=next((j for j in jobs if j['state']=='QUEUED'),None)
                if j is None:break
                log=logs/('{dataset}_s{seed}.log'.format(**j));stream=log.open('w')
                p=subprocess.Popen([sys.executable,'-u',str(r.HERE/'runner.py'),'train','--dataset',j['dataset'],'--seed',str(j['seed'])],cwd=str(r.ROOT),stdout=stream,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,start_new_session=True)
                j.update(state='RUNNING',pid=p.pid,log=str(log));active.append((p,stream,j));free-=1800
            r.f.write(r.HERE/'STATUS.json',dict(state='RUNNING',planned=30,completed=sum(j['state']=='COMPLETE' for j in jobs),jobs=jobs,seconds=time.time()-started,test_accessed=False))
            assert time.time()-started<7200,'TWO_HOUR_CAP';time.sleep(3)
        r.summarize();r.f.write(r.HERE/'STATUS.json',dict(state='COMPLETE',planned=30,completed=30,jobs=jobs,seconds=time.time()-started,test_accessed=False))
    except BaseException:
        for p,stream,j in active:
            if p.poll() is None:
                p.terminate()
                try:p.wait(timeout=10)
                except subprocess.TimeoutExpired:p.kill();p.wait()
            stream.close()
        r.f.write(r.HERE/'STATUS.json',dict(state='FAILED',jobs=jobs,traceback=traceback.format_exc(),test_accessed=False));raise

if __name__=='__main__':main()
