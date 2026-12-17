"""Reconcile existing result records and prepare a manuscript revision. No model calls."""
from pathlib import Path
import csv,json,hashlib,shutil,itertools,re,statistics
import numpy as np

HERE=Path(__file__).resolve().parent
SRC=HERE.parent
OLD=SRC/'06_V4_2_manuscript'
PAPER=HERE/'manuscript'
PAPER.mkdir(exist_ok=True)
for name in ('figures','tables'):
    for p in (OLD/name).rglob('*'):
        if p.is_file():
            q=PAPER/p.relative_to(OLD);q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(str(p),str(q))

def load(p):return json.loads(p.read_text(encoding='utf8'))
def put(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf8')
def export(p,rows):
    with p.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

d=load(SRC/'03_TEST20_20epoch_test/reports/RESULTS.json')
rows=d['records'];arms=d['arms'];dslist=d['datasets']
assert len(rows)==270 and len({(r['dataset'],r['seed'],r['arm']) for r in rows})==270
index={(r['dataset'],r['seed'],r['arm']):r for r in rows}
manifest=load(SRC/'03_TEST20_20epoch_test/CHECKPOINT_MANIFEST.json')['files']
hashes={};rawcount=0
for p in (SRC/'03_TEST20_20epoch_test/test').rglob('result.json'):
    r=load(p);key=(r['dataset'],r['seed'],r['arm']);rawcount+=1
    assert r['state']=='COMPLETE' and r['epochs']==20 and not r['test_used_for_model_selection']
    assert r['checkpoint_sha256']==manifest['%s/%s/%s'%key]['checkpoint_sha256']
    for m in ('mrr','ce','hits10','hits20','auc','ap'):assert abs(r['test'][m]-index[key][m])<1e-14
    hashes.setdefault(r['dataset'],set()).add((r['test_positive_hash'],r['test_negative_hash']))
assert rawcount==270 and all(len(v)==1 for v in hashes.values())
assert len({r['checkpoint_sha256'] for r in manifest.values()})==270
original=Path('E:/我的资料库/Documents/Downloads/DCDLP-main/PAPER_THREE_INNOVATIONS_FINAL_20261017/test')
original_match={}
for ds in dslist:
    r=load(original/ds/'seed_0/D_CONTEXT/result.json')
    original_match[ds]=(r['test_positive_hash'],r['test_negative_hash']) in hashes[ds]
assert all(original_match.values())
signs=np.array(list(itertools.product((-1,1),repeat=10)))
recomputed=[]
for c in d['contrasts20']:
    x=np.array([index[c['dataset'],s,'D_CONTEXT']['mrr']-index[c['dataset'],s,c['control']]['mrr'] for s in range(10)])
    p=float(np.mean(np.abs(signs.dot(x)/10)>=abs(float(x.mean()))-1e-15))
    assert abs(p-c['p'])<1e-12 and abs(float(x.mean())-c['mean'])<1e-12
    recomputed.append(dict(dataset=c['dataset'],control=c['control'],delta_mrr=float(x.mean()),wins=int(sum(x>0)),p=p,reported_holm_p=c['holm_p']))
ranked=sorted(range(21),key=lambda i:recomputed[i]['p']);last=0
for rank,i in enumerate(ranked):
    last=max(last,min(1.,(21-rank)*recomputed[i]['p']))
    recomputed[i]['recomputed_holm_p']=last
    assert abs(last-recomputed[i]['reported_holm_p'])<1e-12
export(HERE/'VERIFIED_TEST20_CONTRASTS.csv',recomputed)
summary=[]
for ds in dslist:
    for arm in arms:
        row=dict(dataset=ds,arm=arm,epochs=20,split='test',n=10)
        for m in ('mrr','ce','hits10','hits20','auc','ap'):
            vals=[index[ds,s,arm][m] for s in range(10)]
            row[m+'_mean']=statistics.mean(vals);row[m+'_sd']=statistics.stdev(vals)
            assert abs(row[m+'_mean']-d['means'][ds][arm][m]['mean'])<1e-12
        summary.append(row)
export(HERE/'VERIFIED_TEST20_ALL_METRICS.csv',summary)
put(HERE/'RECORD_RECONCILIATION.json',dict(raw_test_records=rawcount,unique_checkpoints=270,
    original_test_candidate_hash_match=original_match,paired_families_recomputed=21,
    all_metrics_aggregate_match=True,new_model_evaluation=False,new_training=False,
    checkpoint_weights_inspected=False,saved_metrics_and_manifests_only=True))

text=(OLD/'manuscript.md').read_text(encoding='utf8')
abstract='''  Link prediction uses both graph topology and node attributes, but endpoint similarity alone does not describe compatibility with local neighborhoods. We study a residual architecture that combines three structural experts with a neighborhood context-contrast correction. The structural stage encodes candidate-specific hyperedge pairs, projected-neighborhood overlap, and path-branch dispersion, then fuses their residuals through a compact router. The 33-parameter semantic head compares cross-endpoint neighborhood affinity with each endpoint's own neighborhood background. On Cora, PubMed, and CiteSeer, with ten paired optimizer seeds and a fixed five-epoch checkpoint, the complete model achieves test MRRs of 0.7353, 0.9014, and 0.8854. A separately frozen 20-epoch extension achieves 0.8152, 0.9414, and 0.9120 and exceeds a matched cosine head by 0.0133, 0.0067, and 0.0102, respectively; all ten seed differences are positive on each dataset, with Holm-adjusted p = 0.0410. Structural controls narrow the interpretation: count replacement has similar observed MRR, and candidate-dependent routing has no statistically established advantage over the declared-count-matched controls. The 20-epoch model also exceeds the adapted 100-epoch LPFormer reference on these candidates, under different training and PPR conventions. The longer-budget evaluation reuses the existing test set and extends a fixed negative-candidate pool. The evidence supports lightweight neighborhood context contrast within an explicit structural fusion architecture, while leaving the necessity of its detailed structural encoding and router unresolved.'''
text=re.sub(r'abstract: \|\n.*?\nkeywords:',lambda m:'abstract: |\n'+abstract+'\nkeywords:',text,count=1,flags=re.S)
start=text.index('Our contributions are:');end=text.index('\n# 2. Related work',start)
text=text[:start]+'''Our contributions are:

1. **Multi-source structural residual fusion.** We specify a shared-host architecture with three compact structural experts and symmetric candidate-conditioned fusion. The experts include a concrete hyperedge-pair encoder whose definition, target masking, and information boundary are explicit. Controlled comparisons assess where simpler fusion and count representations are competitive.
2. **Relative neighborhood semantic correction.** We introduce a 33-parameter residual that combines endpoint cosine with cross-versus-self neighborhood compatibility. Comparisons with equal-size semantic heads provide direct evidence for this correction at five and 20 epochs.
3. **Controlled evidence on integration and simplification.** We report all declared seeds, component replacements, routing controls, host transfer, and efficiency. This evaluation distinguishes the complete system's gains from the weaker evidence for detailed structural encoding and candidate-dependent routing.

The complete model improves over DSR in mean test MRR on all three datasets at both budgets. At five epochs, NCNC plus context alone is stronger on CiteSeer; at 20 epochs, the full model has the higher mean, with a significant paired difference on PubMed and CiteSeer but not Cora. Count replacement remains competitive, and the routing controls leave candidate-specific allocation unresolved. These results motivate a distinction between the specified architecture and the mechanisms that are directly supported by the comparisons.
''' +text[end:]
text=text.replace('existing publication splits.','existing publication splits of the citation benchmarks [@planetoid2016].',1)
text=text.replace('fixed HeaRT dataset configurations [@lpformer2024]','fixed HeaRT dataset configurations [@lpformer2024; @heart2023]',1)
text=text.replace('protocol-clean external test references','external references on the same evaluation candidates')
text=text.replace('Count replacement is essentially equal to the complete model','Count replacement has similar observed mean MRR, with no established paired difference from the complete model')
text=text.replace('full minus count replacement is effectively zero','full minus count replacement has small observed mean differences')
text=text.replace('Full minus count replacement is effectively zero','Full minus count replacement has small observed mean differences')
text=text.replace('the count replacement is essentially equal','the count replacement has similar observed mean MRR')
text=text.replace('The count replacement is essentially equal','The count replacement has similar observed mean MRR')
text=text.replace('Count replacement is essentially equal','Count replacement has similar observed mean MRR')
text=text.replace('the count replacement is essentially equal','the count replacement has similar observed mean MRR')
text=text.replace('replacing the R-HSPE branch by counts is essentially equal at 20 epochs','replacing the R-HSPE branch by counts yields similar observed MRR at 20 epochs')
text=text.replace('At five epochs its 100-epoch-trained reference reaches','The 100-epoch-trained reference reaches')
text=text.replace('This null-to-slightly-favoring-DSR result provides no evidence that the learned router improves over equal-weight fusion at test.','This exploratory comparison favors DSR on PubMed after correction across three datasets, whereas the Cora and CiteSeer differences are not established. It supports a dataset-specific package gain rather than a general routing mechanism.')
text=text.replace('giving a candidate-independent global fusion with equal declared capacity','giving a candidate-independent global fusion with the same declared parameter count')
needle='No capacity-matched routing contrast is Holm-significant on either split.'
text=text.replace(needle,needle+' Here matching refers to declared parameter count. Zero router inputs disconnect the first-layer input-weight coordinates and restrict the fusion to a candidate-independent function, so GLOBAL_CAP_CONTEXT is not an equal-effective-capacity control. ROUTER_SHUFFLE_CONTEXT preserves the full router architecture, although it retains the information encoded by the shuffle strata.',1)
text=text.replace('The five-epoch budget is far from convergence.','The large changes show substantial sensitivity to the five-epoch budget; neither budget alone establishes convergence.')
text=text.replace('giving a candidate-independent global fusion with equal declared capacity','giving candidate-independent global fusion with equal declared parameter count')
# Correct the comparison count and separate the two authorized test passes.
text=text.replace('The study adds no test scores; together with the 120 mechanism controls and the 60 capacity-matched routing runs below, it brings the follow-up validation total to 390 trajectories.','These fits initially evaluated validation only. Together with the 120 mechanism controls and the 60 routing-control fits below, they bring the follow-up training total to 390 trajectories; the subsequent test scoring is described separately.')
text=text.replace('full-model results; they add no test scores.','full-model results; their checkpoints were subsequently included in the authorized 20-epoch test batch.')
text=text.replace('**0.815154 ± 0.012952**','0.815154 ± 0.012952').replace('**0.941374 ± 0.001241**','0.941374 ± 0.001241').replace('**0.912040 ± 0.003467**','0.912040 ± 0.003467')
oldcap='Formal test-MRR comparisons. Points are ten-seed means and bars are sample SD; panel ranges differ. The context-only alternative and the 100-epoch LPFormer reference remain visible.'
newcap='Test MRR at five and 20 host-training epochs. Columns show Cora, PubMed, and CiteSeer; rows show the frozen five-epoch study and fixed-pool 20-epoch extension. Points are ten-seed means and horizontal bars are sample SD. LPFormer is trained for 100 epochs in both rows. Panels use explicit different axis ranges. No significance marks are added; paired tests are reported in the tables.'
assert oldcap in text;text=text.replace(oldcap,newcap)
text=text.replace('No additional training or model test evaluation was performed to prepare this manuscript.','This revision uses stored metrics and scores; preparation of its figures and tables performs no additional model evaluation.')
# Renumber in first appearance order; retain subtable suffixes as historical identifiers in map.
labels=re.findall(r'\*\*Table (\d+[a-z]?)\.',text)
mapping={old:str(i+1) for i,old in enumerate(labels)}
def repl(m):return 'Table '+mapping.get(m.group(1),m.group(1))
text=re.sub(r'\bTable (\d+[a-z]?)(?![\da-z])',repl,text)
text=text.replace('Tables 3c and 4b','Tables '+mapping['3c']+' and '+mapping['4b'])
text=text.replace('## Supplementary Table S11.','## Supplementary Table S1a.').replace('## Supplementary Table S12.','## Supplementary Table S1b.').replace('## Supplementary Table S13.','## Supplementary Table S1c.')
put(HERE/'TABLE_NUMBER_MAP.json',mapping)
text=text.replace('essentially equal','similar in observed mean MRR')
(PAPER/'manuscript.md').write_text(text,encoding='utf8')
bib=(OLD/'references.bib').read_text(encoding='utf8')
bib+='''
@inproceedings{heart2023,
author={Li, Juanhui and Shomer, Harry and Mao, Haitao and Zeng, Shenglai and Ma, Yao and Shah, Neil and Tang, Jiliang and Yin, Dawei},
title={Evaluating Graph Neural Networks for Link Prediction: Current Pitfalls and New Benchmarking},
booktitle={Advances in Neural Information Processing Systems}, volume={36}, year={2023},
url={https://papers.nips.cc/paper_files/paper/2023/hash/0be50b4590f1c5fdf4c8feddd63c4f67-Abstract-Datasets_and_Benchmarks.html}}
@inproceedings{planetoid2016,
author={Yang, Zhilin and Cohen, William and Salakhudinov, Ruslan},
title={Revisiting Semi-Supervised Learning with Graph Embeddings},
booktitle={Proceedings of the 33rd International Conference on Machine Learning},
series={Proceedings of Machine Learning Research},volume={48},pages={40--48},year={2016},
url={https://proceedings.mlr.press/v48/yanga16.html}}
'''
(PAPER/'references.bib').write_text(bib,encoding='utf8')
citations=set(re.findall(r'@([A-Za-z][A-Za-z0-9]+)',text));keys=set(re.findall(r'@\w+\{([^,]+),',bib))
assert not citations-keys
put(HERE/'CITATION_QA.json',dict(citations=sorted(citations),missing_keys=[],
    core_records_checked=['ncnc2024','linkmoe2024','heterophily2024','lpformer2024','heart2023','planetoid2016'],
    inherited_entries_not_fully_reverified=True))
print(json.dumps(dict(verified_test_runs=rawcount,paired_tests=21,table_map=mapping,citation_keys=len(citations)),ensure_ascii=False))
