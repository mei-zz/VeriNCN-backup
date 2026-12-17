"""Retrospective train/validation-only rank diagnosis, no feature/model selection."""
from pathlib import Path
import json,importlib.util,sys
import numpy as np
TASK=Path(__file__).resolve().parent;RUN=TASK/'runtime';ROOT=TASK.parent

def rank(p,n):return 1+.5*((n>=p[:,None]).sum(1)+(n>p[:,None]).sum(1))

def analyze():
    spec=importlib.util.spec_from_file_location('diagnostic_input',ROOT/'AUTONOMOUS_FAST_INNOVATION_SEARCH/search.py')
    old=importlib.util.module_from_spec(spec);sys.modules[spec.name]=old;spec.loader.exec_module(old)
    report={'test_opened':False,'scope':'retrospective canonical validation; correlations are not causal; not blind confirmation','datasets':{}}
    lines=['# COS error and information analysis','','Retrospective canonical validation, all paired seeds. Subgroups describe predictions; labels never enter feature or control construction. Difficulty is defined by M3 and is therefore model-dependent. Correlation cannot establish a new mechanism.','']
    for ds in ('cora','pubmed'):
        a=old.inputs('FINAL',ds);n=len(a['x']);pk=np.sort(a['valid_pos'],1);pk=pk[:,0]*n+pk[:,1]
        with np.load(RUN/'features'/ds/'valid.npz') as z:
            ix=np.searchsorted(z['keys'],pk);assert np.array_equal(z['keys'][ix],pk)
            cos=z['raw'][ix,0];cn=z['cn'][ix];degree=z['degree_u'][ix]+z['degree_v'][ix];tokens=z['token_count'][ix]
        records={}
        lines+=['## '+ds,'','| Epoch | Seed | Subgroup | N | ΔMRR | Improved / worsened ranks |','|---|---:|---|---:|---:|---|']
        for ep in (5,10,20):
            for seed in range(3):
                path=RUN/'training'/ds/f'seed_{seed}'
                with np.load(path/'M3'/f'validation_epoch{ep}.npz') as z:mp=z['positive'];mn=z['negative']
                with np.load(path/'COS'/f'validation_epoch{ep}.npz') as z:cp=z['positive'];cnn=z['negative']
                mr=rank(mp,mn);cr=rank(cp,cnn);delta=1/cr-1/mr
                for arm,rr in [('M3',mr),('COS',cr)]:
                    result=json.loads((path/arm/'result.json').read_text());assert abs(np.mean(1/rr)-result['curve'][str(ep)]['mrr'])<1e-7
                groups={'all':np.ones(len(mr),bool),'M3_rank1':mr==1,'M3_rank2to5':(mr>1)&(mr<=5),'M3_rank_above5':mr>5,'CN_zero':cn==0,'CN_nonzero':cn>0,'R_token_zero':tokens==0,'R_token_nonzero':tokens>0,'cos_zero':cos==0,'cos_positive':cos>0,'low_total_degree_le4':degree<=4,'higher_total_degree_gt4':degree>4}
                row={}
                for name,mask in groups.items():
                    if not np.any(mask):row[name]={'n':0};continue
                    row[name]={'n':int(mask.sum()),'delta_mrr':float(delta[mask].mean()),'M3_mrr':float((1/mr[mask]).mean()),'COS_mrr':float((1/cr[mask]).mean()),'ranks_improved':int((cr[mask]<mr[mask]).sum()),'ranks_worsened':int((cr[mask]>mr[mask]).sum())}
                    lines.append(f"| {ep} | {seed} | {name} | {mask.sum()} | {delta[mask].mean():+.8f} | {row[name]['ranks_improved']} / {row[name]['ranks_worsened']} |")
                changed=(mn>=mp[:,None])!=(cnn>=cp[:,None])
                row['negative_order_crossing_fraction']=float(changed.mean())
                row['negative_M3_hard_beats_positive_fraction']=float((mn>=mp[:,None]).mean())
                row['negative_COS_hard_beats_positive_fraction']=float((cnn>=cp[:,None]).mean())
                records[f'epoch{ep}/seed{seed}']=row
        report['datasets'][ds]=records
    (RUN/'ERROR_ANALYSIS.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    lines+=['','## Interpretation boundaries','','The rank1 subgroup cannot improve and may regress; interpreting only the hard subgroup would select favorable examples. All seeds and both datasets are retained. R token support and projected CN are summaries, not complete learned representations. These results can motivate a hypothesis, but no conditional information or causal independence from R/DSR has been established. Independent seeds and a new train-derived holdout are needed before a method claim.']
    (TASK/'ERROR_AND_INFORMATION_ANALYSIS.md').write_text('\n'.join(lines)+'\n',encoding='utf8')

if __name__=='__main__':analyze()
