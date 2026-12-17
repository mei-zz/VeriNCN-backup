"""Independent detached queue: smoke first; never modify failed or old results."""
import json,os,shutil,subprocess,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent

def write(name,data):
    p=HERE/name;t=p.with_name(p.name+'.tmp');t.write_text(json.dumps(data,indent=2));os.replace(t,p)

def main():
    plan=json.loads((HERE/'LOCAL_QUEUE.json').read_text());jobs=plan['jobs'];log=HERE/'logs';log.mkdir(exist_ok=True)
    pending=list(jobs);done=[];blocked=[];failed=[];running=[];smokes={}
    def status(state):
        write('STATUS65.json',dict(state=state,pid=os.getpid(),pending=pending,done=done,failed=failed,blocked=blocked,
                                  running=[dict(x['job'],pid=x['process'].pid) for x in running],smokes=smokes,
                                  updated_unix=time.time(),test_opened=False))
    # Each assigned dataset/input arm passes a real full-batch numerical run
    # before ANY formal fit of that arm. New smoke has its own process/RNG.
    for ds,arm in dict.fromkeys((j['dataset'],j['arm']) for j in jobs):
        seed=next(j['seed'] for j in jobs if j['dataset']==ds and j['arm']==arm)
        status('PREFLIGHT')
        with (log/(ds+'_'+arm+'_smoke.log')).open('a') as f:
            rc=subprocess.call([sys.executable,str(HERE/'runner65.py'),'--dataset',ds,'--arm',arm,'--seed',str(seed),'--smoke'],stdout=f,stderr=subprocess.STDOUT)
        path=HERE/'smokes'/ds/arm/('seed%d'%seed)/'result.json'
        if rc or not path.exists():
            for job in list(pending):
                if job['dataset']==ds and job['arm']==arm:
                    pending.remove(job);blocked.append(dict(job,reason='Smoke did not pass; see preserved ERROR/log'))
        else:smokes[ds+'/'+arm]=json.loads(path.read_text())['peak_gpu_mib']
    status('RUNNING')
    while pending or running:
        for entry in list(running):
            rc=entry['process'].poll()
            if rc is None:continue
            running.remove(entry);job=entry['job'];path=HERE/'results'/job['dataset']/job['arm']/('seed%d'%job['seed'])/'result.json'
            (done if rc==0 and path.exists() else failed).append(dict(job,exit=rc))
        while pending and len(running)<plan['max_workers']:
            if shutil.disk_usage(HERE).free<1.5*2**30:
                blocked.extend(dict(j,reason='Disk reserve below1.5GiB') for j in pending);pending=[];break
            free=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits']).decode().strip())
            job=pending[0];estimate=max(2000,smokes.get(job['dataset']+'/'+job['arm'],2000)*1.6)
            if free<estimate+1500:break
            pending.pop(0)
            path=HERE/'results'/job['dataset']/job['arm']/('seed%d'%job['seed'])/'result.json'
            if path.exists():done.append(dict(job,reused_current_run=True));continue
            with (log/(job['dataset']+'_'+job['arm']+'_seed%d.log'%job['seed'])).open('a') as f:
                p=subprocess.Popen([sys.executable,str(HERE/'runner65.py'),'--dataset',job['dataset'],'--arm',job['arm'],'--seed',str(job['seed'])],stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
            running.append(dict(job=job,process=p));time.sleep(3)
        status('RUNNING');time.sleep(5)
    status('COMPLETE_WITH_FAILURES' if failed or blocked else 'COMPLETE')

if __name__=='__main__':
    try:main()
    except BaseException:write('CONTROLLER_ERROR.json',dict(traceback=traceback.format_exc(),test_opened=False));raise
