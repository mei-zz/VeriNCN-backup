"""Read-only collab cache identity/dependency audit and resource gap report. No deletion."""
import hashlib, json, os, shutil, socket, subprocess, time
from pathlib import Path
import numpy as np

ROOT = Path('/home/zhoulihui')
OUT = Path('/home/zhoulihui/cspi_stage0_20261115')
OUT.mkdir(parents=True, exist_ok=True)
A = ROOT / 'crsi_partition_20261114/research/responses/collab_s0'
B = ROOT / 'crsi_target_utility_20261114/research/responses/collab_s0'
SRC = ROOT / 'crsi_target_utility_20261114/research/source_cache/collab_s0.pt'


def sha256(path, block=1 << 20):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while True:
            b = f.read(block)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def inventory(root):
    if not root.exists():
        return dict(exists=False, files=[], total_bytes=0)
    files = []
    total = 0
    for p in sorted(root.rglob('*')):
        if p.is_file() or p.is_symlink():
            st = p.lstat()
            rec = dict(path=str(p.relative_to(root)), size=st.st_size, symlink=p.is_symlink())
            if p.is_symlink():
                rec['target'] = str(p.resolve())
            files.append(rec)
            total += st.st_size
    return dict(exists=True, files=files, total_bytes=total, total_gib=round(total / 2**30, 3))


def main():
    started = time.time()
    inv_a, inv_b = inventory(A), inventory(B)
    # hash all regular files in both; compare by relative path
    hashes = {}
    for label, root, inv in (('partition', A, inv_a), ('utility', B, inv_b)):
        rows = {}
        for rec in inv['files']:
            p = root / rec['path']
            if p.is_file() and not p.is_symlink():
                rows[rec['path']] = dict(size=rec['size'], sha256=sha256(p))
            else:
                rows[rec['path']] = dict(size=rec['size'], sha256=None, symlink=rec.get('symlink'), target=rec.get('target'))
        hashes[label] = rows
    names = sorted(set(hashes.get('partition', {})) | set(hashes.get('utility', {})))
    comparison = []
    identical = 0
    for n in names:
        a = hashes.get('partition', {}).get(n)
        b = hashes.get('utility', {}).get(n)
        same = bool(a and b and a.get('sha256') and a.get('sha256') == b.get('sha256') and a.get('size') == b.get('size'))
        identical += int(same)
        comparison.append(dict(name=n, partition=a, utility=b, identical=same))
    # manifest / dependency references
    deps = []
    for p in sorted((ROOT / 'crsi_partition_20261114/research').rglob('*.json')):
        try:
            t = p.read_text(errors='replace')
        except Exception:
            continue
        if 'collab_s0' in t or 'collab' in p.name:
            if p.name in ('manifest.json', 'config.json', 'summary.json') or 'collab' in str(p):
                deps.append(str(p))
    run_refs = []
    for p in sorted((ROOT / 'crsi_partition_20261114/research/runs').glob('collab_*')):
        cfg = p / 'config.json'
        if cfg.exists():
            c = json.loads(cfg.read_text())
            run_refs.append(dict(run=p.name, source=c.get('source'), scale_file=c.get('scale_file'),
                                 reference=str((ROOT / 'crsi_partition_20261114/research/references/collab_s0')),
                                 variant=c.get('variant'), seed=c.get('seed')))
    # external code / data inventory
    candidates = {
        'NCNC': ROOT / 'collaborator/jsc_ncn_v2/NeuralCommonNeighbor',
        'OCN': ROOT / 'crsi_target_utility_20261114/external/OCN',
        'BUDDY': ROOT / 'DCDLP-main/PAPER_BUDDY_BASELINE_20261018/third_party/BUDDY_official',
        'ELPH': ROOT / 'DCDLP-main/PAPER_ELPH_BASELINE_20261019',
        'HL-GNN': ROOT / 'DCDLP-main/HL_GNN',
        'MPLP': ROOT / 'DCDLP-main/MPLP',
        'Neo-GNN': ROOT / 'DCDLP-main/NeoGNN',
        'SEAL': ROOT / 'DCDLP-main/SEAL_FEASIBILITY_20261018',
        'OGB_data_home': ROOT / '.ogb',
    }
    ext = {}
    for name, p in candidates.items():
        ext[name] = dict(path=str(p), exists=p.exists(),
                         size_gib=round(sum(f.stat().st_size for f in p.rglob('*') if f.is_file()) / 2**30, 3) if p.exists() else 0)
    # network probe (read-only)
    net = {}
    for host, port in (('pypi.org', 443), ('ogb.stanford.edu', 443), ('github.com', 443)):
        try:
            s = socket.create_connection((host, port), timeout=3)
            s.close(); net[f'{host}:{port}'] = 'reachable'
        except Exception as e:
            net[f'{host}:{port}'] = f'blocked: {type(e).__name__}'
    # disk / GPU / RAM
    du = subprocess.getoutput("df -h /home | tail -1")
    gpu = subprocess.getoutput("nvidia-smi --query-gpu=name,utilization.gpu,memory.used,memory.total --format=csv,noheader")
    mem = subprocess.getoutput("free -g | head -2")
    report = dict(
        created_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
        partition_cache=dict(path=str(A), total_gib=inv_a.get('total_gib'), files=len(inv_a['files'])),
        utility_cache=dict(path=str(B), total_gib=inv_b.get('total_gib'), files=len(inv_b['files'])),
        source_cache=dict(path=str(SRC), exists=SRC.exists(), size_gib=round(SRC.stat().st_size / 2**30, 3) if SRC.exists() else 0),
        comparison=dict(common_files=len(names), identical_files=identical,
                        partition_only=[n for n in names if n not in hashes.get('utility', {})],
                        utility_only=[n for n in names if n not in hashes.get('partition', {})],
                        details=comparison),
        dependency_files=deps[:200], run_references=run_refs,
        external=ext, network=net, df=du, gpu=gpu, mem=mem,
        cleanup_policy=dict(
            action='REPORT_ONLY_NO_DELETE',
            safe_candidate='If every common file is byte-identical and no active run/manifest requires the duplicate, one collab_s0 response-cache copy can be removed after a per-file md5/sha256 manifest and path re-pointing; this was NOT done.',
            never_delete=['research/runs/**', 'research/logs/**', 'research/references/**', 'research/score caches with curve.jsonl/summary.json/best.ckpt', 'any historical negative/failed run'],
            blocking_checks=['no active training process', 'manifest source paths re-pointed', 'input_hash/graph_hash re-verified', 'full file hash manifest', 'user explicit authorization']),
        test=False)
    (OUT / 'COLLAB_AUDIT.json').write_text(json.dumps(report, indent=2))
    print(json.dumps(dict(identical=identical, common=len(names), total_a=inv_a.get('total_gib'),
                          total_b=inv_b.get('total_gib'), network=net, df=du, gpu=gpu), indent=2))
    print('DONE', time.time() - started, flush=True)


if __name__ == '__main__':
    main()
