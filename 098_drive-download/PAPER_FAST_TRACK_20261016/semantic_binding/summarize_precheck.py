from pathlib import Path
import json
for ds in ('cora','pubmed','citeseer'):
    p=Path(__file__).resolve().parent/'runtime'/ds/'PRECHECK.json'
    if not p.exists():print(ds,'PENDING');continue
    a=json.loads(p.read_text())
    print(ds,a['state'],{k:{f:r[f] for f in ('support_nonzero_fraction','candidate_q_changed_fraction','joint_moment_changed_fraction')} for k,r in a['reports'].items()},flush=True)
