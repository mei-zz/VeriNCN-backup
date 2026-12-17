"""Parallel GPU Controller & Aggregator for 27 Leak-Free Official OCN Fits (ocn_official_clean).

Executes ocn_official_clean (mixed pos+neg training + deterministic shuffled evaluation)
across all 9 datasets x 3 seeds = 27 runs with 5 parallel GPU workers in LPT order,
then aggregates all 5 clean 2024-2025 baselines (iecnc, hlgnn, mplp_plus, ocn_official_clean, pull)
into P1_CLEAN5_RESULTS_9DS.{json,md} and P1_CLEAN5_PER_SEED_9DS.json. Strictly test=False.
"""
import concurrent.futures
import json
import os
import shutil
import subprocess
import time
from pathlib import Path
from typing import Dict, Any, Tuple, List

import numpy as np

WORK_ROOT = Path(__file__).resolve().parent
FORMAL_ROOT = Path("/home/zhoulihui/savc_v2_formal_20261124")
PYTHON_BIN = "/home/zhoulihui/anaconda3/envs/mei_env/bin/python"

# Longest-Processing-Time-First dataset order so heavy graphs start at t=0
LPT_DATASETS = (
    "ogbl_collab",
    "Amazon_Computers",
    "Amazon_Photo",
    "Coauthor_CS",
    "Actor",
    "Chameleon",
    "Pubmed",
    "Citeseer",
    "Cora",
)
ALL_9_DATASETS = (
    "Cora",
    "Citeseer",
    "Pubmed",
    "Chameleon",
    "Actor",
    "Amazon_Photo",
    "Coauthor_CS",
    "Amazon_Computers",
    "ogbl_collab",
)
CLEAN_METHODS = ("iecnc", "hlgnn", "mplp_plus", "ocn_official_clean", "pull")
SEEDS = (0, 1, 2)


def atomic_write_json(p: Path, obj: Any):
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf8")
    os.replace(tmp, p)


def free_disk_gib() -> float:
    return shutil.disk_usage(str(WORK_ROOT)).free / (1024.0 ** 3)


def aggregate_clean5_report():
    """Aggregate all 5 leak-free external baselines against formal VeriNCN / NCNC."""
    summary_all: Dict[str, Dict[str, Any]] = {}
    per_seed_all: Dict[str, Dict[str, Dict[str, Any]]] = {}
    completed = 0
    for ds in ALL_9_DATASETS:
        summary_all[ds] = {}
        per_seed_all[ds] = {}
        for m in CLEAN_METHODS:
            runs = []
            for s in SEEDS:
                sp = WORK_ROOT / "runs" / ds / f"s{s}_{m}" / "summary.json"
                if sp.exists():
                    runs.append(json.loads(sp.read_text(encoding="utf8")))
            completed += len(runs)
            if not runs:
                continue
            prim = runs[0]["primary_metric"]
            per_seed_all[ds][m] = {str(r["seed"]): r for r in runs}
            keys = [prim, "hits100", "hits50", "hits20", "mrr", "query_mrr", "ap", "auc", "pauc1",
                    "cn0_hits100", "cn0_hits20", "cn_matched_ap", "deg_matched_hits20",
                    "fp_top20_mean_deg_max", "fp_top100_mean_deg_max"]
            agg_bal, agg_pure = {}, {}
            for k in keys:
                vb = [r["val"].get(k, 0.0) for r in runs]
                vp = [r["val_pure"].get(k, 0.0) for r in runs]
                agg_bal[k] = dict(mean=float(np.mean(vb)), std=float(np.std(vb, ddof=0)))
                agg_pure[k] = dict(mean=float(np.mean(vp)), std=float(np.std(vp, ddof=0)))
            summary_all[ds][m] = dict(
                n_seeds=len(runs),
                primary_metric=prim,
                paper=runs[0].get("paper", m),
                val=agg_bal,
                val_pure=agg_pure,
                sec_per_epoch=float(np.mean([r["sec_per_epoch"] for r in runs])),
                wall_seconds=float(np.mean([r["wall_seconds"] for r in runs])),
                peak_vram_mib=float(np.mean([r["peak_vram_mib"] for r in runs])),
            )

    atomic_write_json(WORK_ROOT / "P1_CLEAN5_RESULTS_9DS.json", dict(
        completed_fits=completed,
        total_fits=len(ALL_9_DATASETS) * len(SEEDS) * len(CLEAN_METHODS),
        methods=list(CLEAN_METHODS),
        summary=summary_all,
    ))
    atomic_write_json(WORK_ROOT / "P1_CLEAN5_PER_SEED_9DS.json", per_seed_all)

    lines = ["# P1-1 Clean 5 External Strong Baselines (2024-2025, Leak-Free OCN) — 9 Datasets (Validation, test=False)\n"]
    lines.append(f"Completed fits: **{completed} / {len(ALL_9_DATASETS)*len(SEEDS)*len(CLEAN_METHODS)}**\n")
    lines.append("| Dataset | Method | Pure Prim (%) | Bal Prim±SD (%) | Bal H20 (%) | MRR (%) | qMRR (%) | Deg-H20 (%) | FP20 Deg | s/ep | VRAM(MiB) |")
    lines.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for ds in ALL_9_DATASETS:
        for ref_m in ("ncnc", "savc_v2_no_anc_split", "savc_v2_full"):
            rs = [json.loads((FORMAL_ROOT / "runs" / ds / f"s{s}_{ref_m}" / "summary.json").read_text(encoding="utf8"))
                  for s in SEEDS if (FORMAL_ROOT / "runs" / ds / f"s{s}_{ref_m}" / "summary.json").exists()]
            if rs:
                prim = rs[0]["primary_metric"]
                label = {"ncnc": "NCNC (Ref)", "savc_v2_no_anc_split": "VeriNCN (Ref)", "savc_v2_full": "VeriNCN-H (Ref)"}[ref_m]
                pm = np.mean([r["val_pure"][prim] for r in rs]) * 100
                bm = np.mean([r["val"][prim] for r in rs]) * 100
                bs = np.std([r["val"][prim] for r in rs]) * 100
                h20 = np.mean([r["val"]["hits20"] for r in rs]) * 100
                mrr = np.mean([r["val"]["mrr"] for r in rs]) * 100
                qmrr = np.mean([r["val"]["query_mrr"] for r in rs]) * 100
                dh20 = np.mean([r["val"]["deg_matched_hits20"] for r in rs]) * 100
                fp20 = np.mean([r["val"].get("fp_top20_mean_deg_max", 0.0) for r in rs])
                spe = np.mean([r["sec_per_epoch"] for r in rs])
                vram = np.mean([r["peak_vram_mib"] for r in rs])
                lines.append(f"| {ds} | **{label}** | {pm:.2f} | {bm:.2f}±{bs:.2f} | {h20:.2f} | {mrr:.2f} | {qmrr:.2f} | {dh20:.2f} | {fp20:.1f} | {spe:.2f} | {vram:.0f} |")
        for m in CLEAN_METHODS:
            if m not in summary_all[ds]:
                continue
            d = summary_all[ds][m]
            prim = d["primary_metric"]
            pm = d["val_pure"][prim]["mean"] * 100
            bm = d["val"][prim]["mean"] * 100
            bs = d["val"][prim]["std"] * 100
            h20 = d["val"]["hits20"]["mean"] * 100
            mrr = d["val"]["mrr"]["mean"] * 100
            qmrr = d["val"]["query_mrr"]["mean"] * 100
            dh20 = d["val"]["deg_matched_hits20"]["mean"] * 100
            fp20 = d["val"]["fp_top20_mean_deg_max"]["mean"]
            lines.append(f"| {ds} | {m} (n={d['n_seeds']}) | {pm:.2f} | {bm:.2f}±{bs:.2f} | {h20:.2f} | {mrr:.2f} | {qmrr:.2f} | {dh20:.2f} | {fp20:.1f} | {d['sec_per_epoch']:.2f} | {d['peak_vram_mib']:.0f} |")
    (WORK_ROOT / "P1_CLEAN5_RESULTS_9DS.md").write_text("\n".join(lines) + "\n", encoding="utf8")


def run_task(task: Dict[str, Any]) -> Dict[str, Any]:
    key = task["key"]
    log_path = WORK_ROOT / "logs" / (key.replace("/", "_") + ".log")
    log_path.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    with log_path.open("a", encoding="utf8") as lf:
        lf.write(f"=== START {key} ===\n")
        lf.flush()
        proc = subprocess.run(task["cmd"], stdout=lf, stderr=lf)
    return dict(key=key, rc=proc.returncode, seconds=round(time.perf_counter() - t0, 1), log=str(log_path), task=task)


def main():
    for sub in ("logs", "runs"):
        (WORK_ROOT / sub).mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    max_workers = 5
    state: Dict[str, Any] = dict(
        state="RUNNING",
        phase="ocn_clean_5workers_lpt",
        total_fits=len(LPT_DATASETS) * len(SEEDS),
        completed_fits=0,
        failed_fits=0,
        failed_keys=[],
        last_completed=None,
        workers=max_workers,
        free_disk_gib=round(free_disk_gib(), 2),
        elapsed_seconds=0.0,
    )

    tasks: List[Dict[str, Any]] = []
    # LPT ordering: interleave seeds within heaviest datasets first so 5 workers finish collab & dense graphs early
    for ds in LPT_DATASETS:
        for s in SEEDS:
            if (WORK_ROOT / "runs" / ds / f"s{s}_ocn_official_clean" / "summary.json").exists():
                state["completed_fits"] += 1
                continue
            tasks.append(dict(
                key=f"{ds}/s{s}_ocn_official_clean",
                cmd=[
                    PYTHON_BIN, str(WORK_ROOT / "run_p1_external.py"),
                    "--work-root", str(WORK_ROOT), "--dataset", ds, "--seed", str(s),
                    "--methods", "ocn_official_clean",
                ],
            ))
    atomic_write_json(WORK_ROOT / "STATUS_OCN_CLEAN.json", state)

    retry_q = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as pool:
        futs = {pool.submit(run_task, t): t for t in tasks}
        for fut in concurrent.futures.as_completed(futs):
            res = fut.result()
            if res["rc"] == 0:
                state["completed_fits"] += 1
                state["last_completed"] = res["key"]
            else:
                retry_q.append(res["task"])
            state["elapsed_seconds"] = round(time.perf_counter() - t0, 1)
            state["free_disk_gib"] = round(free_disk_gib(), 2)
            atomic_write_json(WORK_ROOT / "STATUS_OCN_CLEAN.json", state)
            aggregate_clean5_report()

    for t in retry_q:
        res = run_task(t)
        if res["rc"] == 0:
            state["completed_fits"] += 1
            state["last_completed"] = res["key"] + " (retry)"
        else:
            state["failed_fits"] += 1
            state["failed_keys"].append(res["key"])
        state["elapsed_seconds"] = round(time.perf_counter() - t0, 1)
        state["free_disk_gib"] = round(free_disk_gib(), 2)
        atomic_write_json(WORK_ROOT / "STATUS_OCN_CLEAN.json", state)
        aggregate_clean5_report()

    state["state"] = "COMPLETED" if state["failed_fits"] == 0 else "FINISHED_WITH_ERRORS"
    state["elapsed_seconds"] = round(time.perf_counter() - t0, 1)
    state["free_disk_gib"] = round(free_disk_gib(), 2)
    atomic_write_json(WORK_ROOT / "STATUS_OCN_CLEAN.json", state)
    aggregate_clean5_report()


if __name__ == "__main__":
    main()
