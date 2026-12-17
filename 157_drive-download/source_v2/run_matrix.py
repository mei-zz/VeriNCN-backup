"""Run a bounded, restartable matrix; lock every chosen checkpoint before test."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

from summarize_jsc import summarize


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=("pilot", "formal"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--epochs", type=int, default=100)
    parser.add_argument("--test", action="store_true")
    args = parser.parse_args()
    out = args.output
    out.mkdir(parents=True, exist_ok=True)
    if args.stage == "pilot":
        cases = [(ds, arm, 0) for ds, arms in
                 (("Cora", ("B6", "B0", "B1", "B2", "B4", "B5")),
                  ("Pubmed", ("B6", "B0"))) for arm in arms]
        common = ["--epochs", "6", "--burnin", "2", "--pretrain", "2", "--dim", "64"]
    else:
        cases = [(ds, f"B{arm}", seed) for arms in ((0, 6), (4, 8, 2), (1, 5, 7, 3, 9))
                 for seed in (0, 1, 2) for ds in ("Cora", "Pubmed") for arm in arms]
        common = ["--epochs", str(args.epochs)]
    env = dict(os.environ, OMP_NUM_THREADS="2", MKL_NUM_THREADS="2")
    for ds, arm, seed in cases:
        run = out/f"{ds}_{arm}_s{seed}"
        if (run/"summary.json").exists():
            continue
        print(f"START {run}", flush=True)
        with (out/f"{run.name}.stdout.log").open("xb") as stdout:
            subprocess.run([sys.executable, "-u", "run_jsc.py", "--dataset", ds, "--arm", arm,
                            "--seed", str(seed), "--run", str(run), *common],
                           check=True, stdout=stdout, stderr=subprocess.STDOUT, env=env)
        print(f"DONE {run}", flush=True)
        save_report(out)
    if args.test:
        if args.stage != "formal":
            raise ValueError("Test is available only for the formal matrix")
        lock = out/"test_lock.json"
        if not lock.exists():
            rows = {}
            for ds, arm, seed in cases:
                run = out/f"{ds}_{arm}_s{seed}"
                summary = json.loads((run/"summary.json").read_text())
                ckpt = summary["best_checkpoint"]
                rows[str(run)] = {"checkpoint": ckpt, "sha256": hashlib.sha256((run/ckpt).read_bytes()).hexdigest()}
            with lock.open("x", encoding="utf8") as file:
                json.dump({"rule": "earliest maximum validation Hits@100, all arms frozen before test",
                           "checkpoints": rows}, file, indent=2)
        for run in json.loads(lock.read_text())["checkpoints"]:
            if not (Path(run)/"test_once.json").exists():
                with (Path(run)/"test.stdout.log").open("ab") as stdout:
                    subprocess.run([sys.executable, "-u", "run_jsc.py", "--run", run,
                                    "--test-lock", str(lock)], check=True, stdout=stdout,
                                   stderr=subprocess.STDOUT, env=env)
                print(f"TEST DONE {run}", flush=True)
    save_report(out)
    (out/"COMPLETE").touch(exist_ok=True)


def save_report(out):
    temporary = out/"report.tmp"
    temporary.write_text(summarize(out), encoding="utf8")
    temporary.replace(out/"report.md")


if __name__ == "__main__":
    main()
