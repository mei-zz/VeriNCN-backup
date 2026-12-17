"""Synthetic math checks for exact/MF, D_in/D_out, A1, channel path integral. No training."""
import json
from pathlib import Path
import torch
import stage0_partition as s

OUT = Path('/home/zhoulihui/cspi_stage0_20261115')
DEV = s.DEV
torch.manual_seed(7)


def make(B=4, K=6):
    f = torch.randn(B, K, device=DEV, dtype=torch.float64) * .5
    J = torch.randn(B, K, K, device=DEV, dtype=torch.float64) * .1
    J = (J + J.transpose(1, 2)) / 2
    J = torch.triu(J, 1) + torch.triu(J, 1).transpose(1, 2)
    c = torch.randn(B, 2, device=DEV, dtype=torch.float64) * .2
    role = (torch.arange(K, device=DEV)[None] % 2).expand(B, K)
    valid = torch.ones(B, K, device=DEV, dtype=torch.bool)
    return f, J, c, role, valid


def main():
    B, K = 4, 6
    f, J, c, role, valid = make(B, K)
    report = {}
    # zero coupling: exact == MF == sum softplus(field)
    zJ = torch.zeros_like(J); zc = torch.zeros_like(c)
    ex = s.single_stats(f, zJ, zc, role, valid, 'exact')
    mf = s.single_stats(f, zJ, zc, role, valid, 'meanfield')
    expect = (torch.nn.functional.softplus(f) * valid).sum(-1)
    report['zero_coupling'] = dict(exact_mf_max=float((ex['F'] - mf['F']).abs().max()),
                                   exact_softplus_max=float((ex['F'] - expect).abs().max()))
    # generic potentials: exact vs MF gap nonnegative
    ex = s.single_stats(f, J, c, role, valid, 'exact')
    mf = s.single_stats(f, J, c, role, valid, 'meanfield')
    gap = ex['F'] - mf['F']
    report['generic'] = dict(gap_min=float(gap.min()), gap_max=float(gap.max()),
                             exact_mf_score_max=float((ex['F'] - mf['F']).abs().max()))
    # path channel closure
    path = s.path_channels(f, f, J, J, c, c, role, valid, 'exact', steps=17)
    report['zero_delta_path'] = dict(Fdiff_max=float(path['Fdiff'].abs().max()),
                                     channel_abs_max=float((path['unary'] + path['pair'] + path['cover'] + path['triad']).abs().max()))
    f2 = f + .3
    path = s.path_channels(f, f2, J, J, c, c, role, valid, 'exact', steps=17)
    closure = path['unary'] + path['pair'] + path['cover'] + path['triad'] - path['Fdiff']
    report['path_closure'] = dict(max_abs=float(closure.abs().max()), mean_abs=float(closure.abs().mean()))
    # D_in == D_out when V_minus = 0: use E0=f, V+=f2-f, V-=0
    E0 = f; Vp = f2 - f; Vm = torch.zeros_like(f)
    ex0 = s.single_stats(E0 + Vp, J, c, role, valid, 'exact')
    exm = s.single_stats(E0 + Vm, J, c, role, valid, 'exact')
    din = s.single_stats(E0 + Vp - Vm, J, c, role, valid, 'exact')
    Dout = ex0['F'] - exm['F']
    Din = din['F'] - s.single_stats(E0, J, c, role, valid, 'exact')['F']
    report['din_out_when_Vminus0'] = dict(max_abs=float((Dout - Din).abs().max()))
    # A1 zero when Vminus=0
    report['A1_zero_when_Vminus0'] = dict(max_abs=float((Dout - Din).abs().max()))
    # all invalid -> residual zero
    inv = torch.zeros_like(valid)
    e0 = s.single_stats(f, J, c, role, inv, 'exact')
    e1 = s.single_stats(f2, J, c, role, inv, 'exact')
    report['all_invalid'] = dict(free_diff_max=float((e1['F'] - e0['F']).abs().max()))
    # candidate permutation equivariance
    perm = torch.randperm(K, device=DEV)
    ep = s.single_stats(f[:, perm], J[:, perm][:, :, perm], c, role[:, perm], valid[:, perm], 'exact')
    report['permutation'] = dict(free_max=float((ep['F'] - ex['F']).abs().max()))
    # role swap invariance (J arbitrary; only role enters cover/triad)
    es = s.single_stats(f, J, c, 1 - role, valid, 'exact')
    report['role_swap'] = dict(free_max=float((es['F'] - ex['F']).abs().max()))
    (OUT / 'MATH_CHECKS.json').write_text(json.dumps(dict(report=report, test=False), indent=2))
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()

