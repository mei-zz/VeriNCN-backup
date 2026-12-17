import hashlib, json, os, sys
from pathlib import Path
import numpy as np
try:
    import torch
except Exception as exc:
    torch = None
ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / 'result' / 'PAPER_FINAL_EXPERIMENTS' / 'runtime' / 'dsr32' / 'training' / 'FINAL'
RUNNER = ROOT / 'HYPERGRAPH_RESEARCH' / 'PAPER_FINAL_EXPERIMENTS' / 'scripts' / 'campaign.py'
FREEZE = ROOT / 'result' / 'PAPER_FINAL_EXPERIMENTS' / '00_FREEZE' / 'FINAL_PROTOCOL_LOCK.md'
OUT = ROOT / 'PAPER_PREP' / 'V3_REVIEWER_AUDIT' / 'D7_ARTIFACT_AUDIT.json'
def sha(p):
    h=hashlib.sha256()
    with open(str(p),'rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()
def tensor_map(obj):
    out={}
    def visit(prefix,x):
        if torch is not None and torch.is_tensor(x): out[prefix]=x.detach().cpu().contiguous()
        elif isinstance(x,dict):
            for k,v in x.items(): visit(prefix+'.'+str(k) if prefix else str(k),v)
        elif isinstance(x,(list,tuple)):
            for i,v in enumerate(x): visit(prefix+'.'+str(i),v)
    visit('',obj)
    return out
pairs=[]; exact={'validation_arrays':0,'router_arrays':0,'traces':0,'loss_vectors':0,'tensor_state_dicts':0,'metrics':0,'config_inputs':0}
metrics=('mrr','ce','hits10','hits20','auc','ap')
for ds in ('cora','pubmed','citeseer'):
  for seed in range(10):
    d=BASE/ds/('seed_%d'%seed)
    a=d/'B6'; b=d/'B10'
    ja=json.loads((a/'result.json').read_text(encoding='utf-8')); jb=json.loads((b/'result.json').read_text(encoding='utf-8'))
    rec={'dataset':ds,'seed':seed,'variant_a':ja.get('variant'),'variant_b':jb.get('variant'),'arm_a':ja.get('arm'),'arm_b':jb.get('arm'),'campaign_source_sha256':ja.get('campaign_source_sha256'),'v32_source_sha256':ja.get('v32_source_sha256'),'result_file_sha256_a':sha(a/'result.json'),'result_file_sha256_b':sha(b/'result.json'),'checkpoint_sha256_recorded_a':ja.get('checkpoint_sha256'),'checkpoint_sha256_recorded_b':jb.get('checkpoint_sha256'),'source_sha256_a':ja.get('source_sha256'),'source_sha256_b':jb.get('source_sha256'),'input_hashes_a':ja.get('input_hashes'),'input_hashes_b':jb.get('input_hashes'),'base_initial_state_sha256_a':ja.get('base_initial_state_sha256'),'base_initial_state_sha256_b':jb.get('base_initial_state_sha256'),'expert_slot_sha256_a':ja.get('expert_slot_sha256'),'expert_slot_sha256_b':jb.get('expert_slot_sha256'),'added_parameters_a':ja.get('added_parameters'),'added_parameters_b':jb.get('added_parameters'),'epochs_a':ja.get('epochs'),'epochs_b':jb.get('epochs'),'phase_a':ja.get('phase'),'phase_b':jb.get('phase'),'state_a':ja.get('state'),'state_b':jb.get('state'),'validation_metrics_a':ja.get('validation'),'validation_metrics_b':jb.get('validation'),'validation_ap_a':ja.get('ap'),'validation_ap_b':jb.get('ap')}
    for key in ('source_sha256','v32_source_sha256','campaign_source_sha256','input_hashes','base_initial_state_sha256','expert_slot_sha256','added_parameters','epochs','phase','state'):
        rec.setdefault('metadata_equal',True)
        if ja.get(key)!=jb.get(key): rec['metadata_equal']=False
    for name,file_key in [('validation_arrays','validation_scores.npz'),('router_arrays','router_alpha_unique.npz')]:
      with np.load(str(a/file_key),allow_pickle=False) as za, np.load(str(b/file_key),allow_pickle=False) as zb:
        same=sorted(za.files)==sorted(zb.files) and all(np.array_equal(za[k],zb[k]) for k in za.files)
      rec[name+'_equal']=bool(same)
      rec[name+'_sha256_a']=sha(a/file_key);rec[name+'_sha256_b']=sha(b/file_key)
      if same: exact[name]+=1
    rec['metrics_equal']=all(ja.get('validation',{}).get(k)==jb.get('validation',{}).get(k) for k in metrics) and ja.get('ap')==jb.get('ap')
    if rec['metrics_equal']: exact['metrics']+=1
    def lossvec(j): return [(x.get('epoch'),x.get('loss')) for x in j.get('loss_history',[])]
    rec['loss_vector_equal']=lossvec(ja)==lossvec(jb)
    rec['trace_equal']=ja.get('trace')==jb.get('trace')
    if rec['loss_vector_equal']: exact['loss_vectors']+=1
    if rec['trace_equal']: exact['traces']+=1
    rec['checkpoint_sha256_a']=sha(a/'final.pt');rec['checkpoint_sha256_b']=sha(b/'final.pt')
    rec['checkpoint_file_equal']=rec['checkpoint_sha256_a']==rec['checkpoint_sha256_b']
    if torch is not None:
      ca=torch.load(str(a/'final.pt'),map_location='cpu'); cb=torch.load(str(b/'final.pt'),map_location='cpu')
      rec['checkpoint_top_keys_a']=sorted(ca.keys()) if isinstance(ca,dict) else []
      rec['checkpoint_top_keys_b']=sorted(cb.keys()) if isinstance(cb,dict) else []
      ta=tensor_map(ca);tb=tensor_map(cb)
      rec['checkpoint_tensor_keys_equal']=sorted(ta.keys())==sorted(tb.keys())
      rec['checkpoint_tensors_bitwise_equal']=rec['checkpoint_tensor_keys_equal'] and all(torch.equal(ta[k],tb[k]) for k in ta)
      if rec['checkpoint_tensors_bitwise_equal']: exact['tensor_state_dicts']+=1
      rec['checkpoint_scalar_metadata_differences']=[(k,ca[k],cb[k]) for k in set(ca.keys()).intersection(cb.keys()) if type(ca[k]) in (str,int,float,bool,type(None)) and type(cb[k]) in (str,int,float,bool,type(None)) and ca[k]!=cb[k]] if isinstance(ca,dict) else []
    rec['metadata_equal']=rec.get('metadata_equal',False) and ja.get('variant')=='B6' and jb.get('variant')=='B10' and ja.get('arm')=='A6' and jb.get('arm')=='A10'
    if rec['metadata_equal']: exact['config_inputs']+=1
    pairs.append(rec)
source=RUNNER.read_text(encoding='utf-8')
lock=FREEZE.read_text(encoding='utf-8')
result={
 'scope':'read-only comparison of existing FINAL validation artifacts only; test score NPZ files are not read',
 'n_paired_runs':len(pairs),'campaign_source_sha256':sha(RUNNER),'campaign_hash_recorded':pairs[0].get('campaign_source_sha256') if pairs else None,
 'v32_source_sha256_recorded':pairs[0].get('v32_source_sha256') if pairs else None,
 'frozen_v32_sha256_expected':'ebc70ac5a954019c5a67822c4e6274fcd8abf27f9936d4aaa5532918f16a21ed',
 'frozen_v32_sha256_actual':sha(ROOT/'HYPERGRAPH_RESEARCH'/'DSR_V32'/'scripts'/'run32.py'),
 'source_dispatch_evidence':{
   'variant_arm_D7_maps_A10':"'D7':'A10'" in source,
   'zero_context_branch_only_matches_literal_D7':"if variant=='D7':x=self.store.context.new_zeros" in source,
   'worker_sets_current_variant_to_requested_label':'CURRENT_VARIANT=variant;arm=variant_arm(variant)' in source,
   'freeze_says_D7_is_B10':'D7=B10' in lock,
   'freeze_says_A10_constant_context':'B10=A10' in lock or 'constant router context' in lock.lower()
 },
 'exact_counts':exact,
 'all_30_validation_array_pairs_equal':all(x['validation_arrays_equal'] for x in pairs),
 'all_30_router_array_pairs_equal':all(x['router_arrays_equal'] for x in pairs),
 'all_30_metric_pairs_equal':all(x['metrics_equal'] for x in pairs),
 'all_30_trace_pairs_equal':all(x['trace_equal'] for x in pairs),
 'all_30_loss_pairs_equal':all(x['loss_vector_equal'] for x in pairs),
 'all_30_input_and_frozen_source_metadata_match':all(x['metadata_equal'] for x in pairs),
 'all_30_checkpoint_files_distinct':all(not x['checkpoint_file_equal'] for x in pairs),
 'all_30_checkpoint_tensors_equal':all(x.get('checkpoint_tensors_bitwise_equal',False) for x in pairs),
 'representative_pair':next((x for x in pairs if x['dataset']=='cora' and x['seed']==0),None),
 'pairs':pairs
}
OUT.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k not in ('pairs','representative_pair')},indent=2))
