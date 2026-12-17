"""SAVC-v2 & External Strong Baseline Predictors for 9-Dataset Formal Benchmark.

SAVC-v2 directly incorporates the .npz intermediate-tensor discovery from SAVC-v1:
- Orthogonally decomposes incomplete common-neighbor legs into:
  (A) 3-Hop Structurally Anchored Stream (c_3hop > 0, weight a_e = 1 - exp(-c_e))
  (B) Unanchored Attribute-Only Stream (c_3hop = 0, weight 1 - a_e)
- Enforces sign-constrained hub debiasing (alpha_hub >= 0) so unanchored high-degree
  hubs cannot be positively rewarded.
- Gates Bilateral Consonance Z_cons by the 3-Hop Anchor Verification Ratio
  w_bridge = tanh(m_L)*tanh(m_R)*(0.25 + m_anc_L + m_anc_R)/(0.25 + m_L + m_R),
  suppressing homophilous false-positive consonance spikes when 3-hop closure is absent.
"""
import math
from typing import Iterable, Dict, Any, Tuple, Optional
import torch
from torch import nn, Tensor
from torch.nn import functional as F
from torch_sparse import SparseTensor
from torch_sparse.matmul import spmm_add

from model import IncompleteCN1Predictor
from utils import adjoverlap


ALL_METHODS = (
    # External / Paradigm Baselines
    "gcn_gae",
    "ra_gnn",
    "buddy_elph",
    "ocn_orth",
    "ncn",
    "ncnc",
    # SAVC-v2 Ablations & Controls
    "savc_v2_salc",
    "savc_v2_tvd",
    "savc_v2_vetu",
    "savc_v2_no_anc_split",
    "savc_v2_ctrl_mlp",
    "savc_v2_ctrl_shuffled",
    "savc_v2_full",
)


class SAVCv2Predictor(IncompleteCN1Predictor):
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
        mode: str = "savc_v2_full",
        sub_hidden: int = 64,
    ):
        super().__init__(
            in_channels,
            hidden_channels,
            out_channels,
            num_layers,
            dropout,
            edrop,
            ln,
            cndeg,
            use_xlin,
            tailact,
            twolayerlin,
            beta,
            alpha,
            scale,
            offset,
            trainresdeg,
            testresdeg,
            pt,
            learnablept,
            depth,
            splitsize,
        )
        assert mode in ALL_METHODS, f"Unknown mode: {mode}"
        self.mode = mode
        self.dim = hidden_channels
        self.sub_hidden = sub_hidden

        # Module activation flags for SAVC-v2 variants
        self.use_salc = mode in (
            "savc_v2_salc", "savc_v2_no_anc_split", "savc_v2_ctrl_shuffled", "savc_v2_full"
        )
        self.use_tvd = mode in (
            "savc_v2_tvd", "savc_v2_no_anc_split", "savc_v2_ctrl_shuffled", "savc_v2_full"
        )
        self.use_vetu = mode in (
            "savc_v2_vetu", "savc_v2_no_anc_split", "savc_v2_ctrl_shuffled", "savc_v2_full"
        )
        self.use_ravd = mode in (
            "savc_v2_no_anc_split", "savc_v2_ctrl_shuffled", "savc_v2_full"
        )
        self.use_anc_split = mode in (
            "savc_v2_salc", "savc_v2_tvd", "savc_v2_vetu", "savc_v2_ctrl_shuffled", "savc_v2_full"
        )
        self.use_ctrl_mlp = mode == "savc_v2_ctrl_mlp"
        self.use_shuffled = mode == "savc_v2_ctrl_shuffled"

        # ------------------------------------------------------------------
        # Module 1: SALC-v2 (Sign-Constrained 3-Hop Anchor & LOO Propensity Debiasing)
        # ------------------------------------------------------------------
        self.salc_gamma_topo = nn.Parameter(torch.zeros(()))
        self.salc_gamma_rel = nn.Parameter(torch.zeros(()))
        self.salc_gamma_cos = nn.Parameter(torch.zeros(()))
        self.salc_gamma_hub = nn.Parameter(torch.zeros(()))
        self.salc_gamma_cap = nn.Parameter(torch.zeros(()))
        self.salc_gamma_damp = nn.Parameter(torch.zeros(()))
        self.salc_log_bmax = nn.Parameter(torch.tensor(math.log(2.5)))

        # ------------------------------------------------------------------
        # Module 2: TVD-v2 (Orthogonal Anchored/Unanchored Tri-Stream Decomposition)
        # ------------------------------------------------------------------
        self.tvd_ln = nn.LayerNorm(hidden_channels)
        self.tvd_anc_ln = nn.LayerNorm(hidden_channels)
        self.tvd_cons_in = nn.Linear(hidden_channels, sub_hidden)
        self.tvd_cons_out = nn.Linear(sub_hidden, hidden_channels)
        self.tvd_asym_in = nn.Linear(hidden_channels, sub_hidden)
        self.tvd_asym_out = nn.Linear(sub_hidden, hidden_channels)
        nn.init.zeros_(self.tvd_cons_out.weight)
        nn.init.zeros_(self.tvd_cons_out.bias)
        nn.init.zeros_(self.tvd_asym_out.weight)
        nn.init.zeros_(self.tvd_asym_out.bias)

        # ------------------------------------------------------------------
        # Module 3: VETU-v2 (Anchor-Prioritized Cross-Side Endpoint Writeback)
        # ------------------------------------------------------------------
        self.vetu_ln = nn.LayerNorm(hidden_channels)
        self.vetu_in = nn.Linear(hidden_channels, sub_hidden)
        self.vetu_out = nn.Linear(sub_hidden, hidden_channels)
        nn.init.zeros_(self.vetu_out.weight)
        nn.init.zeros_(self.vetu_out.bias)

        # ------------------------------------------------------------------
        # Module 4: RAVD-v2 (De-biased Regime-Aware Vector Decoder)
        # ------------------------------------------------------------------
        self.ravd_dim = 8
        self.ravd_gate_in = nn.Linear(self.ravd_dim, 32)
        self.ravd_gate_out = nn.Linear(32, 3)
        self.ravd_res_in = nn.Linear(self.ravd_dim, 32)
        self.ravd_res_out = nn.Linear(32, 1)
        nn.init.zeros_(self.ravd_gate_out.weight)
        nn.init.zeros_(self.ravd_gate_out.bias)
        nn.init.zeros_(self.ravd_res_out.weight)
        nn.init.zeros_(self.ravd_res_out.bias)

        # ------------------------------------------------------------------
        # Control: Capacity-Matched Undifferentiated Vector MLP (savc_v2_ctrl_mlp)
        # ------------------------------------------------------------------
        ctrl_hidden = sub_hidden * 3
        self.ctrl_ln = nn.LayerNorm(hidden_channels)
        self.ctrl_cn_in = nn.Linear(hidden_channels, ctrl_hidden)
        self.ctrl_cn_out = nn.Linear(ctrl_hidden, hidden_channels)
        self.ctrl_res_in = nn.Linear(self.ravd_dim, 64)
        self.ctrl_res_out = nn.Linear(64, 1)
        nn.init.zeros_(self.ctrl_cn_out.weight)
        nn.init.zeros_(self.ctrl_cn_out.bias)
        nn.init.zeros_(self.ctrl_res_out.weight)
        nn.init.zeros_(self.ctrl_res_out.bias)

        # ------------------------------------------------------------------
        # External Baseline Heads (for RA-GNN, BUDDY/ELPH-style, OCN-Orth)
        # ------------------------------------------------------------------
        self.ext_struct_mlp = nn.Sequential(
            nn.Linear(8, 32),
            nn.SiLU(),
            nn.Linear(32, 1),
        )
        nn.init.zeros_(self.ext_struct_mlp[-1].weight)
        nn.init.zeros_(self.ext_struct_mlp[-1].bias)

        self.ocn_orth_proj = nn.Sequential(
            nn.LayerNorm(hidden_channels),
            nn.Linear(hidden_channels, sub_hidden),
            nn.SiLU(),
            nn.Linear(sub_hidden, hidden_channels),
        )
        nn.init.zeros_(self.ocn_orth_proj[-1].weight)
        nn.init.zeros_(self.ocn_orth_proj[-1].bias)

    def savc_parameters(self):
        base_names = {
            "xcnlin", "xijlin", "lin", "xlin", "ptlin", "lins",
            "alpha", "pt", "scale", "offset", "beta",
        }
        return [
            p for name, p in self.named_parameters()
            if name.split(".")[0] not in base_names and p.requires_grad
        ]

    def host_parameters(self):
        base_names = {"xcnlin", "xijlin", "lin", "xlin", "ptlin", "lins", "beta"}
        return [
            p for name, p in self.named_parameters()
            if name.split(".")[0] in base_names and p.requires_grad
        ]

    def get_module_scalars(self) -> Dict[str, float]:
        bmax = float(torch.exp(self.salc_log_bmax).detach().cpu())
        cap_rate = float(F.relu(F.softplus(self.salc_gamma_cap) - math.log(2.0)).detach().cpu())
        hub_pen = float(F.relu(F.softplus(self.salc_gamma_hub) - math.log(2.0)).detach().cpu())
        topo_boost = float((F.softplus(self.salc_gamma_topo) - math.log(2.0)).detach().cpu())
        unanc_damp = float((1.0 - 0.5 * torch.tanh(F.relu(self.salc_gamma_damp))).detach().cpu())
        return dict(
            salc_topo_boost=topo_boost,
            salc_gamma_rel=float(self.salc_gamma_rel.detach().cpu()),
            salc_gamma_cos=float(self.salc_gamma_cos.detach().cpu()),
            salc_hub_penalty=hub_pen,
            salc_cap_rate=cap_rate,
            salc_unanc_scale=unanc_damp,
            salc_bmax=bmax,
            tvd_cons_out_norm=float(self.tvd_cons_out.weight.detach().norm().cpu()),
            tvd_asym_out_norm=float(self.tvd_asym_out.weight.detach().norm().cpu()),
            vetu_out_norm=float(self.vetu_out.weight.detach().norm().cpu()),
            ravd_gate_out_norm=float(self.ravd_gate_out.weight.detach().norm().cpu()),
            ravd_res_out_norm=float(self.ravd_res_out.weight.detach().norm().cpu()),
        )

    @torch.no_grad()
    def _eval_missing_legs_depth0(
        self,
        x_transformed: Tensor,
        adj: SparseTensor,
        ei: Tensor,
        filled1: bool = False,
    ) -> Tuple[Tensor, Tensor, Tensor]:
        total_edges = ei.shape[1]
        if total_edges == 0:
            empty = torch.empty(0, dtype=x_transformed.dtype, device=x_transformed.device)
            return empty, empty, empty

        chunk = self.splitsize if self.splitsize > 0 else total_edges
        ell_list, c_list, cos_list = [], [], []

        for i in range(0, total_edges, chunk):
            sub_ei = ei[:, i : i + chunk]
            adj_d0 = self.dropadj(adj)
            xi = x_transformed[sub_ei[0]]
            xj = x_transformed[sub_ei[1]]
            xij_raw = xi * xj
            cos_sub = xij_raw.sum(dim=-1) / (
                torch.sqrt(xi.square().sum(dim=-1) + 1e-8)
                * torch.sqrt(xj.square().sum(dim=-1) + 1e-8)
                + 1e-6
            )
            x_d0 = x_transformed + self.xlin(x_transformed)
            cn_leg = adjoverlap(
                adj_d0,
                adj_d0,
                sub_ei,
                filled1,
                calresadj=False,
                cnsampledeg=self.cndeg,
                ressampledeg=self.trainresdeg if self.training else self.testresdeg,
            )
            c_leg = cn_leg.storage.rowcount().to(x_transformed.dtype)
            xcn_leg = spmm_add(cn_leg, x_d0)
            xij = self.xijlin(xij_raw)
            ell = self.lin(self.xcnlin(xcn_leg) * self.beta + xij).flatten()

            ell_list.append(ell)
            c_list.append(c_leg)
            cos_list.append(cos_sub)

        return torch.cat(ell_list, dim=0), torch.cat(c_list, dim=0), torch.cat(cos_list, dim=0)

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
        """SALC-v2 calibration + orthogonal split into 3-hop Anchored vs Unanchored weights."""
        device = ell.device
        dtype = ell.dtype
        if ell.numel() == 0:
            z = torch.zeros(num_queries, dtype=dtype, device=device)
            return ell, ell, ell, z, z, z, z

        ones = torch.ones_like(ell)
        count_q = torch.zeros(num_queries, dtype=dtype, device=device).index_add_(0, row, ones)
        # Smooth 3-hop structural anchor factor: a_e = 0 when c_3hop == 0, a_e in [0.632, 1) when c_3hop >= 1
        a_e = 1.0 - torch.exp(-c_3hop)
        anchored_flag = (c_3hop > 0).to(dtype)
        anchored_q = torch.zeros(num_queries, dtype=dtype, device=device).index_add_(0, row, anchored_flag)

        if self.use_salc:
            cnt_per_edge = count_q[row]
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

            f_topo = torch.log1p(c_3hop)
            f_unanc = (1.0 - a_e) * torch.log1p(cnt_per_edge)

            # Sign-constrained hub penalty (>= 0) & zero-init offset topological reward
            topo_boost = F.softplus(self.salc_gamma_topo) - math.log(2.0)
            hub_pen = F.relu(F.softplus(self.salc_gamma_hub) - math.log(2.0))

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
        if pt_val.ndim > 1 or pt_val.numel() == num_queries:
            pt_e = pt_val.flatten()[row]
        else:
            pt_e = pt_val
        p_raw = (self.alpha * pt_e * p0 / (pt_e * p0 + 1.0 - p0)) * scale_val

        raw_mass_q = torch.zeros(num_queries, dtype=dtype, device=device).index_add_(0, row, p_raw)
        if self.use_salc:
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

    def _forward_external_baselines(
        self,
        x: Tensor,
        x_proj: Tensor,
        adj_drop: SparseTensor,
        tar_ei: Tensor,
        xi: Tensor,
        xj: Tensor,
        xij_raw: Tensor,
        filled1: bool,
    ) -> Tuple[Tensor, Dict[str, Tensor]]:
        num_queries = tar_ei.shape[1]
        deg = adj_drop.storage.rowcount().to(x.dtype)
        du = deg[tar_ei[0]]
        dv = deg[tar_ei[1]]

        if self.mode == "gcn_gae":
            cn = adjoverlap(adj_drop, adj_drop, tar_ei, filled1, calresadj=False, cnsampledeg=self.cndeg)
            c0 = cn.storage.rowcount().to(x.dtype)
            xij_out = self.xijlin(xij_raw)
            score = self.lin(xij_out).flatten()
            z = torch.zeros(num_queries, dtype=x.dtype, device=x.device)
            return score.unsqueeze(-1), dict(
                cn_count=c0.detach(), mass_L=z, mass_R=z, mass_anc_L=z, mass_anc_R=z,
                cnt_L=z, cnt_R=z, anc_L=z, anc_R=z, norm_Z0=z, norm_Zadd=z,
                norm_Zcons=z, norm_Zasym=z, cos_LR=z, wb_norm=z, s_regime=z,
            )

        if self.mode == "ncn":
            cn = adjoverlap(adj_drop, adj_drop, tar_ei, filled1, calresadj=False, cnsampledeg=self.cndeg)
            c0 = cn.storage.rowcount().to(x.dtype)
            Z0 = spmm_add(cn, x_proj)
            xij_out = self.xijlin(xij_raw)
            score = self.lin(self.xcnlin(Z0) * self.beta + xij_out).flatten()
            z = torch.zeros(num_queries, dtype=x.dtype, device=x.device)
            return score.unsqueeze(-1), dict(
                cn_count=c0.detach(), mass_L=z, mass_R=z, mass_anc_L=z, mass_anc_R=z,
                cnt_L=z, cnt_R=z, anc_L=z, anc_R=z, norm_Z0=Z0.detach().norm(dim=-1),
                norm_Zadd=z, norm_Zcons=z, norm_Zasym=z, cos_LR=z, wb_norm=z, s_regime=z,
            )

        # For ra_gnn, buddy_elph, ocn_orth: compute 1-hop overlap & 1-hop exclusives
        cn, cnres1, cnres2 = adjoverlap(
            adj_drop, adj_drop, tar_ei, filled1, calresadj=True,
            cnsampledeg=self.cndeg,
            ressampledeg=self.trainresdeg if self.training else self.testresdeg,
        )
        c0 = cn.storage.rowcount().to(x.dtype)
        c1 = cnres1.storage.rowcount().to(x.dtype)
        c2 = cnres2.storage.rowcount().to(x.dtype)

        if self.mode == "ra_gnn":
            # Resource Allocation (1/d_w) & Adamic-Adar (1/log(1+d_w)) weighted CN + GNN
            row_cn, col_cn, _ = cn.coo()
            Z_ra = torch.zeros((num_queries, self.dim), dtype=x_proj.dtype, device=x_proj.device)
            ra_score = torch.zeros(num_queries, dtype=x.dtype, device=x.device)
            aa_score = torch.zeros(num_queries, dtype=x.dtype, device=x.device)
            if row_cn.numel() > 0:
                dw = deg[col_cn].clamp_min(1.0)
                w_ra = 1.0 / dw
                w_aa = 1.0 / torch.log1p(dw)
                Z_ra.index_add_(0, row_cn, w_ra.unsqueeze(-1) * x_proj[col_cn])
                ra_score.index_add_(0, row_cn, w_ra)
                aa_score.index_add_(0, row_cn, w_aa)
            struct_feat = torch.stack([
                torch.log1p(c0), ra_score, aa_score,
                c0 / (torch.sqrt(du * dv) + 1.0),
                torch.log1p(du + dv), (du - dv).abs() / (du + dv + 1.0),
                torch.log1p(c1 + c2), (xi * xj).sum(dim=-1) / (torch.sqrt(xi.square().sum(-1) + 1e-8) * torch.sqrt(xj.square().sum(-1) + 1e-8) + 1e-6),
            ], dim=-1)
            xij_out = self.xijlin(xij_raw)
            score = self.lin(self.xcnlin(Z_ra) * self.beta + xij_out).flatten() + self.ext_struct_mlp(struct_feat).flatten()
            z = torch.zeros(num_queries, dtype=x.dtype, device=x.device)
            return score.unsqueeze(-1), dict(
                cn_count=c0.detach(), mass_L=z, mass_R=z, mass_anc_L=z, mass_anc_R=z,
                cnt_L=c1.detach(), cnt_R=c2.detach(), anc_L=z, anc_R=z,
                norm_Z0=Z_ra.detach().norm(dim=-1), norm_Zadd=z, norm_Zcons=z, norm_Zasym=z,
                cos_LR=z, wb_norm=z, s_regime=z,
            )

        if self.mode == "buddy_elph":
            # Subgraph structural counts (C11, C10, C01, Jaccard, Salton, Hub-promoted, RA) + 1-hop/2-hop node embeddings
            Z0 = spmm_add(cn, x_proj)
            row1, col1, _ = cnres1.coo()
            row2, col2, _ = cnres2.coo()
            Z1 = torch.zeros_like(Z0)
            Z2 = torch.zeros_like(Z0)
            if row1.numel() > 0:
                Z1.index_add_(0, row1, (1.0 / deg[col1].clamp_min(1.0)).unsqueeze(-1) * x_proj[col1])
            if row2.numel() > 0:
                Z2.index_add_(0, row2, (1.0 / deg[col2].clamp_min(1.0)).unsqueeze(-1) * x_proj[col2])
            union_c = (c0 + c1 + c2).clamp_min(1.0)
            jaccard = c0 / union_c
            salton = c0 / (torch.sqrt(du * dv) + 1.0)
            hpi = c0 / (torch.minimum(du, dv) + 1.0)
            hdi = c0 / (torch.maximum(du, dv) + 1.0)
            struct_feat = torch.stack([
                torch.log1p(c0), torch.log1p(c1 + c2), (c1 - c2).abs() / union_c,
                jaccard, salton, hpi, hdi, torch.log1p(du * dv),
            ], dim=-1)
            xij_out = self.xijlin(xij_raw)
            score = self.lin(self.xcnlin(Z0 + 0.5 * (Z1 + Z2)) * self.beta + xij_out).flatten() + self.ext_struct_mlp(struct_feat).flatten()
            z = torch.zeros(num_queries, dtype=x.dtype, device=x.device)
            return score.unsqueeze(-1), dict(
                cn_count=c0.detach(), mass_L=z, mass_R=z, mass_anc_L=z, mass_anc_R=z,
                cnt_L=c1.detach(), cnt_R=c2.detach(), anc_L=z, anc_R=z,
                norm_Z0=Z0.detach().norm(dim=-1), norm_Zadd=(Z1 + Z2).detach().norm(dim=-1),
                norm_Zcons=z, norm_Zasym=z, cos_LR=z, wb_norm=z, s_regime=z,
            )

        if self.mode == "ocn_orth":
            # OCN-style Cross-Order Gram-Schmidt Orthogonalization between 1-hop CN (Z0) and degree-normalized 2-hop stream (Z_2hop)
            Z0 = spmm_add(cn, x_proj)
            row1, col1, _ = cnres1.coo()
            row2, col2, _ = cnres2.coo()
            Z_2hop = torch.zeros_like(Z0)
            if row1.numel() > 0:
                w1 = 1.0 / torch.sqrt(du[row1].clamp_min(1.0) * deg[col1].clamp_min(1.0))
                Z_2hop.index_add_(0, row1, w1.unsqueeze(-1) * x_proj[col1])
            if row2.numel() > 0:
                w2 = 1.0 / torch.sqrt(dv[row2].clamp_min(1.0) * deg[col2].clamp_min(1.0))
                Z_2hop.index_add_(0, row2, w2.unsqueeze(-1) * x_proj[col2])
            # Gram-Schmidt projection: Z_2hop_orth = Z_2hop - (<Z_2hop, Z0> / (||Z0||^2 + eps)) * Z0
            dot = (Z_2hop * Z0).sum(dim=-1, keepdim=True)
            norm0_sq = Z0.square().sum(dim=-1, keepdim=True) + 1e-6
            Z_2hop_orth = Z_2hop - (dot / norm0_sq) * Z0
            H_cn = self.xcnlin(Z0) + self.ocn_orth_proj(Z_2hop_orth)
            xij_out = self.xijlin(xij_raw)
            score = self.lin(H_cn * self.beta + xij_out).flatten()
            z = torch.zeros(num_queries, dtype=x.dtype, device=x.device)
            return score.unsqueeze(-1), dict(
                cn_count=c0.detach(), mass_L=z, mass_R=z, mass_anc_L=z, mass_anc_R=z,
                cnt_L=c1.detach(), cnt_R=c2.detach(), anc_L=z, anc_R=z,
                norm_Z0=Z0.detach().norm(dim=-1), norm_Zadd=Z_2hop_orth.detach().norm(dim=-1),
                norm_Zcons=z, norm_Zasym=z, cos_LR=z, wb_norm=z, s_regime=z,
            )

        raise ValueError(f"Unhandled external mode: {self.mode}")

    def forward_with_diagnostics(
        self,
        x: Tensor,
        adj: SparseTensor,
        tar_ei: Tensor,
        filled1: bool = False,
        depth: Optional[int] = None,
    ) -> Tuple[Tensor, Dict[str, Tensor]]:
        if depth is None:
            depth = self.depth
        adj_drop = self.dropadj(adj)
        num_queries = tar_ei.shape[1]
        xi = x[tar_ei[0]]
        xj = x[tar_ei[1]]
        xij_raw = xi * xj
        x_proj = x + self.xlin(x)

        if self.mode in ("gcn_gae", "ncn", "ra_gnn", "buddy_elph", "ocn_orth"):
            return self._forward_external_baselines(
                x, x_proj, adj_drop, tar_ei, xi, xj, xij_raw, filled1
            )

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

            p1, p1_anc, p1_unanc, mass_L, mass_anc_L, cnt_L, anc_L = self._calibrate_side_legs_v2(
                ell1, c3_1, cos1, row1, val1_t, pt_val, num_queries
            )
            p2, p2_anc, p2_unanc, mass_R, mass_anc_R, cnt_R, anc_R = self._calibrate_side_legs_v2(
                ell2, c3_2, cos2, row2, val2_t, pt_val, num_queries
            )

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

            if self.use_anc_split and self.use_salc:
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

        if self.use_shuffled:
            # Strictly leak-free within-query feature channel permutation
            ZR_pair = torch.roll(ZR, shifts=self.dim // 2, dims=-1)
            ZR_anc_pair = torch.roll(ZR_anc, shifts=self.dim // 2, dims=-1)
            mass_R_pair = mass_R
            mass_anc_R_pair = mass_anc_R
        else:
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

        # SAVC-v2 Anchor-Verified Bilateral Bridge Weight:
        # When 3-hop anchored mass is absent (top100_fp homophilous hubs), attenuates consonance!
        if self.use_anc_split:
            anc_verify_factor = (0.25 + m_anc_sum) / (0.25 + m_sum)
        else:
            anc_verify_factor = torch.ones_like(m_sum)
        w_bridge = torch.tanh(mass_L) * torch.tanh(mass_R_pair) * anc_verify_factor

        # 8-dim de-biased structural regime descriptor phi_q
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
            Z_cons_base = self.tvd_ln(ZL) * self.tvd_ln(ZR_pair) * w_bridge.unsqueeze(-1)
            if self.use_anc_split:
                anc_gate = torch.tanh(m_anc_sum).unsqueeze(-1)
                Z_cons_anc = self.tvd_anc_ln(ZL_anc) * self.tvd_anc_ln(ZR_anc_pair) * anc_gate
                Z_cons = Z_cons_base + 0.5 * Z_cons_anc
            else:
                Z_cons = Z_cons_base
            Z_asym = (ZL - ZR_pair).abs()
            h_cons = self.tvd_cons_out(F.silu(self.tvd_cons_in(Z_cons)))
            h_asym = self.tvd_asym_out(F.silu(self.tvd_asym_in(Z_asym)))
            H_cn = self.xcnlin(Z0 + g_add * Z_add) + g_cons * h_cons - g_asym * h_asym
        elif self.use_ctrl_mlp:
            Z_undiff = Z0 + Z_add
            h_ctrl = self.ctrl_cn_out(F.silu(self.ctrl_cn_in(self.ctrl_ln(Z_undiff))))
            H_cn = self.xcnlin(Z_undiff) + h_ctrl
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

    def multidomainforward(
        self,
        x: Tensor,
        adj: SparseTensor,
        tar_ei: Tensor,
        filled1: bool = False,
        cndropprobs: Iterable[float] = [],
        depth: Optional[int] = None,
    ) -> Tensor:
        assert len(cndropprobs) == 0
        if self.mode == "ncnc":
            return super().multidomainforward(x, adj, tar_ei, filled1, cndropprobs, depth)
        score, _ = self.forward_with_diagnostics(x, adj, tar_ei, filled1, depth)
        return score
