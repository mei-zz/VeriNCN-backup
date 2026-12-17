"""Generate comprehensive 9-dataset paper tables (External Baselines + Module Ablations + Heterophilic Expansion)."""
import csv
import json
from pathlib import Path
from typing import Dict, Any, List
import numpy as np

from data_loader_9ds import ALL_9_DATASETS, DATASET_CFG
from savc_v2_model import ALL_METHODS

KEY_METRICS = (
    "hits100", "hits50", "hits20", "hits10", "mrr", "ap", "auc", "pauc1", "pauc5",
    "query_mrr", "query_hits1", "query_hits3", "query_hits5", "query_hits10",
    "cn0_hits100", "cn0_hits50", "cn0_hits20", "cn0_mrr", "cn0_ap", "cn0_pauc1",
    "cn_matched_ap", "cn_matched_auc",
    "deg_matched_hits100", "deg_matched_hits50", "deg_matched_hits20", "deg_matched_mrr", "deg_matched_ap",
    "fp_top20_mean_deg_max", "fp_top100_mean_deg_max",
    "mean_norm_Zcons_pos_cn0", "mean_norm_Zcons_fp_top100",
    "net_hits20", "net_hits50", "net_hits100",
)

PUBLISHED_EXTERNAL = {
    "Cora": {
        "SEAL (Published)": 81.71, "Neo-GNN (Published)": 80.42,
        "BUDDY (Published)": 88.00, "NCN (Published)": 89.05,
        "NCNC (Published)": 89.65, "OCN (Official Repo 100ep)": 89.88,
        "CSPI-Exact (Frozen)": 90.20,
    },
    "Citeseer": {
        "SEAL (Published)": 83.89, "Neo-GNN (Published)": 84.67,
        "BUDDY (Published)": 92.93, "NCN (Published)": 91.66,
        "NCNC (Published)": 93.47, "OCN (Official Repo 100ep)": 93.55,
        "CSPI-Exact (Frozen)": 94.80,
    },
    "Pubmed": {
        "SEAL (Published)": 75.54, "Neo-GNN (Published)": 73.93,
        "BUDDY (Published)": 74.10, "NCN (Published)": 79.05,
        "NCNC (Published)": 81.29, "OCN (Official Repo 200ep)": 84.97,
        "CSPI-Exact (Frozen)": 82.66,
    },
}


def generate_formal_report(work_root: Path):
    runs_root = work_root / "runs"
    full_json: Dict[str, Any] = {"datasets": {}, "published_external": PUBLISHED_EXTERNAL}
    csv_rows: List[Dict[str, Any]] = []

    md: List[str] = [
        "# SAVC-v2 九数据集正式实验与外部强基线/模块消融完整报告 (Validation Only)",
        "",
        "- **7 个标准主实验数据集**：`Cora`, `Citeseer`, `Pubmed`, `Amazon_Photo`, `Amazon_Computers`, `Coauthor_CS`, `ogbl_collab`",
        "- **2 个异配图扩展实验数据集**：`Chameleon` ($h=0.230$), `Actor` ($h=0.220$)",
        "- **6 个同划分重跑外部基线**：`gcn_gae`, `ra_gnn`, `buddy_elph`, `ocn_orth`, `ncn`, `ncnc`（另附已发表文献基准与 OCN 官方仓结果）",
        "- **7 个 SAVC-v2 消融与对照模型**：`savc_v2_salc`, `savc_v2_tvd`, `savc_v2_vetu`, `savc_v2_no_anc_split` (v1未分流对照), `savc_v2_ctrl_mlp`, `savc_v2_ctrl_shuffled`, **`savc_v2_full`**",
        "",
    ]

    for ds in ALL_9_DATASETS:
        ds_dir = runs_root / ds
        if not ds_dir.exists():
            continue
        cfg = DATASET_CFG[ds]
        prim = cfg["primary_metric"]
        ds_data: Dict[str, Any] = {"category": cfg["category"], "homophily": cfg["homophily"], "primary_metric": prim, "methods": {}}

        md.append(f"## 数据集：{ds} (`{cfg['category']}`, 同配率 $h={cfg['homophily']:.2f}$, 主指标 `{prim.upper()}`)")
        md.append("")
        md.append("| 方法 / 模块 | 类型 | Seeds | H100 (%) | H50 (%) | H20 (%) | Global MRR | 1:20 qMRR | AP (%) | pAUC@1% | CN=0 H100 | CN=0 H20 | CN-Match AP | Deg-Match H20 | Pure-Best H100/H50 |")
        md.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")

        for mode in ALL_METHODS:
            recs = []
            for s in (0, 1, 2):
                p = ds_dir / f"s{s}_{mode}" / "summary.json"
                if p.exists():
                    recs.append(json.loads(p.read_text(encoding="utf8")))
            if not recs:
                continue

            n_s = len(recs)
            m_val = {k: float(np.mean([r["val"].get(k, 0.0) for r in recs])) for k in KEY_METRICS}
            s_val = {k: float(np.std([r["val"].get(k, 0.0) for r in recs])) for k in KEY_METRICS}
            m_pure = {k: float(np.mean([r["val_pure"].get(k, 0.0) for r in recs])) for k in KEY_METRICS}
            m_last = {k: float(np.mean([r["last"].get(k, 0.0) for r in recs])) for k in KEY_METRICS}
            sec_ep = float(np.mean([r.get("sec_per_epoch", 0.0) for r in recs]))

            mtype = "External Baseline" if mode in ("gcn_gae", "ra_gnn", "buddy_elph", "ocn_orth", "ncn", "ncnc") else (
                "SAVC-v2 Proposed" if mode == "savc_v2_full" else "Ablation / Control"
            )

            ds_data["methods"][mode] = dict(
                type=mtype,
                n_seeds=n_s,
                val_mean=m_val,
                val_std=s_val,
                val_pure_mean=m_pure,
                last_mean=m_last,
                sec_per_epoch=sec_ep,
            )

            md.append(
                f"| `{mode}` | {mtype} | {n_s} | {m_val['hits100']*100:.2f}±{s_val['hits100']*100:.2f} | "
                f"{m_val['hits50']*100:.2f} | {m_val['hits20']*100:.2f} | {m_val['mrr']*100:.2f} | "
                f"{m_val['query_mrr']*100:.2f} | {m_val['ap']*100:.2f} | {m_val['pauc1']*100:.2f} | "
                f"{m_val['cn0_hits100']*100:.2f} | {m_val['cn0_hits20']*100:.2f} | "
                f"{m_val['cn_matched_ap']*100:.2f} | {m_val['deg_matched_hits20']*100:.2f} | "
                f"{m_pure[prim]*100:.2f} |"
            )

            row_csv = dict(dataset=ds, category=cfg["category"], homophily=cfg["homophily"], method=mode, type=mtype, seeds=n_s, pure_primary=round(m_pure[prim]*100, 3))
            for k in KEY_METRICS:
                row_csv[k] = round(m_val[k] * 100 if ("hits" in k or "mrr" in k or "ap" in k or "auc" in k or "pauc" in k) else m_val[k], 4)
            csv_rows.append(row_csv)

        md.append("")
        full_json["datasets"][ds] = ds_data

    (work_root / "FORMAL_RESULTS_9DS.json").write_text(json.dumps(full_json, indent=2) + "\n", encoding="utf8")
    (work_root / "FORMAL_RESULTS_9DS.md").write_text("\n".join(md) + "\n", encoding="utf8")
    if csv_rows:
        with (work_root / "PAPER_TABLES_9DS.csv").open("w", newline="", encoding="utf8") as f:
            w = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
            w.writeheader()
            w.writerows(csv_rows)
    print("UPDATED_FORMAL_REPORT_9DS", flush=True)


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--work-root", type=Path, default=Path("/home/zhoulihui/savc_v2_formal_20261124"))
    a = p.parse_args()
    generate_formal_report(a.work_root.resolve())
