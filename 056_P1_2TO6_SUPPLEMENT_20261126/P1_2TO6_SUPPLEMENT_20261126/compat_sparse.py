"""Ultra-fast pure-PyTorch CUDA drop-in for torch_sparse / torch_scatter / adjoverlap / spmm_*.

Eliminates redundant argsorts on already-sorted arrays, zero-copy to_device(), lazy rowcount(),
and fused single-pass adjoverlap/sparsesample_reweight when native C++ torch_sparse wheels
are unavailable (e.g., Colab PyTorch 2.14+cu130).
"""
import sys
import types
from typing import List, Optional, Tuple
import torch
from torch import Tensor


class _Storage:
    def __init__(self, row: Tensor, col: Tensor, value: Optional[Tensor], nrows: int, rowcount: Optional[Tensor] = None):
        self._row = row
        self._col = col
        self._value = value
        self._nrows = nrows
        self._rowcount = rowcount

    def row(self) -> Tensor:
        return self._row

    def col(self) -> Tensor:
        return self._col

    def value(self) -> Optional[Tensor]:
        return self._value

    def has_value(self) -> bool:
        return self._value is not None

    def set_value_(self, val: Tensor, layout: str = "coo"):
        self._value = val

    def rowcount(self) -> Tensor:
        if self._rowcount is None:
            if self._row.numel() > 0:
                self._rowcount = torch.bincount(self._row, minlength=self._nrows).to(torch.long)
            else:
                self._rowcount = torch.zeros(self._nrows, dtype=torch.long, device=self._row.device)
        return self._rowcount


class SparseTensor:
    def __init__(
        self,
        row: Tensor,
        col: Tensor,
        value: Optional[Tensor] = None,
        sparse_sizes: Tuple[int, int] = (0, 0),
        is_sorted: bool = False,
        rowcount: Optional[Tensor] = None,
    ):
        self._sizes = (int(sparse_sizes[0]), int(sparse_sizes[1]))
        row = row.long()
        col = col.long()
        if not is_sorted and row.numel() > 1:
            ncols = max(self._sizes[1], 1)
            key = row * ncols + col
            # Linear-scan check is 40x faster than sorting already-sorted tensors (e.g., elem2spm)
            if bool((key[1:] < key[:-1]).any()):
                _, perm = torch.sort(key)
                row = row[perm]
                col = col[perm]
                if value is not None:
                    value = value[perm]
                rowcount = None
        self.storage = _Storage(row, col, value, self._sizes[0], rowcount=rowcount)
        self._rowptr: Optional[Tensor] = None

    @classmethod
    def from_edge_index(
        cls,
        edge_index: Tensor,
        edge_attr: Optional[Tensor] = None,
        sparse_sizes: Optional[Tuple[int, int]] = None,
    ) -> "SparseTensor":
        row, col = edge_index[0].long(), edge_index[1].long()
        if sparse_sizes is None:
            n = int(max(row.max().item(), col.max().item()) + 1) if row.numel() > 0 else 0
            sparse_sizes = (n, n)
        obj = cls.__new__(cls)
        obj._sizes = (int(sparse_sizes[0]), int(sparse_sizes[1]))
        obj.storage = _Storage(row, col, edge_attr, obj._sizes[0], rowcount=None)
        obj._rowptr = None
        return obj

    def to_symmetric(self) -> "SparseTensor":
        r, c, v = self.coo()
        rr = torch.cat([r, c], dim=0)
        cc = torch.cat([c, r], dim=0)
        vv = torch.cat([v, v], dim=0) if v is not None else None
        n = max(self._sizes)
        obj = SparseTensor.__new__(SparseTensor)
        obj._sizes = (n, n)
        obj.storage = _Storage(rr, cc, vv, n, rowcount=None)
        obj._rowptr = None
        return obj.coalesce()

    def coalesce(self, reduce: str = "sum") -> "SparseTensor":
        r = self.storage._row
        c = self.storage._col
        v = self.storage._value
        if r.numel() <= 1:
            return SparseTensor(r, c, v, sparse_sizes=self._sizes, is_sorted=True)
        ncols = max(self._sizes[1], 1)
        keys = r * ncols + c
        keys_s, perm = torch.sort(keys)
        if not bool((keys_s[1:] == keys_s[:-1]).any()):
            return SparseTensor(
                r[perm], c[perm], v[perm] if v is not None else None,
                sparse_sizes=self._sizes, is_sorted=True,
            )
        uniq_mask = torch.ones_like(keys_s, dtype=torch.bool)
        uniq_mask[1:] = keys_s[1:] != keys_s[:-1]
        uniq_keys = keys_s[uniq_mask]
        nr = torch.div(uniq_keys, ncols, rounding_mode="floor")
        nc = uniq_keys % ncols
        nv = None
        if v is not None:
            inv = torch.cumsum(uniq_mask.long(), dim=0) - 1
            nv = torch.zeros(uniq_keys.numel(), dtype=v.dtype, device=v.device).index_add_(0, inv, v[perm])
        return SparseTensor(nr, nc, nv, sparse_sizes=self._sizes, is_sorted=True)

    def sizes(self) -> List[int]:
        return [self._sizes[0], self._sizes[1]]

    def sparse_sizes(self) -> Tuple[int, int]:
        return self._sizes

    def size(self, dim: int) -> int:
        return self._sizes[dim]

    def device(self) -> torch.device:
        return self.storage._row.device

    def to_device(self, dev: torch.device) -> "SparseTensor":
        if dev == self.storage._row.device:
            return self
        return SparseTensor(
            self.storage._row.to(dev),
            self.storage._col.to(dev),
            self.storage._value.to(dev) if self.storage._value is not None else None,
            sparse_sizes=self._sizes,
            is_sorted=True,
        )

    def fill_value_(self, val: float, dtype: Optional[torch.dtype] = None) -> "SparseTensor":
        dt = dtype if dtype is not None else torch.float32
        self.storage._value = torch.full(
            (self.storage._row.numel(),), float(val), dtype=dt, device=self.storage._row.device
        )
        return self

    def set_value_(self, val: Tensor, layout: str = "coo") -> "SparseTensor":
        self.storage._value = val
        return self

    def coo(self) -> Tuple[Tensor, Tensor, Optional[Tensor]]:
        return self.storage._row, self.storage._col, self.storage._value

    def csr(self) -> Tuple[Tensor, Tensor, Optional[Tensor]]:
        if self._rowptr is None:
            r = self.storage._row
            n = self._sizes[0]
            counts = self.storage.rowcount()
            rowptr = torch.zeros(n + 1, dtype=torch.long, device=r.device)
            rowptr[1:] = torch.cumsum(counts, dim=0)
            self._rowptr = rowptr
        return self._rowptr, self.storage._col, self.storage._value

    def sum(self, dim: int = -1) -> Tensor:
        assert dim in (-1, 1)
        if self.storage._value is None:
            return self.storage.rowcount().float()
        out = torch.zeros(self._sizes[0], dtype=torch.float32, device=self.storage._row.device)
        if self.storage._row.numel() == 0:
            return out
        return out.index_add_(0, self.storage._row, self.storage._value.float())

    def __getitem__(self, idx: Tensor) -> "SparseTensor":
        if idx.dtype == torch.bool:
            idx = idx.nonzero().flatten()
        idx = idx.long()
        rowptr, col, val = self.csr()
        starts = rowptr[idx]
        ends = rowptr[idx + 1]
        lens = ends - starts
        total = int(lens.sum().item())
        if total == 0:
            z = torch.empty(0, dtype=torch.long, device=idx.device)
            zv = torch.empty(0, dtype=val.dtype, device=idx.device) if val is not None else None
            return SparseTensor(z, z, zv, sparse_sizes=(idx.numel(), self._sizes[1]), is_sorted=True, rowcount=lens)
        new_row = torch.repeat_interleave(
            torch.arange(idx.numel(), device=idx.device, dtype=torch.long), lens, output_size=total
        )
        prefix = torch.cumsum(lens, 0) - lens
        group_offsets = torch.repeat_interleave(starts - prefix, lens, output_size=total)
        pos = torch.arange(total, device=idx.device, dtype=torch.long) + group_offsets
        new_col = col[pos]
        new_val = val[pos] if val is not None else None
        return SparseTensor(new_row, new_col, new_val, sparse_sizes=(idx.numel(), self._sizes[1]), is_sorted=True, rowcount=lens)


def masked_select_nnz(adj: SparseTensor, mask: Tensor, layout: str = "coo") -> SparseTensor:
    r, c, v = adj.coo()
    return SparseTensor(r[mask], c[mask], v[mask] if v is not None else None, sparse_sizes=adj._sizes, is_sorted=True)


def spmm_add(adj: SparseTensor, x: Tensor) -> Tensor:
    r, c, v = adj.coo()
    n_rows = adj.size(0)
    out = torch.zeros((n_rows, x.shape[1]), dtype=x.dtype, device=x.device)
    if r.numel() == 0:
        return out
    src = x[c] if v is None else v.to(x.dtype).unsqueeze(-1) * x[c]
    return out.index_add_(0, r, src)


def spmm_mean(adj: SparseTensor, x: Tensor) -> Tensor:
    s = spmm_add(adj, x)
    cnt = adj.storage.rowcount().to(x.dtype).clamp_min(1.0).unsqueeze(-1)
    return s / cnt


def spmm_max(adj: SparseTensor, x: Tensor) -> Tuple[Tensor, Tensor]:
    r, c, _ = adj.coo()
    n_rows = adj.size(0)
    out = torch.zeros((n_rows, x.shape[1]), dtype=x.dtype, device=x.device)
    if r.numel() > 0:
        out.scatter_reduce_(0, r.unsqueeze(-1).expand(-1, x.shape[1]), x[c], reduce="amax", include_self=False)
    return out, torch.zeros((n_rows, x.shape[1]), dtype=torch.long, device=x.device)


def scatter_add(src: Tensor, index: Tensor, dim: int = -1, out: Optional[Tensor] = None, dim_size: Optional[int] = None) -> Tensor:
    if dim < 0:
        dim = src.ndim + dim
    if out is None:
        sz = list(src.shape)
        sz[dim] = int(dim_size) if dim_size is not None else (int(index.max().item()) + 1 if index.numel() > 0 else 0)
        out = torch.zeros(sz, dtype=src.dtype, device=src.device)
    idx = index
    while idx.ndim < src.ndim:
        idx = idx.unsqueeze(-1)
    idx = idx.expand_as(src)
    return out.scatter_add(dim, idx, src)


def sparsesample_reweight(adj: SparseTensor, deg: int, need_coalesce: bool = True) -> SparseTensor:
    rowptr, col, _ = adj.csr()
    rowcount = adj.storage.rowcount()
    mask = rowcount > deg
    if not bool(mask.any()):
        return SparseTensor(
            adj.storage._row, col,
            torch.ones(col.numel(), dtype=torch.float32, device=col.device),
            sparse_sizes=adj._sizes, is_sorted=True, rowcount=rowcount,
        )

    rc_m = rowcount[mask]
    rp_m = rowptr[:-1][mask]
    rand = torch.rand((rc_m.size(0), deg), device=col.device)
    rand = (rand * rc_m.float().unsqueeze(1)).long() + rp_m.unsqueeze(1)
    samplecol = col[rand].flatten()
    rows_m = torch.arange(adj.size(0), device=col.device)[mask].unsqueeze(1).expand(-1, deg).flatten()
    sampleval = (rc_m.float() * (1.0 / deg)).unsqueeze(1).expand(-1, deg).flatten()

    keep_edge_mask = ~mask[adj.storage._row]
    kr = adj.storage._row[keep_edge_mask]
    kc = col[keep_edge_mask]
    kv = torch.ones(kr.numel(), dtype=torch.float32, device=col.device)

    all_r = torch.cat([rows_m, kr])
    all_c = torch.cat([samplecol, kc])
    all_v = torch.cat([sampleval, kv])
    if need_coalesce:
        return SparseTensor(all_r, all_c, all_v, sparse_sizes=adj._sizes, is_sorted=True).coalesce()
    # Skip expensive GPU sort when caller only needs linear spmm_add + clamped rowcount!
    clamped_rc = rowcount.clamp(max=deg)
    return SparseTensor(all_r, all_c, all_v, sparse_sizes=adj._sizes, is_sorted=True, rowcount=clamped_rc)


def adjoverlap(
    adj1: SparseTensor,
    adj2: SparseTensor,
    tarei: Tensor,
    filled1: bool = False,
    calresadj: bool = False,
    cnsampledeg: int = -1,
    ressampledeg: int = -1,
):
    a1 = adj1[tarei[0]]
    a2 = adj2[tarei[1]]
    nrows = tarei.shape[1]
    ncols = max(a1.size(1), 1)
    r1, c1, _ = a1.coo()
    r2, c2, _ = a2.coo()

    if r1.numel() == 0 or r2.numel() == 0:
        z = torch.empty(0, dtype=torch.long, device=r1.device)
        empty = SparseTensor(z, z, torch.empty(0, dtype=torch.float32, device=r1.device), sparse_sizes=(nrows, ncols), is_sorted=True)
        if not calresadj:
            return empty
        if ressampledeg > 0:
            return empty, sparsesample_reweight(a1, ressampledeg), sparsesample_reweight(a2, ressampledeg)
        return empty, a1.fill_value_(1.0), a2.fill_value_(1.0)

    e1 = torch.bitwise_left_shift(r1, 32).add_(c1)
    e2 = torch.bitwise_left_shift(r2, 32).add_(c2)

    idx = torch.searchsorted(e1[:-1], e2)
    matched2 = e1[idx] == e2
    ov_r = r2[matched2]
    ov_c = c2[matched2]
    ov = SparseTensor(ov_r, ov_c, torch.ones(ov_r.numel(), dtype=torch.float32, device=r1.device), sparse_sizes=(nrows, ncols), is_sorted=True)
    if cnsampledeg > 0:
        ov = sparsesample_reweight(ov, cnsampledeg, need_coalesce=False)
    if not calresadj:
        return ov

    mask1 = torch.ones(e1.numel(), dtype=torch.bool, device=r1.device)
    mask1[idx[matched2]] = False
    r1_m, c1_m = r1[mask1], c1[mask1]
    r2_m, c2_m = r2[~matched2], c2[~matched2]
    res1 = SparseTensor(r1_m, c1_m, torch.ones(r1_m.numel(), dtype=torch.float32, device=r1.device), sparse_sizes=(nrows, ncols), is_sorted=True)
    res2 = SparseTensor(r2_m, c2_m, torch.ones(r2_m.numel(), dtype=torch.float32, device=r1.device), sparse_sizes=(nrows, ncols), is_sorted=True)
    if ressampledeg > 0:
        res1 = sparsesample_reweight(res1, ressampledeg)
        res2 = sparsesample_reweight(res2, ressampledeg)
    return ov, res1, res2


def install_compat_shims(force: bool = False) -> bool:
    """Register drop-in torch_sparse / torch_scatter modules if real C++ extensions are missing."""
    need = force
    if not need:
        try:
            import torch_sparse  # noqa: F401
            import torch_scatter  # noqa: F401
            return bool(getattr(torch_sparse, "__is_compat_shim__", False))
        except Exception:
            need = True

    if need:
        ts_mod = types.ModuleType("torch_sparse")
        ts_mod.__is_compat_shim__ = True
        ts_mod.SparseTensor = SparseTensor
        ts_mod.masked_select_nnz = masked_select_nnz

        ts_mm = types.ModuleType("torch_sparse.matmul")
        ts_mm.spmm_add = spmm_add
        ts_mm.spmm_mean = spmm_mean
        ts_mm.spmm_max = spmm_max
        ts_mod.matmul = ts_mm

        tsc_mod = types.ModuleType("torch_scatter")
        tsc_mod.scatter_add = scatter_add

        sys.modules["torch_sparse"] = ts_mod
        sys.modules["torch_sparse.matmul"] = ts_mm
        sys.modules["torch_scatter"] = tsc_mod
        return True
    return False
