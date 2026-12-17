"""Parallel GPU Controller & Aggregator for P1-1 External Strong Baselines (2024-2025).

Executes 5 external baselines (iecnc, hlgnn, mplp_plus, ocn_official, pull)
across all 9 datasets x 3 seeds = 135 full runs on Tesla V100-16GB:
- Phase 1 (8 small/medium datasets): 4 concurrent GPU workers (peak ~1-2 GiB/worker).
- Phase 2 (ogbl_collab, 235k nodes): 2 concurrent GPU workers (falls back to 1 on OOM).
Strictly train/validation only (test=False), bit-identical split hashes.
"""
import concurrent.futures
import json
import os
import shutil
import subprocess
import time
from pathlib import Path
from typing import Dict, Any, List, Tuple

import numpy as np
from scipy import stats

WORK_ROOT = Path(__file__).resolve().parent
FORMAL_ROOT = Path("/home/zhoulihui/savc_v2_formal_20261124")
PYTHON_BIN = "/home/zhoulihui/anaconda3/envs/mei_env/bin/python"

PHASE1_DATASETS = (
    "Cora",
    "Citeseer",
    "Pubmed",
    "Chameleon",
    "Actor",
    "Amazon_Photo",
    "Coauthor_CS",
    "Amazon_Computers",
)
PHASE2_DATASETS = ("ogbl_collab",)
ALL_9_DATASETS = PHASE1_DATASETS + PHASE2_DATASETS
METHODS = ("iecnc", "hlgnn", "mplp_plus", "ocn_official", "pull")
SEEDS = (0, 1, 2)


def atomic_write_json(p: Path, obj: Any):
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf8")
    os.replace(tmp, p)


def free_disk_gib() -> float:
    return shutil.disk_usage(str(WORK_ROOT)).free / (1024.0 ** 3)


def aggregate_report():
    """Aggregate all completed P1-1 external runs and compare paired against VeriNCN."""
    summary_all: Dict[str, Dict[str, Any]] = {}
    per_seed_all: Dict[str, Dict[str, Dict[str, Any]]] = {}
    completed = 0
    for ds in ALL_9_DATASETS:
        summary_all[ds] = {}
        per_seed_all[ds] = {}
        for m in METHODS:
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

    atomic_write_json(WORK_ROOT / "P1_EXTERNAL_RESULTS_9DS.json", dict(
        completed_fits=completed,
        total_fits=len(ALL_9_DATASETS) * len(SEEDS) * len(METHODS),
        summary=summary_all,
    ))
    atomic_write_json(WORK_ROOT / "P1_EXTERNAL_PER_SEED_9DS.json", per_seed_all)

    # Generate concise markdown table comparing against formal VeriNCN / NCNC
    lines = ["# P1-1 External Strong Baselines (2024-2025) — 9 Datasets (Validation, test=False)\n"]
    lines.append(f"Completed fits: **{completed} / {len(ALL_9_DATASETS)*len(SEEDS)*len(METHODS)}**\n")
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
        for m in METHODS:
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
    (WORK_ROOT / "P1_EXTERNAL_RESULTS_9DS.md").write_text("\n".join(lines) + "\n", encoding="utf8")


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


def run_group(name: str, datasets: Tuple[str, ...], methods: Tuple[str, ...], max_workers: int, state: Dict[str, Any]):
    state["phase"] = name
    state["workers"] = max_workers
    atomic_write_json(WORK_ROOT / "STATUS.json", state)

    tasks = []
    # Split by (dataset, seed, method) so every GPU worker runs fine-grained independent tasks cleanly in parallel!
    for s in SEEDS:
        for ds in datasets:
            for m in methods:
                if (WORK_ROOT / "runs" / ds / f"s{s}_{m}" / "summary.json").exists():
                    state["completed_fits"] += 1
                    continue
                tasks.append(dict(
                    key=f"{ds}/s{s}_{m}",
                    cmd=[PYTHON_BIN, str(WORK_ROOT / "run_p1_external.py"),
                         "--work-root", str(WORK_ROOT), "--dataset", ds, "--seed", str(s), "--methods", m],
                ))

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
            state["elapsed_seconds"] = round(time.perf_counter() - state["_t0"], 1)
            state["free_disk_gib"] = round(free_disk_gib(), 2)
            atomic_write_json(WORK_ROOT / "STATUS.json", state)
            aggregate_report()

    # Sequential retry on any OOM / transient failure
    for t in retry_q:
        res = run_task(t)
        if res["rc"] == 0:
            state["completed_fits"] += 1
            state["last_completed"] = res["key"] + " (retry)"
        else:
            state["failed_fits"] += 1
            state["failed_keys"].append(res["key"])
        state["elapsed_seconds"] = round(time.perf_counter() - state["_t0"], 1)
        atomic_write_json(WORK_ROOT / "STATUS.json", state)
        aggregate_report()


def main():
    for sub in ("logs", "runs"):
        (WORK_ROOT / sub).mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    state = dict(
        state="RUNNING",
        phase="init",
        total_fits=len(ALL_9_DATASETS) * len(SEEDS) * len(METHODS),
        completed_fits=0,
        failed_fits=0,
        failed_keys=[],
        last_completed=None,
        workers=4,
        free_disk_gib=round(free_disk_gib(), 2),
        elapsed_seconds=0.0,
        _t0=t0,
    )
    atomic_write_json(WORK_ROOT / "STATUS.json", state)

    # Phase 1: 8 small/medium datasets, 5 parallel workers on V100-16GB (peak ~0.2-1.8 GiB/worker)
    run_group("phase1_8ds_5workers", PHASE1_DATASETS, METHODS, max_workers=5, state=state)
    # Phase 2: ogbl_collab (235k nodes), 2 parallel workers (automatic 1-worker retry if OOM)
    run_group("phase2_collab_2workers", PHASE2_DATASETS, METHODS, max_workers=2, state=state)

    state["state"] = "COMPLETED" if state["failed_fits"] == 0 else "FINISHED_WITH_ERRORS"
    state["elapsed_seconds"] = round(time.perf_counter() - t0, 1)
    state["free_disk_gib"] = round(free_disk_gib(), 2)
    state.pop("_t0", None)
    atomic_write_json(WORK_ROOT / "STATUS.json", state)
    aggregate_report()


if __name__ == "__main__":
    main()
