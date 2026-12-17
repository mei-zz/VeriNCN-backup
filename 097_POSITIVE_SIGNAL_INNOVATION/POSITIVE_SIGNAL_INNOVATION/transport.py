"""Credential-silent upload/pull using the existing authorized SSH client."""
import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,'E:/Z')
from v35a_ssh import connect
HERE=Path(__file__).resolve().parent;REMOTE='/home/ubuntu/DCDLP-main/POSITIVE_SIGNAL_INNOVATION'
NAMES=['run.py','SIGNAL_DIAGNOSIS.md','MECHANISM_HYPOTHESES.md','CONTROL_DESIGN.md','EXPERIMENT_LEDGER.md','BEST_CANDIDATE.md','FINAL_REPORT.md','C2C_HANDOFF.md','SOURCE_FREEZE.json']
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='freeze':
        files=['run.py','SIGNAL_DIAGNOSIS.md','MECHANISM_HYPOTHESES.md','CONTROL_DESIGN.md']
        (HERE/'SOURCE_FREEZE.json').write_text(json.dumps({'files':{n:hashlib.sha256((HERE/n).read_bytes()).hexdigest() for n in files}},indent=2),encoding='utf8');print('FROZEN');sys.exit(0)
    c=connect();s=c.open_sftp()
    try:
        if mode=='push':
            try:s.mkdir(REMOTE)
            except IOError:pass
            for n in NAMES:s.put(str(HERE/n),REMOTE+'/'+n)
            print('UPLOADED',len(NAMES))
        elif mode=='pull':
            names=['C2C_HANDOFF.md','EXPERIMENT_LEDGER.md','BEST_CANDIDATE.md','FINAL_REPORT.md','runtime/RUN_STATUS.json','runtime/SANITY.json','runtime/SOURCE_AUDIT.json','runtime/SUMMARY.json','runtime/BUDGET.json','runtime/supervisor.log']
            arms=['M3','MEAN','MAX','SHUFFLE','CAP','COS','GLOBAL_SHUFFLE','ONE_MAX','A','A_RANDOM','A_SHUFFLE','B','B_NORECIP','B_NONULL','B_SHUFFLE']
            for ds in ('cora','pubmed','citeseer'):
                names += ['runtime/features/'+ds+'/'+n for n in ('READY.json','progress.json')]
                for seed in range(3):
                    for arm in arms:names += [f'runtime/training/{ds}/seed_{seed}/{arm}/{n}' for n in ('result.json','progress.json','validation_scores.npz')]
            count=0;results=0
            for n in names:
                try:s.stat(REMOTE+'/'+n)
                except IOError:continue
                dest=HERE/n;dest.parent.mkdir(parents=True,exist_ok=True);s.get(REMOTE+'/'+n,str(dest));count+=1;results+=n.endswith('/result.json')
            print(json.dumps({'fetched':count,'results':results}))
    finally:s.close();c.close()
