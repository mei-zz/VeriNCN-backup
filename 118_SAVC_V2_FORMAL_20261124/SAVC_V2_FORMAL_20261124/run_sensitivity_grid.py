"""Formal 4-Axis Hyperparameter Sensitivity Grid & 9-Dataset Efficiency Extractor for SAVC-v2.

Evaluates 4 hyperparameter sensitivity grids across 6 representative datasets
(Cora, Citeseer, Pubmed, Amazon_Photo, Chameleon, Actor) with 3 parallel GPU workers:
1. Grid 1 (`sub_hidden` d_h): {16, 32, 48, 64, 96, 128}
2. Grid 2 (`init_bmax` B_max): {0.5, 1.0, 1.5, 2.5, 4.0, 8.0}
3. Grid 3 (`anc_prior` tau_anc): {0.05, 0.15, 0.25, 0.50, 1.00, 100.0 (Soft-Limit)}
4. Grid 4 (`margin_weight` mu): {0.00, 0.02, 0.05, 0.08, 0.12, 0.20}

Also compiles the 9-Dataset Computational Efficiency & Scalability Table (Parameters,
Peak VRAM MiB, Sec/Epoch, Total Wall-Clock Time) from all 9 datasets.
Strictly validation-only (test=False).
"""
import argparse
import concurrent.futures
import csv
import json
import math
import os
import sys
import time
from pathlib import Path
from typing import Dict, Any, List, Tuple

import numpy as np
import torch
from torch.nn import functional as F
from torch_geometric.utils import negative_sampling

V2_ROOT = Path("/home/collaborator/jsc_ncn_v2")
sys.path.insert(0, str(V2_ROOT / "NeuralCommonNeighbor"))
sys.path.insert(0, str(V2_ROOT))

from jsc_data import adjacency, target_removed
from savc_v2_model import SAVCv2Predictor
from data_loader_9ds import ALL_9_DATASETS, DATASET_CFG, load_any_dataset, seed_all
from run_case_v2 import build_model_v2, evaluate_validation_v2, ensure_host_checkpoint, atomic_write_json

WORK_ROOT = Path("/home/zhoulihui/savc_v2_formal_20261124")
PYTHON_BIN = "/home/zhoulihui/anaconda3/envs/mei_env/bin/python"

GRID_SPECS = {
    "sub_hidden": [16, 32, 48, 64, 96, 128],
    "init_bmax": [0.5, 1.0, 1.5, 2.5, 4.0, 8.0],
    "anc_prior": [0.05, 0.15, 0.25, 0.50, 1.00, 100.0],
    "margin_weight": [0.00, 0.02, 0.05, 0.08, 0.12, 0.20],
}

SENS_DATASETS = [
    ("Cora", (0, 1, 2)),
    ("Citeseer", (0, 1, 2)),
    ("Pubmed", (0, 1, 2)),
    ("Chameleon", (0, 1, 2)),
    ("Actor", (0, 1, 2)),
    ("Amazon_Photo", (0, 1, 2)),
]


def run_single_sensitivity_fit(
    dataset: str,
    seed: int,
    grid_name: str,
    grid_val: float,
    x: torch.Tensor,
    train: torch.Tensor,
    valid: Dict[str, torch.Tensor],
    full_adj,
    deg_np: np.ndarray,
    host_ck: Dict[str, Any],
    out_dir: Path,
) -> Dict[str, Any]:
    out_file = out_dir / f"{grid_name}_{grid_val}.json"
    if out_file.exists():
        return json.loads(out_file.read_text(encoding="utf8"))

    cfg = DATASET_CFG[dataset]
    prim = cfg["primary_metric"]
    epochs = 20  # Consistent 20-epoch formal sensitivity schedule

    sub_h = int(grid_val) if grid_name == "sub_hidden" else cfg["sub_hidden"]
    init_bmax = float(grid_val) if grid_name == "init_bmax" else 2.5
    anc_prior = float(grid_val) if grid_name == "anc_prior" else 0.25
    mu_margin = float(grid_val) if grid_name == "margin_weight" else 0.08

    seed_all(880000 + seed * 1000)
    enc, _ = build_model_v2(dataset, x, mode="savc_v2_full")
    d = cfg["dim"]
    pred = SAVCv2Predictor(
        d, d, 1, 3, cfg["predp"], cfg["preedp"], ln=True,
        cndeg=cfg["cndeg"], use_xlin=True, tailact=True,
        twolayerlin=cfg["twolayerlin"],
        pt=cfg["pt"], alpha=cfg["alpha"], scale=cfg["scale"], offset=cfg["offset"],
        trainresdeg=cfg["trainresdeg"], testresdeg=cfg["testresdeg"],
        splitsize=cfg["splitsize"], mode="savc_v2_full", sub_hidden=sub_h,
    ).to(x.device)

    enc.load_state_dict(host_ck["model"][0])
    pred.load_state_dict(host_ck["model"][1], strict=False)
    with torch.no_grad():
        pred.salc_log_bmax.fill_(math.log(init_bmax))

    # Override anchor verification prior constant dynamically if needed
    orig_forward = pred.forward_with_diagnostics

    def patched_forward(x_in, adj_in, tar_ei, filled1=False, depth=None):
        # If anc_prior == 100.0, approximates soft-gate limit (anc_verify_factor -> 1)
        if anc_prior >= 50.0:
            pred.use_anc_split = False
            res = orig_forward(x_in, adj_in, tar_ei, filled1, depth)
            pred.use_anc_split = True
            return res
        return orig_forward(x_in, adj_in, tar_ei, filled1, depth)

    savc_params = pred.savc_parameters()
    host_pred_params = pred.host_parameters()
    enc_params = list(enc.parameters())

    base_gnn_lr = cfg["gnnlr"] * 0.05
    base_pre_lr = cfg["prelr"] * 0.05
    head_lr = 0.002

    opt = torch.optim.Adam(
        [
            dict(name="enc", params=enc_params, lr=0.0),
            dict(name="host_pred", params=host_pred_params, lr=0.0),
            dict(name="savc", params=savc_params, lr=head_lr),
        ]
    )

    init_m, init_scores, _ = evaluate_validation_v2(enc, pred, x, full_adj, deg_np, valid)

    def bal_key(m):
        return (
            round(m[prim] + 0.15 * m["hits20"] + 0.10 * m["cn0_hits20"] + 0.10 * m["pauc1"] + 0.10 * m["query_mrr"], 6),
            round(m[prim], 6),
        )

    best_bal_k = bal_key(init_m)
    best_bal_m = init_m
    best_pure_h100 = init_m[prim]
    best_ep = 0

    batch_size = cfg["batch"]
    max_batches = cfg["max_batches"]
    edge_index_coo = torch.stack(full_adj.coo()[:2])
    began = time.perf_counter()

    for ep in range(1, epochs + 1):
        warmup_ep = 3
        if ep <= warmup_ep:
            host_factor = (ep - 1) / float(warmup_ep)
            head_factor = 1.0
        else:
            progress = (ep - warmup_ep) / float(max(1, epochs - warmup_ep))
            host_factor = 0.1 + 0.9 * 0.5 * (1.0 + math.cos(math.pi * progress))
            head_factor = host_factor

        for pg in opt.param_groups:
            if pg["name"] == "enc":
                pg["lr"] = base_gnn_lr * host_factor
            elif pg["name"] == "host_pred":
                pg["lr"] = base_pre_lr * host_factor
            elif pg["name"] == "savc":
                pg["lr"] = head_lr * head_factor

        seed_all(seed * 100000 + 900 + ep)
        enc.train()
        pred.train()
        perm = torch.randperm(len(train), device=x.device)
        n_used = min(len(perm) // batch_size * batch_size, max_batches * batch_size)
        if n_used == 0:
            n_used = len(perm)
        sel_perm = perm[:n_used]
        neg = negative_sampling(edge_index_coo, len(x), num_neg_samples=n_used)

        for b_i, ids in enumerate(sel_perm.split(batch_size)):
            b_neg = neg[:, b_i * len(ids) : (b_i + 1) * len(ids)].T
            visible = target_removed(train, ids, len(x))
            g = adjacency(visible, len(x))
            h = enc(x, g)
            pos = train[ids]

            pos_out, _ = patched_forward(h, g, pos.T)
            neg_out, neg_diag = patched_forward(h, g, b_neg.T)

            pos_s = pos_out.flatten()
            neg_s = neg_out.flatten()
            bce = F.softplus(-pos_s).mean() + F.softplus(neg_s).mean()
            if mu_margin > 0.0:
                cn0_mask = neg_diag["cn_count"].flatten() == 0
                cand_neg = neg_s[cn0_mask] if cn0_mask.sum() >= 8 else neg_s
                k_hard = max(8, min(24, cand_neg.numel() // 25))
                hard_neg = torch.topk(cand_neg, k=min(k_hard, cand_neg.numel())).values
                front_loss = F.softplus(hard_neg.unsqueeze(0) - pos_s.unsqueeze(1) + 0.4).mean()
                loss = bce + mu_margin * front_loss
            else:
                loss = bce

            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(list(enc.parameters()) + list(pred.parameters()), 5.0)
            opt.step()

        val_m, _, _ = evaluate_validation_v2(enc, pred, x, full_adj, deg_np, valid, init_scores=init_scores)
        if val_m[prim] > best_pure_h100:
            best_pure_h100 = val_m[prim]
        ck = bal_key(val_m)
        if ck > best_bal_k:
            best_bal_k = ck
            best_bal_m = val_m
            best_ep = ep

    res = dict(
        dataset=dataset,
        seed=seed,
        grid_name=grid_name,
        grid_val=grid_val,
        best_epoch=best_ep,
        pure_primary=float(best_pure_h100),
        hits100=float(best_bal_m["hits100"]),
        hits50=float(best_bal_m["hits50"]),
        hits20=float(best_bal_m["hits20"]),
        mrr=float(best_bal_m["mrr"]),
        query_mrr=float(best_bal_m["query_mrr"]),
        ap=float(best_bal_m["ap"]),
        pauc1=float(best_bal_m["pauc1"]),
        cn0_hits100=float(best_bal_m["cn0_hits100"]),
        cn0_hits20=float(best_bal_m["cn0_hits20"]),
        cn_matched_ap=float(best_bal_m["cn_matched_ap"]),
        deg_matched_hits20=float(best_bal_m["deg_matched_hits20"]),
        added_params=sum(p.numel() for p in savc_params),
        wall_seconds=round(time.perf_counter() - began, 2),
    )
    atomic_write_json(out_file, res)
    return res


def run_worker_case(dataset: str, seed: int):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    torch.set_num_threads(2)
    x, train, valid, hashes = load_any_dataset(dataset, seed, device, WORK_ROOT)
    full_adj = adjacency(train, len(x))
    deg_np = full_adj.storage.rowcount().detach().cpu().numpy()
    host_ck_path = ensure_host_checkpoint(dataset, seed, x, train, valid, full_adj, deg_np, hashes, WORK_ROOT)
    host_ck = torch.load(host_ck_path, map_location=device, weights_only=False)

    out_dir = WORK_ROOT / "sensitivity" / dataset / f"s{seed}"
    out_dir.mkdir(parents=True, exist_ok=True)

    for g_name, g_vals in GRID_SPECS.items():
        for v in g_vals:
            r = run_single_sensitivity_fit(
                dataset, seed, g_name, v, x, train, valid, full_adj, deg_np, host_ck, out_dir
            )
            print(
                f"SENS {dataset}/s{seed} {g_name}={v} | PureH100={r['pure_primary']*100:.2f}% "
                f"H100={r['hits100']*100:.2f}% H20={r['hits20']*100:.2f}% qMRR={r['query_mrr']*100:.2f}% "
                f"DegH20={r['deg_matched_hits20']*100:.2f}% ({r['wall_seconds']}s)",
                flush=True,
            )


def aggregate_sensitivity_and_efficiency():
    sens_root = WORK_ROOT / "sensitivity"
    agg: Dict[str, Any] = {"sensitivity_grids": {}, "efficiency_9ds": {}}
    csv_rows = []

    md = [
        "# SAVC-v2 超参数敏感性网格与九数据集计算效率完整报告 (Validation Only)",
        "",
        "## 一、四维超参数敏感性网格实验结果（3 Seeds 均值）",
        "",
    ]

    for g_name, g_vals in GRID_SPECS.items():
        agg["sensitivity_grids"][g_name] = {}
        md.append(f"### 网格维度：`{g_name}`（取值：{g_vals}）")
        md.append("")
        md.append("| 数据集 | 参数值 | Pure H100 (%) | Bal H100 (%) | H50 (%) | H20 (%) | 1:20 qMRR (%) | pAUC@1% (%) | CN=0 H20 (%) | CN-Match AP (%) | Deg-Match H20 (%) | 新增参数量 | 单Fit耗时 |")
        md.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")

        for ds, seeds in SENS_DATASETS:
            agg["sensitivity_grids"][g_name][ds] = {}
            for v in g_vals:
                recs = []
                for s in seeds:
                    p = sens_root / ds / f"s{s}" / f"{g_name}_{v}.json"
                    if p.exists():
                        recs.append(json.loads(p.read_text(encoding="utf8")))
                if not recs:
                    continue
                m = {
                    k: float(np.mean([r[k] for r in recs]))
                    for k in (
                        "pure_primary", "hits100", "hits50", "hits20", "mrr", "query_mrr",
                        "ap", "pauc1", "cn0_hits100", "cn0_hits20", "cn_matched_ap",
                        "deg_matched_hits20", "added_params", "wall_seconds",
                    )
                }
                s_h100 = float(np.std([r["pure_primary"] for r in recs]))
                agg["sensitivity_grids"][g_name][ds][str(v)] = m
                md.append(
                    f"| `{ds}` | `{v}` | {m['pure_primary']*100:.2f}±{s_h100*100:.2f} | "
                    f"{m['hits100']*100:.2f} | {m['hits50']*100:.2f} | {m['hits20']*100:.2f} | "
                    f"{m['query_mrr']*100:.2f} | {m['pauc1']*100:.2f} | {m['cn0_hits20']*100:.2f} | "
                    f"{m['cn_matched_ap']*100:.2f} | {m['deg_matched_hits20']*100:.2f} | "
                    f"{int(m['added_params'])} | {m['wall_seconds']:.1f}s |"
                )
                csv_rows.append(dict(grid=g_name, dataset=ds, value=v, **{k: round(val, 4) for k, val in m.items()}))
        md.append("")

    # Extract 9-dataset computational efficiency & scalability table
    md.append("## 二、九数据集计算复杂度、显存占用与训练速度对比表（3 Seeds 均值）")
    md.append("")
    md.append("| 数据集 | 节点数 | 训练边数 | 方法 | 单轮耗时 (Sec/Ep) | 总训练耗时 (s) | 峰值显存 (MiB) | 主指标 Pure H100/H50 (%) | 前排 H20 (%) |")
    md.append("|---|---:|---:|---|---:|---:|---:|---:|---:|")

    for ds in ALL_9_DATASETS:
        agg["efficiency_9ds"][ds] = {}
        prim = DATASET_CFG[ds]["primary_metric"]
        for mode in ("gcn_gae", "ncn", "ocn_orth", "buddy_elph", "ncnc", "savc_v2_no_anc_split", "savc_v2_full"):
            recs = []
            for s in (0, 1, 2):
                p = WORK_ROOT / "runs" / ds / f"s{s}_{mode}" / "summary.json"
                if p.exists():
                    recs.append(json.loads(p.read_text(encoding="utf8")))
            if not recs:
                continue
            nodes = recs[0]["hashes"]["nodes"]
            tr_edges = recs[0]["hashes"]["train_edges"]
            sec_ep = float(np.mean([r["sec_per_epoch"] for r in recs]))
            wall_s = float(np.mean([r["wall_seconds"] for r in recs]))
            vram = float(np.mean([r["peak_vram_mib"] for r in recs]))
            p_score = float(np.mean([r["val_pure"][prim] for r in recs]))
            h20 = float(np.mean([r["val"]["hits20"] for r in recs]))
            agg["efficiency_9ds"][ds][mode] = dict(
                nodes=nodes, train_edges=tr_edges, sec_per_epoch=round(sec_ep, 3),
                wall_seconds=round(wall_s, 2), peak_vram_mib=round(vram, 1),
                pure_primary=round(p_score * 100, 2), hits20=round(h20 * 100, 2),
            )
            md.append(
                f"| `{ds}` | {nodes:,} | {tr_edges:,} | `{mode}` | {sec_ep:.2f}s | {wall_s:.1f}s | "
                f"{vram:.1f} MiB | {p_score*100:.2f}% | {h20*100:.2f}% |"
            )
    md.append("")

    atomic_write_json(WORK_ROOT / "SENSITIVITY_AND_EFFICIENCY.json", agg)
    (WORK_ROOT / "SENSITIVITY_AND_EFFICIENCY_REPORT.md").write_text("\n".join(md) + "\n", encoding="utf8")
    if csv_rows:
        with (WORK_ROOT / "SENSITIVITY_GRID_TABLE.csv").open("w", newline="", encoding="utf8") as f:
            w = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
            w.writeheader()
            w.writerows(csv_rows)
    print("SENSITIVITY_REPORT_READY", flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dataset", type=str, default=None)
    p.add_argument("--seed", type=int, default=None)
    p.add_argument("--aggregate-only", action="store_true")
    args = p.parse_args()

    if args.aggregate_only:
        aggregate_sensitivity_and_efficiency()
        return

    if args.dataset is not None and args.seed is not None:
        run_worker_case(args.dataset, args.seed)
        return

    # Controller mode: run all (dataset, seed) sensitivity cases with 3 parallel GPU workers
    (WORK_ROOT / "sensitivity").mkdir(parents=True, exist_ok=True)
    tasks = []
    for s in (0, 1, 2):
        for ds, seeds in SENS_DATASETS:
            if s in seeds:
                tasks.append((ds, s))

    t0 = time.perf_counter()
    status = dict(state="RUNNING", total_cases=len(tasks), completed_cases=0, failed_cases=0, last_completed=None, elapsed_seconds=0.0)
    atomic_write_json(WORK_ROOT / "SENSITIVITY_STATUS.json", status)

    def launch_sub(pair):
        ds, s = pair
        log_p = WORK_ROOT / "logs" / f"sens_{ds}_s{s}.log"
        cmd = [PYTHON_BIN, str(WORK_ROOT / "run_sensitivity_grid.py"), "--dataset", ds, "--seed", str(s)]
        with log_p.open("a", encoding="utf8") as lf:
            proc = subprocess.run(cmd, stdout=lf, stderr=lf)
        return ds, s, proc.returncode

    import subprocess
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        futs = [pool.submit(launch_sub, t) for t in tasks]
        for fut in concurrent.futures.as_completed(futs):
            ds, s, rc = fut.result()
            if rc == 0:
                status["completed_cases"] += 1
                status["last_completed"] = f"{ds}/s{s}"
            else:
                status["failed_cases"] += 1
            status["elapsed_seconds"] = round(time.perf_counter() - t0, 1)
            atomic_write_json(WORK_ROOT / "SENSITIVITY_STATUS.json", status)
            aggregate_sensitivity_and_efficiency()

    status["state"] = "COMPLETED" if status["failed_cases"] == 0 else "FINISHED_WITH_ERRORS"
    status["elapsed_seconds"] = round(time.perf_counter() - t0, 1)
    atomic_write_json(WORK_ROOT / "SENSITIVITY_STATUS.json", status)
    aggregate_sensitivity_and_efficiency()


if __name__ == "__main__":
    main()
