import csv
import hashlib
import json
from pathlib import Path
import re
import shutil
import numpy as np

ROOT=Path(__file__).resolve().parent.parent
SOURCE=ROOT/'result/PAPER_THREE_INNOVATIONS_FINAL_20261017'
PAPER=ROOT/'PAPER_PREP/SUBMISSION_DRAFT_V4';TABLE=PAPER/'tables';TABLE.mkdir(parents=True,exist_ok=True)
DS=('cora','pubmed','citeseer');NAME={'cora':'Cora','pubmed':'PubMed','citeseer':'CiteSeer'}
LABEL={'B0':'NCNC','B1':'NCNC + R-HSPE','B2':'Fixed R/G/P fusion','B3':'DSR','D_CONTEXT':'Complete model',
       'P_COS':'NCNC + cosine','P_COUNT_COS':'COUNT + cosine','N_CONTEXT':'NCNC + context',
       'R_CONTEXT':'R-HSPE + context','R_COS':'R-HSPE + cosine','LPFORMER':'LPFormer (100 epochs)',
       'D_COS':'DSR + cosine','D_MEAN':'Neighbor mean','D_CROSS':'Uncentered cross',
       'D_SELF':'Self affinity','D_SHUFFLE':'Shuffled contrast','D_NO_COS':'No endpoint cosine'}

def readcsv(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

SUMMARY=readcsv(SOURCE/'11_TABLES/ALL_METRIC_SUMMARIES.csv')
SEEDS=readcsv(SOURCE/'11_TABLES/ALL_PER_SEED_METRICS.csv')
CONTRAST=json.loads((SOURCE/'PAIRED_CONTRASTS.json').read_text())

def select(ds,arm,split='test',host=None):
    return next(r for r in SUMMARY if r['dataset']==ds and r['arm']==arm and r['split']==split and (host is None or r['host']==host))

def mdtable(headers,rows):
    return '| '+' | '.join(headers)+' |\n| '+' | '.join('---' for h in headers)+' |\n'+'\n'.join('| '+' | '.join(map(str,r))+' |' for r in rows)

def table_file(name,headers,rows):
    text=mdtable(headers,rows);(TABLE/(name+'.md')).write_text(text+'\n',encoding='utf8')
    with (TABLE/(name+'.csv')).open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(headers);w.writerows(rows)
    return text

def main():
    assert len(SEEDS)==1140 and len(set((r['dataset'],r['host'],r['arm'],r['seed'],r['split']) for r in SEEDS))==1140
    # Independently verify aggregate test MRR against archived seed records.
    max_error=0
    for r in SUMMARY:
        xs=[float(x['mrr']) for x in SEEDS if all(x[k]==r[k] for k in ('dataset','host','arm','split'))]
        assert len(xs)==10
        max_error=max(max_error,abs(np.mean(xs)-float(r['mrr_mean'])))
    assert max_error<1e-12
    for p in (SOURCE/'11_TABLES').glob('*.csv'):shutil.copy2(str(p),str(TABLE/('source_'+p.name)))
    tables={}
    dataset=readcsv(ROOT/'result/PAPER_FINAL_EXPERIMENTS/11_TABLES/TABLE_1_DATASETS.csv')
    dims=json.loads((SOURCE/'WORKSPACE_VERIFICATION.json').read_text())['sizes']
    tables['TABLE1']=table_file('Table1',['Dataset','Nodes','Attributes','Train edges','Validation queries','Test queries','Negatives/query'],
        [[NAME[d],dims[d]['nodes'],dims[d]['feature_dim'],dims[d]['train'],dims[d]['validation'],next(r['test_queries'] for r in dataset if r['dataset'].lower()==d),20] for d in DS])
    tables['TABLE2']=table_file('Table2',['Family','Budget','Shared evaluation','Training difference'],[
        ['NCNC and residual models','5 epochs, 10 seeds','Canonical candidates','Original host settings; shared negatives'],
        ['Semantic-head controls','5 epochs, 10 seeds','Same as complete model','Matched 33-parameter heads'],
        ['COUNT + cosine','5 epochs, 10 seeds','Same candidates','236 added parameters; stronger simple reference'],
        ['NCN transfer','5 epochs, 10 seeds','Validation only','Frozen NCN base predictor'],
        ['LPFormer reference','100 epochs, 10 seeds','Same canonical test candidates','Official global PPR; adapted negatives/masking']])
    arms=['B0','B1','B2','B3','D_CONTEXT','P_COS','P_COUNT_COS','R_COS','R_CONTEXT','D_COS','N_CONTEXT','LPFORMER']
    rows=[]
    for arm in arms:
        values=[]
        for d in DS:
            r=select(d,arm);values.append('{:.6f} ± {:.6f}'.format(float(r['mrr_mean']),float(r['mrr_sd'])))
        rows.append([LABEL[arm]]+values)
    tables['TABLE3']=table_file('Table3',['Method','Cora','PubMed','CiteSeer'],rows)
    rows=[]
    for a,b in (('D_CONTEXT','B3'),('D_CONTEXT','D_COS'),('D_CONTEXT','D_MEAN'),('D_CONTEXT','D_CROSS'),('D_CONTEXT','D_SHUFFLE'),('R_CONTEXT','R_COS')):
        values=[]
        for d in DS:
            r=next(r for r in CONTRAST if r['dataset']==d and r['candidate']==a and r['control']==b)
            values.append('{:+.6f} ({}/10)'.format(r['mean_delta_mrr'],r['wins']))
        rows.append([LABEL[a]+' minus '+LABEL[b]]+values)
    tables['TABLE4']=table_file('Table4',['Contrast','Cora','PubMed','CiteSeer'],rows)
    arms=['D_CONTEXT','D_COS','D_MEAN','D_CROSS','D_SELF','D_SHUFFLE','D_NO_COS']
    tables['TABLE5']=table_file('Table5',['Semantic head','Cora','PubMed','CiteSeer'],[[LABEL[a]]+['{:.6f}'.format(float(select(d,a)['mrr_mean'])) for d in DS] for a in arms])
    tables['TABLE6']=table_file('Table6',['NCN configuration','Cora','PubMed','CiteSeer'],
        [[{'B0':'NCN','B1':'NCN + R-HSPE','B3':'NCN + DSR','D_CONTEXT':'NCN + DSR + context'}[a]]+
         ['{:.6f} ± {:.6f}'.format(float(select(d,a,'validation','NCN')['mrr_mean']),float(select(d,a,'validation','NCN')['mrr_sd'])) for d in DS] for a in ('B0','B1','B3','D_CONTEXT')])
    efficiency=readcsv(SOURCE/'11_TABLES/TRAINING_EFFICIENCY.csv');timing=readcsv(SOURCE/'11_TABLES/ISOLATED_VALIDATION_INFERENCE.csv');rows=[]
    for d in DS:
        for arm in ('B0','B3','D_CONTEXT','LPFORMER'):
            host='LPFORMER' if arm=='LPFORMER' else 'NCNC'
            rs=[r for r in efficiency if r['dataset']==d and r['host']==host and r['arm']==arm]
            t=next(r for r in timing if r['dataset']==d and r['arm']==arm)
            rows.append([NAME[d],LABEL[arm],100 if arm=='LPFORMER' else 5,rs[0]['parameters'],
                         '{:.3f}'.format(np.mean([float(r['training_seconds']) for r in rs])),
                         '{:.4f}'.format(float(t['median_seconds'])),
                         '{:.1f}'.format(np.mean([float(r['peak_gpu_mib']) for r in rs]))])
    tables['TABLE7']=table_file('Table7',['Dataset','Method','Epochs','Parameters','Train (s)','Val infer (s)','Peak GPU (MiB)'],rows)
    supp=[]
    for d in DS:
        rows=[]
        for r in sorted([r for r in SUMMARY if r['dataset']==d and r['split']=='test'],key=lambda r:r['arm']):
            rows.append([LABEL[r['arm']]]+['{:.6f}'.format(float(r[m+'_mean'])) for m in ('mrr','ce','hits10','hits20','auc','ap')])
        supp.append('## Supplementary Table S1'+str(DS.index(d)+1)+'. '+NAME[d]+' mean test metrics\n\n'+table_file('TableS1_'+d,['Method','MRR','CE','Hits10','Hits20','AUC','AP'],rows))
    tables['SUPPLEMENTARY_METRICS']='\n\n'.join(supp)
    historical=readcsv(ROOT/'result/PAPER_FINAL_EXPERIMENTS/11_TABLES/TABLE_5_RHSPE_ABLATION.csv')
    rows=[]
    for r in historical:rows.append([NAME[r['dataset']],r['component'],'{:.6f}'.format(float(r['validation_MRR_mean'])),'{:+.6f}'.format(float(r['delta_vs_R0'])),r['paired_wins_vs_R0']])
    tables['HISTORICAL_R_TABLE']=table_file('TableS2_Historical_R',['Dataset','Component','Validation MRR','Delta vs full R','Wins/10'],rows)
    old=(ROOT/'PAPER_PREP/SUBMISSION_DRAFT_V3_1/manuscript.md').read_text(encoding='utf8')
    prelim=old.split('# 3. Preliminaries and task protocol',1)[1].split('# 4. Proposed method',1)[0].strip()
    frozen=old.split('## 4.1 Candidate-specific hyperedge-pair context',1)[1].split('# 5. Experimental setup',1)[0]
    frozen='## 4.1. Candidate-specific hyperedge-pair context'+frozen
    frozen=re.sub(r'^!\[.*\]\(figures/.*\)\s*$','',frozen,flags=re.M)
    frozen=re.sub(r'^\*\*Figure [12]\..*$','',frozen,flags=re.M)
    frozen=frozen.replace('## 4.2 Training-relative ranks and token encoder','![Candidate-local R-HSPE incidence schematic. One shared support and two incident hyperedges per endpoint contribute four pair tokens; other members are omitted.](figures/png/Figure1.png)\n\n## 4.2. Training-relative ranks and token encoder')
    frozen=frozen.replace('## 4.3 Structural experts','## 4.3. Structural experts').replace('## 4.4 Candidate-level routing','## 4.4. Candidate-level routing')
    tables.update(PRELIMINARIES=prelim,FROZEN_METHODS=frozen.strip())
    template=(PAPER/'manuscript_template.md').read_text(encoding='utf8')
    for key,value in tables.items():template=template.replace('{{'+key+'}}',value)
    assert '{{' not in template
    (PAPER/'manuscript.md').write_text(template,encoding='utf8')
    vector=re.sub(r'figures/png/(Figure\d+)\.png',r'figures/pdf/\1.pdf',template)
    (PAPER/'manuscript_compile.md').write_text(vector,encoding='utf8')
    refs=(ROOT/'PAPER_PREP/SUBMISSION_DRAFT_V3_1/references.bib').read_text(encoding='utf8')
    refs+='''
@inproceedings{lpformer2024,
 author={Shomer, Harry and Ma, Yao and Mao, Haitao and Li, Juanhui and Wu, Bo and Tang, Jiliang},
 title={{LPFormer}: An Adaptive Graph Transformer for Link Prediction},
 booktitle={Proceedings of the 30th ACM SIGKDD Conference on Knowledge Discovery and Data Mining},
 year={2024}, doi={10.1145/3637528.3672025}, pages={2686--2698},
 url={https://arxiv.org/abs/2310.11009}
}
@inproceedings{heterophily2024,
 author={Zhu, Jiong and Li, Gaotang and Yang, Yao-An and Zhu, Jing and Cui, Xuehao and Koutra, Danai},
 title={On the Impact of Feature Heterophily on Link Prediction with Graph Neural Networks},
 booktitle={Advances in Neural Information Processing Systems}, volume={37}, year={2024},
 url={https://proceedings.neurips.cc/paper_files/paper/2024/hash/79353864175b6b8c3d073cde84d7014a-Abstract-Conference.html}
}
'''
    (PAPER/'references.bib').write_text(refs,encoding='utf8')
    (PAPER/'layout.tex').write_text(r'''\usepackage{float}
\usepackage{placeins}
\usepackage{etoolbox}
\usepackage{caption}
\captionsetup{font=small,labelfont=bf}
\AtBeginEnvironment{longtable}{\footnotesize}
\renewcommand{\topfraction}{0.95}
\renewcommand{\bottomfraction}{0.90}
\renewcommand{\textfraction}{0.05}
\setcounter{topnumber}{3}
\setcounter{totalnumber}{5}
\setlength{\emergencystretch}{3em}
''',encoding='utf8')
    sources={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (SOURCE/'11_TABLES').glob('*.csv')}
    (TABLE/'PROVENANCE.json').write_text(json.dumps(dict(source_files=sources,summary_mrr_max_reaggregation_error=max_error,
        per_seed_rows=1140,test_rows=510,validation_rows=630,selected_seeds=False,new_model_forward=False),indent=2),encoding='utf8')
    print('Manuscript,7 main tables,complete supplementary metrics and bibliography generated')


if __name__=='__main__':main()
