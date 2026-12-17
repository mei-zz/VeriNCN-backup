"""Detached bounded execution; no new test and no automatic innovation search."""
import os,json,time,subprocess,sys,shutil,csv,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def write(name,obj):
    p=HERE/name;p.parent.mkdir(exist_ok=True,parents=True);tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(obj,indent=2));os.replace(tmp,p)
def child(args,name,threads=4):
    env=os.environ.copy();env.update(OMP_NUM_THREADS=str(threads),MKL_NUM_THREADS=str(threads),OPENBLAS_NUM_THREADS=str(threads),NUMBA_NUM_THREADS='24' if name=='features' else '8',PYTHONUNBUFFERED='1',PYTHONDONTWRITEBYTECODE='1')
    log=open(HERE/'logs'/(name+'.log'),'ab',buffering=0);p=subprocess.Popen([sys.executable,'-u']+[str(x) for x in args],cwd=str(HERE.parent),env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT);return p,log
def run(args,name,threads=4):
    p,log=child(args,name,threads);write('STATUS.json',dict(state=name,active=[dict(pid=p.pid,job=name)],test_opened=False));ret=p.wait();log.close();assert ret==0,name+' failed; see logs/'+name+'.log'
def done(arm,seed):return (HERE/'results'/arm/('seed%d'%seed)/'result.json').is_file()
class Adopted:
    def __init__(self,pid,arm,seed):self.pid=pid;self.arm=arm;self.seed=seed;self.returncode=None
    def poll(self):
        if not Path('/proc/%d'%self.pid).exists():self.returncode=0 if done(self.arm,self.seed) else 1
        return self.returncode
def existing():
    jobs=[]
    for path in Path('/proc').glob('[0-9]*/cmdline'):
        try:
            args=path.read_bytes().decode().split('\0')
            if str(HERE/'runner.py') in args and 'train' in args:
                arm=args[args.index('--arm')+1];seed=int(args[args.index('--seed')+1]);pid=int(path.parent.name)
                jobs.append((Adopted(pid,arm,seed),open(HERE/'logs'/(arm+'_seed%d.log'%seed),'ab',buffering=0),arm,seed))
        except (OSError,ValueError):pass
    return jobs
def main():
    for z in ['logs','reports','results','cache']:(HERE/z).mkdir(exist_ok=True)
    assert shutil.disk_usage(HERE).free>2*2**30+600*2**20,'DISK_RESERVE_BEFORE_INPUTS'
    run([HERE/'sanity.py'],'sanity',4)
    run([HERE/'runner.py','inputs'],'inputs',8)
    if not (HERE/'reports/NCNC_SMOKE.json').is_file():run([HERE/'runner.py','smoke','--arm','NCNC'],'ncnc_smoke')
    # CPU exact features and a real GPU training job proceed concurrently.
    feat,featlog=child([HERE/'runner.py','features'],'features',4)
    active=existing();running={(j[2],j[3]) for j in active};queue=[('NCNC',s) for s in range(3) if not done('NCNC',s) and ('NCNC',s) not in running];proposed_admitted=False;buddy_ready=False;buddy_proc=None;buddy_log=None
    while True:
        if feat is not None and feat.poll() is not None:
            rc=feat.returncode;featlog.close();feat=None;assert rc==0,'PROPOSED_EXACT_FEATURES_FAILED'
        if not proposed_admitted and (HERE/'cache/PROPOSED_READY.json').is_file():
            queue=[('Proposed',s) for s in range(3)]+queue;proposed_admitted=True
        # Release GPU between full jobs to build sketches; preprocessing isn't called training.
        if not buddy_ready and buddy_proc is None and any(done('NCNC',s) for s in range(3)) and not active:
            buddy_proc,buddy_log=child([HERE/'runner.py','buddy_features'],'buddy_features',8)
        if buddy_proc is not None and buddy_proc.poll() is not None:
            rc=buddy_proc.returncode;buddy_log.close();buddy_proc=None;assert rc==0,'BUDDY_FEATURE_PREP_FAILED';buddy_ready=True;queue+=[('BUDDY',s) for s in range(3)]
        for job in tuple(active):
            p,log,arm,seed=job
            if p.poll() is not None:
                log.close();active.remove(job);assert p.returncode==0 and done(arm,seed),arm+' seed%d failed'%seed
        if queue and buddy_proc is None:
            used=[z[2] for z in active];free=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).strip().splitlines()[0]);arm,seed=queue[0]
            enough=free>(4500 if arm=='BUDDY' else 6500)
            if len(active)<2 and enough:
                assert shutil.disk_usage(HERE).free>2*2**30+64*2**20,'DISK_RESERVE'
                queue.pop(0)
                if not done(arm,seed):
                    p,log=child([HERE/'runner.py','train','--arm',arm,'--seed',seed],arm+'_seed%d'%seed);active.append((p,log,arm,seed))
        state=dict(state='RUNNING',completed=sum(done(a,s) for a in ['NCNC','Proposed','BUDDY'] for s in range(3)),total=9,active=[dict(pid=p.pid,arm=a,seed=s) for p,_,a,s in active],pending=[dict(arm=a,seed=s) for a,s in queue],exact_features_pid=feat.pid if feat else None,buddy_preparation_pid=buddy_proc.pid if buddy_proc else None,test_opened=False,linkmoe_stage='SOURCE_PINNED_NEXT_STAGE_AFTER_THIS_SCREEN',adaptive_l3_implemented=False)
        write('STATUS.json',state)
        if not active and not queue and feat is None and buddy_ready:break
        time.sleep(5)
    rows=[]
    for path in (HERE/'results').glob('*/*/result.json'):
        r=json.loads(path.read_text())
        for ep,mm in r['validation'].items():rows.append(dict(arm=r['arm'],seed=r['seed'],epoch=int(ep),**mm))
    dest=HERE/'reports/ALL_PER_SEED_VALIDATION.csv'
    with dest.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    write('STATUS.json',dict(state='COMPLETE',completed=9,total=9,test_opened=False,next_step='REVIEW_COLLAB_FAILURES_AND_PREPARE_OFFICIAL_LINKMOE',adaptive_l3_implemented=False))
if __name__=='__main__':
    try:main()
    except Exception:
        write('STATUS.json',dict(state='FAILED',error=traceback.format_exc(),test_opened=False));raise
