"""Tiny detached launcher for controller_v100_p1.py on V100."""
import subprocess
from pathlib import Path

root = Path("/home/zhoulihui/p1_2to6_supplement_20261126")
py = "/home/zhoulihui/anaconda3/envs/mei_env/bin/python"
log = (root / "controller.log").open("w", encoding="utf8")
p = subprocess.Popen(
    [py, str(root / "controller_v100_p1.py")],
    cwd=str(root),
    stdin=subprocess.DEVNULL,
    stdout=log,
    stderr=subprocess.STDOUT,
    start_new_session=True,
)
print("LAUNCHED_V100_PID", p.pid)
