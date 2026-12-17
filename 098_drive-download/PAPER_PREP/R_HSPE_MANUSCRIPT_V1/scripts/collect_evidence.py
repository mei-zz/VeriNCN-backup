"""Read stored scalar outputs only. Never load test inputs, scores or checkpoints."""
import csv, hashlib, json, statistics, subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parents[1]
registry=[]; checks=[]; tables={}; sources={}
def read(rel):
 p=ROOT/rel; sources[str(rel).replace('\\','/')]=hashlib.sha256(p.read_bytes()).hexdigest()
 return json.loads(p.read_text(encoding='utf-8'))
def stat(v):
 return {'mean':statistics.mean(v),'sd':statistics.stdev(v) if len(v)>1 else None,'per_seed':v}
def record(ds,model,protocol,seeds,checkpoint,metric,values,paths,locators=None):
 hashes=[]
 for p in paths:
  p=str(p).replace('\\','/'); hashes.append(hashlib.sha256((ROOT/p).read_bytes()).hexdigest());sources[p]=hashes[-1]
 r=dict(dataset=ds,model=model,training_protocol=protocol,seed_population=seeds,checkpoint_rule=checkpoint,metric=metric,
        values=values,source_files=paths,source_sha256=hashes,json_locators=locators or [],aggregation='sample SD; equal seed weight')
 registry.append(r); return stat(values)
def fmt(s): return f"{s['mean']:.6f} ± {s['sd']:.6f}" if s['sd'] is not None else str(s['mean'])
def table(key,caption,headers,rows,notes):
 tables[key]={'caption':caption,'headers':headers,'rows':rows,'notes':notes}
 with (OUT/'tables'/f'{key}.csv').open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(headers);w.writerows(rows)
protocol=read('HYPERGRAPH_RESEARCH/R_HSPE_FINAL_FROZEN/CANONICAL_PROTOCOL.json')
summary=read('HYPERGRAPH_RESEARCH/PAPER_PREP/INNOVATION_1_R_HSPE/innovation1_summary.json')
v174=read('HYPERGRAPH_RESEARCH/R_HSPE_STRONG_BACKBONE_V17_4/TEST.json')
third=read('HYPERGRAPH_RESEARCH/R_HSPE_STRONG_BACKBONE_V17_4/THIRD.json')
v172=read('HYPERGRAPH_RESEARCH/HSPE_V17_2/TEST_RESULTS.json')
third172=read('HYPERGRAPH_RESEARCH/HSPE_V17_2/THIRD_DATASET.json')
v171=read('HYPERGRAPH_RESEARCH/HSPE_V17_1/results.json')
sprint=read('result/PAPER_SPRINT_01/SCREEN_RESULTS.json');transfer=read('result/PAPER_SPRINT_01/TRANSFER_RESULTS.json')
theory=read('result/PAPER_SPRINT_01/THEORY_COUNTEREXAMPLE.json')
read('result/PAPER_SPRINT_01/PREREGISTERED_PROTOCOL.json')
names={'C0':'NCNC','C1':'NCNC + R-HSPE','C2':'NCNC + NULL75','N0':'NCN','N1':'NCN + R-HSPE'}
plugin={}; costs=[]; rows3=[]
for ds in ['cora','pubmed']:
 plugin[ds]={}
 for arm,name in names.items():
  paths=[f'HYPERGRAPH_RESEARCH/R_HSPE_STRONG_BACKBONE_V17_4/phases/B/{ds}/seed_{s}/{arm}/test_result.json' for s in range(5)]
  raw=[read(p) for p in paths];trainraw=[read(p.replace('test_result.json','result.json')) for p in paths]
  for r in raw: assert r['state']=='COMPLETE' and r['epochs']==10 and r['configuration_frozen_before_test']
  plugin[ds][arm]={m:record(ds,name,'V17.4 Phase B; joint official backbone; test; 20 negatives',list(range(5)),'final epoch 10',m,[r['metrics'][m] for r in raw],paths,['metrics.'+m]*5) for m in ['mrr','hits10','hits20']}
  for m in ['mrr','hits10','hits20']:
   assert abs(plugin[ds][arm][m]['mean']-v174['datasets'][ds]['metrics'][arm][m]['mean'])<1e-12
  rows3.append([ds.title(),name,fmt(plugin[ds][arm]['mrr']),fmt(plugin[ds][arm]['hits10']),fmt(plugin[ds][arm]['hits20'])])
  if arm in ['C0','C1']:
   rr=[]
   for metric,records,pp in [('train_seconds',trainraw,[p.replace('test_result.json','result.json') for p in paths]),('inference_seconds',raw,paths),('peak_gpu_mb',trainraw,[p.replace('test_result.json','result.json') for p in paths])]:
    ss=record(ds,name,'V17.4 Phase B; V100 arm measurements',list(range(5)),'final epoch 10',metric,[r[metric] for r in records],pp,[metric]*5);rr.append(f"{ss['mean']:.3f}")
   costs.append([ds.title(),name,str(trainraw[0]['added_parameters']),*rr])
 for arm,base in [('C1','C0'),('N1','N0'),('C1','C2')]:
  vals=[a-b for a,b in zip(plugin[ds][arm]['mrr']['per_seed'],plugin[ds][base]['mrr']['per_seed'])]
  record(ds,names[arm]+' minus '+names[base],'V17.4 Phase B test',list(range(5)),'final epoch 10','paired ΔMRR',vals,
   [f'HYPERGRAPH_RESEARCH/R_HSPE_STRONG_BACKBONE_V17_4/TEST.json'],['datasets.'+ds+'.seed_results; seed-wise contrast'])
 checks.append({'check':'V17.4 original per-arm results vs aggregate','dataset':ds,'status':'PASS'})
table('table3','Frozen strong-backbone plug-in results on the historical test split', ['Dataset','Method','MRR','Hits@10','Hits@20'],rows3,'V17.4 Phase B; final epoch 10; seeds 0–4; mean ± sample SD; 20 negatives per query. Stored historical metrics only; no test data were accessed during writing.')
rows1=[]
for ds,d in protocol['datasets'].items():
 rows1.append([ds.title(),str(d['nodes']),str(d['dim']),str(d['train']),str(d['valid']),str(d['test']),str(d['hyp'])])
 for m in ['nodes','dim','train','valid','test','hyp']:
  record(ds,'dataset metadata','canonical frozen split',[],'not applicable',m,[d[m]],['HYPERGRAPH_RESEARCH/R_HSPE_FINAL_FROZEN/CANONICAL_PROTOCOL.json'],['datasets.'+ds+'.'+m])
table('table1','Dataset sizes and frozen candidate populations',['Dataset','Nodes','Features','Train +','Valid +','Historical test +','Active stars'],rows1,'Train/validation/test positives use the frozen approximately 85/5/10 split (seed 0). Each evaluation positive is grouped with 20 fixed negatives. Training uses one sampled negative per positive per epoch. Counts describe metadata; sealed candidate files are not opened.')
benchpath='HYPERGRAPH_RESEARCH/R_HSPE_BENCHMARK_V17_3/PAPER_MAIN_TABLE.csv';sources[benchpath]=hashlib.sha256((ROOT/benchpath).read_bytes()).hexdigest()
with (ROOT/benchpath).open(encoding='utf-8-sig') as f: bench=list(csv.DictReader(f))
rows2=[]
for ds in ['cora','pubmed','citeseer']:
 for name in ['NCN','NCNC','R-HSPE']:
  r=next(r for r in bench if r['dataset']==ds and r['method']==name)
  rows2.append([ds.title(),name,r['n'],f"{float(r['mrr_mean']):.6f} ± {float(r['mrr_std']):.6f}",'100 / best valid' if name in ['NCN','NCNC'] else '10 / final'])
  # Recompute baseline summaries from original result JSON, no score archives.
  if name in ['NCN','NCNC']:
   pp=[f'HYPERGRAPH_RESEARCH/R_HSPE_BENCHMARK_V17_3/runs/{ds}/{name}/seed_{s}/result.json' for s in range(5)]
   raw=[read(p) for p in pp]
   # result shape inspected below; preserve stored CSV if separate nested metrics.
   def findmetric(r):
    for k in ['test_metrics','test','metrics']:
     if isinstance(r.get(k),dict) and 'mrr' in r[k]:return r[k]['mrr']
    raise ValueError('Missing baseline test scalar: '+str(list(r)))
   ss=record(ds,name,'V17.3 benchmark; official baseline',list(range(5)),'first best validation MRR of 100 epochs','mrr',[findmetric(r) for r in raw],pp,['test_metrics.mrr (resolved in source)']*5)
   assert abs(ss['mean']-float(r['mrr_mean']))<1e-12
  else:
   record(ds,name,'V17.3 reuses frozen V17.2 standalone test',list(map(int,r['seeds'].split(','))),'final epoch 10','mrr reported mean',[float(r['mrr_mean'])],[benchpath],['CSV dataset/method row'])
table('table2','Standalone benchmark anchors under their declared training budgets',['Dataset','Method','n','Historical test MRR','Epochs / checkpoint'],rows2,'V17.3; identical frozen candidate population, unequal training budgets. NCN/NCNC are not equal-compute comparisons with the 10-epoch standalone R-HSPE setting. Plug-in evidence is separately reported in Table 3.')
rows4=[]; standalone={}
for ds in ['cora','pubmed','citeseer']:
 rawrows=v172[ds]['seed_results'] if ds!='citeseer' else third172['test_seed_results']
 standalone[ds]={}
 arms=list(rawrows[0]['arms'])
 for a in arms:
  vv=[r['arms'][a]['metrics']['mrr'] for r in rawrows]
  src='HYPERGRAPH_RESEARCH/HSPE_V17_2/TEST_RESULTS.json' if ds!='citeseer' else 'HYPERGRAPH_RESEARCH/HSPE_V17_2/THIRD_DATASET.json'
  standalone[ds][a]=record(ds,a,'V17.2 standalone; historical test',[r['seed'] for r in rawrows],'final epoch 10','mrr',vv,[src],[ds+'.seed_results[].arms.'+a+'.metrics.mrr' if ds!='citeseer' else 'test_seed_results[].arms.'+a+'.metrics.mrr'])
  if a=='H2_R_HSPE':
   br=next(r for r in bench if r['dataset']==ds and r['method']=='R-HSPE')
   assert abs(standalone[ds][a]['mean']-float(br['mrr_mean']))<1e-12
  if ds!='citeseer':rows4.append([ds.title(),a.replace('B0_BASELINE','B0').replace('H2_R_HSPE','R-HSPE').replace('C1_COUNT_PARAM_MATCHED','Count matched').replace('C2_CONSTANT_SET','Constant set'),fmt(standalone[ds][a])])
table('table4','Frozen R-HSPE versus context controls',['Dataset','Standalone arm','Historical test MRR'],rows4,'V17.2; final epoch 10; seeds 0–4. The exact rank-based module loses to the Cora count-matched arm and is near the PubMed constant-set arm. These are not matched ablations of the NCNC plug-in. Rank-removal and count-removal ablations on NCNC: NOT_AVAILABLE.')
rows5=[];transfer174={}
for ds in ['cora','pubmed']:
 d=plugin[ds];delta=stat([a-b for a,b in zip(d['C1']['mrr']['per_seed'],d['C0']['mrr']['per_seed'])])
 rows5.append([ds.title(),'Historical test','0–4',fmt(d['C0']['mrr']),fmt(d['C1']['mrr']),f"{delta['mean']:+.6f}",'5/5'])
rs=third['seed_results']['citeseer'] if isinstance(third['seed_results'],dict) else third['seed_results']
for arm in ['C0','C1','C2']:
 vals=[r['arms'][arm]['validation']['mrr'] for r in rs]
 transfer174[arm]=record('citeseer',names[arm],'V17.4 third-dataset transfer; validation',[r['seed'] for r in rs],'final epoch 10','mrr',vals,['HYPERGRAPH_RESEARCH/R_HSPE_STRONG_BACKBONE_V17_4/THIRD.json'],['seed_results.citeseer[].arms.'+arm+'.validation.mrr'])
delta=stat([a-b for a,b in zip(transfer174['C1']['per_seed'],transfer174['C0']['per_seed'])])
assert abs(delta['mean']+0.02737937803369254)<1e-12
rows5.append(['Citeseer','Validation only','0–2',fmt(transfer174['C0']),fmt(transfer174['C1']),f"{delta['mean']:+.6f}",'0/3'])
table('table5','Dataset-specific NCNC plug-in behavior',['Dataset','Split','Seeds','NCNC MRR','+ R-HSPE MRR','Paired Δ','Wins'],rows5,'V17.4; final epoch 10. Citeseer is a validation failure; its strong-backbone test was not run. Rows do not share a common evaluation split.')
table('table6','Measured strong-backbone arm cost',['Dataset','Arm','Added params','Train seconds','Scoring seconds','Train peak MiB'],costs,'V17.4 Phase B on Tesla V100; mean across seeds 0–4; training and historical test scoring exclude preprocessing. Counts are total model allocations, not isolated plugin memory. Preprocessing breakdown appears in Table S4; no cache-only storage bytes or per-query latency measurement exists.')
sprdata={};srows=[]
for phaseobj in [sprint,transfer]:
 for ds,d in phaseobj['datasets'].items():
  sprdata[ds]={};rr=d['seed_results'];seeds=phaseobj['seeds']
  for arm in rr[0]['arms']:
   sprdata[ds][arm]={}
   for met in ['ce','mrr','hits10','hits20','auc']:
    vals=[r['arms'][arm]['validation'][met] for r in rr]
    pp=['result/PAPER_SPRINT_01/'+('SCREEN_RESULTS.json' if ds!='citeseer' else 'TRANSFER_RESULTS.json')]
    ss=record(ds,arm,'PAPER-SPRINT-01; matched official NCNC; validation',seeds,'final epoch 5',met,vals,pp,['datasets.'+ds+'.seed_results[].arms.'+arm+'.validation.'+met]);sprdata[ds][arm][met]=ss
    assert abs(ss['mean']-d['metrics'][arm][met]['mean'])<1e-12
   srows.append([ds.title(),arm,*[fmt(sprdata[ds][arm][m]) for m in ['ce','mrr','hits10','hits20','auc']]])
table('tableS1','Unified factorial and all controls',['Dataset','Arm','CE','MRR','Hits@10','Hits@20','AUC'],srows,'PAPER-SPRINT-01; validation only; final epoch 5; seeds 0–2; mean ± sample SD. B0 is pure NCNC. All other arms have two matched 75-parameter slots; B1=R+constant, B2=constant+GRAPH, B3=R+GRAPH. RR/GG duplicate active sources; S_R/S_G/S_RG shuffle candidate correspondence.')
abrows=[]
for ds,d in v171['phase_a']['datasets'].items():
 for arm,ms in d['metrics'].items():
  vv=ms['mrr']['per_seed'];ss=record(ds,arm,'V17.1 Phase A; pre-rank HSPE; validation',list(range(5)),'final epoch 10','mrr',vv,['HYPERGRAPH_RESEARCH/HSPE_V17_1/results.json'],['phase_a.datasets.'+ds+'.metrics.'+arm+'.mrr.per_seed'])
  abrows.append([ds.title(),arm,fmt(ss)])
table('tableS2','Historical pre-rank HSPE mechanism screen',['Dataset','Arm','Validation MRR'],abrows,'V17.1 Phase A; absolute log-size descriptors, not frozen R-HSPE. Seeds 0–4, final epoch 10. No causal decomposition is inferred from these diagnostics.')
# Input construction metadata is read as JSON; never decompress any candidates.
preprows=[]
for ds in ['cora','pubmed']:
 for split in ['train','valid']:
  p=f'HYPERGRAPH_RESEARCH/R_HSPE_STRONG_BACKBONE_V17_4/phases/B/{ds}/features/{ds}/{split}/metadata.json'
  x=read(p)
  for m in ['pair_count','token_count','construction_seconds']:
   record(ds,split+' feature cache','V17.4 Phase B preprocessing',list(range(5)),'before training',m,[x[m]],[p],[m])
  preprows.append([ds.title(),split,str(x.get('pair_count',x.get('pair_count_unique','NOT_REPORTED'))),str(x.get('token_count','NOT_REPORTED')),str(x.get('seconds',x.get('construction_seconds','NOT_REPORTED')))])
table('tableS4','Feature preprocessing metadata',['Dataset','Cache split','Unique pairs','Tokens','Build seconds'],preprows,'V17.4 feature-cache metadata; train cache contains all scheduled candidates. Times are recorded wall time for feature construction, not per-query scoring latency. NOT_REPORTED is retained where the metadata lacks a field.')
payload=dict(plugin=plugin,standalone=standalone,transfer174=transfer174,sprint=sprdata,theory=theory,tables=tables)
(OUT/'audit'/'verified_evidence.json').write_text(json.dumps(payload,indent=2),encoding='utf-8')
(OUT/'SOURCE_CLAIM_REGISTRY.json').write_text(json.dumps(registry,indent=2),encoding='utf-8')
(OUT/'audit'/'SOURCE_HASHES.json').write_text(json.dumps(sources,indent=2),encoding='utf-8')
(OUT/'NUMERICAL_AUDIT.json').write_text(json.dumps(dict(status='PASS',checks=checks,registry_entries=len(registry),sources=len(sources),test_inputs_opened=False,arithmetic='Python statistics, sample SD',tolerance=1e-12),indent=2),encoding='utf-8')
print('EVIDENCE_PASS',len(registry),len(sources))
