"""Validation-only repair of a saved broadcasted inference output. No training/test."""
import sys,json,time,gzip,hashlib,types,importlib.util
from pathlib import Path
import numpy as np
import torch
HERE=Path(__file__).resolve().parent
TASK=HERE.parent
ROOT=TASK.parent
sys.path.insert(0,str(TASK))
spec=importlib.util.spec_from_file_location('resp43_frozen',TASK/'runner.py')
r=importlib.util.module_from_spec(spec);sys.modules[spec.name]=r;spec.loader.exec_module(r)
OUT=HERE/'corrected_validation_v1';OUT.mkdir(exist_ok=True)

def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(8*2**20),b''):h.update(b)
 return h.hexdigest()

def recover(z,n):
 z=np.asarray(z);assert z.ndim==1
 if len(z)==n:return z.copy(),'original_shape_valid'
 expected=sum(min(1024,n-st)**2 for st in range(0,n,1024));assert len(z)==expected,(len(z),n,expected)
 result=[];pos=0
 for st in range(0,n,1024):
  b=min(1024,n-st);result.append(z[pos:pos+b*b].reshape(b,b).diagonal().copy());pos+=b*b
 assert pos==len(z)
 return np.concatenate(result),'recovered_exact_batch_diagonal'

def correct_forward(self,x,adj,edge,*args,**kw):
 base=self.old(x,adj,edge,*args,**kw)
 assert base.numel()==edge.shape[1],(base.shape,edge.shape)
 if self.response is None:return base
 delta=self.response(self.bank.batch(edge));assert delta.numel()==base.numel()
 result=base+delta.reshape(base.shape);assert result.shape==base.shape
 return result

def main():
 source=[];results=[]
 for arm in ['M0','RESP_SET']:
  orig=TASK/'results'/arm/'seed0';data=json.loads((orig/'result.json').read_text());dest=OUT/arm/'seed0';dest.mkdir(parents=True,exist_ok=True);curves={}
  for ep in [20,50,100]:
   p=orig/f'validation_epoch{ep}.npz'
   with np.load(p) as a:
    ps,pm=recover(a['positive'],60084);ns,nm=recover(a['negative'],100000)
    shapes={k:list(a[k].shape) for k in a.files}
   np.savez_compressed(dest/f'validation_epoch{ep}.npz',positive=ps,negative=ns)
   curves[str(ep)]=r.c.metrics(ps,ns)
   source.append(dict(arm=arm,seed=0,epoch=ep,path=str(p),bytes=p.stat().st_size,sha256=sha(p),original_shapes=shapes,repair_positive=pm,repair_negative=nm,corrected_positive=len(ps),corrected_negative=len(ns)))
  corrected=dict(data);corrected['validation']=curves;corrected['evaluation_repair']='RESP_SET forward incorrectly broadcast (B,1)+(B,) to (B,B). Correct predictions recovered from each saved batch diagonal; model replay audit follows. M0 shapes already correct.';corrected['test_opened']=False
  r.write(dest/'result.json',corrected);results.append(corrected)
 r.write(HERE/'ORIGINAL_EVALUATION_MANIFEST.json',source)
 # Verify recovered RESP_SET final predictions against full validation replay of the unchanged final checkpoint.
 model,pred,opt,data,tr,scope,initial,a=r.build(0,'RESP_SET');del opt
 with gzip.open(TASK/'results/RESP_SET/seed0/epoch100.pt.gz','rb') as f:checkpoint=torch.load(f,map_location='cpu',weights_only=False)
 model.load_state_dict(checkpoint['model'],strict=True);pred.load_state_dict(checkpoint['predictor'],strict=True);pred.forward=types.MethodType(correct_forward,pred)
 replay=HERE/'checkpoint_replay';replay.mkdir(exist_ok=True);metrics,seconds=r.c.eval_ncnc(model,pred,data,a,replay,100)
 with np.load(replay/'validation_epoch100.npz') as z,np.load(OUT/'RESP_SET/seed0/validation_epoch100.npz') as saved:
  error={k:float(np.max(np.abs(z[k]-saved[k]))) for k in ['positive','negative']};assert len(z['positive'])==60084 and len(z['negative'])==100000;assert max(error.values())<5e-5,error
  stored_metrics=r.c.metrics(saved['positive'],saved['negative']);replayed_metrics=r.c.metrics(z['positive'],z['negative']);metric_difference={k:replayed_metrics[k]-stored_metrics[k] for k in stored_metrics};assert all(metric_difference[k]==0 for k in ['hits10','hits20','hits50','hits100']);assert max(abs(v) for k,v in metric_difference.items() if k!='ce')<1e-6
 audit=dict(state='PASS',validation_only=True,new_training=False,test_opened=False,checkpoint_unchanged=True,checkpoint_sha256=sha(TASK/'results/RESP_SET/seed0/epoch100.pt.gz'),replay_max_absolute_error=error,replay_metric_difference=metric_difference,replay_seconds=seconds,metrics=metrics,completed_fits=2,planned_fits=9,remaining_fits=7,raw_set_available=False)
 r.write(HERE/'REPLAY_AUDIT.json',audit);r.write(HERE/'CORRECTED_RESULTS.json',dict(results=results,source=source,audit=audit));print(json.dumps(audit),flush=True)

if __name__=='__main__':main()
