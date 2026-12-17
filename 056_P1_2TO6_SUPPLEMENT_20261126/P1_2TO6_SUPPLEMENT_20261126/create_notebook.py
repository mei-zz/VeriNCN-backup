"""Builds full-power 12-worker Colab A100 notebook entrypoint p1_colab_runner.ipynb (863 fits across 7 stages)."""
import json
from pathlib import Path

cells = [
    (
        "markdown",
        "# VeriNCN P1-2 ~ P1-5 Full-Power 12-Worker Colab A100 Runner (Strict Validation Only `test=False`)\n\n"
        "- Runs **ALL 7 non-collab P1 stages (188 jobs / 863 fits)** on A100-40GB with **12 persistent CUDA workers** + LPT scheduling + TF32.\n"
        "- V100 concurrently handles ONLY `ogbl_collab` (already local on V100) + finished `P1-4a / P1-6a / P1-6b`.",
    ),
    (
        "code",
        "# @title Cell 1: Verify A100, Unpack Bundle + Extra 6 Hosts into /content/p1_work\n"
        "import os, subprocess, sys, tarfile, shutil\n"
        "from pathlib import Path\n\n"
        "WORK_DIR = Path('/content/p1_work')\n"
        "WORK_DIR.mkdir(parents=True, exist_ok=True)\n"
        "print('GPU:', subprocess.check_output(['nvidia-smi', '--query-gpu=name,memory.total', '--format=csv,noheader']).decode().strip())\n"
        "print('CPUs:', os.cpu_count())\n\n"
        "LOCAL_ARCHIVE = Path('/content/colab_bundle.tar.gz')\n"
        "if not (WORK_DIR / 'bundle' / 'datasets' / 'meta_hashes.json').exists():\n"
        "    if not LOCAL_ARCHIVE.exists():\n"
        "        from google.colab import drive\n"
        "        drive.mount('/content/drive', force_remount=False)\n"
        "        shutil.copy2('/content/drive/MyDrive/SAVC_P1/colab_bundle.tar.gz', LOCAL_ARCHIVE)\n"
        "    with tarfile.open(LOCAL_ARCHIVE, 'r:gz') as tf:\n"
        "        tf.extractall(WORK_DIR)\n\n"
        "EXTRA_HOSTS = Path('/content/extra_6_hosts.tar.gz')\n"
        "if EXTRA_HOSTS.exists():\n"
        "    with tarfile.open(EXTRA_HOSTS, 'r:gz') as tf:\n"
        "        tf.extractall(WORK_DIR / 'bundle' / 'hosts')\n"
        "    print('Unpacked extra 6 hosts (Coauthor_CS + Chameleon) into bundle/hosts')\n\n"
        "try:\n"
        "    import torch_geometric\n"
        "except Exception:\n"
        "    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'torch_geometric'], check=True)\n"
        "print('CELL_1_READY')",
    ),
    (
        "code",
        "# @title Cell 2: Reload Modular .py Engines & Verify 8-Dataset SHA-256 Hashes\n"
        "import importlib, json, shutil, sys, torch\n"
        "from pathlib import Path\n\n"
        "WORK_DIR = Path('/content/p1_work')\n"
        "for fname in ('compat_sparse.py', 'p1_models_and_ablations.py', 'p1_colab_tasks.py'):\n"
        "    src = Path('/content') / fname\n"
        "    if src.exists():\n"
        "        shutil.copy2(src, WORK_DIR / fname)\n\n"
        "for p in (str(WORK_DIR), str(WORK_DIR / 'bundle' / 'code')):\n"
        "    if p not in sys.path:\n"
        "        sys.path.insert(0, p)\n\n"
        "import compat_sparse, p1_models_and_ablations, p1_colab_tasks\n"
        "importlib.reload(compat_sparse)\n"
        "importlib.reload(p1_models_and_ablations)\n"
        "importlib.reload(p1_colab_tasks)\n"
        "print('USING_COMPAT_SPARSE:', p1_models_and_ablations.USING_COMPAT_SPARSE)\n"
        "meta = json.loads((WORK_DIR / 'bundle' / 'datasets' / 'meta_hashes.json').read_text())\n"
        "for ds in meta:\n"
        "    p1_colab_tasks.load_bundle_dataset(ds, torch.device('cpu'), WORK_DIR)\n"
        "print('HASH_VERIFIED_ALL_8_DATASETS_STRICT_VAL_ONLY')",
    ),
    (
        "code",
        "# @title Cell 3: Run ALL 7 Non-Collab P1 Stages (188 Jobs / 863 Fits) with 12 Workers on A100\n"
        "import os\n"
        "n_workers = min(12, max(8, os.cpu_count() or 12))\n"
        "print('Launching full-power A100 LPT pool with max_workers =', n_workers)\n"
        "overall = p1_colab_tasks.run_all_lpt(WORK_DIR, max_workers=n_workers)\n"
        "print('OVERALL:', overall['completed'], '/', overall['total_jobs'], 'failed=', overall['failed'], 'elapsed=', overall['elapsed_seconds'], 's')\n"
        "if overall['failed'] > 0:\n"
        "    print('FAILURES:', overall['failures'][:5])\n"
        "assert overall['failed'] == 0, f\"Colab run had {overall['failed']} failed jobs!\"",
    ),
    (
        "code",
        "# @title Cell 4: Pack All 7 Stage Summaries into /content/colab_a100_results.tar.gz\n"
        "import tarfile, shutil\n"
        "from pathlib import Path\n\n"
        "out_tar = Path('/content/colab_a100_results.tar.gz')\n"
        "names = [\n"
        "    'p1_2_ladder_summary.json',\n"
        "    'p1_5_tau_summary.json',\n"
        "    'p1_5_mu_dense_summary.json',\n"
        "    'p1_2c_sub_summary.json',\n"
        "    'p1_3_backbone_summary.json',\n"
        "    'p1_4b_retention_summary.json',\n"
        "    'p1_5c_seeds_summary.json',\n"
        "    'colab_overall_status.json',\n"
        "]\n"
        "with tarfile.open(out_tar, 'w:gz') as tf:\n"
        "    for nm in names:\n"
        "        f = WORK_DIR / nm\n"
        "        assert f.exists(), f'Missing summary: {f}'\n"
        "        tf.add(f, arcname=nm)\n"
        "print('COLAB_RESULTS_PACKAGED', out_tar, out_tar.stat().st_size, 'bytes')",
    ),
]

nb = {
    "nbformat": 4,
    "nbformat_minor": 5,
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.11"},
        "colab": {"provenance": [], "gpuType": "A100"},
    },
    "cells": [
        {
            "cell_type": ctype,
            "metadata": {},
            "source": [line + "\n" for line in src.splitlines()],
            **({"execution_count": None, "outputs": []} if ctype == "code" else {}),
        }
        for ctype, src in cells
    ],
}

out_path = Path("E:/Z/P1_2TO6_SUPPLEMENT_20261126/p1_colab_runner.ipynb")
out_path.write_text(json.dumps(nb, indent=2, ensure_ascii=False) + "\n", encoding="utf8")
print("WROTE_NOTEBOOK", out_path)
