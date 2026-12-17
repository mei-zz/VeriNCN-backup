import os, sys, tarfile

SRC = r"E:/我的资料库/Documents/Downloads/DCDLP-main"
DST = r"E:/Z/PAPER_INNOVATION_SNAPSHOT_20261021/experiments/upload_code.tar.gz"
DIRS = [
    "PAPER_OGBL_COLLAB_20261019",
    "L3_RESP_SET_COLLAB100_20261021",
    "PAPER_CONTEXT_CONTRAST_20261017",
    "LINKMOE_ROUTING_20261018",
    "HYPERGRAPH_RESEARCH/R_HSPE_BENCHMARK_V17_3",
]

def filt(ti):
    if "__pycache__" in ti.name or ti.name.endswith(".pyc"):
        return None
    return ti

with tarfile.open(DST, "w:gz", compresslevel=3) as tf:
    for d in DIRS:
        p = os.path.join(SRC, d)
        tf.add(p, arcname=d, filter=filt)
print("done", os.path.getsize(DST) / 2**20, "MiB")
