"""Finish the finite large-graph preflight while CiteSeer fits run."""
from pathlib import Path
import subprocess,sys
h=Path(__file__).resolve().parent
for arm in ['ROLE_RANDOM','FULL_EVENT']:
 if not (h/'collab/smoke'/arm/'SMOKE.json').exists():
  subprocess.run([sys.executable,str(h/'collab.py'),'smoke','--arm',arm],check=True)
