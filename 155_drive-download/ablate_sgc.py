"""Structural Group Calibration: global bucket offsets, regression, shrinkage."""
import os,json,numpy as np,scipy.sparse as sp
from sklearn.linear_model import Ridge
HERE=os.path.dirname(os.path.abspath(__file__)); SNAP=os.path.dirname(HERE); DATA=os.path.join(SNAP,'DATASETS','citation'); RUNS=os.path.join(HERE,'resp_hn_runs')
def load(ds):
    z=np.load(os.path.join(DATA,ds+'.npz')); return {k:z[k] for k in ('x','train','valid_pos','valid_neg')}
def graph(ds):
    a=load(ds); n=len(a['x']); tr=np.asarray(a['train']); g=sp.csr_matrix((np.ones(2*len(tr),np.float32),(np.r_[tr[:,0],tr[:,1]],np.r_[tr[:,1],tr[:,0]])),shape=(n,n)); g.sum_duplicates(); g.data[:]=1; g.sort_indices(); deg=np.asarray(g.sum(1)).ravel(); return a,(g@g).tocsr(),deg
def vals(M,p):
    p=np.asarray(p).reshape(-1,2); return np.asarray(M[p[:,0],p[:,1]]).ravel().astype(np.float64)
def metrics(pos,neg):
    ranks=1+(neg>pos[:,None]).sum(1)+0.5*(neg==pos[:,None]).sum(1); return float((1/ranks).mean())
def bucket(cn): return np.minimum(np.asarray(cn,dtype=int),2)
def fit_offsets(scores,cn,deg):
    b=bucket(cn); offs={}
    for k in [0,1,2]:
        m=b==k; offs[k]=float(scores[m].mean()) if m.any() else 0.0
    X=np.column_stack((np.log1p(cn),np.log1p(deg),np.ones_like(cn)))
    # add bucket one-hot
    X=np.column_stack((X,(b==0),(b==1),(b==2)))
    reg=Ridge(alpha=1.0).fit(X,scores); return offs,reg,X
def apply(offset,reg,X,cn):
    b=bucket(cn); pred=reg.predict(X); out=np.empty_like(X[:,0])
    # global offsets are what we use; regression pred is an alternative
    return pred
def cv_static(pos,neg,cp,cn,degp,degn,folds=5,mode='global',alpha=0.0):
    q,k=neg.shape; pp=pos.copy(); nn=neg.copy(); fold=np.arange(q)%folds
    for f in range(folds):
        tr=np.where(fold!=f)[0]; te=np.where(fold==f)[0]
        # gather calibration scores/structures
        sc=[]; cc=[]; dd=[]
        for i in tr:
            s=np.r_[pos[i],neg[i]]; c=np.r_[cp[i],cn[i]]; d=np.r_[degp[i],degn[i]]
            sc.append(s); cc.append(c); dd.append(d)
        sc=np.concatenate(sc); cc=np.concatenate(cc); dd=np.concatenate(dd)
        offs,reg,X=fit_offsets(sc,cc,dd)
        for i in te:
            s=np.r_[pos[i],neg[i]]; c=np.r_[cp[i],cn[i]]; d=np.r_[degp[i],degn[i]]; b=bucket(c)
            # local bucket mean
            loc={kk:(float(s[b==kk].mean()) if (b==kk).any() else 0.0) for kk in [0,1,2]}
            if mode=='global':
                for kk in [0,1,2]: s[b==kk]=s[b==kk]-offs[kk]
            elif mode=='shrink':
                for kk in [0,1,2]: s[b==kk]=s[b==kk]-(alpha*offs[kk]+(1-alpha)*loc[kk])
            elif mode=='reg':
                Xt=np.column_stack((np.log1p(c),np.log1p(d),np.ones_like(c),(b==0),(b==1),(b==2)))
                s=s-reg.predict(Xt)
            pp[i]=s[0]; nn[i]=s[1:]
    return metrics(pp,nn)
out=[]
for ds in ['citeseer','cora']:
    a,CN,deg=graph(ds); vp=np.asarray(a['valid_pos']).reshape(-1,2); cp=vals(CN,vp); dp=deg[vp[:,0]]+deg[vp[:,1]]
    for arm in ['M0','RAW_SET']:
        for pool in ['A_10_6_4','D_random2hop']:
            rows=[]
            for seed in [0,1,2,3,4]:
                pth=os.path.join(RUNS,ds,arm+'_mix','seed%d'%seed,'scores.npz')
                if not os.path.exists(pth): continue
                z=np.load(pth); pos=z['mix_%s_pos'%pool].astype(np.float64); neg=z['mix_%s_neg'%pool].astype(np.float64)
                npairs=np.load(os.path.join(HERE,'mix_pool_%s_%s.npz'%(ds,pool)),allow_pickle=True)['negative'].reshape(-1,2); cn=vals(CN,npairs).reshape(len(vp),20); dn=deg[npairs[:,0]]+deg[npairs[:,1]]; dn=dn.reshape(len(vp),20)
                r={'raw':metrics(pos,neg)}
                for mode in ['global','reg']:
                    r[mode]=cv_static(pos,neg,cp,cn,dp,dn,mode=mode)
                for al in [0.25,0.5,0.75]:
                    r['shrink%0.2f'%al]=cv_static(pos,neg,cp,cn,dp,dn,mode='shrink',alpha=al)
                rows.append(r)
            if rows:
                agg={k:float(np.mean([r[k] for r in rows])) for k in rows[0]}; out.append(dict(dataset=ds,arm=arm,pool=pool,n=len(rows),mrr=agg)); print(ds,arm,pool,'n',len(rows),' '.join('%s %.4f'%(k,v) for k,v in agg.items()))
json.dump(out,open(os.path.join(HERE,'SGC_ABLATIONS.json'),'w'),indent=2)
