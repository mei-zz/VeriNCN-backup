"""One-shot test rank fusion of uniform and mixed-negative hosts (alpha=0.5)."""
import os, json, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); RUNS=os.path.join(HERE,'resp_hn_runs')
def ranks(a):
    o=np.argsort(-a,axis=1,kind='stable'); r=np.empty_like(o); np.put_along_axis(r,o,np.arange(a.shape[1])[None,:],axis=1); return r+1
def mrr(p,n): return float((1/(1+(n<p[:,None]).sum(1))).mean())
out=[]
for ds in ['citeseer','cora','pubmed']:
    for pool in ['random','A_10_6_4','B_5_5_10','D_random2hop']:
        vals={'M0':[],'MIX':[],'FUSE':[]}
        for seed in [0,1,2]:
            a=np.load(os.path.join(RUNS,ds,'M0_mix','seed%d'%seed,'scores.npz')); b=np.load(os.path.join(RUNS,ds,'MIX_HN_M0_mixhn','seed%d'%seed,'scores.npz'))
            key='test_random' if pool=='random' else 'test_mix_%s'%pool
            ap,an=a[key+'_pos'],a[key+'_neg']; bp,bn=b[key+'_pos'],b[key+'_neg']
            ap,an,bp,bn=[x.astype(float) for x in (ap,an,bp,bn)]
            ra=ranks(np.c_[ap,an]); rb=ranks(np.c_[bp,bn])
            vals['M0'].append(mrr(ra[:,0],ra[:,1:])); vals['MIX'].append(mrr(rb[:,0],rb[:,1:])); vals['FUSE'].append(mrr(.5*ra[:,0]+.5*rb[:,0],.5*ra[:,1:]+.5*rb[:,1:]))
        if vals['M0']:
            rec={k:float(np.mean(v)) for k,v in vals.items()}; rec.update(dataset=ds,pool=pool,n=len(vals['M0']))
            out.append(rec); print(ds,pool,'n',rec['n'],'M0 %.4f MIX %.4f FUSE %.4f'%(rec['M0'],rec['MIX'],rec['FUSE']),flush=True)
json.dump(out,open(os.path.join(HERE,'FUSION_TEST.json'),'w'),indent=2)
