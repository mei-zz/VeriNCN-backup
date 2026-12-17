"""Detached V100 native C++ torch_sparse relief runner for shard='v100_relief' (57 jobs / 228 fits).
Runs Coauthor_CS p1_4b_retention (15 jobs) + 6-dataset p1_5c_seeds (42 jobs) at 0 Colab CU cost!
"""
import json
import os
import subprocess
import sys
import tarfile
from pathlib import Path

ROOT = Path("/home/zhoulihui/p1_2to6_supplement_20261126")
WORK = ROOT / "v100_relief_work"


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    bundle_link = WORK / "bundle"
    if not bundle_link.exists():
        bundle_link.symlink_to(ROOT / "colab_bundle_stage")
    for fn in ("compat_sparse.py", "p1_models_and_ablations.py", "p1_colab_tasks.py"):
        dst = WORK / fn
        if dst.exists() or dst.is_symlink():
            dst.unlink()
        dst.symlink_to(ROOT / fn)

    sys.path.insert(0, str(WORK))
    sys.path.insert(0, str(WORK / "bundle" / "code"))
    import p1_colab_tasks

    overall = p1_colab_tasks.run_all_lpt(WORK, max_workers=3, shard="v100_relief")
    out_tar = ROOT / "v100_relief_results.tar.gz"
    with tarfile.open(out_tar, "w:gz") as tf:
        for nm in ("p1_4b_retention_summary.json", "p1_5c_seeds_summary.json", "colab_overall_status.json"):
            f = WORK / nm
            if f.exists():
                tf.add(f, arcname=nm)
    (ROOT / "STATUS_V100_RELIEF.json").write_text(json.dumps(overall, indent=2), encoding="utf8")
    print("V100_RELIEF_COMPLETE", out_tar, overall["completed"], "/", overall["total_jobs"], "failed=", overall["failed"], flush=True)


if __name__ == "__main__":
    if "--detach" in sys.argv:
        py = "/home/zhoulihui/anaconda3/envs/mei_env/bin/python"
        log = (ROOT / "v100_relief.log").open("w", encoding="utf8")
        p = subprocess.Popen(
            [py, str(ROOT / "run_v100_relief.py")],
            cwd=str(ROOT),
            stdin=subprocess.DEVNULL,
            stdout=log,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
        print("LAUNCHED_V100_RELIEF_PID", p.pid)
    else:
        main()
