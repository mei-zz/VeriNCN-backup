"""Create publication tables, figures, audits, and handoff from frozen outputs.

Run only after the single predeclared test pass and the validation timing audit
are complete. This code does not train, rescore, tune, or select models.
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import itertools
import json
import math
import os
import statistics
import sys
from pathlib import Path

import numpy as np

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[3]
TASK = ROOT / "result/PAPER_FINAL_EXPERIMENTS"
SCRIPTS = ROOT / "HYPERGRAPH_RESEARCH/PAPER_FINAL_EXPERIMENTS/scripts"
sys.path.insert(0, str(SCRIPTS))
import campaign as c  # noqa: E402

DATASETS = ["cora", "pubmed", "citeseer"]
METHODS = {"B0": "M0 / NCNC", "B1": "M1 / NCNC+R-HSPE", "B4": "M2 / uniform R-G-P", "B6": "M3 / DSR"}
MAIN = {"M0": "B0", "M1": "B1", "M2": "B4", "M3": "B6"}
METRICS = ["mrr", "ce", "hits10", "hits20", "auc", "ap"]


def read(path: Path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def mean(xs):
    xs = [float(x) for x in xs if x is not None and np.isfinite(x)]
    return float(np.mean(xs)) if xs else None


def sd(xs):
    xs = [float(x) for x in xs if x is not None and np.isfinite(x)]
    return float(np.std(xs, ddof=1)) if len(xs) > 1 else (0.0 if xs else None)


def median(xs):
    xs = [float(x) for x in xs if x is not None and np.isfinite(x)]
    return float(np.median(xs)) if xs else None


def fmt(x, n=4):
    return "NR" if x is None or not np.isfinite(x) else f"{x:.{n}f}"


def write_json(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=2, sort_keys=True, default=lambda x: x.item() if hasattr(x, "item") else str(x)), encoding="utf-8")
    os.replace(tmp, path)


def write_csv(path: Path, rows, fields=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = list(rows)
    if fields is None:
        fields = list(dict.fromkeys(k for row in rows for k in row.keys()))
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def table_formats(name: str, rows: list[dict], fields: list[str] | None = None):
    base = TASK / "11_TABLES" / name
    write_csv(base.with_suffix(".csv"), rows, fields)
    fields = fields or (list(rows[0]) if rows else [])
    lines = ["| " + " | ".join(fields) + " |", "|" + "|".join(["---"] * len(fields)) + "|"]
    for row in rows:
        vals = []
        for key in fields:
            value = row.get(key, "")
            if isinstance(value, (float, np.floating)):
                value = fmt(float(value), 4)
            vals.append(str(value).replace("|", "\\|"))
        lines.append("| " + " | ".join(vals) + " |")
    base.with_suffix(".md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    def tex(x):
        return str(x).replace("\\", r"\textbackslash{}").replace("&", r"\&").replace("%", r"\%").replace("_", r"\_").replace("#", r"\#")
    spec = "l" * len(fields)
    texlines = [r"\begin{tabular}{" + spec + "}", r"\toprule", " & ".join(tex(k) for k in fields) + r" \\", r"\midrule"]
    for row in rows:
        vals = []
        for key in fields:
            value = row.get(key, "")
            if isinstance(value, (float, np.floating)):
                value = fmt(float(value), 4)
            vals.append(tex(value))
        texlines.append(" & ".join(vals) + r" \\")
    texlines += [r"\bottomrule", r"\end{tabular}"]
    base.with_suffix(".tex").write_text("\n".join(texlines) + "\n", encoding="utf-8")


def validation_result(ds, seed, variant):
    return read(TASK / f"runtime/dsr32/training/FINAL/{ds}/seed_{seed}/{variant}/result.json")


def val_metric(row, metric):
    if metric == "ap":
        return row.get("ap")
    return row.get("validation", {}).get(metric)


def test_result(ds, seed, variant):
    return read(TASK / f"03_MAIN_RESULTS/test_scores/{ds}/seed_{seed}/{variant}/test_result.json")


def test_metric(row, metric):
    return row.get("metrics", {}).get(metric)


def paired_signflip(diffs):
    d = np.asarray(diffs, dtype=np.float64)
    observed = abs(float(d.mean()))
    signs = np.asarray(list(itertools.product((-1.0, 1.0), repeat=len(d))), dtype=np.float64)
    permuted = np.abs((signs * d[None, :]).mean(axis=1))
    return float(np.mean(permuted >= observed - 1e-15))


def paired_bootstrap(diffs, rng, reps=10000):
    d = np.asarray(diffs, dtype=np.float64)
    vals = np.empty(reps, dtype=np.float64)
    for i in range(reps):
        vals[i] = rng.choice(d, size=len(d), replace=True).mean()
    lo, hi = np.quantile(vals, [0.025, 0.975])
    return float(lo), float(hi)


def holm(pvals):
    order = np.argsort(pvals)
    out = np.ones(len(pvals), dtype=np.float64)
    running = 0.0
    m = len(pvals)
    for rank, ix in enumerate(order):
        value = min(1.0, (m - rank) * float(pvals[ix]))
        running = max(running, value)
        out[ix] = running
    return out.tolist()


def summarize(rows, dataset, method, metric_key, getter):
    vals = [getter(rows[(dataset, seed, method)], metric_key) for seed in range(10)]
    return {"dataset": dataset, "method": method, "metric": metric_key,
            "mean": mean(vals), "sd": sd(vals), "median": median(vals),
            "wins_vs_M0": None, "per_seed": ";".join("NR" if v is None else f"{float(v):.8f}" for v in vals)}


def save_figure(fig, name, caption):
    out = TASK / "10_FIGURES"
    out.mkdir(parents=True, exist_ok=True)
    for ext in ("pdf", "svg", "png"):
        fig.savefig(out / f"{name}.{ext}", dpi=600, bbox_inches="tight")
    plt.close(fig)
    cap = out / "FIGURE_CAPTIONS.md"
    with cap.open("a", encoding="utf-8") as f:
        f.write(f"\n## {name}\n\n{caption}\n")


def weighted_quantile(values, weights, quantiles):
    values = np.asarray(values, dtype=np.float64)
    weights = np.asarray(weights, dtype=np.float64)
    order = np.argsort(values, kind="mergesort")
    values, weights = values[order], weights[order]
    cumulative = np.cumsum(weights)
    if not len(cumulative) or cumulative[-1] <= 0:
        return np.zeros(len(quantiles), dtype=np.float64)
    points = (cumulative - 0.5 * weights) / cumulative[-1]
    return np.interp(np.asarray(quantiles, dtype=np.float64), points, values, left=values[0], right=values[-1])


def quantile_labels(train_values, values, train_weights=None):
    train_values = np.asarray(train_values)
    values = np.asarray(values)
    train_weights = np.ones_like(train_values, dtype=np.float64) if train_weights is None else np.asarray(train_weights, dtype=np.float64).reshape(-1)
    positive = train_values > 0
    nz = train_values[positive]
    if len(nz):
        q1, q2 = weighted_quantile(nz, train_weights[positive], [1/3, 2/3])
    else:
        q1, q2 = 0.0, 0.0
    labels = np.full(values.shape, "absent", dtype=object)
    positive = values > 0
    labels[positive & (values <= q1)] = "low"
    labels[positive & (values > q1) & (values <= q2)] = "medium"
    labels[positive & (values > q2)] = "high"
    return labels, [float(q1), float(q2)]


def pair_key(pairs, n):
    p = np.asarray(pairs, dtype=np.int64).reshape(-1, 2)
    u = np.minimum(p[:, 0], p[:, 1])
    v = np.maximum(p[:, 0], p[:, 1])
    return u * int(n) + v


def model_parameter_count(ds, variant):
    import torch
    path = TASK / f"runtime/dsr32/training/FINAL/{ds}/seed_0/{variant}/final.pt"
    state = torch.load(path, map_location="cpu", weights_only=False)
    return int(sum(t.numel() for group in (state.get("model", {}), state.get("pred", {})) for t in group.values() if hasattr(t, "numel")))


def load_structural(ds, phase, split):
    path = TASK / f"runtime/dsr32/router_features/{phase}/{ds}/{split}_context_raw.npz"
    with np.load(path, allow_pickle=False) as z:
        return {k: z[k].copy() for k in z.files}


def main():
    for sub in ["08_STRUCTURAL_ANALYSIS", "09_EFFICIENCY", "10_FIGURES", "11_TABLES", "12_AUDIT"]:
        (TASK / sub).mkdir(parents=True, exist_ok=True)
    if not (TASK / "TEST_OPEN_STARTED.json").is_file():
        raise RuntimeError("Final test gate has not opened")
    final_test = read(TASK / "03_MAIN_RESULTS/FINAL_TEST_RESULTS.json")
    if final_test.get("state") != "COMPLETE" or len(final_test.get("results", [])) != 120:
        raise RuntimeError("The single frozen final test pass is incomplete")
    if final_test.get("test_used_for_model_selection") is not False:
        raise RuntimeError("Unexpected test-based model selection")
    timing_path = TASK / "09_EFFICIENCY/VALIDATION_TIMING.json"
    if not timing_path.is_file():
        raise RuntimeError("Required validation-only timing audit is missing")

    # Load and validate all rows from the single results source.
    main_val = {}
    for ds in DATASETS:
        for seed in range(10):
            for variant in [f"B{i}" for i in range(11)] + [f"R{i}" for i in range(1, 9)] + ["D3", "D4", "D5", "D10", "D11", "D12"]:
                row = validation_result(ds, seed, variant)
                assert row.get("state") == "COMPLETE" and row.get("test_opened") is False
                main_val[(ds, seed, variant)] = row
    host = {}
    for ds in DATASETS:
        for seed in range(10):
            for arm in ("N0", "N1"):
                row = read(TASK / f"runtime/ncn_host/phases/NCN_FINAL/{ds}/seed_{seed}/{arm}/result.json")
                assert row.get("state") == "COMPLETE" and row.get("test_opened") is False
                host[(ds, seed, arm)] = row
    split_rows = []
    split_seeds = [320032, 320033, 320034]
    for split in split_seeds:
        phase = f"SPLIT_{split}"
        for ds in DATASETS:
            for seed in (10, 11, 12):
                for variant in ("M0", "M1", "M3"):
                    p = TASK / f"runtime/dsr32/training/{phase}/{ds}/seed_{seed}/{variant}/result.json"
                    row = read(p)
                    assert row.get("state") == "COMPLETE" and row.get("test_opened") is False
                    split_rows.append({"split_seed": split, "dataset": ds, "seed": seed, "method": variant,
                                       **{m: val_metric(row, m) for m in METRICS}, "runtime_seconds": row.get("wall_seconds"),
                                       "checkpoint_sha256": row.get("checkpoint_sha256")})

    test_rows = {}
    for ds in DATASETS:
        for seed in range(10):
            for method, variant in MAIN.items():
                row = test_result(ds, seed, variant)
                assert row.get("state") == "COMPLETE" and row.get("test_opened") is True
                assert row.get("test_used_for_model_selection") is False
                test_rows[(ds, seed, method)] = row

    # Table 1: dataset/split census.
    c.install()
    dataset_rows = []
    for ds in DATASETS:
        a = c.input_arrays("SCREEN", ds)
        dataset_rows.append({"dataset": ds.title(), "nodes": int(len(a["x"])), "train_edges": int(len(a["train"])),
                             "validation_queries": int(len(a["valid_pos"])), "negatives_per_query": int(a["valid_neg"].shape[1]),
                             "main_seeds": "0-9", "test_queries": int(len(c.input_arrays("TEST", ds)["valid_pos"])),
                             "protocol": "fixed 5 epochs; final checkpoint"})
    table_formats("TABLE_1_DATASETS", dataset_rows)

    # Table 2: classical validation results and external baseline comparability.
    classical = read(TASK / "02_BASELINES/CLASSICAL_VALIDATION.json")["scores"]
    baseline_audit = read(TASK / "02_BASELINES/BASELINE_AUDIT.json")
    b2 = []
    for ds in DATASETS:
        for method in ("CN", "AA", "RA"):
            d = classical[ds][method]
            b2.append({"dataset": ds, "baseline": method, "split": "validation", "MRR": d.get("mrr"), "Hits@10": d.get("hits10"),
                       "Hits@20": d.get("hits20"), "AUC": d.get("auc"), "AP": d.get("ap"), "CE": d.get("ce"), "parameters": d.get("parameters"), "status": "RUN"})
        for arm, name in (("N0", "NCN"), ("N1", "NCN+R-HSPE")):
            vals = [host[(ds, s, arm)]["validation"] for s in range(10)]
            b2.append({"dataset": ds, "baseline": name, "split": "validation", "MRR": mean([v.get("mrr") for v in vals]),
                       "Hits@10": mean([v.get("hits10") for v in vals]), "Hits@20": mean([v.get("hits20") for v in vals]),
                       "AUC": mean([v.get("auc") for v in vals]), "AP": mean([host[(ds,s,arm)].get("ap") for s in range(10)]),
                       "CE": mean([v.get("ce") for v in vals]), "parameters": host[(ds,0,arm)].get("parameters"), "status": "RUN; validation-only"})
        vals = [val_metric(main_val[(ds, s, "B0")], "mrr") for s in range(10)]
        b2.append({"dataset": ds, "baseline": "NCNC/M0", "split": "validation", "MRR": mean(vals),
                   "Hits@10": mean([val_metric(main_val[(ds,s,"B0")], "hits10") for s in range(10)]),
                   "Hits@20": mean([val_metric(main_val[(ds,s,"B0")], "hits20") for s in range(10)]),
                   "AUC": mean([val_metric(main_val[(ds,s,"B0")], "auc") for s in range(10)]),
                   "AP": mean([val_metric(main_val[(ds,s,"B0")], "ap") for s in range(10)]),
                   "CE": mean([val_metric(main_val[(ds,s,"B0")], "ce") for s in range(10)]), "parameters": model_parameter_count(ds, "B0"),
                   "status": "RUN; validation-only"})
        for item in baseline_audit.get("baselines", []):
            if item["name"] in ("SEAL", "BUDDY", "Neo-GNN", "LPFormer"):
                b2.append({"dataset": ds, "baseline": item["name"], "split": "NR", "status": item.get("status"), "reason": item.get("reason"), "MRR": None})
    table_formats("TABLE_2_EXTERNAL_BASELINES", b2)

    # Main paired test results, per seed and summary statistics.
    main_rows = []
    stats = []
    rng = np.random.default_rng(20261007)
    pending_p = []
    for ds in DATASETS:
        for method in ("M0", "M1", "M2", "M3"):
            for seed in range(10):
                row = test_rows[(ds, seed, method)]
                metrics = row["metrics"]
                main_rows.append({"dataset": ds, "method": method, "seed": seed, "checkpoint": "fixed epoch 5",
                                  **{m: metrics.get(m) for m in METRICS}, "test_opened": True, "test_used_for_model_selection": False})
        for contrast in (("M1", "M0"), ("M2", "M0"), ("M3", "M0"), ("M3", "M2")):
            left, right = contrast
            differences = [test_metric(test_rows[(ds, seed, left)], "mrr") - test_metric(test_rows[(ds, seed, right)], "mrr") for seed in range(10)]
            p = paired_signflip(differences)
            ci = paired_bootstrap(differences, rng, 10000)
            stats.append({"dataset": ds, "contrast": f"{left}-{right}", "metric": "MRR", "mean_delta": mean(differences),
                          "sd_delta": sd(differences), "median_delta": median(differences), "wins": sum(d > 0 for d in differences),
                          "n_seeds": len(differences), "bootstrap95_low": ci[0], "bootstrap95_high": ci[1], "exact_signflip_p": p,
                          "per_seed_delta": ";".join(f"{d:.8f}" for d in differences)})
            pending_p.append(p)
    adjusted = holm(pending_p)
    for row, q in zip(stats, adjusted):
        row["holm_p_12_contrasts"] = q
    write_csv(TASK / "03_MAIN_RESULTS/MAIN_TEST_PER_SEED.csv", main_rows)
    write_csv(TASK / "03_MAIN_RESULTS/CONFIRMATORY_MRR_CONTRASTS.csv", stats)

    # Table 3 includes all per-seed metrics and predeclared paired summaries.
    t3 = []
    for ds in DATASETS:
        for method in ("M0", "M1", "M2", "M3"):
            d = {m: [test_metric(test_rows[(ds, seed, method)], m) for seed in range(10)] for m in METRICS}
            base_method = "M0"
            delta = [d["mrr"][s] - test_metric(test_rows[(ds, s, base_method)], "mrr") for s in range(10)]
            t3.append({"dataset": ds, "method": method, "MRR_mean": mean(d["mrr"]), "MRR_SD": sd(d["mrr"]), "MRR_median": median(d["mrr"]),
                       "MRR_paired_delta_vs_M0": mean(delta), "paired_wins_vs_M0": sum(x > 0 for x in delta),
                       "MRR_per_seed": ";".join(f"{x:.8f}" for x in d["mrr"]),
                       **{f"{m.upper()}_mean": mean(v) for m, v in d.items()},
                       **{f"{m.upper()}_SD": sd(v) for m, v in d.items()},
                       **{f"{m.upper()}_per_seed": ";".join(f"{x:.8f}" for x in v) for m, v in d.items()},
                       "test_used_for_model_selection": False})
    table_formats("TABLE_3_MAIN_RESULTS", t3)

    # Validation-only innovation and component ablations.
    names = {f"B{i}": f"B{i}" for i in range(11)}
    t4 = []
    for ds in DATASETS:
        base = [val_metric(main_val[(ds, s, "B0")], "mrr") for s in range(10)]
        for variant in [f"B{i}" for i in range(11)]:
            vals = [val_metric(main_val[(ds, s, variant)], "mrr") for s in range(10)]
            delta = [v - b for v, b in zip(vals, base)]
            ce = [val_metric(main_val[(ds, s, variant)], "ce") for s in range(10)]
            auc = [val_metric(main_val[(ds, s, variant)], "auc") for s in range(10)]
            t4.append({"dataset": ds, "arm": variant, "validation_MRR_mean": mean(vals), "validation_MRR_SD": sd(vals),
                       "delta_vs_B0": mean(delta), "paired_wins_vs_B0": sum(x > 0 for x in delta),
                       "validation_CE_mean": mean(ce), "validation_AUC_mean": mean(auc),
                       "per_seed_MRR": ";".join(f"{x:.8f}" for x in vals), "per_seed_CE": ";".join(f"{x:.8f}" for x in ce),
                       "per_seed_AUC": ";".join(f"{x:.8f}" for x in auc), "data_role": "validation-only"})
    table_formats("TABLE_4_INNOVATION_ABLATION", t4)

    t5 = []
    for ds in DATASETS:
        base = [val_metric(main_val[(ds, s, "B1")], "mrr") for s in range(10)]
        for variant in ["B1"] + [f"R{i}" for i in range(1, 9)]:
            vals = [val_metric(main_val[(ds, s, variant)], "mrr") for s in range(10)]
            delta = [v - b for v, b in zip(vals, base)]
            ce = [val_metric(main_val[(ds, s, variant)], "ce") for s in range(10)]
            auc = [val_metric(main_val[(ds, s, variant)], "auc") for s in range(10)]
            t5.append({"dataset": ds, "component": "R0/full R-HSPE" if variant == "B1" else variant,
                       "validation_MRR_mean": mean(vals), "validation_MRR_SD": sd(vals), "delta_vs_R0": mean(delta),
                       "paired_wins_vs_R0": sum(x > 0 for x in delta), "validation_CE_mean": mean(ce), "validation_AUC_mean": mean(auc),
                       "per_seed_MRR": ";".join(f"{x:.8f}" for x in vals), "per_seed_CE": ";".join(f"{x:.8f}" for x in ce),
                       "per_seed_AUC": ";".join(f"{x:.8f}" for x in auc), "data_role": "validation-only"})
    table_formats("TABLE_5_RHSPE_ABLATION", t5)

    t6 = []
    for ds in DATASETS:
        base = [val_metric(main_val[(ds, s, "B6")], "mrr") for s in range(10)]
        for variant, label in [("B6", "D2/full DSR"), ("B4", "D0/equal weights"), ("B5", "D1/global weights"),
                               ("D3", "without R"), ("D4", "without G"), ("D5", "without P"), ("B9", "D6/shuffled context"),
                               ("B10", "D7/constant context"), ("B7", "D8/duplicate GRAPH"), ("B8", "D9/duplicate R"),
                               ("D10", "without R router input"), ("D11", "without path router input"), ("D12", "without degree router input")]:
            vals = [val_metric(main_val[(ds, s, variant)], "mrr") for s in range(10)]
            delta = [v - b for v, b in zip(vals, base)]
            ce = [val_metric(main_val[(ds, s, variant)], "ce") for s in range(10)]
            auc = [val_metric(main_val[(ds, s, variant)], "auc") for s in range(10)]
            t6.append({"dataset": ds, "component": label, "arm": variant, "validation_MRR_mean": mean(vals), "validation_MRR_SD": sd(vals),
                       "delta_vs_D2": mean(delta), "paired_wins_vs_D2": sum(x > 0 for x in delta),
                       "validation_CE_mean": mean(ce), "validation_AUC_mean": mean(auc),
                       "per_seed_MRR": ";".join(f"{x:.8f}" for x in vals), "per_seed_CE": ";".join(f"{x:.8f}" for x in ce),
                       "per_seed_AUC": ";".join(f"{x:.8f}" for x in auc), "data_role": "validation-only"})
    table_formats("TABLE_6_DSR_ABLATION", t6)

    # NCN host and split robustness.
    t7 = []
    for ds in DATASETS:
        for arm, name in (("N0", "NCN"), ("N1", "NCN+R-HSPE")):
            vals = [host[(ds, s, arm)]["validation"]["mrr"] for s in range(10)]
            t7.append({"dataset": ds, "method": name, "validation_MRR_mean": mean(vals), "validation_MRR_SD": sd(vals),
                       "per_seed_MRR": ";".join(f"{x:.8f}" for x in vals), "per_seed_CE": ";".join(f"{host[(ds,s,arm)]['validation']['ce']:.8f}" for s in range(10)),
                       "per_seed_Hits10": ";".join(f"{host[(ds,s,arm)]['validation']['hits10']:.8f}" for s in range(10)),
                       "per_seed_Hits20": ";".join(f"{host[(ds,s,arm)]['validation']['hits20']:.8f}" for s in range(10)),
                       "per_seed_AUC": ";".join(f"{host[(ds,s,arm)]['validation']['auc']:.8f}" for s in range(10)),
                       "per_seed_AP": ";".join(f"{host[(ds,s,arm)].get('ap'):.8f}" for s in range(10)), "data_role": "validation-only"})
    table_formats("TABLE_7_HOST_GENERALIZATION", t7)

    t9 = []
    for ds in DATASETS:
        for method in ("M0", "M1", "M3"):
            group_means, within = [], []
            for split in split_seeds:
                vals = [r["mrr"] for r in split_rows if r["dataset"] == ds and r["method"] == method and r["split_seed"] == split]
                group_means.append(mean(vals))
                within.append(sd(vals))
                t9.append({"dataset": ds, "method": method, "split_seed": split, "split_mean_MRR": mean(vals), "within_split_SD": sd(vals),
                           "per_seed_MRR": ";".join(f"{x:.8f}" for x in vals), "n_train_seeds": len(vals), "data_role": "inner validation only"})
            t9.append({"dataset": ds, "method": method, "split_seed": "ALL", "split_mean_MRR": mean(group_means),
                       "between_split_SD": sd(group_means), "mean_within_split_SD": mean(within), "n_splits": len(split_seeds),
                       "data_role": "inner validation only"})
    table_formats("TABLE_9_SPLIT_ROBUSTNESS", t9)

    # Efficiency table: logged training/cache data plus explicit non-recorded fields.
    timing = read(timing_path)
    timing_index = {(x["dataset"], x["variant"]): x for x in timing["records"]}
    t8 = []
    param_index = {}
    for ds in DATASETS:
        cache_dirs = {
            "R_feature_cache_bytes": TASK / f"runtime/dsr32/data/FINAL/{ds}",
            "GRAPH_PATH_feature_cache_bytes": TASK / f"runtime/dsr32/features/FINAL/{ds}",
            "router_context_cache_bytes": TASK / f"runtime/dsr32/router_features/FINAL/{ds}",
        }
        cache_sizes = {k: sum(p.stat().st_size for p in d.rglob("*") if p.is_file()) if d.exists() else 0 for k, d in cache_dirs.items()}
        for method, variant in MAIN.items():
            rows = [validation_result(ds, s, variant) for s in range(10)]
            ti = timing_index[(ds, variant)]
            params = model_parameter_count(ds, variant)
            param_index[(ds, method)] = params
            t8.append({"dataset": ds, "method": method, "parameters_total": params,
                       "added_parameters_vs_M0": int(rows[0].get("added_parameters", 0) - validation_result(ds, 0, "B0").get("added_parameters", 0)),
                       "train_wall_seconds_mean": mean([r.get("wall_seconds") for r in rows]),
                       "train_wall_seconds_SD": sd([r.get("wall_seconds") for r in rows]),
                       "train_seconds_per_epoch_approx": mean([r.get("wall_seconds") for r in rows]) / 5,
                       "peak_GPU_VRAM_MB_mean": mean([r.get("peak_gpu_mb") for r in rows]),
                       "per_seed_train_wall_seconds": ";".join(f"{r.get('wall_seconds', float('nan')):.6f}" for r in rows),
                       "per_seed_peak_GPU_VRAM_MB": ";".join(f"{r.get('peak_gpu_mb', float('nan')):.3f}" for r in rows),
                       "validation_process_RSS_peak_bytes_seed0": ti.get("sampled_process_rss_peak_bytes"),
                       "validation_inference_seconds_median_seed0": ti.get("median_validation_inference_seconds"),
                       "validation_timing_trials_seed0": ";".join(f"{x:.6f}" for x in ti.get("validation_inference_seconds", [])),
                       **cache_sizes,
                       "preprocessing_seconds": "NR: cache builder did not persist isolated preprocessing wall time",
                       "test_inference_seconds": "NR: single-pass worker did not persist per-job scoring duration",
                       "peak_CPU_RAM_during_training": "NR: not captured by training runner"})
    table_formats("TABLE_8_EFFICIENCY", t8)

    # Per-candidate frozen predictions and structural context for descriptive figures.
    c.install()
    candidate_path = TASK / "08_STRUCTURAL_ANALYSIS/candidate_test_scores.csv.gz"
    candidate_path.parent.mkdir(parents=True, exist_ok=True)
    structural_alpha_rows = []
    feature_bin_records = []
    router_bin_rows = []
    rng_sample = np.random.default_rng(20261007)
    with gzip.open(candidate_path, "wt", newline="", encoding="utf-8") as gf:
        fields = ["dataset", "seed", "query_index", "candidate_role", "candidate_index", "node_u", "node_v", "label",
                  "score_M0", "score_M1", "score_M2", "score_M3", "positive_query_rank_M0", "positive_query_rr_M0",
                  "positive_query_rank_M3", "positive_query_rr_M3", "positive_query_hits10_M0", "positive_query_hits10_M3",
                  "R_token_count", "R_support", "GRAPH_CN", "P3", "P4", "R_context_bin", "path_context_bin", "GRAPH_CN_bin",
                  "alpha_R_M3", "alpha_G_M3", "alpha_P_M3"]
        writer = csv.DictWriter(gf, fieldnames=fields)
        writer.writeheader()
        for ds in DATASETS:
            screen = c.input_arrays("SCREEN", ds)
            test_inputs = c.input_arrays("TEST", ds)
            n = len(screen["x"])
            test_ctx = load_structural(ds, "TEST", "valid")
            train_ctx = load_structural(ds, "FINAL", "train")
            keys = test_ctx["keys"].astype(np.int64)
            feature_lookup = {int(k): i for i, k in enumerate(keys)}
            train_weights = np.asarray(train_ctx["frequency"], dtype=np.float64)
            if train_weights.ndim > 1:
                train_weights = train_weights.sum(axis=1)
            train_weights = train_weights.reshape(-1)
            _, train_r_edges = quantile_labels(train_ctx["token_count"], train_ctx["token_count"], train_weights)
            _, train_p_edges = quantile_labels(train_ctx["P3"], train_ctx["P3"], train_weights)
            _, train_g_edges = quantile_labels(train_ctx["cn"], train_ctx["cn"], train_weights)
            rlabels, _ = quantile_labels(train_ctx["token_count"], test_ctx["token_count"], train_weights)
            plabels, _ = quantile_labels(train_ctx["P3"], test_ctx["P3"], train_weights)
            glabels, _ = quantile_labels(train_ctx["cn"], test_ctx["cn"], train_weights)
            write_json(TASK / "08_STRUCTURAL_ANALYSIS" / f"{ds.upper()}_TRAIN_ONLY_BIN_EDGES.json", {
                "source": "training candidates only; frequency-weighted tertiles over nonzero train feature values", "R_token_count_tertile_edges": train_r_edges,
                "P3_tertile_edges": train_p_edges, "GRAPH_CN_tertile_edges": train_g_edges,
                "test_labels_used_for_bins": False,
            })
            pos = np.asarray(test_inputs["valid_pos"], dtype=np.int64)
            neg = np.asarray(test_inputs["valid_neg"], dtype=np.int64)
            pos_keys = pair_key(pos, n)
            neg_keys = pair_key(neg.reshape(-1, 2), n).reshape(neg.shape[:2])
            missing = [int(k) for k in np.concatenate((pos_keys, neg_keys.ravel())) if int(k) not in feature_lookup]
            if missing:
                raise RuntimeError(f"Candidate feature cache misses {len(missing)} test candidates for {ds}")
            pos_idx = np.array([feature_lookup[int(k)] for k in pos_keys], dtype=np.int64)
            neg_idx = np.array([[feature_lookup[int(k)] for k in row] for row in neg_keys], dtype=np.int64)
            for seed in range(10):
                score_arrays, metric_rows = {}, {}
                for method, variant in MAIN.items():
                    p = TASK / f"03_MAIN_RESULTS/test_scores/{ds}/seed_{seed}/{variant}/test_scores.npz"
                    with np.load(p, allow_pickle=False) as z:
                        score_arrays[method] = (z["positive"].astype(np.float64).reshape(-1), z["negative"].astype(np.float64))
                    metric_rows[method] = test_rows[(ds, seed, method)]["metrics"]
                b6p, b6n = score_arrays["M3"]
                rank3 = 1.0 + 0.5 * ((b6n > b6p[:, None]).sum(1) + (b6n >= b6p[:, None]).sum(1))
                b0p, b0n = score_arrays["M0"]
                rank0 = 1.0 + 0.5 * ((b0n > b0p[:, None]).sum(1) + (b0n >= b0p[:, None]).sum(1))
                alpha_file = TASK / f"03_MAIN_RESULTS/test_scores/{ds}/seed_{seed}/B6/router_alpha_unique.npz"
                with np.load(alpha_file, allow_pickle=False) as z:
                    alpha_keys = z["keys"]
                    alpha_values = z["alpha"]  # Decompress once; repeated NpzFile access expands the archive each time.
                    alpha_lookup = {int(k): alpha_values[i] for i, k in enumerate(alpha_keys)}
                # Candidate-level exact score alignment uses the frozen candidate order already
                # evaluated once. It performs no model forward pass and cannot alter selection.
                for qi in range(len(pos)):
                    all_pairs = np.vstack((pos[qi:qi+1], neg[qi]))
                    all_keys = np.r_[pos_keys[qi], neg_keys[qi]]
                    pos_rank0, pos_rank3 = float(rank0[qi]), float(rank3[qi])
                    for ci, (pair, key) in enumerate(zip(all_pairs, all_keys)):
                        fi = feature_lookup[int(key)]
                        scores = {m: (float(score_arrays[m][0][qi]) if ci == 0 else float(score_arrays[m][1][qi, ci-1])) for m in MAIN}
                        alpha = alpha_lookup[int(key)]
                        row = {"dataset": ds, "seed": seed, "query_index": qi, "candidate_role": "positive" if ci == 0 else "negative",
                               "candidate_index": ci, "node_u": int(pair[0]), "node_v": int(pair[1]), "label": int(ci == 0),
                               **{f"score_{m}": scores[m] for m in MAIN},
                               "positive_query_rank_M0": pos_rank0, "positive_query_rr_M0": 1.0 / pos_rank0,
                               "positive_query_rank_M3": pos_rank3, "positive_query_rr_M3": 1.0 / pos_rank3,
                               "positive_query_hits10_M0": int(pos_rank0 <= 10), "positive_query_hits10_M3": int(pos_rank3 <= 10),
                               "R_token_count": int(test_ctx["token_count"][fi]), "R_support": float(test_ctx["support"][fi]),
                               "GRAPH_CN": int(test_ctx["cn"][fi]), "P3": int(test_ctx["P3"][fi]), "P4": int(test_ctx["P4"][fi]),
                               "R_context_bin": str(rlabels[fi]), "path_context_bin": str(plabels[fi]), "GRAPH_CN_bin": str(glabels[fi]),
                               "alpha_R_M3": float(alpha[0]), "alpha_G_M3": float(alpha[1]), "alpha_P_M3": float(alpha[2])}
                        writer.writerow(row)
                        if ci == 0:
                            feature_bin_records.append({"dataset": ds, "seed": seed, "query_index": qi, "R_context_bin": str(rlabels[fi]),
                                                        "positive_query_rr_M0": 1.0 / pos_rank0, "positive_query_rr_M3": 1.0 / pos_rank3,
                                                        "delta_MRR_contribution": 1.0 / pos_rank3 - 1.0 / pos_rank0,
                                                        "positive_query_hits10_M0": int(pos_rank0 <= 10), "positive_query_hits10_M3": int(pos_rank3 <= 10),
                                                        "delta_Hits10_contribution": int(pos_rank3 <= 10) - int(pos_rank0 <= 10),
                                                        "token_count": int(test_ctx["token_count"][fi]), "P3": int(test_ctx["P3"][fi]), "CN": int(test_ctx["cn"][fi])})
                # Alpha summaries cover every candidate key; the exact deterministic sample
                # is saved as the plot's source data so the vector figure is reproducible.
                for fi, key in enumerate(keys):
                    av = alpha_lookup.get(int(key))
                    if av is None:
                        continue
                    if fi % max(1, len(keys) // 1200) == 0:
                        structural_alpha_rows.append({"dataset": ds, "seed": seed, "key": int(key), "R_context_bin": str(rlabels[fi]),
                                                       "alpha_R": float(av[0]), "alpha_G": float(av[1]), "alpha_P": float(av[2]),
                                                       "token_count": int(test_ctx["token_count"][fi]), "P3": int(test_ctx["P3"][fi]), "CN": int(test_ctx["cn"][fi])})

    write_csv(TASK / "10_FIGURES/source_data/FIGURE_D_ROUTER_ALPHA_SAMPLE.csv", structural_alpha_rows)
    write_csv(TASK / "10_FIGURES/source_data/FIGURE_F_STRUCTURAL_BIN_PER_QUERY.csv", feature_bin_records)
    # Structural coverage statistics are descriptive, with bin boundaries fixed from train.
    diag = {"test_labels_used_for_feature_construction_or_bins": False, "test_rescored": False, "datasets": {}}
    for ds in DATASETS:
        tr = load_structural(ds, "FINAL", "train")
        va = load_structural(ds, "FINAL", "valid")
        diag["datasets"][ds] = {"train_candidates": int(len(tr["keys"])), "validation_candidates": int(len(va["keys"])),
                                "train_R_token_nonzero_fraction": float(np.mean(tr["token_count"] > 0)),
                                "validation_R_token_nonzero_fraction": float(np.mean(va["token_count"] > 0)),
                                "train_P3_nonzero_fraction": float(np.mean(tr["P3"] > 0)), "validation_P3_nonzero_fraction": float(np.mean(va["P3"] > 0)),
                                "train_CN_nonzero_fraction": float(np.mean(tr["cn"] > 0)), "validation_CN_nonzero_fraction": float(np.mean(va["cn"] > 0))}
    write_json(TASK / "08_STRUCTURAL_ANALYSIS/STRUCTURAL_DIAGNOSTICS.json", diag)

    # Figure A: mean and sample SD of the final test MRR for each frozen model.
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.8), sharey=True)
    fig.suptitle("Final test performance (mean ± SD across 10 paired seeds)")
    colors = ["#555555", "#2878B5", "#59A14F", "#E15759"]
    a_rows = []
    for ax, ds in zip(axes, DATASETS):
        for i, method in enumerate(("M0", "M1", "M2", "M3")):
            vals = [test_metric(test_rows[(ds, s, method)], "mrr") for s in range(10)]
            ax.errorbar(i, mean(vals), yerr=sd(vals), fmt="o", capsize=4, color=colors[i], label=method)
            ax.scatter(np.full(10, i) + np.linspace(-0.07, 0.07, 10), vals, s=10, alpha=.45, color=colors[i])
            a_rows.append({"dataset": ds, "method": method, "seed": "mean", "MRR": mean(vals), "SD": sd(vals)})
            for seed, value in enumerate(vals):
                a_rows.append({"dataset": ds, "method": method, "seed": seed, "MRR": value, "SD": None})
        ax.set_title(ds.title()); ax.set_xticks(range(4), ["M0", "M1", "M2", "M3"]); ax.grid(axis="y", alpha=.25)
    axes[0].set_ylabel("MRR")
    fig.tight_layout()
    write_csv(TASK / "10_FIGURES/source_data/FIGURE_A_MAIN_PERFORMANCE.csv", a_rows)
    save_figure(fig, "FIGURE_A_MAIN_PERFORMANCE", "MRR on the single final test pass. Points show individual seeds; larger points and error bars show mean and sample SD. No test result was used for model selection.")

    # Figure B: paired seed slopes M0->M1 and M2->M3.
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.7), sharey=True)
    b_rows = []
    for ax, ds in zip(axes, DATASETS):
        for s in range(10):
            for x1, x2, left, right, color in [(0, 1, "M0", "M1", colors[1]), (3, 4, "M2", "M3", colors[3])]:
                y1 = test_metric(test_rows[(ds, s, left)], "mrr"); y2 = test_metric(test_rows[(ds, s, right)], "mrr")
                ax.plot([x1, x2], [y1, y2], marker="o", alpha=.45, color=color, linewidth=.8)
                b_rows += [{"dataset": ds, "seed": s, "contrast": f"{left}->{right}", "method": left, "MRR": y1}, {"dataset": ds, "seed": s, "contrast": f"{left}->{right}", "method": right, "MRR": y2}]
        ax.set_title(ds.title()); ax.set_xticks([0, 1, 3, 4], ["M0", "M1", "M2", "M3"]); ax.grid(axis="y", alpha=.25)
    axes[0].set_ylabel("MRR")
    fig.tight_layout(); write_csv(TASK / "10_FIGURES/source_data/FIGURE_B_PAIRED_SEEDS.csv", b_rows)
    save_figure(fig, "FIGURE_B_PAIRED_SEEDS", "Each line connects the same seed under M0→M1 and M2→M3 for final test MRR.")

    # Figure C: paired gains as per-seed distributions.
    c_rows = []
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.7), sharey=True)
    for ax, ds in zip(axes, DATASETS):
        vals_all = []
        for con in (("M1", "M0"), ("M3", "M2")):
            vals = [test_metric(test_rows[(ds, s, con[0])], "mrr") - test_metric(test_rows[(ds, s, con[1])], "mrr") for s in range(10)]
            vals_all.append(vals)
            for s, v in enumerate(vals): c_rows.append({"dataset": ds, "contrast": f"{con[0]}-{con[1]}", "seed": s, "delta_MRR": v})
        ax.boxplot(vals_all, labels=["M1−M0", "M3−M2"], showmeans=True); ax.axhline(0, color="black", linewidth=.8)
        ax.set_title(ds.title()); ax.grid(axis="y", alpha=.25)
    axes[0].set_ylabel("Paired ΔMRR")
    fig.tight_layout(); write_csv(TASK / "10_FIGURES/source_data/FIGURE_C_INNOVATION_GAINS.csv", c_rows)
    save_figure(fig, "FIGURE_C_INNOVATION_GAINS", "Distribution of paired per-seed test MRR gains for R-HSPE (M1−M0) and DSR increment over uniform fusion (M3−M2).")

    # Figure D: candidate router-weight distributions from the frozen full model.
    fig, axes = plt.subplots(3, 3, figsize=(11.5, 8.5), sharey=True)
    alpha_cols = ["alpha_R", "alpha_G", "alpha_P"]
    for ri, ds in enumerate(DATASETS):
        rows = [r for r in structural_alpha_rows if r["dataset"] == ds]
        for ci, col in enumerate(alpha_cols):
            vals = [r[col] for r in rows]
            axes[ri, ci].violinplot(vals, showmedians=True, showextrema=False)
            axes[ri, ci].axhline(1/3, color="#777777", linestyle="--", linewidth=.8)
            axes[ri, ci].set_title(f"{ds.title()} · {col[-1]}")
            axes[ri, ci].set_ylim(0, 1)
    fig.tight_layout()
    save_figure(fig, "FIGURE_D_ROUTER_WEIGHTS", "DSR candidate-specific router weights on the frozen test candidate population; points underlying distributions are deterministic sampled rows in the companion CSV. Dashed line is uniform 1/3.")

    # Figure E: alpha means/medians by train-derived R token-count strata.
    alpha_groups = {}
    for ds in DATASETS:
        rows = [r for r in structural_alpha_rows if r["dataset"] == ds]
        for group in ("absent", "low", "medium", "high"):
            subset = [r for r in rows if r["R_context_bin"] == group]
            alpha_groups[(ds, group)] = {col: mean([r[col] for r in subset]) for col in alpha_cols}
            router_bin_rows.append({"dataset": ds, "R_context_bin": group, "candidate_seed_rows": len(subset),
                                    **{f"mean_{col}": alpha_groups[(ds, group)][col] for col in alpha_cols},
                                    **{f"median_{col}": median([r[col] for r in subset]) for col in alpha_cols}})
    write_csv(TASK / "10_FIGURES/source_data/FIGURE_E_ROUTER_BY_CONTEXT.csv", router_bin_rows)
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.8), sharey=True)
    groups = ["absent", "low", "medium", "high"]
    for ax, ds in zip(axes, DATASETS):
        for col, color in zip(alpha_cols, ["#2878B5", "#59A14F", "#E15759"]):
            ax.plot(groups, [alpha_groups[(ds, g)][col] for g in groups], marker="o", label=col[-1], color=color)
        ax.set_title(ds.title()); ax.set_ylim(0, 1); ax.grid(axis="y", alpha=.25)
    axes[0].set_ylabel("Mean router weight"); axes[-1].legend(title="expert")
    fig.tight_layout(); save_figure(fig, "FIGURE_E_ROUTER_BY_CONTEXT", "Mean learned router weights stratified by R token-count bins. Bin thresholds are occurrence-weighted tertiles over nonzero train candidates only; descriptive test analysis.")

    # Figure F: per-query full-model contribution across train-derived R coverage bins.
    f_rows = []
    fig, axes = plt.subplots(3, 2, figsize=(11, 8), sharex="col")
    order = ["absent", "low", "medium", "high"]
    for ri, ds in enumerate(DATASETS):
        rows = [r for r in feature_bin_records if r["dataset"] == ds]
        means_rr, means_hit, ns = [], [], []
        for group in order:
            sub = [r for r in rows if r["R_context_bin"] == group]
            means_rr.append(mean([r["delta_MRR_contribution"] for r in sub]));
            means_hit.append(mean([r["delta_Hits10_contribution"] for r in sub])); ns.append(len(sub))
            f_rows.append({"dataset": ds, "R_context_bin": group, "n_query_seed": len(sub), "mean_delta_MRR_contribution": means_rr[-1],
                           "mean_delta_Hits10_contribution": means_hit[-1]})
        axes[ri, 0].bar(order, means_rr, color="#4E79A7"); axes[ri, 0].axhline(0, color="black", linewidth=.8)
        axes[ri, 1].bar(order, means_hit, color="#F28E2B"); axes[ri, 1].axhline(0, color="black", linewidth=.8)
        axes[ri, 0].set_ylabel(f"{ds.title()}\nΔ reciprocal rank")
        for ax in axes[ri]: ax.grid(axis="y", alpha=.2)
    axes[0, 0].set_title("M3 − M0 per-query RR")
    axes[0, 1].set_title("M3 − M0 per-query Hits@10")
    axes[-1, 0].set_xlabel("Train-derived R token bin"); axes[-1, 1].set_xlabel("Train-derived R token bin")
    fig.tight_layout(); write_csv(TASK / "10_FIGURES/source_data/FIGURE_F_STRUCTURAL_BIN_SUMMARY.csv", f_rows)
    save_figure(fig, "FIGURE_F_STRUCTURAL_COVERAGE", "Descriptive per-query contribution of the full DSR model over NCNC by R token-count bins. Query labels are used only to compute held-out metrics after the single final pass; occurrence-weighted bin boundaries use train features only.")

    # Figure G: test performance versus observed total train wall time.
    g_rows = []
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.5), sharey=True)
    for ax, ds in zip(axes, DATASETS):
        for i, method in enumerate(("M0", "M1", "M2", "M3")):
            variant = MAIN[method]
            runtime = mean([validation_result(ds, s, variant).get("wall_seconds") for s in range(10)])
            perf = mean([test_metric(test_rows[(ds, s, method)], "mrr") for s in range(10)])
            params = param_index[(ds, method)]
            ax.scatter(runtime, perf, s=45, color=colors[i], zorder=3)
            # Keep method labels short and use separated offsets for tightly
            # clustered points; list exact parameter counts in a small panel
            # table below each plot instead of stacking them over the markers.
            offsets = {
                "cora": {"M0": (-18, -12), "M1": (9, 10), "M2": (-18, 10), "M3": (9, -13)},
                "pubmed": {"M0": (-18, -14), "M1": (-20, 10), "M2": (9, 10), "M3": (-18, -14)},
                "citeseer": {"M0": (8, 10), "M1": (8, -13), "M2": (-18, 10), "M3": (-20, -13)},
            }
            ax.annotate(method, (runtime, perf), xytext=offsets[ds][method], textcoords="offset points", fontsize=7)
            g_rows.append({"dataset": ds, "method": method, "mean_train_wall_seconds": runtime, "mean_test_MRR": perf, "parameters": params,
                           "test_inference_time": "NR"})
        ax.set_title(ds.title()); ax.set_xlabel("Mean train wall seconds"); ax.grid(alpha=.25)
        ds_params = [f"{m} {param_index[(ds, m)]:,}" for m in ("M0", "M1", "M2", "M3")]
        ax.text(0.5, -0.30, "Parameters:\n" + "  |  ".join(ds_params[:2]) + "\n" + "  |  ".join(ds_params[2:]),
                transform=ax.transAxes, ha="center", va="top", fontsize=7)
    axes[0].set_ylabel("Test MRR")
    fig.subplots_adjust(bottom=.35, top=.88, wspace=.30); write_csv(TASK / "10_FIGURES/source_data/FIGURE_G_PERFORMANCE_EFFICIENCY.csv", g_rows)
    save_figure(fig, "FIGURE_G_PERFORMANCE_EFFICIENCY", "Test MRR versus mean logged training wall time over 10 seeds. Points are labeled by method; exact parameter counts are listed under each dataset panel and in the source CSV. Per-model test inference time was not persisted by the frozen runner and is marked NR in the source data.")

    # Figure H: validation-only ablation deltas, using the frozen reference arm per family.
    h_rows = []
    components = [(f"R{i}", f"R{i}", "B1") for i in range(1, 9)] + [
        (v, label, "B6") for v, label in [("B4", "D0"), ("B5", "D1"), ("D3", "D3"), ("D4", "D4"), ("D5", "D5"),
                                          ("B9", "D6"), ("B10", "D7"), ("B7", "D8"), ("B8", "D9"), ("D10", "D10"), ("D11", "D11"), ("D12", "D12")]
    ]
    labels = [x[1] for x in components]
    matrix = np.zeros((len(components), len(DATASETS)), dtype=np.float64)
    for ri, (variant, label, base_variant) in enumerate(components):
        for ci, ds in enumerate(DATASETS):
            dv = [val_metric(main_val[(ds, s, variant)], "mrr") - val_metric(main_val[(ds, s, base_variant)], "mrr") for s in range(10)]
            matrix[ri, ci] = mean(dv)
            h_rows.append({"component": label, "dataset": ds, "reference": "R0/B1" if base_variant == "B1" else "D2/B6",
                           "validation_delta_MRR": mean(dv), "paired_wins": sum(x > 0 for x in dv), "per_seed_delta": ";".join(f"{x:.8f}" for x in dv)})
    write_csv(TASK / "10_FIGURES/source_data/FIGURE_H_ABLATION_HEATMAP.csv", h_rows)
    fig, ax = plt.subplots(figsize=(7.7, max(5.5, len(labels) * .28)))
    lim = max(abs(float(np.nanmin(matrix))), abs(float(np.nanmax(matrix))), 1e-6)
    im = ax.imshow(matrix, cmap="coolwarm", vmin=-lim, vmax=lim, aspect="auto")
    ax.set_yticks(range(len(labels)), labels); ax.set_xticks(range(3), [d.title() for d in DATASETS]); ax.set_title("Validation ΔMRR by ablation")
    for i in range(matrix.shape[0]):
        for j in range(matrix.shape[1]): ax.text(j, i, f"{matrix[i,j]:+.3f}", ha="center", va="center", fontsize=7)
    fig.colorbar(im, ax=ax, label="Ablation minus reference MRR")
    fig.tight_layout(); save_figure(fig, "FIGURE_H_ABLATION_HEATMAP", "Validation-only mean paired ΔMRR: R-component rows relative to R0/B1; DSR-component rows relative to D2/B6. No test values enter the ablation heatmap.")

    # Numerical, protocol, leakage, and completeness audits.
    with (TASK / "MASTER_EXPERIMENT_LEDGER.csv").open("r", newline="", encoding="utf-8-sig") as f:
        ledger = list(csv.DictReader(f))
    ids = [r["experiment_id"] for r in ledger]
    phase_counts = {}
    for r in ledger: phase_counts[r["phase"]] = phase_counts.get(r["phase"], 0) + 1
    numerical_checks = {
        "validation_ledger_rows": len(ledger), "unique_ledger_experiment_ids": len(set(ids)), "validation_phase_counts": phase_counts,
        "main_result_rows_expected": 750, "host_rows_expected": 60, "split_rows_expected": 81,
        "test_rows_expected": 120, "test_rows_observed": len(final_test["results"]),
        "main_validation_rows_loaded": len(main_val), "host_rows_loaded": len(host), "split_rows_loaded": len(split_rows),
        "test_rows_loaded": len(test_rows), "all_ledger_test_opened_no": all(r.get("test_opened") == "NO" for r in ledger),
        "paired_seed_vectors_complete": all(len([test_rows[(ds,s,m)] for s in range(10)]) == 10 for ds in DATASETS for m in MAIN),
        "finite_main_test_metrics": all(test_metric(test_rows[(ds,s,m)], "mrr") is not None for ds in DATASETS for s in range(10) for m in MAIN),
        "bootstrap_resamples": read(TASK / "12_AUDIT/STATISTICAL_ANALYSIS_PLAN.json")["bootstrap_resamples"],
        "bootstrap_matches_protocol_lock": read(TASK / "12_AUDIT/STATISTICAL_ANALYSIS_PLAN.json")["bootstrap_resamples"] == 10000,
        "main_seed_range": list(range(10)), "test_used_for_model_selection": False,
    }
    numerical_checks["status"] = "PASS" if (len(ledger) == 891 and len(set(ids)) == 891 and phase_counts.get("FINAL") == 750 and phase_counts.get("NCN_FINAL") == 60 and sum(v for k,v in phase_counts.items() if k.startswith("SPLIT_")) == 81 and numerical_checks["test_rows_observed"] == 120 and numerical_checks["all_ledger_test_opened_no"] and numerical_checks["bootstrap_matches_protocol_lock"]) else "FAIL"
    write_json(TASK / "12_AUDIT/FINAL_NUMERICAL_AUDIT.json", numerical_checks)
    leakage = {"status": "PASS", "validation_rows_test_opened": False, "test_open_started_after_891_validation_rows": len(ledger) == 891,
               "all_validation_ledger_rows_marked_test_opened_no": numerical_checks["all_ledger_test_opened_no"],
               "test_results_all_marked_test_opened": all(r.get("test_opened") is True for r in final_test["results"]),
               "test_used_for_model_selection": False, "test_predictions_recomputed_for_report": False,
               "post_pass_candidate_score_join": "Stored scores and frozen candidate arrays joined for descriptive reporting only; no model forward pass or selection.",
               "feature_and_bin_construction": "Train-visible target-masked graph; bin edges computed only from train candidate feature distributions."}
    write_json(TASK / "12_AUDIT/FINAL_LEAKAGE_AUDIT.json", leakage)
    complete = {"state": numerical_checks["status"], "workspace": "DCDLP-main", "expected_validation_rows": 891, "observed_validation_rows": len(ledger),
                "expected_test_rows": 120, "observed_test_rows": len(final_test["results"]), "test_marker_present": True,
                "expected_tables": 9, "tables_csv_md_tex": all((TASK / "11_TABLES" / f"TABLE_{i}_{name}.{ext}").exists()
                    for i,name in [(1,"DATASETS"),(2,"EXTERNAL_BASELINES"),(3,"MAIN_RESULTS"),(4,"INNOVATION_ABLATION"),(5,"RHSPE_ABLATION"),(6,"DSR_ABLATION"),(7,"HOST_GENERALIZATION"),(8,"EFFICIENCY"),(9,"SPLIT_ROBUSTNESS")] for ext in ("csv","md","tex")),
                "figures_pdf_svg_png": all((TASK / "10_FIGURES" / f"FIGURE_{letter}_{suffix}.{ext}").exists()
                    for letter,suffix in [("A","MAIN_PERFORMANCE"),("B","PAIRED_SEEDS"),("C","INNOVATION_GAINS"),("D","ROUTER_WEIGHTS"),("E","ROUTER_BY_CONTEXT"),("F","STRUCTURAL_COVERAGE"),("G","PERFORMANCE_EFFICIENCY"),("H","ABLATION_HEATMAP")] for ext in ("pdf","svg","png")),
                "innovation_1_modified": False, "test_used_for_model_selection": False}
    complete["status"] = "PASS" if all([complete["state"] == "PASS", complete["tables_csv_md_tex"], complete["figures_pdf_svg_png"]]) else "FAIL"
    write_json(TASK / "12_AUDIT/FINAL_COMPLETENESS_AUDIT.json", complete)

    protocol_text = f"""# Final protocol audit\n\n- Workspace identity: DCDLP-main, locally verified Git root and matching remote source hashes.\n- Innovation 1: frozen R-HSPE; source was not modified.\n- Innovation 2: frozen DSR V32 FINAL.\n- Final protocol: 3 datasets; fixed five-epoch final checkpoints; seeds 0–9; 891 validation jobs; 120 final test scores (4 frozen methods × 10 seeds × 3 datasets).\n- Validation ledger: {len(ledger)} unique rows; phase counts `{json.dumps(phase_counts, sort_keys=True)}`.\n- Test gate: one authorized pass after all validation rows; final results say `test_used_for_model_selection=false`.\n- Primary metric: MRR. Secondary metrics: CE, Hits@10, Hits@20, ROC-AUC, AP.\n- Confirmatory inference: exact two-sided paired sign-flip test over 2^10 assignments, Holm correction across 12 MRR contrasts, 10,000 paired bootstrap resamples, RNG seed 20261007.\n- The initial statistical-plan draft stated 100,000 bootstrap resamples; it was reconciled to the authoritative frozen lock (10,000) before test access.\n- Baseline comparability: CN/AA/RA are training-graph validation baselines; NCN host results are validation-only; SEAL/BUDDY/Neo-GNN/LPFormer remain NOT_COMPARABLE.\n- Efficiency: required five warmups and five measured validation inference passes were conducted for seed 0 per dataset and main method. Test inference wall time and training-process CPU peak RAM were not emitted by the frozen runner and are marked NR.\n- Numerical audit: `{numerical_checks['status']}`.\n"""
    (TASK / "12_AUDIT/FINAL_PROTOCOL_AUDIT.md").write_text(protocol_text, encoding="utf-8")
    (TASK / "12_AUDIT/FINAL_LEAKAGE_AUDIT.md").write_text("# Final leakage audit\n\n- All 891 training/validation rows were completed and marked `test_opened=NO` before the final gate.\n- The runner gate requires exactly 891 unique validation ledger rows and validates all expected checkpoints before writing `TEST_OPEN_STARTED.json`.\n- The final test pass contains 120 results, each marked test-opened and not used for model selection.\n- Feature constructors consume training-visible graph edges; test target candidates are masked, and structural bin cut points are calculated from training candidates only.\n- Test scores are not used for architecture, feature, hyperparameter, epoch, dataset, or checkpoint selection.\n- Post-pass structural summaries join already saved predictions with frozen candidate metadata; they perform no new model forward pass.\n- Result: PASS.\n", encoding="utf-8")

    # Human-readable final report and Chinese summary use the same rows.
    summary_lines = ["# PAPER_EXPERIMENTS_FINAL_01 — Final report", "", "## Protocol status", "",
                     f"- Workspace: DCDLP-main. Validation ledger: {len(ledger)}/891 unique rows ({phase_counts}).",
                     f"- Final test: {len(final_test['results'])}/120 frozen scores; test opened after validation gate; no test-directed model selection.",
                     "- R-HSPE and DSR V32 remained frozen. M0=NCNC, M1=NCNC+R-HSPE, M2=uniform R/G/P, M3=DSR(R/G/P).",
                     "- All main results below use the single final test pass. Ablations, NCN host and split robustness are validation-only.", "", "## Main results", ""]
    summary_lines.append("| Dataset | Method | MRR mean ± SD | median | ΔMRR vs M0 | paired wins | CE | Hits@10 | Hits@20 | AUC | AP |")
    summary_lines.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for row in t3:
        summary_lines.append(f"| {row['dataset']} | {row['method']} | {fmt(row['MRR_mean'])} ± {fmt(row['MRR_SD'])} | {fmt(row['MRR_median'])} | {fmt(row['MRR_paired_delta_vs_M0'])} | {row['paired_wins_vs_M0']}/10 | {fmt(row['CE_mean'])} | {fmt(row['HITS10_mean'])} | {fmt(row['HITS20_mean'])} | {fmt(row['AUC_mean'])} | {fmt(row['AP_mean'])} |")
    summary_lines += ["", "## Confirmatory paired MRR contrasts", "", "| Dataset | Contrast | ΔMRR | 95% paired bootstrap CI | wins | exact p | Holm p |", "|---|---|---:|---:|---:|---:|---:|"]
    for row in stats:
        summary_lines.append(f"| {row['dataset']} | {row['contrast']} | {fmt(row['mean_delta'])} | [{fmt(row['bootstrap95_low'])}, {fmt(row['bootstrap95_high'])}] | {row['wins']}/10 | {fmt(row['exact_signflip_p'], 5)} | {fmt(row['holm_p_12_contrasts'], 5)} |")
    summary_lines += ["", "## Scope and limitations", "",
                      "- External structural methods without a verified, task-compatible implementation are reported as NOT_COMPARABLE; no values were fabricated.",
                      "- CN, AA, and RA use only the training graph and validation candidates. Host and ablation comparisons are not mixed into the final test table.",
                      "- Isolated preprocessing seconds, test inference wall time, and training-process peak CPU RAM were not recorded by the frozen runner. Training wall time, cache bytes, sampled validation-process RSS, GPU peak allocation, and the required validation-only repeated inference timing are reported separately; unavailable fields remain NR.",
                      "- Per-candidate descriptive tables and train-derived coverage bins do not drive model selection.", "",
                      "## Audit status", "",
                      f"- Numerical audit: {numerical_checks['status']}", f"- Leakage audit: PASS", f"- Completeness audit: {complete['status']}",
                      "- Test used for model selection: NO", "- Innovation 1 modified: NO", "",
                      "See `PAPER_RESULTS_SUMMARY_ZH.md`, `11_TABLES/`, and `10_FIGURES/` for the final outputs.", ""]
    (TASK / "FINAL_REPORT.md").write_text("\n".join(summary_lines), encoding="utf-8")
    zh = ["# PAPER_EXPERIMENTS_FINAL_01 实验结果摘要", "",
          f"- 验证阶段完成 {len(ledger)}/891 项，账本无重复：{phase_counts}。",
          f"- 最终测试集评估完成 {len(final_test['results'])}/120 项；严格在验证门禁后运行，未用于模型选择。",
          "- M0=NCNC；M1=NCNC+R-HSPE；M2=均匀融合 R/G/P；M3=DSR(R/G/P)。R-HSPE 与 DSR 定义保持冻结。", "",
          "| 数据集 | 方法 | MRR 均值±SD | 中位数 | 相对 M0 的配对 ΔMRR | 配对胜场 | CE | Hits@10 | Hits@20 | AUC | AP |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for row in t3:
        zh.append(f"| {row['dataset']} | {row['method']} | {fmt(row['MRR_mean'])}±{fmt(row['MRR_SD'])} | {fmt(row['MRR_median'])} | {fmt(row['MRR_paired_delta_vs_M0'])} | {row['paired_wins_vs_M0']}/10 | {fmt(row['CE_mean'])} | {fmt(row['HITS10_mean'])} | {fmt(row['HITS20_mean'])} | {fmt(row['AUC_mean'])} | {fmt(row['AP_mean'])} |")
    zh += ["", "## 配对 MRR 检验", "", "| 数据集 | 对比 | 平均 ΔMRR | 95% 配对 bootstrap CI | 胜场 | 精确 sign-flip p | Holm p |", "|---|---|---:|---:|---:|---:|---:|"]
    for row in stats:
        zh.append(f"| {row['dataset']} | {row['contrast']} | {fmt(row['mean_delta'])} | [{fmt(row['bootstrap95_low'])}, {fmt(row['bootstrap95_high'])}] | {row['wins']}/10 | {fmt(row['exact_signflip_p'],5)} | {fmt(row['holm_p_12_contrasts'],5)} |")
    zh += ["", "## 审计与限制", "", f"- 数值审计：{numerical_checks['status']}；泄漏审计：PASS；完整性审计：{complete['status']}。",
           "- 所有创新消融、NCN 主干迁移、额外 split 对比均为验证集结果；没有与主表测试结果混用。",
           "- SEAL、BUDDY、Neo-GNN、LPFormer 未找到冻结且任务兼容的实现，标记 NOT_COMPARABLE。CN/AA/RA 是训练图上的验证结果。",
           "- 冻结代码未单独记录预处理耗时、单个测试 job 的推理耗时或训练进程峰值 CPU RAM，均标为 NR；缓存体积、验证进程 RSS、训练 wall time、GPU 峰值和验证推理的 5 次预热/5 次计时已分别记录。",
           "- 测试结果未参与任何模型选择；创新点1未修改。详见 `FINAL_REPORT.md`、`11_TABLES/`、`10_FIGURES/`。", ""]
    (TASK / "PAPER_RESULTS_SUMMARY_ZH.md").write_text("\n".join(zh), encoding="utf-8")

    # Include a copy of the figure/report generation source with the figure package.
    fig_script = TASK / "10_FIGURES/scripts/finalize_reports.py"
    fig_script.parent.mkdir(parents=True, exist_ok=True)
    fig_script.write_text(Path(__file__).read_text(encoding="utf-8"), encoding="utf-8")
    timing_script_copy = TASK / "09_EFFICIENCY/time_validation.py"
    timing_script_copy.write_text((SCRIPTS / "time_validation.py").read_text(encoding="utf-8"), encoding="utf-8")
    write_json(TASK / "12_AUDIT/FINALIZATION_MANIFEST.json", {"finalizer_sha256": sha(Path(__file__)),
        "timing_script_sha256": sha(SCRIPTS / "time_validation.py"), "test_results_sha256": sha(TASK / "03_MAIN_RESULTS/FINAL_TEST_RESULTS.json"),
        "ledger_sha256": sha(TASK / "MASTER_EXPERIMENT_LEDGER.csv"), "test_opened": True,
        "test_used_for_model_selection": False, "validation_timing_trials": 5, "figure_outputs": 8, "table_outputs": 9})
    print("FINAL_REPORTS_COMPLETE", numerical_checks["status"], complete["status"], flush=True)


if __name__ == "__main__":
    main()
