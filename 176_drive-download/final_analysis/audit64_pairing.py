# coding: utf-8
import json,csv
from pathlib import Path
from converge64_inventory import OUT
P=OUT/'final_analysis'
if __name__=='__main__':
 inv=json.loads((P/'FINAL_REMOTE_INVENTORY.json').read_text(encoding='utf8'));entries={}
 for h in inv:
  for e in h['snapshot']['results']:
   r=e['result'];entries.setdefault((r['dataset'],r['arm'],r['seed']),r)
 for e in json.loads((OUT/'REUSE_MANIFEST.json').read_text(encoding='utf8')):
  key=(e['dataset'],e['arm'],e['seed']);entries[key]=json.loads((OUT/'reused'/key[0]/key[1]/('seed%d'%key[2])/'result.json').read_text(encoding='utf8'))
 rows=[]
 for d in ['cora','citeseer','pubmed','collab','hgb_pubmed']:
  for s in range(3):
   block={a:entries[d,a,s] for a in ['FULL','COUNT','COS_CONTEXT','NCNC','HGNN_STAR']}
   hashes={a:r.get('input_hashes') for a,r in block.items()};present=[x for x in hashes.values() if x is not None]
   common_keys=set.intersection(*[set(x) for x in present]);same=all(len({x[k] for x in present})==1 for k in common_keys);assert same
   traces={}
   for a,r in block.items():
    t=r.get('trace');vals=[]
    if t:
     for x in t:vals.append(x.get('negative_hash',x.get('negative_sha256')))
    if vals and all(x is not None for x in vals):traces[a]=vals
   trace_same=len({tuple(v) for v in traces.values()})<=1;assert trace_same,(d,s,traces)
   init={a:r.get('parameter_audit',{}).get('initial_backbone_sha256') for a,r in block.items() if a!='HGNN_STAR'}
   if d=='hgb_pubmed':assert len(set(init.values()))==1
   rows.append(dict(dataset=d,seed=s,input_hashes_equal_where_archived=same,input_hash_fields=sorted(common_keys),methods_with_input_hashes=[a for a,v in hashes.items() if v],negative_traces_equal_where_archived=trace_same,methods_with_negative_traces=sorted(traces),hgb_initial_backbone_hashes=init if d=='hgb_pubmed' else None,all_epochs20=all(r['epochs']==20 for r in block.values()),test_closed=all(r.get('test_opened') is False for r in block.values())))
 (P/'PAIRED_INPUT_SCHEDULE_AND_INITIALIZATION_AUDIT.json').write_text(json.dumps(rows,indent=2),encoding='utf8');print(json.dumps(dict(state='PASS_WHERE_FIELDS_ARCHIVED',blocks=len(rows),legacy_missing_trace_fields_reported=True)))
