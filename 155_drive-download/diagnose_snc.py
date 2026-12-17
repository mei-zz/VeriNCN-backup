"""SNC diagnostics: gate margins, per-query AP/AUC, duplicates, false-negative construction."""
import os,json,numpy as np,scipy.sparse as sp
HERE=os.path.dirname(os.path.abspath(__file__)); SNAP=os.path.dirname(HERE); DATA=os.path.join(SNAP,'DATASETS','citation'); RUNS=os.path.join(HERE,'resp_hn_runs')
def load(ds):
    z=np.load(os.path.join(DATA,ds+'.npz')); return {k:z[k] for k in ('x','train','valid_pos','valid_neg')}
def graph(ds):
    a=load(ds); n=len(a['x']); tr=np.asarray(a['train']); g=sp.csr_matrix((np.ones(2*len(tr),np.float32),(np.r_[tr[:,0],tr[:,1]],np.r_[tr[:,1],tr[:,0]])),shape=(n,n)); g.sum_duplicates(); g.data[:]=1; g.sort_indices(); return a,(g@g).tocsr()
def vals(M,p):
    p=np.asarray(p).reshape(-1,2); return np.asarray(M[p[:,0],p[:,1]]).ravel().astype(np.float64)
def per_query(pos,neg):
    q,k=neg.shape; mrr=[]; ap=[]; auc=[]
    for i in range(q):
        s=np.r_[pos[i],neg[i]]; y=np.r_[1,np.zeros(k)]
        r=1+(neg[i]>pos[i]).sum()+0.5*(neg[i]==pos[i]).sum(); mrr.append(1/r)
        # AP with ties: sort desc, average precision; ties treated as same threshold
        o=np.argsort(-s); yy=y[o]; tp=np.cumsum(yy); prec=tp/np.arange(1,k+2); ap.append(float((prec*yy).sum()/1.0))
        # AUC with ties
        posv=pos[i]; negv=neg[i]; auc.append(float(((negv<posv).sum()+0.5*(negv==posv).sum())/k))
    return dict(mrr=float(np.mean(mrr)),ap=float(np.mean(ap)),auc=float(np.mean(auc)))
def dup_rate(neg):
    q,k,_=neg.shape; within=[]; cross=set(); total=0
    for i in range(q):
        keys=[min(a,b)*10**9+max(a,b) for a,b in neg[i]]
        within.append(1-len(set(keys))/len(keys));
    return float(np.mean(within))
out={}
for ds in ['citeseer','cora','pubmed','amazon_photo','coauthor_cs','amazon_computers']:
    try: a,CN=graph(ds)
    except Exception as e: print('load err',ds,e); continue
    vp=np.asarray(a['valid_pos']).reshape(-1,2); cp=vals(CN,vp)
    # random pool
    vn=np.asarray(a['valid_neg']).reshape(-1,2); cnr=vals(CN,vn).reshape(len(vp),20)
    def dvals(cn):
        dsx=[]
        for i in range(len(cn)):
            c=cn[i]; counts=[int(((c>=2) if b==2 else (c==b)).sum()) for b in [0,1,2]]; dsx.append(1-max(counts)/len(c))
        return np.array(dsx)
    out[ds]={'random_d':dict(min=float(dvals(cnr).min()),p50=float(np.median(dvals(cnr))),max=float(dvals(cnr).max()),touched=float((dvals(cnr)>=.2).mean())),'pools':{}}
    for pool in ['A_10_6_4','D_random2hop']:
        pth=os.path.join(HERE,'mix_pool_%s_%s.npz'%(ds,pool))
        if not os.path.exists(pth): continue
        z=np.load(pth,allow_pickle=True); negp=z['negative'].reshape(-1,2); cn=vals(CN,negp).reshape(len(vp),20); dv=dvals(cn)
        out[ds]['pools'][pool]=dict(d=dict(min=float(dv.min()),p50=float(np.median(dv)),max=float(dv.max()),touched=float((dv>=.2).mean())),dup_within=dup_rate(z['negative']))
    print(ds,out[ds])
json.dump(out,open(os.path.join(HERE,'SNC_DIAGNOSTICS.json'),'w'),indent=2)
