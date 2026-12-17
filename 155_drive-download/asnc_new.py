import os, json, numpy as np
from ablate_final_6ds import graph, vals, pq
from asnc_auto import asnc_auto
HERE=os.path.dirname(os.path.abspath(__file__)); EXT=os.path.join(HERE,'external_runs')
out=[]
for ds in ['coauthor_physics','ogbl_collab']:
    a,CN=graph(ds); cp=vals(CN,np.asarray(a['valid_pos']).reshape(-1,2)); vp=len(cp)
    for pool in ['random','A_10_6_4','B_5_5_10','C_15_3_2','D_random2hop','E_7_7_6']:
        if pool=='random':
            npairs=np.asarray(a['valid_neg']).reshape(-1,2)
        else:
            p=os.path.join(HERE,'mix_pool_%s_%s.npz'%(ds,pool))
            if not os.path.exists(p): continue
            npairs=np.load(p,allow_pickle=True)['negative'].reshape(-1,2)
        cn=vals(CN,npairs).reshape(vp,20); rows=[]
        for seed in [0,1,2]:
            sp=os.path.join(EXT,ds,'GCN_DOT','seed%d'%seed,'scores.npz')
            if not os.path.exists(sp): continue
            z=np.load(sp)
            if pool=='random': pos,neg=z.get('random_pos'),z.get('random_neg')
            else: pos,neg=z.get('mix_%s_pos'%pool),z.get('mix_%s_neg'%pool)
            if pos is None: continue
            pos=pos.astype(float); neg=neg.astype(float)
            m,ph,ap,votes=asnc_auto(pos,neg,cp,cn); rows.append(dict(seed=seed,raw=pq(pos,neg),asnc=m,pool_phard=ph,applied=ap,votes=votes))
        if rows:
            out.append(dict(dataset=ds,arm='GCN_DOT',pool=pool,rows=rows))
            print(ds,pool,'n',len(rows),'raw %.4f auto %.4f app %.2f'%(np.mean([r['raw']['mrr'] for r in rows]),np.mean([r['asnc']['mrr'] for r in rows]),np.mean([r['applied'] for r in rows])),flush=True)
json.dump(out,open(os.path.join(HERE,'ASNC_NEW.json'),'w'),indent=2)
