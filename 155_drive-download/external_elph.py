"""Score ELPH checkpoints on random/hard/mixed pools (inference only)."""
import glob,gzip,json,os,sys,time
from pathlib import Path
from types import SimpleNamespace
import numpy as np, torch
HERE=Path(__file__).resolve().parent; SNAP=HERE.parent; DATA=SNAP/'DATASETS/citation'; OUT=HERE/'external_runs'; WORK=Path('/home/ubuntu/research/DCDLP_WORK'); OFFICIAL=WORK/'PAPER_BUDDY_BASELINE_20261018/third_party/BUDDY_official'
sys.path.insert(0,str(OFFICIAL))
from src.models.elph import ELPH
import src.hashing as hashing
hashing.tqdm=lambda x,*a,**kw:x
torch.set_num_threads(4); DEV='cuda'
def load(ds):
 z=np.load(DATA/(ds+'.npz')); return {k:z[k] for k in ('x','train','valid_pos','valid_neg')}
def canonical(p): return np.sort(np.asarray(p,dtype=np.int64).reshape(-1,2),axis=1)
class Graph:
 def __init__(self,a):
  self.n=len(a['x']); tr=np.unique(canonical(a['train']),axis=0); self.train=torch.as_tensor(tr,device=DEV); self.keys=self.train[:,0]*self.n+self.train[:,1]; loops=torch.arange(self.n,device=DEV).repeat(2,1); self.edges=torch.cat((self.train.T,self.train.flip(1).T,loops),1); self.x=torch.as_tensor(a['x'],dtype=torch.float32,device=DEV)
def logits(model,features,hashes,cards,pairs):
 pairs=torch.sort(pairs,dim=1).values; sf=model.elph_hashes.get_subgraph_features(pairs,hashes,cards).float(); return model.predictor(sf,features[pairs]).view(-1)
def metrics(pos,neg):
 r=1+(neg>pos[:,None]).sum(1)+0.5*(neg==pos[:,None]).sum(1); return dict(mrr=float((1/r).mean()))
def score_all(model,g,pairs):
 pairs=torch.as_tensor(canonical(pairs),dtype=torch.long,device=DEV); out=[]
 with torch.no_grad():
  features,hashes,cards=model(g.x,g.edges); cards=cards.cuda()
  for st in range(0,len(pairs),4096): out.append(logits(model,features,hashes,cards,pairs[st:st+4096]).cpu().numpy())
 return np.concatenate(out)
def run(ds,seed):
 ck_path=WORK/'ELPH_CKPT'/('%s_seed%d.pt.gz'%(ds,seed)); 
 if not ck_path.exists(): print('NO CKPT',ck_path); return
 with gzip.open(ck_path,'rb') as f: ck=torch.load(f,map_location='cpu',weights_only=False)
 c=SimpleNamespace(**ck['config']); a=load(ds); g=Graph(a); model=ELPH(c,g.x.shape[1]).to(DEV); model.load_state_dict(ck['model']); model.eval()
 t=time.time(); res=dict(dataset=ds,seed=seed)
 rp=score_all(model,g,a['valid_pos']); rn=score_all(model,g,a['valid_neg'].reshape(-1,2)).reshape(len(a['valid_pos']),20); res['random']=metrics(rp,rn); payload=dict(random_pos=rp,random_neg=rn)
 hp_path=HERE/('hard_pool_%s.npz'%ds)
 if hp_path.exists():
  z=np.load(hp_path,allow_pickle=True); hp=score_all(model,g,z['positive']); hn=score_all(model,g,z['negative'].reshape(-1,2)).reshape(len(z['positive']),20); res['hard']=metrics(hp,hn); payload.update(hard_pos=hp,hard_neg=hn)
 for path in sorted(glob.glob(str(HERE/('mix_pool_%s_*.npz'%ds)))):
  name=os.path.basename(path).replace('mix_pool_%s_'%ds,'').replace('.npz',''); z=np.load(path,allow_pickle=True); mp=score_all(model,g,z['positive']); mn=score_all(model,g,z['negative'].reshape(-1,2)).reshape(len(z['positive']),20); res.setdefault('mix',{})[name]=metrics(mp,mn); payload['mix_%s_pos'%name]=mp; payload['mix_%s_neg'%name]=mn
 d=OUT/ds/'ELPH'/('seed%d'%seed); d.mkdir(parents=True,exist_ok=True); np.savez_compressed(d/'scores.npz',**payload); (d/'result.json').write_text(json.dumps(res,indent=2)); print('ELPH_RESULT',ds,seed,res,'%.1fs'%(time.time()-t))
if __name__=='__main__':
 import argparse; ap=argparse.ArgumentParser(); ap.add_argument('--ds',required=True); ap.add_argument('--seed',type=int,default=0); z=ap.parse_args(); run(z.ds,z.seed)
