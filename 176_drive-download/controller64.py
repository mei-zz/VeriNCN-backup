"""Detached bounded queue. Runs smoke gates before fits; keeps every failure."""
import os,sys,json,time,subprocess,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def write(p,v):
    t=p.with_name(p.name+'.tmp');t.write_text(json.dumps(v,indent=2),encoding='utf8');os.replace(t,p)
def available():
    return int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits']).decode().strip())
def main():
    plan=json.loads((HERE/'LOCAL_QUEUE.json').read_text());pending=list(plan['jobs']);running=[];done=[];failed=[];blocked=[];smoked={};prep=None
    logdir=HERE/'logs';logdir.mkdir(exist_ok=True)
    if plan.get('prepare_hgb'):
        f=(logdir/'hgb_exact_cache.log').open('a');prep=subprocess.Popen([sys.executable,str(HERE/'prepare_hgb64.py')],stdout=f,stderr=subprocess.STDOUT,start_new_session=True);f.close()
    while pending or running or (prep and prep.poll() is None):
        for item in list(running):
            rc=item['process'].poll()
            if rc is None:continue
            running.remove(item);job=item['job'];path=HERE/'results'/job['dataset']/job['arm']/('seed%d'%job['seed'])/'result.json'
            (done if rc==0 and path.exists() else failed).append(dict(job,exit=rc))
        for job in list(pending):
            if len(running)>=plan.get('max_workers',2):break
            ds,arm,seed=job['dataset'],job['arm'],job['seed'];key=ds+'/'+arm
            ready=HERE/'datasets/hgb_pubmed/host/cache/PROPOSED_READY.json'
            if ds=='hgb_pubmed' and arm not in ['NCNC','HGNN_STAR'] and not ready.exists():
                if prep and prep.poll() is not None and prep.returncode!=0:pending.remove(job);blocked.append(dict(job,reason='exact original cache preparation failed; see preserved log'))
                continue
            if (HERE/'results'/ds/arm/('seed%d'%seed)/'result.json').exists():pending.remove(job);done.append(dict(job,reused_current_run=True));continue
            if key not in smoked:
                if running:continue
                f=(logdir/(ds+'_'+arm+'_smoke.log')).open('a');rc=subprocess.call([sys.executable,str(HERE/'runner64.py'),'--dataset',ds,'--arm',arm,'--seed',str(seed),'--smoke'],stdout=f,stderr=subprocess.STDOUT);f.close()
                path=HERE/'smokes'/ds/arm/('seed%d'%seed)/'result.json'
                if rc or not path.exists():
                    for q in list(pending):
                        if q['dataset']==ds and q['arm']==arm:pending.remove(q);blocked.append(dict(q,reason='smoke failed; numerical/runtime/memory gate not passed'))
                    continue
                j=json.loads(path.read_text());smoked[key]=max(1800,float(j['peak_gpu_mib'])*1.35)
                write(HERE/'SMOKE_ADMISSION.json',smoked)
            # Full batches exceed 64-row smoke. Use conservative budgets and one
            # collab original head at a time; no automatic model/batch changes.
            estimate=job.get('admission_mib',5500 if ds in ['collab','hgb_pubmed'] else 3500)
            if available()<estimate+1200:continue
            if ds=='collab' and arm in ['FULL','COUNT','COS_CONTEXT'] and running:continue
            pending.remove(job);f=(logdir/(ds+'_'+arm+'_seed%d.log'%seed)).open('a');p=subprocess.Popen([sys.executable,str(HERE/'runner64.py'),'--dataset',ds,'--arm',arm,'--seed',str(seed)],stdout=f,stderr=subprocess.STDOUT,start_new_session=True);f.close();running.append(dict(job=job,process=p))
        state=dict(state='RUNNING',pid=os.getpid(),pending=pending,running=[dict(x['job'],pid=x['process'].pid) for x in running],done=done,failed=failed,blocked=blocked,cache_pid=prep.pid if prep else None,cache_exit=prep.poll() if prep else None,test_opened=False,updated_unix=time.time())
        write(HERE/'STATUS64.json',state);time.sleep(8)
    state.update(state='COMPLETE_WITH_FAILURES' if failed or blocked else 'COMPLETE',pending=[],running=[],done=done,failed=failed,blocked=blocked,cache_exit=prep.poll() if prep else None,updated_unix=time.time());write(HERE/'STATUS64.json',state)
if __name__=='__main__':
    try:main()
    except BaseException:write(HERE/'CONTROLLER_ERROR.json',dict(state='FAILED',traceback=traceback.format_exc()));raise
