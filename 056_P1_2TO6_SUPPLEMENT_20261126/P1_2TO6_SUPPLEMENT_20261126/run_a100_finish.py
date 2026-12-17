"""Resume IDLE warm savc_a100 cleanly (skips all completed JSONs in 0.5s), finish remaining ~25 tiny jobs,
download colab_a100_results.tar.gz, and IMMEDIATELY run `colab stop -s savc_a100`.
"""
import subprocess
import sys
from pathlib import Path

COLAB = r"C:\Users\Administrator\.local\bin\colab.exe"
LOCAL_DIR = Path(r"E:\Z\P1_2TO6_SUPPLEMENT_20261126")
SESSION = "savc_a100"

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

print("=== [1/3] Restarting wedged kernel on savc_a100 (preserving all saved JSONs) ===", flush=True)
subprocess.run([COLAB, "restart-kernel", "-s", SESSION], check=True)
print("=== [2/3] Resuming savc_a100 (final ~20 tiny jobs, ~3-4 min) ===", flush=True)
p = subprocess.run([COLAB, "exec", "-s", SESSION, "--timeout", "300"], input=run_code.encode("utf8"))
if p.returncode == 0:
    dl = subprocess.run([COLAB, "download", "-s", SESSION, "/content/colab_a100_results.tar.gz", str(LOCAL_DIR / "colab_a100_results.tar.gz")])
    print("=== A100 DONE! IMMEDIATELY STOPPING savc_a100 ===", flush=True)
    subprocess.run([COLAB, "stop", "-s", SESSION])
    subprocess.run([COLAB, "sessions"])
    subprocess.run([COLAB, "usage"])
    sys.exit(dl.returncode)
else:
    print(f"=== A100 EXEC RC={p.returncode} ===", flush=True)
    sys.exit(p.returncode)
