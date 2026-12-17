"""Multi-resolution SNC: average CN2/CN3/CN4 CDF percentiles."""
import os,json,numpy as np,scipy.sparse as sp
HERE=os.path.dirname(os.path.abspath(__file__)); SNAP=os.path.dirname(HERE); DATA=os.path.join(SNAP,'DATASETS','citation'); RUNS=os.path.join(HERE,'resp_hn_runs')
def load(ds):
    z=np.load(os.path.join(DATA,ds+'.npz')); return {k:z[k] for k in ('x','train','valid_pos','valid_neg')}
def graph(ds):
    a=load(ds); n=len(a['x']); tr=np.asarray(a['train']); g=sp.csr_matrix((np.ones(2*len(tr),np.float32),(np.r_[tr[:,0],tr[:,1]],np.r_[tr[:,1],tr[:,0]])),shape=(n,n)); g.sum_duplicates(); g.data[:]=1; g.sort_indices(); return a,(g@g).tocsr()
def vals(M,p):
    p=np.asarray(p).reshape(-1,2); return np.asarray(M[p[:,0],p[:,1]]).ravel().astype(np.float64)
def metric(pos,neg):
    r=1+(neg>pos[:,None]).sum(1)+0.5*(neg==pos[:,None]).sum(1); return float((1/r).mean())
def cell(cn,mode): return (cn>=1).astype(int) if mode==2 else np.minimum(cn.astype(int),mode-1)
def cdf_u(s,c,ref):
    u=np.empty_like(s,dtype=np.float64)
    for k in np.unique(c):
        arr=ref.get(k); x=s[c==k]
        if arr is None or len(arr)==0: u[c==k]=x; continue
        lo=np.searchsorted(arr,x,'left'); hi=np.searchsorted(arr,x,'right'); u[c==k]=(lo+hi)/2/len(arr)
    return u
def cv(pos,neg,cp,cn,modes,tau=.2,folds=5):
    q,k=neg.shape; pp=pos.copy(); nn=neg.copy(); fold=np.arange(q)%folds
    for f in range(folds):
        tr=np.where(fold!=f)[0]; te=np.where(fold==f)[0]
        sc=[]; ccs={m:[] for m in modes}
        for i in tr:
            s=np.r_[pos[i],neg[i]]; c=np.r_[cp[i],cn[i]]; sc.append(s)
            for m in modes: ccs[m].append(cell(c,m))
        sc=np.concatenate(sc); refs={m:{k:np.sort(sc[np.concatenate(ccs[m])==k]) for k in np.unique(np.concatenate(ccs[m]))} for m in modes}
        for i in te:
            s=np.r_[pos[i],neg[i]]; c=np.r_[cp[i],cn[i]]; counts=[int(((c>=2) if b==2 else (c==b)).sum()) for b in [0,1,2]]; d=1-max(counts)/len(c)
            if d<tau: pp[i]=s[0]; nn[i]=s[1:]; continue
            us=[cdf_u(s,cell(c,m),refs[m]) for m in modes]; u=np.mean(us,axis=0)
            pp[i]=u[0]; nn[i]=u[1:]
    return metric(pp,nn)
out=[]
for ds in ['citeseer','cora']:
    a,CN=graph(ds); vp=np.asarray(a['valid_pos']).reshape(-1,2); cp=vals(CN,vp)
    for arm in ['M0','RAW_SET']:
        for pool in ['A_10_6_4','D_random2hop']:
            rows=[]
            for seed in [0,1,2,3,4]:
                pth=os.path.join(RUNS,ds,arm+'_mix','seed%d'%seed,'scores.npz')
                if not os.path.exists(pth): continue
                z=np.load(pth); pos=z['mix_%s_pos'%pool].astype(np.float64); neg=z['mix_%s_neg'%pool].astype(np.float64); npairs=np.load(os.path.join(HERE,'mix_pool_%s_%s.npz'%(ds,pool)),allow_pickle=True)['negative'].reshape(-1,2); cn=vals(CN,npairs).reshape(len(vp),20)
                r={'raw':metric(pos,neg)}
                for modes in [[2],[3],[4],[2,3],[2,3,4]]:
                    r['+'.join(map(str,modes))]=cv(pos,neg,cp,cn,modes)
                rows.append(r)
            if rows:
                agg={k:float(np.mean([x[k] for x in rows])) for k in rows[0]}; out.append(dict(dataset=ds,arm=arm,pool=pool,n=len(rows),mrr=agg)); print(ds,arm,pool,' '.join('%s %.4f'%(k,v) for k,v in agg.items()))
json.dump(out,open(os.path.join(HERE,'SNC_ENSEMBLE_ABLATIONS.json'),'w'),indent=2)
