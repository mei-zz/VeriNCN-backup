import importlib.util,sys,json,gzip
from pathlib import Path
import numpy as np
import torch
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));s=importlib.util.spec_from_file_location('resume_resp43',HERE/'runner.py');r=importlib.util.module_from_spec(s);sys.modules[s.name]=r;s.loader.exec_module(r)
model,pred,opt,data,tr,scope,initial,a=r.build(0,'RESP_SET');del opt
with gzip.open(HERE/'results/RESP_SET/seed0/epoch100.pt.gz','rb') as f:z=torch.load(f,map_location='cpu',weights_only=False)
model.load_state_dict(z['model'],strict=True);pred.load_state_dict(z['predictor'],strict=True);model.eval();pred.eval()
with torch.no_grad():
 h=model(data.x,data.adj_t);edge=torch.as_tensor(np.array(a['valid_pos'][:17]),device='cuda').T;score=pred(h,data.adj_t,edge);assert score.numel()==17 and score.shape==(17,1),score.shape
with np.load(HERE/'analysis_20261022/corrected_validation_v1/RESP_SET/seed0/validation_epoch100.npz') as saved:error=float(np.max(np.abs(score.flatten().cpu().numpy()-saved['positive'][:17])))
assert error<5e-5,error
out=dict(state='PASS',candidate_count=17,output_shape=list(score.shape),max_score_error=error,checkpoint_unchanged=True,new_training=False,test_opened=False)
r.write(HERE/'reports/RESUME_EVALUATION_PREFLIGHT.json',out);print(json.dumps(out),flush=True)
