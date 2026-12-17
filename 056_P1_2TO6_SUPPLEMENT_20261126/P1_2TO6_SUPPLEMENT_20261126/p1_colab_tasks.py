"""Full-power 12-worker Colab A100 experiment engine covering ALL 7 non-collab P1 stages (863 fits):
- p1_2_ladder (Amazon_Photo, Amazon_Computers, Coauthor_CS, Chameleon, Actor x 3 seeds x 5 modes = 75 fits)
- p1_5_tau (7 datasets x 3 seeds x 6 tau_anc values = 126 fits)
- p1_5_mu_dense (Amazon_Computers, Coauthor_CS x 3 seeds x 4 mu values = 24 fits)
- p1_2c_sub (6 datasets x 3 seeds x 7 SALC/TVD sub-item ablations = 126 fits)
- p1_3_backbone (7 datasets x GraphSAGE/GAT x 3 seeds x 4 modes = 168 fits)
- p1_4b_retention (Amazon_Computers, Coauthor_CS x 5 retention ratios x 3 seeds x 4 modes = 120 fits)
- p1_5c_seeds (8 datasets x seeds 3..9 x 4 modes = 224 fits)

Saturates A100 40GB VRAM & 12 vCPUs with 12 persistent CUDA workers + LPT scheduling + TF32.
Strictly train/validation only (test=False).
"""
import concurrent.futures
import json
import math
import multiprocessing as mp
import os
import subprocess
import sys
import time
import traceback
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import torch
from torch.nn import functional as F
from torch_geometric.utils import negative_sampling


_WORKER_DS_CACHE: Dict[Tuple[str, str], Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, Optional[np.ndarray], Dict[str, Any]]] = {}


def setup_paths(work_dir: Path):
    code_dir = work_dir / "bundle" / "code"
    for p in (str(work_dir), str(code_dir)):
        if p not in sys.path:
            sys.path.insert(0, p)
    cur_pp = os.environ.get("PYTHONPATH", "")
    needed = [str(work_dir), str(code_dir)]
    parts = [x for x in cur_pp.split(os.pathsep) if x]
    for p in reversed(needed):
        if p not in parts:
            parts.insert(0, p)
    os.environ["PYTHONPATH"] = os.pathsep.join(parts)


def atomic_write_json(path: Path, obj: Any):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n", encoding="utf8")
    os.replace(tmp, path)


def load_bundle_dataset(
    dataset: str,
    device: torch.device,
    work_dir: Path,
    edge_retention: float = 1.0,
    retention_seed: int = 0,
) -> Tuple[torch.Tensor, torch.Tensor, Dict[str, torch.Tensor], Dict[str, Any]]:
    from jsc_data import digest

    cache_key = (str(work_dir), dataset)
    if cache_key not in _WORKER_DS_CACHE:
        ds_npz = work_dir / "bundle" / "datasets" / f"{dataset}.npz"
        meta = json.loads((work_dir / "bundle" / "datasets" / "meta_hashes.json").read_text(encoding="utf8"))[dataset]
        with np.load(ds_npz) as z:
            x_np = z["x"].astype(np.float32)
            tr_np = z["train"].astype(np.int64)
            vp_np = z["valid_pos"].astype(np.int64)
            vn_np = z["valid_neg"].astype(np.int64)
            qn_np = z["query_neg_3d"].astype(np.int64) if "query_neg_3d" in z.files else None
        assert digest(torch.from_numpy(tr_np)) == meta["train_hash"], f"train hash mismatch on {dataset}"
        assert digest(torch.from_numpy(vp_np)) == meta["valid_pos_hash"], f"valid_pos hash mismatch on {dataset}"
        assert digest(torch.from_numpy(vn_np)) == meta["valid_neg_hash"], f"valid_neg hash mismatch on {dataset}"
        _WORKER_DS_CACHE[cache_key] = (x_np, tr_np, vp_np, vn_np, qn_np, meta)

    x_np, tr_np, vp_np, vn_np, qn_np, meta = _WORKER_DS_CACHE[cache_key]
    x = torch.from_numpy(x_np).to(device)
    valid = {
        "edge": torch.from_numpy(vp_np).to(device),
        "edge_neg": torch.from_numpy(vn_np).to(device),
    }
    if qn_np is not None:
        valid["query_neg_3d"] = torch.from_numpy(qn_np).to(device)

    if edge_retention < 0.9999:
        rng = np.random.RandomState(20261126 + int(round(edge_retention * 1000)) + retention_seed * 17)
        keep_n = max(16, int(round(len(tr_np) * edge_retention)))
        sel = np.sort(rng.choice(len(tr_np), size=keep_n, replace=False))
        train = torch.from_numpy(tr_np[sel]).to(device)
    else:
        train = torch.from_numpy(tr_np).to(device)

    hashes = dict(meta)
    hashes["edge_retention"] = float(edge_retention)
    hashes["effective_train_edges"] = int(len(train))
    return x, train, valid, hashes


@torch.no_grad()
def evaluate_validation(enc, pred, x, full_adj, deg_np, valid, init_scores=None, eval_query_1to20: bool = False):
    from metrics_v2 import evaluate_comprehensive_v2

    enc.eval()
    pred.eval()
    h = enc(x, full_adj)
    queries = torch.cat([valid["edge"], valid["edge_neg"]], dim=0)
    n_pos = len(valid["edge"])
    score_chunks = []
    diag_chunks: Dict[str, list] = {}
    chunk_sz = 16384 if len(queries) > 25000 else 8192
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

    q_neg_scores = None
    if eval_query_1to20 and "query_neg_3d" in valid:
        q3d = valid["query_neg_3d"]
        q_flat = q3d.reshape(-1, 2)
        qn_chunks = []
        for qc in q_flat.split(16384, dim=0):
            sc_q, _ = pred.forward_with_diagnostics(h, full_adj, qc.T)
            qn_chunks.append(sc_q.flatten().detach().cpu().numpy())
        q_neg_scores = np.concatenate(qn_chunks, axis=0).reshape(len(q3d), 20)

    metrics = evaluate_comprehensive_v2(
        scores=scores, n_pos=n_pos, cn_count=cn_count, deg_u=deg_u, deg_v=deg_v,
        diag=diag, init_scores=init_scores, query_neg_scores=q_neg_scores,
    )
    return metrics, scores, diag


def ensure_host(
    dataset: str,
    seed: int,
    backbone: str,
    edge_retention: float,
    x: torch.Tensor,
    train: torch.Tensor,
    valid: Dict[str, torch.Tensor],
    full_adj,
    deg_np: np.ndarray,
    work_dir: Path,
    epochs_override: Optional[int] = None,
) -> Path:
    from jsc_data import adjacency, target_removed
    from p1_models_and_ablations import DATASET_CFG, build_p1_model, seed_all

    cfg = DATASET_CFG[dataset]
    epochs = epochs_override if epochs_override is not None else cfg["host_epochs"]

    if epochs_override is None and backbone == "gcn" and edge_retention >= 0.9999 and seed in (0, 1, 2):
        bundled = work_dir / "bundle" / "hosts" / f"{dataset}_B0_e{epochs}_s{seed}" / "best.ckpt"
        if bundled.exists():
            return bundled

    r_tag = f"r{int(round(edge_retention * 100))}"
    host_dir = work_dir / "hosts" / f"{dataset}_{backbone}_{r_tag}_e{epochs}_s{seed}"
    host_dir.mkdir(parents=True, exist_ok=True)
    ck_path = host_dir / "best.ckpt"
    if ck_path.exists() and (host_dir / "summary.json").exists():
        return ck_path

    seed_all(seed)
    enc, pred = build_p1_model(dataset, x, mode="ncnc", backbone=backbone)
    lr_scale = 0.5 if backbone == "gat" else 1.0
    opt = torch.optim.Adam(
        [
            dict(params=enc.parameters(), lr=cfg["gnnlr"] * lr_scale),
            dict(params=pred.host_parameters(), lr=cfg["prelr"]),
        ]
    )
    prim = cfg["primary_metric"]
    best_score, best_ep = -1.0, 0
    began = time.perf_counter()
    batch_size, max_batches = cfg["batch"], cfg["max_batches"]
    row_c, col_c, _ = full_adj.coo()
    edge_index_coo = torch.stack([row_c, col_c])

    for ep in range(1, epochs + 1):
        seed_all(seed * 100000 + ep)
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
            loss = F.softplus(-pred(h, g, pos.T)).mean() + F.softplus(pred(h, g, b_neg.T)).mean()
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(list(enc.parameters()) + list(pred.parameters()), 5.0)
            opt.step()

        if ep == 1 or ep % 2 == 0 or ep == epochs:
            val_m, _, _ = evaluate_validation(enc, pred, x, full_adj, deg_np, valid, eval_query_1to20=False)
            cur = val_m[prim] + 0.10 * val_m["hits20"] + 0.05 * val_m["pauc1"]
            if cur > best_score:
                best_score, best_ep = cur, ep
                base_sd = {
                    k: v for k, v in pred.state_dict().items()
                    if k.split(".")[0] in {"xcnlin", "xijlin", "lin", "xlin", "ptlin", "lins", "alpha", "pt", "scale", "offset", "beta"}
                }
                tmp_ck = ck_path.with_suffix(f".{os.getpid()}.tmp")
                torch.save(dict(model=[enc.state_dict(), base_sd], best_epoch=best_ep, val=val_m), tmp_ck)
                os.replace(tmp_ck, ck_path)

    best_ck = torch.load(ck_path, map_location=x.device, weights_only=False)
    dt = round(time.perf_counter() - began, 1)
    atomic_write_json(
        host_dir / "summary.json",
        dict(status="COMPLETED", dataset=dataset, backbone=backbone, retention=edge_retention, seed=seed, best_epoch=best_ep, val=best_ck["val"], wall_seconds=dt, test=False),
    )
    print(f"  [HOST OK] {dataset}/{backbone}/{r_tag}/s{seed} {prim}={best_ck['val'][prim]*100:.2f}% ({dt}s)", flush=True)
    return ck_path


def run_single_fit(
    dataset: str,
    seed: int,
    backbone: str,
    edge_retention: float,
    mode: str,
    out_file: Path,
    x: torch.Tensor,
    train: torch.Tensor,
    valid: Dict[str, torch.Tensor],
    full_adj,
    deg_np: np.ndarray,
    host_ck: Dict[str, Any],
    anc_prior: float = 0.25,
    mu_override: Optional[float] = None,
    epochs_override: Optional[int] = None,
) -> Dict[str, Any]:
    if out_file.exists():
        return json.loads(out_file.read_text(encoding="utf8"))

    from jsc_data import adjacency, target_removed
    from p1_models_and_ablations import DATASET_CFG, build_p1_model, compute_loss_p1, seed_all

    cfg = DATASET_CFG[dataset]
    epochs = epochs_override if epochs_override is not None else cfg["finetune_epochs"]
    prim = cfg["primary_metric"]
    seed_all(880000 + seed * 1000)

    enc, pred = build_p1_model(dataset, x, mode=mode, backbone=backbone, anc_prior=anc_prior)
    enc.load_state_dict(host_ck["model"][0])
    pred.load_state_dict(host_ck["model"][1], strict=False)

    init_m, init_sc, _ = evaluate_validation(enc, pred, x, full_adj, deg_np, valid, eval_query_1to20=False)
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
        return (round(m[prim] + 0.15 * m["hits20"] + 0.10 * m["cn0_hits20"] + 0.10 * m["pauc1"] + 0.10 * m["query_mrr"], 6), round(m[prim], 6))

    def pure_key(m):
        return (round(m[prim], 6), round(m["hits20"] + m["pauc1"], 6))

    if mode in ("gcn_gae", "ncn", "ra_gnn", "buddy_elph"):
        best_bk, best_bm, best_bep = (-1e9, -1e9), init_m, 0
        best_pk, best_pm, best_pep = (-1e9, -1e9), init_m, 0
    else:
        best_bk, best_bm, best_bep = bal_key(init_m), init_m, 0
        best_pk, best_pm, best_pep = pure_key(init_m), init_m, 0

    best_enc_sd, best_pred_sd = None, None
    batch_size, max_batches = cfg["batch"], cfg["max_batches"]
    row_c, col_c, _ = full_adj.coo()
    edge_index_coo = torch.stack([row_c, col_c])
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
            assert torch.isfinite(loss), f"Non-finite loss on {dataset}/{backbone}/{mode}"
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(list(enc.parameters()) + list(pred.parameters()), 5.0)
            opt.step()

        vm, _, _ = evaluate_validation(enc, pred, x, full_adj, deg_np, valid, init_scores=init_sc, eval_query_1to20=False)
        if bal_key(vm) > best_bk:
            best_bk, best_bm, best_bep = bal_key(vm), vm, ep
            if "query_neg_3d" in valid:
                best_enc_sd = {k: v.detach().cpu() for k, v in enc.state_dict().items()}
                best_pred_sd = {k: v.detach().cpu() for k, v in pred.state_dict().items()}
        if pure_key(vm) > best_pk:
            best_pk, best_pm, best_pep = pure_key(vm), vm, ep

    if "query_neg_3d" in valid and best_enc_sd is not None:
        enc.load_state_dict({k: v.to(x.device) for k, v in best_enc_sd.items()})
        pred.load_state_dict({k: v.to(x.device) for k, v in best_pred_sd.items()})
        best_bm, _, _ = evaluate_validation(enc, pred, x, full_adj, deg_np, valid, init_scores=init_sc, eval_query_1to20=True)

    res = dict(
        status="COMPLETED",
        dataset=dataset,
        backbone=backbone,
        edge_retention=edge_retention,
        seed=seed,
        mode=mode,
        anc_prior=anc_prior,
        mu_override=mu_override,
        best_epoch=best_bep,
        best_pure_epoch=best_pep,
        val=best_bm,
        val_pure=best_pm,
        mean_deg=float(deg_np.mean()),
        wall_seconds=round(time.perf_counter() - began, 2),
        test=False,
    )
    atomic_write_json(out_file, res)
    return res


def _init_persistent_worker(work_dir_str: str):
    os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
    work_dir = Path(work_dir_str)
    setup_paths(work_dir)
    torch.set_num_threads(1)
    if torch.cuda.is_available():
        torch.backends.cuda.matmul.allow_tf32 = True
        torch.backends.cudnn.allow_tf32 = True
    import p1_models_and_ablations  # noqa: F401


def _run_job_in_worker(job: Tuple[str, str, str, int, str, float]) -> Tuple[Tuple[str, str, int, str, float], int, str, float]:
    work_dir_str, stage, dataset, seed, backbone, retention = job
    t0 = time.perf_counter()
    work_dir = Path(work_dir_str)
    setup_paths(work_dir)
    from jsc_data import adjacency

    for attempt in range(2):
        try:
            device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
            x, train, valid, _ = load_bundle_dataset(dataset, device, work_dir, edge_retention=retention, retention_seed=seed)
            full_adj = adjacency(train, len(x))
            deg_np = full_adj.storage.rowcount().detach().cpu().numpy()
            host_path = ensure_host(dataset, seed, backbone, retention, x, train, valid, full_adj, deg_np, work_dir)
            host_ck = torch.load(host_path, map_location=device, weights_only=False)

            out_root = work_dir / "results" / stage / dataset
            if stage == "p1_2_ladder":
                for m in ("pure_ctrl_mlp", "ladder_salc_tvd", "ladder_salc_tvd_vetu", "ladder_verincn_h_bce", "ladder_verincn_bce"):
                    run_single_fit(dataset, seed, "gcn", 1.0, m, out_root / f"s{seed}_{m}.json", x, train, valid, full_adj, deg_np, host_ck)
            elif stage == "p1_5_tau":
                for tau in (0.05, 0.15, 0.25, 0.50, 1.00, 5.00):
                    run_single_fit(dataset, seed, "gcn", 1.0, "savc_v2_full", out_root / f"s{seed}_tau_{tau}.json", x, train, valid, full_adj, deg_np, host_ck, anc_prior=tau, epochs_override=20)
            elif stage == "p1_5_mu_dense":
                for mu in (0.02, 0.05, 0.12, 0.20):
                    run_single_fit(dataset, seed, "gcn", 1.0, "savc_v2_full", out_root / f"s{seed}_mu_{mu}.json", x, train, valid, full_adj, deg_np, host_ck, mu_override=mu, epochs_override=20)
            elif stage == "p1_2c_sub":
                for m in ("sub_no_3hop_anc", "sub_no_loo_debias", "sub_no_hub_pen", "sub_no_soft_cap", "sub_no_tvd_cons", "sub_no_tvd_asym", "sub_no_tvd_ln"):
                    run_single_fit(dataset, seed, "gcn", 1.0, m, out_root / f"s{seed}_{m}.json", x, train, valid, full_adj, deg_np, host_ck)
            elif stage == "p1_3_backbone":
                for m in ("ncn", "ncnc", "savc_v2_no_anc_split", "savc_v2_full"):
                    run_single_fit(dataset, seed, backbone, 1.0, m, out_root / f"{backbone}_s{seed}_{m}.json", x, train, valid, full_adj, deg_np, host_ck)
            elif stage == "p1_4b_retention":
                r_tag = f"r{int(round(retention * 100))}"
                for m in ("ncn", "ncnc", "savc_v2_no_anc_split", "savc_v2_full"):
                    run_single_fit(dataset, seed, "gcn", retention, m, out_root / f"{r_tag}_s{seed}_{m}.json", x, train, valid, full_adj, deg_np, host_ck)
            elif stage == "p1_5c_seeds":
                for m in ("ncn", "ncnc", "savc_v2_no_anc_split", "savc_v2_full"):
                    run_single_fit(dataset, seed, "gcn", 1.0, m, out_root / f"s{seed}_{m}.json", x, train, valid, full_adj, deg_np, host_ck)
            else:
                raise ValueError(stage)

            torch.cuda.empty_cache()
            return (stage, dataset, seed, backbone, retention), 0, "OK", round(time.perf_counter() - t0, 1)
        except torch.cuda.OutOfMemoryError:
            torch.cuda.empty_cache()
            time.sleep(3.0)
            if attempt == 1:
                return (stage, dataset, seed, backbone, retention), 1, traceback.format_exc(), round(time.perf_counter() - t0, 1)
        except Exception:
            return (stage, dataset, seed, backbone, retention), 1, traceback.format_exc(), round(time.perf_counter() - t0, 1)
    return (stage, dataset, seed, backbone, retention), 1, "UNKNOWN", round(time.perf_counter() - t0, 1)


def _job_weight(stage: str, dataset: str, backbone: str, retention: float) -> float:
    ds_w = {
        "Amazon_Computers": 100.0,
        "Coauthor_CS": 75.0,
        "Pubmed": 65.0,
        "Amazon_Photo": 55.0,
        "Actor": 32.0,
        "Chameleon": 28.0,
        "Cora": 12.0,
        "Citeseer": 12.0,
    }[dataset]
    bb_mul = 1.4 if backbone == "gat" else (1.15 if backbone == "sage" else 1.0)
    st_mul = 0.5 if stage in ("p1_2c_sub", "p1_2_ladder", "p1_5_tau", "p1_5_mu_dense") else 1.0
    return ds_w * bb_mul * st_mul * (0.4 + 0.6 * retention)


ALL_7_STAGES = [
    "p1_2_ladder",
    "p1_5_tau",
    "p1_5_mu_dense",
    "p1_2c_sub",
    "p1_3_backbone",
    "p1_4b_retention",
    "p1_5c_seeds",
]


def build_jobs(work_dir: Path, stages: List[str], shard: Optional[str] = None) -> List[Tuple[str, str, str, int, str, float]]:
    raw: List[Tuple[str, str, int, str, float]] = []
    if shard == "a100":
        stages = ["p1_3_backbone", "p1_5c_seeds"]
    elif shard in ("a100_2gpu", "a100_3gpu"):
        stages = ["p1_3_backbone", "p1_4b_retention", "p1_5c_seeds"]
    elif shard == "l4_a":
        stages = ["p1_2_ladder", "p1_5_tau", "p1_5_mu_dense", "p1_2c_sub"]
    elif shard in ("l4_b", "v100_relief"):
        stages = ["p1_4b_retention", "p1_5c_seeds"]

    for stage in stages:
        if stage == "p1_2_ladder":
            for ds in ("Amazon_Photo", "Amazon_Computers", "Coauthor_CS", "Chameleon", "Actor"):
                for s in (0, 1, 2):
                    raw.append((stage, ds, s, "gcn", 1.0))
        elif stage == "p1_5_tau":
            for ds in ("Cora", "Citeseer", "Pubmed", "Amazon_Photo", "Amazon_Computers", "Chameleon", "Actor"):
                for s in (0, 1, 2):
                    raw.append((stage, ds, s, "gcn", 1.0))
        elif stage == "p1_5_mu_dense":
            for ds in ("Amazon_Computers", "Coauthor_CS"):
                for s in (0, 1, 2):
                    raw.append((stage, ds, s, "gcn", 1.0))
        elif stage == "p1_2c_sub":
            for ds in ("Cora", "Citeseer", "Pubmed", "Amazon_Photo", "Amazon_Computers", "Actor"):
                for s in (0, 1, 2):
                    raw.append((stage, ds, s, "gcn", 1.0))
        elif stage == "p1_3_backbone":
            for ds in ("Cora", "Citeseer", "Pubmed", "Amazon_Photo", "Amazon_Computers", "Coauthor_CS", "Actor"):
                for bb in ("sage", "gat"):
                    for s in (0, 1, 2):
                        raw.append((stage, ds, s, bb, 1.0))
        elif stage == "p1_4b_retention":
            if shard == "a100_3gpu":
                ret_ds = ("Amazon_Computers",)
            elif shard == "v100_relief":
                ret_ds = ("Coauthor_CS",)
            else:
                ret_ds = ("Amazon_Computers", "Coauthor_CS")
            for ds in ret_ds:
                for r in (0.20, 0.35, 0.50, 0.65, 0.80):
                    for s in (0, 1, 2):
                        raw.append((stage, ds, s, "gcn", r))
        elif stage == "p1_5c_seeds":
            if shard in ("a100", "a100_3gpu"):
                ds_list = ("Amazon_Computers", "Coauthor_CS")
            elif shard in ("l4_b", "v100_relief"):
                ds_list = ("Cora", "Citeseer", "Pubmed", "Amazon_Photo", "Chameleon", "Actor")
            else:
                ds_list = ("Cora", "Citeseer", "Pubmed", "Amazon_Photo", "Amazon_Computers", "Coauthor_CS", "Chameleon", "Actor")
            for ds in ds_list:
                for s in (3, 4, 5, 6, 7, 8, 9):
                    raw.append((stage, ds, s, "gcn", 1.0))
        else:
            raise ValueError(stage)
    raw.sort(key=lambda t: _job_weight(t[0], t[1], t[3], t[4]), reverse=True)
    return [(str(work_dir), st, ds, s, bb, r) for (st, ds, s, bb, r) in raw]


def write_stage_summaries(work_dir: Path, stages: List[str], stage_counts: Dict[str, Dict[str, int]], elapsed: float):
    for st in stages:
        stage_dir = work_dir / "results" / st
        agg = []
        if stage_dir.exists():
            for p in sorted(stage_dir.rglob("*.json")):
                agg.append(json.loads(p.read_text(encoding="utf8")))
        c = stage_counts[st]
        atomic_write_json(
            work_dir / f"{st}_summary.json",
            dict(
                stage=st,
                jobs_completed=c["completed"],
                jobs_failed=c["failed"],
                fits=len(agg),
                elapsed_seconds=round(elapsed, 1),
                records=agg,
            ),
        )


def run_all_lpt(
    work_dir: Path,
    stages: Optional[List[str]] = None,
    max_workers: int = 12,
    shard: Optional[str] = None,
) -> Dict[str, Any]:
    work_dir = Path(work_dir)
    if shard == "a100":
        stages = ["p1_3_backbone", "p1_5c_seeds"]
    elif shard in ("a100_2gpu", "a100_3gpu"):
        stages = ["p1_3_backbone", "p1_4b_retention", "p1_5c_seeds"]
    elif shard == "l4_a":
        stages = ["p1_2_ladder", "p1_5_tau", "p1_5_mu_dense", "p1_2c_sub"]
    elif shard in ("l4_b", "v100_relief"):
        stages = ["p1_4b_retention", "p1_5c_seeds"]
    elif stages is None:
        stages = list(ALL_7_STAGES)
    jobs = build_jobs(work_dir, stages, shard=shard)
    t0 = time.perf_counter()
    stage_counts = {st: {"completed": 0, "failed": 0} for st in stages}
    failures = []

    print(f"LAUNCH_LPT shard={shard} total_jobs={len(jobs)} max_workers={max_workers} stages={stages}", flush=True)
    ctx = mp.get_context("spawn")
    done = 0
    with concurrent.futures.ProcessPoolExecutor(
        max_workers=max_workers,
        mp_context=ctx,
        initializer=_init_persistent_worker,
        initargs=(str(work_dir),),
    ) as pool:
        futs = [pool.submit(_run_job_in_worker, j) for j in jobs]
        for fut in concurrent.futures.as_completed(futs):
            meta, rc, msg, sec = fut.result()
            st, ds, s, bb, r = meta
            done += 1
            if rc == 0:
                stage_counts[st]["completed"] += 1
            else:
                stage_counts[st]["failed"] += 1
                failures.append(dict(stage=st, dataset=ds, seed=s, backbone=bb, retention=r, error=msg[-1000:]))
                print(f"[FAIL {done}/{len(jobs)}] {st}/{ds}/{bb}/r{int(r*100)}/s{s}: {msg.splitlines()[-1]}", flush=True)
            elapsed = time.perf_counter() - t0
            rate = done / max(elapsed, 1e-3)
            eta = (len(jobs) - done) / max(rate, 1e-6)
            gpu_tag = ""
            if done % 10 == 0 or done == 1:
                try:
                    gpu_tag = " | GPU: " + subprocess.check_output(
                        ["nvidia-smi", "--query-gpu=utilization.gpu,memory.used", "--format=csv,noheader"]
                    ).decode().strip()
                except Exception:
                    pass
            print(
                f"[PROG {done:3d}/{len(jobs)}] {elapsed:6.1f}s (ETA {eta:5.0f}s) | {st}:{ds}:{bb}:r{int(r*100)}:s{s} ({sec}s) | fail={len(failures)}{gpu_tag}",
                flush=True,
            )

    elapsed = time.perf_counter() - t0
    write_stage_summaries(work_dir, stages, stage_counts, elapsed)
    overall = dict(
        total_jobs=len(jobs),
        completed=sum(v["completed"] for v in stage_counts.values()),
        failed=len(failures),
        elapsed_seconds=round(elapsed, 1),
        stage_counts=stage_counts,
        failures=failures,
    )
    atomic_write_json(work_dir / "colab_overall_status.json", overall)
    print(f"ALL_LPT_FINISHED completed={overall['completed']}/{len(jobs)} failed={len(failures)} elapsed={elapsed:.1f}s", flush=True)
    return overall
