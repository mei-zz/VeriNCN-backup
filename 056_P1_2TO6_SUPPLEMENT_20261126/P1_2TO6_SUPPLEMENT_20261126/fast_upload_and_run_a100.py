"""Fast parallel chunked uploader + notebook runner + guaranteed A100 auto-shutdown.

Splits colab_bundle.tar.gz into 3 MB chunks and uploads in parallel via 6 concurrent
`colab upload` workers (eliminating single-73MB-PUT proxy stalls), reassembles &
runs p1_colab_runner.ipynb on A100, downloads colab_a100_results.tar.gz, and
immediately executes `colab stop -s savc_a100` on success.
"""
import concurrent.futures
import os
import subprocess
import sys
import time
from pathlib import Path

COLAB = r"C:\Users\Administrator\.local\bin\colab.exe"
LOCAL_DIR = Path(r"E:\Z\P1_2TO6_SUPPLEMENT_20261126")
SESSION = "savc_a100"
CHUNK_SIZE = 3 * 1024 * 1024  # 3 MB raw -> 4 MB base64 (safe for all proxies)


def run_cmd(args, timeout=None):
    return subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)


def upload_one(pair):
    local_p, remote_p = pair
    t0 = time.time()
    for attempt in range(3):
        proc = run_cmd([COLAB, "upload", "-s", SESSION, str(local_p), remote_p], timeout=180)
        if proc.returncode == 0:
            sz_mb = local_p.stat().st_size / (1024 * 1024)
            dt = max(time.time() - t0, 0.01)
            print(f"[UP OK] {local_p.name} ({sz_mb:.2f} MB) in {dt:.1f}s ({sz_mb/dt:.2f} MB/s)", flush=True)
            return True, local_p.name, ""
        time.sleep(2.0)
    return False, local_p.name, proc.stdout.decode("utf8", "replace")


def main():
    t_start = time.time()
    bundle = LOCAL_DIR / "colab_bundle.tar.gz"
    parts_dir = LOCAL_DIR / "_bundle_chunks"
    parts_dir.mkdir(exist_ok=True)
    for old in parts_dir.glob("part_*"):
        old.unlink()

    data = bundle.read_bytes()
    parts = []
    for idx, off in enumerate(range(0, len(data), CHUNK_SIZE)):
        p = parts_dir / f"part_{idx:03d}"
        p.write_bytes(data[off : off + CHUNK_SIZE])
        parts.append((p, f"/content/part_{idx:03d}"))

    py_files = [
        (LOCAL_DIR / "compat_sparse.py", "/content/compat_sparse.py"),
        (LOCAL_DIR / "p1_models_and_ablations.py", "/content/p1_models_and_ablations.py"),
        (LOCAL_DIR / "p1_colab_tasks.py", "/content/p1_colab_tasks.py"),
    ]
    all_uploads = py_files + parts
    print(f"=== Uploading {len(all_uploads)} files ({len(data)/(1024*1024):.2f} MB in {len(parts)} x 3MB chunks) with 6 threads ===", flush=True)

    failed = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        for ok, name, err in pool.map(upload_one, all_uploads):
            if not ok:
                failed.append((name, err))
    if failed:
        print("UPLOAD_FAILED:", failed, flush=True)
        sys.exit(2)

    print(f"=== All uploads finished in {time.time()-t_start:.1f}s; reassembling /content/colab_bundle.tar.gz ===", flush=True)
    reassemble_code = (
        "import glob, os\n"
        "parts = sorted(glob.glob('/content/part_*'))\n"
        "with open('/content/colab_bundle.tar.gz', 'wb') as out:\n"
        "    for p in parts:\n"
        "        out.write(open(p, 'rb').read())\n"
        "        os.remove(p)\n"
        "print('REASSEMBLED_BYTES', os.path.getsize('/content/colab_bundle.tar.gz'), 'from', len(parts), 'parts')\n"
    )
    proc = subprocess.run([COLAB, "exec", "-s", SESSION, "--timeout", "120"], input=reassemble_code.encode("utf8"))
    if proc.returncode != 0:
        print("REASSEMBLE_FAILED rc=", proc.returncode, flush=True)
        sys.exit(3)

    print("=== Executing p1_colab_runner.ipynb on Colab A100 (live streaming, timeout=0) ===", flush=True)
    exec_proc = subprocess.run([COLAB, "exec", "-s", SESSION, "--timeout", "0", "-f", str(LOCAL_DIR / "p1_colab_runner.ipynb")])
    if exec_proc.returncode == 0:
        print("=== Downloading /content/colab_a100_results.tar.gz ===", flush=True)
        dl_proc = subprocess.run([COLAB, "download", "-s", SESSION, "/content/colab_a100_results.tar.gz", str(LOCAL_DIR / "colab_a100_results.tar.gz")])
        print("=== IMMEDIATELY SHUTTING DOWN Colab A100 session ===", flush=True)
        subprocess.run([COLAB, "stop", "-s", SESSION])
        subprocess.run([COLAB, "sessions"])
        subprocess.run([COLAB, "usage"])
        sys.exit(dl_proc.returncode)
    else:
        print(f"=== NOTEBOOK FAILED rc={exec_proc.returncode} (session kept briefly for immediate fix/retry) ===", flush=True)
        sys.exit(exec_proc.returncode)


if __name__ == "__main__":
    main()
