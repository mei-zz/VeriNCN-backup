"""V100 Diagnostics & Case Study Extractor for P1-4a and P1-6.

- P1-4a: Extracts 4-stratum intermediate tensor diagnostics (Pos CN=0, Pos CN>0, Top-100 FP, Rest Neg)
  across ALL 9 datasets x 3 seeds (`savc_v2_no_anc_split` & `savc_v2_full`), automatically running a
  fast uncapped host-reusing pass ONLY when formal `best_intermediates.npz` was capped before negatives.
- P1-6a: Extracts 9-dataset x 3-seed learned scalar & gate/debiasing distribution quantiles.
- P1-6b: Extracts real node-pair & per-leg subgraph case studies on `Amazon_Computers` & `Actor` (s0).

Strictly train/validation only (test=False). Read-only against formal runs.
"""
import json
import math
import sys
from pathlib import Path
from typing import Dict, Any, List, Tuple

import numpy as np
import torch
from torch.nn import functional as F
from torch_geometric.utils import negative_sampling

V2_ROOT = Path("/home/collaborator/jsc_ncn_v2")
FORMAL_ROOT = Path("/home/zhoulihui/savc_v2_formal_20261124")
SUPP_ROOT = Path("/home/zhoulihui/p1_2to6_supplement_20261126")

sys.path.insert(0, str(V2_ROOT / "NeuralCommonNeighbor"))
sys.path.insert(0, str(V2_ROOT))
sys.path.insert(0, str(FORMAL_ROOT))
sys.path.insert(0, str(SUPP_ROOT))

from jsc_data import adjacency, target_removed
from utils import adjoverlap
from data_loader_9ds import ALL_9_DATASETS, DATASET_CFG, load_any_dataset, seed_all
from metrics_v2 import compute_ranks_against_negatives
from run_case_v2 import build_model_v2, ensure_host_checkpoint, evaluate_validation_v2


def _stratify_stats(
    score: np.ndarray,
    ncnc_score: np.ndarray,
    label: np.ndarray,
    cn_count: np.ndarray,
    deg_u: np.ndarray,
    deg_v: np.ndarray,
    anc_sum: np.ndarray,
    cnt_sum: np.ndarray,
    mass_sum: np.ndarray,
    mass_anc_sum: np.ndarray,
    cos_LR: np.ndarray,
    norm_Zcons: np.ndarray,
    norm_Zasym: np.ndarray,
    w_bridge: np.ndarray,
    s_regime: np.ndarray,
) -> Dict[str, Any]:
    pos_mask = label.astype(bool)
    neg_mask = ~pos_mask
    pos_cn0 = pos_mask & (cn_count == 0)
    pos_cngt0 = pos_mask & (cn_count > 0)

    neg_idx = np.where(neg_mask)[0]
    if len(neg_idx) > 0:
        neg_order = neg_idx[np.argsort(-ncnc_score[neg_idx])]
        top100_fp = np.zeros_like(label, dtype=bool)
        top100_fp[neg_order[: min(100, len(neg_order))]] = True
        rest_neg = neg_mask & (~top100_fp)
    else:
        top100_fp = np.zeros_like(label, dtype=bool)
        rest_neg = np.zeros_like(label, dtype=bool)

    anc_ratio = anc_sum / np.maximum(cnt_sum, 1e-6)
    deg_max = np.maximum(deg_u, deg_v)

    groups = {
        "pos_cn0": pos_cn0,
        "pos_cngt0": pos_cngt0,
        "top100_fp": top100_fp,
        "rest_neg": rest_neg,
    }
    res = {}
    for gname, mask in groups.items():
        n = int(mask.sum())
        if n == 0:
            res[gname] = dict(count=0)
            continue
        res[gname] = dict(
            count=n,
            deg_max_mean=float(np.mean(deg_max[mask])),
            anc_count_mean=float(np.mean(anc_sum[mask])),
            anc_ratio_mean=float(np.mean(anc_ratio[mask])),
            cos_LR_mean=float(np.mean(cos_LR[mask])),
            mass_sum_mean=float(np.mean(mass_sum[mask])),
            mass_anc_sum_mean=float(np.mean(mass_anc_sum[mask])),
            norm_Zcons_mean=float(np.mean(norm_Zcons[mask])),
            norm_Zasym_mean=float(np.mean(norm_Zasym[mask])),
            w_bridge_mean=float(np.mean(w_bridge[mask])),
            s_regime_mean=float(np.mean(s_regime[mask])),
        )
    return res


def _quick_train_eval_uncapped(
    dataset: str,
    seed: int,
    mode: str,
    device: torch.device,
) -> Tuple[np.ndarray, Dict[str, np.ndarray]]:
    """Re-trains only the lightweight 20-epoch SAVC head from cached B0 host to capture uncapped neg tensors."""
    from p1_models_and_ablations import compute_loss_p1

    x, train, valid, hashes = load_any_dataset(dataset, seed, device, FORMAL_ROOT)
    full_adj = adjacency(train, len(x))
    deg_np = full_adj.storage.rowcount().detach().cpu().numpy()
    host_ck_path = ensure_host_checkpoint(dataset, seed, x, train, valid, full_adj, deg_np, hashes, FORMAL_ROOT)
    host_ck = torch.load(host_ck_path, map_location=device, weights_only=False)

    cfg = DATASET_CFG[dataset]
    epochs = cfg["finetune_epochs"]
    prim = cfg["primary_metric"]
    seed_all(880000 + seed * 1000)
    enc, pred = build_model_v2(dataset, x, mode=mode)
    enc.load_state_dict(host_ck["model"][0])
    pred.load_state_dict(host_ck["model"][1], strict=False)

    init_m, init_sc, init_dg = evaluate_validation_v2(enc, pred, x, full_adj, deg_np, valid)
    base_gnn_lr = cfg["gnnlr"] * 0.05
    base_pre_lr = cfg["prelr"] * 0.05
    head_lr = 0.002
    opt = torch.optim.Adam(
        [
            dict(name="enc", params=list(enc.parameters()), lr=0.0),
            dict(name="host_pred", params=pred.host_parameters(), lr=0.0),
            dict(name="savc", params=pred.savc_parameters(), lr=head_lr),
        ]
    )

    def bal_key(m):
        return (round(m[prim] + 0.15 * m["hits20"] + 0.10 * m["cn0_hits20"] + 0.10 * m["pauc1"] + 0.10 * m["query_mrr"], 6), round(m[prim], 6))

    best_k = bal_key(init_m)
    best_sc, best_dg = init_sc, init_dg
    batch_size = cfg["batch"]
    max_batches = cfg["max_batches"]
    edge_index_coo = torch.stack(full_adj.coo()[:2])

    for ep in range(1, epochs + 1):
        warmup_ep = 3
        if mode == "ncnc":
            progress = (ep - 1) / float(max(1, epochs))
            hf = hd = 0.1 + 0.9 * 0.5 * (1.0 + math.cos(math.pi * progress))
        elif ep <= warmup_ep:
            hf, hd = (ep - 1) / float(warmup_ep), 1.0
        else:
            progress = (ep - warmup_ep) / float(max(1, epochs - warmup_ep))
            hf = hd = 0.1 + 0.9 * 0.5 * (1.0 + math.cos(math.pi * progress))
        for pg in opt.param_groups:
            pg["lr"] = (base_gnn_lr if pg["name"] == "enc" else base_pre_lr) * hf if pg["name"] != "savc" else head_lr * hd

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
            loss, _, _ = compute_loss_p1(pos_out, neg_out, neg_diag["cn_count"], mode)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(list(enc.parameters()) + list(pred.parameters()), 5.0)
            opt.step()

        vm, vs, vd = evaluate_validation_v2(enc, pred, x, full_adj, deg_np, valid, init_scores=init_sc)
        if bal_key(vm) > best_k:
            best_k = bal_key(vm)
            best_sc, best_dg = vs, vd

    return best_sc, best_dg


def run_p1_4a_and_p1_6a(device: torch.device):
    out_4a: Dict[str, Any] = {}
    out_6a: Dict[str, Any] = {}
    runs_root = FORMAL_ROOT / "runs"

    for ds in ALL_9_DATASETS:
        out_4a[ds] = {}
        out_6a[ds] = {}
        for mode in ("savc_v2_no_anc_split", "savc_v2_full"):
            seed_4a = []
            seed_scalars = []
            seed_quantiles = []
            for s in (0, 1, 2):
                npz_p = runs_root / ds / f"s{s}_{mode}" / "best_intermediates.npz"
                ncnc_npz_p = runs_root / ds / f"s{s}_ncnc" / "best_intermediates.npz"
                sum_p = runs_root / ds / f"s{s}_{mode}" / "summary.json"
                if sum_p.exists():
                    sj = json.loads(sum_p.read_text(encoding="utf8"))
                    seed_scalars.append(sj.get("final_module_scalars", {}))

                z = np.load(npz_p)
                z_nc = np.load(ncnc_npz_p)
                n_neg_saved = int((~z["label"]).sum())

                if n_neg_saved >= 100:
                    sc = z["score"]
                    nc_sc = z_nc["score"]
                    lbl = z["label"]
                    cn_c = z["cn_count"]
                    du, dv = z["deg_u"], z["deg_v"]
                    anc_s = z["anc_L"] + z["anc_R"]
                    cnt_s = z["cnt_L"] + z["cnt_R"]
                    mass_s = z["mass_L"] + z["mass_R"]
                    mass_anc_s = z["mass_anc_L"] + z["mass_anc_R"]
                    cos_lr = z["cos_LR"]
                    nzcons, nzasym = z["norm_Zcons"], z["norm_Zasym"]
                    s_reg = z["s_regime"]
                    # Reconstruct w_bridge exactly as in savc_v2_model.py L638-642
                    anc_f = (0.25 + mass_anc_s) / (0.25 + mass_s) if mode == "savc_v2_full" else np.ones_like(mass_s)
                    wb = np.tanh(z["mass_L"]) * np.tanh(z["mass_R"]) * anc_f
                    source = "formal_npz"
                else:
                    print(f"UNCAPPED_DIAG_REPLAY {ds} s{s} {mode} (npz had only {n_neg_saved} negs)", flush=True)
                    sc, dg = _quick_train_eval_uncapped(ds, s, mode, device)
                    nc_sc, _ = _quick_train_eval_uncapped(ds, s, "ncnc", device)
                    lbl = dg["label"]
                    cn_c = dg["cn_count"]
                    du, dv = dg["deg_u"], dg["deg_v"]
                    anc_s = dg["anc_L"] + dg["anc_R"]
                    cnt_s = dg["cnt_L"] + dg["cnt_R"]
                    mass_s = dg["mass_L"] + dg["mass_R"]
                    mass_anc_s = dg["mass_anc_L"] + dg["mass_anc_R"]
                    cos_lr = dg["cos_LR"]
                    nzcons, nzasym = dg["norm_Zcons"], dg["norm_Zasym"]
                    s_reg = dg["s_regime"]
                    wb = dg["w_bridge"]
                    source = "uncapped_replay"

                st = _stratify_stats(
                    sc, nc_sc, lbl, cn_c, du, dv, anc_s, cnt_s,
                    mass_s, mass_anc_s, cos_lr, nzcons, nzasym, wb, s_reg
                )
                st["source"] = source
                seed_4a.append(st)

                anc_ratio = anc_s / np.maximum(cnt_s, 1e-6)
                q_entry = {}
                for qname, arr in [("w_bridge", wb), ("s_regime", s_reg), ("anc_ratio", anc_ratio), ("cos_LR", cos_lr)]:
                    q_entry[qname] = {
                        "mean": float(np.mean(arr)),
                        "std": float(np.std(arr)),
                        "p10": float(np.quantile(arr, 0.10)),
                        "p25": float(np.quantile(arr, 0.25)),
                        "p50": float(np.quantile(arr, 0.50)),
                        "p75": float(np.quantile(arr, 0.75)),
                        "p90": float(np.quantile(arr, 0.90)),
                    }
                seed_quantiles.append(q_entry)

            # Aggregate 3 seeds cleanly
            agg_4a = {}
            for gname in ("pos_cn0", "pos_cngt0", "top100_fp", "rest_neg"):
                valid_g = [x[gname] for x in seed_4a if x[gname].get("count", 0) > 0]
                if not valid_g:
                    agg_4a[gname] = dict(count=0)
                    continue
                agg_4a[gname] = {
                    k: float(np.mean([g[k] for g in valid_g]))
                    for k in valid_g[0].keys()
                }
            agg_4a["sources"] = [x["source"] for x in seed_4a]
            out_4a[ds][mode] = agg_4a

            agg_scalars = {}
            if seed_scalars:
                for k in seed_scalars[0].keys():
                    vals = [sc[k] for sc in seed_scalars if k in sc]
                    agg_scalars[k] = dict(mean=float(np.mean(vals)), std=float(np.std(vals)))
            agg_q = {}
            for qname in ("w_bridge", "s_regime", "anc_ratio", "cos_LR"):
                agg_q[qname] = {
                    stat_k: float(np.mean([sq[qname][stat_k] for sq in seed_quantiles]))
                    for stat_k in ("mean", "std", "p10", "p25", "p50", "p75", "p90")
                }
            out_6a[ds][mode] = dict(learned_scalars=agg_scalars, tensor_quantiles=agg_q)

    (SUPP_ROOT / "p1_4a_9ds_intermediate_table.json").write_text(json.dumps(out_4a, indent=2), encoding="utf8")
    (SUPP_ROOT / "p1_6a_9ds_gate_distributions.json").write_text(json.dumps(out_6a, indent=2), encoding="utf8")
    print("P1_4A_AND_P1_6A_DONE", flush=True)


@torch.no_grad()
def _inspect_pair_legs(
    enc,
    pred,
    x: torch.Tensor,
    full_adj,
    deg_np: np.ndarray,
    u: int,
    v: int,
    train_nbrs: List[set],
) -> Dict[str, Any]:
    """Extracts every 1-hop residual leg w around (u, v) and verifies explicit 3-hop witness paths u-w-z-v."""
    h = enc(x, full_adj)
    tar_ei = torch.tensor([[u], [v]], dtype=torch.long, device=x.device)
    x_proj = h + pred.xlin(h)
    cn, cnres1, cnres2 = adjoverlap(
        full_adj, full_adj, tar_ei, False, calresadj=True,
        cnsampledeg=pred.cndeg, ressampledeg=pred.testresdeg,
    )
    row1, col1, val1 = cnres1.coo()
    row2, col2, val2 = cnres2.coo()
    ei1 = torch.stack((tar_ei[1][row1], col1))
    ei2 = torch.stack((tar_ei[0][row2], col2))
    ell1, c3_1, cos1 = pred._eval_missing_legs_depth0(x_proj, full_adj, ei1, False)
    ell2, c3_2, cos2 = pred._eval_missing_legs_depth0(x_proj, full_adj, ei2, False)

    pt_val = pred.ptlin(h[tar_ei[0]] * h[tar_ei[1]]) if pred.learnablept else pred.pt
    v1 = torch.ones_like(ell1) if val1 is None else val1
    v2 = torch.ones_like(ell2) if val2 is None else val2
    p1_cal, p1_anc, p1_unanc, mL, maL, cntL, ancL = pred._calibrate_side_legs_v2(ell1, c3_1, cos1, row1, v1, pt_val, 1)
    p2_cal, p2_anc, p2_unanc, mR, maR, cntR, ancR = pred._calibrate_side_legs_v2(ell2, c3_2, cos2, row2, v2, pt_val, 1)

    # Also compute uncalibrated NCN-style p_raw for side-by-side comparison
    def raw_p(ell, val_t):
        p0 = torch.sigmoid(pred.scale * (ell - pred.offset))
        return (pred.alpha * pred.pt * p0 / (pred.pt * p0 + 1.0 - p0)) * val_t

    p1_raw = raw_p(ell1, v1)
    p2_raw = raw_p(ell2, v2)

    legs = []
    # Side L: u's neighbor w missing edge to v
    for idx in range(len(col1)):
        w = int(col1[idx].item())
        c3 = int(c3_1[idx].item())
        witnesses = sorted(train_nbrs[w].intersection(train_nbrs[v]))[:3] if c3 > 0 else []
        legs.append(
            dict(
                side="L(nbr_u->v)",
                leg_node=w,
                deg_w=int(deg_np[w]),
                c_3hop=c3,
                sample_3hop_z=witnesses,
                p_raw=float(p1_raw[idx].item()),
                p_cal=float(p1_cal[idx].item()),
                p_anc=float(p1_anc[idx].item()),
                cos_leg=float(cos1[idx].item()),
            )
        )
    # Side R: v's neighbor w missing edge to u
    for idx in range(len(col2)):
        w = int(col2[idx].item())
        c3 = int(c3_2[idx].item())
        witnesses = sorted(train_nbrs[u].intersection(train_nbrs[w]))[:3] if c3 > 0 else []
        legs.append(
            dict(
                side="R(u<-nbr_v)",
                leg_node=w,
                deg_w=int(deg_np[w]),
                c_3hop=c3,
                sample_3hop_z=witnesses,
                p_raw=float(p2_raw[idx].item()),
                p_cal=float(p2_cal[idx].item()),
                p_anc=float(p2_anc[idx].item()),
                cos_leg=float(cos2[idx].item()),
            )
        )

    legs.sort(key=lambda d: (-d["p_raw"], -d["c_3hop"]))
    sc, dg = pred.forward_with_diagnostics(h, full_adj, tar_ei)
    return dict(
        u=u, v=v, deg_u=int(deg_np[u]), deg_v=int(deg_np[v]),
        cn_count=int(dg["cn_count"].item()),
        verincn_score=float(sc.item()),
        mass_raw=float((p1_raw.sum() + p2_raw.sum()).item()),
        mass_cal=float((mL + mR).item()),
        mass_anc=float((maL + maR).item()),
        w_bridge=float(dg["w_bridge"].item()),
        s_regime=float(dg["s_regime"].item()),
        total_legs=len(legs),
        top_legs=legs[:12],
    )


def _train_model_return_pair(dataset: str, seed: int, mode: str, device: torch.device):
    from p1_models_and_ablations import compute_loss_p1

    x, train, valid, hashes = load_any_dataset(dataset, seed, device, FORMAL_ROOT)
    full_adj = adjacency(train, len(x))
    deg_np = full_adj.storage.rowcount().detach().cpu().numpy()
    host_ck_path = ensure_host_checkpoint(dataset, seed, x, train, valid, full_adj, deg_np, hashes, FORMAL_ROOT)
    host_ck = torch.load(host_ck_path, map_location=device, weights_only=False)

    cfg = DATASET_CFG[dataset]
    epochs = cfg["finetune_epochs"]
    prim = cfg["primary_metric"]
    seed_all(880000 + seed * 1000)
    enc, pred = build_model_v2(dataset, x, mode=mode)
    enc.load_state_dict(host_ck["model"][0])
    pred.load_state_dict(host_ck["model"][1], strict=False)

    init_m, init_sc, _ = evaluate_validation_v2(enc, pred, x, full_adj, deg_np, valid)
    base_gnn_lr, base_pre_lr, head_lr = cfg["gnnlr"] * 0.05, cfg["prelr"] * 0.05, 0.002
    opt = torch.optim.Adam(
        [
            dict(name="enc", params=list(enc.parameters()), lr=0.0),
            dict(name="host_pred", params=pred.host_parameters(), lr=0.0),
            dict(name="savc", params=pred.savc_parameters(), lr=head_lr),
        ]
    )

    def bal_key(m):
        return (round(m[prim] + 0.15 * m["hits20"] + 0.10 * m["cn0_hits20"] + 0.10 * m["pauc1"] + 0.10 * m["query_mrr"], 6), round(m[prim], 6))

    best_k = bal_key(init_m)
    best_state = (
        {k: v.detach().cpu().clone() for k, v in enc.state_dict().items()},
        {k: v.detach().cpu().clone() for k, v in pred.state_dict().items()},
    )
    best_sc = init_sc
    batch_size = cfg["batch"]
    max_batches = cfg["max_batches"]
    edge_index_coo = torch.stack(full_adj.coo()[:2])

    for ep in range(1, epochs + 1):
        warmup_ep = 3
        if mode == "ncnc":
            progress = (ep - 1) / float(max(1, epochs))
            hf = hd = 0.1 + 0.9 * 0.5 * (1.0 + math.cos(math.pi * progress))
        elif ep <= warmup_ep:
            hf, hd = (ep - 1) / float(warmup_ep), 1.0
        else:
            progress = (ep - warmup_ep) / float(max(1, epochs - warmup_ep))
            hf = hd = 0.1 + 0.9 * 0.5 * (1.0 + math.cos(math.pi * progress))
        for pg in opt.param_groups:
            pg["lr"] = (base_gnn_lr if pg["name"] == "enc" else base_pre_lr) * hf if pg["name"] != "savc" else head_lr * hd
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
            loss, _, _ = compute_loss_p1(pos_out, neg_out, neg_diag["cn_count"], mode)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(list(enc.parameters()) + list(pred.parameters()), 5.0)
            opt.step()
        vm, vs, _ = evaluate_validation_v2(enc, pred, x, full_adj, deg_np, valid, init_scores=init_sc)
        if bal_key(vm) > best_k:
            best_k = bal_key(vm)
            best_sc = vs
            best_state = (
                {k: v.detach().cpu().clone() for k, v in enc.state_dict().items()},
                {k: v.detach().cpu().clone() for k, v in pred.state_dict().items()},
            )

    enc.load_state_dict({k: v.to(device) for k, v in best_state[0].items()})
    pred.load_state_dict({k: v.to(device) for k, v in best_state[1].items()})
    enc.eval()
    pred.eval()
    return enc, pred, best_sc, x, train, valid, full_adj, deg_np


def run_p1_6b_case_studies(device: torch.device):
    cases: Dict[str, Any] = {}
    for ds in ("Amazon_Computers", "Actor"):
        enc_nc, pred_nc, sc_nc, x, train, valid, full_adj, deg_np = _train_model_return_pair(ds, 0, "ncnc", device)
        enc_v, pred_v, sc_v, _, _, _, _, _ = _train_model_return_pair(ds, 0, "savc_v2_full", device)

        n_pos = len(valid["edge"])
        pos_pairs = valid["edge"].cpu().numpy()
        neg_pairs = valid["edge_neg"].cpu().numpy()

        # Build neighbor list for 3-hop witness verification
        nbrs = [set() for _ in range(len(x))]
        tr_np = train.cpu().numpy()
        for a, b in tr_np:
            nbrs[int(a)].add(int(b))
            nbrs[int(b)].add(int(a))

        # 1. Rank positives & negatives under NCNC vs VeriNCN
        pos_ranks_nc = compute_ranks_against_negatives(sc_nc[:n_pos], sc_nc[n_pos:])
        pos_ranks_v = compute_ranks_against_negatives(sc_v[:n_pos], sc_v[n_pos:])
        neg_order_nc = np.argsort(-sc_nc[n_pos:])
        neg_order_v = np.argsort(-sc_v[n_pos:])
        neg_rank_nc = np.empty(len(neg_pairs), dtype=np.int64)
        neg_rank_nc[neg_order_nc] = np.arange(1, len(neg_pairs) + 1)
        neg_rank_v = np.empty(len(neg_pairs), dtype=np.int64)
        neg_rank_v[neg_order_v] = np.arange(1, len(neg_pairs) + 1)

        # Hub FP suppression case: negative pair ranked high by NCNC (rank <= 50) and strongly demoted by VeriNCN
        fp_cands = []
        for idx in neg_order_nc[:150]:
            u, v = int(neg_pairs[idx, 0]), int(neg_pairs[idx, 1])
            demote = int(neg_rank_v[idx]) - int(neg_rank_nc[idx])
            fp_cands.append((demote, idx, u, v))
        fp_cands.sort(reverse=True)
        chosen_fp = fp_cands[0]
        fp_detail = _inspect_pair_legs(enc_v, pred_v, x, full_adj, deg_np, chosen_fp[2], chosen_fp[3], nbrs)
        fp_detail["ncnc_score"] = float(sc_nc[n_pos + chosen_fp[1]])
        fp_detail["ncnc_neg_rank"] = int(neg_rank_nc[chosen_fp[1]])
        fp_detail["verincn_neg_rank"] = int(neg_rank_v[chosen_fp[1]])

        # Cold-start CN=0 TP rescue case: positive pair with CN=0 missed by NCNC (>100) and rescued by VeriNCN (<=50)
        tp_cands = []
        for i in range(n_pos):
            u, v = int(pos_pairs[i, 0]), int(pos_pairs[i, 1])
            cn_uv = len(nbrs[u].intersection(nbrs[v]))
            if cn_uv == 0 and pos_ranks_nc[i] > 100 and pos_ranks_v[i] <= 50:
                gain = float(pos_ranks_nc[i] - pos_ranks_v[i])
                tp_cands.append((gain, i, u, v))
        if not tp_cands:
            for i in range(n_pos):
                u, v = int(pos_pairs[i, 0]), int(pos_pairs[i, 1])
                if len(nbrs[u].intersection(nbrs[v])) == 0:
                    gain = float(pos_ranks_nc[i] - pos_ranks_v[i])
                    tp_cands.append((gain, i, u, v))
        tp_cands.sort(reverse=True)
        chosen_tp = tp_cands[0]
        tp_detail = _inspect_pair_legs(enc_v, pred_v, x, full_adj, deg_np, chosen_tp[2], chosen_tp[3], nbrs)
        tp_detail["ncnc_score"] = float(sc_nc[chosen_tp[1]])
        tp_detail["ncnc_pos_rank"] = float(pos_ranks_nc[chosen_tp[1]])
        tp_detail["verincn_pos_rank"] = float(pos_ranks_v[chosen_tp[1]])

        cases[ds] = dict(hub_fp_suppression=fp_detail, cn0_tp_rescue=tp_detail)
        print(
            f"CASE_{ds} FP: NCNC neg_rank=#{fp_detail['ncnc_neg_rank']} -> VeriNCN #{fp_detail['verincn_neg_rank']} | "
            f"TP(CN=0): NCNC rank=#{tp_detail['ncnc_pos_rank']:.0f} -> VeriNCN #{tp_detail['verincn_pos_rank']:.0f}",
            flush=True,
        )

    (SUPP_ROOT / "p1_6b_real_case_studies.json").write_text(json.dumps(cases, indent=2), encoding="utf8")
    print("P1_6B_DONE", flush=True)


def main():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    torch.set_num_threads(2)
    run_p1_4a_and_p1_6a(device)
    run_p1_6b_case_studies(device)


if __name__ == "__main__":
    main()
