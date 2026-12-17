import os,sys,importlib.util
sys.path.insert(0,'/home/zhoulihui/DCDLP_MAIN/SOC_ATTRIBUTION100_20261020')
import torch,numpy as np
sp=importlib.util.spec_from_file_location('rp','/home/zhoulihui/DCDLP_MAIN/SOC_ATTRIBUTION100_20261020/runner.py')
c=importlib.util.module_from_spec(sp);sys.modules['rp']=c;sp.loader.exec_module(c)
model,old,oldopt,data,tr,scope,a,stores,ev,audit,batch,ref=c.make('citeseer',0,'NO_SOC')
print('head0',old.head[0].weight.abs().mean().item(),'head2',old.head[2].weight.abs().mean().item(),'bias',old.head[2].bias.abs().mean().item())
print('values', None if not hasattr(old,'values') else (old.values.shape, float(old.values.abs().mean())))
e=torch.tensor(a['train'][:64].T,device='cuda')
d=old.delta(e)
print('delta',float(d.abs().mean()),float(d.std()),float(d.min()),float(d.max()))
print('alpha',old.base.alpha if hasattr(old.base,'alpha') else 'na')
