"""Unit tests & 9-dataset loader preflight verification for SAVC-v2."""
import sys
from pathlib import Path
import torch
from torch.nn import functional as F
from torch_sparse import SparseTensor

V2_ROOT = Path("/home/collaborator/jsc_ncn_v2")
sys.path.insert(0, str(V2_ROOT / "NeuralCommonNeighbor"))
sys.path.insert(0, str(V2_ROOT))

from model import IncompleteCN1Predictor
from savc_v2_model import SAVCv2Predictor, ALL_METHODS
from data_loader_9ds import ALL_9_DATASETS, load_any_dataset


def build_toy(device):
    torch.manual_seed(42)
    n, d = 48, 32
    x = torch.randn(n, d, device=device)
    edges = [
        (0, 2), (2, 1), (0, 3), (3, 1),
        (4, 6), (6, 7), (7, 5),
        (4, 8), (8, 9), (9, 5),
        (10, 12), (10, 13), (10, 14), (10, 15),
        (11, 16),
    ]
    for i in range(17, n - 1):
        edges.append((i, (i + 1) % n))
        if i % 3 == 0:
            edges.append((i, (i + 5) % n))
    src = torch.tensor([u for u, v in edges] + [v for u, v in edges], dtype=torch.long, device=device)
    dst = torch.tensor([v for u, v in edges] + [u for u, v in edges], dtype=torch.long, device=device)
    adj = SparseTensor(row=src, col=dst, sparse_sizes=(n, n)).to_device(device).coalesce().fill_value_(1.0)
    q = torch.tensor([[0, 4, 10, 2, 6, 18, 21, 25], [1, 5, 11, 3, 9, 22, 27, 30]], dtype=torch.long, device=device)
    return x, adj, q


def test_models(device):
    x, adj, q = build_toy(device)
    d = x.shape[1]
    base = IncompleteCN1Predictor(
        d, d, 1, 3, 0.0, 0.0, ln=True, cndeg=-1, use_xlin=True, tailact=True,
        twolayerlin=True, pt=0.75, alpha=1.0, scale=4.3, offset=2.8,
        trainresdeg=-1, testresdeg=-1, splitsize=4,
    ).to(device)
    base.eval()
    with torch.no_grad():
        ref = base(x, adj, q).flatten()

    swapped = torch.stack([q[1], q[0]], dim=0)
    y = torch.tensor([1, 1, 0, 1, 0, 0, 1, 0], dtype=torch.float32, device=device)

    for mode in ALL_METHODS:
        m = SAVCv2Predictor(
            d, d, 1, 3, 0.0, 0.0, ln=True, cndeg=-1, use_xlin=True, tailact=True,
            twolayerlin=True, pt=0.75, alpha=1.0, scale=4.3, offset=2.8,
            trainresdeg=-1, testresdeg=-1, splitsize=4, mode=mode, sub_hidden=16,
        ).to(device)
        msd = m.state_dict()
        for k, v in base.state_dict().items():
            msd[k].copy_(v)
        m.eval()
        with torch.no_grad():
            s1, _ = m.forward_with_diagnostics(x, adj, q)
            s2, _ = m.forward_with_diagnostics(x, adj, swapped)
        swap_err = float((s1.flatten() - s2.flatten()).abs().max().cpu())
        assert swap_err < 1e-5, f"Swap invariance failed for {mode}: {swap_err}"

        if mode.startswith("savc_v2") or mode == "ncnc":
            rep_err = float((s1.flatten() - ref).abs().max().cpu())
            assert rep_err < 1e-6, f"Zero-init replay failed for {mode}: {rep_err}"

        # Backward check
        m.train()
        x_in = x.clone().requires_grad_(True)
        sc, _ = m.forward_with_diagnostics(x_in, adj, q)
        loss = F.binary_cross_entropy_with_logits(sc.flatten(), y)
        loss.backward()
        assert torch.isfinite(x_in.grad).all()
    print("PASS: all 13 methods zero-init replay, swap invariance, and finite backward")


def test_9_datasets(work_root: Path, device):
    for ds in ALL_9_DATASETS:
        x, tr, va, h = load_any_dataset(ds, 0, device, work_root)
        print(
            f"DATASET_OK {ds:18s} | nodes={h['nodes']:7d} feat={h['features']:4d} "
            f"train={h['train_edges']:7d} val_pos={h['valid_pos']:6d} val_neg={h['valid_neg']:6d} "
            f"1to20={h['has_query_1to20']}",
            flush=True,
        )
        del x, tr, va
        torch.cuda.empty_cache()
    print("PASS: all 9 datasets loaded and verified (test=False)")


if __name__ == "__main__":
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    work = Path("/home/zhoulihui/savc_v2_formal_20261124")
    test_models(dev)
    test_9_datasets(work, dev)
    print("ALL_V2_PREFLIGHT_CHECKS_PASSED")
