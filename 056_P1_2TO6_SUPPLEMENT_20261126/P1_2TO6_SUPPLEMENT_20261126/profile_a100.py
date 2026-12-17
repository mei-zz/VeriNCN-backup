"""15-second A100 profiler to locate the exact bottleneck on Amazon_Computers GAT/SAGE/GCN."""
import sys, time
from pathlib import Path
import torch
from torch.nn import functional as F
from torch_geometric.utils import negative_sampling

work_dir = Path("/content/p1_work")
for p in (str(work_dir), str(work_dir / "bundle" / "code")):
    if p not in sys.path:
        sys.path.insert(0, p)

import compat_sparse
compat_sparse.install_compat_shims(force=False)
import p1_models_and_ablations, p1_colab_tasks
from jsc_data import adjacency, target_removed

device = torch.device("cuda")
torch.backends.cuda.matmul.allow_tf32 = True
x, train, valid, _ = p1_colab_tasks.load_bundle_dataset("Amazon_Computers", device, work_dir)
t0 = time.perf_counter()
full_adj = adjacency(train, len(x))
torch.cuda.synchronize()
print(f"full_adj: {time.perf_counter()-t0:.3f}s", flush=True)
deg_np = full_adj.storage.rowcount().cpu().numpy()

for bb in ("gcn", "sage", "gat"):
    enc, pred = p1_models_and_ablations.build_p1_model("Amazon_Computers", x, mode="ncnc", backbone=bb)
    opt = torch.optim.Adam(list(enc.parameters()) + list(pred.host_parameters()), lr=0.002)
    row_c, col_c, _ = full_adj.coo()
    edge_index_coo = torch.stack([row_c, col_c])
    perm = torch.randperm(len(train), device=device)[: 16 * 4096]
    neg = negative_sampling(edge_index_coo, len(x), num_neg_samples=len(perm))
    t_ep = time.perf_counter()
    t_adj = t_enc = t_pred = t_bwd = 0.0
    for b_i, ids in enumerate(perm.split(4096)):
        b_neg = neg[:, b_i * len(ids) : (b_i + 1) * len(ids)].T
        t1 = time.perf_counter()
        visible = target_removed(train, ids, len(x))
        g = adjacency(visible, len(x))
        torch.cuda.synchronize(); t2 = time.perf_counter()
        h = enc(x, g)
        torch.cuda.synchronize(); t3 = time.perf_counter()
        pos = train[ids]
        loss = F.softplus(-pred(h, g, pos.T)).mean() + F.softplus(pred(h, g, b_neg.T)).mean()
        torch.cuda.synchronize(); t4 = time.perf_counter()
        opt.zero_grad(set_to_none=True); loss.backward(); opt.step()
        torch.cuda.synchronize(); t5 = time.perf_counter()
        t_adj += t2 - t1; t_enc += t3 - t2; t_pred += t4 - t3; t_bwd += t5 - t4
    t_val0 = time.perf_counter()
    val_m, _, _ = p1_colab_tasks.evaluate_validation(enc, pred, x, full_adj, deg_np, valid, eval_query_1to20=False)
    torch.cuda.synchronize()
    t_val = time.perf_counter() - t_val0
    print(f"BB={bb:4s} ep={time.perf_counter()-t_ep:.2f}s (adj={t_adj:.2f}s enc={t_enc:.2f}s pred={t_pred:.2f}s bwd={t_bwd:.2f}s val={t_val:.2f}s) vram={torch.cuda.max_memory_allocated()/1e6:.0f}MB", flush=True)
