import json
from pathlib import Path
import numpy as np
HERE=Path('/home/ubuntu2/DCDLP_RESP/L3_RESP_SET_COLLAB100_20261021')
PARENT=HERE.parent/'PAPER_OGBL_COLLAB_20261019'
SHM=Path('/dev/shm/RESP_SET_COLLAB_20261021')
def keys(p,n):
    p=np.asarray(p).reshape(-1,2);return np.minimum(p[:,0],p[:,1]).astype(np.int64)*n+np.maximum(p[:,0],p[:,1]).astype(np.int64)
a={k:np.load(PARENT/'cache'/(k+'.npy'),mmap_mode='r') for k in ['x','train']}
n=len(a['x']);allkeys=np.load(PARENT/'cache/keys.npy',mmap_mode='r');off=np.load(SHM/'offset.npy');values=np.load(SHM/'events.npy',mmap_mode='r')
norms=json.loads((HERE/'cache/norms.json').read_text())
for seed in range(3):
    neg=np.load(PARENT/'cache'/('negative_seed%d.npy'%seed),mmap_mode='r')
    kk=np.concatenate((keys(a['train'],n),keys(neg,n)));ix=np.searchsorted(allkeys,kk);assert np.array_equal(allkeys[ix],kk);freq=np.bincount(ix,minlength=len(allkeys)).astype(np.int64)
    sums=np.zeros(8,np.float64);sq=np.zeros(8,np.float64);den=0
    for st in range(0,len(allkeys),32768):
        end=min(st+32768,len(allkeys));lens=np.diff(off[st:end+1]);cnt=int(off[end]-off[st])
        if not cnt:continue
        evv=np.asarray(values[int(off[st]):int(off[end])],dtype=np.float64);w=np.repeat(freq[st:end],lens).astype(np.float64);mix=evv[:,[0,1,6,7,2,3,4,5]]
        sums+=np.sum(mix*w[:,None],axis=0);sq+=np.sum(mix*mix*w[:,None],axis=0);den+=float(w.sum())
    assert den>0
    mu=sums/den;sd=np.maximum(np.sqrt(np.maximum(sq/den-mu*mu,0)),1e-8);norms[str(seed)]['MIX_SET']=dict(mean=mu.tolist(),std=sd.tolist(),fit='train positive and paired fixed train negative occurrences only')
    print('seed',seed,'done',den,flush=True)
tmp=HERE/'cache/norms.json.tmp';tmp.write_text(json.dumps(norms,indent=2));tmp.replace(HERE/'cache/norms.json');print('WROTE',HERE/'cache/norms.json')
