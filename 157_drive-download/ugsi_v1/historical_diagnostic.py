"""Read historical validation records without modifying checkpoints."""
import csv,json
from pathlib import Path
from collections import defaultdict
import numpy as np

ROOT=Path("/home/collaborator/jsc_ncn_v2/runs/formal_40_v1")

def rows(run,name):
    with (run/name).open() as f:
        return list(csv.DictReader(f))

def report(ds,seed):
    dirs=[ROOT/f"{ds}_{a}_s{seed}" for a in ("B0","B2","B3")]
    if not all((d/"summary.json").exists() for d in dirs):
        print(f"\n{ds} seed {seed} incomplete at snapshot.")
        return
    h=[json.loads((d/"data_split_hashes.json").read_text()) for d in dirs]
    assert h[0]==h[1]==h[2]
    arrays=[rows(d,"per_edge_val.csv") for d in dirs]
    identity=[(r["edge_id_hash"],r["y_true"]) for r in arrays[0]]
    assert all([(r["edge_id_hash"],r["y_true"]) for r in arr]==identity for arr in arrays)
    y=np.array([int(x["y_true"]) for x in arrays[0]],dtype=bool)
    scores=[np.array([float(r["new_logit"]) for r in arr]) for arr in arrays]
    uncertainty=defaultdict(list)
    for r in rows(dirs[0],"per_candidate_val_sample.csv"):
        p=float(r["base_p"])
        assert 0<=p<=1
        uncertainty[r["edge_id_hash"]].append(p*(1-p))
    u=np.array([np.mean(uncertainty[k]) if k in uncertainty else np.nan for k,_ in identity])
    cn=np.array([int(r["cn_count"]) for r in arrays[0]])
    d=np.array([max(int(r["degree_u"]),int(r["degree_v"])) for r in arrays[0]])
    print(f"\n## {ds} · seed {seed}\n")
    print("| K | B2 新增/丢失 | B3 新增/丢失 | 两者新增交集 / 并集 | B0/B2/B3 负例阈值 | B3 仅换正分 / 仅换负阈值 Δpp |")
    print("|---:|---:|---:|---:|---|---:|")
    for k in (20,50,100):
        t=[np.partition(s[~y],-k)[-k] for s in scores]
        a,b,c=[s[y]>j for s,j in zip(scores,t)]
        g2=b&~a;g3=c&~a
        pos_only=(np.mean(scores[2][y]>t[0])-a.mean())*100
        neg_only=(np.mean(scores[0][y]>t[2])-a.mean())*100
        print(f"| {k} | {g2.sum()}/{(a&~b).sum()} | {g3.sum()}/{(a&~c).sum()} | "
              f"{(g2&g3).sum()}/{(g2|g3).sum()} | "+"/".join(f"{j:.3f}" for j in t)+
              f" | {pos_only:+.2f}/{neg_only:+.2f} |")
    t=[np.partition(s[~y],-100)[-100] for s in scores]
    hits=[s>j for s,j in zip(scores,t)]
    quantiles=np.nanquantile(u[y],[1/3,2/3])
    print("\n| Hits@100 正边组 | 正例数 | B2 Δpp | B3 Δpp | B3 丢失/新增 |")
    print("|---|---:|---:|---:|---:|")
    for label,mask in (("CN=0",cn==0),("CN=1",cn==1),("CN≥2",cn>=2),("最大端点度≤5",d<=5),
                       ("最大端点度>5",d>5),("历史原始方差低",u<=quantiles[0]),
                       ("历史原始方差中",(u>quantiles[0])&(u<=quantiles[1])),("历史原始方差高",u>quantiles[1])):
        sub=y&mask
        if not sub.any():continue
        a,b,c=[z[sub] for z in hits]
        print(f"| {label} | {sub.sum()} | {100*(b.mean()-a.mean()):+.2f} | "
              f"{100*(c.mean()-a.mean()):+.2f} | {(a&~c).sum()}/{(c&~a).sum()} |")
    vals=[json.loads((d/"summary.json").read_text())["val"] for d in dirs]
    print("\nAP（B0 / B2 / B3） "+"/".join(f"{100*r['ap']:.3f}" for r in vals)+"。")
    print("原始候选方差正例采样覆盖 "+str((np.isfinite(u)&y).sum())+" / "+str(y.sum())+"。")

print("# B2/B3 历史配对诊断")
print("\n逐边匹配原划分和相同正负池。样本改善按每个模型自己的全局负例阈值计算。")
print("仅换正分或负阈值是探索性分解。不同模型 logit 标度未必一致，两项也不应直接相加。")
print("不确定性分组只使用 B0 逐边采样中的 pre-alpha 方差，属于原始概率代理。")
print("候选交互级因果归因需要固定候选与检查点后单独干预，不能从这些日志推断。")
for ds in ("Cora","Pubmed"):
    for seed in range(3):
        report(ds,seed)

