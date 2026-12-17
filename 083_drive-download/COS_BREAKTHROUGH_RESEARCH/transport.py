"""Credential-silent report retrieval; caches/checkpoints stay on the server."""
import sys,json
from pathlib import Path
sys.path.insert(0,'E:/Z')
from v35a_ssh import connect
TASK=Path(__file__).resolve().parent;REMOTE='/home/ubuntu/DCDLP-main/COS_BREAKTHROUGH_RESEARCH'
ARMS=('M3','COS','ZERO','RANDOM','SHUFFLE','COND_SHUFFLE','NODE_SHUFFLE','COS_RAW')
if __name__=='__main__':
    c=connect();s=c.open_sftp();count=0
    try:
        names=['COS_SIGNAL_VALIDATION.md','ERROR_AND_INFORMATION_ANALYSIS.md','NOVEL_MECHANISM_HYPOTHESES.md','EXPERIMENT_LEDGER.md','BEST_CANDIDATE.md','FINAL_REPORT.md','C2C_HANDOFF.md']
        names+=['runtime/'+n for n in ('RUN_STATUS.json','SUMMARY.json','SOURCE_AUDIT.json','BUDGET.json','ERROR_ANALYSIS.json','supervisor.log')]
        for ds in ('cora','pubmed'):
            names.append(f'runtime/features/{ds}/READY.json')
            for seed in range(3):
                for a in ARMS:
                    names.extend(f'runtime/training/{ds}/seed_{seed}/{a}/{n}' for n in ('result.json','progress.json','validation_epoch5.npz','validation_epoch10.npz','validation_epoch20.npz'))
        for n in names:
            try:s.stat(REMOTE+'/'+n)
            except IOError:continue
            dest=TASK/n;dest.parent.mkdir(parents=True,exist_ok=True);s.get(REMOTE+'/'+n,str(dest));count+=1
        print(json.dumps({'fetched':count}))
    finally:s.close();c.close()
