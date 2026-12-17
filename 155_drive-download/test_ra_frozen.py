"""One-shot test with a parameter-free RA host, calibration frozen on validation.

No test label is used for fitting or selecting the transform.  Validation
positives/negatives select the mode and the references; the transform is then
applied to test candidates.
"""
import os, json, numpy as np, scipy.sparse as sp
from ablate_final_6ds import vals, pq, diversity, buckets
from asnc_auto import asnc_auto, neg_refs, apply_t
HERE=os.path.dirname(os.path.abspath(__file__)); DATA=os.path.join(os.path.dirname(HERE),'DATASETS','citation')
DSETS=['citeseer','cora','pubmed','coauthor_physics','ogbl_collab']
POOLS=['random','A_10_6_4','B_5_5_10','D_random2hop']
def load(ds):
    z=np.load(os.path.join(DATA,ds+'.npz'))
    tr=np.asarray(z['train']); vp=np.asarray(z['valid_pos']).reshape(-1,2)
    if 'test_pos' in z.files: tp=np.asarray(z['test_pos']).reshape(-1,2); tn=np.asarray(z['test_neg']).reshape(-1,20,2)
    else:
        t=np.load(os.path.join(DATA,'test_%s.npz'%ds)); tp=np.asarray(t['test_pos']).reshape(-1,2); tn=np.asarray(t['test_neg']).reshape(-1,20,2)
    n=int(max(tr.max(),vp.max(),tp.max(),tn.max()))+1
    return tr,vp,tp,tn,n
def ra_scores(tr,n,pairs):
    g=sp.csr_matrix((np.ones(2*len(tr),np.float32),(np.r_[tr[:,0],tr[:,1]],np.r_[tr[:,1],tr[:,0]])),shape=(n,n)); g.sum_duplicates(); g.data[:]=1; g.sort_indices()
    deg=np.asarray(g.sum(1)).ravel(); inv=np.where(deg>0,1/np.maximum(deg,1),0); RA=(g@sp.diags(inv)@g).tocsr()
    return vals(RA,pairs)
def main():
    out=[]
    for ds in DSETS:
        tr,vp,tp,tn,n=load(ds)
        g=sp.csr_matrix((np.ones(2*len(tr),np.float32),(np.r_[tr[:,0],tr[:,1]],np.r_[tr[:,1],tr[:,0]])),shape=(n,n)); g.sum_duplicates(); g.data[:]=1; g.sort_indices(); CN=(g@g).tocsr()
        cp=vals(CN,vp)
        for pool in POOLS:
            if pool=='random':
                vneg=np.asarray(np.load(os.path.join(DATA,ds+'.npz'))['valid_neg']).reshape(-1,20,2) if 'valid_neg' in np.load(os.path.join(DATA,ds+'.npz')).files else None
                # load valid_neg uniformly (avoid repeated loads)
                vz=np.load(os.path.join(DATA,ds+'.npz')); vneg=np.asarray(vz['valid_neg']).reshape(-1,20,2)
                vpos=vp; tpos=tp; tneg=tn
                cnv=vals(CN,vneg.reshape(-1,2)).reshape(len(vp),20); cnt=vals(CN,tneg.reshape(-1,2)).reshape(len(tp),20)
            else:
                vpth=os.path.join(HERE,'mix_pool_%s_%s.npz'%(ds,pool)); tpth=os.path.join(HERE,'test_mix_pool_%s_%s.npz'%(ds,pool))
                if not (os.path.exists(vpth) and os.path.exists(tpth)): continue
                vz=np.load(vpth); tz=np.load(tpth); vneg=vz['negative'].reshape(-1,20,2); tpos=tz['positive'].reshape(-1,2); tneg=tz['negative'].reshape(-1,20,2)
                vpos=vp; cnv=vals(CN,vneg.reshape(-1,2)).reshape(len(vp),20); cnt=vals(CN,tneg.reshape(-1,2)).reshape(len(tp),20)
            rv=ra_scores(tr,n,vpos); rvn=ra_scores(tr,n,vneg.reshape(-1,2)).reshape(len(vp),20)
            rt=ra_scores(tr,n,tpos); rtn=ra_scores(tr,n,tneg.reshape(-1,2)).reshape(len(tp),20); ct=vals(CN,tpos)
            raw=pq(rt,rtn); m,ph,app,votes=asnc_auto(rv,rvn,cp,cnv)
            if app==0 or ph<.25:
                cal=raw; mode=None
            else:
                mode='cdf' if votes['cdf']>=votes['mean'] else 'mean'
                refs=neg_refs(rvn,cnv,np.arange(len(vp)),mode)
                pp=rt.copy(); nn=rtn.copy()
                for i in range(len(tp)):
                    c=np.r_[ct[i],cnt[i]]
                    if diversity(c)<.2: continue
                    s=np.r_[rt[i],rtn[i]]; u=apply_t(s,buckets(c),refs,mode); pp[i]=u[0]; nn[i]=u[1:]
                cal=pq(pp,nn)
            out.append(dict(dataset=ds,pool=pool,host='RA',mode=mode,raw=raw,cal=cal,applied=app,pool_phard=ph,
                            votes=votes,delta=cal['mrr']-raw['mrr']))
            print('%-17s %-12s mode %-4s raw %.4f test %.4f d %+.4f app %.2f ph %.2f'%(ds,pool,str(mode),raw['mrr'],cal['mrr'],cal['mrr']-raw['mrr'],app,ph),flush=True)
    json.dump(out,open(os.path.join(HERE,'TEST_RA_FROZEN.json'),'w'),indent=2)
if __name__=='__main__': main()
