"""Same-checkpoint switches for every UGSI interaction branch and target conditioner."""
import argparse
from pathlib import Path
import numpy as np
import torch
import pyarrow.parquet as pq
from run_ugsi import UGSIHead, adjacency, correction, host, link_metrics


def audit(root, ds, seed, arm):
    cache=torch.load(root/f"{ds}_s{seed}.pt",map_location="cpu",weights_only=False)
    run=root/f"{ds}_{arm}_s{seed}"
    device=torch.device("cuda")
    x,train=cache["x"].to(device),cache["train"].to(device)
    query=torch.cat((cache["valid"]["edge"],cache["valid"]["edge_neg"])).to(device)
    y=np.arange(len(query))<len(cache["valid"]["edge"])
    candidate=tuple(v.to(device) for v in cache["candidates"])
    c=cache["calibration"]
    encoder,base=host(cache["cfg"],x,cache["checkpoint"])
    head=UGSIHead(cache["cfg"]["dim"]).to(device)
    checkpoint=torch.load(run/"best.ckpt",map_location=device,weights_only=False)
    for module,weight in zip((encoder,base,head),checkpoint["models"]):
        module.load_state_dict(weight)
        module.eval()
    full=adjacency(train,len(x))
    h=encoder(x,full)
    saved=pq.read_table(run/"per_edge_val.parquet")
    old=saved["base_logit"].to_numpy()
    def apply(mode=arm,readout_context=True,affinity_context=True):
        hooks=[]
        zero=lambda mod,args:(torch.zeros_like(args[0]),)
        if not readout_context:hooks.append(head.condition.register_forward_pre_hook(zero))
        if not affinity_context:hooks.append(head.rel.register_forward_pre_hook(zero))
        try:
            return correction(head,h,query,candidate,(c["center"],c["temperature"]),mode,True)
        finally:
            for handle in hooks:handle.remove()
    add,diag=apply()
    score=old+add.cpu().numpy()
    np.testing.assert_allclose(score,saved["logit"].to_numpy(),atol=1e-5,rtol=0)
    print(f"\n## {ds} seed {seed} · {arm}")
    print("\n| 同一检查点开关 | Hits@20 | Hits@50 | Hits@100 | AP | AUC |")
    print("|---|---:|---:|---:|---:|---:|")
    rows=[("全部启用",score),("关闭新增残差",old)]
    for i,k in enumerate(("LL","LH","HH")):
        rows.append(("移除 "+k,score-diag["contribution"][:,i]*
                     (candidate[3].sum(1).cpu().numpy()>=2)))
    mode="rel_no_u" if arm=="rel" else "no_u"
    rows.append(("关闭不确定性类型化",old+apply(mode)[0].cpu().numpy()))
    rows.append(("关闭目标条件读出",old+apply(readout_context=False)[0].cpu().numpy()))
    if arm=="rel":
        rows.append(("关闭目标条件对相容性",old+apply(affinity_context=False)[0].cpu().numpy()))
    for name,s in rows:
        m=link_metrics(s,y)
        print("| "+name+" | "+" | ".join(f"{100*m[k]:.3f}" for k in ("hits20","hits50","hits100","ap","auc"))+" |")


@torch.no_grad()
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--runs",type=Path,default=Path("research/runs/ugsi_01"))
    args=p.parse_args()
    torch.set_num_threads(2)
    print("# UGSI-01 同检查点开关审计")
    print("\n固定模型权重、候选、分割和基础 logit。逐边复算完整路径误差 ≤1e−5。")
    for ds,seed in (("Cora",1),("Pubmed",0)):
        for arm in ("lite","rel"):
            audit(args.runs,ds,seed,arm)


if __name__=="__main__":
    main()

