import torch,os
base='/home/zhoulihui/DCDLP_MAIN/result/PAPER_FINAL_EXPERIMENTS/runtime/dsr32/training/FINAL/citeseer/seed_0'
for arm in sorted(os.listdir(base)):
    p=f'{base}/{arm}/final.pt'
    if not os.path.exists(p): continue
    d=torch.load(p,map_location='cpu',weights_only=False)
    pr=d['pred']
    heads=[k for k in pr if k.startswith('head')]
    if heads:
        print('ARM',arm,heads,[ (k,tuple(pr[k].shape),round(float(pr[k].abs().mean()),4)) for k in heads])
