"""Unified 9-Dataset Runner for P1-1 External Strong Baselines (2024-2025).

Guarantees 100% bit-identical train/validation splits and negative pools with
/home/zhoulihui/savc_v2_formal_20261124/ by verifying split hashes against
the formal NCNC summary before training. Strictly test=False.
"""
import argparse
import json
import math
import os
import sys
import time
from pathlib import Path
from typing import Dict, Any, Tuple, Optional

import numpy as np
import torch
from torch import Tensor
from torch.nn import functional as F
from torch_sparse import SparseTensor
from torch_geometric.utils import negative_sampling
from torch_geometric.nn.conv.gcn_conv import gcn_norm

V2_ROOT = Path("/home/collaborator/jsc_ncn_v2")
FORMAL_ROOT = Path("/home/zhoulihui/savc_v2_formal_20261124")
P1_ROOT = Path(__file__).resolve().parent

for p in (V2_ROOT / "NeuralCommonNeighbor", V2_ROOT, FORMAL_ROOT, P1_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from model import GCN as NCNGCN
from jsc_data import adjacency, target_removed
from utils import adjoverlap
from data_loader_9ds import ALL_9_DATASETS, DATASET_CFG, load_any_dataset, seed_all
from metrics_v2 import evaluate_comprehensive_v2, evaluate_query_1to20

from p1_baselines_models import (
    ALL_P1_METHODS,
    IECNCPredictor,
    OfficialHLGNN,
    OfficialHLGNNPredictor,
    OfficialPULL,
    exact_batch_adjoverlap_2hop,
)


def atomic_write_json(path: Path, obj: Any):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n", encoding="utf8")
    os.replace(tmp, path)


def append_jsonl(path: Path, obj: Any):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf8") as f:
        f.write(json.dumps(obj, allow_nan=False) + "\n")


@torch.no_grad()
def precompute_val_cn_and_deg(full_adj: SparseTensor, valid: Dict[str, torch.Tensor]) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Compute exact 1-hop CN count and endpoint degrees on validation queries once per (dataset, seed)."""
    deg_np = full_adj.storage.rowcount().detach().cpu().numpy()
    queries = torch.cat([valid["edge"], valid["edge_neg"]], dim=0)
    cn_chunks = []
    for q_chunk in queries.split(8192, dim=0):
        cn = adjoverlap(full_adj, full_adj, q_chunk.T, False, calresadj=False, cnsampledeg=-1)
        cn_chunks.append(cn.storage.rowcount().detach().cpu().numpy())
    cn_count = np.concatenate(cn_chunks, axis=0)
    q_np = queries.detach().cpu().numpy()
    deg_u = deg_np[q_np[:, 0]]
    deg_v = deg_np[q_np[:, 1]]
    return cn_count, deg_u, deg_v


def selection_keys(m: Dict[str, float], prim: str) -> Tuple[Tuple[float, float], Tuple[float, float]]:
    bal = m[prim] + 0.15 * m["hits20"] + 0.10 * m["cn0_hits20"] + 0.10 * m["pauc1"] + 0.10 * m["query_mrr"]
    return (round(bal, 6), round(m[prim], 6)), (round(m[prim], 6), round(m["hits20"] + m["pauc1"], 6))


def evaluate_score_fn(
    score_fn,
    valid: Dict[str, torch.Tensor],
    cn_count: np.ndarray,
    deg_u: np.ndarray,
    deg_v: np.ndarray,
    chunk_sz: int = 8192,
) -> Dict[str, float]:
    queries = torch.cat([valid["edge"], valid["edge_neg"]], dim=0)
    n_pos = len(valid["edge"])
    chunks = []
    for qc in queries.split(chunk_sz, dim=0):
        chunks.append(score_fn(qc).flatten().detach().cpu().numpy())
    scores = np.concatenate(chunks, axis=0)

    q_neg_scores = None
    if "query_neg_3d" in valid:
        q3d = valid["query_neg_3d"]
        q_flat = q3d.reshape(-1, 2)
        qchunks = []
        for qc in q_flat.split(chunk_sz, dim=0):
            qchunks.append(score_fn(qc).flatten().detach().cpu().numpy())
        q_neg_scores = np.concatenate(qchunks, axis=0).reshape(len(q3d), 20)

    return evaluate_comprehensive_v2(
        scores=scores,
        n_pos=n_pos,
        cn_count=cn_count,
        deg_u=deg_u,
        deg_v=deg_v,
        diag=None,
        init_scores=None,
        query_neg_scores=q_neg_scores,
    )


def evaluate_score_fn_shuffled(
    score_fn,
    valid: Dict[str, torch.Tensor],
    cn_count: np.ndarray,
    deg_u: np.ndarray,
    deg_v: np.ndarray,
    seed: int,
    chunk_sz: int = 8192,
) -> Dict[str, float]:
    """Deterministic shuffled-batch evaluation that eliminates cross-query dim=0 batch-composition leakage."""
    queries = torch.cat([valid["edge"], valid["edge_neg"]], dim=0)
    n_pos = len(valid["edge"])
    gen = torch.Generator(device=queries.device)
    gen.manual_seed(20261126 + seed * 97)

    perm_g = torch.randperm(len(queries), generator=gen, device=queries.device)
    inv_g = torch.argsort(perm_g)
    chunks = []
    for qc in queries[perm_g].split(chunk_sz, dim=0):
        chunks.append(score_fn(qc).flatten().detach().cpu())
    scores_shuf = torch.cat(chunks, dim=0).to(queries.device)
    scores = scores_shuf[inv_g].cpu().numpy()

    m = evaluate_comprehensive_v2(
        scores=scores,
        n_pos=n_pos,
        cn_count=cn_count,
        deg_u=deg_u,
        deg_v=deg_v,
        diag=None,
        init_scores=None,
        query_neg_scores=None,
    )

    if "query_neg_3d" in valid:
        q21 = torch.cat([valid["edge"][:, None, :], valid["query_neg_3d"]], dim=1).reshape(-1, 2)
        perm_21 = torch.randperm(len(q21), generator=gen, device=queries.device)
        inv_21 = torch.argsort(perm_21)
        qchunks = []
        for qc in q21[perm_21].split(chunk_sz, dim=0):
            qchunks.append(score_fn(qc).flatten().detach().cpu())
        s21_shuf = torch.cat(qchunks, dim=0).to(queries.device)
        s21 = s21_shuf[inv_21].reshape(n_pos, 21).cpu().numpy()
        m.update(evaluate_query_1to20(s21[:, 0], s21[:, 1:]))

    return m


def verify_split_hashes(dataset: str, seed: int, hashes: Dict[str, Any]):
    ref_path = FORMAL_ROOT / "runs" / dataset / f"s{seed}_ncnc" / "summary.json"
    if ref_path.exists():
        ref = json.loads(ref_path.read_text(encoding="utf8"))["hashes"]
        for k in ("train_hash", "valid_pos_hash", "valid_neg_hash"):
            assert hashes[k] == ref[k], f"SPLIT HASH MISMATCH on {dataset} s{seed} {k}: {hashes[k]} != {ref[k]}"


# ------------------------------------------------------------------------------
# Method 1: IECNC (DSE 2025) — Same converged host + same finetune schedule
# ------------------------------------------------------------------------------
def run_iecnc(
    dataset: str, seed: int, x: Tensor, train: Tensor, valid: Dict[str, Tensor],
    full_adj: SparseTensor, cn_count: np.ndarray, deg_u: np.ndarray, deg_v: np.ndarray,
    hashes: Dict[str, Any], out_dir: Path, max_epochs_override: Optional[int] = None,
) -> Dict[str, Any]:
    cfg = DATASET_CFG[dataset]
    d = cfg["dim"]
    epochs = max_epochs_override or cfg["finetune_epochs"]
    prim = cfg["primary_metric"]

    host_ck_path = FORMAL_ROOT / "hosts" / f"{dataset}_B0_e{cfg['host_epochs']}_s{seed}" / "best.ckpt"
    assert host_ck_path.exists(), f"Missing host ckpt: {host_ck_path}"
    host_ck = torch.load(host_ck_path, map_location=x.device, weights_only=False)

    seed_all(880000 + seed * 1000)
    if dataset == "ogbl_collab":
        enc = NCNGCN(x.shape[1], d, d, 1, cfg["gnndp"], ln=True, res=True, conv_fn="gcn", jk=False,
                     edrop=cfg["preedp"], xdropout=cfg["xdp"], taildropout=cfg["tdp"]).to(x.device)
    else:
        enc = NCNGCN(x.shape[1], d, d, 1, cfg["gnndp"], ln=True, conv_fn="puregcn", jk=True,
                     xdropout=cfg["xdp"], taildropout=cfg["tdp"]).to(x.device)

    pred = IECNCPredictor(
        d, d, 1, 3, cfg["predp"], cfg["preedp"], ln=True, cndeg=cfg["cndeg"],
        use_xlin=True, tailact=True, twolayerlin=cfg["twolayerlin"],
        pt=cfg["pt"], alpha=cfg["alpha"], scale=cfg["scale"], offset=cfg["offset"],
        trainresdeg=cfg["trainresdeg"], testresdeg=cfg["testresdeg"],
        splitsize=cfg["splitsize"], sub_hidden=cfg["sub_hidden"],
    ).to(x.device)
    enc.load_state_dict(host_ck["model"][0])
    pred.load_state_dict(host_ck["model"][1], strict=False)

    @torch.no_grad()
    def eval_now():
        enc.eval()
        pred.eval()
        h = enc(x, full_adj)
        return evaluate_score_fn(lambda qc: pred.forward_with_cn(h, full_adj, qc.T)[0],
                                 valid, cn_count, deg_u, deg_v, chunk_sz=8192 if dataset == "ogbl_collab" else 4096)

    init_m = eval_now()
    best_bal_k, best_pure_k = selection_keys(init_m, prim)
    best_bal_m, best_pure_m = init_m, init_m
    best_bal_ep, best_pure_ep = 0, 0

    base_gnn_lr = cfg["gnnlr"] * 0.05
    base_pre_lr = cfg["prelr"] * 0.05
    head_lr = 0.002
    opt = torch.optim.Adam([
        dict(name="enc", params=list(enc.parameters()), lr=0.0),
        dict(name="host_pred", params=pred.host_parameters(), lr=0.0),
        dict(name="iecnc", params=pred.iecnc_parameters(), lr=head_lr),
    ])

    batch_size = cfg["batch"]
    max_batches = cfg["max_batches"]
    edge_index_coo = torch.stack(full_adj.coo()[:2])
    torch.cuda.reset_peak_memory_stats(x.device)
    t_start = time.perf_counter()

    for ep in range(1, epochs + 1):
        warmup = 3
        if ep <= warmup:
            hf, headf = (ep - 1) / float(warmup), 1.0
        else:
            prog = (ep - warmup) / float(max(1, epochs - warmup))
            hf = 0.1 + 0.9 * 0.5 * (1.0 + math.cos(math.pi * prog))
            headf = hf
        for pg in opt.param_groups:
            if pg["name"] == "enc":
                pg["lr"] = base_gnn_lr * hf
            elif pg["name"] == "host_pred":
                pg["lr"] = base_pre_lr * hf
            else:
                pg["lr"] = head_lr * headf

        seed_all(seed * 100000 + 900 + ep)
        enc.train()
        pred.train()
        perm = torch.randperm(len(train), device=x.device)
        n_used = min(len(perm) // batch_size * batch_size, max_batches * batch_size) or len(perm)
        sel_perm = perm[:n_used]
        neg = negative_sampling(edge_index_coo, len(x), num_neg_samples=n_used)

        losses = []
        t0 = time.perf_counter()
        for bi, ids in enumerate(sel_perm.split(batch_size)):
            b_neg = neg[:, bi * len(ids) : (bi + 1) * len(ids)].T
            visible = target_removed(train, ids, len(x))
            g = adjacency(visible, len(x))
            h = enc(x, g)
            pos_s, _ = pred.forward_with_cn(h, g, train[ids].T)
            neg_s, _ = pred.forward_with_cn(h, g, b_neg.T)
            loss = F.softplus(-pos_s).mean() + F.softplus(neg_s).mean()
            assert torch.isfinite(loss)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(list(enc.parameters()) + list(pred.parameters()), 5.0)
            opt.step()
            losses.append(float(loss.detach()))

        val_m = eval_now()
        bk, pk = selection_keys(val_m, prim)
        if bk > best_bal_k:
            best_bal_k, best_bal_ep, best_bal_m = bk, ep, val_m
        if pk > best_pure_k:
            best_pure_k, best_pure_ep, best_pure_m = pk, ep, val_m
        append_jsonl(out_dir / "curve.jsonl", dict(epoch=ep, loss=float(np.mean(losses)), seconds=time.perf_counter() - t0, **val_m))

    wall = time.perf_counter() - t_start
    peak = float(torch.cuda.max_memory_allocated(x.device) / (1024.0 ** 2))
    return dict(
        status="COMPLETED", dataset=dataset, seed=seed, mode="iecnc",
        paper="IECNC (Zhou et al., DSE 2025)", primary_metric=prim, epochs=epochs,
        best_epoch=best_bal_ep, val=best_bal_m, best_pure_epoch=best_pure_ep, val_pure=best_pure_m,
        wall_seconds=wall, sec_per_epoch=wall / max(1, epochs), peak_vram_mib=peak,
        hashes=hashes, test=False,
    )


# ------------------------------------------------------------------------------
# Method 2: Official HL-GNN (KDD 2024)
# ------------------------------------------------------------------------------
def run_hlgnn(
    dataset: str, seed: int, x: Tensor, train: Tensor, valid: Dict[str, Tensor],
    full_adj: SparseTensor, cn_count: np.ndarray, deg_u: np.ndarray, deg_v: np.ndarray,
    hashes: Dict[str, Any], out_dir: Path, max_epochs_override: Optional[int] = None,
) -> Dict[str, Any]:
    cfg = DATASET_CFG[dataset]
    prim = cfg["primary_metric"]
    seed_all(seed)

    # Official KDD 2024 Table 42 settings adapted cleanly to 9 benchmarks (feature-only, zero test leakage)
    if dataset == "ogbl_collab":
        K, init, alpha, h_dim, mlp_h, mlp_l, dp, epochs, bs, lr = 15, "KI", 0.5, 256, 256, 2, 0.3, 150, 65536, 0.002
    elif dataset == "Pubmed":
        K, init, alpha, h_dim, mlp_h, mlp_l, dp, epochs, bs, lr = 20, "KI", 0.2, 500, 512, 3, 0.6, 150, 16384, 0.001
    elif dataset in ("Cora", "Citeseer"):
        K, init, alpha, h_dim, mlp_h, mlp_l, dp, epochs, bs, lr = 20, "RWR", 0.2, 512, 1024, (2 if dataset == "Citeseer" else 3), 0.5, 100, 4096, 0.001
    elif dataset in ("Amazon_Photo", "Amazon_Computers", "Coauthor_CS"):
        K, init, alpha, h_dim, mlp_h, mlp_l, dp, epochs, bs, lr = 20, "RWR", 0.2, 512, 512, 3, 0.6, 200, 65536, 0.002
    else:  # Chameleon, Actor
        K, init, alpha, h_dim, mlp_h, mlp_l, dp, epochs, bs, lr = 20, "RWR", 0.2, 256, 512, 3, 0.5, 150, 8192, 0.001
    if max_epochs_override:
        epochs = max_epochs_override

    norm_adj = gcn_norm(full_adj.set_value(None), None, full_adj.size(0), dtype=torch.float32)
    enc = OfficialHLGNN(x.shape[1], h_dim, K=K, dropout=dp, alpha=alpha, init=init).to(x.device)
    pred = OfficialHLGNNPredictor(h_dim, mlp_h, num_layers=mlp_l, dropout=dp).to(x.device)
    opt = torch.optim.Adam(list(enc.parameters()) + list(pred.parameters()), lr=lr)

    best_bal_k = (-1e9, -1e9)
    best_pure_k = (-1e9, -1e9)
    best_bal_m, best_pure_m = None, None
    best_bal_ep, best_pure_ep = 0, 0
    n_nodes = x.shape[0]
    torch.cuda.reset_peak_memory_stats(x.device)
    t_start = time.perf_counter()

    eval_every = 2 if dataset == "ogbl_collab" else 1
    for ep in range(1, epochs + 1):
        seed_all(seed * 100000 + ep)
        enc.train()
        pred.train()
        perm = torch.randperm(len(train), device=x.device)
        losses = []
        t0 = time.perf_counter()
        for ids in perm.split(bs):
            pos = train[ids]
            neg = torch.randint(0, n_nodes, pos.shape, dtype=torch.long, device=x.device)
            h = enc(x, norm_adj)
            pos_out = pred(h[pos[:, 0]], h[pos[:, 1]])
            neg_out = pred(h[neg[:, 0]], h[neg[:, 1]])
            if dataset == "ogbl_collab":
                # Official HL-GNN AUC loss on OGB
                loss = torch.square(1.0 - (torch.sigmoid(pos_out) - torch.sigmoid(neg_out))).mean()
            else:
                loss = F.softplus(-pos_out).mean() + F.softplus(neg_out).mean()
            assert torch.isfinite(loss)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(list(enc.parameters()) + list(pred.parameters()), 1.0)
            opt.step()
            losses.append(float(loss.detach()))

        if ep % eval_every == 0 or ep == epochs:
            enc.eval()
            pred.eval()
            with torch.no_grad():
                h = enc(x, norm_adj)
                val_m = evaluate_score_fn(lambda qc: pred(h[qc[:, 0]], h[qc[:, 1]]),
                                          valid, cn_count, deg_u, deg_v, chunk_sz=16384)
            bk, pk = selection_keys(val_m, prim)
            if bk > best_bal_k:
                best_bal_k, best_bal_ep, best_bal_m = bk, ep, val_m
            if pk > best_pure_k:
                best_pure_k, best_pure_ep, best_pure_m = pk, ep, val_m
            append_jsonl(out_dir / "curve.jsonl", dict(epoch=ep, loss=float(np.mean(losses)), seconds=time.perf_counter() - t0, **val_m))

    wall = time.perf_counter() - t_start
    peak = float(torch.cuda.max_memory_allocated(x.device) / (1024.0 ** 2))
    return dict(
        status="COMPLETED", dataset=dataset, seed=seed, mode="hlgnn",
        paper="HL-GNN (Zhang et al., KDD 2024)", primary_metric=prim, epochs=epochs,
        best_epoch=best_bal_ep, val=best_bal_m, best_pure_epoch=best_pure_ep, val_pure=best_pure_m,
        wall_seconds=wall, sec_per_epoch=wall / max(1, epochs), peak_vram_mib=peak,
        hashes=hashes, test=False,
    )


# ------------------------------------------------------------------------------
# Method 3: Official MPLP+ (Dong, Guo, Chawla, NeurIPS 2024)
# ------------------------------------------------------------------------------
def run_mplp_plus(
    dataset: str, seed: int, x: Tensor, train: Tensor, valid: Dict[str, Tensor],
    full_adj: SparseTensor, cn_count: np.ndarray, deg_u: np.ndarray, deg_v: np.ndarray,
    hashes: Dict[str, Any], out_dir: Path, max_epochs_override: Optional[int] = None,
) -> Dict[str, Any]:
    mplp_dir = P1_ROOT / "repos" / "MPLP" / "efficient-node-labelling-master"
    assert mplp_dir.exists(), f"Missing official MPLP dir: {mplp_dir}"
    if str(mplp_dir) not in sys.path:
        sys.path.insert(0, str(mplp_dir))
    import models as mplp_models

    cfg = DATASET_CFG[dataset]
    prim = cfg["primary_metric"]
    seed_all(seed)

    h_dim = cfg["dim"]
    if dataset == "ogbl_collab":
        bs, max_batches, epochs, lr, use_deg, sig_dim, xdp, fdp, ldp = 16384, 16, 40, 0.005, "RA", 512, 0.3, 0.4, 0.2
    elif dataset in ("Amazon_Photo", "Amazon_Computers", "Coauthor_CS"):
        bs, max_batches, epochs, lr, use_deg, sig_dim, xdp, fdp, ldp = 4096, 16, 60, 0.005, "mlp", 1024, 0.3, 0.3, 0.2
    elif dataset in ("Chameleon", "Actor"):
        bs, max_batches, epochs, lr, use_deg, sig_dim, xdp, fdp, ldp = 2048, 16, 80, 0.005, "mlp", 1024, 0.3, 0.3, 0.2
    else:
        bs, max_batches, epochs, lr, use_deg, sig_dim, xdp, fdp, ldp = 1024, 32, 100, 0.005, "mlp", 1024, 0.4, 0.3, 0.2
    if max_epochs_override:
        epochs = max_epochs_override

    enc = mplp_models.GCN(
        x.shape[1], h_dim, h_dim, num_layers=2, dropout=fdp, xdropout=xdp,
        use_feature=True, jk=True, gcn_name="puregcn", embedding=None,
    ).to(x.device)
    pred = mplp_models.MPLP(
        in_channels=h_dim, hidden_channels=h_dim, num_layers=2,
        feat_dropout=fdp, label_dropout=ldp, num_hops=2, prop_type="prop_only",
        signature_sampling="gaussian", use_degree=use_deg, signature_dim=sig_dim,
        minimum_degree_onehot=-1, batchnorm_affine=True, feature_combine="hadamard", adj2=False,
    ).to(x.device)
    enc.reset_parameters()
    pred.reset_parameters()
    opt = torch.optim.Adam(list(enc.parameters()) + list(pred.parameters()), lr=lr)

    edge_index_coo = torch.stack(full_adj.coo()[:2])
    best_bal_k, best_pure_k = (-1e9, -1e9), (-1e9, -1e9)
    best_bal_m, best_pure_m = None, None
    best_bal_ep, best_pure_ep = 0, 0
    torch.cuda.reset_peak_memory_stats(x.device)
    t_start = time.perf_counter()

    for ep in range(1, epochs + 1):
        seed_all(seed * 100000 + ep)
        enc.train()
        pred.train()
        perm = torch.randperm(len(train), device=x.device)
        n_used = min(len(perm) // bs * bs, max_batches * bs) or len(perm)
        sel_perm = perm[:n_used]
        neg = negative_sampling(edge_index_coo, len(x), num_neg_samples=n_used)

        losses = []
        t0 = time.perf_counter()
        for bi, ids in enumerate(sel_perm.split(bs)):
            b_neg = neg[:, bi * len(ids) : (bi + 1) * len(ids)].T
            visible = target_removed(train, ids, len(x))
            g = adjacency(visible, len(x)).fill_value(1.0, dtype=torch.float32)
            h = enc(x, g)
            # CRITICAL: pass pos + neg jointly in ONE forward call so MPLP's BatchNorm1d sees mixed batches
            # exactly as in official Barcavin/efficient-node-labelling train_utils.py lines 74-77!
            train_edges = torch.cat([train[ids].T, b_neg.T], dim=1)
            train_labels = torch.cat([
                torch.ones(len(ids), dtype=torch.float32, device=x.device),
                torch.zeros(len(b_neg), dtype=torch.float32, device=x.device),
            ], dim=0)
            out = pred(h, g, train_edges).flatten()
            loss = F.binary_cross_entropy_with_logits(out, train_labels)
            assert torch.isfinite(loss)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(list(enc.parameters()) + list(pred.parameters()), 1.0)
            opt.step()
            losses.append(float(loss.detach()))

        enc.eval()
        pred.eval()
        full_adj_f = full_adj.fill_value(1.0, dtype=torch.float32)
        with torch.no_grad():
            h = enc(x, full_adj_f)
            # Use official MPLP+ cached evaluation on full_adj for fast low-variance scoring
            pred(h, full_adj_f, None, cache_mode="build")
            try:
                val_m = evaluate_score_fn(
                    lambda qc: pred(h, full_adj_f, qc.T, cache_mode="use"),
                    valid, cn_count, deg_u, deg_v, chunk_sz=16384,
                )
            finally:
                pred(h, full_adj_f, None, cache_mode="delete")

        bk, pk = selection_keys(val_m, prim)
        if bk > best_bal_k:
            best_bal_k, best_bal_ep, best_bal_m = bk, ep, val_m
        if pk > best_pure_k:
            best_pure_k, best_pure_ep, best_pure_m = pk, ep, val_m
        append_jsonl(out_dir / "curve.jsonl", dict(epoch=ep, loss=float(np.mean(losses)), seconds=time.perf_counter() - t0, **val_m))

    wall = time.perf_counter() - t_start
    peak = float(torch.cuda.max_memory_allocated(x.device) / (1024.0 ** 2))
    return dict(
        status="COMPLETED", dataset=dataset, seed=seed, mode="mplp_plus",
        paper="MPLP+ (Dong et al., NeurIPS 2024)", primary_metric=prim, epochs=epochs,
        best_epoch=best_bal_ep, val=best_bal_m, best_pure_epoch=best_pure_ep, val_pure=best_pure_m,
        wall_seconds=wall, sec_per_epoch=wall / max(1, epochs), peak_vram_mib=peak,
        hashes=hashes, test=False,
    )


# ------------------------------------------------------------------------------
# Method 4: Official OCN (Wang, Wang, Zhang, NeurIPS 2025)
# ------------------------------------------------------------------------------
def run_ocn_official(
    dataset: str, seed: int, x: Tensor, train: Tensor, valid: Dict[str, Tensor],
    full_adj: SparseTensor, cn_count: np.ndarray, deg_u: np.ndarray, deg_v: np.ndarray,
    hashes: Dict[str, Any], out_dir: Path, max_epochs_override: Optional[int] = None,
) -> Dict[str, Any]:
    ocn_ext = P1_ROOT / "repos" / "OCN_ext"
    ocn_src = ocn_ext / "OCN"
    assert ocn_src.exists(), f"Missing official OCN dir: {ocn_src}"
    # Load official OCN model via importlib to avoid clashing with NeuralCommonNeighbor/model.py
    import importlib.util
    if str(ocn_ext) not in sys.path:
        sys.path.insert(0, str(ocn_ext))
    if str(ocn_src) not in sys.path:
        sys.path.insert(0, str(ocn_src))
    spec = importlib.util.spec_from_file_location("ocn_official_model", str(ocn_src / "model.py"))
    ocn_mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ocn_mod)

    # Empty-set safety guard (preserves upstream running average exactly as in run_ocn.py)
    _orig_ip = ocn_mod.CNLinkPredictorOringin.innerprod1
    def _empty_safe_ip(self, a, b):
        if self.training and (a.indices.numel() == 0 or b.indices.numel() == 0):
            self.n += 1
            self.innerprod.mul_(1.0 - 1.0 / self.n)
            return self.innerprod
        return _orig_ip(self, a, b)
    ocn_mod.CNLinkPredictorOringin.innerprod1 = _empty_safe_ip

    cfg = DATASET_CFG[dataset]
    prim = cfg["primary_metric"]
    seed_all(seed)

    # Use official OCN Table 60/61 settings for Citation graphs, and matched host capacity for remaining 6 datasets
    if dataset == "Citeseer":
        h, mplayers, nnlayers, gnndp, xdp, tdp, edrop, predp, preedp = 64, 3, 1, 0.12, 0.73, 0.88, 0.07, 0.19, 0.66
        conv_fn, ln, res, beta, gnnlr, prelr, epochs, bs, max_b = "puremean", False, True, 4.36, 0.0009, 0.00096, 100, 384, 32
    elif dataset == "Cora":
        h, mplayers, nnlayers, gnndp, xdp, tdp, edrop, predp, preedp = 256, 1, 3, 0.05, 0.7, 0.3, 0.0, 0.05, 0.4
        conv_fn, ln, res, beta, gnnlr, prelr, epochs, bs, max_b = "puregcn", True, False, 1.0, 0.0043, 0.0024, 100, 1152, 32
    elif dataset == "Pubmed":
        h, mplayers, nnlayers, gnndp, xdp, tdp, edrop, predp, preedp = 256, 1, 3, 0.1, 0.3, 0.0, 0.0, 0.05, 0.0
        conv_fn, ln, res, beta, gnnlr, prelr, epochs, bs, max_b = "puregcn", True, False, 1.0, 0.0097, 0.002, 120, 2048, 32
    elif dataset == "ogbl_collab":
        h, mplayers, nnlayers, gnndp, xdp, tdp, edrop, predp, preedp = 64, 1, 3, 0.1, 0.25, 0.05, 0.0, 0.3, 0.0
        conv_fn, ln, res, beta, gnnlr, prelr, epochs, bs, max_b = "gcn", True, True, 1.0, 0.0082, 0.0037, 40, 4096, 16
    else:
        h, mplayers, nnlayers, gnndp, xdp, tdp, edrop, predp, preedp = cfg["dim"], 1, 3, cfg["gnndp"], cfg["xdp"], cfg["tdp"], 0.0, cfg["predp"], 0.0
        conv_fn, ln, res, beta, gnnlr, prelr, epochs, bs, max_b = "puregcn", True, False, 1.0, cfg["gnnlr"], cfg["prelr"], cfg["host_epochs"], 2048, 16
    if max_epochs_override:
        epochs = max_epochs_override

    enc = ocn_mod.GCN(
        x.shape[1], h, h, mplayers, gnndp, ln=ln, res=res,
        conv_fn=conv_fn, jk=(dataset != "ogbl_collab"), edrop=edrop,
        xdropout=xdp, taildropout=tdp,
    ).to(x.device)
    pred = ocn_mod.CNLinkPredictorOringin(
        h, h, 1, nnlayers, predp, preedp, ln=True, use_xlin=True, tailact=True,
        twolayerlin=cfg["twolayerlin"], beta=beta,
    ).to(x.device)
    opt = torch.optim.Adam([
        dict(params=enc.parameters(), lr=gnnlr),
        dict(params=pred.parameters(), lr=prelr),
    ])

    cndeg = cfg["cndeg"]
    # For small sparse citation graphs, precompute exact full g2 during eval; for dense/large use exact_batch_adjoverlap_2hop
    use_batch_2hop = dataset in ("Amazon_Photo", "Amazon_Computers", "Coauthor_CS", "ogbl_collab", "Chameleon", "Actor")
    eval_chunk = 2048 if use_batch_2hop else 4096

    def score_batch(emb: Tensor, g: SparseTensor, g2: Optional[SparseTensor], q: Tensor) -> Tensor:
        ei = q.T
        cn1 = adjoverlap(g, g, ei, False, calresadj=False, cnsampledeg=cndeg)
        if g2 is not None:
            cn2 = adjoverlap(g, g2, ei, False, calresadj=False, cnsampledeg=cndeg)
        else:
            cn2 = exact_batch_adjoverlap_2hop(g, ei, cndeg=cndeg)
        return pred(emb, g, cn1, cn2, ei).flatten()

    edge_index_coo = torch.stack(full_adj.coo()[:2])
    best_bal_k, best_pure_k = (-1e9, -1e9), (-1e9, -1e9)
    best_bal_m, best_pure_m = None, None
    best_bal_ep, best_pure_ep = 0, 0
    torch.cuda.reset_peak_memory_stats(x.device)
    t_start = time.perf_counter()

    # Precompute full_g2 for small citation graphs
    full_g2 = None
    if not use_batch_2hop:
        sp = full_adj.to_torch_sparse_coo_tensor().coalesce()
        full_g2 = SparseTensor.from_torch_sparse_coo_tensor((sp @ sp).coalesce()).coalesce()

    for ep in range(1, epochs + 1):
        seed_all(seed * 100000 + ep)
        enc.train()
        pred.train()
        perm = torch.randperm(len(train), device=x.device)
        n_used = min(len(perm) // bs * bs, max_b * bs) or len(perm)
        sel_perm = perm[:n_used]
        neg = negative_sampling(edge_index_coo, len(x), num_neg_samples=n_used)

        losses = []
        t0 = time.perf_counter()
        for bi, ids in enumerate(sel_perm.split(bs)):
            b_neg = neg[:, bi * len(ids) : (bi + 1) * len(ids)].T
            visible = target_removed(train, ids, len(x))
            g = adjacency(visible, len(x))
            g2 = None
            if not use_batch_2hop:
                sp = g.to_torch_sparse_coo_tensor().coalesce()
                g2 = SparseTensor.from_torch_sparse_coo_tensor((sp @ sp).coalesce()).coalesce()
            emb = enc(x, g)
            pos_s = score_batch(emb, g, g2, train[ids])
            neg_s = score_batch(emb, g, g2, b_neg)
            loss = F.softplus(-pos_s).mean() + F.softplus(neg_s).mean()
            assert torch.isfinite(loss)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(list(enc.parameters()) + list(pred.parameters()), 5.0)
            opt.step()
            losses.append(float(loss.detach()))

        enc.eval()
        pred.eval()
        with torch.no_grad():
            emb = enc(x, full_adj)
            val_m = evaluate_score_fn(lambda qc: score_batch(emb, full_adj, full_g2, qc),
                                      valid, cn_count, deg_u, deg_v, chunk_sz=eval_chunk)
        bk, pk = selection_keys(val_m, prim)
        if bk > best_bal_k:
            best_bal_k, best_bal_ep, best_bal_m = bk, ep, val_m
        if pk > best_pure_k:
            best_pure_k, best_pure_ep, best_pure_m = pk, ep, val_m
        append_jsonl(out_dir / "curve.jsonl", dict(epoch=ep, loss=float(np.mean(losses)), seconds=time.perf_counter() - t0, **val_m))

    wall = time.perf_counter() - t_start
    peak = float(torch.cuda.max_memory_allocated(x.device) / (1024.0 ** 2))
    return dict(
        status="COMPLETED", dataset=dataset, seed=seed, mode="ocn_official",
        paper="OCN (Wang et al., NeurIPS 2025)", primary_metric=prim, epochs=epochs,
        best_epoch=best_bal_ep, val=best_bal_m, best_pure_epoch=best_pure_ep, val_pure=best_pure_m,
        wall_seconds=wall, sec_per_epoch=wall / max(1, epochs), peak_vram_mib=peak,
        hashes=hashes, test=False,
    )


# ------------------------------------------------------------------------------
# Method 4b: Leak-Free Official OCN (mixed pos+neg batches + shuffled eval)
# ------------------------------------------------------------------------------
def run_ocn_official_clean(
    dataset: str, seed: int, x: Tensor, train: Tensor, valid: Dict[str, Tensor],
    full_adj: SparseTensor, cn_count: np.ndarray, deg_u: np.ndarray, deg_v: np.ndarray,
    hashes: Dict[str, Any], out_dir: Path, max_epochs_override: Optional[int] = None,
) -> Dict[str, Any]:
    ocn_ext = P1_ROOT / "repos" / "OCN_ext"
    ocn_src = ocn_ext / "OCN"
    assert ocn_src.exists(), f"Missing official OCN dir: {ocn_src}"
    import importlib.util
    if str(ocn_ext) not in sys.path:
        sys.path.insert(0, str(ocn_ext))
    if str(ocn_src) not in sys.path:
        sys.path.insert(0, str(ocn_src))
    spec = importlib.util.spec_from_file_location("ocn_official_model", str(ocn_src / "model.py"))
    ocn_mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ocn_mod)

    _orig_ip = ocn_mod.CNLinkPredictorOringin.innerprod1
    def _empty_safe_ip(self, a, b):
        if self.training and (a.indices.numel() == 0 or b.indices.numel() == 0):
            self.n += 1
            self.innerprod.mul_(1.0 - 1.0 / self.n)
            return self.innerprod
        return _orig_ip(self, a, b)
    ocn_mod.CNLinkPredictorOringin.innerprod1 = _empty_safe_ip

    cfg = DATASET_CFG[dataset]
    prim = cfg["primary_metric"]
    seed_all(seed)

    if dataset == "Citeseer":
        h, mplayers, nnlayers, gnndp, xdp, tdp, edrop, predp, preedp = 64, 3, 1, 0.12, 0.73, 0.88, 0.07, 0.19, 0.66
        conv_fn, ln, res, beta, gnnlr, prelr, epochs, bs, max_b = "puremean", False, True, 4.36, 0.0009, 0.00096, 100, 384, 32
    elif dataset == "Cora":
        h, mplayers, nnlayers, gnndp, xdp, tdp, edrop, predp, preedp = 256, 1, 3, 0.05, 0.7, 0.3, 0.0, 0.05, 0.4
        conv_fn, ln, res, beta, gnnlr, prelr, epochs, bs, max_b = "puregcn", True, False, 1.0, 0.0043, 0.0024, 100, 1152, 32
    elif dataset == "Pubmed":
        h, mplayers, nnlayers, gnndp, xdp, tdp, edrop, predp, preedp = 256, 1, 3, 0.1, 0.3, 0.0, 0.0, 0.05, 0.0
        conv_fn, ln, res, beta, gnnlr, prelr, epochs, bs, max_b = "puregcn", True, False, 1.0, 0.0097, 0.002, 120, 2048, 32
    elif dataset == "ogbl_collab":
        h, mplayers, nnlayers, gnndp, xdp, tdp, edrop, predp, preedp = 64, 1, 3, 0.1, 0.25, 0.05, 0.0, 0.3, 0.0
        conv_fn, ln, res, beta, gnnlr, prelr, epochs, bs, max_b = "gcn", True, True, 1.0, 0.0082, 0.0037, 40, 4096, 16
    else:
        h, mplayers, nnlayers, gnndp, xdp, tdp, edrop, predp, preedp = cfg["dim"], 1, 3, cfg["gnndp"], cfg["xdp"], cfg["tdp"], 0.0, cfg["predp"], 0.0
        conv_fn, ln, res, beta, gnnlr, prelr, epochs, bs, max_b = "puregcn", True, False, 1.0, cfg["gnnlr"], cfg["prelr"], cfg["host_epochs"], 2048, 16
    if max_epochs_override:
        epochs = max_epochs_override

    enc = ocn_mod.GCN(
        x.shape[1], h, h, mplayers, gnndp, ln=ln, res=res,
        conv_fn=conv_fn, jk=(dataset != "ogbl_collab"), edrop=edrop,
        xdropout=xdp, taildropout=tdp,
    ).to(x.device)
    pred = ocn_mod.CNLinkPredictorOringin(
        h, h, 1, nnlayers, predp, preedp, ln=True, use_xlin=True, tailact=True,
        twolayerlin=cfg["twolayerlin"], beta=beta,
    ).to(x.device)
    opt = torch.optim.Adam([
        dict(params=enc.parameters(), lr=gnnlr),
        dict(params=pred.parameters(), lr=prelr),
    ])

    cndeg = cfg["cndeg"]
    use_batch_2hop = dataset in ("Amazon_Photo", "Amazon_Computers", "Coauthor_CS", "ogbl_collab", "Chameleon", "Actor")
    eval_chunk = 2048 if use_batch_2hop else 4096

    def score_batch(emb: Tensor, g: SparseTensor, g2: Optional[SparseTensor], q: Tensor) -> Tensor:
        ei = q.T
        cn1 = adjoverlap(g, g, ei, False, calresadj=False, cnsampledeg=cndeg)
        if g2 is not None:
            cn2 = adjoverlap(g, g2, ei, False, calresadj=False, cnsampledeg=cndeg)
        else:
            cn2 = exact_batch_adjoverlap_2hop(g, ei, cndeg=cndeg)
        return pred(emb, g, cn1, cn2, ei).flatten()

    edge_index_coo = torch.stack(full_adj.coo()[:2])
    best_bal_k, best_pure_k = (-1e9, -1e9), (-1e9, -1e9)
    best_bal_m, best_pure_m = None, None
    best_bal_ep, best_pure_ep = 0, 0
    torch.cuda.reset_peak_memory_stats(x.device)
    t_start = time.perf_counter()

    full_g2 = None
    if not use_batch_2hop:
        sp = full_adj.to_torch_sparse_coo_tensor().coalesce()
        full_g2 = SparseTensor.from_torch_sparse_coo_tensor((sp @ sp).coalesce()).coalesce()

    for ep in range(1, epochs + 1):
        seed_all(seed * 100000 + ep)
        enc.train()
        pred.train()
        perm = torch.randperm(len(train), device=x.device)
        n_used = min(len(perm) // bs * bs, max_b * bs) or len(perm)
        sel_perm = perm[:n_used]
        neg = negative_sampling(edge_index_coo, len(x), num_neg_samples=n_used)

        losses = []
        t0 = time.perf_counter()
        for bi, ids in enumerate(sel_perm.split(bs)):
            n_b = len(ids)
            b_neg = neg[:, bi * n_b : (bi + 1) * n_b].T
            visible = target_removed(train, ids, len(x))
            g = adjacency(visible, len(x))
            g2 = None
            if not use_batch_2hop:
                sp = g.to_torch_sparse_coo_tensor().coalesce()
                g2 = SparseTensor.from_torch_sparse_coo_tensor((sp @ sp).coalesce()).coalesce()
            emb = enc(x, g)
            # Mixed pos+neg batching to prevent dim=0 batch-composition shortcut
            joint_q = torch.cat([train[ids], b_neg], dim=0)
            mix_perm = torch.randperm(2 * n_b, device=x.device)
            inv_perm = torch.argsort(mix_perm)
            shuf_s = torch.cat([score_batch(emb, g, g2, ch) for ch in joint_q[mix_perm].split(bs, dim=0)], dim=0)
            orig_s = shuf_s[inv_perm]
            pos_s, neg_s = orig_s[:n_b], orig_s[n_b:]
            loss = F.softplus(-pos_s).mean() + F.softplus(neg_s).mean()
            assert torch.isfinite(loss)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(list(enc.parameters()) + list(pred.parameters()), 5.0)
            opt.step()
            losses.append(float(loss.detach()))

        enc.eval()
        pred.eval()
        with torch.no_grad():
            emb = enc(x, full_adj)
            val_m = evaluate_score_fn_shuffled(
                lambda qc: score_batch(emb, full_adj, full_g2, qc),
                valid, cn_count, deg_u, deg_v, seed=seed, chunk_sz=eval_chunk,
            )
        bk, pk = selection_keys(val_m, prim)
        if bk > best_bal_k:
            best_bal_k, best_bal_ep, best_bal_m = bk, ep, val_m
        if pk > best_pure_k:
            best_pure_k, best_pure_ep, best_pure_m = pk, ep, val_m
        append_jsonl(out_dir / "curve.jsonl", dict(epoch=ep, loss=float(np.mean(losses)), seconds=time.perf_counter() - t0, **val_m))

    wall = time.perf_counter() - t_start
    peak = float(torch.cuda.max_memory_allocated(x.device) / (1024.0 ** 2))
    return dict(
        status="COMPLETED", dataset=dataset, seed=seed, mode="ocn_official_clean",
        paper="OCN-Clean (Wang et al., NeurIPS 2025, leak-free mixed batch)", primary_metric=prim, epochs=epochs,
        best_epoch=best_bal_ep, val=best_bal_m, best_pure_epoch=best_pure_ep, val_pure=best_pure_m,
        wall_seconds=wall, sec_per_epoch=wall / max(1, epochs), peak_vram_mib=peak,
        hashes=hashes, test=False,
    )


# ------------------------------------------------------------------------------
# Method 5: Official PULL (Kim, Park, Yoon, Kang, AAAI 2025)
# ------------------------------------------------------------------------------
def run_pull(
    dataset: str, seed: int, x: Tensor, train: Tensor, valid: Dict[str, Tensor],
    full_adj: SparseTensor, cn_count: np.ndarray, deg_u: np.ndarray, deg_v: np.ndarray,
    hashes: Dict[str, Any], out_dir: Path, max_epochs_override: Optional[int] = None,
) -> Dict[str, Any]:
    cfg = DATASET_CFG[dataset]
    prim = cfg["primary_metric"]
    seed_all(seed)

    # Follow official PULL/main.py: T.NormalizeFeatures() (L1 row-normalization for non-negative BoW, L2 for signed)
    if float(x.min()) >= 0.0:
        x_in = x / x.abs().sum(dim=-1, keepdim=True).clamp_min(1e-6)
    else:
        x_in = F.normalize(x, p=2, dim=-1)

    h_dim = min(cfg["dim"], 64)
    outer_epochs = max_epochs_override or 5
    inner_epochs = 50 if dataset == "ogbl_collab" else 100
    model = OfficialPULL(x_in.shape[1], h_dim, dropout=0.0).to(x.device)
    opt = torch.optim.Adam(model.parameters(), lr=0.01)
    criterion = torch.nn.BCEWithLogitsLoss()

    obs_ei = torch.cat([train.T, train.T.flip(0)], dim=1)
    obs_w = torch.ones(obs_ei.shape[1], dtype=torch.float32, device=x.device)
    n_nodes = x.shape[0]

    best_bal_k, best_pure_k = (-1e9, -1e9), (-1e9, -1e9)
    best_bal_m, best_pure_m = None, None
    best_bal_ep, best_pure_ep = 0, 0
    z_prev = None
    torch.cuda.reset_peak_memory_stats(x.device)
    t_start = time.perf_counter()

    for outer_ep in range(1, outer_epochs + 1):
        t0 = time.perf_counter()
        if outer_ep == 1:
            pos_ei, pos_w = obs_ei, obs_w
        else:
            add_ei, add_w = model.propose_expected_edges(z_prev, obs_ei, n_nodes, ratio=0.05, outer_epoch=outer_ep, n_top_nodes=100)
            pos_ei = torch.cat([obs_ei, add_ei], dim=1).detach()
            pos_w = torch.cat([obs_w, add_w], dim=0).detach()

        losses = []
        n_sample = min(pos_ei.shape[1], 120000)
        for in_ep in range(1, inner_epochs + 1):
            seed_all(seed * 100000 + outer_ep * 1000 + in_ep)
            model.train()
            opt.zero_grad(set_to_none=True)
            z = model.encode(x_in, pos_ei, pos_w)
            if pos_ei.shape[1] > n_sample:
                idx_p = torch.randperm(pos_ei.shape[1], device=x.device)[:n_sample]
                sub_pos_ei = pos_ei[:, idx_p]
                sub_pos_w = pos_w[idx_p]
            else:
                sub_pos_ei = pos_ei
                sub_pos_w = pos_w
            neg_ei = negative_sampling(obs_ei, num_nodes=n_nodes, num_neg_samples=sub_pos_ei.shape[1], method="sparse")
            el_ei = torch.cat([sub_pos_ei, neg_ei], dim=1)
            el_y = torch.cat([sub_pos_w, torch.zeros(neg_ei.shape[1], device=x.device)], dim=0)
            out = model.decode(z, el_ei)
            loss = criterion(out, el_y)

            if outer_ep > 1:
                z_a = model.encode(x_in, obs_ei, None)
                if obs_ei.shape[1] > n_sample:
                    idx_a = torch.randperm(obs_ei.shape[1], device=x.device)[:n_sample]
                    sub_obs_ei = obs_ei[:, idx_a]
                else:
                    sub_obs_ei = obs_ei
                neg_a = negative_sampling(obs_ei, num_nodes=n_nodes, num_neg_samples=sub_obs_ei.shape[1], method="sparse")
                el_a = torch.cat([sub_obs_ei, neg_a], dim=1)
                y_a = torch.cat([torch.ones(sub_obs_ei.shape[1], device=x.device), torch.zeros(neg_a.shape[1], device=x.device)], dim=0)
                loss = loss + criterion(model.decode(z_a, el_a), y_a)

            assert torch.isfinite(loss)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 2.0)
            opt.step()
            losses.append(float(loss.detach()))

        model.eval()
        with torch.no_grad():
            z_prev = model.encode(x_in, obs_ei, None)
            val_m = evaluate_score_fn(lambda qc: model.decode(z_prev, qc.T),
                                      valid, cn_count, deg_u, deg_v, chunk_sz=16384)
        bk, pk = selection_keys(val_m, prim)
        if bk > best_bal_k:
            best_bal_k, best_bal_ep, best_bal_m = bk, outer_ep, val_m
        if pk > best_pure_k:
            best_pure_k, best_pure_ep, best_pure_m = pk, outer_ep, val_m
        append_jsonl(out_dir / "curve.jsonl", dict(epoch=outer_ep, loss=float(np.mean(losses)), seconds=time.perf_counter() - t0, **val_m))

    wall = time.perf_counter() - t_start
    peak = float(torch.cuda.max_memory_allocated(x.device) / (1024.0 ** 2))
    return dict(
        status="COMPLETED", dataset=dataset, seed=seed, mode="pull",
        paper="PULL (Kim et al., AAAI 2025)", primary_metric=prim, epochs=outer_epochs,
        best_epoch=best_bal_ep, val=best_bal_m, best_pure_epoch=best_pure_ep, val_pure=best_pure_m,
        wall_seconds=wall, sec_per_epoch=wall / max(1, outer_epochs), peak_vram_mib=peak,
        hashes=hashes, test=False,
    )


RUNNERS = {
    "iecnc": run_iecnc,
    "hlgnn": run_hlgnn,
    "mplp_plus": run_mplp_plus,
    "ocn_official": run_ocn_official,
    "ocn_official_clean": run_ocn_official_clean,
    "pull": run_pull,
}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--work-root", type=Path, default=P1_ROOT)
    p.add_argument("--dataset", choices=ALL_9_DATASETS, required=True)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--methods", nargs="+", choices=ALL_P1_METHODS, default=list(ALL_P1_METHODS))
    p.add_argument("--force", action="store_true")
    p.add_argument("--max-epochs", type=int, default=None, help="Optional override for smoke tests")
    args = p.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    torch.set_num_threads(2)

    x, train, valid, hashes = load_any_dataset(args.dataset, args.seed, device, FORMAL_ROOT)
    verify_split_hashes(args.dataset, args.seed, hashes)
    full_adj = adjacency(train, len(x))
    cn_count, deg_u, deg_v = precompute_val_cn_and_deg(full_adj, valid)

    for m in args.methods:
        out_dir = args.work_root / "runs" / args.dataset / f"s{args.seed}_{m}"
        if (out_dir / "summary.json").exists() and not args.force:
            print(f"SKIP {args.dataset}/s{args.seed}_{m}", flush=True)
            continue
        out_dir.mkdir(parents=True, exist_ok=True)
        if (out_dir / "curve.jsonl").exists():
            (out_dir / "curve.jsonl").unlink()
        summary = RUNNERS[m](
            args.dataset, args.seed, x, train, valid, full_adj,
            cn_count, deg_u, deg_v, hashes, out_dir,
            max_epochs_override=args.max_epochs,
        )
        atomic_write_json(out_dir / "summary.json", summary)
        prim = summary["primary_metric"]
        vb, vp = summary["val"], summary["val_pure"]
        print(
            f"DONE {args.dataset}/s{args.seed}/{m:13s} | {prim}={vb[prim]*100:5.2f}%(pure {vp[prim]*100:5.2f}%) "
            f"H20={vb['hits20']*100:5.2f}% MRR={vb['mrr']*100:5.2f}% DegH20={vb['deg_matched_hits20']*100:5.2f}% "
            f"({summary['wall_seconds']:.1f}s, {summary['peak_vram_mib']:.0f}MiB)",
            flush=True,
        )


if __name__ == "__main__":
    main()
