import numpy as np, glob, json, os, sys
from sklearn.metrics import roc_auc_score, average_precision_score
from ogb.linkproppred import Evaluator
base='/home/ubuntu2/DCDLP_RESP/L3_RESP_SET_COLLAB100_20261021'
for f in sorted(glob.glob(base+'/results/*/seed*/validation_epoch20.npz')):
    print('\nFILE',f,os.path.getsize(f)/2**20,'MiB',flush=True)
    z=np.load(f)
    for k in z.files:print(' ',k,z[k].shape,z[k].dtype,flush=True)
    ps=np.asarray(z['positive']).ravel();ns=np.asarray(z['negative']).ravel()
    print(' sizes',ps.size,ns.size,'finite',np.isfinite(ps).all(),np.isfinite(ns).all(),flush=True)
    if ps.size>1e6 or ns.size>1e6:
        print(' SKIP_METRICS_TOO_LARGE',flush=True);continue
    ev=Evaluator(name='ogbl-collab');out={}
    for k in [10,20,50,100]:
        ev.K=k;out['hits%d'%k]=float(ev.eval(dict(y_pred_pos=ps,y_pred_neg=ns))['hits@%d'%k])
    y=np.r_[np.ones(len(ps)),np.zeros(len(ns))];s=np.r_[ps,ns]
    out.update(auc=float(roc_auc_score(y,s)),ap=float(average_precision_score(y,s)),ce=float((np.logaddexp(0,s)-y*s).mean()))
    print(' METRICS',json.dumps(out),flush=True)
