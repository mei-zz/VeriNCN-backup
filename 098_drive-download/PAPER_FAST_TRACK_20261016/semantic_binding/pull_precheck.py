"""Retrieve only this branch's completed diagnostic artifacts using existing auth."""
from pathlib import Path
import sys
sys.path.insert(0,'E:/Z')
from v35a_ssh import connect
HERE=Path(__file__).resolve().parent
REMOTE='/home/ubuntu/DCDLP-main/PAPER_FAST_TRACK_20261016/semantic_binding'
client=connect();sftp=client.open_sftp()
try:
    for ds in ('cora','pubmed','citeseer'):
        target=HERE/'runtime'/ds;target.mkdir(parents=True,exist_ok=True)
        for name in ('PRECHECK.json','sample_diagnostics.npz','progress.json'):
            sftp.get(f'{REMOTE}/runtime/{ds}/{name}',str(target/name))
        print(ds,'RETRIEVED')
finally:sftp.close();client.close()
