import itertools
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
import traceback
import common as c


def job(command,ds,seed=0,arm='B0',host='NCNC',deps=()):
    tag='_'.join(map(str,(command,host,ds,seed,arm)))
    return dict(id=tag,command=command,dataset=ds,seed=seed,arm=arm,host=host,
                deps=list(deps),kind='cpu' if command in ('prepare','prepare_test','lp_prepare') else 'gpu',
                reserve=3000 if command.startswith('lp_') and command!='lp_prepare' else 1400,
                state='QUEUED')


def stage(jobs,name,maxgpu=6,timeout=10800):
    logs=c.HERE/'logs'/name;logs.mkdir(parents=True,exist_ok=True)
    active={};started=time.time()
    try:
        while any(j['state'] in ('QUEUED','RUNNING') for j in jobs):
            for pid,(proc,stream,j) in list(active.items()):
                code=proc.poll()
                if code is not None:
                    stream.close();del active[pid]
                    j.update(state='COMPLETE' if code==0 else 'FAILED',returncode=code,finished=time.time())
                    if code:raise RuntimeError('JOB_FAILED '+j['id']+' '+j['log'])
            done={j['id'] for j in jobs if j['state']=='COMPLETE'}
            gpu=[j for _,_,j in active.values() if j['kind']=='gpu']
            cpu=[j for _,_,j in active.values() if j['kind']=='cpu']
            free=int(subprocess.check_output(['nvidia-smi','--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).strip().splitlines()[0])
            if shutil.disk_usage(c.ROOT).free<c.PROTOCOL['free_disk_reserve_bytes']:raise RuntimeError('DISK_RESERVE_REACHED_RESULTS_PRESERVED')
            for j in jobs:
                if j['state']!='QUEUED' or not set(j['deps']).issubset(done):continue
                if j['kind']=='cpu':
                    if len(cpu)>=3:continue
                elif len(gpu)>=maxgpu or sum(x['reserve'] for x in gpu)+j['reserve']>12000 or free<j['reserve']+800:continue
                log=logs/(j['id']+'.log');stream=log.open('ab')
                args=[sys.executable,'-u',str(c.HERE/'run.py'),j['command'],'--dataset',j['dataset'],
                      '--seed',str(j['seed']),'--arm',j['arm'],'--host',j['host']]
                proc=subprocess.Popen(args,cwd=str(c.ROOT),stdin=subprocess.DEVNULL,stdout=stream,stderr=subprocess.STDOUT,start_new_session=True)
                j.update(state='RUNNING',pid=proc.pid,started=time.time(),log=str(log));active[proc.pid]=(proc,stream,j)
                if j['kind']=='cpu':cpu.append(j)
                else:gpu.append(j);free-=j['reserve']
            c.write(c.HERE/'STATUS.json',dict(state='RUNNING',stage=name,pid=os.getpid(),jobs=jobs,
                    planned=len(jobs),completed=sum(j['state']=='COMPLETE' for j in jobs),seconds=time.time()-started,
                    test_opened=(c.OUT/'TEST_OPEN_STARTED.json').exists()))
            if time.time()-started>timeout:raise RuntimeError('STAGE_TIME_BUDGET_REACHED_NO_AUTO_EXTENSION')
            time.sleep(2)
    except BaseException:
        for proc,stream,j in active.values():
            if proc.poll() is None:
                proc.terminate()
                try:proc.wait(timeout=10)
                except subprocess.TimeoutExpired:proc.kill();proc.wait()
            stream.close()
        c.write(c.HERE/'STATUS.json',dict(state='FAILED',stage=name,jobs=jobs,traceback=traceback.format_exc(),test_opened=(c.OUT/'TEST_OPEN_STARTED.json').exists()))
        raise
    c.write(c.OUT/'12_AUDIT'/(name+'_JOBS.json'),dict(state='COMPLETE',jobs=jobs,seconds=time.time()-started))


def training_gate():
    audits=[];count=0
    for host,arms in (('NCNC',c.PROTOCOL['ncnc_arms']),('NCN',c.PROTOCOL['ncn_arms'])):
        for ds,seed in itertools.product(c.DS,c.SEEDS):
            rows={}
            for arm in arms:
                p=c.train_path(ds,seed,arm,host);r=c.read(p/'result.json')
                assert r['state']=='COMPLETE' and r['epochs']==5 and not r['test_scored']
                assert c.sha(p/'final.pt')==r['checkpoint_sha256']
                rows[arm]=r;count+=1
            assert len(set(r['schedule_hash'] for r in rows.values()))==1
            assert len(set(json.dumps(r['input_hashes'],sort_keys=True) for r in rows.values()))==1
            paired={}
            controls=[a for a in ('D_CONTEXT','D_COS','D_MEAN','D_CROSS','D_SHUFFLE','D_SELF','D_NO_COS') if a in rows]
            if len(controls)>1:
                assert len(set(rows[a]['parameter_audit']['total_parameters'] for a in controls))==1
                assert len(set(rows[a]['parameter_audit']['initial_full_model_hash'] for a in controls))==1
                paired['semantic_control_parameters_and_initialization_match']=True
            paired['all_negative_trace_match']=len(set(json.dumps([x['negative_hash'] for x in r['trace']]) for r in rows.values()))==1
            paired['all_permutation_trace_match']=len(set(json.dumps([x['permutation_hash'] for x in r['trace']]) for r in rows.values()))==1
            paired['all_recorded_rng_trace_match']=len(set(json.dumps([(x['cpu_rng_hash'],x['cuda_rng_hash']) for x in r['trace']]) for r in rows.values()))==1
            assert paired['all_negative_trace_match']
            audits.append(dict(host=host,dataset=ds,seed=seed,**paired))
    for ds,seed in itertools.product(c.DS,c.SEEDS):
        p=c.HERE/'lpformer/runtime/training'/ds/('seed_'+str(seed));r=c.read(p/'result.json')
        assert r['state']=='COMPLETE' and r['epochs']==100 and c.sha(p/'final.pt')==r['checkpoint_sha256'];count+=1
    assert count==630
    c.verify_lock()
    result=dict(state='PASS',training_complete=count,pairing=audits,gate='integrity_only_no_validation_performance_selection',
                new_split_created=False,source_lock_pass=True,test_started=False)
    c.write(c.OUT/'12_AUDIT/PRETEST_INTEGRITY.json',result)
    return result


def main():
    started=time.time();c.verify_lock()
    jobs=[];preps={}
    for ds in c.DS:
        j=job('prepare',ds);jobs.append(j);preps[ds]=j['id']
        jobs.append(job('lp_prepare',ds,deps=(j['id'],)))
    order=['D_CONTEXT']+[a for a in c.PROTOCOL['ncnc_arms'] if a!='D_CONTEXT']
    for ds,seed,arm in itertools.product(c.DS,c.SEEDS,order):jobs.append(job('train',ds,seed,arm,deps=(preps[ds],)))
    for ds,seed,arm in itertools.product(c.DS,c.SEEDS,c.PROTOCOL['ncn_arms']):jobs.append(job('train',ds,seed,arm,'NCN',deps=(preps[ds],)))
    for ds,seed in itertools.product(c.DS,c.SEEDS):
        dep=next(j['id'] for j in jobs if j['command']=='lp_prepare' and j['dataset']==ds)
        jobs.append(job('lp_train',ds,seed,deps=(dep,)))
    stage(jobs,'VALIDATION_TRAINING')
    training_gate()
    timed=[job('timing',ds,arm=arm) for ds,arm in itertools.product(c.DS,('B0','B3','D_CONTEXT'))]
    timed += [job('lp_timing',ds) for ds in c.DS]
    stage(timed,'ISOLATED_VALIDATION_TIMING',maxgpu=1,timeout=3600)
    assert not (c.OUT/'TEST_OPEN_STARTED.json').exists(),'DO_NOT_START_SECOND_GLOBAL_TEST_PASS'
    c.write(c.OUT/'TEST_OPEN_STARTED.json',dict(authorized=True,started_unix=time.time(),
            authorization='user explicitly authorized one unified test evaluation after freeze',
            protocol_sha256=c.sha(c.HERE/'protocol.json'),planned=510,validation_integrity_gate='PASS',
            all_arms_predeclared=True,no_performance_selection=True,historical_test_reused=True))
    jobs=[];preps={}
    for ds in c.DS:
        j=job('prepare_test',ds);jobs.append(j);preps[ds]=j['id']
    for ds,seed,arm in itertools.product(c.DS,c.SEEDS,c.PROTOCOL['ncnc_arms']):jobs.append(job('test',ds,seed,arm,deps=(preps[ds],)))
    for ds,seed in itertools.product(c.DS,c.SEEDS):jobs.append(job('lp_test',ds,seed,deps=(preps[ds],)))
    stage(jobs,'FROZEN_TEST_SCORING')
    import report
    summary=report.final_report()
    c.write(c.HERE/'STATUS.json',dict(state='COMPLETE',stage='FINAL_REPORT',training=630,test=510,
            seconds=time.time()-started,summary=summary,test_opened=True,new_split=False))


if __name__=='__main__':
    try:main()
    except BaseException:
        if not (c.HERE/'STATUS.json').exists() or c.read(c.HERE/'STATUS.json').get('state')!='FAILED':
            c.write(c.HERE/'STATUS.json',dict(state='FAILED',traceback=traceback.format_exc(),test_opened=(c.OUT/'TEST_OPEN_STARTED.json').exists()))
        raise
