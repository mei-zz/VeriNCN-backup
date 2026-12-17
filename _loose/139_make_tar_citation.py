import os, tarfile, time

SRC = r"E:/我的资料库/Documents/Downloads/DCDLP-main"
DST = r"E:/Z/PAPER_INNOVATION_SNAPSHOT_20261021/experiments/citation_bundle.tar.gz"

TOP_DIRS = [
    "PAPER_THREE_INNOVATIONS_FINAL_20261017",
    "PAPER_FINAL_EXPERIMENTS",
    "PAPER_CONTEXT_CONTRAST_20261017",
    "PAPER_BUDDY_BASELINE_20261018",
    "HYPERGRAPH_RESEARCH/PAPER_FINAL_EXPERIMENTS",
    "HYPERGRAPH_RESEARCH/DSR_V32",
    "L1_IN_NEW_FUSION_20261019",
    "L2_JOINT_OPTIMIZATION_20261019",
    "L2_JOINT_CONFIRM_20261019",
    "L2_COMPONENT_ABLATION_20261019",
    "L3_SECOND_ORDER_CONTRAST_COLLAB_20261019",
    "L3_RESPONSE_GRAPH100_20261021",
    "L3_RAW_SET_CONTROL100_20261021",
    "L3_LOO_TEN100_20261021",
    "SOC_EXTERNAL_LONG100_20261020",
    "SOC_ATTRIBUTION100_20261020",
    "result/PAPER_FINAL_EXPERIMENTS/runtime/dsr32/data",
    "result/PAPER_FINAL_EXPERIMENTS/runtime/dsr32/features",
    "result/PAPER_FINAL_EXPERIMENTS/runtime/dsr32/router_features",
    "result/PAPER_FINAL_EXPERIMENTS/runtime/dsr32/sealed_inputs",
    "result/PAPER_FINAL_EXPERIMENTS/runtime/dsr32/splits",
    "result/PAPER_FINAL_EXPERIMENTS/runtime/dsr32/training/FINAL",
    "result/PAPER_FINAL_EXPERIMENTS/00_FREEZE",
    "result/PAPER_FINAL_EXPERIMENTS/12_AUDIT",
    "result/innovation2/PBD_V30B/LOCAL_SOURCE_MANIFEST.json",
]

SKIP_PARTS = {"__pycache__", "test", "SPLIT_320032", "SPLIT_320033", "SPLIT_320034"}

def filt(ti):
    parts = ti.name.split("/")
    if any(p in SKIP_PARTS for p in parts):
        return None
    if ti.name.endswith((".pyc", ".zip")):
        return None
    return ti

n = 0
t0 = time.time()
with tarfile.open(DST, "w:gz", compresslevel=1) as tf:
    for d in TOP_DIRS:
        p = os.path.join(SRC, d)
        if not os.path.exists(p):
            print("MISSING", d, flush=True)
            continue
        tf.add(p, arcname=d, filter=filt)
        n += 1
        print(f"[{n}/{len(TOP_DIRS)}] {d} {os.path.getsize(DST)/2**20:.0f} MiB {time.time()-t0:.0f}s", flush=True)
print("done", os.path.getsize(DST) / 2**20, "MiB")
