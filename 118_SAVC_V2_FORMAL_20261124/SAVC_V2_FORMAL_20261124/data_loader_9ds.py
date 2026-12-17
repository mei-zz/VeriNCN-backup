"""Unified dataset loader and configuration for all 9 benchmark datasets:
- 7 Standard Link Prediction Benchmarks:
  Cora, Citeseer, Pubmed, Amazon_Photo, Amazon_Computers, Coauthor_CS, ogbl_collab
- 2 Heterophilic Expansion Benchmarks:
  Chameleon (h=0.230), Actor (h=0.220)
Strictly uses train/validation only (test=False).
"""
import hashlib
import os
import random
import sys
from pathlib import Path
from typing import Dict, Any, Tuple, Optional

import numpy as np
import pandas as pd
import torch
from torch_geometric.data import Data
from torch_geometric.data.data import DataEdgeAttr, DataTensorAttr
from torch_geometric.data.storage import GlobalStorage

V2_ROOT = Path("/home/collaborator/jsc_ncn_v2")
sys.path.insert(0, str(V2_ROOT / "NeuralCommonNeighbor"))
sys.path.insert(0, str(V2_ROOT))

from ogbdataset import loaddataset
from jsc_data import assert_absent, digest


ALL_9_DATASETS = (
    "Cora",
    "Citeseer",
    "Pubmed",
    "Amazon_Photo",
    "Amazon_Computers",
    "Coauthor_CS",
    "ogbl_collab",
    "Chameleon",
    "Actor",
)

DATASET_CFG: Dict[str, Dict[str, Any]] = {
    "Cora": dict(
        category="standard_citation", homophily=0.81, dim=256, sub_hidden=64,
        xdp=0.7, tdp=0.3, gnndp=0.05, preedp=0.4, predp=0.05,
        pt=0.75, alpha=1.0, scale=4.3, offset=2.8,
        gnnlr=0.0043, prelr=0.0024, batch=1152, max_batches=32,
        host_epochs=100, finetune_epochs=25,
        cndeg=-1, trainresdeg=-1, testresdeg=-1, splitsize=8192, twolayerlin=False,
        primary_metric="hits100",
    ),
    "Citeseer": dict(
        category="standard_citation", homophily=0.74, dim=256, sub_hidden=64,
        xdp=0.4, tdp=0.0, gnndp=0.75, preedp=0.0, predp=0.55,
        pt=0.75, alpha=0.4, scale=6.5, offset=4.4,
        gnnlr=0.0085, prelr=0.0078, batch=384, max_batches=32,
        host_epochs=100, finetune_epochs=25,
        cndeg=-1, trainresdeg=-1, testresdeg=-1, splitsize=8192, twolayerlin=True,
        primary_metric="hits100",
    ),
    "Pubmed": dict(
        category="standard_citation", homophily=0.80, dim=256, sub_hidden=64,
        xdp=0.3, tdp=0.0, gnndp=0.1, preedp=0.0, predp=0.05,
        pt=0.5, alpha=0.3, scale=5.3, offset=0.5,
        gnnlr=0.0097, prelr=0.002, batch=2048, max_batches=32,
        host_epochs=100, finetune_epochs=25,
        cndeg=-1, trainresdeg=-1, testresdeg=-1, splitsize=8192, twolayerlin=False,
        primary_metric="hits100",
    ),
    "Amazon_Photo": dict(
        category="standard_copurchase", homophily=0.83, dim=128, sub_hidden=48,
        xdp=0.3, tdp=0.0, gnndp=0.1, preedp=0.1, predp=0.1,
        pt=0.5, alpha=0.5, scale=4.5, offset=2.5,
        gnnlr=0.004, prelr=0.002, batch=4096, max_batches=16,
        host_epochs=50, finetune_epochs=20,
        cndeg=32, trainresdeg=16, testresdeg=32, splitsize=16384, twolayerlin=False,
        primary_metric="hits100",
    ),
    "Amazon_Computers": dict(
        category="standard_copurchase", homophily=0.78, dim=128, sub_hidden=48,
        xdp=0.3, tdp=0.0, gnndp=0.1, preedp=0.1, predp=0.1,
        pt=0.5, alpha=0.5, scale=4.5, offset=2.5,
        gnnlr=0.004, prelr=0.002, batch=4096, max_batches=16,
        host_epochs=50, finetune_epochs=20,
        cndeg=32, trainresdeg=16, testresdeg=32, splitsize=16384, twolayerlin=False,
        primary_metric="hits100",
    ),
    "Coauthor_CS": dict(
        category="standard_coauthor", homophily=0.81, dim=128, sub_hidden=48,
        xdp=0.4, tdp=0.0, gnndp=0.1, preedp=0.1, predp=0.1,
        pt=0.5, alpha=0.5, scale=4.5, offset=2.5,
        gnnlr=0.004, prelr=0.002, batch=4096, max_batches=16,
        host_epochs=50, finetune_epochs=20,
        cndeg=32, trainresdeg=16, testresdeg=32, splitsize=16384, twolayerlin=False,
        primary_metric="hits100",
    ),
    "ogbl_collab": dict(
        category="standard_ogb_large", homophily=0.82, dim=64, sub_hidden=32,
        xdp=0.25, tdp=0.05, gnndp=0.1, preedp=0.25, predp=0.3,
        pt=0.1, alpha=1.05, scale=2.5, offset=6.0,
        gnnlr=0.0082, prelr=0.0037, batch=8192, max_batches=16,
        host_epochs=40, finetune_epochs=20,
        cndeg=32, trainresdeg=16, testresdeg=32, splitsize=32768, twolayerlin=False,
        primary_metric="hits50",
    ),
    "Chameleon": dict(
        category="heterophilic_expansion", homophily=0.23, dim=128, sub_hidden=48,
        xdp=0.3, tdp=0.0, gnndp=0.2, preedp=0.1, predp=0.2,
        pt=0.5, alpha=0.5, scale=4.5, offset=2.5,
        gnnlr=0.004, prelr=0.002, batch=2048, max_batches=14,
        host_epochs=60, finetune_epochs=25,
        cndeg=32, trainresdeg=16, testresdeg=32, splitsize=16384, twolayerlin=True,
        primary_metric="hits100",
    ),
    "Actor": dict(
        category="heterophilic_expansion", homophily=0.22, dim=128, sub_hidden=48,
        xdp=0.3, tdp=0.0, gnndp=0.2, preedp=0.1, predp=0.2,
        pt=0.5, alpha=0.5, scale=4.5, offset=2.5,
        gnnlr=0.004, prelr=0.002, batch=2048, max_batches=12,
        host_epochs=60, finetune_epochs=25,
        cndeg=32, trainresdeg=16, testresdeg=32, splitsize=16384, twolayerlin=True,
        primary_metric="hits100",
    ),
}


def seed_all(seed: int):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def _extract_global_neg_from_query_neg(
    valid_pos: np.ndarray,
    valid_neg_3d: np.ndarray,
    n_nodes: int,
    max_global_neg: int,
) -> np.ndarray:
    """Deterministically extract unique global negative pool from [Q, 20, 2] query negatives."""
    flat = valid_neg_3d.reshape(-1, 2).astype(np.int64)
    u = np.minimum(flat[:, 0], flat[:, 1])
    v = np.maximum(flat[:, 0], flat[:, 1])
    keys = u * n_nodes + v
    _, unique_idx = np.unique(keys, return_index=True)
    unique_idx = np.sort(unique_idx)
    unique_negs = flat[unique_idx]
    if len(unique_negs) > max_global_neg:
        rng = np.random.RandomState(20261124)
        sel = np.sort(rng.choice(len(unique_negs), size=max_global_neg, replace=False))
        unique_negs = unique_negs[sel]
    return unique_negs


def load_any_dataset(
    dataset: str,
    seed: int,
    device: torch.device,
    work_root: Path,
) -> Tuple[torch.Tensor, torch.Tensor, Dict[str, torch.Tensor], Dict[str, Any]]:
    """Return (x, train_edges, valid_dict, meta_hashes) on `device`."""
    assert dataset in ALL_9_DATASETS, f"Unsupported dataset: {dataset}"

    # 1. Planetoid citation datasets (Cora, Citeseer, Pubmed)
    if dataset in ("Cora", "Citeseer", "Pubmed"):
        savc_v1_root = Path("/home/zhoulihui/savc_ncn_20261124")
        old_cwd = os.getcwd()
        try:
            os.chdir(str(savc_v1_root))
            seed_all(seed)
            with torch.serialization.safe_globals([Data, DataEdgeAttr, DataTensorAttr, GlobalStorage]):
                data, split = loaddataset(dataset, False)
        finally:
            os.chdir(old_cwd)
        x = data.x.to(device)
        train = split["train"]["edge"].to(device)
        valid = {
            "edge": split["valid"]["edge"].to(device),
            "edge_neg": split["valid"]["edge_neg"].to(device),
        }
        assert_absent(train, valid["edge"], data.num_nodes)
        hashes = dict(
            dataset=dataset,
            seed=seed,
            nodes=int(data.num_nodes),
            features=int(x.shape[1]),
            train_edges=int(len(train)),
            valid_pos=int(len(valid["edge"])),
            valid_neg=int(len(valid["edge_neg"])),
            train_hash=digest(train),
            valid_pos_hash=digest(valid["edge"]),
            valid_neg_hash=digest(valid["edge_neg"]),
            has_query_1to20=False,
        )
        return x, train, valid, hashes

    # 2. Amazon_Photo or Chameleon (from server cache dir)
    if dataset in ("Amazon_Photo", "Chameleon"):
        folder = "amazon_photo" if dataset == "Amazon_Photo" else "chameleon"
        cache_dir = Path(f"/home/zhoulihui/DCDLP-main/L3_J_FINAL_TRANSFER_20261023/{folder}/host/cache")
        x_np = np.load(cache_dir / "x.npy").astype(np.float32)
        train_np = np.load(cache_dir / "train.npy").astype(np.int64)
        vpos_np = np.load(cache_dir / "valid_pos.npy").astype(np.int64)
        vneg_3d = np.load(cache_dir / "valid_neg.npy").astype(np.int64)
        vneg_global = _extract_global_neg_from_query_neg(
            vpos_np, vneg_3d, len(x_np), max_global_neg=len(vpos_np) * 2
        )
        x = torch.from_numpy(x_np).to(device)
        train = torch.from_numpy(train_np).to(device)
        valid = {
            "edge": torch.from_numpy(vpos_np).to(device),
            "edge_neg": torch.from_numpy(vneg_global).to(device),
            "query_neg_3d": torch.from_numpy(vneg_3d).to(device),
        }
        hashes = dict(
            dataset=dataset,
            seed=seed,
            nodes=int(len(x_np)),
            features=int(x_np.shape[1]),
            train_edges=int(len(train_np)),
            valid_pos=int(len(vpos_np)),
            valid_neg=int(len(vneg_global)),
            train_hash=digest(train),
            valid_pos_hash=digest(valid["edge"]),
            valid_neg_hash=digest(valid["edge_neg"]),
            has_query_1to20=True,
        )
        return x, train, valid, hashes

    # 3. Actor, Amazon_Computers, Coauthor_CS (from .npz files)
    if dataset in ("Actor", "Amazon_Computers", "Coauthor_CS"):
        if dataset == "Actor":
            npz_path = Path("/home/zhoulihui/DCDLP-main/PAPER_EXTERNAL_ACTOR_20261017/common_inputs/actor.npz")
        elif dataset == "Amazon_Computers":
            npz_path = work_root / "datasets" / "amazon_computers.npz"
        else:
            npz_path = work_root / "datasets" / "coauthor_cs.npz"

        with np.load(npz_path) as z:
            x_np = z["x"].astype(np.float32)
            train_np = z["train"].astype(np.int64)
            vpos_np = z["valid_pos"].astype(np.int64)
            vneg_3d = z["valid_neg"].astype(np.int64)

        vneg_global = _extract_global_neg_from_query_neg(
            vpos_np, vneg_3d, len(x_np), max_global_neg=min(len(vpos_np) * 2, 15000)
        )
        x = torch.from_numpy(x_np).to(device)
        train = torch.from_numpy(train_np).to(device)
        valid = {
            "edge": torch.from_numpy(vpos_np).to(device),
            "edge_neg": torch.from_numpy(vneg_global).to(device),
            "query_neg_3d": torch.from_numpy(vneg_3d).to(device),
        }
        hashes = dict(
            dataset=dataset,
            seed=seed,
            nodes=int(len(x_np)),
            features=int(x_np.shape[1]),
            train_edges=int(len(train_np)),
            valid_pos=int(len(vpos_np)),
            valid_neg=int(len(vneg_global)),
            train_hash=digest(train),
            valid_pos_hash=digest(valid["edge"]),
            valid_neg_hash=digest(valid["edge_neg"]),
            has_query_1to20=True,
        )
        return x, train, valid, hashes

    # 4. ogbl_collab (official OGB time split, train.pt & valid.pt only, test=False)
    if dataset == "ogbl_collab":
        collab_cache = work_root / "datasets" / "ogbl_collab_cached.pt"
        if collab_cache.exists():
            obj = torch.load(collab_cache, map_location="cpu", weights_only=False)
        else:
            base_c = Path("/home/zhoulihui/DCDLP-main/PAPER_OGBL_COLLAB_20261019/data/collab")
            tr = torch.load(base_c / "split/time/train.pt", map_location="cpu", weights_only=False)
            va = torch.load(base_c / "split/time/valid.pt", map_location="cpu", weights_only=False)
            x_np = pd.read_csv(base_c / "raw/node-feat.csv.gz", header=None).values.astype(np.float32)
            # Coalesce unique undirected training edges for clean target-removal message passing
            tr_e = np.sort(np.asarray(tr["edge"], dtype=np.int64), axis=1)
            tr_e = tr_e[tr_e[:, 0] != tr_e[:, 1]]
            n = len(x_np)
            keys = tr_e[:, 0] * n + tr_e[:, 1]
            _, uidx = np.unique(keys, return_index=True)
            tr_unique = tr_e[np.sort(uidx)]
            obj = dict(
                x=torch.from_numpy(x_np),
                train=torch.from_numpy(tr_unique),
                valid_pos=torch.from_numpy(np.asarray(va["edge"], dtype=np.int64)),
                valid_neg=torch.from_numpy(np.asarray(va["edge_neg"], dtype=np.int64)),
            )
            collab_cache.parent.mkdir(parents=True, exist_ok=True)
            torch.save(obj, collab_cache)

        x = obj["x"].to(device)
        train = obj["train"].to(device)
        valid = {
            "edge": obj["valid_pos"].to(device),
            "edge_neg": obj["valid_neg"].to(device),
        }
        hashes = dict(
            dataset=dataset,
            seed=seed,
            nodes=int(len(x)),
            features=int(x.shape[1]),
            train_edges=int(len(train)),
            valid_pos=int(len(valid["edge"])),
            valid_neg=int(len(valid["edge_neg"])),
            train_hash=digest(train),
            valid_pos_hash=digest(valid["edge"]),
            valid_neg_hash=digest(valid["edge_neg"]),
            has_query_1to20=False,
        )
        return x, train, valid, hashes

    raise ValueError(f"Unknown dataset: {dataset}")
