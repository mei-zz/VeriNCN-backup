"""Autonomous Colab L4 shard runner with isolated --config, 3MB parallel upload, websocket retry,
and guaranteed immediate `colab stop` upon finishing its shard.
"""
import argparse
import concurrent.futures
import subprocess
import sys
import time
from pathlib import Path

COLAB = r"C:\Users\Administrator\.local\bin\colab.exe"
LOCAL_DIR = Path(r"E:\Z\P1_2TO6_SUPPLEMENT_20261126")
CHUNK = 3 * 1024 * 1024


def colab_cmd(cfg_path, *args):
    return [COLAB, "--config", str(cfg_path)] + list(args)


def upload_one(item):
    cfg_path, session, lp, rp = item
    for _ in range(3):
        p = subprocess.run(colab_cmd(cfg_path, "upload", "-s", session, str(lp), rp), stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if p.returncode == 0:
            return True, lp.name, ""
        time.sleep(1.5)
    return False, lp.name, p.stdout.decode("utf8", "replace")


def exec_with_retry(cfg_path, session, code_str: str, timeout: int = 0, retries: int = 4) -> int:
    for attempt in range(1, retries + 1):
        print(f"=== [{session}] exec attempt {attempt}/{retries} ===", flush=True)
        proc = subprocess.run(
            colab_cmd(cfg_path, "exec", "-s", session, "--timeout", str(timeout)),
            input=code_str.encode("utf8"),
        )
        if proc.returncode == 0:
            return 0
        print(f"=== [{session}] exec rc={proc.returncode} on attempt {attempt}; waiting 5s before retry ===", flush=True)
        time.sleep(5.0)
    return proc.returncode


def chunk_and_upload(cfg_path, session, local_tar: Path, remote_prefix: str, remote_final: str, cdir: Path):
    cdir.mkdir(exist_ok=True)
    for old in cdir.glob(f"{remote_prefix}_*"):
        old.unlink()
    raw = local_tar.read_bytes()
    jobs = []
    for i, off in enumerate(range(0, len(raw), CHUNK)):
        cp = cdir / f"{remote_prefix}_{i:03d}"
        cp.write_bytes(raw[off : off + CHUNK])
        jobs.append((cfg_path, session, cp, f"/content/{remote_prefix}_{i:03d}"))
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        res = list(pool.map(upload_one, jobs))
    bad = [x for x in res if not x[0]]
    assert not bad, f"Upload failed: {bad}"
    code = (
        f"import glob, os\n"
        f"ps = sorted(glob.glob('/content/{remote_prefix}_*'))\n"
        f"with open('{remote_final}', 'wb') as out:\n"
        f"    for p in ps:\n"
        f"        out.write(open(p, 'rb').read()); os.remove(p)\n"
        f"print('ASSEMBLED {remote_final}', os.path.getsize('{remote_final}'))\n"
    )
    rc = exec_with_retry(cfg_path, session, code, timeout=120, retries=3)
    assert rc == 0, f"Assemble failed for {remote_final}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shard", choices=("l4_a", "l4_b"), required=True)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--reuse-existing", action="store_true")
    args = ap.parse_args()

    shard = args.shard
    session = f"savc_{shard}"
    cfg_path = LOCAL_DIR / f"cfg_{shard}.json"
    cdir = LOCAL_DIR / f"_chunks_{shard}"
    t0 = time.time()

    if not args.reuse_existing:
        print(f"=== [{shard}] Provisioning Colab L4 ({session}) ===", flush=True)
        subprocess.run(colab_cmd(cfg_path, "new", "-s", session, "--gpu", "L4"), check=True)
    else:
        print(f"=== [{shard}] Reusing already-provisioned & uploaded L4 session ({session}) ===", flush=True)

    try:
        py_items = [
            (cfg_path, session, LOCAL_DIR / "compat_sparse.py", "/content/compat_sparse.py"),
            (cfg_path, session, LOCAL_DIR / "p1_models_and_ablations.py", "/content/p1_models_and_ablations.py"),
            (cfg_path, session, LOCAL_DIR / "p1_colab_tasks.py", "/content/p1_colab_tasks.py"),
        ]
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
            assert all(x[0] for x in pool.map(upload_one, py_items))

        if shard == "l4_a":
            if not args.reuse_existing:
                chunk_and_upload(cfg_path, session, LOCAL_DIR / "colab_bundle.tar.gz", "b_a", "/content/colab_bundle.tar.gz", cdir)
                chunk_and_upload(cfg_path, session, LOCAL_DIR / "extra_6_hosts.tar.gz", "e_a", "/content/extra_6_hosts.tar.gz", cdir)
            expected = "['p1_2_ladder_summary.json', 'p1_5_tau_summary.json', 'p1_5_mu_dense_summary.json', 'p1_2c_sub_summary.json', 'colab_overall_status.json']"
        else:
            if not args.reuse_existing:
                chunk_and_upload(cfg_path, session, LOCAL_DIR / "colab_bundle_nohosts.tar.gz", "b_b", "/content/colab_bundle.tar.gz", cdir)
            expected = "['p1_4b_retention_summary.json', 'p1_5c_seeds_summary.json', 'colab_overall_status.json']"

        print(f"=== [{shard}] Ready in {time.time()-t0:.1f}s; starting L4 execution ({args.workers} workers) ===", flush=True)
        run_code = f"""
import os, subprocess, sys, tarfile, shutil, importlib, json
from pathlib import Path
WORK_DIR = Path('/content/p1_work')
WORK_DIR.mkdir(parents=True, exist_ok=True)
print('[{shard}] GPU:', subprocess.check_output(['nvidia-smi', '--query-gpu=name,memory.total', '--format=csv,noheader']).decode().strip(), 'CPUs:', os.cpu_count(), flush=True)
if not (WORK_DIR / 'bundle' / 'datasets' / 'meta_hashes.json').exists():
    with tarfile.open('/content/colab_bundle.tar.gz', 'r:gz') as tf:
        tf.extractall(WORK_DIR)
if Path('/content/extra_6_hosts.tar.gz').exists() and not (WORK_DIR / 'bundle' / 'hosts' / 'Coauthor_CS_B0_e50_s0' / 'best.ckpt').exists():
    (WORK_DIR / 'bundle' / 'hosts').mkdir(parents=True, exist_ok=True)
    with tarfile.open('/content/extra_6_hosts.tar.gz', 'r:gz') as tf:
        tf.extractall(WORK_DIR / 'bundle' / 'hosts')
for fn in ('compat_sparse.py', 'p1_models_and_ablations.py', 'p1_colab_tasks.py'):
    shutil.copy2(Path('/content') / fn, WORK_DIR / fn)
try:
    import torch_geometric
except Exception:
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'torch_geometric'], check=True)
for p in (str(WORK_DIR), str(WORK_DIR / 'bundle' / 'code')):
    if p not in sys.path:
        sys.path.insert(0, p)
import p1_models_and_ablations, p1_colab_tasks
importlib.reload(p1_models_and_ablations)
importlib.reload(p1_colab_tasks)
n_w = min({args.workers}, max(4, os.cpu_count() or 8))
overall = p1_colab_tasks.run_all_lpt(WORK_DIR, max_workers=n_w, shard='{shard}')
assert overall['failed'] == 0, f"Shard {shard} failed: {{overall['failures'][:3]}}"
out_tar = Path('/content/colab_{shard}_results.tar.gz')
with tarfile.open(out_tar, 'w:gz') as tf:
    for nm in {expected}:
        f = WORK_DIR / nm
        assert f.exists(), f'Missing {{f}}'
        tf.add(f, arcname=nm)
print('[{shard}] PACKAGED', out_tar, out_tar.stat().st_size, flush=True)
"""
        rc = exec_with_retry(cfg_path, session, run_code, timeout=0, retries=4)
        if rc == 0:
            dl = subprocess.run(
                colab_cmd(cfg_path, "download", "-s", session, f"/content/colab_{shard}_results.tar.gz", str(LOCAL_DIR / f"colab_{shard}_results.tar.gz"))
            )
            print(f"=== [{shard}] DOWNLOADED rc={dl.returncode}; IMMEDIATELY STOPPING {session} ===", flush=True)
            subprocess.run(colab_cmd(cfg_path, "stop", "-s", session))
            sys.exit(dl.returncode)
        else:
            print(f"=== [{shard}] EXEC FAILED rc={rc}; STOPPING {session} TO PREVENT LEAK ===", flush=True)
            subprocess.run(colab_cmd(cfg_path, "stop", "-s", session))
            sys.exit(rc)
    except Exception as exc:
        print(f"=== [{shard}] EXCEPTION: {exc}; STOPPING {session} ===", flush=True)
        subprocess.run(colab_cmd(cfg_path, "stop", "-s", session))
        raise


if __name__ == "__main__":
    main()
