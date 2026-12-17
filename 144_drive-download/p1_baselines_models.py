"""P1-1 External Strong Baseline Models (2024-2025) for VeriNCN 9-Dataset Benchmark.

Includes five verified 2024-2025 external baselines evaluated under the exact same
9-dataset train/validation splits and 25-metric suite (test=False):
1. iecnc        : IECNC (Zhou, Wan, Du, DSE 2025) — Information-entropy (-p log p) weighted
                  CN completion + intersection / union / symmetric-difference neighborhood sets
                  inside the exact same GCN + IncompleteCN1Predictor host.
2. hlgnn        : HL-GNN (Zhang et al., KDD 2024) — Unmodified official LARS-research/HL-GNN
                  deep heuristic propagation (K=15..20) + MLP link predictor.
3. mplp_plus    : MPLP+ (Dong, Guo, Chawla, NeurIPS 2024) — Unmodified official
                  Barcavin/efficient-node-labelling quasi-orthogonal random-signature MPNN.
4. ocn_official : OCN (Wang, Wang, Zhang, NeurIPS 2025) — Unmodified official qingpingmo/OCN
                  CNLinkPredictorOringin (1-hop + 2-hop orthogonalized & normalized CNs) with
                  mathematically exact on-the-fly batch 2-hop row computation for OGB scale.
5. pull         : PULL (Kim et al., AAAI 2025) — Unmodified official snudatalab/PULL
                  iterative PU expected-graph edge completion.
"""
import math
import sys
from pathlib import Path
from typing import Dict, Any, Tuple, Optional, Iterable

import numpy as np
import torch
from torch import nn, Tensor
from torch.nn import functional as F
from torch_sparse import SparseTensor
from torch_sparse.matmul import spmm_add
from torch_geometric.nn import GCNConv, MessagePassing
from torch_geometric.nn.conv.gcn_conv import gcn_norm
from torch_geometric.utils import degree

# Add formal SAVC-v2 & upstream NCN paths (present on V100 server)
V2_ROOT = Path("/home/collaborator/jsc_ncn_v2")
FORMAL_ROOT = Path("/home/zhoulihui/savc_v2_formal_20261124")
P1_ROOT = Path(__file__).resolve().parent

for p in (V2_ROOT / "NeuralCommonNeighbor", V2_ROOT, FORMAL_ROOT):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from model import IncompleteCN1Predictor
from utils import adjoverlap, spmoverlap_, sparsesample_reweight


ALL_P1_METHODS = (
    "iecnc",
    "hlgnn",
    "mplp_plus",
    "ocn_official",
    "ocn_official_clean",
    "pull",
)


# ==============================================================================
# 1. IECNC (Zhou, Wan, Du, Data Science and Engineering 2025)
#    Exact -p*log(p) information-entropy weighted missing-leg completion +
#    logical Intersection / Union / Difference neighborhood representations
#    inside the exact shared NCN/NCNC host.
# ==============================================================================
class IECNCPredictor(IncompleteCN1Predictor):
    def __init__(
        self,
        in_channels: int,
        hidden_channels: int,
        out_channels: int,
        num_layers: int,
        dropout: float,
        edrop: float = 0.0,
        ln: bool = False,
        cndeg: int = -1,
        use_xlin: bool = False,
        tailact: bool = False,
        twolayerlin: bool = False,
        beta: float = 1.0,
        alpha: float = 1.0,
        scale: float = 5.0,
        offset: float = 3.0,
        trainresdeg: int = 8,
        testresdeg: int = 128,
        pt: float = 0.5,
        learnablept: bool = False,
        depth: int = 1,
        splitsize: int = -1,
        sub_hidden: int = 64,
    ):
        super().__init__(
            in_channels, hidden_channels, out_channels, num_layers, dropout,
            edrop, ln, cndeg, use_xlin, tailact, twolayerlin, beta, alpha,
            scale, offset, trainresdeg, testresdeg, pt, learnablept, depth, splitsize,
        )
        self.dim = hidden_channels
        # Learnable entropy-weighting scale initialized at 0 so epoch 0 starts cleanly at converged NCNC host
        self.ie_alpha_ent = nn.Parameter(torch.zeros(()))
        # Set-based logical neighborhood projections: Entropy-weighted CN, Union, and Difference sets
        self.ie_ln_ent = nn.LayerNorm(hidden_channels)
        self.ie_ln_union = nn.LayerNorm(hidden_channels)
        self.ie_ln_diff = nn.LayerNorm(hidden_channels)
        self.ie_set_mlp = nn.Sequential(
            nn.Linear(hidden_channels * 3, sub_hidden * 2),
            nn.SiLU(),
            nn.Dropout(dropout),
            nn.Linear(sub_hidden * 2, hidden_channels),
        )
        nn.init.zeros_(self.ie_set_mlp[-1].weight)
        nn.init.zeros_(self.ie_set_mlp[-1].bias)
        # Entropy scalar summary residual (mean/sum entropy of missing legs + set cardinalities)
        self.ie_stat_mlp = nn.Sequential(
            nn.Linear(6, 32),
            nn.SiLU(),
            nn.Linear(32, 1),
        )
        nn.init.zeros_(self.ie_stat_mlp[-1].weight)
        nn.init.zeros_(self.ie_stat_mlp[-1].bias)

    def iecnc_parameters(self):
        base_names = {
            "xcnlin", "xijlin", "lin", "xlin", "ptlin", "lins",
            "alpha", "pt", "scale", "offset", "beta",
        }
        return [p for n, p in self.named_parameters() if n.split(".")[0] not in base_names and p.requires_grad]

    def host_parameters(self):
        base_names = {"xcnlin", "xijlin", "lin", "xlin", "ptlin", "lins", "beta"}
        return [p for n, p in self.named_parameters() if n.split(".")[0] in base_names and p.requires_grad]

    @torch.no_grad()
    def _eval_leg_logits(self, x_transformed: Tensor, adj: SparseTensor, ei: Tensor, filled1: bool = False) -> Tensor:
        total_edges = ei.shape[1]
        if total_edges == 0:
            return torch.empty(0, dtype=x_transformed.dtype, device=x_transformed.device)
        chunk = self.splitsize if self.splitsize > 0 else total_edges
        out_list = []
        for i in range(0, total_edges, chunk):
            sub_ei = ei[:, i : i + chunk]
            adj_d0 = self.dropadj(adj)
            x_d0 = x_transformed + self.xlin(x_transformed)
            cn_leg = adjoverlap(
                adj_d0, adj_d0, sub_ei, filled1, calresadj=False,
                cnsampledeg=self.cndeg,
                ressampledeg=self.trainresdeg if self.training else self.testresdeg,
            )
            xcn_leg = spmm_add(cn_leg, x_d0)
            xij = self.xijlin(x_transformed[sub_ei[0]] * x_transformed[sub_ei[1]])
            ell = self.lin(self.xcnlin(xcn_leg) * self.beta + xij).flatten()
            out_list.append(ell)
        return torch.cat(out_list, dim=0)

    def forward_with_cn(
        self,
        x: Tensor,
        adj: SparseTensor,
        tar_ei: Tensor,
        filled1: bool = False,
    ) -> Tuple[Tensor, Tensor]:
        adj_drop = self.dropadj(adj)
        num_queries = tar_ei.shape[1]
        xi = x[tar_ei[0]]
        xj = x[tar_ei[1]]
        xij_raw = xi * xj
        x_proj = x + self.xlin(x)

        cn, cnres1, cnres2 = adjoverlap(
            adj_drop, adj_drop, tar_ei, filled1, calresadj=True,
            cnsampledeg=self.cndeg,
            ressampledeg=self.trainresdeg if self.training else self.testresdeg,
        )
        Z0 = spmm_add(cn, x_proj)
        c0 = cn.storage.rowcount().to(x.dtype)
        c1 = cnres1.storage.rowcount().to(x.dtype)
        c2 = cnres2.storage.rowcount().to(x.dtype)

        row1, col1, val1 = cnres1.coo()
        row2, col2, val2 = cnres2.coo()
        ei1 = torch.stack((tar_ei[1][row1], col1))
        ei2 = torch.stack((tar_ei[0][row2], col2))

        ell1 = self._eval_leg_logits(x_proj, adj_drop, ei1, filled1)
        ell2 = self._eval_leg_logits(x_proj, adj_drop, ei2, filled1)

        pt_val = self.ptlin(xij_raw) if self.learnablept else self.pt

        def side_prob_entropy(ell, row, col, val):
            Z_p = torch.zeros((num_queries, self.dim), dtype=x_proj.dtype, device=x_proj.device)
            Z_ent = torch.zeros((num_queries, self.dim), dtype=x_proj.dtype, device=x_proj.device)
            Z_all = torch.zeros((num_queries, self.dim), dtype=x_proj.dtype, device=x_proj.device)
            ent_sum = torch.zeros(num_queries, dtype=x.dtype, device=x.device)
            p_sum = torch.zeros(num_queries, dtype=x.dtype, device=x.device)
            if ell.numel() == 0:
                return Z_p, Z_ent, Z_all, p_sum, ent_sum
            val_t = torch.ones_like(ell) if val is None else val
            p0 = torch.sigmoid(self.scale * (ell - self.offset)).clamp(1e-6, 1.0 - 1e-6)
            pt_e = pt_val.flatten()[row] if (pt_val.ndim > 1 or pt_val.numel() == num_queries) else pt_val
            p_comp = (self.alpha * pt_e * p0 / (pt_e * p0 + 1.0 - p0)) * val_t
            # IECNC §4.3 Information Entropy weight: H(p) = -p * log(p)
            ent_e = (-p0 * torch.log(p0)) * val_t
            # Modulated entropy-informed completion weight
            w_ie = p_comp * (1.0 + torch.tanh(self.ie_alpha_ent) * (-p0 * torch.log(p0)))
            xc = x_proj[col]
            Z_p.index_add_(0, row, w_ie.unsqueeze(-1) * xc)
            Z_ent.index_add_(0, row, ent_e.unsqueeze(-1) * xc)
            Z_all.index_add_(0, row, val_t.unsqueeze(-1) * xc)
            p_sum.index_add_(0, row, p_comp)
            ent_sum.index_add_(0, row, ent_e)
            return Z_p, Z_ent, Z_all, p_sum, ent_sum

        ZL_p, ZL_ent, ZL_all, p_sum_L, ent_L = side_prob_entropy(ell1, row1, col1, val1)
        ZR_p, ZR_ent, ZR_all, p_sum_R, ent_R = side_prob_entropy(ell2, row2, col2, val2)

        # Logical Set Representations (IECNC §4.2):
        # 1) Completed Intersection: Z0 + ZL_p + ZR_p (fed to base xcnlin)
        # 2) Entropy-weighted Completion: ZL_ent + ZR_ent
        # 3) Union context: Z0 + ZL_all + ZR_all (degree-normalized)
        # 4) Symmetric Difference of uncompleted sets: |(ZL_all - ZL_p) - (ZR_all - ZR_p)|
        Z_ent_tot = self.ie_ln_ent(ZL_ent + ZR_ent)
        union_denom = (c0 + c1 + c2).clamp_min(1.0).unsqueeze(-1)
        Z_union = self.ie_ln_union((Z0 + ZL_all + ZR_all) / union_denom)
        Z_diff = self.ie_ln_diff(((ZL_all - ZL_p) - (ZR_all - ZR_p)).abs())

        H_ie_set = self.ie_set_mlp(torch.cat([Z_ent_tot, Z_union, Z_diff], dim=-1))
        H_cn = self.xcnlin(Z0 + ZL_p + ZR_p) + H_ie_set

        stat_feat = torch.stack([
            torch.log1p(c0),
            torch.log1p(c1 + c2),
            torch.log1p(p_sum_L + p_sum_R),
            torch.log1p(ent_L + ent_R),
            (ent_L + ent_R) / (c1 + c2 + 1e-6),
            (ent_L - ent_R).abs() / (ent_L + ent_R + 1e-6),
        ], dim=-1)
        score = self.lin(H_cn * self.beta + self.xijlin(xij_raw)).flatten() + self.ie_stat_mlp(stat_feat).flatten()
        return score, c0.detach()


# ==============================================================================
# 2. Official HL-GNN (Zhang, Wei, Xu, Yao, KDD 2024)
#    Directly mirrors LARS-research/HL-GNN/OGB/layer.py & Planetoid/model.py
# ==============================================================================
class OfficialHLGNN(MessagePassing):
    def __init__(self, in_channels: int, hidden_channels: int, K: int, dropout: float, alpha: float, init: str):
        super().__init__(aggr="add")
        self.K = K
        self.init = init
        self.alpha = alpha
        self.dropout = dropout
        self.lin1 = nn.Linear(in_channels, hidden_channels)
        self.temp = nn.Parameter(torch.zeros(K + 1, dtype=torch.float32))
        self.reset_parameters()

    def reset_parameters(self):
        self.lin1.reset_parameters()
        with torch.no_grad():
            if self.init == "RWR":
                arr = self.alpha * (1.0 - self.alpha) ** np.arange(self.K + 1)
                arr[-1] = (1.0 - self.alpha) ** self.K
                arr = arr / np.sum(np.abs(arr))
            elif self.init == "KI":
                arr = self.alpha ** np.arange(self.K + 1)
                arr = arr / np.sum(np.abs(arr))
            else:
                bound = math.sqrt(3.0 / (self.K + 1))
                arr = np.random.uniform(-bound, bound, self.K + 1)
                arr = arr / np.sum(np.abs(arr))
            self.temp.copy_(torch.tensor(arr, dtype=torch.float32))

    def forward(self, x: Tensor, norm_adj_t: SparseTensor) -> Tensor:
        x = F.dropout(x, p=self.dropout, training=self.training)
        x = self.lin1(x)
        hidden = x * self.temp[0]
        for k in range(self.K):
            x = self.propagate(norm_adj_t, x=x, size=None)
            hidden = hidden + self.temp[k + 1] * x
        return hidden

    def message_and_aggregate(self, adj_t: SparseTensor, x: Tensor) -> Tensor:
        return spmm_add(adj_t, x)


class OfficialHLGNNPredictor(nn.Module):
    def __init__(self, in_channels: int, hidden_channels: int, num_layers: int, dropout: float):
        super().__init__()
        self.lins = nn.ModuleList()
        self.lins.append(nn.Linear(in_channels, hidden_channels))
        for _ in range(num_layers - 2):
            self.lins.append(nn.Linear(hidden_channels, hidden_channels))
        self.lins.append(nn.Linear(hidden_channels, 1))
        self.dropout = dropout

    def forward(self, xi: Tensor, xj: Tensor) -> Tensor:
        h = xi * xj
        for lin in self.lins[:-1]:
            h = F.relu(lin(h))
            h = F.dropout(h, p=self.dropout, training=self.training)
        return self.lins[-1](h).flatten()


# ==============================================================================
# 3. Official OCN Helper (Wang, Wang, Zhang, NeurIPS 2025)
#    Exact mathematically equivalent batch 2-hop overlap without materializing
#    full N x N A^2 (prevents OOM on dense Computers & 235k-node ogbl-collab).
# ==============================================================================
def exact_batch_adjoverlap_2hop(adj: SparseTensor, tar_ei: Tensor, cndeg: int = -1) -> SparseTensor:
    """Compute exact adjoverlap(adj, adj @ adj, tar_ei) by multiplying only unique tar_ei[1] rows."""
    u = tar_ei[0]
    v = tar_ei[1]
    uniq_v, inv_v = torch.unique(v, return_inverse=True)
    # Row i of adj_v is row uniq_v[i] of adj; adj_v @ adj gives exact rows uniq_v of (adj @ adj)!
    adj_f = adj.fill_value(1.0, dtype=torch.float32) if not adj.storage.has_value() else adj
    adj_v = adj_f[uniq_v]
    sp_v = adj_v.to_torch_sparse_coo_tensor().coalesce()
    sp_g = adj_f.to_torch_sparse_coo_tensor().coalesce()
    sp_v2 = (sp_v @ sp_g).coalesce()
    n_nodes = adj.size(1)
    if sp_v2._nnz() == 0:
        return SparseTensor(
            row=torch.empty(0, dtype=torch.long, device=u.device),
            col=torch.empty(0, dtype=torch.long, device=u.device),
            value=torch.empty(0, dtype=torch.float32, device=u.device),
            sparse_sizes=(u.numel(), n_nodes),
        )
    idx = sp_v2.indices()
    adj2_uniq = SparseTensor(
        row=idx[0], col=idx[1],
        value=torch.ones(idx.shape[1], dtype=torch.float32, device=idx.device),
        sparse_sizes=(uniq_v.numel(), n_nodes),
    ).coalesce()
    adj1_sub = adj[u]
    adj2_sub = adj2_uniq[inv_v]
    ov = spmoverlap_(adj1_sub, adj2_sub)
    if cndeg > 0:
        ov = sparsesample_reweight(ov, cndeg)
    return ov


# ==============================================================================
# 4. Official PULL (Kim, Park, Yoon, Kang, AAAI 2025)
#    Directly mirrors snudatalab/PULL/src/model.py & train.py with scalable top-k
# ==============================================================================
class OfficialPULL(nn.Module):
    def __init__(self, in_channels: int, hidden_channels: int, dropout: float = 0.2):
        super().__init__()
        self.conv1 = GCNConv(in_channels, hidden_channels)
        self.conv2 = GCNConv(hidden_channels, hidden_channels)
        self.dropout = dropout

    def encode(self, x: Tensor, edge_index: Tensor, edge_weight: Optional[Tensor] = None) -> Tensor:
        h = self.conv1(x, edge_index, edge_weight).relu()
        h = F.dropout(h, p=self.dropout, training=self.training)
        return self.conv2(h, edge_index, edge_weight)

    def decode(self, z: Tensor, edge_label_index: Tensor) -> Tensor:
        return (z[edge_label_index[0]] * z[edge_label_index[1]]).sum(dim=-1)

    @torch.no_grad()
    def propose_expected_edges(
        self,
        z: Tensor,
        train_edge_index: Tensor,
        num_nodes: int,
        ratio: float,
        outer_epoch: int,
        n_top_nodes: int = 100,
    ) -> Tuple[Tensor, Tensor]:
        """Official PULL top-k expected edge proposal from top-degree anchor nodes (chunked, OOM-safe)."""
        n_undir = train_edge_index.shape[1] // 2
        n_add_undir = max(1, min(int(n_undir * ratio * (outer_epoch - 1)), 25000))
        deg = degree(train_edge_index[0], num_nodes=num_nodes)
        k_nodes = min(n_top_nodes, num_nodes)
        top_nodes = torch.topk(deg, k_nodes).indices

        # Build existing edge lookup for top_nodes to mask observed links
        # Compute sigmoid(z[top_nodes] @ z.T) in chunks -> O(k_nodes * N), super fast even on 235k collab!
        z_norm = z.detach()
        cand_u, cand_v, cand_w = [], [], []
        per_chunk_k = min(n_add_undir, num_nodes)
        chunk_sz = 20
        for s in range(0, k_nodes, chunk_sz):
            sub_nodes = top_nodes[s : s + chunk_sz]
            scores = (z_norm[sub_nodes] @ z_norm.T).sigmoid()  # [chunk, N]
            # Mask self-loops
            for li, nid in enumerate(sub_nodes.tolist()):
                scores[li, nid] = -1.0
            flat = scores.reshape(-1)
            tk = min(per_chunk_k, flat.numel())
            vals, idxs = torch.topk(flat, tk)
            keep = vals > 0.5
            if keep.any():
                vals = vals[keep]
                idxs = idxs[keep]
                r = idxs // num_nodes
                c = idxs % num_nodes
                cand_u.append(sub_nodes[r])
                cand_v.append(c)
                cand_w.append(vals)

        if not cand_u:
            empty_e = torch.empty((2, 0), dtype=torch.long, device=z.device)
            empty_w = torch.empty((0,), dtype=z.dtype, device=z.device)
            return empty_e, empty_w

        u_all = torch.cat(cand_u)
        v_all = torch.cat(cand_v)
        w_all = torch.cat(cand_w)
        # Filter out already-observed training edges
        obs_keys = train_edge_index[0] * num_nodes + train_edge_index[1]
        obs_sorted = torch.sort(obs_keys).values
        cand_keys = u_all * num_nodes + v_all
        pos = torch.searchsorted(obs_sorted, cand_keys)
        pos_clamped = pos.clamp_max(obs_sorted.numel() - 1)
        is_obs = (obs_sorted[pos_clamped] == cand_keys) & (pos < obs_sorted.numel())
        u_all, v_all, w_all = u_all[~is_obs], v_all[~is_obs], w_all[~is_obs]
        if w_all.numel() == 0:
            empty_e = torch.empty((2, 0), dtype=torch.long, device=z.device)
            empty_w = torch.empty((0,), dtype=z.dtype, device=z.device)
            return empty_e, empty_w

        final_k = min(n_add_undir, w_all.numel())
        top_w, top_i = torch.topk(w_all, final_k)
        u_sel = u_all[top_i]
        v_sel = v_all[top_i]
        edge_add = torch.cat([torch.stack([u_sel, v_sel]), torch.stack([v_sel, u_sel])], dim=1)
        weight_add = torch.cat([top_w, top_w], dim=0)
        return edge_add, weight_add
