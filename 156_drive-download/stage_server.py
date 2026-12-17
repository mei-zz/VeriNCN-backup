"""Assemble a minimal server work tree for the citation RESP_SET pipeline."""
import os, shutil, sys
SRC = r'E:\我的资料库\Documents\Downloads\DCDLP-main'
ARC = r'E:\Z\后续实验结果_20261018'
SNAP = r'E:\Z\PAPER_INNOVATION_SNAPSHOT-2'
DST = r'E:\Z\RESP_STAGE'

def copytree(src, dst, ignore=None):
    if not os.path.exists(src):
        print('MISSING', src); return
    if os.path.exists(dst):
        shutil.rmtree(dst)
    shutil.copytree(src, dst, ignore=ignore or shutil.ignore_patterns('__pycache__', '*.pyc'))
    print('COPIED', src, '->', dst)

def copyfile(src, dst):
    if not os.path.exists(src):
        print('MISSING', src); return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)
    print('FILE', src, '->', dst)

def main():
    if os.path.exists(DST):
        shutil.rmtree(DST)
    os.makedirs(DST)
    # core source
    copytree(os.path.join(SRC, 'src'), os.path.join(DST, 'src'))
    copytree(os.path.join(SRC, 'PAPER_CONTEXT_CONTRAST_20261017'), os.path.join(DST, 'PAPER_CONTEXT_CONTRAST_20261017'))
    copytree(os.path.join(SRC, 'LINKMOE_ROUTING_20261018'), os.path.join(DST, 'LINKMOE_ROUTING_20261018'))
    copytree(os.path.join(SRC, 'PAPER_MECHANISM_120_20261017'), os.path.join(DST, 'PAPER_MECHANISM_120_20261017'))
    # paper three
    pt = os.path.join(DST, 'PAPER_THREE_INNOVATIONS_FINAL_20261017')
    os.makedirs(os.path.join(pt, 'common_inputs'), exist_ok=True)
    os.makedirs(os.path.join(pt, 'context_cache'), exist_ok=True)
    for name in ['common.py', 'protocol.json', 'SOURCE_FREEZE.json']:
        copyfile(os.path.join(SRC, 'PAPER_THREE_INNOVATIONS_FINAL_20261017', name), os.path.join(pt, name))
    for name in ['cora.npz', 'pubmed.npz', 'citeseer.npz']:
        copyfile(os.path.join(SNAP, 'DATASETS', 'citation', name), os.path.join(pt, 'common_inputs', name))
    copytree(os.path.join(SRC, 'PAPER_THREE_INNOVATIONS_FINAL_20261017', 'context_cache'), os.path.join(pt, 'context_cache'))
    # buddy (code only)
    buddy = os.path.join(SRC, 'PAPER_BUDDY_BASELINE_20261018')
    for rel in ['runner.py', 'masking.py']:
        copyfile(os.path.join(buddy, rel), os.path.join(DST, 'PAPER_BUDDY_BASELINE_20261018', rel))
    copytree(os.path.join(buddy, 'third_party', 'BUDDY_official', 'src'),
             os.path.join(DST, 'PAPER_BUDDY_BASELINE_20261018', 'third_party', 'BUDDY_official', 'src'))
    # L2 joint runner + caches
    copyfile(os.path.join(SRC, 'L2_JOINT_OPTIMIZATION_20261019', 'runner.py'),
             os.path.join(DST, 'L2_JOINT_OPTIMIZATION_20261019', 'runner.py'))
    for ds in ['citeseer', 'pubmed', 'cora']:
        src = os.path.join(ARC, '17_L2_JOINT_OPTIMIZATION_20261019', 'cache', ds)
        if os.path.exists(src):
            copytree(src, os.path.join(DST, 'L2_JOINT_OPTIMIZATION_20261019', 'cache', ds))
    # BUDGET20 common
    copyfile(os.path.join(SRC, 'PAPER_REVIEW_COMPLETION_20261018', 'reference_code', 'budget20_common.py'),
             os.path.join(DST, 'BUDGET20_20261017', 'budget20_common.py'))
    # HYPERGRAPH_RESEARCH subset
    hy = os.path.join(SRC, 'HYPERGRAPH_RESEARCH')
    hd = os.path.join(DST, 'HYPERGRAPH_RESEARCH')
    rels = [
        'PAPER_FINAL_EXPERIMENTS/scripts',
        'DSR_V32/scripts',
        'PBD_V30B/scripts',
        'DA_NBR_V30A/scripts',
        'PAPER_SPRINT_01',
        'HSPE_V17_2',
        'HSPE_V17_1',
        'HSPE_V17',
        'NHMC_V16/scripts',
        'HMC_V15',
        'HDP2_V27/scripts',
        'R_HSPE_FROZEN',
        'R_HSPE_BENCHMARK_V17_3/scripts',
        'R_HSPE_BENCHMARK_V17_3/vendor',
    ]
    for rel in rels:
        s = os.path.join(hy, rel); d = os.path.join(hd, rel)
        if os.path.isdir(s):
            copytree(s, d)
        else:
            copyfile(s, d)
    for rel in ['R_HSPE_BENCHMARK_V17_3/FROZEN_AUDIT.json', 'R_HSPE_BENCHMARK_V17_3/SOURCE_HASHES.json']:
        copyfile(os.path.join(hy, rel), os.path.join(hd, rel))
    # sealed inputs for campaign
    sealed = os.path.join(hd, 'PBD_V30B', 'sealed_inputs')
    os.makedirs(sealed, exist_ok=True)
    for name in ['cora.npz', 'pubmed.npz', 'citeseer.npz']:
        copyfile(os.path.join(SNAP, 'DATASETS', 'citation', name), os.path.join(sealed, name))
    # runtime data (only FINAL)
    rt = os.path.join(SRC, 'result', 'PAPER_FINAL_EXPERIMENTS', 'runtime', 'dsr32')
    rd = os.path.join(DST, 'result', 'PAPER_FINAL_EXPERIMENTS', 'runtime', 'dsr32')
    for sub in ['data', 'features', 'router_features']:
        for ds in ['citeseer', 'pubmed', 'cora']:
            s = os.path.join(rt, sub, 'FINAL', ds)
            if os.path.exists(s):
                copytree(s, os.path.join(rd, sub, 'FINAL', ds))
    copyfile(os.path.join(rt, 'sealed_inputs', 'citeseer.npz'), os.path.join(rd, 'sealed_inputs', 'citeseer.npz'))
    # archive runners and caches
    for name in ['40_L3_RESPONSE_GRAPH100_20261021', '41_L3_RAW_SET_CONTROL100_20261021']:
        s = os.path.join(ARC, name); d = os.path.join(DST, name)
        os.makedirs(d, exist_ok=True)
        for rel in ['runner.py', 'event_ops.py', 'controller.py']:
            copyfile(os.path.join(s, rel), os.path.join(d, rel))
        copytree(os.path.join(s, 'cache'), os.path.join(d, 'cache'))
        # results: keep only result.json / validation / checkpoints, all arms
        copytree(os.path.join(s, 'results'), os.path.join(d, 'results'),
                 ignore=shutil.ignore_patterns('__pycache__', '*.pyc', '*.tmp'))
    for name in ['29_SOC_ATTRIBUTION100_20261020', '28_SOC_EXTERNAL_LONG100_20261020']:
        s = os.path.join(ARC, name); d = os.path.join(DST, name)
        os.makedirs(d, exist_ok=True)
        copyfile(os.path.join(s, 'runner.py'), os.path.join(d, 'runner.py'))
    # SOC reference results (only SOC arms)
    for ds in ['citeseer', 'pubmed']:
        for seed in range(3):
            s = os.path.join(ARC, '28_SOC_EXTERNAL_LONG100_20261020', 'results', ds, 'SOC', 'seed%d' % seed, 'result.json')
            d = os.path.join(DST, 'SOC_EXTERNAL_LONG100_20261020', 'results', ds, 'SOC', 'seed%d' % seed, 'result.json')
            copyfile(s, d)
    print('STAGE_DONE', DST)

if __name__ == '__main__':
    main()
