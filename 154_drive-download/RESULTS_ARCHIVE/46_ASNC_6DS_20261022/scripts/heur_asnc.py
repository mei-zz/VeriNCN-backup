import os, json, numpy as np
from ablate_final_6ds import DSETS, graph, vals, pq
from heur_all6 import graph_all
from asnc_auto import asnc_auto
HERE=os.path.dirname(os.path.abspath(__file__))
out=[]
for ds in DSETS:
    a,CN,AA,RA=graph_all(ds); vp=np.asarray(a['valid_pos']).reshape(-1,2); cp=vals(CN,vp)
    for arm,mat in [('CN',CN),('AA',AA),('RA',RA)]:
        for pool in ['A_10_6_4','B_5_5_10','D_random2hop']:
            p=os.path.join(HERE,'mix_pool_%s_%s.npz'%(ds,pool))
            if not os.path.exists(p): continue
            npairs=np.load(p,allow_pickle=True)['negative'].reshape(-1,2)
            pos=vals(mat,vp); neg=vals(mat,npairs).reshape(len(vp),20); cn=vals(CN,npairs).reshape(len(vp),20)
            m,ph,app,votes=asnc_auto(pos,neg,cp,cn)
            out.append(dict(dataset=ds,arm=arm,pool=pool,raw=pq(pos,neg),asnc=m,pool_phard=ph,applied=app,votes=votes))
            print('%-15s %-2s %-12s raw %.4f auto %.4f app %.2f votes %s'%(ds,arm,pool,pq(pos,neg)['mrr'],m['mrr'],app,votes),flush=True)
json.dump(out,open(os.path.join(HERE,'HEUR_ASNC.json'),'w'),indent=2)
