"""Parallel GPU Controller for SAVC-v2 9-Dataset Formal Benchmark & Ablation Suite.

Schedules 27 dataset-seed cases (9 datasets x 3 seeds, 13 methods per case = 351 model evaluations):
- Medium/Small datasets (Cora, Citeseer, Pubmed, Chameleon, Actor, Amazon_Photo, Coauthor_CS, Amazon_Computers):
  run with 3 parallel GPU workers on Tesla V100-16GB.
- Large-scale OGB dataset (ogbl_collab, 235k nodes, 1.18M edges, 100k valid negs):
  run with 2 parallel GPU workers (dim=64, peak VRAM ~1.2 GiB/worker) for stability.
"""
import concurrent.futures
import json
import os
import shutil
import subprocess
import time
from pathlib import Path
from typing import Dict, Any, List, Tuple

WORK_ROOT = Path("/home/zhoulihui/savc_v2_formal_20261124")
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
PHASE2_LARGE_DATASETS = ("ogbl_collab",)
SEEDS = (0, 1, 2)


def write_status(state_dict: Dict[str, Any]):
    p = WORK_ROOT / "STATUS.json"
    tmp = p.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(state_dict, indent=2) + "\n", encoding="utf8")
    os.replace(tmp, p)


def append_registry(entry: Dict[str, Any]):
    with (WORK_ROOT / "registry.jsonl").open("a", encoding="utf8") as f:
        f.write(json.dumps(entry) + "\n")


def free_disk_gib() -> float:
    return shutil.disk_usage(str(WORK_ROOT)).free / (1024.0 ** 3)


def run_case_task(task: Dict[str, Any]) -> Dict[str, Any]:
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


def execute_group(
    group_name: str,
    datasets: Tuple[str, ...],
    max_workers: int,
    global_state: Dict[str, Any],
):
    global_state["phase"] = group_name
    global_state["workers"] = max_workers
    write_status(global_state)

    tasks = []
    # Order by seed first so seed0 across all datasets finishes earliest for immediate multi-dataset preview
    for s in SEEDS:
        for ds in datasets:
            tasks.append(
                dict(
                    key=f"{ds}/seed{s}",
                    cmd=[
                        PYTHON_BIN,
                        str(WORK_ROOT / "run_case_v2.py"),
                        "--work-root", str(WORK_ROOT),
                        "--dataset", ds,
                        "--seed", str(s),
                    ],
                )
            )

    retry_q = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as pool:
        futs = {pool.submit(run_case_task, t): t for t in tasks}
        for fut in concurrent.futures.as_completed(futs):
            res = fut.result()
            if res["returncode"] == 0:
                global_state["completed_cases"] += 1
                global_state["completed_model_fits"] = global_state["completed_cases"] * 13
                global_state["last_completed"] = res["key"]
                append_registry(dict(key=res["key"], phase=group_name, status="COMPLETED", seconds=res["seconds"]))
            else:
                retry_q.append(res["task"])
            global_state["elapsed_seconds"] = round(time.perf_counter() - global_state["_t0"], 1)
            global_state["free_disk_gib"] = round(free_disk_gib(), 2)
            write_status(global_state)
            # Refresh markdown/json report after each completed dataset-seed case
            subprocess.run([PYTHON_BIN, str(WORK_ROOT / "report_v2.py"), "--work-root", str(WORK_ROOT)])

    for t in retry_q:
        res = run_case_task(t)
        if res["returncode"] == 0:
            global_state["completed_cases"] += 1
            global_state["completed_model_fits"] = global_state["completed_cases"] * 13
            global_state["last_completed"] = res["key"]
            append_registry(dict(key=res["key"], phase=group_name, status="COMPLETED_RETRY", seconds=res["seconds"]))
        else:
            global_state["failed_cases"] += 1
            global_state["failed_keys"].append(res["key"])
            append_registry(dict(key=res["key"], phase=group_name, status="FAILED", seconds=res["seconds"], log=res["log"]))
        global_state["elapsed_seconds"] = round(time.perf_counter() - global_state["_t0"], 1)
        write_status(global_state)
        subprocess.run([PYTHON_BIN, str(WORK_ROOT / "report_v2.py"), "--work-root", str(WORK_ROOT)])


def main():
    for sub in ("logs", "runs", "hosts", "datasets"):
        (WORK_ROOT / sub).mkdir(parents=True, exist_ok=True)

    t0 = time.perf_counter()
    global_state = dict(
        state="RUNNING",
        phase="initializing",
        total_cases=27,
        total_model_fits=27 * 13,
        completed_cases=0,
        completed_model_fits=0,
        failed_cases=0,
        failed_keys=[],
        last_completed=None,
        workers=3,
        free_disk_gib=round(free_disk_gib(), 2),
        elapsed_seconds=0.0,
        _t0=t0,
    )
    write_status(global_state)

    execute_group("phase1_8datasets_3workers", PHASE1_DATASETS, max_workers=3, global_state=global_state)
    execute_group("phase2_ogbl_collab_2workers", PHASE2_LARGE_DATASETS, max_workers=2, global_state=global_state)

    global_state["state"] = "COMPLETED" if global_state["failed_cases"] == 0 else "FINISHED_WITH_ERRORS"
    global_state["elapsed_seconds"] = round(time.perf_counter() - t0, 1)
    global_state["free_disk_gib"] = round(free_disk_gib(), 2)
    global_state.pop("_t0", None)
    write_status(global_state)


if __name__ == "__main__":
    main()
