"""Exact continuation of joint optimization: new optimizer seeds3..9 only."""
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ.setdefault(key,'2')
os.environ.setdefault('NUMBA_NUM_THREADS','4')
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
spec=importlib.util.spec_from_file_location('frozen_joint_optimization_kernel',ROOT/'L2_JOINT_OPTIMIZATION_20261019/runner.py')
k=importlib.util.module_from_spec(spec)
sys.modules[spec.name]=k
spec.loader.exec_module(k)
k.HERE=HERE

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('command',choices=('prepare','run'))
    ap.add_argument('--dataset',required=True,choices=k.DATASETS)
    ap.add_argument('--seed',type=int,choices=range(3,10),default=3)
    ap.add_argument('--arm',choices=k.ARMS,default='CONTRAST_JOINT')
    args=ap.parse_args()
    print(json.dumps(k.prepare(args.dataset) if args.command=='prepare' else k.run(args.dataset,args.seed,args.arm)))
