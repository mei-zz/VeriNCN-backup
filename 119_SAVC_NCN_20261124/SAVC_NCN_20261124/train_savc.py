"""End-to-end and warm-start joint training & comprehensive evaluation for SAVC-NCN.

Strictly uses train/validation splits only (test=False). Saves full diversified metrics
and rich per-query intermediate tensors (.npz) for downstream analysis.
"""
import argparse
import hashlib
import json
import math
import os
import random
import sys
import time
from pathlib import Path
from typing import Dict, Any, Tuple

import numpy as np
import torch
from torch.nn import functional as F
from torch_geometric.data import Data
from torch_geometric.data.data import DataEdgeAttr, DataTensorAttr
from torch_geometric.data.storage import GlobalStorage
from torch_geometric.utils import negative_sampling

V2_ROOT = Path("/home/collaborator/jsc_ncn_v2")
sys.path.insert(0, str(V2_ROOT / "NeuralCommonNeighbor"))
sys.path.insert(0, str(V2_ROOT))

from model import GCN, IncompleteCN1Predictor
from ogbdataset import loaddataset
from jsc_data import adjacency, assert_absent, digest, target_removed

from savc_model import SAVCNCNPredictor, MODES
from metrics_and_diagnostics import evaluate_comprehensive


OFFICIAL_CFG = {
    "Cora": dict(
        xdp=0.7, tdp=0.3, gnndp=0.05, preedp=0.4, predp=0.05,
        pt=0.75, alpha=1.0, scale=4.3, offset=2.8,
        gnnlr=0.0043, prelr=0.0024, batch=1152, twolayerlin=False,
    ),
    "Citeseer": dict(
        xdp=0.4, tdp=0.0, gnndp=0.75, preedp=0.0, predp=0.55,
        pt=0.75, alpha=0.4, scale=6.5, offset=4.4,
        gnnlr=0.0085, prelr=0.0078, batch=384, twolayerlin=True,
    ),
    "Pubmed": dict(
        xdp=0.3, tdp=0.0, gnndp=0.1, preedp=0.0, predp=0.05,
        pt=0.5, alpha=0.3, scale=5.3, offset=0.5,
        gnnlr=0.0097, prelr=0.002, batch=2048, twolayerlin=False,
    ),
}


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


def seed_all(seed: int):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def ensure_dataset_symlinks(work_root: Path):
    ds_dir = work_root / "dataset"
    ds_dir.mkdir(parents=True, exist_ok=True)
    for name in ("Cora", "PubMed", "Pubmed"):
        dst = ds_dir / name
        src = V2_ROOT / "dataset" / name
        if not dst.exists() and src.exists():
            dst.symlink_to(src, target_is_directory=True)
    citeseer_dst = ds_dir / "Citeseer"
    if not citeseer_dst.exists():
        citeseer_raw_src = Path("/home/zhoulihui/lchr_v2/data/CiteSeer/raw")
        if citeseer_raw_src.exists():
            (citeseer_dst / "raw").mkdir(parents=True, exist_ok=True)
            for p in citeseer_raw_src.glob("ind.*"):
                target_p = citeseer_dst / "raw" / p.name
                if not target_p.exists():
                    target_p.symlink_to(p)


def load_split_data(dataset: str, seed: int, device: torch.device, work_root: Path):
    ensure_dataset_symlinks(work_root)
    old_cwd = os.getcwd()
    try:
        os.chdir(str(work_root))
        seed_all(seed)
        with torch.serialization.safe_globals([Data, DataEdgeAttr, DataTensorAttr, GlobalStorage]):
            data, split = loaddataset(dataset, False)
        raw_dir = work_root / "dataset" / ("PubMed" if dataset == "Pubmed" else dataset) / "raw"
        raw_hash = {p.name: sha256_file(p) for p in sorted(raw_dir.glob("ind.*"))}
    finally:
        os.chdir(old_cwd)

    x = data.x.to(device)
    train = split["train"]["edge"].to(device)
    valid = {k: v.to(device) for k, v in split["valid"].items()}
    assert_absent(train, valid["edge"], data.num_nodes)
    hashes = dict(
        train=digest(train),
        features=digest(x),
        validation={k: digest(v) for k, v in valid.items()},
        raw_planetoid=raw_hash,
    )
    return x, train, valid, hashes


def build_encoder_and_predictor(dataset: str, x: torch.Tensor, mode: str = "vanilla", dim: int = 256):
    h = OFFICIAL_CFG[dataset]
    enc = GCN(
        x.shape[1], dim, dim, 1, h["gnndp"], ln=True, conv_fn="puregcn",
        jk=True, xdropout=h["xdp"], taildropout=h["tdp"],
    ).to(x.device)
    pred = SAVCNCNPredictor(
        dim, dim, 1, 3, h["predp"], h["preedp"], ln=True, cndeg=-1,
        use_xlin=True, tailact=True, twolayerlin=h["twolayerlin"],
        pt=h["pt"], alpha=h["alpha"], scale=h["scale"], offset=h["offset"],
        trainresdeg=-1, testresdeg=-1, splitsize=8192, mode=mode, sub_hidden=64,
    ).to(x.device)
    return enc, pred


@torch.no_grad()
def evaluate_validation(
    enc: GCN,
    pred: SAVCNCNPredictor,
    x: torch.Tensor,
    train: torch.Tensor,
    valid: Dict[str, torch.Tensor],
    init_scores: np.ndarray = None,
) -> Tuple[Dict[str, float], np.ndarray, Dict[str, np.ndarray]]:
    enc.eval()
    pred.eval()
    n = len(x)
    g = adjacency(train, n)
    deg = g.storage.rowcount().detach().cpu().numpy()
    h = enc(x, g)

    queries = torch.cat([valid["edge"], valid["edge_neg"]], dim=0)
    n_pos = len(valid["edge"])
    score_chunks = []
    diag_chunks: Dict[str, list] = {}

    for q_chunk in queries.split(4096, dim=0):
        s_c, d_c = pred.forward_with_diagnostics(h, g, q_chunk.T)
        score_chunks.append(s_c.flatten().detach().cpu().numpy())
        for k, v in d_c.items():
            diag_chunks.setdefault(k, []).append(v.detach().cpu().numpy())

    scores = np.concatenate(score_chunks, axis=0)
    diag = {k: np.concatenate(v, axis=0) for k, v in diag_chunks.items()}
    q_np = queries.detach().cpu().numpy()
    deg_u = deg[q_np[:, 0]]
    deg_v = deg[q_np[:, 1]]
    cn_count = diag["cn_count"]

    metrics = evaluate_comprehensive(
        scores=scores,
        n_pos=n_pos,
        cn_count=cn_count,
        deg_u=deg_u,
        deg_v=deg_v,
        diag=diag,
        init_scores=init_scores,
    )
    diag["query"] = q_np
    diag["deg_u"] = deg_u
    diag["deg_v"] = deg_v
    diag["label"] = np.arange(len(scores)) < n_pos
    return metrics, scores, diag


def prepare_host_checkpoint(
    dataset: str,
    seed: int,
    epochs: int,
    work_root: Path,
    device: torch.device,
) -> Path:
    """Prepare or reuse canonical vanilla NCNC host checkpoint (e40 or e100)."""
    host_dir = work_root / "hosts" / f"{dataset}_B0_e{epochs}_s{seed}"
    host_dir.mkdir(parents=True, exist_ok=True)
    if (host_dir / "summary.json").exists() and (host_dir / "best.ckpt").exists():
        return host_dir / "best.ckpt"

    x, train, valid, hashes = load_split_data(dataset, seed, device, work_root)

    # Check if we can reuse existing verified 40-epoch B0 checkpoint for Cora/Pubmed
    if epochs == 40 and dataset in ("Cora", "Pubmed"):
        legacy_dir = V2_ROOT / "runs" / "formal_40_v1" / f"{dataset}_B0_s{seed}"
        if (legacy_dir / "summary.json").exists() and (legacy_dir / "data_split_hashes.json").exists():
            legacy_hashes = json.loads((legacy_dir / "data_split_hashes.json").read_text(encoding="utf8"))
            if legacy_hashes["train"] == hashes["train"] and legacy_hashes["validation"] == hashes["validation"]:
                legacy_sum = json.loads((legacy_dir / "summary.json").read_text(encoding="utf8"))
                legacy_ck = legacy_dir / legacy_sum["best_checkpoint"]
                if legacy_ck.exists():
                    enc, pred = build_encoder_and_predictor(dataset, x, mode="vanilla")
                    state = torch.load(legacy_ck, map_location=device, weights_only=False)
                    enc.load_state_dict(state["model"][0])
                    pred.load_state_dict(state["model"][1], strict=False)
                    val_metrics, val_scores, _ = evaluate_validation(enc, pred, x, train, valid)
                    ck_out = dict(
                        model=[enc.state_dict(), state["model"][1]],
                        epoch=legacy_sum["best_epoch"],
                        best_epoch=legacy_sum["best_epoch"],
                        best_hits100=val_metrics["hits100"],
                        val=val_metrics,
                        reused_from=str(legacy_ck),
                        reused_sha256=sha256_file(legacy_ck),
                    )
                    atomic_save_torch(host_dir / "best.ckpt", ck_out)
                    atomic_write_json(host_dir / "data_split_hashes.json", hashes)
                    atomic_write_json(
                        host_dir / "summary.json",
                        dict(
                            status="COMPLETED",
                            dataset=dataset,
                            seed=seed,
                            epochs=epochs,
                            best_epoch=legacy_sum["best_epoch"],
                            val=val_metrics,
                            reused_from=str(legacy_ck),
                            test=False,
                        ),
                    )
                    print(f"REUSED_HOST {dataset} s{seed} e{epochs} H100={val_metrics['hits100']:.4f}", flush=True)
                    return host_dir / "best.ckpt"

    h_cfg = OFFICIAL_CFG[dataset]
    seed_all(seed)
    enc, pred = build_encoder_and_predictor(dataset, x, mode="vanilla")
    opt = torch.optim.Adam(
        [
            dict(params=enc.parameters(), lr=h_cfg["gnnlr"]),
            dict(params=pred.host_parameters(), lr=h_cfg["prelr"]),
        ]
    )
    full_adj = adjacency(train, len(x))
    best_h100 = -1.0
    best_ep = 0
    began = time.perf_counter()

    atomic_write_json(host_dir / "data_split_hashes.json", hashes)
    for ep in range(1, epochs + 1):
        seed_all(seed * 100000 + ep)
        enc.train()
        pred.train()
        neg = negative_sampling(torch.stack(full_adj.coo()[:2]), len(x))
        perm = torch.randperm(len(train), device=device)
        batch_size = h_cfg["batch"]
        losses = []
        t0 = time.perf_counter()

        for ids in perm[: len(perm) // batch_size * batch_size].split(batch_size):
            visible = target_removed(train, ids, len(x))
            g = adjacency(visible, len(x))
            h = enc(x, g)
            pos, negative = train[ids], neg[:, ids].T
            pos_out = pred(h, g, pos.T)
            neg_out = pred(h, g, negative.T)
            loss = F.softplus(-pos_out).mean() + F.softplus(neg_out).mean()
            assert torch.isfinite(loss)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            losses.append(float(loss.detach()))

        val_m, _, _ = evaluate_validation(enc, pred, x, train, valid)
        row = dict(epoch=ep, loss=float(np.mean(losses)), seconds=time.perf_counter() - t0, **val_m)
        append_jsonl(host_dir / "curve.jsonl", row)

        if val_m["hits100"] > best_h100:
            best_h100 = val_m["hits100"]
            best_ep = ep
            base_sd = {k: v for k, v in pred.state_dict().items() if k.split(".")[0] in {"xcnlin", "xijlin", "lin", "xlin", "ptlin", "lins", "alpha", "pt", "scale", "offset", "beta"}}
            atomic_save_torch(
                host_dir / "best.ckpt",
                dict(model=[enc.state_dict(), base_sd], epoch=ep, best_epoch=best_ep, best_hits100=best_h100, val=val_m),
            )

    best_ck = torch.load(host_dir / "best.ckpt", map_location=device, weights_only=False)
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
            test=False,
        ),
    )
    print(f"TRAINED_HOST {dataset} s{seed} e{epochs} best_ep={best_ep} H100={best_h100:.4f}", flush=True)
    return host_dir / "best.ckpt"


def compute_savc_loss(
    pos_scores: torch.Tensor,
    neg_scores: torch.Tensor,
    neg_cn: torch.Tensor,
    mode: str,
    margin_weight: float = 0.15,
    margin_delta: float = 0.5,
) -> Tuple[torch.Tensor, float, float]:
    pos_s = pos_scores.flatten()
    neg_s = neg_scores.flatten()
    bce = F.softplus(-pos_s).mean() + F.softplus(neg_s).mean()

    if mode == "savc_margin" and margin_weight > 0.0:
        cn0_mask = neg_cn.flatten() == 0
        cand_neg = neg_s[cn0_mask] if cn0_mask.sum() >= 8 else neg_s
        k_hard = max(8, min(32, cand_neg.numel() // 20))
        hard_neg = torch.topk(cand_neg, k=min(k_hard, cand_neg.numel())).values
        # Pairwise soft-margin against batch top-K CN=0 hard negatives
        diff = hard_neg.unsqueeze(0) - pos_s.unsqueeze(1) + margin_delta
        front_loss = F.softplus(diff).mean()
        total = bce + margin_weight * front_loss
        return total, float(bce.detach()), float(front_loss.detach())
    return bce, float(bce.detach()), 0.0


def run_experiment(args):
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    torch.set_num_threads(2)
    work_root = args.work_root.resolve()
    x, train, valid, hashes = load_split_data(args.dataset, args.seed, device, work_root)
    h_cfg = OFFICIAL_CFG[args.dataset]

    run_dir = args.run_dir.resolve()
    if (run_dir / "summary.json").exists() and not args.force:
        print(f"SKIP_COMPLETED {run_dir}", flush=True)
        return
    run_dir.mkdir(parents=True, exist_ok=True)

    # Determine regime
    if args.regime in ("e40_warm", "e100_warm"):
        host_epochs = 40 if args.regime == "e40_warm" else 100
        host_ck_path = prepare_host_checkpoint(args.dataset, args.seed, host_epochs, work_root, device)
        host_ck = torch.load(host_ck_path, map_location=device, weights_only=False)
        warm_start = True
    elif args.regime == "scratch_e60":
        host_ck_path = None
        host_ck = None
        warm_start = False
    else:
        raise ValueError(f"Unknown regime: {args.regime}")

    seed_all(770000 + args.seed * 1000)
    enc, pred = build_encoder_and_predictor(args.dataset, x, mode=args.mode)

    if warm_start:
        enc.load_state_dict(host_ck["model"][0])
        pred.load_state_dict(host_ck["model"][1], strict=False)

    # Step-0 initial evaluation & zero-init replay verification
    init_metrics, init_scores, init_diag = evaluate_validation(enc, pred, x, train, valid)
    if warm_start:
        # Verify exact replay against vanilla predictor loaded with the same host checkpoint
        _, vanilla_pred = build_encoder_and_predictor(args.dataset, x, mode="vanilla")
        vanilla_pred.load_state_dict(host_ck["model"][1], strict=False)
        _, ref_scores, _ = evaluate_validation(enc, vanilla_pred, x, train, valid)
        replay_max_err = float(np.max(np.abs(init_scores - ref_scores)))
        assert replay_max_err < 1e-5, f"Step-0 host replay mismatch: {replay_max_err}"
    else:
        replay_max_err = 0.0

    # Optimizer setup
    savc_params = pred.savc_parameters()
    host_pred_params = pred.host_parameters()
    enc_params = list(enc.parameters())

    if warm_start:
        base_gnn_lr = h_cfg["gnnlr"] * 0.05
        base_pre_lr = h_cfg["prelr"] * 0.05
        head_lr = 0.002
    else:
        base_gnn_lr = h_cfg["gnnlr"]
        base_pre_lr = h_cfg["prelr"]
        head_lr = 0.0025

    opt = torch.optim.Adam(
        [
            dict(name="enc", params=enc_params, lr=0.0 if warm_start else base_gnn_lr),
            dict(name="host_pred", params=host_pred_params, lr=0.0 if warm_start else base_pre_lr),
            dict(name="savc", params=savc_params, lr=head_lr),
        ]
    )

    config = dict(
        dataset=args.dataset,
        seed=args.seed,
        mode=args.mode,
        regime=args.regime,
        epochs=args.epochs,
        warm_start=warm_start,
        host_checkpoint=str(host_ck_path) if host_ck_path else None,
        host_checkpoint_sha256=sha256_file(host_ck_path) if host_ck_path else None,
        step0_replay_max_error=replay_max_err,
        total_parameters=sum(p.numel() for p in enc.parameters()) + sum(p.numel() for p in pred.parameters()),
        savc_added_parameters=sum(p.numel() for p in savc_params),
        split_hashes=hashes,
        test=False,
    )
    atomic_write_json(run_dir / "config.json", config)
    atomic_write_json(run_dir / "initial.json", init_metrics)

    # Track two selection criteria on validation:
    # 1) best_h100: standard earliest max Hits@100 (tie-break by hits20 + pauc1)
    # 2) best_front: composite front-ranking & cold-start score = 0.35*hits100 + 0.35*hits20 + 0.15*cn0_hits20 + 0.15*pauc1
    def front_composite(m: Dict[str, float]) -> float:
        return 0.35 * m["hits100"] + 0.35 * m["hits20"] + 0.15 * m["cn0_hits20"] + 0.15 * m["pauc1"]

    best_h100_key = (round(init_metrics["hits100"], 6), round(init_metrics["hits20"] + init_metrics["pauc1"], 6))
    best_h100_ep = 0
    best_h100_metrics = init_metrics

    best_front_val = round(front_composite(init_metrics), 6)
    best_front_ep = 0
    best_front_metrics = init_metrics

    def save_intermediates(tag: str, sc: np.ndarray, dg: Dict[str, np.ndarray]):
        np.savez_compressed(
            run_dir / f"{tag}_intermediates.npz",
            score=sc.astype(np.float32),
            init_score=init_scores.astype(np.float32),
            query=dg["query"].astype(np.int32),
            label=dg["label"],
            cn_count=dg["cn_count"].astype(np.float32),
            deg_u=dg["deg_u"].astype(np.float32),
            deg_v=dg["deg_v"].astype(np.float32),
            mass_L=dg["mass_L"].astype(np.float32),
            mass_R=dg["mass_R"].astype(np.float32),
            cnt_L=dg["cnt_L"].astype(np.float32),
            cnt_R=dg["cnt_R"].astype(np.float32),
            anc_L=dg["anc_L"].astype(np.float32),
            anc_R=dg["anc_R"].astype(np.float32),
            norm_Z0=dg["norm_Z0"].astype(np.float32),
            norm_Zadd=dg["norm_Zadd"].astype(np.float32),
            norm_Zcons=dg["norm_Zcons"].astype(np.float32),
            norm_Zasym=dg["norm_Zasym"].astype(np.float32),
            cos_LR=dg["cos_LR"].astype(np.float32),
            wb_norm=dg["wb_norm"].astype(np.float32),
            gate_add=dg["gate_add"].astype(np.float32),
            gate_cons=dg["gate_cons"].astype(np.float32),
            gate_asym=dg["gate_asym"].astype(np.float32),
            s_regime=dg["s_regime"].astype(np.float32),
        )

    save_intermediates("best_h100", init_scores, init_diag)
    save_intermediates("best_front", init_scores, init_diag)
    atomic_save_torch(
        run_dir / "best_h100.ckpt",
        dict(encoder=enc.state_dict(), predictor=pred.state_dict(), epoch=0, val=init_metrics),
    )
    atomic_save_torch(
        run_dir / "best_front.ckpt",
        dict(encoder=enc.state_dict(), predictor=pred.state_dict(), epoch=0, val=init_metrics),
    )

    full_adj = adjacency(train, len(x))
    batch_size = h_cfg["batch"]
    began = time.perf_counter()
    torch.cuda.reset_peak_memory_stats(device)

    for ep in range(1, args.epochs + 1):
        # Schedule learning rates:
        # In warm_start mode, epochs 1..3 warm up host LRs linearly from 0 -> base_lr while training SAVC modules,
        # then cosine decay from epoch 3..epochs.
        if warm_start:
            warmup_ep = 3
            if ep <= warmup_ep:
                host_factor = (ep - 1) / float(warmup_ep)
                head_factor = 1.0
            else:
                progress = (ep - warmup_ep) / float(max(1, args.epochs - warmup_ep))
                host_factor = 0.1 + 0.9 * 0.5 * (1.0 + math.cos(math.pi * progress))
                head_factor = 0.1 + 0.9 * 0.5 * (1.0 + math.cos(math.pi * progress))
            # If vanilla mode, host must train from ep 1 with smooth cosine so it is not frozen during ep 1
            if args.mode == "vanilla":
                progress = (ep - 1) / float(max(1, args.epochs))
                host_factor = 0.1 + 0.9 * 0.5 * (1.0 + math.cos(math.pi * progress))
            for pg in opt.param_groups:
                if pg["name"] == "enc":
                    pg["lr"] = base_gnn_lr * host_factor
                elif pg["name"] == "host_pred":
                    pg["lr"] = base_pre_lr * host_factor
                elif pg["name"] == "savc":
                    pg["lr"] = head_lr * head_factor

        # Paired seed per epoch so all 8 modes see the exact same negative samples & batch order
        seed_all(args.seed * 100000 + 500 + ep)
        enc.train()
        pred.train()
        neg = negative_sampling(torch.stack(full_adj.coo()[:2]), len(x))
        perm = torch.randperm(len(train), device=device)

        bce_losses, front_losses, grad_norms = [], [], []
        active_savc_params = 0
        t_ep = time.perf_counter()

        for ids in perm[: len(perm) // batch_size * batch_size].split(batch_size):
            visible = target_removed(train, ids, len(x))
            g = adjacency(visible, len(x))
            h = enc(x, g)
            pos, negative = train[ids], neg[:, ids].T

            pos_out, _ = pred.forward_with_diagnostics(h, g, pos.T)
            neg_out, neg_diag = pred.forward_with_diagnostics(h, g, negative.T)
            loss, bce_val, front_val = compute_savc_loss(
                pos_out, neg_out, neg_diag["cn_count"], args.mode
            )
            assert torch.isfinite(loss), f"Non-finite loss at ep={ep}"

            opt.zero_grad(set_to_none=True)
            loss.backward()
            active_savc_params = sum(
                p.numel() for p in savc_params if p.grad is not None and p.grad.abs().sum() > 0
            )
            gn = torch.nn.utils.clip_grad_norm_(
                list(enc.parameters()) + list(pred.parameters()), max_norm=5.0
            )
            opt.step()

            bce_losses.append(bce_val)
            front_losses.append(front_val)
            grad_norms.append(float(gn.detach().cpu()))

        val_m, val_sc, val_dg = evaluate_validation(enc, pred, x, train, valid, init_scores=init_scores)
        ep_sec = time.perf_counter() - t_ep
        mod_scalars = pred.get_module_scalars()

        cur_h100_key = (round(val_m["hits100"], 6), round(val_m["hits20"] + val_m["pauc1"], 6))
        if cur_h100_key > best_h100_key:
            best_h100_key = cur_h100_key
            best_h100_ep = ep
            best_h100_metrics = val_m
            save_intermediates("best_h100", val_sc, val_dg)
            atomic_save_torch(
                run_dir / "best_h100.ckpt",
                dict(encoder=enc.state_dict(), predictor=pred.state_dict(), epoch=ep, val=val_m, module_scalars=mod_scalars),
            )

        cur_front_val = round(front_composite(val_m), 6)
        if cur_front_val > best_front_val:
            best_front_val = cur_front_val
            best_front_ep = ep
            best_front_metrics = val_m
            save_intermediates("best_front", val_sc, val_dg)
            atomic_save_torch(
                run_dir / "best_front.ckpt",
                dict(encoder=enc.state_dict(), predictor=pred.state_dict(), epoch=ep, val=val_m, module_scalars=mod_scalars),
            )

        row = dict(
            epoch=ep,
            bce_loss=float(np.mean(bce_losses)),
            front_loss=float(np.mean(front_losses)),
            grad_norm=float(np.mean(grad_norms)),
            active_savc_params=active_savc_params,
            seconds=ep_sec,
            front_composite=cur_front_val,
            module_scalars=mod_scalars,
            **val_m,
        )
        append_jsonl(run_dir / "curve.jsonl", row)

    # Save last epoch artifacts
    save_intermediates("last", val_sc, val_dg)
    atomic_save_torch(
        run_dir / "last.ckpt",
        dict(encoder=enc.state_dict(), predictor=pred.state_dict(), epoch=args.epochs, val=val_m, module_scalars=mod_scalars),
    )

    total_sec = time.perf_counter() - began
    peak_mib = float(torch.cuda.max_memory_allocated(device) / (1024.0 ** 2))
    summary = dict(
        status="COMPLETED",
        config=config,
        initial=init_metrics,
        best_h100_epoch=best_h100_ep,
        val=best_h100_metrics,
        best_front_epoch=best_front_ep,
        val_front=best_front_metrics,
        last=val_m,
        final_module_scalars=mod_scalars,
        wall_seconds=total_sec,
        sec_per_epoch=total_sec / max(1, args.epochs),
        peak_vram_mib=peak_mib,
        test=False,
    )
    atomic_write_json(run_dir / "summary.json", summary)
    print(
        f"DONE {args.regime}/{args.dataset}_s{args.seed}/{args.mode} "
        f"init_H100={init_metrics['hits100']:.4f} best_H100={best_h100_metrics['hits100']:.4f}(ep{best_h100_ep}) "
        f"H20={best_h100_metrics['hits20']:.4f} front_H20={best_front_metrics['hits20']:.4f}(ep{best_front_ep}) "
        f"CN0_H20={best_front_metrics['cn0_hits20']:.4f} pAUC1={best_front_metrics['pauc1']:.4f} ({total_sec:.1f}s)",
        flush=True,
    )


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--work-root", type=Path, default=Path("/home/zhoulihui/savc_ncn_20261124"))
    p.add_argument("--dataset", choices=("Cora", "Citeseer", "Pubmed"), required=True)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--prepare-host", type=int, default=0, help="If >0, prepare B0 host with given epochs and exit")
    p.add_argument("--mode", choices=MODES, default="savc_full")
    p.add_argument("--regime", choices=("e100_warm", "e40_warm", "scratch_e60"), default="e100_warm")
    p.add_argument("--epochs", type=int, default=25)
    p.add_argument("--run-dir", type=Path, default=None)
    p.add_argument("--force", action="store_true")
    args = p.parse_args()

    if args.prepare_host > 0:
        dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        prepare_host_checkpoint(args.dataset, args.seed, args.prepare_host, args.work_root.resolve(), dev)
        return

    if args.run_dir is None:
        args.run_dir = args.work_root / "runs" / args.regime / f"{args.dataset}_s{args.seed}_{args.mode}"
    run_experiment(args)


if __name__ == "__main__":
    main()
