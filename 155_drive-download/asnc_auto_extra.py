import os, json, numpy as np
from ablate_final_6ds import graph, vals
from asnc_auto import asnc_auto
from ablate_final_6ds import pq
HERE=os.path.dirname(os.path.abspath(__file__)); RUNS=os.path.join(HERE,'resp_hn_runs')
out=[]
for ds in ['citeseer','cora','pubmed']:
    a,CN=graph(ds); cp=vals(CN,np.asarray(a['valid_pos']).reshape(-1,2))
    for arm,sub,seeds in [('RAW_SET','RAW_SET_mix',[0,1,2,3,4]),('RESP_SET','RESP_SET_mix',[0,1,2])]:
        d=os.path.join(RUNS,ds,sub)
        if not os.path.isdir(d): continue
        for pool in ['A_10_6_4','D_random2hop']:
            p=os.path.join(HERE,'mix_pool_%s_%s.npz'%(ds,pool)); cn=vals(CN,np.load(p,allow_pickle=True)['negative'].reshape(-1,2)).reshape(len(cp),20)
            rows=[]
            for seed in seeds:
                sp=os.path.join(d,'seed%d'%seed,'scores.npz')
                if not os.path.exists(sp): continue
                z=np.load(sp); pos=z['mix_%s_pos'%pool].astype(float); neg=z['mix_%s_neg'%pool].astype(float)
                m,ph,ap,votes=asnc_auto(pos,neg,cp,cn); rows.append(dict(seed=seed,raw=pq(pos,neg),asnc=m,applied=ap,votes=votes,pool_phard=ph))
            out.append(dict(dataset=ds,arm=arm,pool=pool,rows=rows))
            print(ds,arm,pool,'raw %.4f auto %.4f app %.2f'%(np.mean([r['raw']['mrr'] for r in rows]),np.mean([r['asnc']['mrr'] for r in rows]),np.mean([r['applied'] for r in rows])),flush=True)
json.dump(out,open(os.path.join(HERE,'ASNC_EXTRA_HOSTS.json'),'w'),indent=2)
