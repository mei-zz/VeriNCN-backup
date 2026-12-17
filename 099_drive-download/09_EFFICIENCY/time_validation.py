"""Frozen validation-only timing audit for PAPER_EXPERIMENTS_FINAL_01.

This script does not train, tune, select, or load test candidates. It performs
five warmups and five measured validation inference passes for seed 0 of each
predeclared main model/dataset pair, as required by FINAL_PROTOCOL_LOCK.md.
"""
from __future__ import annotations

import gc
import json
import os
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TASK = ROOT / "result/PAPER_FINAL_EXPERIMENTS"
sys.path.insert(0, str(ROOT / "HYPERGRAPH_RESEARCH/PAPER_FINAL_EXPERIMENTS/scripts"))
import campaign as c  # noqa: E402


def atomic_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, indent=2, sort_keys=True), encoding="utf-8")
    os.replace(tmp, path)


def main() -> None:
    if not (TASK / "TEST_OPEN_STARTED.json").is_file():
        raise RuntimeError("Timing audit is post-gate only; final test must have completed first")
    final_test = json.loads((TASK / "03_MAIN_RESULTS/FINAL_TEST_RESULTS.json").read_text())
    if final_test.get("state") != "COMPLETE" or final_test.get("test_used_for_model_selection") is not False:
        raise RuntimeError("Frozen final test pass is not complete")

    c.install()
    torch = c.V.torch
    try:
        import psutil
        process = psutil.Process()
    except Exception:
        process = None

    records = []
    for ds in c.CORE:
        data_arrays = c.input_arrays("SCREEN", ds)
        train_store = c.V.Store("FINAL", ds, "train", 0)
        valid_store = c.V.Store("FINAL", ds, "valid", 0)
        for variant in ("B0", "B1", "B4", "B6"):
            c.CURRENT_VARIANT = variant
            arm = c.variant_arm(variant)
            model, pred, _opt, data, _tr, _scope, _aux, _initial, _baseparams, _hashes = c.V.make(
                "FINAL", ds, 0, arm, {"train": train_store, "valid": valid_store}
            )
            job = c.job("FINAL", ds, 0, arm)
            result = c.read(job / "result.json")
            checkpoint = torch.load(job / "final.pt", map_location="cuda", weights_only=False)
            model.load_state_dict(checkpoint["model"])
            pred.load_state_dict(checkpoint["pred"])
            if hasattr(pred, "set_store"):
                pred.set_store(valid_store)
            model.eval()
            pred.eval()

            peak_cpu = 0
            monitor_stop = threading.Event()

            def sample_cpu() -> None:
                nonlocal peak_cpu
                if process is None:
                    return
                while not monitor_stop.is_set():
                    try:
                        peak_cpu = max(peak_cpu, int(process.memory_info().rss))
                    except Exception:
                        pass
                    monitor_stop.wait(0.01)

            monitor = threading.Thread(target=sample_cpu, daemon=True)
            monitor.start()

            def score_once() -> tuple[float, dict]:
                torch.cuda.synchronize()
                start = time.perf_counter()
                with torch.no_grad():
                    metrics, _ps, _ns = c.V.evaluate(model, pred, data, data_arrays)
                torch.cuda.synchronize()
                return time.perf_counter() - start, metrics

            try:
                for _ in range(5):
                    score_once()
                elapsed = []
                metrics = None
                gpu_peaks = []
                for _ in range(5):
                    torch.cuda.reset_peak_memory_stats()
                    seconds, metrics = score_once()
                    elapsed.append(float(seconds))
                    gpu_peaks.append(float(torch.cuda.max_memory_allocated() / (1024 ** 2)))
                if process is not None:
                    peak_cpu = max(peak_cpu, int(process.memory_info().rss))
            finally:
                monitor_stop.set()
                monitor.join(timeout=1)

            records.append({
                "dataset": ds,
                "variant": variant,
                "arm": arm,
                "seed": 0,
                "warmup_trials": 5,
                "measured_trials": 5,
                "validation_inference_seconds": elapsed,
                "median_validation_inference_seconds": float(sorted(elapsed)[len(elapsed) // 2]),
                "mean_validation_inference_seconds": float(sum(elapsed) / len(elapsed)),
                "peak_gpu_mb_during_measured_trials": max(gpu_peaks),
                "sampled_process_rss_peak_bytes": peak_cpu or None,
                "parameters_added": result.get("added_parameters"),
                "validation_mrr_rechecked_descriptively": metrics.get("mrr") if metrics else None,
                "test_opened_by_this_script": False,
                "training_or_model_selection": False,
            })
            del model, pred, checkpoint
            gc.collect()
            torch.cuda.empty_cache()

    atomic_json(TASK / "09_EFFICIENCY/VALIDATION_TIMING.json", {
        "state": "COMPLETE",
        "protocol": "seed 0; five untimed warmups followed by five measured validation inference trials; identical V100; frozen checkpoints; no training or model selection",
        "datasets": list(c.CORE),
        "variants": {"B0": "M0/NCNC", "B1": "M1/NCNC+R-HSPE", "B4": "M2/uniform R-G-P", "B6": "M3/DSR"},
        "test_opened_by_this_script": False,
        "records": records,
    })
    print("VALIDATION_TIMING_COMPLETE", len(records), flush=True)


if __name__ == "__main__":
    main()
