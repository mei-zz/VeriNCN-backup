"""Snapshot available UGSI validation, calibration, and failure cases."""
from pathlib import Path
import json
import numpy as np
import pyarrow.parquet as pq
from sklearn.metrics import roc_auc_score

root=Path("research/runs/ugsi_01")
arms=("ncnc","mlp","b2","b3","concat","lite","no_u","shuffle","drop_lh","p_rank","rel","rel_no_u","rel_shuffle")


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


print("# UGSI-01 验证快照\n")
print(f"已完成 {len(list(root.glob('*/summary.json')))}/26。该快照只使用验证与训练内诊断。")
for ds,seed in (("Cora",1),("Pubmed",0)):
    p={k:root/f"{ds}_{k}_s{seed}" for k in arms}
    completed={k:read(run/"summary.json") for k,run in p.items() if (run/"summary.json").exists()}
    configs=[read(p[k]/"config.json") for k in completed]
    if configs:
        assert len({c["cache_sha"] for c in configs})==1
    print(f"\n## {ds} seed {seed}\n")
    if not completed:
        print("尚无完成项。")
        continue
    print("| 臂 | Hits@20 | Hits@50 | Hits@100 | AP | ROC-AUC | pAUC FPR≤1% | 最后轮 Hits@100 | 参数 | 训练秒 | 推理边/s（缓存） | 峰值 MiB |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    tables={k:pq.read_table(p[k]/"per_edge_val.parquet").to_pydict() for k in completed}
    idkeys=("u","v","label")
    ref=next(iter(tables.values()))
    for d in tables.values():
        assert all(d[key]==ref[key] for key in idkeys)
    y=np.array(ref["label"],dtype=bool)
    for k,d in completed.items():
        m=d["val"]
        pauc=roc_auc_score(y,tables[k]["logit"],max_fpr=.01)
        fields=[m["hits20"],m["hits50"],m["hits100"],m["ap"],m["auc"],pauc,d["last"]["hits100"]]
        print("| "+k+" | "+" | ".join(f"{v*100:.3f}" for v in fields)+
              f" | {d['parameters']:,} | {d['wall_train']:.2f} | {d['edges_per_second_cached']:.0f} | {d['peak_mib']:.1f} |")
    print(f"\n共享候选准备 {next(iter(completed.values()))['prepare_seconds_shared']:.2f} 秒，含校准和两轮训练候选。缓存推理吞吐不含候选提取。")
    cp=root/f"{ds}_s{seed}.calibration.json"
    if cp.exists():
        print("\n训练内未用于校准拟合的视图。")
        print("\n| 遮蔽 | 正例比例 | Brier 原始→校准 | ECE 原始→校准 |")
        print("|---|---:|---:|---:|")
        for row in read(cp)["views"]:
            if row["used_for_fit"]:continue
            r,c=row["raw"],row["calibrated"]
            print(f"| {row['pattern']} | {row['positives']/row['n']:.3%} | {r['brier']:.5f}→{c['brier']:.5f} | {r['ece']:.5f}→{c['ece']:.5f} |")
    for k,controls in (("lite",("ncnc","concat","no_u","shuffle","p_rank","drop_lh")),
                       ("rel",("lite","rel_no_u","rel_shuffle"))):
        if k not in completed:continue
        row=completed[k]
        print(f"\n{k} p>0.5 比例 {row['p_above_half_fraction']:.3%}。三分支平均绝对贡献 "+
              ", ".join(f"{x:.7g}" for x in row["mean_abs_branch_contribution"])+"。")
        for arm in controls:
            if arm not in completed:continue
            a,b=(np.array(tables[z]["hit100"]) for z in (k,arm))
            gain=y&a&~b
            loss=y&~a&b
            d=tables[k]
            ids=np.flatnonzero(loss)[:3]
            pairs=[(d["u"][i],d["v"][i]) for i in ids]
            d100=(row["val"]["hits100"]-completed[arm]["val"]["hits100"])*100
            print(f"- 对 {arm} 为 {d100:+.3f} pp，新增/丢失正边 {gain.sum()}/{loss.sum()}，丢失样例 {pairs}。")
            if "nonidentical_membership_fraction" in completed[arm]:
                print(f"  对照候选高方差归属与自然归属不同的比例为 {completed[arm]['nonidentical_membership_fraction']:.3%}。")

