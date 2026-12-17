"""Upload 16MB extra_6_hosts in 3MB parallel chunks + updated .py modules, run 12-worker A100 notebook, download & immediately stop VM."""
import concurrent.futures
import subprocess
import sys
import time
from pathlib import Path

COLAB = r"C:\Users\Administrator\.local\bin\colab.exe"
LOCAL_DIR = Path(r"E:\Z\P1_2TO6_SUPPLEMENT_20261126")
SESSION = "savc_a100"
CHUNK = 3 * 1024 * 1024


def up(pair):
    lp, rp = pair
    for _ in range(3):
        p = subprocess.run([COLAB, "upload", "-s", SESSION, str(lp), rp], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if p.returncode == 0:
            print(f"[UP OK] {lp.name}", flush=True)
            return True
        time.sleep(1.5)
    return False


def main():
    print("=== [1/5] Restarting warm A100 kernel ===", flush=True)
    subprocess.run([COLAB, "restart-kernel", "-s", SESSION], check=True)

    eh = LOCAL_DIR / "extra_6_hosts.tar.gz"
    cdir = LOCAL_DIR / "_eh_chunks"
    cdir.mkdir(exist_ok=True)
    for old in cdir.glob("eh_*"):
        old.unlink()
    raw = eh.read_bytes()
    uploads = [
        (LOCAL_DIR / "compat_sparse.py", "/content/compat_sparse.py"),
        (LOCAL_DIR / "p1_models_and_ablations.py", "/content/p1_models_and_ablations.py"),
        (LOCAL_DIR / "p1_colab_tasks.py", "/content/p1_colab_tasks.py"),
    ]
    for i, off in enumerate(range(0, len(raw), CHUNK)):
        cp = cdir / f"eh_{i:02d}"
        cp.write_bytes(raw[off : off + CHUNK])
        uploads.append((cp, f"/content/eh_{i:02d}"))

    print(f"=== [2/5] Parallel uploading 3 .py modules + 16MB extra_6_hosts ({len(uploads)} files) ===", flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        assert all(pool.map(up, uploads)), "Upload failed"

    reasm = (
        "import glob, os\n"
        "ps = sorted(glob.glob('/content/eh_*'))\n"
        "with open('/content/extra_6_hosts.tar.gz', 'wb') as f:\n"
        "    for p in ps:\n"
        "        f.write(open(p, 'rb').read())\n"
        "        os.remove(p)\n"
        "print('EXTRA_HOSTS_READY', os.path.getsize('/content/extra_6_hosts.tar.gz'))\n"
    )
    subprocess.run([COLAB, "exec", "-s", SESSION, "--timeout", "120"], input=reasm.encode("utf8"), check=True)

    print("=== [3/5] Running 12-worker full-power A100 notebook (7 stages / 863 fits, timeout=0) ===", flush=True)
    exec_proc = subprocess.run([COLAB, "exec", "-s", SESSION, "--timeout", "0", "-f", str(LOCAL_DIR / "p1_colab_runner.ipynb")])
    if exec_proc.returncode == 0:
        print("=== [4/5] Downloading colab_a100_results.tar.gz ===", flush=True)
        dl = subprocess.run([COLAB, "download", "-s", SESSION, "/content/colab_a100_results.tar.gz", str(LOCAL_DIR / "colab_a100_results.tar.gz")])
        print("=== [5/5] IMMEDIATELY SHUTTING DOWN Colab A100 ===", flush=True)
        subprocess.run([COLAB, "stop", "-s", SESSION])
        subprocess.run([COLAB, "sessions"])
        subprocess.run([COLAB, "usage"])
        sys.exit(dl.returncode)
    else:
        print(f"=== NOTEBOOK EXITED rc={exec_proc.returncode} ===", flush=True)
        sys.exit(exec_proc.returncode)


if __name__ == "__main__":
    main()
