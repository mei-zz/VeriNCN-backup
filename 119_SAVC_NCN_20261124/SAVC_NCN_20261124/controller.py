"""Parallel GPU experiment controller for SAVC-NCN on Tesla V100-16GB.

Executes:
- Phase 0: Unit tests (`test_savc.py`) + Shared host preparation (`e100` & `e40` for Cora/Citeseer/Pubmed x seeds 0,1,2)
- Phase 1: `e100_warm` (Converged 100-ep host + 25-ep joint fine-tuning): 3 datasets x 3 seeds x 8 modes = 72 fits
- Phase 2: `e40_warm`  (Standard 40-ep B0 host + 25-ep joint fine-tuning): 3 datasets x 3 seeds x 8 modes = 72 fits
- Phase 3: `scratch_e60` (From-scratch 60-ep fast convergence comparison): 3 datasets x 3 seeds x 4 modes = 36 fits
Total: 180 experiment fits + 18 shared host anchors, running 3 parallel GPU workers (~1.8 GiB / 16 GiB VRAM).
"""
import concurrent.futures
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import List, Dict, Any

WORK_ROOT = Path("/home/zhoulihui/savc_ncn_20261124")
PYTHON_BIN = "/home/zhoulihui/anaconda3/envs/mei_env/bin/python"
DATASETS = ("Cora", "Citeseer", "Pubmed")
SEEDS = (0, 1, 2)
ALL_MODES = ("vanilla", "salc", "tvd", "vetu", "savc_full", "savc_margin", "ctrl_mlp", "ctrl_shuffled")
SCRATCH_MODES = ("vanilla", "savc_full", "savc_margin", "ctrl_mlp")


def write_status(state_dict: Dict[str, Any]):
    p = WORK_ROOT / "STATUS.json"
    tmp = p.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(state_dict, indent=2) + "\n", encoding="utf8")
    os.replace(tmp, p)


def append_registry(entry: Dict[str, Any]):
    with (WORK_ROOT / "registry.jsonl").open("a", encoding="utf8") as f:
        f.write(json.dumps(entry) + "\n")


def free_disk_gib() -> float:
    usage = shutil.disk_usage(str(WORK_ROOT))
    return usage.free / (1024.0 ** 3)


def run_cmd_task(task: Dict[str, Any]) -> Dict[str, Any]:
    key = task["key"]
    cmd = task["cmd"]
    log_path = WORK_ROOT / "logs" / (key.replace("/", "_") + ".log")
    log_path.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    with log_path.open("a", encoding="utf8") as log_f:
        log_f.write(f"=== START {key} CMD: {' '.join(cmd)} ===\n")
        log_f.flush()
        proc = subprocess.run(cmd, stdout=log_f, stderr=log_f)
    dt = time.perf_counter() - t0
    return dict(key=key, returncode=proc.returncode, seconds=round(dt, 2), log=str(log_path), task=task)


def run_phase_tasks(
    phase_name: str,
    tasks: List[Dict[str, Any]],
    max_workers: int,
    global_state: Dict[str, Any],
):
    global_state["phase"] = phase_name
    write_status(global_state)

    pending = []
    for t in tasks:
        summary_path = t.get("summary_path")
        if summary_path and Path(summary_path).exists():
            global_state["completed"] += 1
            append_registry(dict(key=t["key"], phase=phase_name, status="REUSED", seconds=0.0))
        else:
            pending.append(t)
    write_status(global_state)

    if not pending:
        return

    retry_queue = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as pool:
        future_map = {}
        for t in pending:
            if free_disk_gib() < 4.0:
                global_state["state"] = "STOPPED_LOW_DISK"
                write_status(global_state)
                return
            fut = pool.submit(run_cmd_task, t)
            future_map[fut] = t

        for fut in concurrent.futures.as_completed(future_map):
            res = fut.result()
            if res["returncode"] == 0:
                global_state["completed"] += 1
                global_state["last_completed"] = res["key"]
                global_state["elapsed_seconds"] = round(time.perf_counter() - global_state["_t0"], 1)
                append_registry(dict(key=res["key"], phase=phase_name, status="COMPLETED", seconds=res["seconds"]))
            else:
                retry_queue.append(res["task"])
            write_status(global_state)

    # Sequential 1-worker fallback for any failed tasks (e.g. transient OOM)
    for t in retry_queue:
        res = run_cmd_task(t)
        if res["returncode"] == 0:
            global_state["completed"] += 1
            global_state["last_completed"] = res["key"]
            append_registry(dict(key=res["key"], phase=phase_name, status="COMPLETED_RETRY", seconds=res["seconds"]))
        else:
            global_state["failed"] += 1
            global_state["failed_keys"].append(res["key"])
            append_registry(dict(key=res["key"], phase=phase_name, status="FAILED", seconds=res["seconds"], log=res["log"]))
        global_state["elapsed_seconds"] = round(time.perf_counter() - global_state["_t0"], 1)
        write_status(global_state)

    # Update aggregated report after each phase
    subprocess.run([PYTHON_BIN, str(WORK_ROOT / "report_savc.py"), "--work-root", str(WORK_ROOT)])


def main():
    (WORK_ROOT / "logs").mkdir(parents=True, exist_ok=True)
    (WORK_ROOT / "runs").mkdir(parents=True, exist_ok=True)
    (WORK_ROOT / "hosts").mkdir(parents=True, exist_ok=True)

    t0 = time.perf_counter()
    # Build all phases
    host_tasks = []
    for ep in (100, 40):
        for ds in DATASETS:
            for s in SEEDS:
                h_dir = WORK_ROOT / "hosts" / f"{ds}_B0_e{ep}_s{s}"
                host_tasks.append(
                    dict(
                        key=f"host/{ds}_e{ep}_s{s}",
                        summary_path=str(h_dir / "summary.json"),
                        cmd=[
                            PYTHON_BIN,
                            str(WORK_ROOT / "train_savc.py"),
                            "--work-root", str(WORK_ROOT),
                            "--dataset", ds,
                            "--seed", str(s),
                            "--prepare-host", str(ep),
                        ],
                    )
                )

    p1_tasks = []
    for s in SEEDS:
        for ds in DATASETS:
            for mode in ALL_MODES:
                r_dir = WORK_ROOT / "runs" / "e100_warm" / f"{ds}_s{s}_{mode}"
                p1_tasks.append(
                    dict(
                        key=f"e100_warm/{ds}_s{s}_{mode}",
                        summary_path=str(r_dir / "summary.json"),
                        cmd=[
                            PYTHON_BIN,
                            str(WORK_ROOT / "train_savc.py"),
                            "--work-root", str(WORK_ROOT),
                            "--dataset", ds,
                            "--seed", str(s),
                            "--regime", "e100_warm",
                            "--mode", mode,
                            "--epochs", "25",
                            "--run-dir", str(r_dir),
                        ],
                    )
                )

    p2_tasks = []
    for s in SEEDS:
        for ds in DATASETS:
            for mode in ALL_MODES:
                r_dir = WORK_ROOT / "runs" / "e40_warm" / f"{ds}_s{s}_{mode}"
                p2_tasks.append(
                    dict(
                        key=f"e40_warm/{ds}_s{s}_{mode}",
                        summary_path=str(r_dir / "summary.json"),
                        cmd=[
                            PYTHON_BIN,
                            str(WORK_ROOT / "train_savc.py"),
                            "--work-root", str(WORK_ROOT),
                            "--dataset", ds,
                            "--seed", str(s),
                            "--regime", "e40_warm",
                            "--mode", mode,
                            "--epochs", "25",
                            "--run-dir", str(r_dir),
                        ],
                    )
                )

    p3_tasks = []
    for s in SEEDS:
        for ds in DATASETS:
            for mode in SCRATCH_MODES:
                r_dir = WORK_ROOT / "runs" / "scratch_e60" / f"{ds}_s{s}_{mode}"
                p3_tasks.append(
                    dict(
                        key=f"scratch_e60/{ds}_s{s}_{mode}",
                        summary_path=str(r_dir / "summary.json"),
                        cmd=[
                            PYTHON_BIN,
                            str(WORK_ROOT / "train_savc.py"),
                            "--work-root", str(WORK_ROOT),
                            "--dataset", ds,
                            "--seed", str(s),
                            "--regime", "scratch_e60",
                            "--mode", mode,
                            "--epochs", "60",
                            "--run-dir", str(r_dir),
                        ],
                    )
                )

    total_tasks = len(host_tasks) + len(p1_tasks) + len(p2_tasks) + len(p3_tasks)
    global_state: Dict[str, Any] = dict(
        state="RUNNING",
        phase="unit_tests",
        total=total_tasks,
        completed=0,
        failed=0,
        failed_keys=[],
        last_completed=None,
        workers=3,
        free_disk_gib=round(free_disk_gib(), 2),
        elapsed_seconds=0.0,
        _t0=t0,
    )
    write_status(global_state)

    # 1. Run unit tests
    ut_res = run_cmd_task(dict(key="unit_tests", cmd=[PYTHON_BIN, str(WORK_ROOT / "test_savc.py")]))
    if ut_res["returncode"] != 0:
        global_state["state"] = "FAILED_UNIT_TESTS"
        write_status(global_state)
        sys.exit(1)

    # 2. Execute phases with 3 parallel GPU workers
    run_phase_tasks("phase0_hosts", host_tasks, max_workers=3, global_state=global_state)
    run_phase_tasks("phase1_e100_warm", p1_tasks, max_workers=3, global_state=global_state)
    run_phase_tasks("phase2_e40_warm", p2_tasks, max_workers=3, global_state=global_state)
    run_phase_tasks("phase3_scratch_e60", p3_tasks, max_workers=3, global_state=global_state)

    global_state["free_disk_gib"] = round(free_disk_gib(), 2)
    global_state["elapsed_seconds"] = round(time.perf_counter() - t0, 1)
    global_state["state"] = "COMPLETED" if global_state["failed"] == 0 else "FINISHED_WITH_ERRORS"
    global_state.pop("_t0", None)
    write_status(global_state)


if __name__ == "__main__":
    main()
