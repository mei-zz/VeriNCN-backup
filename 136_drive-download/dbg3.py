import torch,os
base='/home/zhoulihui/DCDLP_MAIN/result/PAPER_FINAL_EXPERIMENTS/runtime/dsr32/training/FINAL/citeseer/seed_0'
for arm in ['B0','B3','D3','D4','D5','R3']:
    p=f'{base}/{arm}/final.pt'
    if not os.path.exists(p): continue
    d=torch.load(p,map_location='cpu',weights_only=False)
    pr=d['pred']
    ks=list(pr.keys())
    print(arm,'nkeys',len(ks),'sample',ks[:6],'...',[k for k in ks if 'head' in k or 'seq' in k][:6])
    for k in ks:
        if pr[k].numel()<=100 and pr[k].dim()>0 and 'running' not in k and 'num_batches' not in k:
            print('   ',k,tuple(pr[k].shape),round(float(pr[k].abs().mean()),4))
