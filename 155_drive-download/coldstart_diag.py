"""Cold-start degree-bucket diagnostic on test splits."""
import os, json, numpy as np, scipy.sparse as sp
HERE=os.path.dirname(os.path.abspath(__file__)); DATA=os.path.join(os.path.dirname(HERE),'DATASETS','citation'); RUNS=os.path.join(HERE,'resp_hn_runs')
def load(ds):
    z=np.load(os.path.join(DATA,ds+'.npz')); tr=np.asarray(z['train'])
    if 'test_pos' in z.files: tp=np.asarray(z['test_pos']).reshape(-1,2); tn=np.asarray(z['test_neg']).reshape(-1,20,2)
    else:
        t=np.load(os.path.join(DATA,'test_%s.npz'%ds)); tp=np.asarray(t['test_pos']).reshape(-1,2); tn=np.asarray(t['test_neg']).reshape(-1,20,2)
    n=int(max(tr.max(),tp.max(),tn.max()))+1
    return tr,tp,tn,n
def mrr(p,n): return float((1/(1+(n<p[:,None]).sum(1)+0.5*(n==p[:,None]).sum(1))).mean())
out=[]
for ds in ['citeseer','cora','pubmed','coauthor_physics','ogbl_collab']:
    tr,tp,tn,n=load(ds); g=sp.csr_matrix((np.ones(2*len(tr),np.float32),(np.r_[tr[:,0],tr[:,1]],np.r_[tr[:,1],tr[:,0]])),shape=(n,n)); g.sum_duplicates(); g.data[:]=1; deg=np.asarray(g.sum(1)).ravel(); CN=(g@g).tocsr(); inv=np.where(deg>1,1/np.log(np.maximum(deg,2)),0); AA=(g@sp.diags(inv)@g).tocsr(); invd=np.where(deg>0,1/np.maximum(deg,1),0); RA=(g@sp.diags(invd)@g).tocsr()
    def vals(M,pairs):
        pairs=np.asarray(pairs).reshape(-1,2); return np.asarray(M[pairs[:,0],pairs[:,1]]).ravel().astype(float)
    cp=deg[tp[:,0]]; cp=np.minimum(cp,deg[tp[:,1]]); buckets=np.digitize(cp,[1,3,6,21])
    methods={'CN':(vals(CN,tp),vals(CN,tn).reshape(len(tp),20)),'AA':(vals(AA,tp),vals(AA,tn).reshape(len(tp),20)),'RA':(vals(RA,tp),vals(RA,tn).reshape(len(tp),20))}
    for arm,sub in [('M0','M0_mix'),('DMNA50','MIX_HN_M0_anneal50')]:
        ps=sorted([p for p in os.listdir(os.path.join(RUNS,ds,sub)) if p.startswith('seed')]) if os.path.isdir(os.path.join(RUNS,ds,sub)) else []
        pos=[];neg=[]
        for sdir in ps:
            spth=os.path.join(RUNS,ds,sub,sdir,'scores.npz')
            if not os.path.exists(spth): continue
            zz=np.load(spth)
            if 'test_random_pos' in zz.files: pos.append(zz['test_random_pos']); neg.append(zz['test_random_neg'])
        if pos: methods[arm]=(np.mean(pos,0),np.mean(neg,0))
    row={'dataset':ds,'n_test':len(tp),'bucket_counts':np.bincount(buckets,minlength=5).tolist(),'methods':{}}
    for name,(p,nn) in methods.items():
        bm=[]
        for b in range(5):
            m=buckets==b
            bm.append(round(mrr(p[m],nn[m]),4) if m.sum() else None)
        row['methods'][name]=bm
        print(ds,name,'n',len(tp),'buckets',row['bucket_counts'],'MRR',bm,flush=True)
    out.append(row)
json.dump(out,open(os.path.join(HERE,'COLDSTART_DIAG.json'),'w'),indent=2)
