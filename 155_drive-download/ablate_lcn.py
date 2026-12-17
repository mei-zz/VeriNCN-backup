"""Mechanism ablations: local vs static group offsets, mean/median/z/rank/LOO."""
import os, json, numpy as np, scipy.sparse as sp
HERE=os.path.dirname(os.path.abspath(__file__)); SNAP=os.path.dirname(HERE); DATA=os.path.join(SNAP,'DATASETS','citation'); RUNS=os.path.join(HERE,'resp_hn_runs')
def load(ds):
    z=np.load(os.path.join(DATA,ds+'.npz')); return {k:z[k] for k in ('x','train','valid_pos','valid_neg')}
def graph(ds):
    a=load(ds); n=len(a['x']); tr=np.asarray(a['train']); g=sp.csr_matrix((np.ones(2*len(tr),np.float32),(np.r_[tr[:,0],tr[:,1]],np.r_[tr[:,1],tr[:,0]])),shape=(n,n)); g.sum_duplicates(); g.data[:]=1; g.sort_indices(); return a,(g@g).tocsr()
def vals(M,p):
    p=np.asarray(p).reshape(-1,2); return np.asarray(M[p[:,0],p[:,1]]).ravel().astype(np.float64)
def metrics(pos,neg):
    ranks=1+(neg>pos[:,None]).sum(1)+0.5*(neg==pos[:,None]).sum(1); s=np.r_[pos,neg.ravel()].astype(np.float64); y=np.r_[np.ones(len(pos)),np.zeros(neg.size)]; o=np.argsort(s); sl=y[o][::-1]; tp=np.cumsum(sl); ap=float((tp/np.arange(1,len(s)+1)*sl).sum()/y.sum()); srt=np.argsort(s); rk=np.empty(len(s)); rk[srt]=np.arange(1,len(s)+1); auc=float((rk[y==1].sum()-len(pos)*(len(pos)+1)/2)/(len(pos)*neg.size)); return dict(mrr=float((1/ranks).mean()),ap=ap,auc=auc)
def local(pos,neg,cp,cn,mode,lam_mode):
    q,k=neg.shape; pp=pos.copy(); nn=neg.copy()
    for i in range(q):
        s=np.r_[pos[i],neg[i]]; c=np.r_[cp[i],cn[i]]; counts=[int(((c>=2) if b==2 else (c==b)).sum()) for b in [0,1,2]]; d=1-max(counts)/len(c); lam=(d if lam_mode=='d' else 1.0)
        if lam<1e-8: continue
        for b in [0,1,2]:
            m=(c>=2) if b==2 else (c==b)
            if m.sum()<2: continue
            x=s[m]; mu=x.mean(); med=np.median(x); sd=x.std()+1e-8
            if mode=='mean': y=x-lam*mu
            elif mode=='median': y=x-lam*med
            elif mode=='z': y=(x-mu)/sd*lam + x*(1-lam)
            elif mode=='rank':
                o=np.argsort(x); r=np.empty(len(x)); r[o]=np.arange(len(x)); y=r/max(len(x)-1,1)*lam + x*(1-lam)
            elif mode=='loo':
                y=x-lam*(x.sum()-x)/(len(x)-1) if len(x)>1 else x
            else: y=x
            s[m]=y
        pp[i]=s[0]; nn[i]=s[1:]
    return pp,nn
def static_fit(pos,neg,cp,cn,zscore=False):
    # returns per-bucket global offsets fitted on all queries (no labels)
    vals_by={0:[],1:[],2:[]}
    for i in range(len(pos)):
        s=np.r_[pos[i],neg[i]]; c=np.r_[cp[i],cn[i]]
        if zscore: s=(s-s.mean())/(s.std()+1e-8)
        for b in [0,1,2]:
            m=(c>=2) if b==2 else (c==b); vals_by[b].extend(s[m].tolist())
    return {b:(float(np.mean(v)) if v else 0.0) for b,v in vals_by.items()}

def static_cv(pos,neg,cp,cn,zscore=False):
    q,k=neg.shape; pp=pos.copy(); nn=neg.copy(); fold=np.arange(q)%2
    for f in [0,1]:
        vals_by={0:[],1:[],2:[]}
        for i in np.where(fold!=f)[0]:
            s=np.r_[pos[i],neg[i]]; c=np.r_[cp[i],cn[i]]
            if zscore: s=(s-s.mean())/(s.std()+1e-8)
            for b in [0,1,2]:
                m=(c>=2) if b==2 else (c==b); vals_by[b].extend(s[m].tolist())
        offs={b:(float(np.mean(v)) if v else 0.0) for b,v in vals_by.items()}
        for i in np.where(fold==f)[0]:
            s=np.r_[pos[i],neg[i]]; c=np.r_[cp[i],cn[i]]
            if zscore: s=(s-s.mean())/(s.std()+1e-8)
            for b in [0,1,2]:
                m=(c>=2) if b==2 else (c==b); s[m]=s[m]-offs[b]
            pp[i]=s[0]; nn[i]=s[1:]
    return pp,nn

def apply_static(pos,neg,cp,cn,offs,zscore=False):
    q,k=neg.shape; pp=pos.copy(); nn=neg.copy()
    for i in range(q):
        s=np.r_[pos[i],neg[i]]; c=np.r_[cp[i],cn[i]]
        if zscore: s=(s-s.mean())/(s.std()+1e-8)
        for b in [0,1,2]:
            m=(c>=2) if b==2 else (c==b); s[m]=s[m]-offs[b]
        pp[i]=s[0]; nn[i]=s[1:]
    return pp,nn
out=[]
for ds in ['citeseer','cora']:
    a,CN=graph(ds); vp=np.asarray(a['valid_pos']).reshape(-1,2); cp=vals(CN,vp)
    for arm,seeds in [('M0',[0,1,2,3,4]),('RAW_SET',[0,1,2,3,4])]:
        for pool in ['A_10_6_4','D_random2hop']:
            rows=[]
            for seed in seeds:
                pth=os.path.join(RUNS,ds,arm+'_mix','seed%d'%seed,'scores.npz')
                if not os.path.exists(pth): continue
                z=np.load(pth); pos=z['mix_%s_pos'%pool].astype(np.float64); neg=z['mix_%s_neg'%pool].astype(np.float64); npairs=np.load(os.path.join(HERE,'mix_pool_%s_%s.npz'%(ds,pool)),allow_pickle=True)['negative'].reshape(-1,2); cn=vals(CN,npairs).reshape(len(vp),20)
                raw=metrics(pos,neg); r={'seed':seed,'raw':raw}
                for mode,lam in [('mean','d'),('mean','1'),('median','d'),('z','d'),('rank','d'),('loo','d')]:
                    pp,nn=local(pos,neg,cp,cn,mode,lam); r[mode+'_'+lam]=metrics(pp,nn)
                offs=static_fit(pos,neg,cp,cn,False); pp,nn=apply_static(pos,neg,cp,cn,offs,False); r['static_insample']=metrics(pp,nn)
                offs=static_fit(pos,neg,cp,cn,True); pp,nn=apply_static(pos,neg,cp,cn,offs,True); r['static_z_insample']=metrics(pp,nn)
                pp,nn=static_cv(pos,neg,cp,cn,False); r['static_cv']=metrics(pp,nn)
                pp,nn=static_cv(pos,neg,cp,cn,True); r['static_z_cv']=metrics(pp,nn)
                rows.append(r)
            if rows:
                agg={k:float(np.mean([r[k]['mrr'] for r in rows])) for k in rows[0] if k!='seed'}
                out.append(dict(dataset=ds,arm=arm,pool=pool,n=len(rows),mrr=agg))
                print(ds,arm,pool,'n',len(rows),' '.join('%s %.4f'%(k,v) for k,v in agg.items()))
json.dump(out,open(os.path.join(HERE,'LCN_ABLATIONS.json'),'w'),indent=2)
