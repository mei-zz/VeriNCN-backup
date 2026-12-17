"""Formal multi-dataset runner for SAVC-v2, module ablations, and external baselines.

Runs one (dataset, seed) case across all 13 methods in a single GPU worker process
sharing the loaded dataset & graph in VRAM for maximum throughput.
Strictly train/validation only (test=False).
"""
import argparse
import hashlib
import json
import math
import os
import sys
import time
from pathlib import Path
from typing import Dict, Any, Tuple, List

import numpy as np
import torch
from torch.nn import functional as F
from torch_geometric.utils import negative_sampling

V2_ROOT = Path("/home/collaborator/jsc_ncn_v2")
sys.path.insert(0, str(V2_ROOT / "NeuralCommonNeighbor"))
sys.path.insert(0, str(V2_ROOT))

from model import GCN
from jsc_data import adjacency, digest, target_removed

from savc_v2_model import SAVCv2Predictor, ALL_METHODS
from data_loader_9ds import ALL_9_DATASETS, DATASET_CFG, load_any_dataset, seed_all
from metrics_v2 import evaluate_comprehensive_v2


def atomic_write_json(path: Path, obj: Any):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n", encoding="utf8")
    os.replace(tmp, path)


def atomic_save_torch(path: Path, obj: Any):
    tmp = path.with_suffix(path.suffix + ".tmp")
    torch.save(obj, tmp)
    os.replace(tmp, path)


def append_jsonl(path: Path, obj: Any):
    with path.open("a", encoding="utf8") as f:
        f.write(json.dumps(obj, allow_nan=False) + "\n")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_model_v2(dataset: str, x: torch.Tensor, mode: str) -> Tuple[GCN, SAVCv2Predictor]:
    cfg = DATASET_CFG[dataset]
    d = cfg["dim"]
    if dataset == "ogbl_collab":
        enc = GCN(
            x.shape[1], d, d, 1, cfg["gnndp"], ln=True, res=True,
            conv_fn="gcn", jk=False, edrop=cfg["preedp"],
            xdropout=cfg["xdp"], taildropout=cfg["tdp"],
        ).to(x.device)
    else:
        enc = GCN(
            x.shape[1], d, d, 1, cfg["gnndp"], ln=True,
            conv_fn="puregcn", jk=True,
            xdropout=cfg["xdp"], taildropout=cfg["tdp"],
        ).to(x.device)

    pred = SAVCv2Predictor(
        d, d, 1, 3, cfg["predp"], cfg["preedp"], ln=True,
        cndeg=cfg["cndeg"], use_xlin=True, tailact=True,
        twolayerlin=cfg["twolayerlin"],
        pt=cfg["pt"], alpha=cfg["alpha"], scale=cfg["scale"], offset=cfg["offset"],
        trainresdeg=cfg["trainresdeg"], testresdeg=cfg["testresdeg"],
        splitsize=cfg["splitsize"], mode=mode, sub_hidden=cfg["sub_hidden"],
    ).to(x.device)
    return enc, pred


@torch.no_grad()
def evaluate_validation_v2(
    enc: GCN,
    pred: SAVCv2Predictor,
    x: torch.Tensor,
    full_adj,
    deg_np: np.ndarray,
    valid: Dict[str, torch.Tensor],
    init_scores: np.ndarray = None,
) -> Tuple[Dict[str, float], np.ndarray, Dict[str, np.ndarray]]:
    enc.eval()
    pred.eval()
    h = enc(x, full_adj)

    queries = torch.cat([valid["edge"], valid["edge_neg"]], dim=0)
    n_pos = len(valid["edge"])
    score_chunks = []
    diag_chunks: Dict[str, list] = {}

    chunk_sz = 8192 if len(queries) > 25000 else 4096
    for q_chunk in queries.split(chunk_sz, dim=0):
        s_c, d_c = pred.forward_with_diagnostics(h, full_adj, q_chunk.T)
        score_chunks.append(s_c.flatten().detach().cpu().numpy())
        for k, v in d_c.items():
            diag_chunks.setdefault(k, []).append(v.detach().cpu().numpy())

    scores = np.concatenate(score_chunks, axis=0)
    diag = {k: np.concatenate(v, axis=0) for k, v in diag_chunks.items()}
    q_np = queries.detach().cpu().numpy()
    deg_u = deg_np[q_np[:, 0]]
    deg_v = deg_np[q_np[:, 1]]
    cn_count = diag["cn_count"]

    # Evaluate per-query 1:20 negatives if available (subsample up to 4000 queries on huge sets for speed)
    q_neg_scores = None
    if "query_neg_3d" in valid:
        q3d = valid["query_neg_3d"]
        q_flat = q3d.reshape(-1, 2)
        qn_chunks = []
        for qc in q_flat.split(8192, dim=0):
            sc_q, _ = pred.forward_with_diagnostics(h, full_adj, qc.T)
            qn_chunks.append(sc_q.flatten().detach().cpu().numpy())
        q_neg_scores = np.concatenate(qn_chunks, axis=0).reshape(len(q3d), 20)

    metrics = evaluate_comprehensive_v2(
        scores=scores,
        n_pos=n_pos,
        cn_count=cn_count,
        deg_u=deg_u,
        deg_v=deg_v,
        diag=diag,
        init_scores=init_scores,
        query_neg_scores=q_neg_scores,
    )
    diag["query"] = q_np
    diag["deg_u"] = deg_u
    diag["deg_v"] = deg_v
    diag["label"] = np.arange(len(scores)) < n_pos
    return metrics, scores, diag


def ensure_host_checkpoint(
    dataset: str,
    seed: int,
    x: torch.Tensor,
    train: torch.Tensor,
    valid: Dict[str, torch.Tensor],
    full_adj,
    deg_np: np.ndarray,
    hashes: Dict[str, Any],
    work_root: Path,
) -> Path:
    cfg = DATASET_CFG[dataset]
    epochs = cfg["host_epochs"]
    host_dir = work_root / "hosts" / f"{dataset}_B0_e{epochs}_s{seed}"
    host_dir.mkdir(parents=True, exist_ok=True)
    if (host_dir / "summary.json").exists() and (host_dir / "best.ckpt").exists():
        return host_dir / "best.ckpt"

    # Reuse already-trained 100-epoch host for Cora/Citeseer/Pubmed from SAVC-v1
    if dataset in ("Cora", "Citeseer", "Pubmed") and epochs == 100:
        v1_host = Path(f"/home/zhoulihui/savc_ncn_20261124/hosts/{dataset}_B0_e100_s{seed}/best.ckpt")
        if v1_host.exists():
            enc, pred = build_model_v2(dataset, x, mode="ncnc")
            ck = torch.load(v1_host, map_location=x.device, weights_only=False)
            enc.load_state_dict(ck["model"][0])
            pred.load_state_dict(ck["model"][1], strict=False)
            val_m, _, _ = evaluate_validation_v2(enc, pred, x, full_adj, deg_np, valid)
            atomic_save_torch(
                host_dir / "best.ckpt",
                dict(model=ck["model"], epoch=ck["epoch"], best_epoch=ck["best_epoch"], val=val_m, reused_from=str(v1_host)),
            )
            atomic_write_json(
                host_dir / "summary.json",
                dict(status="COMPLETED", dataset=dataset, seed=seed, epochs=epochs, best_epoch=ck["best_epoch"], val=val_m, reused_from=str(v1_host), test=False),
            )
            print(f"REUSED_V1_HOST {dataset} s{seed} H100={val_m['hits100']:.4f}", flush=True)
            return host_dir / "best.ckpt"

    seed_all(seed)
    enc, pred = build_model_v2(dataset, x, mode="ncnc")
    opt = torch.optim.Adam(
        [
            dict(params=enc.parameters(), lr=cfg["gnnlr"]),
            dict(params=pred.host_parameters(), lr=cfg["prelr"]),
        ]
    )
    prim = cfg["primary_metric"]
    best_score = -1.0
    best_ep = 0
    began = time.perf_counter()
    batch_size = cfg["batch"]
    max_batches = cfg["max_batches"]
    edge_index_coo = torch.stack(full_adj.coo()[:2])

    for ep in range(1, epochs + 1):
        seed_all(seed * 100000 + ep)
        enc.train()
        pred.train()
        perm = torch.randperm(len(train), device=x.device)
        n_used = min(len(perm) // batch_size * batch_size, max_batches * batch_size)
        if n_used == 0:
            n_used = len(perm)
        sel_perm = perm[:n_used]
        neg = negative_sampling(edge_index_coo, len(x), num_neg_samples=n_used)

        losses = []
        t0 = time.perf_counter()
        for b_i, ids in enumerate(sel_perm.split(batch_size)):
            b_neg = neg[:, b_i * len(ids) : (b_i + 1) * len(ids)].T
            visible = target_removed(train, ids, len(x))
            g = adjacency(visible, len(x))
            h = enc(x, g)
            pos = train[ids]
            loss = F.softplus(-pred(h, g, pos.T)).mean() + F.softplus(pred(h, g, b_neg.T)).mean()
            assert torch.isfinite(loss)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(list(enc.parameters()) + list(pred.parameters()), 5.0)
            opt.step()
            losses.append(float(loss.detach()))

        val_m, _, _ = evaluate_validation_v2(enc, pred, x, full_adj, deg_np, valid)
        row = dict(epoch=ep, loss=float(np.mean(losses)), seconds=time.perf_counter() - t0, **val_m)
        append_jsonl(host_dir / "curve.jsonl", row)

        cur_score = val_m[prim] + 0.10 * val_m["hits20"] + 0.05 * val_m["pauc1"]
        if cur_score > best_score:
            best_score = cur_score
            best_ep = ep
            base_sd = {
                k: v for k, v in pred.state_dict().items()
                if k.split(".")[0] in {"xcnlin", "xijlin", "lin", "xlin", "ptlin", "lins", "alpha", "pt", "scale", "offset", "beta"}
            }
            atomic_save_torch(
                host_dir / "best.ckpt",
                dict(model=[enc.state_dict(), base_sd], epoch=ep, best_epoch=best_ep, val=val_m),
            )

    best_ck = torch.load(host_dir / "best.ckpt", map_location=x.device, weights_only=False)
    atomic_write_json(
        host_dir / "summary.json",
        dict(
            status="COMPLETED",
            dataset=dataset,
            seed=seed,
            epochs=epochs,
            best_epoch=best_ep,
            val=best_ck["val"],
            wall_seconds=time.perf_counter() - began,
            hashes=hashes,
            test=False,
        ),
    )
    print(f"TRAINED_HOST {dataset} s{seed} e{epochs} best_ep={best_ep} {prim}={best_ck['val'][prim]:.4f}", flush=True)
    return host_dir / "best.ckpt"


def compute_loss_v2(
    pos_scores: torch.Tensor,
    neg_scores: torch.Tensor,
    neg_cn: torch.Tensor,
    mode: str,
) -> Tuple[torch.Tensor, float, float]:
    pos_s = pos_scores.flatten()
    neg_s = neg_scores.flatten()
    bce = F.softplus(-pos_s).mean() + F.softplus(neg_s).mean()

    # SAVC-v2 unified balanced front-ranking cold-negative margin (mu = 0.08)
    if mode in ("savc_v2_full", "savc_v2_no_anc_split", "savc_v2_ctrl_shuffled"):
        cn0_mask = neg_cn.flatten() == 0
        cand_neg = neg_s[cn0_mask] if cn0_mask.sum() >= 8 else neg_s
        k_hard = max(8, min(24, cand_neg.numel() // 25))
        hard_neg = torch.topk(cand_neg, k=min(k_hard, cand_neg.numel())).values
        diff = hard_neg.unsqueeze(0) - pos_s.unsqueeze(1) + 0.4
        front_loss = F.softplus(diff).mean()
        return bce + 0.08 * front_loss, float(bce.detach()), float(front_loss.detach())
    return bce, float(bce.detach()), 0.0


def run_single_method(
    dataset: str,
    seed: int,
    mode: str,
    x: torch.Tensor,
    train: torch.Tensor,
    valid: Dict[str, torch.Tensor],
    full_adj,
    deg_np: np.ndarray,
    hashes: Dict[str, Any],
    host_ck: Dict[str, Any],
    host_ck_path: Path,
    work_root: Path,
    force: bool = False,
):
    run_dir = work_root / "runs" / dataset / f"s{seed}_{mode}"
    if (run_dir / "summary.json").exists() and not force:
        print(f"SKIP {dataset}/s{seed}_{mode}", flush=True)
        return
    run_dir.mkdir(parents=True, exist_ok=True)

    cfg = DATASET_CFG[dataset]
    epochs = cfg["finetune_epochs"]
    prim = cfg["primary_metric"]

    seed_all(880000 + seed * 1000)
    enc, pred = build_model_v2(dataset, x, mode=mode)
    enc.load_state_dict(host_ck["model"][0])
    pred.load_state_dict(host_ck["model"][1], strict=False)

    init_metrics, init_scores, init_diag = evaluate_validation_v2(
        enc, pred, x, full_adj, deg_np, valid
    )

    savc_params = pred.savc_parameters()
    host_pred_params = pred.host_parameters()
    enc_params = list(enc.parameters())

    is_external = mode in ("gcn_gae", "ncn", "ra_gnn", "buddy_elph", "ocn_orth")
    base_gnn_lr = cfg["gnnlr"] * (0.15 if is_external else 0.05)
    base_pre_lr = cfg["prelr"] * (0.15 if is_external else 0.05)
    head_lr = 0.002

    opt = torch.optim.Adam(
        [
            dict(name="enc", params=enc_params, lr=base_gnn_lr if is_external else 0.0),
            dict(name="host_pred", params=host_pred_params, lr=base_pre_lr if is_external else 0.0),
            dict(name="savc", params=savc_params, lr=head_lr),
        ]
    )

    def balanced_key(m: Dict[str, float]) -> Tuple[float, float]:
        # Balanced primary selection: primary metric + front-of-list & cold-start tie-stabilization
        bal = m[prim] + 0.15 * m["hits20"] + 0.10 * m["cn0_hits20"] + 0.10 * m["pauc1"] + 0.10 * m["query_mrr"]
        return (round(bal, 6), round(m[prim], 6))

    def pure_prim_key(m: Dict[str, float]) -> Tuple[float, float]:
        return (round(m[prim], 6), round(m["hits20"] + m["pauc1"], 6))

    # For structural sub-models (gcn_gae, ncn, ra_gnn, buddy_elph), step 0 uses untrained/mismatched
    # readout before epoch 1 adaptation, so select best across epochs 1..epochs;
    # for NCNC and SAVC-v2 variants, step 0 is the exact converged host checkpoint.
    if mode in ("gcn_gae", "ncn", "ra_gnn", "buddy_elph"):
        best_bal_key = (-1e9, -1e9)
        best_bal_ep = 0
        best_bal_m = init_metrics
        best_pure_key = (-1e9, -1e9)
        best_pure_ep = 0
        best_pure_m = init_metrics
    else:
        best_bal_key = balanced_key(init_metrics)
        best_bal_ep = 0
        best_bal_m = init_metrics
        best_pure_key = pure_prim_key(init_metrics)
        best_pure_ep = 0
        best_pure_m = init_metrics

    def save_inter(tag: str, sc: np.ndarray, dg: Dict[str, np.ndarray]):
        # Cap saved per-query rows at 20,000 for huge datasets like collab to save disk
        max_rows = min(len(sc), 20000)
        np.savez_compressed(
            run_dir / f"{tag}_intermediates.npz",
            score=sc[:max_rows].astype(np.float32),
            init_score=init_scores[:max_rows].astype(np.float32),
            query=dg["query"][:max_rows].astype(np.int32),
            label=dg["label"][:max_rows],
            cn_count=dg["cn_count"][:max_rows].astype(np.float32),
            deg_u=dg["deg_u"][:max_rows].astype(np.float32),
            deg_v=dg["deg_v"][:max_rows].astype(np.float32),
            mass_L=dg["mass_L"][:max_rows].astype(np.float32),
            mass_R=dg["mass_R"][:max_rows].astype(np.float32),
            mass_anc_L=dg["mass_anc_L"][:max_rows].astype(np.float32),
            mass_anc_R=dg["mass_anc_R"][:max_rows].astype(np.float32),
            cnt_L=dg["cnt_L"][:max_rows].astype(np.float32),
            cnt_R=dg["cnt_R"][:max_rows].astype(np.float32),
            anc_L=dg["anc_L"][:max_rows].astype(np.float32),
            anc_R=dg["anc_R"][:max_rows].astype(np.float32),
            norm_Z0=dg["norm_Z0"][:max_rows].astype(np.float32),
            norm_Zadd=dg["norm_Zadd"][:max_rows].astype(np.float32),
            norm_Zcons=dg["norm_Zcons"][:max_rows].astype(np.float32),
            norm_Zasym=dg["norm_Zasym"][:max_rows].astype(np.float32),
            cos_LR=dg["cos_LR"][:max_rows].astype(np.float32),
            wb_norm=dg["wb_norm"][:max_rows].astype(np.float32),
            s_regime=dg["s_regime"][:max_rows].astype(np.float32),
        )

    save_inter("best", init_scores, init_diag)
    batch_size = cfg["batch"]
    max_batches = cfg["max_batches"]
    edge_index_coo = torch.stack(full_adj.coo()[:2])
    began = time.perf_counter()
    torch.cuda.reset_peak_memory_stats(x.device)

    for ep in range(1, epochs + 1):
        warmup_ep = 3
        if is_external or mode == "ncnc":
            progress = (ep - 1) / float(max(1, epochs))
            host_factor = 0.1 + 0.9 * 0.5 * (1.0 + math.cos(math.pi * progress))
            head_factor = host_factor
        else:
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

        bce_losses, front_losses = [], []
        t_ep = time.perf_counter()

        for b_i, ids in enumerate(sel_perm.split(batch_size)):
            b_neg = neg[:, b_i * len(ids) : (b_i + 1) * len(ids)].T
            visible = target_removed(train, ids, len(x))
            g = adjacency(visible, len(x))
            h = enc(x, g)
            pos = train[ids]

            pos_out, _ = pred.forward_with_diagnostics(h, g, pos.T)
            neg_out, neg_diag = pred.forward_with_diagnostics(h, g, b_neg.T)
            loss, bce_val, front_val = compute_loss_v2(pos_out, neg_out, neg_diag["cn_count"], mode)
            assert torch.isfinite(loss)

            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(list(enc.parameters()) + list(pred.parameters()), 5.0)
            opt.step()

            bce_losses.append(bce_val)
            front_losses.append(front_val)

        val_m, val_sc, val_dg = evaluate_validation_v2(
            enc, pred, x, full_adj, deg_np, valid, init_scores=init_scores
        )
        ep_sec = time.perf_counter() - t_ep
        mod_scalars = pred.get_module_scalars()

        cur_bal = balanced_key(val_m)
        if cur_bal > best_bal_key:
            best_bal_key = cur_bal
            best_bal_ep = ep
            best_bal_m = val_m
            save_inter("best", val_sc, val_dg)

        cur_pure = pure_prim_key(val_m)
        if cur_pure > best_pure_key:
            best_pure_key = cur_pure
            best_pure_ep = ep
            best_pure_m = val_m

        row = dict(
            epoch=ep,
            bce_loss=float(np.mean(bce_losses)),
            front_loss=float(np.mean(front_losses)),
            seconds=ep_sec,
            module_scalars=mod_scalars,
            **val_m,
        )
        append_jsonl(run_dir / "curve.jsonl", row)

    total_sec = time.perf_counter() - began
    peak_mib = float(torch.cuda.max_memory_allocated(x.device) / (1024.0 ** 2))
    summary = dict(
        status="COMPLETED",
        dataset=dataset,
        seed=seed,
        mode=mode,
        category=cfg["category"],
        primary_metric=prim,
        epochs=epochs,
        host_checkpoint=str(host_ck_path),
        initial=init_metrics,
        best_epoch=best_bal_ep,
        val=best_bal_m,
        best_pure_epoch=best_pure_ep,
        val_pure=best_pure_m,
        last=val_m,
        final_module_scalars=mod_scalars,
        wall_seconds=total_sec,
        sec_per_epoch=total_sec / max(1, epochs),
        peak_vram_mib=peak_mib,
        hashes=hashes,
        test=False,
    )
    atomic_write_json(run_dir / "summary.json", summary)
    print(
        f"DONE {dataset}/s{seed}/{mode:20s} | {prim}={best_bal_m[prim]*100:5.2f}%(pure {best_pure_m[prim]*100:5.2f}%) "
        f"H20={best_bal_m['hits20']*100:5.2f}% MRR={best_bal_m['mrr']*100:5.2f}% qMRR={best_bal_m['query_mrr']*100:5.2f}% "
        f"CN0_H20={best_bal_m['cn0_hits20']*100:5.2f}% pAUC1={best_bal_m['pauc1']*100:5.2f}% ({total_sec:.1f}s)",
        flush=True,
    )


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--work-root", type=Path, default=Path("/home/zhoulihui/savc_v2_formal_20261124"))
    p.add_argument("--dataset", choices=ALL_9_DATASETS, required=True)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--methods", nargs="*", default=list(ALL_METHODS))
    p.add_argument("--force", action="store_true")
    args = p.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    torch.set_num_threads(2)
    work_root = args.work_root.resolve()

    x, train, valid, hashes = load_any_dataset(args.dataset, args.seed, device, work_root)
    full_adj = adjacency(train, len(x))
    deg_np = full_adj.storage.rowcount().detach().cpu().numpy()

    host_ck_path = ensure_host_checkpoint(
        args.dataset, args.seed, x, train, valid, full_adj, deg_np, hashes, work_root
    )
    host_ck = torch.load(host_ck_path, map_location=device, weights_only=False)

    for m in args.methods:
        run_single_method(
            dataset=args.dataset,
            seed=args.seed,
            mode=m,
            x=x,
            train=train,
            valid=valid,
            full_adj=full_adj,
            deg_np=deg_np,
            hashes=hashes,
            host_ck=host_ck,
            host_ck_path=host_ck_path,
            work_root=work_root,
            force=args.force,
        )


if __name__ == "__main__":
    main()
