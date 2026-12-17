"""Tesla V100 Parallel Task Controller for P1-2a/2b, P1-5a (mu=0), P1-5b (continuous tau_anc),
dense mu on Coauthor_CS, and ogbl_collab 5-seed expansion (s3, s4).

Reuses cached hosts in /home/zhoulihui/savc_v2_formal_20261124/hosts (read-only) and saves all
outputs in /home/zhoulihui/p1_2to6_supplement_20261126/v100_runs/.
Strictly validation-only (test=False).
"""
import argparse
import concurrent.futures
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List

import numpy as np
import torch
from torch.nn import functional as F
from torch_geometric.utils import negative_sampling

V2_ROOT = Path("/home/collaborator/jsc_ncn_v2")
FORMAL_ROOT = Path("/home/zhoulihui/savc_v2_formal_20261124")
SUPP_ROOT = Path("/home/zhoulihui/p1_2to6_supplement_20261126")
PYTHON_BIN = "/home/zhoulihui/anaconda3/envs/mei_env/bin/python"

sys.path.insert(0, str(V2_ROOT / "NeuralCommonNeighbor"))
sys.path.insert(0, str(V2_ROOT))
sys.path.insert(0, str(FORMAL_ROOT))
sys.path.insert(0, str(SUPP_ROOT))

from jsc_data import adjacency, target_removed
from data_loader_9ds import ALL_9_DATASETS, DATASET_CFG, load_any_dataset, seed_all
from run_case_v2 import atomic_write_json, atomic_save_torch, ensure_host_checkpoint, evaluate_validation_v2
from p1_models_and_ablations import build_p1_model, compute_loss_p1


def run_single_fit(
    dataset: str,
    seed: int,
    mode: str,
    out_dir: Path,
    tag: str,
    x: torch.Tensor,
    train: torch.Tensor,
    valid: Dict[str, torch.Tensor],
    full_adj,
    deg_np: np.ndarray,
    hashes: Dict[str, Any],
    host_ck: Dict[str, Any],
    anc_prior: float = 0.25,
    mu_override: float = None,
    epochs_override: int = None,
    force: bool = False,
) -> Dict[str, Any]:
    out_file = out_dir / f"{tag}.json"
    if out_file.exists() and not force:
        return json.loads(out_file.read_text(encoding="utf8"))

    cfg = DATASET_CFG[dataset]
    epochs = epochs_override if epochs_override is not None else cfg["finetune_epochs"]
    prim = cfg["primary_metric"]

    seed_all(880000 + seed * 1000)
    enc, pred = build_p1_model(dataset, x, mode=mode, backbone="gcn", anc_prior=anc_prior)
    enc.load_state_dict(host_ck["model"][0])
    pred.load_state_dict(host_ck["model"][1], strict=False)

    init_m, init_sc, _ = evaluate_validation_v2(enc, pred, x, full_adj, deg_np, valid)
    is_external = mode in ("gcn_gae", "ncn", "ra_gnn", "buddy_elph", "ocn_orth")
    base_gnn_lr = cfg["gnnlr"] * (0.15 if is_external else 0.05)
    base_pre_lr = cfg["prelr"] * (0.15 if is_external else 0.05)
    head_lr = 0.002

    opt = torch.optim.Adam(
        [
            dict(name="enc", params=list(enc.parameters()), lr=base_gnn_lr if is_external else 0.0),
            dict(name="host_pred", params=pred.host_parameters(), lr=base_pre_lr if is_external else 0.0),
            dict(name="savc", params=pred.savc_parameters(), lr=head_lr),
        ]
    )

    def bal_key(m):
        bal = m[prim] + 0.15 * m["hits20"] + 0.10 * m["cn0_hits20"] + 0.10 * m["pauc1"] + 0.10 * m["query_mrr"]
        return (round(bal, 6), round(m[prim], 6))

    def pure_key(m):
        return (round(m[prim], 6), round(m["hits20"] + m["pauc1"], 6))

    if mode in ("gcn_gae", "ncn", "ra_gnn", "buddy_elph"):
        best_bk, best_bm, best_bep = (-1e9, -1e9), init_m, 0
        best_pk, best_pm, best_pep = (-1e9, -1e9), init_m, 0
    else:
        best_bk, best_bm, best_bep = bal_key(init_m), init_m, 0
        best_pk, best_pm, best_pep = pure_key(init_m), init_m, 0

    batch_size = cfg["batch"]
    max_batches = cfg["max_batches"]
    edge_index_coo = torch.stack(full_adj.coo()[:2])
    began = time.perf_counter()

    for ep in range(1, epochs + 1):
        warmup_ep = 3
        if is_external or mode == "ncnc":
            progress = (ep - 1) / float(max(1, epochs))
            hf = hd = 0.1 + 0.9 * 0.5 * (1.0 + math.cos(math.pi * progress))
        elif ep <= warmup_ep:
            hf, hd = (ep - 1) / float(warmup_ep), 1.0
        else:
            progress = (ep - warmup_ep) / float(max(1, epochs - warmup_ep))
            hf = hd = 0.1 + 0.9 * 0.5 * (1.0 + math.cos(math.pi * progress))

        for pg in opt.param_groups:
            if pg["name"] == "enc":
                pg["lr"] = base_gnn_lr * hf
            elif pg["name"] == "host_pred":
                pg["lr"] = base_pre_lr * hf
            elif pg["name"] == "savc":
                pg["lr"] = head_lr * hd

        seed_all(seed * 100000 + 900 + ep)
        enc.train()
        pred.train()
        perm = torch.randperm(len(train), device=x.device)
        n_used = min(len(perm) // batch_size * batch_size, max_batches * batch_size) or len(perm)
        sel_perm = perm[:n_used]
        neg = negative_sampling(edge_index_coo, len(x), num_neg_samples=n_used)

        for b_i, ids in enumerate(sel_perm.split(batch_size)):
            b_neg = neg[:, b_i * len(ids) : (b_i + 1) * len(ids)].T
            visible = target_removed(train, ids, len(x))
            g = adjacency(visible, len(x))
            h = enc(x, g)
            pos = train[ids]
            pos_out, _ = pred.forward_with_diagnostics(h, g, pos.T)
            neg_out, neg_diag = pred.forward_with_diagnostics(h, g, b_neg.T)
            loss, _, _ = compute_loss_p1(pos_out, neg_out, neg_diag["cn_count"], mode, mu_override=mu_override)
            assert torch.isfinite(loss)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(list(enc.parameters()) + list(pred.parameters()), 5.0)
            opt.step()

        vm, _, _ = evaluate_validation_v2(enc, pred, x, full_adj, deg_np, valid, init_scores=init_sc)
        if bal_key(vm) > best_bk:
            best_bk, best_bm, best_bep = bal_key(vm), vm, ep
        if pure_key(vm) > best_pk:
            best_pk, best_pm, best_pep = pure_key(vm), vm, ep

    res = dict(
        status="COMPLETED",
        dataset=dataset,
        seed=seed,
        mode=mode,
        tag=tag,
        anc_prior=anc_prior,
        mu_override=mu_override,
        primary_metric=prim,
        best_epoch=best_bep,
        best_pure_epoch=best_pep,
        val=best_bm,
        val_pure=best_pm,
        added_params=sum(p.numel() for p in pred.savc_parameters()),
        wall_seconds=round(time.perf_counter() - began, 2),
        test=False,
    )
    atomic_write_json(out_file, res)
    print(f"V100_FIT {dataset}/s{seed}/{tag} | {prim}={best_pm[prim]*100:.2f}% (bal {best_bm[prim]*100:.2f}%) H20={best_bm['hits20']*100:.2f}% ({res['wall_seconds']}s)", flush=True)
    return res


def run_worker(task_type: str, dataset: str, seed: int):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    torch.set_num_threads(2)
    x, train, valid, hashes = load_any_dataset(dataset, seed, device, FORMAL_ROOT)
    full_adj = adjacency(train, len(x))
    deg_np = full_adj.storage.rowcount().detach().cpu().numpy()

    host_root = FORMAL_ROOT if seed in (0, 1, 2) else SUPP_ROOT
    host_ck_path = ensure_host_checkpoint(dataset, seed, x, train, valid, full_adj, deg_np, hashes, host_root)
    host_ck = torch.load(host_ck_path, map_location=device, weights_only=False)

    out_dir = SUPP_ROOT / "v100_runs" / task_type / dataset / f"s{seed}"
    out_dir.mkdir(parents=True, exist_ok=True)

    if task_type == "p1_2_ladder":
        modes = [
            "pure_ctrl_mlp",
            "ladder_salc_tvd",
            "ladder_salc_tvd_vetu",
            "ladder_verincn_h_bce",
            "ladder_verincn_bce",
        ]
        for m in modes:
            run_single_fit(dataset, seed, m, out_dir, m, x, train, valid, full_adj, deg_np, hashes, host_ck)

    elif task_type == "p1_5_tau":
        for tau in (0.05, 0.15, 0.25, 0.50, 1.00, 5.00):
            run_single_fit(
                dataset, seed, "savc_v2_full", out_dir, f"tau_{tau}",
                x, train, valid, full_adj, deg_np, hashes, host_ck,
                anc_prior=tau, epochs_override=20,
            )

    elif task_type == "p1_5_mu_dense":
        for mu in (0.02, 0.05, 0.12, 0.20):
            run_single_fit(
                dataset, seed, "savc_v2_full", out_dir, f"mu_{mu}",
                x, train, valid, full_adj, deg_np, hashes, host_ck,
                mu_override=mu, epochs_override=20,
            )

    elif task_type == "p1_5_collab_seeds":
        for m in ("ncn", "ncnc", "savc_v2_no_anc_split", "savc_v2_full"):
            run_single_fit(dataset, seed, m, out_dir, m, x, train, valid, full_adj, deg_np, hashes, host_ck)


def aggregate_v100():
    runs_dir = SUPP_ROOT / "v100_runs"
    summary: Dict[str, Any] = {}
    if not runs_dir.exists():
        return
    for p in runs_dir.rglob("*.json"):
        obj = json.loads(p.read_text(encoding="utf8"))
        rel = p.relative_to(runs_dir).parts
        task_type, ds, seed_str, tag = rel[0], rel[1], rel[2], p.stem
        summary.setdefault(task_type, {}).setdefault(ds, {}).setdefault(tag, {})[seed_str] = obj
    atomic_write_json(SUPP_ROOT / "v100_p1_results.json", summary)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--worker", action="store_true")
    p.add_argument("--task-type", type=str)
    p.add_argument("--dataset", type=str)
    p.add_argument("--seed", type=int)
    args = p.parse_args()

    if args.worker:
        run_worker(args.task_type, args.dataset, args.seed)
        return

    (SUPP_ROOT / "logs").mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()

    # Step A: P1-4a + P1-6a + P1-6b Diagnostics & Real Case Studies (fast, 1 process)
    diag_log = SUPP_ROOT / "logs" / "extract_p1_4a_6.log"
    status = dict(state="RUNNING_DIAG", completed=0, total=0, failed=0, elapsed_seconds=0.0)
    atomic_write_json(SUPP_ROOT / "STATUS_V100_P1.json", status)
    with diag_log.open("w", encoding="utf8") as lf:
        rc = subprocess.run([PYTHON_BIN, str(SUPP_ROOT / "extract_v100_p1_4a_6.py")], stdout=lf, stderr=lf).returncode
    if rc != 0:
        status["failed"] += 1

    # Step B: Build parallel worker queue
    tasks = []
    # 1. P1-2a/2b + P1-5a (mu=0) across all 9 datasets x 3 seeds
    for ds in ALL_9_DATASETS:
        for s in (0, 1, 2):
            tasks.append(("p1_2_ladder", ds, s))
    # 2. P1-5c ogbl_collab extra seeds (3, 4) -> 5 seeds total
    for s in (3, 4):
        tasks.append(("p1_5_collab_seeds", "ogbl_collab", s))
    # 3. P1-5b continuous tau_anc on 7 representative graphs x 3 seeds
    for ds in ("Cora", "Citeseer", "Pubmed", "Amazon_Photo", "Amazon_Computers", "Chameleon", "Actor"):
        for s in (0, 1, 2):
            tasks.append(("p1_5_tau", ds, s))
    # 4. P1-5a dense mu curve on Amazon_Computers & Coauthor_CS x 3 seeds
    for ds in ("Amazon_Computers", "Coauthor_CS"):
        for s in (0, 1, 2):
            tasks.append(("p1_5_mu_dense", ds, s))

    status.update(state="RUNNING_WORKERS", total=len(tasks), completed=0)
    atomic_write_json(SUPP_ROOT / "STATUS_V100_P1.json", status)

    def launch(t):
        tt, ds, s = t
        log_p = SUPP_ROOT / "logs" / f"{tt}_{ds}_s{s}.log"
        cmd = [
            PYTHON_BIN, str(SUPP_ROOT / "controller_v100_p1.py"),
            "--worker", "--task-type", tt, "--dataset", ds, "--seed", str(s),
        ]
        with log_p.open("a", encoding="utf8") as lf:
            proc = subprocess.run(cmd, stdout=lf, stderr=lf)
        return t, proc.returncode

    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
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
            atomic_write_json(SUPP_ROOT / "STATUS_V100_P1.json", status)
            aggregate_v100()

    aggregate_v100()
    status["state"] = "COMPLETED" if status["failed"] == 0 else "FINISHED_WITH_ERRORS"
    status["elapsed_seconds"] = round(time.perf_counter() - t0, 1)
    atomic_write_json(SUPP_ROOT / "STATUS_V100_P1.json", status)


if __name__ == "__main__":
    main()
