import json
from remote import connect,remote_python,OUT
c=connect()
try:
    d=remote_python(c,"""import pathlib,json,numpy as np,hashlib
r=pathlib.Path('/home/ubuntu/DCDLP-main');p=r/'PAPER_BUDDY_BASELINE_20261018';rows={}
for ds in ('cora','pubmed','citeseer'):
 path=r/'HYPERGRAPH_RESEARCH/HSPE_V17_2/candidates/citeseer_test.npz' if ds=='citeseer' else pathlib.Path('/home/ubuntu/lchr_v2/HYPERGRAPH_RESEARCH/R_HSPE_BENCHMARK_V17_3/input_cache')/(ds+'.npz')
 with np.load(path) as z:ps=z['positive' if ds=='citeseer' else 'test_pos'];ns=z['negative' if ds=='citeseer' else 'test_neg']
 raw=lambda a:hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
 expected=json.loads((r/'HYPERGRAPH_RESEARCH/R_HSPE_BENCHMARK_V17_3/FROZEN_AUDIT.json').read_text())['datasets'][ds]
 formal=json.loads((r/'PAPER_THREE_INNOVATIONS_FINAL_20261017/test'/ds/'seed_0/D_CONTEXT/result.json').read_text())
 newer=json.loads((r/'TEST20_20261018/test'/ds/'seed_0/D_CONTEXT/result.json').read_text())
 rows[ds]=dict(pos_shape=list(ps.shape),neg_shape=list(ns.shape),pos_dtype=str(ps.dtype),neg_dtype=str(ns.dtype),raw_positive=raw(ps),raw_negative=raw(ns),frozen_positive=expected['test_positive_hash'],frozen_negative=expected['test_negative_hash'],formal_positive=formal['test_positive_hash'],formal_negative=formal['test_negative_hash'],test20_positive=newer['test_positive_hash'],test20_negative=newer['test_negative_hash'])
print(json.dumps(dict(rows=rows,existing_buddy_test_results=len(list((p/'test').glob('*/seed_*/epoch_*/result.json'))))))
""")
    (OUT/'TEST_GATE_DIAGNOSIS.json').write_text(json.dumps(d,indent=2),encoding='utf8');print(json.dumps(d))
finally:c.close()
