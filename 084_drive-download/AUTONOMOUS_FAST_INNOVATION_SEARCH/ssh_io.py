"""Credential-silent task-specific SSH transport using the approved bridge."""
import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,'E:/Z')
from v35a_ssh import connect
HERE=Path(__file__).resolve().parent
REMOTE='/home/ubuntu/DCDLP-main/AUTONOMOUS_FAST_INNOVATION_SEARCH'
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='freeze':
        names=['search.py','BASELINE_AUDIT.md','HYPOTHESES.md']
        (HERE/'SOURCE_FREEZE.json').write_text(json.dumps({'files':{n:hashlib.sha256((HERE/n).read_bytes()).hexdigest() for n in names}},indent=2),encoding='utf8')
        print('SOURCE_FROZEN');sys.exit(0)
    c=connect();s=c.open_sftp()
    try:
        if mode=='push':
            try:s.mkdir(REMOTE)
            except IOError:pass
            for n in ['search.py','BASELINE_AUDIT.md','HYPOTHESES.md','EXPERIMENT_LEDGER.md','BEST_CANDIDATE.md','FINAL_REPORT.md','SOURCE_FREEZE.json']:
                s.put(str(HERE/n),REMOTE+'/'+n)
            print('TASK_FILES_UPLOADED')
        elif mode=='pull':
            names=['runtime/RUN_STATUS.json','runtime/SANITY.json','runtime/SOURCE_AUDIT.json','runtime/SUMMARY.json','runtime/supervisor.log','C2C_HANDOFF.md','FINAL_REPORT.md','BEST_CANDIDATE.md','EXPERIMENT_LEDGER.md']
            for ds in ['cora','pubmed','citeseer']:
                names += [f'runtime/features/{ds}/READY.json',f'runtime/features/{ds}/progress.json']
                for seed in range(3):
                    for arm in ['M3','OT','MEAN','MAX','CAP','SHUFFLE']:
                        names += [f'runtime/training/{ds}/seed_{seed}/{arm}/{f}' for f in ['result.json','progress.json','validation_scores.npz']]
            fetched=[]
            for name in names:
                try:s.stat(REMOTE+'/'+name)
                except IOError:continue
                dest=HERE/name;dest.parent.mkdir(parents=True,exist_ok=True);s.get(REMOTE+'/'+name,str(dest));fetched.append(name)
            print(json.dumps({'fetched_count':len(fetched),'complete_job_results':sum(n.endswith('/result.json') for n in fetched),'summary_present':'runtime/SUMMARY.json' in fetched}))
    finally:s.close();c.close()
