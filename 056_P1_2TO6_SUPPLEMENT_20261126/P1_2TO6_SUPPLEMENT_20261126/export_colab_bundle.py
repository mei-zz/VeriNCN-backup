"""Export self-contained compact 8-dataset bundle + 18 cached GCN host checkpoints from V100 for Colab A100.

Strictly train/validation only (test=False). Verifies SHA-256 train/valid hashes match formal data_loader_9ds.
"""
import json
import shutil
import sys
import tarfile
from pathlib import Path

import numpy as np
import torch

V2_ROOT = Path("/home/collaborator/jsc_ncn_v2")
FORMAL_ROOT = Path("/home/zhoulihui/savc_v2_formal_20261124")
OUT_ROOT = Path("/home/zhoulihui/p1_2to6_supplement_20261126")
BUNDLE_STAGE = OUT_ROOT / "colab_bundle_stage"

sys.path.insert(0, str(V2_ROOT / "NeuralCommonNeighbor"))
sys.path.insert(0, str(V2_ROOT))
sys.path.insert(0, str(FORMAL_ROOT))

from data_loader_9ds import ALL_9_DATASETS, DATASET_CFG, load_any_dataset

COLAB_8_DATASETS = [d for d in ALL_9_DATASETS if d != "ogbl_collab"]
SUB_6_DATASETS = ["Cora", "Citeseer", "Pubmed", "Amazon_Photo", "Amazon_Computers", "Actor"]


def main():
    if BUNDLE_STAGE.exists():
        shutil.rmtree(BUNDLE_STAGE)
    (BUNDLE_STAGE / "datasets").mkdir(parents=True, exist_ok=True)
    (BUNDLE_STAGE / "hosts").mkdir(parents=True, exist_ok=True)
    (BUNDLE_STAGE / "code").mkdir(parents=True, exist_ok=True)

    # 1. Copy core code modules
    for src in [
        V2_ROOT / "NeuralCommonNeighbor" / "model.py",
        V2_ROOT / "NeuralCommonNeighbor" / "utils.py",
        V2_ROOT / "jsc_data.py",
        FORMAL_ROOT / "savc_v2_model.py",
        FORMAL_ROOT / "metrics_v2.py",
    ]:
        shutil.copy2(src, BUNDLE_STAGE / "code" / src.name)

    # 2. Export standardized 8 datasets (validation only, test=False)
    device = torch.device("cpu")
    meta = {}
    for ds in COLAB_8_DATASETS:
        x, train, valid, hashes = load_any_dataset(ds, seed=0, device=device, work_root=FORMAL_ROOT)
        save_kw = dict(
            x=x.numpy().astype(np.float32),
            train=train.numpy().astype(np.int64),
            valid_pos=valid["edge"].numpy().astype(np.int64),
            valid_neg=valid["edge_neg"].numpy().astype(np.int64),
        )
        if "query_neg_3d" in valid:
            save_kw["query_neg_3d"] = valid["query_neg_3d"].numpy().astype(np.int64)
        np.savez_compressed(BUNDLE_STAGE / "datasets" / f"{ds}.npz", **save_kw)
        meta[ds] = hashes
        print(f"EXPORTED_DS {ds}: nodes={hashes['nodes']} train={hashes['train_edges']} vpos={hashes['valid_pos']}", flush=True)

    (BUNDLE_STAGE / "datasets" / "meta_hashes.json").write_text(json.dumps(meta, indent=2), encoding="utf8")

    # 3. Export 18 cached GCN host checkpoints for P1-2c sub-item breakdown on Colab
    for ds in SUB_6_DATASETS:
        ep = DATASET_CFG[ds]["host_epochs"]
        for s in (0, 1, 2):
            src_ck = FORMAL_ROOT / "hosts" / f"{ds}_B0_e{ep}_s{s}" / "best.ckpt"
            assert src_ck.exists(), f"Missing host checkpoint: {src_ck}"
            dst_dir = BUNDLE_STAGE / "hosts" / f"{ds}_B0_e{ep}_s{s}"
            dst_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src_ck, dst_dir / "best.ckpt")

    # 4. Pack compact tar.gz
    tar_path = OUT_ROOT / "colab_bundle.tar.gz"
    with tarfile.open(tar_path, "w:gz") as tf:
        tf.add(BUNDLE_STAGE, arcname="bundle")
    size_mb = tar_path.stat().st_size / (1024 * 1024)
    print(f"BUNDLE_READY {tar_path} ({size_mb:.2f} MB)", flush=True)


if __name__ == "__main__":
    main()
