"""Dedicated V100 runner focusing exclusively on ogbl_collab (already local on V100) while A100 runs all 8 other graphs."""
import concurrent.futures
import json
import subprocess
import sys
import time
from pathlib import Path

SUPP_ROOT = Path("/home/zhoulihui/p1_2to6_supplement_20261126")
PYTHON_BIN = "/home/zhoulihui/anaconda3/envs/mei_env/bin/python"
sys.path.insert(0, str(SUPP_ROOT))

from controller_v100_p1 import aggregate_v100, atomic_write_json


def main():
    t0 = time.perf_counter()
    tasks = [
        ("p1_2_ladder", "ogbl_collab", 0),
        ("p1_2_ladder", "ogbl_collab", 1),
        ("p1_2_ladder", "ogbl_collab", 2),
        ("p1_5_collab_seeds", "ogbl_collab", 3),
        ("p1_5_collab_seeds", "ogbl_collab", 4),
    ]
    status = dict(state="RUNNING_COLLAB_ONLY", completed=0, total=len(tasks), failed=0, elapsed_seconds=0.0)
    atomic_write_json(SUPP_ROOT / "STATUS_V100_COLLAB.json", status)

    def launch(t):
        tt, ds, s = t
        log_p = SUPP_ROOT / "logs" / f"collab_{tt}_s{s}.log"
        cmd = [
            PYTHON_BIN, str(SUPP_ROOT / "controller_v100_p1.py"),
            "--worker", "--task-type", tt, "--dataset", ds, "--seed", str(s),
        ]
        with log_p.open("a", encoding="utf8") as lf:
            proc = subprocess.run(cmd, stdout=lf, stderr=lf)
        return t, proc.returncode

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        futs = [pool.submit(launch, t) for t in tasks]
        for fut in concurrent.futures.as_completed(futs):
            (tt, ds, s), rc = fut.result()
            if rc == 0:
                status["completed"] += 1
                status["last_completed"] = f"{tt}/{ds}/s{s}"
            else:
                status["failed"] += 1
                status["last_failed"] = f"{tt}/{ds}/s{s}"
            status["elapsed_seconds"] = round(time.perf_counter() - t0, 1)
            atomic_write_json(SUPP_ROOT / "STATUS_V100_COLLAB.json", status)
            aggregate_v100()

    aggregate_v100()
    status["state"] = "COMPLETED" if status["failed"] == 0 else "FINISHED_WITH_ERRORS"
    status["elapsed_seconds"] = round(time.perf_counter() - t0, 1)
    atomic_write_json(SUPP_ROOT / "STATUS_V100_COLLAB.json", status)


if __name__ == "__main__":
    main()
