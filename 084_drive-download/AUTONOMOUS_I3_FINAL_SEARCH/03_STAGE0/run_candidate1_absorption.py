#!/usr/bin/env python3
"""Label-blind, inference-only Stage 0 for the DSR score-product candidate."""
import os
os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("MKL_NUM_THREADS", "2")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")

import hashlib
import importlib.util
import json
import math
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
TASK = ROOT / "AUTONOMOUS_I3_FINAL_SEARCH" / "03_STAGE0"
RUNTIME = ROOT / "result" / "PAPER_FINAL_EXPERIMENTS" / "runtime" / "dsr32"
DATA_ROOT = ROOT / "HYPERGRAPH_RESEARCH" / "PBD_V30B" / "sealed_inputs"
DATASETS = ("cora", "pubmed", "citeseer")


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def safe_inputs(phase, ds):
    """Read only node features and the visible training edge list."""
    if phase != "FINAL" or ds not in DATASETS:
        raise AssertionError("UNEXPECTED_INPUT_REQUEST")
    path = (ROOT / "HYPERGRAPH_RESEARCH" / "DSR_V32" / "sealed_inputs" / f"{ds}.npz") if ds == "citeseer" else (DATA_ROOT / f"{ds}.npz")
    with np.load(path, allow_pickle=False) as z:
        if "x" not in z.files or "train" not in z.files:
            raise AssertionError("MISSING_TRAIN_ONLY_MEMBERS")
        return {"x": z["x"].copy(), "train": z["train"].copy()}


def import_run32():
    path = ROOT / "HYPERGRAPH_RESEARCH" / "DSR_V32" / "scripts" / "run32.py"
    spec = importlib.util.spec_from_file_location("stage0_frozen_run32", path)
    module = importlib.util.module_from_spec(spec)
    import sys
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def polynomial_design(x):
    """Intercept + standardized linear and unique quadratic terms."""
    n, d = x.shape
    cols = [np.ones(n, dtype=np.float64)]
    cols.extend(x[:, j] for j in range(d))
    cols.extend(x[:, j] * x[:, k] for j in range(d) for k in range(j, d))
    return np.column_stack(cols)


def correlation_matrix(x):
    x = np.asarray(x, dtype=np.float64)
    out = []
    for i in range(x.shape[1]):
        row = []
        for j in range(x.shape[1]):
            si, sj = float(np.std(x[:, i])), float(np.std(x[:, j]))
            row.append(float(np.corrcoef(x[:, i], x[:, j])[0, 1]) if si > 0 and sj > 0 else None)
        out.append(row)
    return out


def crossfit_residual(y, conditioning, keys, folds=5, ridge=1.0):
    """Fixed label-free OOF ridge surrogate; all preprocessing is fold-local."""
    y = np.asarray(y, dtype=np.float64)
    conditioning = np.asarray(conditioning, dtype=np.float64)
    keys = np.asarray(keys, dtype=np.int64)
    fold_id = np.empty(len(keys), dtype=np.int64)
    for i, key in enumerate(keys):
        digest = hashlib.sha256(("I3-STAGE0-FOLD/" + str(int(key))).encode()).digest()
        fold_id[i] = int.from_bytes(digest[:4], "little") % folds
    pred = np.full(len(y), np.nan, dtype=np.float64)
    fold_stats = []
    for fold in range(folds):
        tr = fold_id != fold
        te = ~tr
        if tr.sum() <= conditioning.shape[1] + 2 or not te.any():
            continue
        mu = conditioning[tr].mean(0)
        sd = conditioning[tr].std(0)
        sd[sd < 1e-10] = 1.0
        xtr = np.clip((conditioning[tr] - mu) / sd, -8.0, 8.0)
        xte = np.clip((conditioning[te] - mu) / sd, -8.0, 8.0)
        phi_tr = polynomial_design(xtr)
        phi_te = polynomial_design(xte)
        # Fold-local scaling of non-intercept basis coordinates.
        pmu = phi_tr[:, 1:].mean(0)
        psd = phi_tr[:, 1:].std(0)
        psd[psd < 1e-10] = 1.0
        phi_tr = np.column_stack((np.ones(tr.sum()), (phi_tr[:, 1:] - pmu) / psd))
        phi_te = np.column_stack((np.ones(te.sum()), (phi_te[:, 1:] - pmu) / psd))
        ymu = y[tr].mean()
        ysd = y[tr].std()
        if ysd < 1e-12:
            pred[te] = ymu
            fold_stats.append({"fold": fold, "train_n": int(tr.sum()), "test_n": int(te.sum()), "target_train_std": float(ysd)})
            continue
        yt = (y[tr] - ymu) / ysd
        gram = phi_tr.T @ phi_tr
        penalty = np.eye(gram.shape[0], dtype=np.float64) * ridge
        penalty[0, 0] = 0.0
        coef = np.linalg.solve(gram + penalty, phi_tr.T @ yt)
        pred[te] = ymu + ysd * (phi_te @ coef)
        fold_stats.append({"fold": fold, "train_n": int(tr.sum()), "test_n": int(te.sum()), "target_train_std": float(ysd)})
    valid = np.isfinite(pred)
    if valid.sum() != len(y):
        return {"state": "INSUFFICIENT_FOLDS", "n": int(len(y)), "predicted_n": int(valid.sum()), "folds": fold_stats}
    var = float(np.var(y))
    mse = float(np.mean((y - pred) ** 2))
    return {
        "state": "PASS",
        "n": int(len(y)),
        "folds": fold_stats,
        "fold_assignment_sha256": hashlib.sha256(fold_id.tobytes()).hexdigest(),
        "target_variance": var,
        "oof_mse": mse,
        "oof_residual_mse_over_target_variance": (mse / var) if var > 0 else None,
        "oof_r2": (1.0 - mse / var) if var > 0 else None,
        "surrogate": "degree-2 polynomial features of six router-context coordinates plus frozen M3 score; fixed ridge=1; fold-local scaling; deterministic key-hash 5-fold",
    }


def run_dataset(v, ds):
    torch = v.torch
    torch.set_num_threads(2)
    safe = safe_inputs("FINAL", ds)
    input_hashes = {
        "x_sha256": hashlib.sha256(np.ascontiguousarray(safe["x"]).tobytes()).hexdigest(),
        "train_edges_sha256": hashlib.sha256(np.ascontiguousarray(safe["train"]).tobytes()).hexdigest(),
        "sealed_archive_sha256": sha256((ROOT / "HYPERGRAPH_RESEARCH" / "DSR_V32" / "sealed_inputs" / f"{ds}.npz") if ds == "citeseer" else (DATA_ROOT / f"{ds}.npz")),
    }
    cache_hashes = {
        "train_candidate_features": sha256(RUNTIME / "data" / "FINAL" / ds / "train_features.npz"),
        "train_path_features": sha256(RUNTIME / "features" / "FINAL" / ds / "train.npz"),
        "train_router_context": sha256(RUNTIME / "router_features" / "FINAL" / ds / "train_context_raw.npz"),
        "train_router_scaler_seed0": sha256(RUNTIME / "router_features" / "FINAL" / ds / "norm_seed0.json"),
    }
    v.inputs = safe_inputs
    v.common = lambda phase, dataset: RUNTIME / "data" / "FINAL" / dataset
    v.pbd_folder = lambda phase, dataset: RUNTIME / "features" / "FINAL" / dataset
    v.ctx_folder = lambda phase, dataset: RUNTIME / "router_features" / "FINAL" / dataset
    store = v.Store("FINAL", ds, "train", 0)
    model, pred, _opt, data, _tr, _scope, _a, _initial, _baseparams, _hashes = v.make(
        "FINAL", ds, 0, "A6", {"train": store, "valid": store}
    )
    pred.set_store(store)
    ckpt_path = RUNTIME / "training" / "FINAL" / ds / "seed_0" / "B6" / "final.pt"
    checkpoint_hash = sha256(ckpt_path)
    checkpoint = torch.load(ckpt_path, map_location="cuda", weights_only=True)
    if checkpoint.get("epoch") != 5 or checkpoint.get("arm") != "A6":
        raise AssertionError("UNEXPECTED_FIXED_CHECKPOINT")
    model.load_state_dict(checkpoint["model"], strict=True)
    pred.load_state_dict(checkpoint["pred"], strict=True)
    del checkpoint
    model.eval(); pred.eval()

    keys = store.keys.detach().cpu().numpy().astype(np.int64, copy=False)
    if len(np.unique(keys)) != len(keys) or len(keys) < 50:
        raise AssertionError("INVALID_TRAIN_CANDIDATE_KEYS")
    n = len(safe["x"])
    pair_array = np.column_stack((keys // n, keys % n)).astype(np.int64, copy=False)
    if np.any(pair_array[:, 0] >= pair_array[:, 1]):
        raise AssertionError("NONCANONICAL_TRAIN_CANDIDATES")

    outputs_alpha, outputs_raw, outputs_host, outputs_m3 = [], [], [], []
    torch.cuda.synchronize()
    start = time.perf_counter()
    with torch.inference_mode():
        h = model(data.x, data.adj_t)
        for start_idx in range(0, len(pair_array), 8192):
            pairs = torch.as_tensor(pair_array[start_idx:start_idx + 8192], dtype=torch.long, device="cuda")
            edges = pairs.T.contiguous()
            alpha = pred.alpha(pairs)
            raw = torch.stack([branch(pairs) for branch in pred.branches], dim=1)
            host = pred.base(h, data.adj_t, edges).reshape(-1)
            m3 = host + (alpha * raw).sum(1)
            outputs_alpha.append(alpha.detach().cpu().numpy())
            outputs_raw.append(raw.detach().cpu().numpy())
            outputs_host.append(host.detach().cpu().numpy())
            outputs_m3.append(m3.detach().cpu().numpy())
    torch.cuda.synchronize()
    inference_seconds = time.perf_counter() - start
    alpha = np.concatenate(outputs_alpha).astype(np.float64)
    raw = np.concatenate(outputs_raw).astype(np.float64)
    host = np.concatenate(outputs_host).astype(np.float64)
    m3 = np.concatenate(outputs_m3).astype(np.float64)
    context = store.raw_context.astype(np.float64)
    if not (len(context) == len(keys) == len(raw)):
        raise AssertionError("TRAIN_KEY_ALIGNMENT_FAILURE")
    if not np.isfinite(np.column_stack((alpha, raw, host, m3, context))).all():
        raise AssertionError("NONFINITE_OUTPUT")

    # Endpoint-swap checks use only training keys and frozen candidate-masked features.
    sample_n = min(1024, len(pair_array))
    sample = torch.as_tensor(pair_array[:sample_n], dtype=torch.long, device="cuda")
    swapped = sample.flip(1)
    with torch.inference_mode():
        swap_alpha_error = float((pred.alpha(sample) - pred.alpha(swapped)).abs().max().item())
        swap_branch_errors = [float((branch(sample) - branch(swapped)).abs().max().item()) for branch in pred.branches]
    if swap_alpha_error > 1e-7 or max(swap_branch_errors, default=0.0) > 1e-6:
        raise AssertionError("ENDPOINT_SYMMETRY_FAILURE")

    mu = raw.mean(0)
    sd = raw.std(0)
    z = np.tanh((raw - mu) / np.maximum(sd, 1e-8))
    products = {
        "R_G": z[:, 0] * z[:, 1],
        "R_P": z[:, 0] * z[:, 2],
        "G_P": z[:, 1] * z[:, 2],
    }
    conditioning = np.column_stack((context, m3))
    product_rows = {}
    for name, values in products.items():
        residual = crossfit_residual(values, conditioning, keys)
        product_rows[name] = {
            "std": float(np.std(values)),
            "unique_fraction_1e-6": float(len(np.unique(np.round(values, 6))) / len(values)),
            "fraction_abs_gt_1e-3": float(np.mean(np.abs(values) > 1e-3)),
            "correlation_with_M3_score": float(np.corrcoef(values, m3)[0, 1]) if np.std(values) > 0 and np.std(m3) > 0 else None,
            "oof_absorption": residual,
        }
    return {
        "dataset": ds,
        "checkpoint": {"path": str(ckpt_path.relative_to(ROOT)), "sha256": checkpoint_hash, "epoch": 5, "arm": "A6/B6 full DSR"},
        "input_hashes": input_hashes,
        "train_only_cache_sha256": cache_hashes,
        "population": {"source": "training-only candidate keys", "unique_candidates": int(len(keys)), "validation_or_test_arrays_loaded": False, "candidate_labels_loaded": False},
        "inference_only": True,
        "elapsed_inference_seconds": float(inference_seconds),
        "router_alpha_mean": alpha.mean(0).tolist(),
        "router_alpha_std": alpha.std(0).tolist(),
        "expert_logit_mean": mu.tolist(),
        "expert_logit_std": sd.tolist(),
        "NCNC_host_score_std": float(np.std(host)),
        "M3_score_std": float(np.std(m3)),
        "context_score_correlation_matrix": correlation_matrix(np.column_stack((context, m3))),
        "endpoint_swap_max_abs_error": {"alpha": swap_alpha_error, "branches": swap_branch_errors},
        "products": product_rows,
    }


def main():
    if Path.cwd().resolve() != ROOT.resolve() or ROOT.name != "DCDLP-main" or not (ROOT / "src" / "dcdlp").is_dir():
        raise SystemExit("WORKSPACE_IDENTITY_FAIL")
    if not __import__("torch").cuda.is_available():
        raise SystemExit("CUDA_REQUIRED_FOR_FROZEN_INFERENCE")
    import torch
    TASK.mkdir(parents=True, exist_ok=True)
    os.environ["NUMBA_CACHE_DIR"] = str(TASK / "numba_cache")
    (TASK / "numba_cache").mkdir(parents=True, exist_ok=True)
    v = import_run32()
    results = {}
    for ds in DATASETS:
        results[ds] = run_dataset(v, ds)
        partial = {
            "state": "PARTIAL_DATASETS_COMPLETE",
            "task": "AUTONOMOUS_I3_FINAL_SEARCH_CANDIDATE1_STAGE0",
            "workspace": "DCDLP-main",
            "completed_datasets": list(results),
            "datasets": results,
            "validation_opened": False,
            "test_opened": False,
            "labels_loaded": False,
        }
        ptmp = TASK / "CANDIDATE1_ABSORPTION_PARTIAL.json.tmp"
        ptmp.write_text(json.dumps(partial, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        ptmp.replace(TASK / "CANDIDATE1_ABSORPTION_PARTIAL.json")
        print("STAGE0_DATASET_COMPLETE", ds, results[ds]["population"]["unique_candidates"], flush=True)
    source_paths = [
        ROOT / "HYPERGRAPH_RESEARCH" / "DSR_V32" / "scripts" / "run32.py",
        ROOT / "HYPERGRAPH_RESEARCH" / "PBD_V30B" / "scripts" / "run30b.py",
        ROOT / "HYPERGRAPH_RESEARCH" / "DA_NBR_V30A" / "scripts" / "run30.py",
        ROOT / "HYPERGRAPH_RESEARCH" / "DA_NBR_V30A" / "scripts" / "precheck.py",
        ROOT / "HYPERGRAPH_RESEARCH" / "PAPER_SPRINT_01" / "scripts" / "sprint01.py",
        ROOT / "HYPERGRAPH_RESEARCH" / "R_HSPE_STRONG_BACKBONE_V17_4" / "scripts" / "strong174.py",
        ROOT / "HYPERGRAPH_RESEARCH" / "R_HSPE_BENCHMARK_V17_3" / "scripts" / "benchmark173.py",
    ]
    output = {
        "state": "COMPLETE",
        "task": "AUTONOMOUS_I3_FINAL_SEARCH_CANDIDATE1_STAGE0",
        "workspace": "DCDLP-main",
        "protocol": "CANDIDATE1_ABSORPTION_PROTOCOL.md",
        "protocol_sha256": sha256(TASK / "CANDIDATE1_ABSORPTION_PROTOCOL.md"),
        "script_sha256": sha256(Path(__file__)),
        "source_sha256": {str(p.relative_to(ROOT)): sha256(p) for p in source_paths},
        "runtime": {"torch": torch.__version__, "cuda": torch.version.cuda, "gpu": torch.cuda.get_device_name(0)},
        "no_training": True,
        "validation_opened": False,
        "test_opened": False,
        "labels_loaded": False,
        "datasets": results,
        "interpretation_limit": "in-sample label-free geometry only; not conditional-independence proof, predictive evidence, or novelty evidence",
    }
    out = TASK / "CANDIDATE1_ABSORPTION_RESULTS.json"
    tmp = out.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(output, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    tmp.replace(out)
    print("STAGE0_COMPLETE", str(out.relative_to(ROOT)), flush=True)


if __name__ == "__main__":
    main()
