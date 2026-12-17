import subprocess,sys,time,os,json,traceback,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent
def state(d):
    p=HERE/'STATUS.json';t=p.with_suffix('.tmp');t.write_text(json.dumps(d,indent=2));os.replace(t,p)
def run(args,name):
    with (HERE/'logs'/(name+'.log')).open('a') as f:
        p=subprocess.Popen([sys.executable,'-u']+[str(a) for a in args],cwd=str(HERE.parent),stdout=f,stderr=subprocess.STDOUT);state(dict(state=name,pid=p.pid,test_opened=False));assert p.wait()==0,name+' failed; see log'
def main():
    for p in ['logs','cache','reports','results']:(HERE/p).mkdir(exist_ok=True)
    assert shutil.disk_usage(HERE).free>2*2**30+400*2**20,'DISK_RESERVE'
    run([HERE/'sanity.py'],'sanity');run([HERE/'runner.py','prepare'],'prepare')
    jobs=[(s,a) for s in range(3) for a in ['SOC','CAPACITY','FOUR_MOMENT_MLP','VARIANCE_MAG','SHUFFLED_AXES']];active=[]
    while jobs or active:
        for item in tuple(active):
            p,f,s,a=item
            if p.poll() is not None:f.close();active.remove(item);assert p.returncode==0,'WORKER_FAILED '+a+str(s)
        if jobs and len(active)<3:
            free=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).strip().splitlines()[0])
            if free>4500:
                assert shutil.disk_usage(HERE).free>2*2**30
                s,a=jobs.pop(0);f=(HERE/'logs'/(a+'_seed%d.log'%s)).open('a');p=subprocess.Popen([sys.executable,'-u',str(HERE/'runner.py'),'train','--arm',a,'--seed',str(s)],cwd=str(HERE.parent),stdout=f,stderr=subprocess.STDOUT);active.append((p,f,s,a))
        state(dict(state='RUNNING',completed=len(list((HERE/'results').glob('*/*/result.json'))),total=15,pending=len(jobs),active=[dict(pid=p.pid,arm=a,seed=s) for p,_,s,a in active],test_opened=False));time.sleep(4)
    state(dict(state='COMPLETE',completed=15,total=15,test_opened=False,next_step='REVIEW_SOC_AND_ALL_MATCHED_CONTROLS_NO_AUTO_EXTENSION'))
if __name__=='__main__':
    try:main()
    except Exception:state(dict(state='FAILED',error=traceback.format_exc(),test_opened=False));raise
