from remote import connect,remote_python
c=connect()
try:
    d=remote_python(c,"""import json,pathlib,numpy as np
r=pathlib.Path('/home/ubuntu/DCDLP-main');b=r/'BUDGET20_20261017';a={}
for ds in ('cora','pubmed','citeseer'):
 p=r/'PAPER_THREE_INNOVATIONS_FINAL_20261017/common_inputs'/(ds+'.npz')
 with np.load(p) as z:a[ds]={k:list(z[k].shape) for k in z.files}
print(json.dumps(dict(inputs=a,schedules=[str(p.relative_to(r)) for p in (b/'schedules').rglob('*') if p.is_file()][:18])))
""")
    print(__import__('json').dumps(d))
finally:c.close()
