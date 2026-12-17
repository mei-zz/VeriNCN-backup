"""Unified P1-2 through P1-5 model extensions, cumulative ablations, SALC/TVD sub-item ablations,
continuous tau_anc parameterization, and cross-encoder backbones (GCN / GraphSAGE / GAT).

Designed to run identically on both the V100 server and Google Colab A100.
Strictly validation-only (test=False).
"""
import math
import sys
from pathlib import Path
from typing import Dict, Any, Iterable, Optional, Tuple

import numpy as np
import torch
from torch import nn, Tensor
from torch.nn import functional as F
from torch_geometric.nn import GCNConv, SAGEConv, GATConv

import compat_sparse
USING_COMPAT_SPARSE = compat_sparse.install_compat_shims(force=False)
from torch_sparse import SparseTensor
from torch_sparse.matmul import spmm_add
import utils as _ncn_utils
if USING_COMPAT_SPARSE:
    _ncn_utils.adjoverlap = compat_sparse.adjoverlap
    _ncn_utils.sparsesample_reweight = compat_sparse.sparsesample_reweight
from utils import adjoverlap

from savc_v2_model import SAVCv2Predictor, ALL_METHODS as BASE_METHODS

try:
    from data_loader_9ds import ALL_9_DATASETS, DATASET_CFG, seed_all
except Exception:
    import random

    ALL_9_DATASETS = (
        "Cora", "Citeseer", "Pubmed", "Amazon_Photo", "Amazon_Computers",
        "Coauthor_CS", "ogbl_collab", "Chameleon", "Actor",
    )
    DATASET_CFG = {
        "Cora": dict(category="standard_citation", homophily=0.81, dim=256, sub_hidden=64, xdp=0.7, tdp=0.3, gnndp=0.05, preedp=0.4, predp=0.05, pt=0.75, alpha=1.0, scale=4.3, offset=2.8, gnnlr=0.0043, prelr=0.0024, batch=1152, max_batches=32, host_epochs=100, finetune_epochs=25, cndeg=-1, trainresdeg=-1, testresdeg=-1, splitsize=8192, twolayerlin=False, primary_metric="hits100"),
        "Citeseer": dict(category="standard_citation", homophily=0.74, dim=256, sub_hidden=64, xdp=0.4, tdp=0.0, gnndp=0.75, preedp=0.0, predp=0.55, pt=0.75, alpha=0.4, scale=6.5, offset=4.4, gnnlr=0.0085, prelr=0.0078, batch=384, max_batches=32, host_epochs=100, finetune_epochs=25, cndeg=-1, trainresdeg=-1, testresdeg=-1, splitsize=8192, twolayerlin=True, primary_metric="hits100"),
        "Pubmed": dict(category="standard_citation", homophily=0.80, dim=256, sub_hidden=64, xdp=0.3, tdp=0.0, gnndp=0.1, preedp=0.0, predp=0.05, pt=0.5, alpha=0.3, scale=5.3, offset=0.5, gnnlr=0.0097, prelr=0.002, batch=2048, max_batches=32, host_epochs=100, finetune_epochs=25, cndeg=-1, trainresdeg=-1, testresdeg=-1, splitsize=8192, twolayerlin=False, primary_metric="hits100"),
        "Amazon_Photo": dict(category="standard_copurchase", homophily=0.83, dim=128, sub_hidden=48, xdp=0.3, tdp=0.0, gnndp=0.1, preedp=0.1, predp=0.1, pt=0.5, alpha=0.5, scale=4.5, offset=2.5, gnnlr=0.004, prelr=0.002, batch=4096, max_batches=16, host_epochs=50, finetune_epochs=20, cndeg=32, trainresdeg=16, testresdeg=32, splitsize=16384, twolayerlin=False, primary_metric="hits100"),
        "Amazon_Computers": dict(category="standard_copurchase", homophily=0.78, dim=128, sub_hidden=48, xdp=0.3, tdp=0.0, gnndp=0.1, preedp=0.1, predp=0.1, pt=0.5, alpha=0.5, scale=4.5, offset=2.5, gnnlr=0.004, prelr=0.002, batch=4096, max_batches=16, host_epochs=50, finetune_epochs=20, cndeg=32, trainresdeg=16, testresdeg=32, splitsize=16384, twolayerlin=False, primary_metric="hits100"),
        "Coauthor_CS": dict(category="standard_coauthor", homophily=0.81, dim=128, sub_hidden=48, xdp=0.4, tdp=0.0, gnndp=0.1, preedp=0.1, predp=0.1, pt=0.5, alpha=0.5, scale=4.5, offset=2.5, gnnlr=0.004, prelr=0.002, batch=4096, max_batches=16, host_epochs=50, finetune_epochs=20, cndeg=32, trainresdeg=16, testresdeg=32, splitsize=16384, twolayerlin=False, primary_metric="hits100"),
        "ogbl_collab": dict(category="standard_ogb_large", homophily=0.82, dim=64, sub_hidden=32, xdp=0.25, tdp=0.05, gnndp=0.1, preedp=0.25, predp=0.3, pt=0.1, alpha=1.05, scale=2.5, offset=6.0, gnnlr=0.0082, prelr=0.0037, batch=8192, max_batches=16, host_epochs=40, finetune_epochs=20, cndeg=32, trainresdeg=16, testresdeg=32, splitsize=32768, twolayerlin=False, primary_metric="hits50"),
        "Chameleon": dict(category="heterophilic_expansion", homophily=0.23, dim=128, sub_hidden=48, xdp=0.3, tdp=0.0, gnndp=0.2, preedp=0.1, predp=0.2, pt=0.5, alpha=0.5, scale=4.5, offset=2.5, gnnlr=0.004, prelr=0.002, batch=2048, max_batches=14, host_epochs=60, finetune_epochs=25, cndeg=32, trainresdeg=16, testresdeg=32, splitsize=16384, twolayerlin=True, primary_metric="hits100"),
        "Actor": dict(category="heterophilic_expansion", homophily=0.22, dim=128, sub_hidden=48, xdp=0.3, tdp=0.0, gnndp=0.2, preedp=0.1, predp=0.2, pt=0.5, alpha=0.5, scale=4.5, offset=2.5, gnnlr=0.004, prelr=0.002, batch=2048, max_batches=12, host_epochs=60, finetune_epochs=25, cndeg=32, trainresdeg=16, testresdeg=32, splitsize=16384, twolayerlin=True, primary_metric="hits100"),
    }

    def seed_all(seed: int):
        random.seed(seed)
        np.random.seed(seed)
        torch.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)


P1_EXTRA_MODES = (
    # P1-2a: True pure-capacity control (no phi 3-hop anchor residual s_regime)
    "pure_ctrl_mlp",
    # P1-2b: Cumulative ablation ladder (all mu=0.0 pure BCE so architecture increments decouple from margin loss)
    "ladder_salc_tvd",
    "ladder_salc_tvd_vetu",
    "ladder_verincn_h_bce",  # also serves P1-5a (mu=0.0 for VeriNCN-H)
    "ladder_verincn_bce",    # also serves P1-5a (mu=0.0 for VeriNCN)
    # P1-2c: SALC / TVD internal sub-item leave-one-out breakdown (starting from savc_v2_full with mu=0.08)
    "sub_no_3hop_anc",
    "sub_no_loo_debias",
    "sub_no_hub_pen",
    "sub_no_soft_cap",
    "sub_no_tvd_cons",
    "sub_no_tvd_asym",
    "sub_no_tvd_ln",
)

ALL_P1_METHODS = tuple(list(BASE_METHODS) + list(P1_EXTRA_MODES))


def sparse_dropadj(adj: SparseTensor, dp: float, training: bool) -> SparseTensor:
    if dp < 1e-6 or not training:
        return adj
    row, col, val = adj.coo()
    mask = torch.rand_like(col, dtype=torch.float) > dp
    n_row, n_col = adj.size(0), adj.size(1)
    nr, nc = row[mask], col[mask]
    nv = (val[mask] * (1.0 / (1.0 - dp))) if val is not None else torch.full(
        (nr.numel(),), 1.0 / (1.0 - dp), dtype=torch.float32, device=nr.device
    )
    return SparseTensor(row=nr, col=nc, value=nv, sparse_sizes=(n_row, n_col))


class BackboneEncoder(nn.Module):
    """Unified cross-backbone node encoder supporting GCN (existing PureGCN), GraphSAGE, and GAT."""

    def __init__(
        self,
        in_channels: int,
        hidden_channels: int,
        backbone: str = "sage",
        dropout: float = 0.1,
        xdropout: float = 0.3,
        taildropout: float = 0.0,
        num_layers: int = 2,
    ):
        super().__init__()
        assert backbone in ("sage", "gat"), f"Unsupported BackboneEncoder type: {backbone}"
        self.backbone = backbone
        self.in_drop = nn.Dropout(xdropout)
        self.tail_drop = nn.Dropout(taildropout)
        self.convs = nn.ModuleList()
        self.lns = nn.ModuleList()
        self.act = nn.ELU() if backbone == "gat" else nn.ReLU()
        self.drop = nn.Dropout(dropout)
        self.jkparams = nn.Parameter(torch.randn(num_layers))

        for layer_idx in range(num_layers):
            in_d = in_channels if layer_idx == 0 else hidden_channels
            if backbone == "sage":
                self.convs.append(SAGEConv(in_d, hidden_channels, normalize=True))
            else:
                heads = 4
                assert hidden_channels % heads == 0
                self.convs.append(
                    GATConv(
                        in_d,
                        hidden_channels // heads,
                        heads=heads,
                        concat=True,
                        add_self_loops=True,
                        dropout=min(0.2, dropout),
                    )
                )
            self.lns.append(nn.LayerNorm(hidden_channels))

    def forward(self, x: Tensor, adj_t: SparseTensor) -> Tensor:
        h = self.in_drop(x)
        row, col, _ = adj_t.coo()
        edge_index = torch.stack([row, col], dim=0)
        jks = []
        for idx, (conv, ln) in enumerate(zip(self.convs, self.lns)):
            h_next = conv(h, edge_index)
            h_next = ln(h_next)
            if idx < len(self.convs) - 1:
                h_next = self.act(self.drop(h_next))
            if h_next.shape == h.shape:
                h = h + h_next
            else:
                h = h_next
            jks.append(h)
        w = torch.softmax(self.jkparams, dim=0).view(-1, 1, 1)
        out = torch.sum(torch.stack(jks, dim=0) * w, dim=0)
        return self.tail_drop(out)


class ExtendedSAVCv2Predictor(SAVCv2Predictor):
    """Extends SAVCv2Predictor cleanly without modifying formal SAVC-v2 behavior."""

    def __init__(self, *args, mode: str = "savc_v2_full", anc_prior: float = 0.25, **kwargs):
        # Pass valid base mode to super().__init__, then configure exact flags cleanly
        assert mode in ALL_P1_METHODS, f"Unknown P1 mode: {mode}"
        base_init_mode = mode if mode in BASE_METHODS else "savc_v2_full"
        super().__init__(*args, mode=base_init_mode, **kwargs)

        self.ext_mode = mode
        self.anc_prior = float(anc_prior)

        # Fine-grained toggles for P1-2 ablations
        self.disable_phi_in_ctrl = False
        self.disable_3hop_anchor = False
        self.disable_loo_debias = False
        self.disable_hub_pen = False
        self.disable_soft_cap = False
        self.disable_tvd_cons = False
        self.disable_tvd_asym = False
        self.disable_tvd_ln = False

        if mode == "pure_ctrl_mlp":
            self.use_salc = False
            self.use_tvd = False
            self.use_vetu = False
            self.use_ravd = False
            self.use_anc_split = False
            self.use_ctrl_mlp = True
            self.disable_phi_in_ctrl = True
        elif mode == "ladder_salc_tvd":
            self.use_salc = True
            self.use_tvd = True
            self.use_vetu = False
            self.use_ravd = False
            self.use_anc_split = False
        elif mode == "ladder_salc_tvd_vetu":
            self.use_salc = True
            self.use_tvd = True
            self.use_vetu = True
            self.use_ravd = False
            self.use_anc_split = False
        elif mode == "ladder_verincn_h_bce":
            self.use_salc = True
            self.use_tvd = True
            self.use_vetu = True
            self.use_ravd = True
            self.use_anc_split = False
        elif mode == "ladder_verincn_bce":
            self.use_salc = True
            self.use_tvd = True
            self.use_vetu = True
            self.use_ravd = True
            self.use_anc_split = True
        elif mode == "sub_no_3hop_anc":
            self.use_anc_split = False
            self.disable_3hop_anchor = True
        elif mode == "sub_no_loo_debias":
            self.disable_loo_debias = True
        elif mode == "sub_no_hub_pen":
            self.disable_hub_pen = True
        elif mode == "sub_no_soft_cap":
            self.disable_soft_cap = True
        elif mode == "sub_no_tvd_cons":
            self.disable_tvd_cons = True
        elif mode == "sub_no_tvd_asym":
            self.disable_tvd_asym = True
        elif mode == "sub_no_tvd_ln":
            self.disable_tvd_ln = True

    def _calibrate_side_legs_v2(
        self,
        ell: Tensor,
        c_3hop: Tensor,
        cos_leg: Tensor,
        row: Tensor,
        scale_val: Tensor,
        pt_val: Tensor,
        num_queries: int,
    ) -> Tuple[Tensor, Tensor, Tensor, Tensor, Tensor, Tensor, Tensor]:
        device = ell.device
        dtype = ell.dtype
        if ell.numel() == 0:
            z = torch.zeros(num_queries, dtype=dtype, device=device)
            return ell, ell, ell, z, z, z, z

        ones = torch.ones_like(ell)
        count_q = torch.zeros(num_queries, dtype=dtype, device=device).index_add_(0, row, ones)
        if self.disable_3hop_anchor:
            c_3hop_eff = torch.zeros_like(c_3hop)
        else:
            c_3hop_eff = c_3hop

        a_e = 1.0 - torch.exp(-c_3hop_eff)
        anchored_flag = (c_3hop_eff > 0).to(dtype)
        anchored_q = torch.zeros(num_queries, dtype=dtype, device=device).index_add_(0, row, anchored_flag)

        if self.use_salc:
            cnt_per_edge = count_q[row]
            if self.disable_loo_debias:
                rel_ell = torch.zeros_like(ell)
                rel_cos = torch.zeros_like(cos_leg)
            else:
                sum_ell_q = torch.zeros(num_queries, dtype=dtype, device=device).index_add_(0, row, ell)
                loo_mean_ell = torch.where(
                    cnt_per_edge > 1.5,
                    (sum_ell_q[row] - ell) / (cnt_per_edge - 1.0).clamp_min(1.0),
                    ell,
                )
                rel_ell = torch.tanh(ell - loo_mean_ell)

                sum_cos_q = torch.zeros(num_queries, dtype=dtype, device=device).index_add_(0, row, cos_leg)
                loo_mean_cos = torch.where(
                    cnt_per_edge > 1.5,
                    (sum_cos_q[row] - cos_leg) / (cnt_per_edge - 1.0).clamp_min(1.0),
                    cos_leg,
                )
                rel_cos = cos_leg - loo_mean_cos

            f_topo = torch.log1p(c_3hop_eff)
            f_unanc = (1.0 - a_e) * torch.log1p(cnt_per_edge)

            topo_boost = (
                torch.zeros((), dtype=dtype, device=device)
                if self.disable_3hop_anchor
                else (F.softplus(self.salc_gamma_topo) - math.log(2.0))
            )
            hub_pen = (
                torch.zeros((), dtype=dtype, device=device)
                if self.disable_hub_pen
                else F.relu(F.softplus(self.salc_gamma_hub) - math.log(2.0))
            )

            ell_cal = (
                ell
                + topo_boost * f_topo
                + self.salc_gamma_rel * rel_ell
                + self.salc_gamma_cos * (1.0 - a_e) * rel_cos
                - hub_pen * f_unanc
            )
        else:
            ell_cal = ell

        p0 = torch.sigmoid(self.scale * (ell_cal - self.offset))
        pt_e = pt_val.flatten()[row] if (pt_val.ndim > 1 or pt_val.numel() == num_queries) else pt_val
        p_raw = (self.alpha * pt_e * p0 / (pt_e * p0 + 1.0 - p0)) * scale_val

        raw_mass_q = torch.zeros(num_queries, dtype=dtype, device=device).index_add_(0, row, p_raw)
        if self.use_salc and not self.disable_soft_cap:
            bmax = torch.exp(self.salc_log_bmax).clamp(min=0.25, max=20.0)
            cap_rate = F.relu(F.softplus(self.salc_gamma_cap) - math.log(2.0))
            over_ratio = F.relu(raw_mass_q / bmax - 1.0)
            denom_q = (1.0 + cap_rate * over_ratio).clamp_min(0.2)
            p_cal = p_raw / denom_q[row]
        else:
            p_cal = p_raw

        p_anc = p_cal * a_e
        p_unanc = p_cal * (1.0 - a_e)
        mass_q = torch.zeros(num_queries, dtype=dtype, device=device).index_add_(0, row, p_cal)
        mass_anc_q = torch.zeros(num_queries, dtype=dtype, device=device).index_add_(0, row, p_anc)
        return p_cal, p_anc, p_unanc, mass_q, mass_anc_q, count_q, anchored_q

    def forward_with_diagnostics(
        self,
        x: Tensor,
        adj: SparseTensor,
        tar_ei: Tensor,
        filled1: bool = False,
        depth: Optional[int] = None,
    ) -> Tuple[Tensor, Dict[str, Tensor]]:
        # Fast path when no custom override is needed beyond exact base mode and default anc_prior
        if (
            self.ext_mode in BASE_METHODS
            and abs(self.anc_prior - 0.25) < 1e-9
            and not any([
                self.disable_phi_in_ctrl,
                self.disable_3hop_anchor,
                self.disable_loo_debias,
                self.disable_hub_pen,
                self.disable_soft_cap,
                self.disable_tvd_cons,
                self.disable_tvd_asym,
                self.disable_tvd_ln,
            ])
        ):
            return super().forward_with_diagnostics(x, adj, tar_ei, filled1, depth)

        if depth is None:
            depth = self.depth
        adj_drop = self.dropadj(adj)
        num_queries = tar_ei.shape[1]
        xi = x[tar_ei[0]]
        xj = x[tar_ei[1]]
        xij_raw = xi * xj
        x_proj = x + self.xlin(x)

        if depth > 0.5:
            cn, cnres1, cnres2 = adjoverlap(
                adj_drop,
                adj_drop,
                tar_ei,
                filled1,
                calresadj=True,
                cnsampledeg=self.cndeg,
                ressampledeg=self.trainresdeg if self.training else self.testresdeg,
            )
        else:
            cn = adjoverlap(
                adj_drop,
                adj_drop,
                tar_ei,
                filled1,
                calresadj=False,
                cnsampledeg=self.cndeg,
                ressampledeg=self.trainresdeg if self.training else self.testresdeg,
            )
            cnres1, cnres2 = None, None

        Z0 = spmm_add(cn, x_proj)
        c0_count = cn.storage.rowcount().to(x.dtype)

        if depth > 0.5:
            row1, col1, val1 = cnres1.coo()
            row2, col2, val2 = cnres2.coo()
            ei1 = torch.stack((tar_ei[1][row1], col1))
            ei2 = torch.stack((tar_ei[0][row2], col2))

            ell1, c3_1, cos1 = self._eval_missing_legs_depth0(x_proj, adj_drop, ei1, filled1)
            ell2, c3_2, cos2 = self._eval_missing_legs_depth0(x_proj, adj_drop, ei2, filled1)

            pt_val = self.ptlin(xij_raw) if self.learnablept else self.pt
            val1_t = torch.ones_like(ell1) if val1 is None else val1
            val2_t = torch.ones_like(ell2) if val2 is None else val2

            p1, p1_anc, _, mass_L, mass_anc_L, cnt_L, anc_L = self._calibrate_side_legs_v2(
                ell1, c3_1, cos1, row1, val1_t, pt_val, num_queries
            )
            p2, p2_anc, _, mass_R, mass_anc_R, cnt_R, anc_R = self._calibrate_side_legs_v2(
                ell2, c3_2, cos2, row2, val2_t, pt_val, num_queries
            )

            p1_unanc = p1 - p1_anc
            p2_unanc = p2 - p2_anc

            ZL_anc = torch.zeros((num_queries, self.dim), dtype=x_proj.dtype, device=x_proj.device)
            ZR_anc = torch.zeros((num_queries, self.dim), dtype=x_proj.dtype, device=x_proj.device)
            ZL_unanc = torch.zeros((num_queries, self.dim), dtype=x_proj.dtype, device=x_proj.device)
            ZR_unanc = torch.zeros((num_queries, self.dim), dtype=x_proj.dtype, device=x_proj.device)

            if row1.numel() > 0:
                x_c1 = x_proj[col1]
                ZL_anc.index_add_(0, row1, p1_anc.unsqueeze(-1) * x_c1)
                ZL_unanc.index_add_(0, row1, p1_unanc.unsqueeze(-1) * x_c1)
            if row2.numel() > 0:
                x_c2 = x_proj[col2]
                ZR_anc.index_add_(0, row2, p2_anc.unsqueeze(-1) * x_c2)
                ZR_unanc.index_add_(0, row2, p2_unanc.unsqueeze(-1) * x_c2)

            if self.use_anc_split and self.use_salc and not self.disable_3hop_anchor:
                unanc_scale = 1.0 - 0.5 * torch.tanh(F.relu(self.salc_gamma_damp))
            else:
                unanc_scale = 1.0

            ZL = ZL_anc + unanc_scale * ZL_unanc
            ZR = ZR_anc + unanc_scale * ZR_unanc
        else:
            ZL = torch.zeros_like(Z0)
            ZR = torch.zeros_like(Z0)
            ZL_anc = torch.zeros_like(Z0)
            ZR_anc = torch.zeros_like(Z0)
            mass_L = torch.zeros(num_queries, dtype=x.dtype, device=x.device)
            mass_R = torch.zeros(num_queries, dtype=x.dtype, device=x.device)
            mass_anc_L = torch.zeros(num_queries, dtype=x.dtype, device=x.device)
            mass_anc_R = torch.zeros(num_queries, dtype=x.dtype, device=x.device)
            cnt_L = torch.zeros(num_queries, dtype=x.dtype, device=x.device)
            cnt_R = torch.zeros(num_queries, dtype=x.dtype, device=x.device)
            anc_L = torch.zeros(num_queries, dtype=x.dtype, device=x.device)
            anc_R = torch.zeros(num_queries, dtype=x.dtype, device=x.device)

        ZR_pair = ZR
        ZR_anc_pair = ZR_anc
        mass_R_pair = mass_R
        mass_anc_R_pair = mass_anc_R
        Z_add = ZL + ZR

        norm_ZL = torch.sqrt(ZL.square().sum(dim=-1) + 1e-8)
        norm_ZR = torch.sqrt(ZR_pair.square().sum(dim=-1) + 1e-8)
        cos_LR = (ZL * ZR_pair).sum(dim=-1) / (norm_ZL * norm_ZR + 1e-6)

        eps = 1e-6
        m_sum = mass_L + mass_R_pair
        m_anc_sum = mass_anc_L + mass_anc_R_pair
        m_diff = (mass_L - mass_R_pair).abs()
        m_geom = 2.0 * (torch.sqrt((mass_L * mass_R_pair).clamp_min(0.0) + 1e-8) - 1e-4)
        k_sum = cnt_L + cnt_R
        a_sum = anc_L + anc_R
        anc_ratio = a_sum / (k_sum + eps)

        if self.use_anc_split and not self.disable_3hop_anchor:
            anc_verify_factor = (self.anc_prior + m_anc_sum) / (self.anc_prior + m_sum)
        else:
            anc_verify_factor = torch.ones_like(m_sum)
        w_bridge = torch.tanh(mass_L) * torch.tanh(mass_R_pair) * anc_verify_factor

        phi = torch.stack(
            [
                (c0_count == 0).to(x.dtype),
                torch.log1p(c0_count),
                torch.log1p(m_anc_sum),
                -m_diff / (m_sum + eps),
                m_geom / (m_sum + eps),
                torch.log1p(a_sum),
                anc_ratio,
                cos_LR * w_bridge,
            ],
            dim=-1,
        )

        if self.use_ravd:
            raw_gates = self.ravd_gate_out(F.silu(self.ravd_gate_in(phi)))
            g_add = 1.0 + 0.5 * torch.tanh(raw_gates[:, 0:1])
            g_cons = 1.0 + torch.tanh(raw_gates[:, 1:2])
            g_asym = 1.0 + torch.tanh(raw_gates[:, 2:3])
            s_regime = self.ravd_res_out(F.silu(self.ravd_res_in(phi))).flatten()
        else:
            g_add = torch.ones((num_queries, 1), dtype=x.dtype, device=x.device)
            g_cons = torch.ones((num_queries, 1), dtype=x.dtype, device=x.device)
            g_asym = torch.ones((num_queries, 1), dtype=x.dtype, device=x.device)
            s_regime = torch.zeros(num_queries, dtype=x.dtype, device=x.device)

        if self.use_tvd:
            if self.disable_tvd_ln:
                zL_n, zR_n = ZL, ZR_pair
                zL_an, zR_an = ZL_anc, ZR_anc_pair
            else:
                zL_n, zR_n = self.tvd_ln(ZL), self.tvd_ln(ZR_pair)
                zL_an, zR_an = self.tvd_anc_ln(ZL_anc), self.tvd_anc_ln(ZR_anc_pair)

            Z_cons_base = zL_n * zR_n * w_bridge.unsqueeze(-1)
            if self.use_anc_split and not self.disable_3hop_anchor:
                anc_gate = torch.tanh(m_anc_sum).unsqueeze(-1)
                Z_cons = Z_cons_base + 0.5 * (zL_an * zR_an * anc_gate)
            else:
                Z_cons = Z_cons_base
            Z_asym = (ZL - ZR_pair).abs()
            h_cons = torch.zeros_like(Z0) if self.disable_tvd_cons else self.tvd_cons_out(F.silu(self.tvd_cons_in(Z_cons)))
            h_asym = torch.zeros_like(Z0) if self.disable_tvd_asym else self.tvd_asym_out(F.silu(self.tvd_asym_in(Z_asym)))
            H_cn = self.xcnlin(Z0 + g_add * Z_add) + g_cons * h_cons - g_asym * h_asym
        elif self.use_ctrl_mlp:
            Z_undiff = Z0 + Z_add
            h_ctrl = self.ctrl_cn_out(F.silu(self.ctrl_cn_in(self.ctrl_ln(Z_undiff))))
            H_cn = self.xcnlin(Z_undiff) + h_ctrl
            if not self.disable_phi_in_ctrl:
                s_regime = self.ctrl_res_out(F.silu(self.ctrl_res_in(phi))).flatten()
            Z_cons = torch.zeros_like(Z0)
            Z_asym = torch.zeros_like(Z0)
        else:
            H_cn = self.xcnlin(Z0 + Z_add)
            Z_cons = torch.zeros_like(Z0)
            Z_asym = torch.zeros_like(Z0)

        if self.use_vetu:
            gu = self.vetu_out(F.silu(self.vetu_in(self.vetu_ln(Z0 + ZR_pair))))
            gv = self.vetu_out(F.silu(self.vetu_in(self.vetu_ln(Z0 + ZL))))
            xi_upd = xi * (1.0 + torch.tanh(gu))
            xj_upd = xj * (1.0 + torch.tanh(gv))
            xij_vec = xi_upd * xj_upd
            wb_norm = 0.5 * (gu.detach().norm(dim=-1) + gv.detach().norm(dim=-1))
        else:
            xij_vec = xij_raw
            wb_norm = torch.zeros(num_queries, dtype=x.dtype, device=x.device)

        xij_out = self.xijlin(xij_vec)
        score = self.lin(H_cn * self.beta + xij_out).flatten() + s_regime

        diag = dict(
            cn_count=c0_count.detach(),
            mass_L=mass_L.detach(),
            mass_R=mass_R.detach(),
            mass_anc_L=mass_anc_L.detach(),
            mass_anc_R=mass_anc_R.detach(),
            cnt_L=cnt_L.detach(),
            cnt_R=cnt_R.detach(),
            anc_L=anc_L.detach(),
            anc_R=anc_R.detach(),
            norm_Z0=Z0.detach().norm(dim=-1),
            norm_Zadd=Z_add.detach().norm(dim=-1),
            norm_Zcons=Z_cons.detach().norm(dim=-1),
            norm_Zasym=Z_asym.detach().norm(dim=-1),
            cos_LR=cos_LR.detach(),
            w_bridge=w_bridge.detach(),
            wb_norm=wb_norm.detach(),
            s_regime=s_regime.detach(),
        )
        return score.unsqueeze(-1), diag


def compute_loss_p1(
    pos_scores: Tensor,
    neg_scores: Tensor,
    neg_cn: Tensor,
    mode: str,
    mu_override: Optional[float] = None,
) -> Tuple[Tensor, float, float]:
    pos_s = pos_scores.flatten()
    neg_s = neg_scores.flatten()
    bce = F.softplus(-pos_s).mean() + F.softplus(neg_s).mean()

    if mu_override is not None:
        mu = float(mu_override)
    elif mode in ("savc_v2_full", "savc_v2_no_anc_split", "savc_v2_ctrl_shuffled") or mode.startswith("sub_"):
        mu = 0.08
    else:
        mu = 0.0

    if mu > 0.0:
        cn0_mask = neg_cn.flatten() == 0
        cand_neg = neg_s[cn0_mask] if cn0_mask.sum() >= 8 else neg_s
        k_hard = max(8, min(24, cand_neg.numel() // 25))
        hard_neg = torch.topk(cand_neg, k=min(k_hard, cand_neg.numel())).values
        diff = hard_neg.unsqueeze(0) - pos_s.unsqueeze(1) + 0.4
        front_loss = F.softplus(diff).mean()
        return bce + mu * front_loss, float(bce.detach()), float(front_loss.detach())
    return bce, float(bce.detach()), 0.0


def build_p1_model(
    dataset: str,
    x: Tensor,
    mode: str,
    backbone: str = "gcn",
    anc_prior: float = 0.25,
) -> Tuple[nn.Module, ExtendedSAVCv2Predictor]:
    from model import GCN

    cfg = DATASET_CFG[dataset]
    d = cfg["dim"]
    if backbone == "gcn":
        if dataset == "ogbl_collab":
            enc = GCN(
                x.shape[1], d, d, 1, cfg["gnndp"], ln=True, res=True,
                conv_fn="gcn", jk=False, edrop=cfg["preedp"],
                xdropout=cfg["xdp"], taildropout=cfg["tdp"],
            ).to(x.device)
        else:
            enc = GCN(
                x.shape[1], d, d, 1, cfg["gnndp"], ln=True,
                conv_fn="puregcn", jk=True,
                xdropout=cfg["xdp"], taildropout=cfg["tdp"],
            ).to(x.device)
    else:
        enc = BackboneEncoder(
            in_channels=x.shape[1],
            hidden_channels=d,
            backbone=backbone,
            dropout=max(0.1, float(cfg["gnndp"])),
            xdropout=float(cfg["xdp"]),
            taildropout=float(cfg["tdp"]),
            num_layers=2,
        ).to(x.device)

    # Utilize A100 40GB VRAM cleanly while preventing 9.9GB multi-worker OOM spikes
    sp_sz = cfg["splitsize"]
    if x.is_cuda and torch.cuda.get_device_properties(x.device).total_memory >= 30 * (1024 ** 3):
        sp_sz = max(sp_sz, 32768)

    pred = ExtendedSAVCv2Predictor(
        d, d, 1, 3, cfg["predp"], cfg["preedp"], ln=True,
        cndeg=cfg["cndeg"], use_xlin=True, tailact=True,
        twolayerlin=cfg["twolayerlin"],
        pt=cfg["pt"], alpha=cfg["alpha"], scale=cfg["scale"], offset=cfg["offset"],
        trainresdeg=cfg["trainresdeg"], testresdeg=cfg["testresdeg"],
        splitsize=sp_sz, mode=mode, sub_hidden=cfg["sub_hidden"],
        anc_prior=anc_prior,
    ).to(x.device)
    return enc, pred
