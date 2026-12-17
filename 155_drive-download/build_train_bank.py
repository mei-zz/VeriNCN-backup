import os, json, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); DATA=os.path.join(os.path.dirname(HERE),'DATASETS','citation')
import sys
ds=sys.argv[1] if len(sys.argv)>1 else 'pubmed'; z=np.load(os.path.join(DATA,ds+'.npz')); tr=np.asarray(z['train']); N=len(tr)
banks=[]
for pool in ['A_10_6_4','B_5_5_10','D_random2hop','E_7_7_6']:
    p=os.path.join(HERE,'mix_pool_%s_%s.npz'%(ds,pool))
    if os.path.exists(p): banks.append(np.load(p,allow_pickle=True)['negative'].reshape(-1,2))
bank=np.concatenate(banks,0); print('bank',bank.shape,flush=True)
rng=np.random.RandomState(20261022); pick=rng.randint(len(bank),size=(N,20)); neg=bank[pick]
np.savez_compressed(os.path.join(HERE,'mix_train_pool_%s.npz'%ds),positive=tr,negative=neg,bucket=np.zeros((N,20),np.int64),meta=json.dumps(dict(dataset=ds,source='eval_mix_bank',pool_sizes=[len(b) for b in banks])))
print('saved',neg.shape,flush=True)
