"""Restart warm A100 kernel, sync optimized 25KB .py modules, run full notebook, download & stop."""
import subprocess
import sys
from pathlib import Path

COLAB = r"C:\Users\Administrator\.local\bin\colab.exe"
LOCAL_DIR = Path(r"E:\Z\P1_2TO6_SUPPLEMENT_20261126")
SESSION = "savc_a100"

print("=== [1/4] Restarting kernel on warm A100 session ===", flush=True)
subprocess.run([COLAB, "restart-kernel", "-s", SESSION], check=True)

print("=== [2/4] Syncing optimized compat_sparse.py, p1_models_and_ablations.py, p1_colab_tasks.py ===", flush=True)
subprocess.run([COLAB, "upload", "-s", SESSION, str(LOCAL_DIR / "compat_sparse.py"), "/content/compat_sparse.py"], check=True)
subprocess.run([COLAB, "upload", "-s", SESSION, str(LOCAL_DIR / "p1_models_and_ablations.py"), "/content/p1_models_and_ablations.py"], check=True)
subprocess.run([COLAB, "upload", "-s", SESSION, str(LOCAL_DIR / "p1_colab_tasks.py"), "/content/p1_colab_tasks.py"], check=True)
subprocess.run([COLAB, "upload", "-s", SESSION, str(LOCAL_DIR / "compat_sparse.py"), "/content/p1_work/compat_sparse.py"], check=True)
subprocess.run([COLAB, "upload", "-s", SESSION, str(LOCAL_DIR / "p1_models_and_ablations.py"), "/content/p1_work/p1_models_and_ablations.py"], check=True)
subprocess.run([COLAB, "upload", "-s", SESSION, str(LOCAL_DIR / "p1_colab_tasks.py"), "/content/p1_work/p1_colab_tasks.py"], check=True)

print("=== [2.5/4] Quick 10s speed verification on Amazon_Computers ===", flush=True)
subprocess.run([COLAB, "exec", "-s", SESSION, "--timeout", "120", "-f", str(LOCAL_DIR / "profile_a100.py")], check=True)

print("=== [3/4] Running p1_colab_runner.ipynb on A100 (timeout=0) ===", flush=True)
exec_proc = subprocess.run([COLAB, "exec", "-s", SESSION, "--timeout", "0", "-f", str(LOCAL_DIR / "p1_colab_runner.ipynb")])
if exec_proc.returncode == 0:
    print("=== [4/4] Downloading colab_a100_results.tar.gz & IMMEDIATELY stopping A100 ===", flush=True)
    dl_proc = subprocess.run([COLAB, "download", "-s", SESSION, "/content/colab_a100_results.tar.gz", str(LOCAL_DIR / "colab_a100_results.tar.gz")])
    subprocess.run([COLAB, "stop", "-s", SESSION])
    subprocess.run([COLAB, "sessions"])
    subprocess.run([COLAB, "usage"])
    sys.exit(dl_proc.returncode)
else:
    print(f"=== FAILED rc={exec_proc.returncode} ===", flush=True)
    sys.exit(exec_proc.returncode)
