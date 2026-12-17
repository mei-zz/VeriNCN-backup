"""Paired v2 synthetic-mask NLL on identical raw/calibrated candidates."""
import argparse
import json
from pathlib import Path
import sys
import torch

ROOT=Path('/home/collaborator/jsc_ncn_v2')
sys.path.insert(0,str(ROOT))
from calibration_probe import fit, view
from run_jsc import build, load
from jsc_model import permute_legal, recovery_terms


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    torch.set_num_threads(2)
    device=torch.device('cuda')
    data={}
    for ds in ('Cora','Pubmed'):
        run=ROOT/'runs/formal_40_v1'/f'{ds}_B6_s0'
        cfg=json.loads((run/'config.json').read_text())
        ck=json.loads((run/'summary.json').read_text())['best_checkpoint']
        x,train,_,_,_=load(cfg,device)
        models=build(cfg,x)
        state=torch.load(run/ck,map_location=device,weights_only=False)
        for m,w in zip(models,state['model']):
            m.load_state_dict(w)
            m.eval()
        ids=torch.randperm(len(train),generator=torch.Generator().manual_seed(593013)).to(device)
        n=min(512,len(ids)//2)
        mask=.15
        slope,bias=fit([view(x,train,ids[:n],models,99_000_000+s,mask,'independent') for s in range(3)])
        rows=[]
        for i,pattern in enumerate(('independent','fixed','degree')):
            raw,z,valid,amp=view(x,train,ids[n:2*n],models,99_000_010+i,mask,pattern)
            nobs=valid.sum()
            for label,p in [('raw',raw),('calibrated',(slope*raw.logit()+bias).sigmoid().clamp(1e-6,1-1e-6))]:
                valid=valid.bool()
                delta=torch.minimum(p,1-p)*amp
                null=permute_legal(delta,p,valid)
                joint,ind=recovery_terms(p,p+delta,p-delta,z,valid)
                shuffle,_=recovery_terms(p,p+null,p-null,z,valid)
                rows.append(dict(pattern=pattern,scope=label,positive=int((z*valid).sum()),n=int(nobs),
                                 joint=float(joint.sum()/nobs),independent=float(ind.sum()/nobs),
                                 shuffle=float(shuffle.sum()/nobs),
                                 changed_fraction=float((delta[valid]!=null[valid]).double().mean())))
        data[ds]=dict(checkpoint=ck,slope=slope,bias=bias,rows=rows)
    with a.out.open('x') as f:json.dump(data,f,indent=2)
    print(a.out)


if __name__=='__main__':
    main()

