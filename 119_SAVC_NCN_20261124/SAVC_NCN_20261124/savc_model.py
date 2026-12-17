"""SAVC-NCN: Structurally-Anchored & Bilaterally-Verified Vector Completion Network.

Directly refactors NCNC's internal IncompleteCN1Predictor operator in R^d vector space:
1. SALC: Structurally-Anchored & Leave-One-Out Baseline-Debiased Leg Calibrator + Soft Virtual Mass Cap.
2. TVD:  Tri-Stream Vector Decomposition (Verified Z0, Additive Z_add, Bilateral Consonance Z_cons, Asymmetric Conflict Z_asym).
3. VETU: Virtual-Evidence Target Endpoint Updating (cross-side virtual & observed evidence locally updates target endpoints).
4. RAVD: Regime-Aware Vector Decoder (modulates vector channels and calibrates structural regime residual).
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


MODES = (
    "vanilla",
    "salc",
    "tvd",
    "vetu",
    "savc_full",
    "savc_margin",
    "ctrl_mlp",
    "ctrl_shuffled",
)


class SAVCNCNPredictor(IncompleteCN1Predictor):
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
        mode: str = "savc_full",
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
        assert mode in MODES, f"Unknown mode: {mode}"
        self.mode = mode
        self.dim = hidden_channels
        self.sub_hidden = sub_hidden

        # Flags for active internal modules
        self.use_salc = mode in ("salc", "savc_full", "savc_margin", "ctrl_shuffled")
        self.use_tvd = mode in ("tvd", "savc_full", "savc_margin", "ctrl_shuffled")
        self.use_vetu = mode in ("vetu", "savc_full", "savc_margin", "ctrl_shuffled")
        self.use_ravd = mode in ("savc_full", "savc_margin", "ctrl_shuffled")
        self.use_ctrl_mlp = mode == "ctrl_mlp"
        self.use_shuffled = mode == "ctrl_shuffled"

        # ------------------------------------------------------------------
        # Module 1: SALC (Structurally-Anchored & Baseline-Debiased Leg Calibrator)
        # Zero-initialized scalars ensure exact vanilla NCNC replay at step 0,
        # while receiving immediate analytical gradients on step 1.
        # ------------------------------------------------------------------
        self.salc_gamma_topo = nn.Parameter(torch.zeros(()))
        self.salc_gamma_rel = nn.Parameter(torch.zeros(()))
        self.salc_gamma_cos = nn.Parameter(torch.zeros(()))
        self.salc_gamma_hub = nn.Parameter(torch.zeros(()))
        self.salc_gamma_cap = nn.Parameter(torch.zeros(()))
        self.salc_log_bmax = nn.Parameter(torch.tensor(math.log(2.5)))

        # ------------------------------------------------------------------
        # Module 2: TVD (Tri-Stream Vector Decomposition in R^d)
        # Kaiming input projection + zero-init output projection -> step-0 output = 0,
        # step-1 output projection receives immediate non-zero gradient.
        # ------------------------------------------------------------------
        self.tvd_ln = nn.LayerNorm(hidden_channels)
        self.tvd_cons_in = nn.Linear(hidden_channels, sub_hidden)
        self.tvd_cons_out = nn.Linear(sub_hidden, hidden_channels)
        self.tvd_asym_in = nn.Linear(hidden_channels, sub_hidden)
        self.tvd_asym_out = nn.Linear(sub_hidden, hidden_channels)
        nn.init.zeros_(self.tvd_cons_out.weight)
        nn.init.zeros_(self.tvd_cons_out.bias)
        nn.init.zeros_(self.tvd_asym_out.weight)
        nn.init.zeros_(self.tvd_asym_out.bias)

        # ------------------------------------------------------------------
        # Module 3: VETU (Virtual-Evidence Target Endpoint Updating)
        # Symmetric cross-side writeback: u updated by (Z0 + ZR), v by (Z0 + ZL).
        # ------------------------------------------------------------------
        self.vetu_ln = nn.LayerNorm(hidden_channels)
        self.vetu_in = nn.Linear(hidden_channels, sub_hidden)
        self.vetu_out = nn.Linear(sub_hidden, hidden_channels)
        nn.init.zeros_(self.vetu_out.weight)
        nn.init.zeros_(self.vetu_out.bias)

        # ------------------------------------------------------------------
        # Module 4: RAVD (Regime-Aware Vector Decoder)
        # 8-dim structural regime context -> 3 channel modulations + 1 regime residual.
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
        # Control: Capacity-Matched Undifferentiated Vector MLP (ctrl_mlp)
        # Matched active parameter capacity (~100k params) operating ONLY on
        # undifferentiated (Z0 + ZL + ZR) and (xi * xj).
        # ------------------------------------------------------------------
        ctrl_hidden = sub_hidden * 3  # 192 -> matches 3 * 64 capacity of TVD + VETU
        self.ctrl_ln = nn.LayerNorm(hidden_channels)
        self.ctrl_cn_in = nn.Linear(hidden_channels, ctrl_hidden)
        self.ctrl_cn_out = nn.Linear(ctrl_hidden, hidden_channels)
        self.ctrl_res_in = nn.Linear(self.ravd_dim, 64)
        self.ctrl_res_out = nn.Linear(64, 1)
        nn.init.zeros_(self.ctrl_cn_out.weight)
        nn.init.zeros_(self.ctrl_cn_out.bias)
        nn.init.zeros_(self.ctrl_res_out.weight)
        nn.init.zeros_(self.ctrl_res_out.bias)

    def savc_parameters(self):
        """Return newly added SAVC/control parameters (excluding original NCNC host weights)."""
        base_names = {
            "xcnlin", "xijlin", "lin", "xlin", "ptlin", "lins",
            "alpha", "pt", "scale", "offset", "beta",
        }
        out = []
        for name, p in self.named_parameters():
            top = name.split(".")[0]
            if top not in base_names and p.requires_grad:
                out.append(p)
        return out

    def host_parameters(self):
        """Return original NCNC predictor parameters."""
        base_names = {"xcnlin", "xijlin", "lin", "xlin", "ptlin", "lins", "beta"}
        out = []
        for name, p in self.named_parameters():
            top = name.split(".")[0]
            if top in base_names and p.requires_grad:
                out.append(p)
        return out

    def get_module_scalars(self) -> Dict[str, float]:
        bmax = float(torch.exp(self.salc_log_bmax).detach().cpu())
        cap_rate = float((F.softplus(self.salc_gamma_cap) - math.log(2.0)).detach().cpu())
        return dict(
            salc_gamma_topo=float(self.salc_gamma_topo.detach().cpu()),
            salc_gamma_rel=float(self.salc_gamma_rel.detach().cpu()),
            salc_gamma_cos=float(self.salc_gamma_cos.detach().cpu()),
            salc_gamma_hub=float(self.salc_gamma_hub.detach().cpu()),
            salc_gamma_cap=float(self.salc_gamma_cap.detach().cpu()),
            salc_cap_rate=cap_rate,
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
        """Evaluate missing legs at depth=0 with exact RNG parity to vanilla IncompleteCN1Predictor.

        Extracts at zero extra graph-traversal cost:
        - `ell`:     exact depth-0 logit
        - `c_3hop`:  number of common neighbors of the missing leg (3-hop paths u-w-z-v)
        - `cos_leg`: cosine similarity between target endpoint and witness in R^d
        """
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
            cos_sub = xij_raw.sum(dim=-1) / (xi.norm(dim=-1) * xj.norm(dim=-1) + 1e-6)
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

    def _calibrate_side_legs(
        self,
        ell: Tensor,
        c_3hop: Tensor,
        cos_leg: Tensor,
        row: Tensor,
        scale_val: Tensor,
        pt_val: Tensor,
        num_queries: int,
    ) -> Tuple[Tensor, Tensor, Tensor, Tensor]:
        """Apply SALC (Module 1) to missing legs on one side (u-side or v-side)."""
        device = ell.device
        dtype = ell.dtype
        if ell.numel() == 0:
            z = torch.zeros(num_queries, dtype=dtype, device=device)
            return ell, z, z, z

        ones = torch.ones_like(ell)
        count_q = torch.zeros(num_queries, dtype=dtype, device=device).index_add_(0, row, ones)
        anchored_flag = (c_3hop > 0).to(dtype)
        anchored_q = torch.zeros(num_queries, dtype=dtype, device=device).index_add_(0, row, anchored_flag)

        if self.use_salc:
            cnt_per_edge = count_q[row]
            # 1. Within-query leave-one-out logit & semantic cosine debiasing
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

            # 2. 3-hop structural anchor boost & unanchored hub penalty
            f_topo = torch.log1p(c_3hop)
            f_unanc = torch.exp(-c_3hop) * torch.log1p(cnt_per_edge)

            ell_cal = (
                ell
                + self.salc_gamma_topo * f_topo
                + self.salc_gamma_rel * rel_ell
                + self.salc_gamma_cos * rel_cos
                - self.salc_gamma_hub * f_unanc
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
            cap_rate = F.softplus(self.salc_gamma_cap) - math.log(2.0)
            over_ratio = F.relu(raw_mass_q / bmax - 1.0)
            denom_q = (1.0 + cap_rate * over_ratio).clamp_min(0.2)
            p_cal = p_raw / denom_q[row]
            mass_q = torch.zeros(num_queries, dtype=dtype, device=device).index_add_(0, row, p_cal)
        else:
            p_cal = p_raw
            mass_q = raw_mass_q

        return p_cal, mass_q, count_q, anchored_q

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

            p1, mass_L, cnt_L, anc_L = self._calibrate_side_legs(
                ell1, c3_1, cos1, row1, val1_t, pt_val, num_queries
            )
            p2, mass_R, cnt_R, anc_R = self._calibrate_side_legs(
                ell2, c3_2, cos2, row2, val2_t, pt_val, num_queries
            )

            ZL = torch.zeros((num_queries, self.dim), dtype=x_proj.dtype, device=x_proj.device)
            ZR = torch.zeros((num_queries, self.dim), dtype=x_proj.dtype, device=x_proj.device)
            if row1.numel() > 0:
                ZL.index_add_(0, row1, p1.unsqueeze(-1) * x_proj[col1])
            if row2.numel() > 0:
                ZR.index_add_(0, row2, p2.unsqueeze(-1) * x_proj[col2])
        else:
            ZL = torch.zeros_like(Z0)
            ZR = torch.zeros_like(Z0)
            mass_L = torch.zeros(num_queries, dtype=x.dtype, device=x.device)
            mass_R = torch.zeros(num_queries, dtype=x.dtype, device=x.device)
            cnt_L = torch.zeros(num_queries, dtype=x.dtype, device=x.device)
            cnt_R = torch.zeros(num_queries, dtype=x.dtype, device=x.device)
            anc_L = torch.zeros(num_queries, dtype=x.dtype, device=x.device)
            anc_R = torch.zeros(num_queries, dtype=x.dtype, device=x.device)

        if self.use_shuffled:
            # Within-query channel permutation of ZR: zero cross-query leakage,
            # preserves per-query L1/L2 norm, mean, and variance of ZR while
            # breaking channel-wise alignment between ZL and ZR.
            ZR_pair = torch.roll(ZR, shifts=self.dim // 2, dims=-1)
            mass_R_pair = mass_R
        else:
            ZR_pair = ZR
            mass_R_pair = mass_R

        Z_add = ZL + ZR

        norm_ZL = torch.sqrt(ZL.square().sum(dim=-1) + 1e-8)
        norm_ZR = torch.sqrt(ZR_pair.square().sum(dim=-1) + 1e-8)
        cos_LR = (ZL * ZR_pair).sum(dim=-1) / (norm_ZL * norm_ZR + 1e-6)

        eps = 1e-6
        m_sum = mass_L + mass_R_pair
        m_diff = (mass_L - mass_R_pair).abs()
        m_geom = 2.0 * (torch.sqrt((mass_L * mass_R_pair).clamp_min(0.0) + 1e-8) - 1e-4)
        k_sum = cnt_L + cnt_R
        a_sum = anc_L + anc_R

        phi = torch.stack(
            [
                (c0_count == 0).to(x.dtype),
                torch.log1p(c0_count),
                torch.log1p(m_sum),
                m_diff / (m_sum + eps),
                m_geom / (m_sum + eps),
                torch.log1p(a_sum),
                a_sum / (k_sum + eps),
                cos_LR,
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
            bilateral_gate = (torch.tanh(mass_L) * torch.tanh(mass_R_pair)).unsqueeze(-1)
            Z_cons = self.tvd_ln(ZL) * self.tvd_ln(ZR_pair) * bilateral_gate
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
            cnt_L=cnt_L.detach(),
            cnt_R=cnt_R.detach(),
            anc_L=anc_L.detach(),
            anc_R=anc_R.detach(),
            norm_Z0=Z0.detach().norm(dim=-1),
            norm_Zadd=Z_add.detach().norm(dim=-1),
            norm_Zcons=Z_cons.detach().norm(dim=-1),
            norm_Zasym=Z_asym.detach().norm(dim=-1),
            cos_LR=cos_LR.detach(),
            wb_norm=wb_norm.detach(),
            gate_add=g_add.detach().flatten(),
            gate_cons=g_cons.detach().flatten(),
            gate_asym=g_asym.detach().flatten(),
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
        if self.mode == "vanilla":
            return super().multidomainforward(x, adj, tar_ei, filled1, cndropprobs, depth)
        score, _ = self.forward_with_diagnostics(x, adj, tar_ei, filled1, depth)
        return score
