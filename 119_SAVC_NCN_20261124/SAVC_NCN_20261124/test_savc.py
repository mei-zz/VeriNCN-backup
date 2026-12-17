"""Unit tests for SAVC-NCN mathematical invariants and gradient flow."""
import sys
from pathlib import Path
import torch
from torch.nn import functional as F
from torch_sparse import SparseTensor

V2_ROOT = Path("/home/collaborator/jsc_ncn_v2")
sys.path.insert(0, str(V2_ROOT / "NeuralCommonNeighbor"))
sys.path.insert(0, str(V2_ROOT))

from model import IncompleteCN1Predictor
from savc_model import SAVCNCNPredictor, MODES


def build_toy_graph(device):
    torch.manual_seed(42)
    n = 48
    d = 32
    x = torch.randn(n, d, device=device)
    # Undirected edges with both CN>0 and CN=0 pairs and 3-hop paths
    edges = [
        (0, 2), (2, 1), (0, 3), (3, 1),          # CN(0,1) = {2, 3}
        (4, 6), (6, 7), (7, 5),                  # 3-hop path 4-6-7-5 (CN(4,5)=0, c_3hop>0)
        (4, 8), (8, 9), (9, 5),                  # second 3-hop path 4-8-9-5
        (10, 12), (10, 13), (10, 14), (10, 15),  # one-sided hub 10 vs cold node 11
        (11, 16),
    ]
    for i in range(17, n - 1):
        edges.append((i, (i + 1) % n))
        if i % 3 == 0:
            edges.append((i, (i + 5) % n))
    src = torch.tensor([u for u, v in edges] + [v for u, v in edges], dtype=torch.long, device=device)
    dst = torch.tensor([v for u, v in edges] + [u for u, v in edges], dtype=torch.long, device=device)
    adj = SparseTensor(row=src, col=dst, sparse_sizes=(n, n)).to_device(device).coalesce().fill_value_(1.0)
    queries = torch.tensor(
        [[0, 4, 10, 2, 6, 18, 21, 25],
         [1, 5, 11, 3, 9, 22, 27, 30]],
        dtype=torch.long,
        device=device,
    )
    return x, adj, queries


def copy_base_weights(src: IncompleteCN1Predictor, dst: SAVCNCNPredictor):
    src_sd = src.state_dict()
    dst_sd = dst.state_dict()
    for k, v in src_sd.items():
        dst_sd[k].copy_(v)


def test_zero_init_exact_replay(device):
    x, adj, queries = build_toy_graph(device)
    d = x.shape[1]
    base = IncompleteCN1Predictor(
        d, d, 1, 3, 0.2, 0.1, ln=True, cndeg=-1, use_xlin=True, tailact=True,
        twolayerlin=True, pt=0.75, alpha=1.0, scale=4.3, offset=2.8,
        trainresdeg=-1, testresdeg=-1, splitsize=4,
    ).to(device)
    base.eval()
    with torch.no_grad():
        ref = base(x, adj, queries).flatten()

    for mode in MODES:
        m = SAVCNCNPredictor(
            d, d, 1, 3, 0.2, 0.1, ln=True, cndeg=-1, use_xlin=True, tailact=True,
            twolayerlin=True, pt=0.75, alpha=1.0, scale=4.3, offset=2.8,
            trainresdeg=-1, testresdeg=-1, splitsize=4, mode=mode, sub_hidden=16,
        ).to(device)
        copy_base_weights(base, m)
        m.eval()
        with torch.no_grad():
            out = m(x, adj, queries).flatten()
        err = float((out - ref).abs().max().cpu())
        assert err < 1e-6, f"Zero-init replay failed for {mode}: max_err={err}"
    print("PASS: test_zero_init_exact_replay (all modes max_err < 1e-6)")


def test_endpoint_swap_invariance(device):
    x, adj, queries = build_toy_graph(device)
    d = x.shape[1]
    swapped = torch.stack([queries[1], queries[0]], dim=0)

    for mode in ("vanilla", "salc", "tvd", "vetu", "savc_full", "savc_margin", "ctrl_mlp"):
        m = SAVCNCNPredictor(
            d, d, 1, 3, 0.0, 0.0, ln=True, cndeg=-1, use_xlin=True, tailact=True,
            twolayerlin=True, pt=0.75, alpha=1.0, scale=4.3, offset=2.8,
            trainresdeg=-1, testresdeg=-1, splitsize=4, mode=mode, sub_hidden=16,
        ).to(device)
        # Perturb all zero-init parameters so every branch is actively non-zero
        with torch.no_grad():
            for p in m.savc_parameters():
                p.add_(0.15 * torch.randn_like(p))
        m.eval()
        with torch.no_grad():
            s_uv = m(x, adj, queries).flatten()
            s_vu = m(x, adj, swapped).flatten()
        err = float((s_uv - s_vu).abs().max().cpu())
        assert err < 1e-5, f"Endpoint swap invariance failed for {mode}: max_err={err}"
    print("PASS: test_endpoint_swap_invariance (all symmetric modes max_err < 1e-5)")


def test_gradient_flow(device):
    x, adj, queries = build_toy_graph(device)
    d = x.shape[1]
    m = SAVCNCNPredictor(
        d, d, 1, 3, 0.0, 0.0, ln=True, cndeg=-1, use_xlin=True, tailact=True,
        twolayerlin=True, pt=0.75, alpha=1.0, scale=4.3, offset=2.8,
        trainresdeg=-1, testresdeg=-1, splitsize=4, mode="savc_full", sub_hidden=16,
    ).to(device)
    m.train()
    opt = torch.optim.Adam(m.parameters(), lr=1e-2)
    y = torch.tensor([1, 1, 0, 1, 0, 0, 1, 0], dtype=torch.float32, device=device)

    # Step 1 updates zero-init output layers and SALC scalars; Step 2 updates input layers too
    for step in range(2):
        opt.zero_grad()
        x_in = x.clone().requires_grad_(True)
        scores, diag = m.forward_with_diagnostics(x_in, adj, queries)
        loss = F.binary_cross_entropy_with_logits(scores.flatten(), y)
        loss.backward()
        assert torch.isfinite(x_in.grad).all() and x_in.grad.abs().sum() > 0
        opt.step()

    expected_active_prefixes = (
        "salc_gamma_topo", "salc_gamma_rel", "salc_gamma_cos", "salc_gamma_hub",
        "tvd_cons_in", "tvd_cons_out", "tvd_asym_in", "tvd_asym_out",
        "vetu_in", "vetu_out", "ravd_gate_in", "ravd_gate_out", "ravd_res_in", "ravd_res_out",
    )
    named_grads = {k: (p.grad.abs().sum().item() if p.grad is not None else 0.0) for k, p in m.named_parameters()}
    for pref in expected_active_prefixes:
        tot_g = sum(v for k, v in named_grads.items() if k.startswith(pref))
        assert tot_g > 0.0, f"Zero gradient on module prefix {pref}: {named_grads}"
    print("PASS: test_gradient_flow (all SALC, TVD, VETU, RAVD parameters receive non-zero finite gradients)")


if __name__ == "__main__":
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    test_zero_init_exact_replay(dev)
    test_endpoint_swap_invariance(dev)
    test_gradient_flow(dev)
    print("ALL_SAVC_UNIT_TESTS_PASSED")
