import numpy as np, os
R='/home/ubuntu/research/PAPER_INNOVATION_SNAPSHOT-2/experiments/resp_hn_runs'
def ranks(a):
    o=np.argsort(-a,axis=1,kind='stable'); r=np.empty_like(o); np.put_along_axis(r,o,np.arange(a.shape[1])[None,:],axis=1); return r+1
def mrr(p,n): return float((1/(1+(n<p[:,None]).sum(1))).mean())
for ds in ['citeseer']:
    for pool in ['random','A_10_6_4','B_5_5_10','D_random2hop']:
        a=np.load(os.path.join(R,'%s/M0_mix/seed0/scores.npz'%ds)); b=np.load(os.path.join(R,'%s/MIX_HN_M0_mixhn/seed0/scores.npz'%ds))
        if pool=='random': ap,an,bp,bn=a['test_random_pos'],a['test_random_neg'],b['test_random_pos'],b['test_random_neg']
        else: ap,an,bp,bn=a['test_mix_%s_pos'%pool],a['test_mix_%s_neg'%pool],b['test_mix_%s_pos'%pool],b['test_mix_%s_neg'%pool]
        ap,an,bp,bn=[x.astype(float) for x in (ap,an,bp,bn)]
        ra_p=ranks(np.c_[ap,an])[:,0]; ra_n=ranks(np.c_[ap,an])[:,1:]; rb_p=ranks(np.c_[bp,bn])[:,0]; rb_n=ranks(np.c_[bp,bn])[:,1:]
        for al in [0,.25,.5,.75,1]:
            print(ds,pool,al,round(mrr(al*ra_p+(1-al)*rb_p, al*ra_n+(1-al)*rb_n),4),flush=True)
