import numpy as np, glob, os
from sklearn.metrics import roc_auc_score, average_precision_score
from ogb.linkproppred import Evaluator
base='/home/ubuntu2/DCDLP_RESP/L3_RESP_SET_COLLAB100_20261021/results'
for f in sorted(glob.glob(base+'/*/seed0/validation_epoch20.npz')):
    print('\nFILE',f,round(os.path.getsize(f)/2**20,3),'MiB',flush=True)
    z=np.load(f);ps=np.asarray(z['positive']).ravel();ns=np.asarray(z['negative']).ravel()
    print(' shapes',ps.shape,ns.shape,'finite',np.isfinite(ps).all(),np.isfinite(ns).all(),flush=True)
    for name,x in [('pos',ps),('neg',ns)]:
        q=np.quantile(x,[0,.01,.1,.5,.9,.99,1]);print(' ',name,'mean',round(float(x.mean()),4),'std',round(float(x.std()),4),'q',[round(float(v),4) for v in q],flush=True)
    ev=Evaluator(name='ogbl-collab');out={}
    for k in [10,50,100]:
        ev.K=k;out['hits%d'%k]=float(ev.eval(dict(y_pred_pos=ps,y_pred_neg=ns))['hits@%d'%k])
    y=np.r_[np.ones(len(ps)),np.zeros(len(ns))];s=np.r_[ps,ns]
    print(' metrics',out,'auc',round(float(roc_auc_score(y,s)),6),'ap',round(float(average_precision_score(y,s)),6),flush=True)
    # top-negative vs positive quantiles
    print(' top neg 50',np.sort(ns)[-50:][:5],'pos q90/q99',np.quantile(ps,[.9,.99]),flush=True)
