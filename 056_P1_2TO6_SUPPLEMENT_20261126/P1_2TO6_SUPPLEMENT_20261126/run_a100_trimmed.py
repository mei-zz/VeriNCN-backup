"""Trim warm savc_a100 cleanly to shard='a100_3gpu' (71 jobs, ~51 remaining) with 10 workers,
splitsize=32768, expandable_segments:True, websocket retry, and immediate `colab stop` on finish.
"""
import subprocess
import sys
import time
from pathlib import Path

COLAB = r"C:\Users\Administrator\.local\bin\colab.exe"
LOCAL_DIR = Path(r"E:\Z\P1_2TO6_SUPPLEMENT_20261126")
SESSION = "savc_a100"


def exec_retry(code_str, retries=4):
    for i in range(1, retries + 1):
        print(f"=== [a100_3gpu] exec attempt {i}/{retries} ===", flush=True)
        p = subprocess.run([COLAB, "exec", "-s", SESSION, "--timeout", "0"], input=code_str.encode("utf8"))
        if p.returncode == 0:
            return 0
        print(f"=== [a100_3gpu] rc={p.returncode}; retrying in 5s ===", flush=True)
        time.sleep(5.0)
    return p.returncode


def main():
    print("=== [1/4] Restarting warm A100 kernel cleanly (preserving all completed JSONs/hosts) ===", flush=True)
    subprocess.run([COLAB, "restart-kernel", "-s", SESSION], check=True)

    print("=== [2/4] Uploading OOM-proofed p1_models_and_ablations.py & p1_colab_tasks.py ===", flush=True)
    for fn in ("p1_models_and_ablations.py", "p1_colab_tasks.py"):
        subprocess.run([COLAB, "upload", "-s", SESSION, str(LOCAL_DIR / fn), f"/content/{fn}"], check=True)
        subprocess.run([COLAB, "upload", "-s", SESSION, str(LOCAL_DIR / fn), f"/content/p1_work/{fn}"], check=True)

    run_code = """
import importlib, os, sys, tarfile
from pathlib import Path
os.environ['PYTORCH_CUDA_ALLOC_CONF'] = 'expandable_segments:True'
WORK_DIR = Path('/content/p1_work')
for p in (str(WORK_DIR), str(WORK_DIR / 'bundle' / 'code')):
    if p not in sys.path:
        sys.path.insert(0, p)
import p1_models_and_ablations, p1_colab_tasks
importlib.reload(p1_models_and_ablations)
importlib.reload(p1_colab_tasks)
overall = p1_colab_tasks.run_all_lpt(WORK_DIR, max_workers=10, shard='a100_3gpu')
print('A100_3GPU_OVERALL:', overall['completed'], '/', overall['total_jobs'], 'failed=', overall['failed'], flush=True)
assert overall['failed'] == 0, f"A100 failures: {overall['failures'][:3]}"
out_tar = Path('/content/colab_a100_results.tar.gz')
with tarfile.open(out_tar, 'w:gz') as tf:
    for nm in ('p1_3_backbone_summary.json', 'p1_4b_retention_summary.json', 'p1_5c_seeds_summary.json', 'colab_overall_status.json'):
        f = WORK_DIR / nm
        assert f.exists(), f'Missing {f}'
        tf.add(f, arcname=nm)
print('A100_PACKAGED', out_tar, out_tar.stat().st_size, flush=True)
"""
    print("=== [3/4] Running trimmed 10-worker A100 shard (51 remaining jobs, 0 overlap with L4/V100) ===", flush=True)
    rc = exec_retry(run_code, retries=4)
    if rc == 0:
        print("=== [4/4] Downloading colab_a100_results.tar.gz & IMMEDIATELY stopping A100 ===", flush=True)
        dl = subprocess.run([COLAB, "download", "-s", SESSION, "/content/colab_a100_results.tar.gz", str(LOCAL_DIR / "colab_a100_results.tar.gz")])
        subprocess.run([COLAB, "stop", "-s", SESSION])
        subprocess.run([COLAB, "sessions"])
        subprocess.run([COLAB, "usage"])
        sys.exit(dl.returncode)
    else:
        print(f"=== A100 FAILED rc={rc}; STOPPING A100 ===", flush=True)
        subprocess.run([COLAB, "stop", "-s", SESSION])
        sys.exit(rc)


if __name__ == "__main__":
    main()
