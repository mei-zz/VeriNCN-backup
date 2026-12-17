import torch,glob
base='/home/zhoulihui/DCDLP_MAIN/result/PAPER_FINAL_EXPERIMENTS/runtime/dsr32/training/FINAL/citeseer/seed_0'
import os
print('arms',os.listdir(base)[:20])
for arm in ['D_CONTEXT','B0','B3']:
    p=f'{base}/{arm}/final.pt'
    if not os.path.exists(p): print('missing',arm); continue
    d=torch.load(p,map_location='cpu',weights_only=False)
    print(arm,list(d.keys()))
    pr=d.get('predictor',{})
    ks=[k for k in pr if 'head' in k]
    print(' headkeys',ks)
    for k in ks[:6]:
        v=pr[k]
        print('  ',k,tuple(v.shape),float(v.abs().mean()))
