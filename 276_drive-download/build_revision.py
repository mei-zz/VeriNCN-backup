"""Integrate every frozen BUDDY result into the paper; no model execution."""
from pathlib import Path
import json,csv,re,shutil,statistics,itertools,hashlib
import numpy as np
from sklearn.metrics import roc_auc_score,average_precision_score

HERE=Path(__file__).resolve().parent;BASE=HERE.parent;P=HERE/'manuscript'
OLD=BASE/'08_REVIEW_AND_PAPER_V4_3/manuscript'
BUDDY=BASE/'09_BUDDY_BASELINE_20261018'
RAW=BUDDY/'raw_and_code';DATA=BUDDY/'reports'
P.mkdir(exist_ok=True)
for sub in ('figures','tables'):
    for f in (OLD/sub).rglob('*'):
        if f.is_file():
            q=P/f.relative_to(OLD);q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(str(f),str(q))
for name in ('build_pdf.py','layout.tex'):shutil.copy2(str(OLD/name),str(P/name))
def read(p):return json.loads(p.read_text(encoding='utf8'))
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf8')
def export(p,rows):
    with p.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
d=read(DATA/'TEST_RESULTS.json');ref=read(BASE/'03_TEST20_20epoch_test/reports/RESULTS.json')
assert len(d['records'])==60 and len({(x['dataset'],x['seed'],x['epoch']) for x in d['records']})==60
training={};maxerr=0.;checkpoints=[]
for f in (RAW/'training').glob('*/seed_*/result.json'):
    a=read(f);assert a['state']=='COMPLETE' and a['epochs']==100
    training[a['dataset'],a['seed']]=a
assert len(training)==30
for row in d['records']:
    ds,seed,ep=row['dataset'],row['seed'],row['epoch'];f=RAW/'test'/ds/f'seed_{seed}'/f'epoch_{ep}'
    a=read(f/'result.json');assert a['test_authorized'] and not a['test_used_for_model_selection']
    assert a['checkpoint_sha256']==training[ds,seed]['checkpoint_hashes'][str(ep)];checkpoints.append(a['checkpoint_sha256'])
    old=next(x for x in ref['records'] if x['dataset']==ds and x['seed']==seed and x['arm']=='D_CONTEXT')
    reference=read(BASE/'03_TEST20_20epoch_test'/old['source'].split('/',1)[1])
    assert a['test_positive_hash']==reference['test_positive_hash'] and a['test_negative_hash']==reference['test_negative_hash']
    with np.load(f/'scores.npz') as z:ps=z['positive'];ns=z['negative']
    rank=1.+.5*((ns>=ps[:,None]).sum(1)+(ns>ps[:,None]).sum(1));scores=np.r_[ps,ns.ravel()].astype(np.float64);labels=np.r_[np.ones(len(ps)),np.zeros(ns.size)]
    calc=dict(mrr=float(np.mean(1/rank)),ce=float(np.mean(np.logaddexp(0,scores)-labels*scores)),hits10=float(np.mean(rank<=10)),hits20=float(np.mean(rank<=20)),auc=float(roc_auc_score(labels,scores)),ap=float(average_precision_score(labels,scores)))
    for m in calc:
        err=abs(calc[m]-row['test'][m]);maxerr=max(maxerr,err);assert err<1e-12,(ds,seed,ep,m,err)
assert len(set(checkpoints))==60
signs=np.array(list(itertools.product((-1,1),repeat=10)));contrasts=[]
for c in d['paired_contrasts']:
    delta=[]
    for seed in range(10):
        full=next(x['mrr'] for x in ref['records'] if x['dataset']==c['dataset'] and x['seed']==seed and x['arm']=='D_CONTEXT')
        buddy=next(x['test']['mrr'] for x in d['records'] if x['dataset']==c['dataset'] and x['seed']==seed and x['epoch']==c['buddy_epoch']);delta.append(full-buddy)
    x=np.array(delta);pv=float(np.mean(np.abs(signs.dot(x)/10)>=abs(x.mean())-1e-15));assert abs(pv-c['p'])<1e-12
    assert abs(x.mean()-c['delta_mean'])<1e-12
    contrasts.append(dict(dataset=c['dataset'],buddy_epoch=c['buddy_epoch'],mean_delta=c['delta_mean'],wins=c['wins'],ci_low=c['ci'][0],ci_high=c['ci'][1],exact_p=pv,holm_p=c['holm_p']))
last=0.
for j,i in enumerate(sorted(range(6),key=lambda i:contrasts[i]['exact_p'])):
    last=max(last,min(1.,(6-j)*contrasts[i]['exact_p']));assert abs(last-contrasts[i]['holm_p'])<1e-12
export(HERE/'VERIFIED_BUDDY_PAIRED_CONTRASTS.csv',contrasts)
means={(r['dataset'],r['epoch']):r for r in d['means']};resources=[]
for ds in ('cora','pubmed','citeseer'):
    tt=[training[ds,s] for s in range(10)]
    resources.append(dict(dataset=ds,declared_parameters=tt[0]['parameters'],train100_wall_mean_s=statistics.mean(t['seconds'] for t in tt),
                          epoch_training_sum_mean_s=statistics.mean(sum(e['seconds'] for e in t['history']) for t in tt),
                          peak_gpu_mean_mib=statistics.mean(t['peak_gpu_mib'] for t in tt),
                          validation20_mean_s=statistics.mean(t['curve']['20']['seconds'] for t in tt),
                          timing_context='concurrent training; not isolated latency',
                          feature_preprocessing_s=read(RAW/'cache'/ds/'READY.json')['seconds']))
export(HERE/'BUDDY_RESOURCE_SUMMARY.csv',resources)
qa=dict(training_runs=30,test_checkpoints=60,unique_checkpoint_hashes=60,all_60_six_metric_score_recomputations=True,
        max_metric_deviation=maxerr,paired_tests_recomputed=6,holm_family=6,canonical_test_hash_match=True,
        test_gate_fix_before_any_score=True,new_model_forward_passes_for_paper=0,checkpoint_weights_downloaded=False)
write(HERE/'RESULT_QA.json',qa)
for name in ('TEST_RESULTS.json','ALL_PER_SEED_TEST.csv','ALL_PER_SEED_VALIDATION.csv','PROTOCOL.md'):
    shutil.copy2(str(DATA/name),str(P/'tables'/('BUDDY_source_'+name)))
text=(OLD/'manuscript.md').read_text(encoding='utf8')
needle='The 20-epoch model also exceeds the adapted 100-epoch LPFormer reference on these candidates, under different training and PPR conventions.'
replacement='At 20 epochs, it is below an adapted official-source BUDDY baseline on Cora and above it on PubMed and CiteSeer by 0.0324 and 0.0332; all three paired comparisons pass the declared six-test Holm correction. It also exceeds the adapted 100-epoch LPFormer reference in mean MRR under different training and PPR conventions.'
assert needle in text;text=text.replace(needle,replacement,1)
needle='R-HSPE is also candidate-conditioned, but uses a selected incidence-derived token multiset.'
text=text.replace(needle,'BUDDY precomputes subgraph sketches and propagated node features for efficient pair prediction [@buddy2023]. '+needle,1)
needle='## 5.2. Models and matched controls'
new='''A further 30 BUDDY trajectories use fixed 100-epoch training, saving validation scores and checkpoints at epochs 5, 20, and 100. A separately authorized batch scores all 60 declared epoch-20 and epoch-100 checkpoints on the same canonical test candidates. The new study brings the training count to 1,050 and learned-checkpoint test scores to 840 across the documented studies; the nine deterministic classical references are counted separately.

'''
text=text.replace(needle,new+needle,1)
needle='| LPFormer reference | 100 epochs, 10 seeds | Same canonical test candidates | Official global PPR; adapted negatives/masking |'
text=text.replace(needle,needle+'\n| BUDDY reference | Fixed 20/100 epochs, 10 seeds | Same canonical test candidates | Author-source network; query-target-deleted precomputation; fixed negative pool |',1)
old='LPFormer is the only learned external test reference; deterministic CN/AA/RA are included as classical test references.'
text=text.replace(old,'LPFormer and BUDDY are the learned external test references; deterministic CN/AA/RA are included as classical test references.',1)
text=text.replace('No SEAL, BUDDY/ELPH, Neo-GNN, GCN, GAE, or GraphSAGE baseline was trained under the same 1:20 protocol.','No SEAL, ELPH, Neo-GNN, GCN, GAE, or GraphSAGE baseline was trained under the same 1:20 protocol.')
needle='The follow-up controls leave the context head in place.'
buddy_protocol='''BUDDY imports the author-released network and MinHash/HyperLogLog feature equations without changing their architecture [@buddy2023]. We freeze the repository's citation-data README settings and parser defaults: hidden width 1,024, batch size 1,024, Adam learning rate 0.0001, no weight decay, label and feature dropout 0.5, 128 MinHash permutations, and HLL precision 8. PubMed uses three hash hops and feature dropout 0.2; Cora/CiteSeer use two hops. The official SIGN-k=0 setting performs one-step degree-normalized feature propagation. No learned node embedding, RA append, degree-normalized count append, sweep, early stopping, or best-checkpoint selection is used.

The adapter deletes the queried training target from both sketches and one-hop propagated features. This differs from the upstream full-training-graph precomputation and from NCNC's host minibatch deletion; the raw-star auxiliary features also use individual target deletion. Closed-ball registers and propagated features were checked against explicit graph deletion on toy graphs. Endpoints are consistently canonicalized; the official directional sketch coordinates remain unchanged. Both positive orientations are retained as occurrences to match the host's 1:1 negative schedule. Epochs 1–20 reuse BUDGET20 negatives exactly; epochs 21–100 extend each seed's frozen first-five-epoch negative pool. The 20-epoch checkpoint is the matching-epoch reference and 100 epochs is the longer-budget reference; both are reported regardless of direction. These adaptations define a common-candidate study and do not reproduce the original public BUDDY benchmark.

'''
text=text.replace(needle,buddy_protocol+needle,1)
needle='## 5.4. Efficiency and integrity'
text=text.replace(needle,'The BUDDY test family contains six contrasts: complete20 minus BUDDY20 and complete20 minus BUDDY100 on three datasets. Exact sign-flip tests and Holm correction apply within this separately declared family. Equal optimizer seeds pair repetitions on each fixed graph; they do not equate architectures or optimizer trajectories.\n\n'+needle,1)
needle='The original test batch scored all 510 declared checkpoints successfully;'
text=text.replace(needle,'The added BUDDY batch scored all 60 fixed checkpoints once; its initial candidate gate stopped before scoring because an older audit hash convention was compared with raw-array hashes. The corrected gate verifies those arrays against both prior publication scoring batches, and checkpoint/model definitions are unchanged. '+needle,1)
# Replace external test table without selecting the less competitive BUDDY budget.
rows=['| Method | Epochs | Cora | PubMed | CiteSeer |','| --- | ---: | ---: | ---: | ---: |',
      '| LPFormer | 100 | 0.753097 ± 0.064712 | 0.906113 ± 0.002872 | 0.852296 ± 0.005970 |']
for ep in (20,100):
    rows.append('| BUDDY | '+str(ep)+' | '+' | '.join(f"{means[ds,ep]['mrr']['mean']:.6f} ± {means[ds,ep]['mrr']['sd']:.6f}" for ds in ('cora','pubmed','citeseer'))+' |')
external='**Table 4. Learned external references on the canonical test candidates, mean ± sample SD over ten seeds. Epochs and preprocessing conventions differ as specified in Section 5.2.**\n\n'+'\n'.join(rows)+'\n'
text,count=re.subn(r'\*\*Table 4\.[^\n]*\*\*\s*\n\n(?:\|[^\n]*\n)+',lambda m:external,text,count=1);assert count==1
section='''## 6.4. External subgraph-sketching comparison

Table BUDDY adds the fixed BUDDY comparisons to the external-reference table. BUDDY20 reaches test MRRs of 0.835791 on Cora, 0.908982 on PubMed, and 0.878824 on CiteSeer. The complete20 model is lower on Cora by 0.020637 (1/10 positive differences), and higher on PubMed by 0.032392 and CiteSeer by 0.033216 (10/10 on each). All three comparisons have Holm-adjusted p = 0.011719 in the separately declared six-test family. Thus the external comparison supports competitive performance on two datasets and a clear adverse Cora result.

**Table BUDDY. Complete20 minus BUDDY test MRR. All ten seeds are included; Holm correction covers these six comparisons.**

| Dataset | BUDDY epochs | Mean difference | Positive seeds | Holm p |
| --- | ---: | ---: | ---: | ---: |
'''
for c in contrasts:section+=f"| {c['dataset']} | {c['buddy_epoch']} | {c['mean_delta']:+.6f} | {c['wins']}/10 | {c['holm_p']:.6f} |\n"
section+='''
BUDDY100 has lower mean MRR than BUDDY20 on all three datasets. The complete20 model exceeds BUDDY100 on PubMed and CiteSeer by 0.047627 and 0.035416 (10/10; Holm 0.011719), while the Cora difference is −0.004366 (2/10; Holm 0.320312). This does not establish equivalence on Cora. Both predeclared budgets are retained; choosing only the weaker BUDDY100 row would obscure its stronger 20-epoch result. These comparisons match candidate populations, and the20-versus20 contrast matches epochs; neither establishes equal-compute superiority.

Secondary metrics are also mixed. BUDDY20 has lower test CE than the complete model on Cora and CiteSeer (0.119961 and 0.076394 versus 0.322084 and 0.165783), while the complete model has higher AUC on all three. All six metrics and their seed SDs are retained in Supplementary Table S4. The primary ranking gains are not a claim of uniform probability-quality superiority.

'''
text=text.replace('# 7. Ablation, transfer, and descriptive analyses',section+'# 7. Ablation, transfer, and descriptive analyses',1)
needle='**What remains dataset-dependent.**'
text=text.replace(needle,'**External structural reference.** The added author-source BUDDY comparison strengthens the external evidence on PubMed and CiteSeer while identifying a stronger Cora baseline at the same epoch count. The complete model does not dominate modern structural alternatives. Query-target-deleted feature preprocessing, a frozen negative pool, different optimizer settings and parameter counts remain part of the comparison scope.\n\n'+needle,1)
text=text.replace('LPFormer and deterministic CN/AA/RA are external references on the same evaluation candidates; NCN results are validation-only, and no SEAL/BUDDY/ELPH/Neo-GNN or GCN/GAE baseline was trained under the same 1:20 protocol.','LPFormer, BUDDY and deterministic CN/AA/RA are external references on the same evaluation candidates; NCN results are validation-only, and no SEAL/ELPH/Neo-GNN or GCN/GAE baseline was trained under the same 1:20 protocol.')
needle='The strongest empirical conclusion is the utility of neighborhood context contrast'
text=text.replace(needle,'The added BUDDY comparison favors the complete model on PubMed and CiteSeer, while BUDDY20 is stronger on Cora. '+needle,1)
# Renumber the inserted external paired table and all subsequent main tables.
labels=re.findall(r'\*\*Table (\d+|BUDDY)\.',text);mapping={old:str(i+1) for i,old in enumerate(labels)}
assert len(labels)==16
text=re.sub(r'\bTable (\d+|BUDDY)(?![\da-z])',lambda m:'Table '+mapping[m.group(1)],text)
write(HERE/'TABLE_NUMBER_MAP.json',mapping)
supp=['# Appendix D. Complete BUDDY metrics and recorded costs','',
      '## Supplementary Table S4. BUDDY test metrics (mean ± sample SD across all ten optimizer seeds)','',
      '| Dataset | Epochs | MRR | CE | Hits@10 | Hits@20 | AUC | AP |','| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
for ds in ('cora','pubmed','citeseer'):
    for ep in (20,100):
        v=means[ds,ep];supp.append('| '+ds+' | '+str(ep)+' | '+' | '.join(f"{v[m]['mean']:.6f} ± {v[m]['sd']:.6f}" for m in ('mrr','ce','hits10','hits20','auc','ap'))+' |')
supp+=['','## Supplementary Table S5. Recorded BUDDY resources','',
       'Training/evaluation/checkpoint-saving wall time is measured during concurrent execution. Validation timing is also concurrent and cannot be read as isolated latency or merged into Figure 7. Preprocessing is a shared dataset cost.','',
       '| Dataset | Parameters | 100-epoch wall (s) | Preprocess (s) | Peak GPU mean (MiB) |',
       '| --- | ---: | ---: | ---: | ---: |']
for v in resources:supp.append(f"| {v['dataset']} | {v['declared_parameters']} | {v['train100_wall_mean_s']:.3f} | {v['feature_preprocessing_s']:.3f} | {v['peak_gpu_mean_mib']:.1f} |")
text=text.replace('# References','\n'.join(supp)+'\n\n# References',1)
text=text.replace('The same 100-epoch LPFormer reference appears in both rows','The same 100-epoch LPFormer reference appears in both rows')
oldcap='Test MRR at five and 20 host-training epochs. Columns show Cora, PubMed, and CiteSeer; rows show the frozen five-epoch study and fixed-pool 20-epoch extension. Points are ten-seed means and horizontal bars are sample SD. LPFormer is trained for 100 epochs in both rows. Panels use explicit different axis ranges. No significance marks are added; paired tests are reported in the tables.'
newcap='Test MRR at five and 20 host-training epochs. Columns show Cora, PubMed, and CiteSeer; points are ten-seed means and horizontal bars are sample SD. The lower row adds both fixed BUDDY20 and BUDDY100 external references; no BUDDY5 test was authorized or scored. The 100-epoch LPFormer reference appears in both rows. Axis ranges differ explicitly; paired tests are reported separately.'
assert oldcap in text;text=text.replace(oldcap,newcap)
(P/'manuscript.md').write_text(text,encoding='utf8')
bib=(OLD/'references.bib').read_text(encoding='utf8')+'''
@inproceedings{buddy2023,
 title={Graph Neural Networks for Link Prediction with Subgraph Sketching},
 author={Chamberlain, Benjamin Paul and Shirobokov, Sergey and Rossi, Emanuele and Frasca, Fabrizio and Markovich, Thomas and Hammerla, Nils and Bronstein, Michael M. and Hansmire, Max},
 booktitle={International Conference on Learning Representations},year={2023},
 url={https://arxiv.org/abs/2209.15486}}
'''
(P/'references.bib').write_text(bib,encoding='utf8')
for m in re.finditer(r'\*\*Table (\d+)\.[^\n]*\*\*\s*\n\n((?:\|[^\n]*\n)+)',text):
    n=m.group(1);target=P/'tables'/('V44_Table'+n.zfill(2));target.with_suffix('.md').write_text(m.group(0)+'\n',encoding='utf8')
    rr=[[v.strip() for v in line.strip().strip('|').split('|')] for line in m.group(2).strip().splitlines()]
    with target.with_suffix('.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.writer(f);w.writerow(rr[0]);w.writerows(rr[2:])
print(json.dumps(dict(qa=qa,main_tables=16,resources=resources),ensure_ascii=False))
