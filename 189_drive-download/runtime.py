"""Exact frozen-family runtime imports, without running a historical main."""
import os
for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:os.environ.setdefault(k,'3')
os.environ.setdefault('NUMBA_NUM_THREADS','8');os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import sys,importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
os.environ.setdefault('NUMBA_CACHE_DIR',str(HERE/'numba_cache'));sys.dont_write_bytecode=True
sys.path.insert(0,str(ROOT/'L3_MEMBER_CONDITIONAL100_20261022'))
sp=importlib.util.spec_from_file_location('member48_frozen',ROOT/'L3_MEMBER_CONDITIONAL100_20261022/runner.py');member=importlib.util.module_from_spec(sp);sys.modules[sp.name]=member;sp.loader.exec_module(member)
p=member.p;role=member.r;cover=member.q;make45=p.make
j=p.l.joint();formal=j.f;v=formal.runtime();sprint=v.p;frozen=sprint.f
