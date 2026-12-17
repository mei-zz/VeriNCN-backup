"""Aggregate SAVC-NCN runs into comprehensive multi-metric tables and diagnostic reports."""
import json
from pathlib import Path
from typing import Dict, List, Any
import numpy as np


DATASETS = ("Cora", "Citeseer", "Pubmed")
MODES = ("vanilla", "salc", "tvd", "vetu", "savc_full", "savc_margin", "ctrl_mlp", "ctrl_shuffled")
REGIMES = ("e100_warm", "e40_warm", "scratch_e60")

KEY_METRICS = (
    "hits100", "hits50", "hits20", "hits10", "mrr", "ap", "auc", "pauc1", "pauc5",
    "cn0_hits100", "cn0_hits50", "cn0_hits20", "cn0_mrr", "cn0_ap", "cn0_pauc1",
    "cn_matched_ap", "cn_matched_auc",
    "deg_matched_hits100", "deg_matched_hits20", "deg_matched_mrr", "deg_matched_ap",
    "fp_top20_mean_deg_max", "fp_top100_mean_deg_max",
    "net_hits20", "net_hits100",
)

EXTERNAL_BASELINES = {
    "Cora": {
        "SEAL (Published Test)": {"hits100": 0.8171},
        "Neo-GNN (Published Test)": {"hits100": 0.8042},
        "BUDDY (Published Test)": {"hits100": 0.8800},
        "NCN (Published Test)": {"hits100": 0.8905},
        "NCNC (Published Test)": {"hits100": 0.8965},
        "OCN (Same-Split Val 100ep)": {"hits100": 0.8988},
        "CSPI-Exact (Same-Split Val)": {"hits100": 0.9020, "hits20": 0.6768, "pauc1": 0.6480},
    },
    "Citeseer": {
        "SEAL (Published Test)": {"hits100": 0.8389},
        "Neo-GNN (Published Test)": {"hits100": 0.8467},
        "BUDDY (Published Test)": {"hits100": 0.9293},
        "NCN (Published Test)": {"hits100": 0.9166},
        "NCNC (Published Test)": {"hits100": 0.9347},
        "OCN (Same-Split Val 100ep)": {"hits100": 0.9355},
        "CSPI-Exact (Same-Split Val)": {"hits100": 0.9480, "hits20": 0.7436, "pauc1": 0.7299},
    },
    "Pubmed": {
        "SEAL (Published Test)": {"hits100": 0.7554},
        "Neo-GNN (Published Test)": {"hits100": 0.7393},
        "BUDDY (Published Test)": {"hits100": 0.7410},
        "NCN (Published Test)": {"hits100": 0.7905},
        "NCNC (Published Test)": {"hits100": 0.8129},
        "OCN (Same-Split Val 200ep)": {"hits100": 0.8497},
        "CSPI-Exact (Same-Split Val)": {"hits100": 0.8266, "hits20": 0.5353, "pauc1": 0.8161},
    },
}


def generate_report(work_root: Path):
    runs_root = work_root / "runs"
    summary_data: Dict[str, Any] = {"regimes": {}, "external_reference": EXTERNAL_BASELINES}
    md_lines: List[str] = [
        "# SAVC-NCN 实验结果与模块归因全面报告 (Validation Only)",
        "",
        "> 说明：所有实验严格仅使用训练/验证集（`test=False`），保留完整中间张量（`*_intermediates.npz`）与逐轮曲线（`curve.jsonl`）。",
        "",
    ]

    for regime in REGIMES:
        reg_dir = runs_root / regime
        if not reg_dir.exists():
            continue
        reg_obj: Dict[str, Any] = {}
        md_lines.append(f"## 实验组：`{regime}`")
        md_lines.append("")

        for ds in DATASETS:
            ds_obj: Dict[str, Any] = {}
            md_lines.append(f"### 数据集：{ds}")
            md_lines.append("")
            md_lines.append("#### (A) 按标准 H100 选点 (`best_h100`) 多指标均值")
            md_lines.append("| Mode | Seeds | H100 (%) | H50 (%) | H20 (%) | MRR (%) | AP (%) | pAUC@1% (%) | CN=0 H100 (%) | CN=0 H20 (%) | CN-Match AP (%) | Deg-Match H20 (%) | Net ΔH20 | Net ΔH100 | Sec/ep |")
            md_lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")

            front_rows = []
            diag_rows = []

            for mode in MODES:
                seed_records = []
                for s in (0, 1, 2):
                    p = reg_dir / f"{ds}_s{s}_{mode}" / "summary.json"
                    if p.exists():
                        seed_records.append(json.loads(p.read_text(encoding="utf8")))
                if not seed_records:
                    continue

                n_s = len(seed_records)
                mean_val = {
                    k: float(np.mean([r["val"].get(k, 0.0) for r in seed_records]))
                    for k in KEY_METRICS
                }
                std_val = {
                    k: float(np.std([r["val"].get(k, 0.0) for r in seed_records]))
                    for k in KEY_METRICS
                }
                mean_front = {
                    k: float(np.mean([r["val_front"].get(k, 0.0) for r in seed_records]))
                    for k in KEY_METRICS
                }
                mean_last = {
                    k: float(np.mean([r["last"].get(k, 0.0) for r in seed_records]))
                    for k in KEY_METRICS
                }
                mean_init = {
                    k: float(np.mean([r["initial"].get(k, 0.0) for r in seed_records]))
                    for k in KEY_METRICS
                }
                sec_ep = float(np.mean([r.get("sec_per_epoch", 0.0) for r in seed_records]))
                mod_scalars = {}
                if seed_records[0].get("final_module_scalars"):
                    for mk in seed_records[0]["final_module_scalars"]:
                        mod_scalars[mk] = float(
                            np.mean([r["final_module_scalars"].get(mk, 0.0) for r in seed_records])
                        )

                ds_obj[mode] = dict(
                    n_seeds=n_s,
                    initial_mean=mean_init,
                    val_h100_mean=mean_val,
                    val_h100_std=std_val,
                    val_front_mean=mean_front,
                    last_mean=mean_last,
                    sec_per_epoch=sec_ep,
                    module_scalars_mean=mod_scalars,
                )

                md_lines.append(
                    f"| `{mode}` | {n_s} | {mean_val['hits100']*100:.2f} | {mean_val['hits50']*100:.2f} | "
                    f"{mean_val['hits20']*100:.2f} | {mean_val['mrr']*100:.2f} | {mean_val['ap']*100:.2f} | "
                    f"{mean_val['pauc1']*100:.2f} | {mean_val['cn0_hits100']*100:.2f} | {mean_val['cn0_hits20']*100:.2f} | "
                    f"{mean_val['cn_matched_ap']*100:.2f} | {mean_val['deg_matched_hits20']*100:.2f} | "
                    f"{mean_val['net_hits20']:+.1f} | {mean_val['net_hits100']:+.1f} | {sec_ep:.2f}s |"
                )

                front_rows.append(
                    f"| `{mode}` | {n_s} | {mean_front['hits100']*100:.2f} | {mean_front['hits20']*100:.2f} | "
                    f"{mean_front['mrr']*100:.2f} | {mean_front['pauc1']*100:.2f} | {mean_front['cn0_hits20']*100:.2f} | "
                    f"{mean_front['cn0_mrr']*100:.2f} | {mean_front['cn_matched_ap']*100:.2f} | "
                    f"{mean_front['deg_matched_hits20']*100:.2f} | {mean_front['fp_top20_mean_deg_max']:.1f} | "
                    f"{mean_front['net_hits20']:+.1f} | {mean_front['net_hits100']:+.1f} |"
                )

                if mod_scalars:
                    diag_rows.append(
                        f"| `{mode}` | {mod_scalars.get('salc_gamma_topo',0):.4f} | {mod_scalars.get('salc_gamma_rel',0):.4f} | "
                        f"{mod_scalars.get('salc_gamma_hub',0):.4f} | {mod_scalars.get('salc_cap_rate',0):.4f} | "
                        f"{mod_scalars.get('tvd_cons_out_norm',0):.4f} | {mod_scalars.get('tvd_asym_out_norm',0):.4f} | "
                        f"{mod_scalars.get('vetu_out_norm',0):.4f} | {mod_scalars.get('ravd_res_out_norm',0):.4f} |"
                    )

            md_lines.append("")
            md_lines.append("#### (B) 按前排与冷启动综合选点 (`best_front`: H100 + H20 + CN=0 H20 + pAUC@1%) 多指标均值")
            md_lines.append("| Mode | Seeds | H100 (%) | H20 (%) | MRR (%) | pAUC@1% (%) | CN=0 H20 (%) | CN=0 MRR (%) | CN-Match AP (%) | Deg-Match H20 (%) | Top20 FP MaxDeg | Net ΔH20 | Net ΔH100 |")
            md_lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
            md_lines.extend(front_rows)
            md_lines.append("")

            if diag_rows:
                md_lines.append("#### (C) 内部模块学习参数与权重范数诊断")
                md_lines.append("| Mode | γ_topo (3-hop) | γ_rel (LOO) | γ_hub (Unanc) | cap_rate | ||W_cons|| | ||W_asym|| | ||W_vetu|| | ||W_ravd|| |")
                md_lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
                md_lines.extend(diag_rows)
                md_lines.append("")

            reg_obj[ds] = ds_obj
        summary_data["regimes"][regime] = reg_obj

    out_json = work_root / "RESULTS_SUMMARY.json"
    out_md = work_root / "RESULTS_SUMMARY.md"
    out_json.write_text(json.dumps(summary_data, indent=2) + "\n", encoding="utf8")
    out_md.write_text("\n".join(md_lines) + "\n", encoding="utf8")
    print(f"REPORT_UPDATED {out_md}", flush=True)


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--work-root", type=Path, default=Path("/home/zhoulihui/savc_ncn_20261124"))
    a = p.parse_args()
    generate_report(a.work_root.resolve())
