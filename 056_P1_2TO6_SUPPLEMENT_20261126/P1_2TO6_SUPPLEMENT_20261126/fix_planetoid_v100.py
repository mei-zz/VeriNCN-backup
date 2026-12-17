"""Leak-free V100 re-run for Planetoid (Cora, Citeseer, Pubmed) P1-2c (7 sub_no_* ablations)
and P1-5b (6 continuous tau_anc values) across seeds s0, s1, s2.

Uses exact per-seed split load_any_dataset(ds, seed=s, device=device, work_root=FORMAL_ROOT)
paired with exact per-seed formal host FORMAL_ROOT/hosts/{ds}_B0_e100_s{s}/best.ckpt so
train_s and valid_s are 100% matched and strictly disjoint (test=False).
"""
import argparse
import concurrent.futures
import json
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict

import torch

V2_ROOT = Path("/home/collaborator/jsc_ncn_v2")
FORMAL_ROOT = Path("/home/zhoulihui/savc_v2_formal_20261124")
SUPP_ROOT = Path("/home/zhoulihui/p1_2to6_supplement_20261126")
PYTHON_BIN = "/home/zhoulihui/anaconda3/envs/mei_env/bin/python"

sys.path.insert(0, str(V2_ROOT / "NeuralCommonNeighbor"))
sys.path.insert(0, str(V2_ROOT))
sys.path.insert(0, str(FORMAL_ROOT))
sys.path.insert(0, str(SUPP_ROOT))

from jsc_data import adjacency
from data_loader_9ds import load_any_dataset
from run_case_v2 import atomic_write_json
from controller_v100_p1 import run_single_fit

PLANETOID_DS = ("Cora", "Citeseer", "Pubmed")
SUB_MODES = (
    "sub_no_3hop_anc",
    "sub_no_loo_debias",
    "sub_no_hub_pen",
    "sub_no_soft_cap",
    "sub_no_tvd_cons",
    "sub_no_tvd_asym",
    "sub_no_tvd_ln",
)
TAUS = (0.05, 0.15, 0.25, 0.50, 1.00, 5.00)


def run_worker(dataset: str, seed: int):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    torch.set_num_threads(2)
    x, train, valid, hashes = load_any_dataset(dataset, seed, device, FORMAL_ROOT)
    full_adj = adjacency(train, len(x))
    deg_np = full_adj.storage.rowcount().detach().cpu().numpy()

    host_ck_path = FORMAL_ROOT / "hosts" / f"{dataset}_B0_e100_s{seed}" / "best.ckpt"
    assert host_ck_path.exists(), f"Missing formal host: {host_ck_path}"
    host_ck = torch.load(host_ck_path, map_location=device, weights_only=False)

    out_sub = SUPP_ROOT / "v100_clean_planetoid" / "p1_2c_sub" / dataset / f"s{seed}"
    out_tau = SUPP_ROOT / "v100_clean_planetoid" / "p1_5_tau" / dataset / f"s{seed}"
    out_sub.mkdir(parents=True, exist_ok=True)
    out_tau.mkdir(parents=True, exist_ok=True)

    for m in SUB_MODES:
        run_single_fit(
            dataset, seed, m, out_sub, m,
            x, train, valid, full_adj, deg_np, hashes, host_ck,
            force=False,
        )

    for tau in TAUS:
        run_single_fit(
            dataset, seed, "savc_v2_full", out_tau, f"tau_{tau}",
            x, train, valid, full_adj, deg_np, hashes, host_ck,
            anc_prior=tau, epochs_override=20, force=False,
        )


def collect_clean() -> Dict[str, Any]:
    root = SUPP_ROOT / "v100_clean_planetoid"
    out = dict(p1_2c_sub=[], p1_5_tau=[])
    for st in ("p1_2c_sub", "p1_5_tau"):
        st_dir = root / st
        if not st_dir.exists():
            continue
        for p in sorted(st_dir.rglob("*.json")):
            out[st].append(json.loads(p.read_text(encoding="utf8")))
    atomic_write_json(SUPP_ROOT / "planetoid_clean_p1_2c_5b.json", out)
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--worker", action="store_true")
    p.add_argument("--detach", action="store_true")
    p.add_argument("--dataset", type=str)
    p.add_argument("--seed", type=int)
    args = p.parse_args()

    if args.detach:
        (SUPP_ROOT / "logs").mkdir(parents=True, exist_ok=True)
        log = (SUPP_ROOT / "logs" / "clean_planetoid_controller.log").open("w", encoding="utf8")
        proc = subprocess.Popen(
            [PYTHON_BIN, str(SUPP_ROOT / "fix_planetoid_v100.py")],
            cwd=str(SUPP_ROOT),
            stdin=subprocess.DEVNULL,
            stdout=log,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
        print("DETACHED_PID", proc.pid, flush=True)
        return

    if args.worker:
        run_worker(args.dataset, args.seed)
        return

    t0 = time.perf_counter()
    jobs = [(ds, s) for ds in ("Pubmed", "Citeseer", "Cora") for s in (0, 1, 2)]
    (SUPP_ROOT / "logs").mkdir(parents=True, exist_ok=True)
    status = dict(state="RUNNING", completed=0, total=len(jobs), failed=0, elapsed_seconds=0.0, test=False)
    atomic_write_json(SUPP_ROOT / "STATUS_CLEAN_PLANETOID.json", status)

    def launch(job):
        ds, s = job
        log_p = SUPP_ROOT / "logs" / f"clean_planetoid_{ds}_s{s}.log"
        cmd = [
            PYTHON_BIN, str(SUPP_ROOT / "fix_planetoid_v100.py"),
            "--worker", "--dataset", ds, "--seed", str(s),
        ]
        with log_p.open("a", encoding="utf8") as lf:
            rc = subprocess.run(cmd, stdout=lf, stderr=lf).returncode
        return ds, s, rc

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        futs = [pool.submit(launch, j) for j in jobs]
        for fut in concurrent.futures.as_completed(futs):
            ds, s, rc = fut.result()
            if rc != 0:
                status["failed"] += 1
                status["last_failed"] = f"{ds}/s{s}"
            else:
                status["completed"] += 1
                status["last_completed"] = f"{ds}/s{s}"
            status["elapsed_seconds"] = round(time.perf_counter() - t0, 1)
            atomic_write_json(SUPP_ROOT / "STATUS_CLEAN_PLANETOID.json", status)
            collect_clean()
            print(f"CLEAN_PLANETOID_JOB {ds}/s{s} rc={rc} elapsed={status['elapsed_seconds']}s", flush=True)

    res = collect_clean()
    status["state"] = "COMPLETED" if status["failed"] == 0 else "FAILED"
    status["sub_fits"] = len(res["p1_2c_sub"])
    status["tau_fits"] = len(res["p1_5_tau"])
    status["elapsed_seconds"] = round(time.perf_counter() - t0, 1)
    atomic_write_json(SUPP_ROOT / "STATUS_CLEAN_PLANETOID.json", status)
    print(
        f"PLANETOID_CLEAN_DONE sub={len(res['p1_2c_sub'])} tau={len(res['p1_5_tau'])} "
        f"failed={status['failed']} elapsed={status['elapsed_seconds']}s",
        flush=True,
    )
    assert status["failed"] == 0, f"Failed {status['failed']} jobs"


if __name__ == "__main__":
    main()
