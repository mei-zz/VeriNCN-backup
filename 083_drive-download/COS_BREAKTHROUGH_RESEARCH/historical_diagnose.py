"""Existing five-epoch predictions only; exploratory diagnosis before new results."""
import json
from pathlib import Path
import numpy as np
from diagnose import rank
TASK=Path(__file__).resolve().parent;ROOT=TASK.parent

def analyze():
    allrows={};lines=['# Historical COS error diagnosis','','Existing 5epoch validation, all three seeds; exploratory, not independent confirmation. Difficulty defined by baseline predictions naturally limits improvement among rank1 examples. No labels are used in feature/control design.','']
    for ds in ('cora','pubmed'):
        with np.load(ROOT/'HYPERGRAPH_RESEARCH/PBD_V30B/sealed_inputs'/f'{ds}.npz') as z:pos=z['valid_pos'];n=len(z['x'])
        p=np.sort(pos,1);pk=p[:,0]*n+p[:,1]
        with np.load(ROOT/'POSITIVE_SIGNAL_INNOVATION/runtime/features'/ds/'valid.npz') as z:
            ix=np.searchsorted(z['keys'],pk);cos=z['raw'][ix,0]
        with np.load(ROOT/'result/PAPER_FINAL_EXPERIMENTS/runtime/dsr32/router_features/FINAL'/ds/'valid_context_raw.npz') as z:
            ix=np.searchsorted(z['keys'],pk);cn=z['cn'][ix];tok=z['token_count'][ix]
        rr=[]
        for s in range(3):
            folder=ROOT/'POSITIVE_SIGNAL_INNOVATION/runtime/training'/ds/f'seed_{s}'
            with np.load(folder/'M3/validation_scores.npz') as z:mr=rank(z['positive'],z['negative'])
            with np.load(folder/'COS/validation_scores.npz') as z:cr=rank(z['positive'],z['negative'])
            delta=1/cr-1/mr
            for arm,ranks in [('M3',mr),('COS',cr)]:
                ref=json.loads((folder/arm/'result.json').read_text());assert abs(np.mean(1/ranks)-ref['validation']['mrr'])<1e-7
            groups={'all':np.ones(len(mr),bool),'rank1':mr==1,'rank2to5':(mr>1)&(mr<=5),'rank_above5':mr>5,'CN_zero':cn==0,'CN_nonzero':cn>0,'R_zero':tok==0,'R_nonzero':tok>0,'COS_zero':cos==0,'COS_positive':cos>0}
            row={'seed':s,'groups':{}}
            for name,mask in groups.items():
                row['groups'][name]={'n':int(mask.sum()),'delta_mrr':float(delta[mask].mean()) if mask.any() else None,'improved':int((cr[mask]<mr[mask]).sum()),'worsened':int((cr[mask]>mr[mask]).sum())}
            rr.append(row)
        allrows[ds]=rr
        lines+=['## '+ds,'','| Seed | Group | N | ΔMRR | Improved | Worsened |','|---|---|---:|---:|---:|---:|']
        for r in rr:
            for name,z in r['groups'].items():lines.append(f"| {r['seed']} | {name} | {z['n']} | {z['delta_mrr']} | {z['improved']} | {z['worsened']} |")
    (TASK/'runtime/HISTORICAL_ERROR_ANALYSIS.json').write_text(json.dumps(allrows,indent=2),encoding='utf8')
    (TASK/'HISTORICAL_ERROR_ANALYSIS.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
    print(json.dumps({ds:{g:[r['groups'][g]['delta_mrr'] for r in rs] for g in ('rank2to5','CN_zero','CN_nonzero','COS_zero','COS_positive')} for ds,rs in allrows.items()}))

if __name__=='__main__':analyze()
