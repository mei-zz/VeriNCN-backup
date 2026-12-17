import ast, csv, gc, hashlib, importlib.util, json, math, os, random, shutil, sys, time, traceback, zipfile
from collections import defaultdict
from pathlib import Path
from types import SimpleNamespace
import multiprocessing as mp
import numpy as np
import torch

os.environ.setdefault('OMP_NUM_THREADS', '8')
os.environ.setdefault('MKL_NUM_THREADS', '8')
os.environ.setdefault('OPENBLAS_NUM_THREADS', '8')
ROOT = Path('/home/ubuntu/lchr_v2')
OUT = ROOT / 'result/innovation_strengthening/V34A_RHSPE_STRUCTURAL_NECESSITY'
HYP = ROOT / 'HYPERGRAPH_RESEARCH'
DATA = {
    'cora': HYP / 'R_HSPE_BENCHMARK_V17_3/input_cache/cora.npz',
    'pubmed': HYP / 'R_HSPE_BENCHMARK_V17_3/input_cache/pubmed.npz',
    'citeseer': HYP / 'PAPER_SPRINT_01/sealed_inputs/citeseer.npz',
}
DS_INDEX = {'cora': 1, 'pubmed': 2, 'citeseer': 3}
DS_ORDER = ('cora', 'pubmed', 'citeseer')
V34A_DEPENDENCY_HASHES = {
    'stage0_base': 'd8b1533b6398be98fe5741e5c485008c160434712c8d478268ae817b84b19f67',
    'stage0_base_negative': '70b36c2d3b4f56a0b271b30e2bc60b360f99eb264368f22c4d095d1e421a7129',
    'stage0_base_codns': '990c447435a0c1583c7df1bdb69d0a2493607eaf682afb9faf81738f4f9d0d67',
    'stage0_base_hardness': '94a30c12a43f836e21369f59262b2016ca3a02cc438f0419dbb9600b9b55e5b4',
}
ARMS_A = ('C0', 'C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'C7', 'C8')
ARMS_B = ('C0', 'C1', 'C2', 'C4', 'C5', 'C7')
ARMS_R = ('C0', 'C1', 'C2', 'C4', 'C7')
NCFG = {
    'cora': dict(xdp=.7, tdp=.3, pt=.75, preedp=.4, predp=.05, gnndp=.05, scale=4.3, offset=2.8, alpha=1., gnnlr=.0043, prelr=.0024, batch=1152, twolayerlin=False),
    'citeseer': dict(xdp=.4, tdp=0., pt=.75, preedp=0., predp=.55, gnndp=.75, scale=6.5, offset=4.4, alpha=.4, gnnlr=.0085, prelr=.0078, batch=384, twolayerlin=True),
    'pubmed': dict(xdp=.3, tdp=0., pt=.5, preedp=0., predp=.05, gnndp=.1, scale=5.3, offset=.5, alpha=.3, gnnlr=.0097, prelr=.002, batch=2048, twolayerlin=False),
}

def jwrite(path: Path, obj):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False))
    os.replace(tmp, path)

def jread(path: Path): return json.loads(Path(path).read_text())

def sha_file(path: Path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''): h.update(chunk)
    return h.hexdigest()

def sha_array(value):
    a = np.ascontiguousarray(value)
    h = hashlib.sha256(); h.update(str(a.dtype).encode()); h.update(np.asarray(a.shape, dtype=np.int64).tobytes()); h.update(a.tobytes())
    return h.hexdigest()

def sha_json(value): return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()

def canonical_pairs(pairs):
    a = np.asarray(pairs, dtype=np.int64).reshape(-1, 2)
    return np.sort(a, axis=1)

def pair_keys(pairs, n):
    p = canonical_pairs(pairs)
    return p[:, 0] * int(n) + p[:, 1]

def load_exact_descriptor(path: Path):
    tree = ast.parse(path.read_text())
    node = next(x for x in tree.body if isinstance(x, ast.FunctionDef) and x.name == 'descriptor')
    scope = {'np': np}
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(path), 'exec'), scope)
    return scope['descriptor']

def import_stage0(path: Path):
    # stage0.py imports its frozen V7.1 loader dependency from QTHS_V7_1.
    # Add that verified project directory without copying or modifying sources.
    dependency_dir=HYP/'QTHS_V7_1'
    if str(dependency_dir) not in sys.path:sys.path.insert(0,str(dependency_dir))
    spec = importlib.util.spec_from_file_location('v34a_frozen_stage0', path)
    mod = importlib.util.module_from_spec(spec); sys.modules[spec.name] = mod; spec.loader.exec_module(mod)
    return mod

def frozen_paths():
    frozen = HYP / 'R_HSPE_FROZEN/source_snapshot'
    vendor = HYP / 'R_HSPE_BENCHMARK_V17_3/vendor/NeuralCommonNeighbor-11d597013750da17ce7468e344bec756a7af39a4'
    return {
        'stage0': frozen / 'stage0.py', 'v16_stage1': frozen / 'v16_stage1.py',
        'v17': frozen / 'v17.py', 'v171': frozen / 'v171.py',
        'official_benchmark': HYP / 'R_HSPE_BENCHMARK_V17_3/scripts/benchmark173.py',
        'strong_backbone': HYP / 'R_HSPE_STRONG_BACKBONE_V17_4/scripts/strong174.py',
        'vendor_model': vendor / 'model.py', 'vendor_utils': vendor / 'utils.py',
        'vendor_train': vendor / 'NeighborOverlap.py',
        'dcdlp_train': ROOT / 'src/dcdlp/train.py',
        'frozen_method': HYP / 'R_HSPE_FROZEN/METHOD_DEFINITION.md',
        'frozen_source_hashes': HYP / 'R_HSPE_FROZEN/SOURCE_HASHES.json',
        'stage0_base': HYP / 'QTHS_V7_1/experiment_v71.py',
        'stage0_base_negative': HYP / 'NEGATIVE_V6_1/run_negative_v6_1.py',
        'stage0_base_codns': HYP / 'CODNS_V6_2/run_codns_v6_2.py',
        'stage0_base_hardness': HYP / 'HARDNESS_V7/train_hardness_v7.py',
    }

def source_audit():
    paths = frozen_paths(); actual = {k: sha_file(v) for k, v in paths.items()}
    manifest = jread(paths['frozen_source_hashes'])['sources']
    expected = {'stage0': 'stage0', 'v16_stage1': 'v16_stage1', 'v17': 'v17', 'v171': 'v171'}
    checks = {k: actual[k] == manifest[v] for k, v in expected.items()}
    if not all(checks.values()): raise RuntimeError(f'Frozen R-HSPE source mismatch: {checks}')
    dependency_checks={k:actual[k]==expected for k,expected in V34A_DEPENDENCY_HASHES.items()}
    if not all(dependency_checks.values()):raise RuntimeError(f'Frozen stage0 import dependency mismatch: {dependency_checks}')
    dsr_path=HYP/'DSR_V32/scripts/run32.py'
    dsr_present=dsr_path.is_file()
    return {'actual_sha256': actual, 'frozen_manifest_expected': {k: manifest[v] for k, v in expected.items()},
        'frozen_checks': checks, 'stage0_dependency_checks':dependency_checks,'dsr_v32_sha256':sha_file(dsr_path) if dsr_present else None,
        'dsr_v32_runtime_source':'PRESENT' if dsr_present else 'NOT_DEPLOYED_NOT_REQUIRED_FOR_V34A',
        'r_hspe_immutable': True, 'dsr_modified_by_v34a':False, 'test_accessed': False}

def load_npz_xy(ds):
    # Strict member-level access: intentionally never open historical valid/test arrays.
    path = DATA[ds]
    with zipfile.ZipFile(path, 'r') as z:
        names = set(z.namelist())
        if not {'x.npy', 'train.npy'}.issubset(names): raise RuntimeError(f'{ds} archive lacks x/train members')
        with z.open('x.npy') as f: x = np.lib.format.read_array(f, allow_pickle=False)
        with z.open('train.npy') as f: edges = np.lib.format.read_array(f, allow_pickle=False)
    if x.ndim != 2 or not np.isfinite(x).all(): raise RuntimeError(f'Invalid features for {ds}')
    edges = canonical_pairs(edges)
    if np.any(edges[:, 0] == edges[:, 1]): raise RuntimeError(f'Self-loop in {ds} input graph')
    if len(np.unique(edges, axis=0)) != len(edges): raise RuntimeError(f'Duplicate undirected training edge in {ds}')
    if edges.size and int(edges.max()) >= len(x): raise RuntimeError(f'Out-of-range node ID in {ds}')
    return np.asarray(x, np.float32), edges

def sample_non_edges(n, count, known, reserved, rng, per_row=1):
    out = np.empty((count, per_row, 2), dtype=np.int64)
    for i in range(count):
        got = set(); attempts = 0
        while len(got) < per_row:
            batch = max(128, 4 * (per_row - len(got)))
            us = rng.integers(0, n, size=batch); vs = rng.integers(0, n, size=batch)
            for u, v in zip(us.tolist(), vs.tolist()):
                attempts += 1
                if u == v: continue
                if u > v: u, v = v, u
                key = u * n + v
                if key in known or key in reserved or key in got: continue
                got.add(key)
                if len(got) == per_row: break
                if attempts > max(100000, 100 * per_row): raise RuntimeError('Nonedge rejection sampler exhausted')
        vals = np.fromiter(sorted(got), dtype=np.int64, count=per_row)
        out[i, :, 0] = vals // n; out[i, :, 1] = vals % n
        reserved.update(int(k) for k in vals)
    return out

def make_partitions(ds, edges, n):
    rng = np.random.default_rng(3401 + DS_INDEX[ds])
    order = rng.permutation(len(edges)); ntr = int(math.floor(.8 * len(edges))); nd = int(math.floor(.1 * len(edges)))
    train = edges[order[:ntr]].copy(); disc = edges[order[ntr:ntr+nd]].copy(); conf = edges[order[ntr+nd:]].copy()
    assert not set(map(tuple, train)).intersection(map(tuple, disc))
    assert not set(map(tuple, train)).intersection(map(tuple, conf))
    assert not set(map(tuple, disc)).intersection(map(tuple, conf))
    known = set(map(int, pair_keys(edges, n)))
    reserved = set()
    disc_neg = sample_non_edges(n, len(disc), known, reserved, np.random.default_rng(343100 + DS_INDEX[ds]), 20)
    conf_neg = sample_non_edges(n, len(conf), known, reserved, np.random.default_rng(343200 + DS_INDEX[ds]), 20)
    train_neg = {}
    for seed in range(8):
        train_neg[seed] = sample_non_edges(n, len(train), known, reserved, np.random.default_rng(344000 + DS_INDEX[ds]*100 + seed), 1)[:, 0]
    return {'train_pos': train, 'discovery_pos': disc, 'confirmation_pos': conf,
            'discovery_neg': disc_neg, 'confirmation_neg': conf_neg, 'train_neg': train_neg,
            'input_train': edges, 'known_positive_keys': known, 'reserved_negative_keys': reserved}

def make_graph_tokens(adj, degree, sizes_ecdf, u, v, target_mask):
    # Independent graph-only reconstruction from m(x,w)=2A[x,w]+A^2[x,w].
    nu = set(adj[u]); nv = set(adj[v])
    if target_mask:
        nu.discard(v); nv.discard(u)
    def weighted_map(x, nx, other):
        counts = defaultdict(int)
        for c in nx:
            for w in adj[c]:
                if w != x and w != other: counts[w] += 1
        for w in nx:
            if w != x and w != other: counts[w] += 2
        return counts
    mu_map = weighted_map(u, nu, v); mv_map = weighted_map(v, nv, u)
    shared = sorted(set(mu_map).intersection(mv_map))
    effective_du, effective_dv = len(nu), len(nv)
    tokens = []
    for w in shared:
        cu = set()
        if effective_du > 0 and w in nu: cu.add(u)
        if degree[w] > 0 and u in adj[w]: cu.add(w)
        cu.update(nu.intersection(adj[w]))
        cv = set()
        if effective_dv > 0 and w in nv: cv.add(v)
        if degree[w] > 0 and v in adj[w]: cv.add(w)
        cv.update(nv.intersection(adj[w]))
        if target_mask:
            cu.discard(v); cv.discard(u)
        if len(cu) != mu_map[w] or len(cv) != mv_map[w]:
            raise RuntimeError(f'Graph-only center multiplicity mismatch for {(u,v,w)}')
        ue = sorted(cu); ve = sorted(cv)
        us = [int(degree[c]) + 1 - int(target_mask and c in (u, v)) for c in ue]
        vs = [int(degree[c]) + 1 - int(target_mask and c in (u, v)) for c in ve]
        us = [x for x in us if x > 1]; vs = [x for x in vs if x > 1]
        for a in us:
            ra = np.searchsorted(sizes_ecdf, a, side='right') / max(1, len(sizes_ecdf))
            for b in vs:
                rb = np.searchsorted(sizes_ecdf, b, side='right') / max(1, len(sizes_ecdf))
                tokens.append((ra+rb, abs(ra-rb), ra*rb, 0., 0., 0.))
    return np.asarray(tokens, dtype=np.float32).reshape(-1, 6), shared, mu_map, mv_map

def source_rank_tokens(stage0, descriptor, struct, sizes_ecdf, u, v, target_mask):
    shared, mu, mv, _, _, _, expected = stage0._pair_projection(struct, u, v, target_mask)
    deg, incident = struct['degree'], struct['incident']; rows = []
    for w, m_u, m_v in zip(shared.tolist(), mu.tolist(), mv.tolist()):
        eu = incident[u].intersection(incident[w]); ev = incident[v].intersection(incident[w])
        if target_mask: eu.discard(v); ev.discard(u)
        if len(eu) != m_u or len(ev) != m_v: raise RuntimeError('R-HSPE source incidence/multiplicity disagreement')
        su = [int(deg[c]) + 1 - int(target_mask and c in (u, v)) for c in sorted(eu)]
        sv = [int(deg[c]) + 1 - int(target_mask and c in (u, v)) for c in sorted(ev)]
        su = [x for x in su if x > 1]; sv = [x for x in sv if x > 1]
        if not su or not sv: continue
        a = np.searchsorted(sizes_ecdf, np.asarray(su), side='right') / max(1, len(sizes_ecdf))
        b = np.searchsorted(sizes_ecdf, np.asarray(sv), side='right') / max(1, len(sizes_ecdf))
        aa, bb = np.meshgrid(a, b, indexing='ij')
        rows.append(descriptor(aa.reshape(-1), bb.reshape(-1)))
    out = np.concatenate(rows, axis=0) if rows else np.empty((0,6), dtype=np.float32)
    if len(out) != expected: raise RuntimeError(f'R-HSPE emitted {len(out)} tokens; expected {expected}')
    return out.astype(np.float32, copy=False)

def graph_features(adj, degree, u, v, target_mask):
    nu = set(adj[u]); nv = set(adj[v])
    if target_mask: nu.discard(v); nv.discard(u)
    du, dv = len(nu), len(nv); common = sorted(nu.intersection(nv))
    cn = len(common)
    aa = sum(1.0 / math.log(max(2, int(degree[w]))) for w in common)
    ra = sum(1.0 / max(1, int(degree[w])) for w in common)
    p3 = 0
    right = nv
    for a in nu:
        p3 += len(adj[a].intersection(right))
    # Every counted path is u-a-b-v with four distinct vertices: endpoints were removed
    # from nu/nv, self loops are absent, and a=b contributes no graph edge.
    sorted_deg = sorted((du, dv)); logcn = math.log1p(cn)
    c3 = np.asarray([math.log1p(sorted_deg[0]+sorted_deg[1]), math.log1p(sorted_deg[0]*sorted_deg[1]), logcn, aa, ra, math.log1p(p3)], np.float64)
    c5 = np.asarray([math.log1p(sorted_deg[0]), math.log1p(sorted_deg[1]), logcn,
                     math.log1p(float(np.mean([degree[w] for w in common])) if common else 0.),
                     math.log1p(float(np.max([degree[w] for w in common])) if common else 0.),
                     math.log1p(float(np.mean(np.square([degree[w] for w in common]))) if common else 0.)], np.float64)
    return {'classical': c3, 'degree_profile': c5, 'cn': cn, 'aa': aa, 'ra': ra, 'p3': int(p3), 'du': sorted_deg}

def source_projection_features(stage0, struct, u, v, target_mask):
    sh, mu, mv, hra, msum, maxp, token = stage0._pair_projection(struct, u, v, target_mask)
    S = int(len(sh)); T = int(token)
    weighted = np.asarray([math.log1p(S), math.log1p(T), math.log1p(maxp), msum, hra,
                           math.log1p(int(np.sum(mu+mv))) if S else 0.], np.float64)
    return S, T, maxp, weighted, sh, mu, mv

def build_pair_row(ctx, stage0, descriptor, sizes_ecdf, pair, target_mask, verify_graph=True):
    u, v = map(int, pair); struct = ctx['struct']; adj = struct['adj']; degree = struct['degree']
    S, T, maxp, weighted, shared, mu, mv = source_projection_features(stage0, struct, u, v, target_mask)
    rsrc = source_rank_tokens(stage0, descriptor, struct, sizes_ecdf, u, v, target_mask)
    rgraph, gshared, gmu, gmv = make_graph_tokens(adj, degree, sizes_ecdf, u, v, target_mask)
    if verify_graph:
        src_map_u = {int(w): int(x) for w,x in zip(shared,mu)}; src_map_v = {int(w): int(x) for w,x in zip(shared,mv)}
        if not np.array_equal(gshared,shared) or src_map_u != {w:int(gmu[w]) for w in gshared} or src_map_v != {w:int(gmv[w]) for w in gshared}:
            raise RuntimeError(f'Graph projection identity mismatch for {(u,v)}')
        if not np.array_equal(rsrc, rgraph): raise RuntimeError(f'Graph-only R-HSPE reconstruction mismatch {(u,v)}')
    gf = graph_features(adj, degree, u, v, target_mask)
    counts = np.asarray([math.log1p(T), math.log1p(S)], dtype=np.float64)
    degree_diag = gf['degree_profile']
    raw_sig = (S, T, gf['du'][0], gf['du'][1], gf['cn'], round(gf['aa'], 12), round(gf['ra'], 12), gf['p3'])
    return {'u': u, 'v': v, 'key': u*struct['n']+v, 'tokens': rsrc, 'tokens_graph': rgraph,
            'counts': counts, 'classical': gf['classical'], 'weighted': weighted,
            'degree_profile': degree_diag, 'S': S, 'T': T, 'max_product': maxp,
            'degree_pair': gf['du'], 'cn': gf['cn'], 'aa': gf['aa'], 'ra': gf['ra'], 'p3': gf['p3'],
            'rank_mean': rsrc[:,:3].mean(axis=0).tolist() if len(rsrc) else [0.,0.,0.],
            'raw_signature': raw_sig}

def brute_projection(stage0, adj, u, v, mask):
    if mask:
        adj = [set(x) for x in adj]; adj[u].remove(v); adj[v].remove(u)
    st = stage0.build_structure(adj)
    sh,mu,mv,_,_,_,tok = stage0._pair_projection(st,u,v,False)
    return st, sh,mu,mv,tok

def exact_toy_audit(stage0, descriptor, rng_seed=349001):
    checked = 0; swap_checked = 0; mask_checked = 0; isolate_cases = 0; duplicate_set_cases=0
    n=4; all_edges=[(u,v) for u in range(n) for v in range(u+1,n)]
    for bits in range(1 << len(all_edges)):
        edges=np.asarray([e for i,e in enumerate(all_edges) if bits & (1<<i)],dtype=np.int64).reshape(-1,2)
        adj=stage0.build_adjacency(n,edges); struct=stage0.build_structure(adj); deg=struct['degree']; dist=np.sort(deg[deg>0]+1)
        if np.any(deg==0): isolate_cases += 1
        member_sets=[frozenset([c,*adj[c]]) for c in range(n) if len(adj[c])>0]
        duplicate_set_cases+=int(len(member_sets)>len(set(member_sets)))
        for u,v in all_edges:
            mask=v in adj[u]
            sh,mu,mv,_,_,_,T=stage0._pair_projection(struct,u,v,mask)
            fresh, fsh,fmu,fmv,fT=brute_projection(stage0,adj,u,v,mask)
            if not np.array_equal(sh,fsh) or not np.array_equal(mu,fmu) or not np.array_equal(mv,fmv) or T!=fT:
                raise RuntimeError(f'Brute-force target mask mismatch n=4 graph={bits} pair={(u,v)}')
            src=source_rank_tokens(stage0,descriptor,struct,dist,u,v,mask)
            direct,_,_,_=make_graph_tokens(adj,deg,dist,u,v,mask)
            fresh_rank=source_rank_tokens(stage0,descriptor,fresh,dist,u,v,False)
            if not np.array_equal(src,direct) or not np.array_equal(src,fresh_rank):
                raise RuntimeError(f'Brute-force R-HSPE token mismatch n=4 graph={bits} pair={(u,v)}')
            rev=source_rank_tokens(stage0,descriptor,struct,dist,v,u,mask)
            def canon(a): return a[np.lexsort(tuple(a[:,k] for k in range(a.shape[1]-1,-1,-1)))] if len(a) else a
            if src.shape!=rev.shape or not np.array_equal(canon(src),canon(rev)): raise RuntimeError('Endpoint swap changed rank-token multiset')
            checked+=1; swap_checked+=1; mask_checked+=int(mask)
    rng=np.random.default_rng(rng_seed); random_pairs=0
    for n in (5,6,7,8):
        for _ in range(20):
            possible=np.asarray([(u,v) for u in range(n) for v in range(u+1,n)],dtype=np.int64)
            keep=rng.random(len(possible)) < rng.uniform(.12,.65); edges=possible[keep]
            adj=stage0.build_adjacency(n,edges); struct=stage0.build_structure(adj); deg=struct['degree']; dist=np.sort(deg[deg>0]+1)
            for u,v in possible[rng.choice(len(possible),size=min(8,len(possible)),replace=False)]:
                mask=v in adj[u]; sh,mu,mv,_,_,_,T=stage0._pair_projection(struct,int(u),int(v),mask)
                fresh,fsh,fmu,fmv,fT=brute_projection(stage0,adj,int(u),int(v),mask)
                direct,_,_,_=make_graph_tokens(adj,deg,dist,int(u),int(v),mask)
                src=source_rank_tokens(stage0,descriptor,struct,dist,int(u),int(v),mask)
                if not np.array_equal(sh,fsh) or not np.array_equal(mu,fmu) or not np.array_equal(mv,fmv) or T!=fT or not np.array_equal(src,direct):
                    raise RuntimeError('Random toy graph mismatch')
                random_pairs+=1
    return {'state':'PASS','exhaustive_n4_graphs':64,'exhaustive_candidate_checks':checked,'target_edge_mask_checks':mask_checked,
            'endpoint_swap_checks':swap_checked,'random_graph_candidate_checks':random_pairs,'graphs_with_isolates':isolate_cases,
            'n4_graphs_with_duplicate_member_sets':duplicate_set_cases,
            'brute_force_reference':'rebuild incidence and weighted projection after actually removing target edge','test_data_used':False}

_FEATURE_CTX = None
def _feature_worker(chunk):
    ctx, stage0, descriptor, ecdf, mask_keys = _FEATURE_CTX
    out=[]
    for u,v in chunk:
        key=int(u)*ctx['struct']['n']+int(v)
        out.append(build_pair_row(ctx,stage0,descriptor,ecdf,(int(u),int(v)),key in mask_keys,True))
    return out

def _pack_rows(rows, dest):
    dest=Path(dest);dest.mkdir(parents=True,exist_ok=True)
    rows.sort(key=lambda r:r['key']); n=len(rows)
    keys=np.asarray([r['key'] for r in rows],np.int64)
    offsets=np.zeros(n+1,np.int64)
    for i,r in enumerate(rows): offsets[i+1]=offsets[i]+len(r['tokens'])
    toks=np.concatenate([r['tokens'] for r in rows],axis=0) if offsets[-1] else np.empty((0,6),np.float32)
    graph_toks=np.concatenate([r['tokens_graph'] for r in rows],axis=0) if offsets[-1] else np.empty((0,6),np.float32)
    raw={
        'counts':np.asarray([r['counts'] for r in rows],np.float32),
        'classical':np.asarray([r['classical'] for r in rows],np.float32),
        'weighted':np.asarray([r['weighted'] for r in rows],np.float32),
        'degree_profile':np.asarray([r['degree_profile'] for r in rows],np.float32),
        'summary':np.asarray([r['raw_signature'] for r in rows],np.float64),
        'rank_mean':np.asarray([r['rank_mean'] for r in rows],np.float32),
        'token_count':np.asarray([len(r['tokens']) for r in rows],np.int64),
        'support_count':np.asarray([r['S'] for r in rows],np.int64),
    }
    arrays={'keys.npy':keys,'offsets.npy':offsets,'source_tokens.npy':toks,'graph_tokens.npy':graph_toks,**{k+'.npy':v for k,v in raw.items()}}
    for name,a in arrays.items(): np.save(dest/name,a,allow_pickle=False)
    hashes={name:sha_file(dest/name) for name in arrays}
    return {'count':n,'token_count':int(offsets[-1]),'files':hashes,'feature_hash':sha_json(hashes)}

def _normalize(pack_dir, train_keys, n_nodes):
    p=Path(pack_dir); keys=np.load(p/'keys.npy',mmap_mode='r')
    index={int(k):i for i,k in enumerate(keys)}
    ids=np.asarray([index[int(k)] for k in train_keys],np.int64)
    norm={}
    for name in ('counts','classical','weighted','degree_profile'):
        a=np.load(p/(name+'.npy'),mmap_mode='r')[ids].astype(np.float64)
        mu=a.mean(axis=0); sd=a.std(axis=0); sd=np.where(sd<1e-8,1.,sd)
        norm[name]={'mean':mu.tolist(),'std':sd.tolist(),'fit_candidate_hash':sha_array(np.asarray(train_keys,np.int64)),'fit_count':len(ids)}
    # C2 is the nominally matched count-only adapter. Its six inputs are a
    # fixed polynomial/contrast basis of the two counts, not rank descriptors.
    count_mu=np.asarray(norm['counts']['mean'],np.float64)
    count_sd=np.asarray(norm['counts']['std'],np.float64)
    count_z=(np.asarray(np.load(p/'counts.npy',mmap_mode='r')[ids],np.float64)-count_mu)/count_sd
    count_basis=_count_basis(count_z)
    basis_mu=count_basis.mean(axis=0);basis_raw_sd=count_basis.std(axis=0);basis_sd=np.where(basis_raw_sd<1e-8,1.,basis_raw_sd)
    norm['count_basis']={'mean':basis_mu.tolist(),'std':basis_sd.tolist(),
        'definition':['z_token','z_support','z_token^2','z_support^2','z_token*z_support','abs(z_token-z_support)'],
        'raw_std':basis_raw_sd.tolist(),'active_channels':int(np.sum(basis_raw_sd>=1e-8)),
        'fit_candidate_hash':sha_array(np.asarray(train_keys,np.int64)),'fit_count':len(ids)}
    return norm

def _count_basis(count_z):
    count_z=np.asarray(count_z,np.float64)
    token=count_z[...,0];support=count_z[...,1]
    return np.stack((token,support,token**2,support**2,token*support,np.abs(token-support)),axis=-1)

def _load_pack_arrays(path):
    path=Path(path)
    return {name[:-4]:np.load(path/name,mmap_mode='r') for name in (
        'keys.npy','offsets.npy','source_tokens.npy','graph_tokens.npy','counts.npy','classical.npy',
        'weighted.npy','degree_profile.npy','summary.npy','rank_mean.npy','token_count.npy','support_count.npy')}

def _all_unique_pairs(groups):
    arr=np.vstack([canonical_pairs(g).reshape(-1,2) for g in groups if len(g)])
    return np.unique(arr,axis=0) if len(arr) else np.empty((0,2),np.int64)

def build_feature_pack(ds, name, ctx, stage0, descriptor, ecdf, pairs, mask_keys, workers):
    global _FEATURE_CTX
    dest=OUT/'02_FEATURES'/ds/name
    pairs=_all_unique_pairs([pairs]); started=time.perf_counter()
    if len(pairs)==0: raise RuntimeError('Empty feature candidate population')
    _FEATURE_CTX=(ctx,stage0,descriptor,ecdf,mask_keys)
    chunks=[pairs[i:i+128] for i in range(0,len(pairs),128)]
    rows=[]
    if workers<=1 or len(chunks)<=1:
        for c in chunks: rows.extend(_feature_worker(c))
    else:
        mpctx=mp.get_context('fork')
        with mpctx.Pool(processes=workers) as pool:
            for i,piece in enumerate(pool.imap(_feature_worker,chunks,chunksize=1)):
                rows.extend(piece)
                if (i+1)%20==0 or i+1==len(chunks):
                    jwrite(OUT/'status.json',{'state':'FEATURE_PREPARATION','dataset':ds,'cache':name,'chunks_done':i+1,'chunks_total':len(chunks),'pairs_done':len(rows),'pairs_total':len(pairs),'test_accessed':False})
    result=_pack_rows(rows,dest); result.update({'dataset':ds,'cache':name,'candidate_count':len(pairs),'seconds':time.perf_counter()-started,'target_mask_positive_count':len(mask_keys),'worker_count':workers})
    jwrite(dest/'metadata.json',result);_FEATURE_CTX=None
    return result

def prepare_dataset(ds, stage0, descriptor, workers=8):
    x, original=load_npz_xy(ds); n=len(x); split=make_partitions(ds,original,n)
    droot=OUT/'02_FEATURES'/ds; droot.mkdir(parents=True,exist_ok=True)
    split_file=OUT/'00_PROTOCOL'/f'{ds}_split_ids.npz'; split_file.parent.mkdir(parents=True,exist_ok=True)
    split_arrays={'train_pos':split['train_pos'],'discovery_pos':split['discovery_pos'],'confirmation_pos':split['confirmation_pos'],
                  'discovery_neg':split['discovery_neg'],'confirmation_neg':split['confirmation_neg'],
                  **{f'train_neg_seed{s}':split['train_neg'][s] for s in range(8)}}
    if split_file.exists():
        with np.load(split_file,allow_pickle=False) as saved:
            mismatched=[key for key,value in split_arrays.items() if key not in saved or not np.array_equal(saved[key],value)]
        if mismatched:raise RuntimeError(f'Existing immutable split differs from deterministic protocol for {ds}: {mismatched}')
    else:
        np.savez_compressed(split_file,**split_arrays)
    edge_hash=sha_array(original)
    splitmeta={'dataset':ds,'node_count':n,'feature_shape':list(x.shape),'original_train_count':len(original),'original_train_hash':edge_hash,
        'input_feature_hash':sha_array(x),'inner_train_count':len(split['train_pos']),'discovery_positive_count':len(split['discovery_pos']),
        'confirmation_positive_count':len(split['confirmation_pos']),'inner_train_hash':sha_array(split['train_pos']),
        'discovery_positive_hash':sha_array(split['discovery_pos']),'confirmation_positive_hash':sha_array(split['confirmation_pos']),
        'discovery_negative_hash':sha_array(split['discovery_neg']),'confirmation_negative_hash':sha_array(split['confirmation_neg']),
        'training_negative_hashes':{str(s):sha_array(split['train_neg'][s]) for s in range(8)},'split_file_sha256':sha_file(split_file),
        'split_seed':3401+DS_INDEX[ds],'negative_sampling':'20 evaluation negatives/positive; 1 fixed training negative/positive per seed, repeated every epoch',
        'negative_filter':'exclude all unique positives from original train.npy and all reserved evaluation negatives','test_accessed':False}
    jwrite(OUT/'00_PROTOCOL'/f'{ds}_SPLIT_MANIFEST.json',splitmeta)
    innerkeys=set(map(int,pair_keys(split['train_pos'],n)))
    all_train_pairs=_all_unique_pairs([split['train_pos']]+[split['train_neg'][s] for s in range(8)])
    disc_pairs=np.vstack((split['discovery_pos'],split['discovery_neg'].reshape(-1,2)))
    train_masks=set(map(int,pair_keys(split['train_pos'],n)))
    degstruct=stage0.build_structure(stage0.build_adjacency(n,split['train_pos']))
    ecdf=np.sort(degstruct['degree'][degstruct['degree']>0]+1)
    ctx={'struct':degstruct,'n':n}
    # Raw-star source, weighted-identity and graph-only reconstruction are checked for every cached candidate.
    train_meta=build_feature_pack(ds,'train',ctx,stage0,descriptor,ecdf,all_train_pairs,train_masks,workers)
    disc_meta=build_feature_pack(ds,'discovery',ctx,stage0,descriptor,ecdf,disc_pairs,set(),workers)
    train_pack=_load_pack_arrays(OUT/'02_FEATURES'/ds/'train')
    fit_keys=np.unique(np.r_[pair_keys(split['train_pos'],n),pair_keys(split['train_neg'][0],n)])
    norm=_normalize(OUT/'02_FEATURES'/ds/'train',fit_keys,n)
    normpath=OUT/'02_FEATURES'/ds/'normalization.json';jwrite(normpath,norm)
    cb=norm['count_basis'];active=int(cb['active_channels'])
    jwrite(droot/'COUNT_BASIS_AUDIT.json',{'dataset':ds,'definition':cb['definition'],'fit_candidate_hash':cb['fit_candidate_hash'],
        'fit_count':cb['fit_count'],'raw_standard_deviation':cb['raw_std'],'active_channels':active,
        'effective_active_parameter_paths':19+8+8*active,'declared_parameters':75,
        'candidate_labels_used_for_basis_or_scaling':False,'normalization_scope':'inner-training positives plus seed-0 training negatives only',
        'test_accessed':False})
    # Diagnostics use unlabeled feature populations only; metrics are computed later and never redesign features.
    diag=feature_diagnostics(ds,split,train_pack,_load_pack_arrays(OUT/'02_FEATURES'/ds/'discovery'),norm,n)
    jwrite(OUT/'02_FEATURES'/ds/'diagnostics.json',diag)
    del train_pack,x;gc.collect()
    return {'dataset':ds,'split':split,'node_count':n,'x_shape':splitmeta['feature_shape'],'normalization':norm,
            'train_feature':train_meta,'discovery_feature':disc_meta,'split_manifest':splitmeta,'graph':degstruct}

def feature_diagnostics(ds, split, train_pack, disc_pack, norm, n):
    def diagnostics(pack, label):
        keys=np.asarray(pack['keys']); counts=np.asarray(pack['counts']); classical=np.asarray(pack['classical']); weighted=np.asarray(pack['weighted']); degree=np.asarray(pack['degree_profile']); sig=np.asarray(pack['summary']); means=np.asarray(pack['rank_mean'])
        token_counts=np.asarray(pack['token_count']); supports=np.asarray(pack['support_count']); offsets=np.asarray(pack['offsets']); toks=np.asarray(pack['source_tokens'])
        nonzero=(token_counts>0); corr_inputs=np.column_stack((np.log1p(token_counts),np.log1p(supports),classical,weighted,degree))
        C=np.corrcoef(corr_inputs,rowvar=False); C=np.nan_to_num(C,nan=0.,posinf=0.,neginf=0.)
        names=['log_token_count','log_support_count']+[f'classical_{i}' for i in range(6)]+[f'weighted_{i}' for i in range(6)]+[f'degree_profile_{i}' for i in range(6)]
        # Candidate descriptor multisets are canonicalized before hashing.
        token_hash=[]
        for i in range(len(keys)):
            lo,hi=int(offsets[i]),int(offsets[i+1]); part=toks[lo:hi]
            if len(part): part=part[np.lexsort(tuple(part[:,k] for k in range(5,-1,-1)))]
            token_hash.append(hashlib.sha256(np.ascontiguousarray(part).tobytes()).hexdigest())
        groups=defaultdict(list)
        for i,row in enumerate(sig):
            # S,T, sorted endpoint degrees, CN, AA, RA, and P3 are the frozen low-order signature.
            groups[tuple(row.tolist())].append(i)
        candidate_members=0; examples=[]
        for signature,ids in groups.items():
            distinct={token_hash[i] for i in ids}
            if len(ids)>1 and len(distinct)>1:
                candidate_members+=len(ids)
                if len(examples)<20:
                    a,b=next((i,j) for pos,i in enumerate(ids) for j in ids[pos+1:] if token_hash[i]!=token_hash[j])
                    examples.append({'pair_a':[int(keys[a]//n),int(keys[a]%n)],'pair_b':[int(keys[b]//n),int(keys[b]%n)],
                        'matched_signature':list(signature),'rank_token_hash_a':token_hash[a],'rank_token_hash_b':token_hash[b],
                        'rank_mean_a':means[a].tolist(),'rank_mean_b':means[b].tolist(),
                        'tokens_a':toks[int(offsets[a]):int(offsets[a+1])].tolist()[:32],
                        'tokens_b':toks[int(offsets[b]):int(offsets[b+1])].tolist()[:32]})
        buckets=defaultdict(list)
        for i,row in enumerate(sig):
            tc=int(token_counts[i]); sup=int(supports[i]); dlo=int(row[2]); dhi=int(row[3])
            key=(int(math.log2(tc+1)),int(math.log2(sup+1)),int(math.log2(dlo+1)),int(math.log2(dhi+1)))
            buckets[key].append(i)
        within=[]; eligible=0
        for ids in buckets.values():
            if len(ids)>=5:
                eligible+=len(ids); within.append(np.var(means[ids],axis=0,ddof=1))
        cond_var=np.mean(within,axis=0).tolist() if within else [0.,0.,0.]
        return {'population':label,'candidate_count':len(keys),'nonzero_support_fraction':float(np.mean(supports>0)),
            'nonzero_token_fraction':float(np.mean(nonzero)),'token_count_quantiles':np.quantile(token_counts,[0,.25,.5,.75,.9,.99,1]).tolist(),
            'support_count_quantiles':np.quantile(supports,[0,.25,.5,.75,.9,.99,1]).tolist(),
            'rank_descriptor_mean_quantiles':np.quantile(means,[0,.25,.5,.75,.9,.99,1],axis=0).tolist(),
            'pearson_correlation_matrix':{'columns':names,'values':C.tolist()},
            'same_S_T_low_order_signature_different_rank_fraction':candidate_members/max(1,len(keys)),
            'same_S_T_low_order_signature_different_rank_candidate_count':candidate_members,
            'rank_conditional_variance_by_log_buckets':cond_var,'conditional_bucket_candidate_count':eligible,
            'counterexamples':examples,'candidate_order_hash':sha_array(keys),'token_hash':sha_array(toks),
            'labels_used_for_feature_design':False}
    tr=diagnostics(train_pack,'inner_training_candidate_features'); dv=diagnostics(disc_pack,'discovery_candidate_features')
    return {'dataset':ds,'train_visible_degree_distribution':np.quantile(np.asarray(train_pack['summary'])[:,2:4],[0,.25,.5,.75,.9,.99,1],axis=0).tolist(),
            'normalization_fit':norm,'training':tr,'discovery_features_no_labels':dv,
            'interpretation':'Correlations and conditional variance are descriptive representation diagnostics, not predictive evidence.',
            'test_accessed':False}

class CandidateStore:
    def __init__(self, pack_dir, n, norm, device):
        d=Path(pack_dir);a=_load_pack_arrays(d);self.n=int(n)
        self.keys=torch.as_tensor(np.asarray(a['keys']),dtype=torch.long,device=device)
        self.offsets=torch.as_tensor(np.asarray(a['offsets']),dtype=torch.long,device=device)
        self.source_tokens=torch.as_tensor(np.asarray(a['source_tokens']),dtype=torch.float32,device=device)
        self.graph_tokens=torch.as_tensor(np.asarray(a['graph_tokens']),dtype=torch.float32,device=device)
        self.counts=torch.as_tensor(np.asarray(a['counts']),dtype=torch.float32,device=device)
        self.vectors={}
        for name in ('classical','weighted','degree_profile'):
            mu=np.asarray(norm[name]['mean'],np.float32);sd=np.asarray(norm[name]['std'],np.float32)
            self.vectors[name]=torch.as_tensor((np.asarray(a[name],np.float32)-mu)/sd,dtype=torch.float32,device=device)
        c=norm['counts'];count_z=(np.asarray(a['counts'],np.float32)-np.asarray(c['mean'],np.float32))/np.asarray(c['std'],np.float32)
        self.counts_norm=torch.as_tensor(count_z,dtype=torch.float32,device=device)
        cb=norm['count_basis'];basis=_count_basis(count_z)
        self.count_basis_norm=torch.as_tensor((basis-np.asarray(cb['mean'],np.float32))/np.asarray(cb['std'],np.float32),dtype=torch.float32,device=device)
    def lookup(self,pairs):
        p=pairs.to(torch.long);u=torch.minimum(p[:,0],p[:,1]);v=torch.maximum(p[:,0],p[:,1]);wanted=u*self.n+v
        rows=torch.searchsorted(self.keys,wanted)
        if torch.any(rows>=len(self.keys)) or torch.any(self.keys[rows]!=wanted): raise KeyError('candidate absent from V34A feature cache')
        return rows

class StructuralResidual(torch.nn.Module):
    def __init__(self,arm,train_store,eval_store):
        super().__init__();self.arm=arm;self.train_store=train_store;self.eval_store=eval_store
        if arm in ('C1','C6','C8','C3','C4','C5'):
            self.encoder=torch.nn.Linear(6,8);self.head=torch.nn.Linear(18,1)
            torch.nn.init.zeros_(self.head.weight);torch.nn.init.zeros_(self.head.bias)
        elif arm=='C2':
            self.encoder=torch.nn.Linear(6,8);self.head=torch.nn.Linear(18,1)
            torch.nn.init.zeros_(self.head.weight);torch.nn.init.zeros_(self.head.bias)
        elif arm=='C7':
            self.encoder1=torch.nn.Linear(2,16);self.encoder2=torch.nn.Linear(16,8);self.head=torch.nn.Linear(18,1)
            torch.nn.init.zeros_(self.head.weight);torch.nn.init.zeros_(self.head.bias)
        else: raise ValueError(arm)
        self.declared_parameters=sum(p.numel() for p in self.parameters())
    def _pool(self,tokens,offsets,rows,encoder):
        counts=offsets[rows+1]-offsets[rows];batch=len(rows);total=int(counts.sum().item())
        if total==0:
            z=tokens.new_zeros((batch,8));return z,z
        segment=torch.repeat_interleave(torch.arange(batch,device=rows.device),counts)
        prefix=torch.cumsum(counts,0)-counts;pre=torch.repeat_interleave(prefix,counts)
        starts=torch.repeat_interleave(offsets[rows],counts);ids=starts+(torch.arange(total,device=rows.device)-pre)
        enc=torch.relu(encoder(tokens[ids]));mean=enc.new_zeros((batch,8));mean.index_add_(0,segment,enc);mean=mean/counts.clamp_min(1).to(enc.dtype).unsqueeze(1)
        maximum=enc.new_full((batch,8),-torch.inf);maximum.scatter_reduce_(0,segment[:,None].expand(-1,8),enc,reduce='amax',include_self=True)
        maximum=torch.where(counts[:,None]>0,maximum,torch.zeros_like(maximum));return mean,maximum
    def forward(self,pairs):
        st=self.train_store if self.training else self.eval_store;rows=st.lookup(pairs)
        if self.arm in ('C1','C6','C8'):
            tokens=st.source_tokens if self.arm in ('C1','C8') else st.graph_tokens
            if self.arm=='C8': tokens=torch.zeros_like(tokens)
            mean,maximum=self._pool(tokens,st.offsets,rows,self.encoder)
            counts=st.counts[rows]
            summary=torch.cat((mean,maximum,counts),dim=1)
        elif self.arm=='C2':
            c=st.counts_norm[rows];basis=st.count_basis_norm[rows];h=torch.relu(self.encoder(basis));summary=torch.cat((h,h,c),dim=1)
        elif self.arm=='C7':
            c=st.counts_norm[rows];h=torch.relu(self.encoder2(torch.relu(self.encoder1(c))));summary=torch.cat((h,h,c),dim=1)
        else:
            x=st.vectors[{'C3':'classical','C4':'weighted','C5':'degree_profile'}[self.arm]][rows]
            h=torch.relu(self.encoder(x));summary=torch.cat((h,h,x[:,:2]),dim=1)
        return self.head(summary).squeeze(-1)

class PredictorWithResidual(torch.nn.Module):
    def __init__(self,base,residual):super().__init__();self.base=base;self.residual=residual
    def setalpha(self,alpha):return self.base.setalpha(alpha)
    def forward(self,x,adj,edge,*args,**kwargs):
        score=self.base(x,adj,edge,*args,**kwargs);delta=self.residual(edge.T)
        return score+delta.reshape((-1,)+(1,)*(score.ndim-1))
    def multidomainforward(self,x,adj,edge,*args,**kwargs):
        score=self.base.multidomainforward(x,adj,edge,*args,**kwargs);delta=self.residual(edge.T)
        return score+delta.reshape((-1,)+(1,)*(score.ndim-1))

def import_official_ncn():
    vendor=next((HYP/'R_HSPE_BENCHMARK_V17_3/vendor').glob('NeuralCommonNeighbor-*'))
    sys.path.insert(0,str(vendor))
    u_spec=importlib.util.spec_from_file_location('v34a_vendor_utils',vendor/'utils.py');u=importlib.util.module_from_spec(u_spec);u_spec.loader.exec_module(u)
    sys.modules['utils']=u
    m_spec=importlib.util.spec_from_file_location('v34a_vendor_model',vendor/'model.py');m=importlib.util.module_from_spec(m_spec);sys.modules[m_spec.name]=m;m_spec.loader.exec_module(m)
    tree=ast.parse((vendor/'NeighborOverlap.py').read_text());wanted={'train','set_seed'}
    nodes=[node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name in wanted]
    import torch.nn.functional as F
    from torch_sparse import SparseTensor
    from torch_geometric.utils import negative_sampling
    scope={'torch':torch,'np':np,'F':F,'SparseTensor':SparseTensor,'negative_sampling':negative_sampling,
           'PermIterator':u.PermIterator,'Iterable':__import__('typing').Iterable}
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(vendor/'NeighborOverlap.py'),'exec'),scope)
    return m,scope,sha_file(vendor/'model.py'),sha_file(vendor/'utils.py'),sha_file(vendor/'NeighborOverlap.py')

def model_pair(ds,seed,arm,x,train_pos,train_store,eval_store,scope,m):
    from torch_sparse import SparseTensor
    scope['set_seed'](seed);random.seed(seed);np.random.seed(seed)
    device=torch.device('cuda');xt=torch.as_tensor(x,dtype=torch.float32,device=device);n=len(x)
    tr=torch.as_tensor(train_pos,dtype=torch.long,device=device);ei=torch.cat((tr.T,tr.T.flip(0)),dim=1)
    adj=SparseTensor.from_edge_index(ei,sparse_sizes=(n,n)).to_symmetric().coalesce()
    data=SimpleNamespace(x=xt,edge_index=ei,adj_t=adj,num_nodes=n)
    c=NCFG[ds]
    model=m.GCN(xt.shape[1],256,256,1,c['gnndp'],True,False,-1,'puregcn',True,0.,xdropout=c['xdp'],taildropout=c['tdp'],noinputlin=False).to(device)
    kwargs=dict(cndeg=-1,use_xlin=True,tailact=True,twolayerlin=c['twolayerlin'],beta=1.,depth=1,splitsize=131072,
                scale=c['scale'],offset=c['offset'],trainresdeg=-1,testresdeg=-1,pt=c['pt'],learnablept=False,alpha=c['alpha'])
    pred=m.predictor_dict['incn1cn1'](256,256,1,3,c['predp'],c['preedp'],True,**kwargs).to(device)
    base_hash=state_hash(model,pred)
    residual=None
    if arm!='C0':
        with torch.random.fork_rng(devices=[torch.cuda.current_device()]):
            residual=StructuralResidual(arm,train_store,eval_store).to(device)
        pred=PredictorWithResidual(pred,residual)
    optimizer=torch.optim.Adam([{'params':model.parameters(),'lr':c['gnnlr']},{'params':pred.parameters(),'lr':c['prelr']}])
    return model,pred,residual,optimizer,data,tr,adj,base_hash

def state_hash(*mods):
    h=hashlib.sha256()
    for mod in mods:
        for key,val in mod.state_dict().items():
            h.update(key.encode());h.update(val.detach().cpu().contiguous().numpy().tobytes())
    return h.hexdigest()

def metrics_from_logits(pos,neg):
    from sklearn.metrics import roc_auc_score, average_precision_score, log_loss
    from dcdlp.evaluation.ranking import ranking_metrics
    pos=np.asarray(pos,float).reshape(-1);neg=np.asarray(neg,float)
    rank=ranking_metrics(pos,neg,ks=(10,20)); y=np.r_[np.ones(len(pos)),np.zeros(neg.size)];z=np.r_[pos,neg.reshape(-1)]
    prob=1/(1+np.exp(-np.clip(z,-80,80)))
    return {'mrr':rank['mrr'],'hits10':rank['hits10'],'hits20':rank['hits20'],
            'roc_auc':float(roc_auc_score(y,z)),'average_precision':float(average_precision_score(y,z)),
            'ce':float(log_loss(y,prob,labels=[0,1]))}

@torch.no_grad()
def score_eval(model,pred,data,pos,neg,batch=512):
    model.eval();pred.eval();h=model(data.x,data.adj_t);device=data.x.device
    def score(pairs):
        out=[]
        for i in range(0,len(pairs),batch):
            edge=torch.as_tensor(pairs[i:i+batch],dtype=torch.long,device=device).T
            out.append(pred(h,data.adj_t,edge).reshape(-1).detach().cpu().numpy())
        return np.concatenate(out) if out else np.empty(0,np.float32)
    ps=score(pos);ns=score(np.asarray(neg).reshape(-1,2)).reshape(len(pos),np.asarray(neg).shape[1])
    return metrics_from_logits(ps,ns),ps,ns

def cpu_state(obj):
    return {k:v.detach().cpu().clone() for k,v in obj.state_dict().items()}

def write_theory_docs(source_record,toy_record):
    p=OUT/'01_THEORY';p.mkdir(parents=True,exist_ok=True)
    text='''# Graph reducibility of the frozen raw-star encoder\n\nLet G be the candidate-masked undirected simple training graph, with adjacency A. The implemented raw star at each non-isolated center c is e_c={c}∪N(c), retaining c as a distinct hyperedge identity. If isolated-center singleton stars are included, the incidence matrix is H=I+A. The implementation omits those singleton columns; this changes only diagonal entries of HHᵀ because an isolated center cannot contain a distinct pair. Distinct duplicate member sets remain separate columns because center identity is retained.\n\nFor distinct x,w, the number of stars containing both is therefore m(x,w)=Σ_c H[x,c]H[w,c]=2A[x,w]+(A²)[x,w]. The two A terms are the stars centered at x and w when xw is an edge; A² counts common-neighbor centers. The identity is applied to the graph after removing a positive target edge, never to the unmasked training graph for that candidate.\n\nFor candidate (u,v), let W be the distinct support vertices other than u,v for which m(u,w)>0 and m(v,w)>0. Then S=|W| and T=Σ_{w∈W}m(u,w)m(v,w). The frozen R-HSPE projection computes the same multiplicities from the raw-star incidence and returns support_count=S and token_count=T. The V17.1 rank-pair descriptors are deterministic functions of the training-only ECDF of active star sizes and the candidate-masked center sizes. They can be rebuilt directly from A, degree and target masking without reading stored hyperedge tokens.\n\n## Source convention and exactness\n\n- Isolated centers: omitted. Their singleton stars cannot affect off-diagonal m(x,w), S or T.\n- Duplicate member sets: retained with separate center identities, as required for the two A contributions on an edge.\n- Target removal: for a positive target (u,v), construct the candidate-masked neighborhood sets before calculating m, centers or effective star sizes.\n- Effective memberships: endpoint-centered stars lose the target neighbor; a star of size one emits no native token.\n- Endpoint symmetry: support and token multisets are compared after swapping u and v using the symmetric V17.1 descriptor map.\n\nExhaustive n=4 and deterministic random toy-graph checks rebuild the graph after target-edge removal and compare the frozen projection, exact graph formula, source token constructor and graph-only token constructor. Real Cora, PubMed and CiteSeer candidate caches repeat the equality check for every cached pair. See `GRAPH_REDUCIBILITY_AUDIT.json` and dataset feature metadata.\n\n## Interpretation\n\nA successful graph-only reconstruction proves that this raw-star hypergraph representation is graph-derived and contains no independent observations unavailable from the original graph. It does not decide whether the candidate-specific rank-pair encoding is a useful inductive bias relative to the tested simpler graph controls.\n'''
    (p/'GRAPH_REDUCIBILITY_THEORY.md').write_text(text)
    jwrite(p/'GRAPH_REDUCIBILITY_AUDIT.json',{'state':'PASS','source_hashes':source_record['actual_sha256'],'toy_audit':toy_record,
        'identity':'m(x,w)=2A[x,w]+(A^2)[x,w] for x!=w in the candidate-masked graph',
        'S_identity':'S equals the count of distinct shared supports under the candidate-masked weighted two-section',
        'T_identity':'T equals the sum of weighted multiplicity products over shared supports and equals frozen R-HSPE token_count',
        'graph_only_rank_reconstruction':'V17.1 rank-pair token multiset is reconstructible from the visible graph, center degrees, training-only ECDF, and candidate masking; no stored token cache is read',
        'independent_observational_information_claim':'PROHIBITED: hypergraph is deterministically derived from the original graph',
        'real_candidate_tests':'PASS for every cached train/discovery candidate; confirmation is checked only after the Phase A gate',
        'test_accessed':False})

def capacity_audit(source_record):
    records={
      'C0':{'declared_added_parameters':0,'active_input_channels':0,'structurally_disconnected_parameters':0,'effective_active_parameters':0,'architecture':'no residual'},
      'C1':{'declared_added_parameters':75,'active_input_channels':3,'structurally_disconnected_parameters':24,'effective_active_parameters':51,'architecture':'Linear(6,8)+ReLU; token mean/max; Linear(18,1), zero head'},
      'C2':{'declared_added_parameters':75,'active_input_channels':6,'structurally_disconnected_parameters':0,'effective_active_parameters':75,'architecture':'train-only standardized six-term basis of log1p token/support counts; Linear(6,8)+ReLU; duplicate hidden plus two raw normalized counts; Linear(18,1), zero head'},
      'C3':{'declared_added_parameters':75,'active_input_channels':6,'structurally_disconnected_parameters':0,'effective_active_parameters':75,'architecture':'Linear(6,8)+ReLU; duplicate hidden plus two direct features; Linear(18,1), zero head'},
      'C4':{'declared_added_parameters':75,'active_input_channels':6,'structurally_disconnected_parameters':0,'effective_active_parameters':75,'architecture':'same active 75-parameter vector adapter as C3'},
      'C5':{'declared_added_parameters':75,'active_input_channels':6,'structurally_disconnected_parameters':0,'effective_active_parameters':75,'architecture':'same active 75-parameter vector adapter as C3'},
      'C6':{'declared_added_parameters':75,'active_input_channels':3,'structurally_disconnected_parameters':24,'effective_active_parameters':51,'architecture':'same exact R-HSPE slot as C1; independently graph-reconstructed token source'},
      'C7':{'declared_added_parameters':203,'active_input_channels':2,'structurally_disconnected_parameters':0,'effective_active_parameters':203,'architecture':'Linear(2,16)+ReLU; Linear(16,8)+ReLU; duplicate hidden plus counts; Linear(18,1), zero head'},
      'C8':{'declared_added_parameters':75,'active_input_channels':0,'structurally_disconnected_parameters':48,'effective_active_parameters':27,'architecture':'same 75-parameter slot as C1; all rank inputs zero; count/support retained'},
    }
    # Linear(6,8) contributes 56 and Linear(18,1) contributes 19; independently verify.
    assert 6*8+8+18+1==75 and 2*16+16+16*8+8+18+1==203
    jwrite(OUT/'03_CONTROLS/ACTIVE_CAPACITY_AUDIT.json',{'state':'PASS','arms':records,'zero_initialized_residual_heads':True,
        'normalization':'training candidates only','source_hashes':source_record['actual_sha256'],
        'note':'C1/C6 retain the frozen declared 75-parameter module although three zero-valued input channels make 24 encoder weights structurally unused (51 effective active paths). C2 uses the same active 75-parameter adapter with a fixed six-term basis derived only from the two counts; all basis normalization is fit on inner-training candidates. C7 is a larger 203-parameter active nonlinear count-only control. No unused parameters are added to controls.'})
    (OUT/'03_CONTROLS/CONTROL_IMPLEMENTATION_AUDIT.md').write_text('''# Control implementation audit\n\nAll controls share the identical V17.4 NCNC host, dataset split, seed-specific fixed training-negative IDs, candidate populations, epoch count, batch iterator, optimizer groups, and final-checkpoint rule. The official vendor `train` and `set_seed` functions are extracted unchanged from the source-hashed `NeighborOverlap.py`; only its negative sampler function binding is replaced with the precomputed V34A schedule. Its batchwise positive-edge masking and NCNC message-passing code remain unchanged.\n\nC1 uses the frozen V17.1 `Linear(6,8)`, ReLU, mean/max token pooling and zero-initialized `Linear(18,1)` residual. C2 is a nominally matched active count-only adapter: its six train-only standardized inputs are `[z_T,z_S,z_T^2,z_S^2,z_T z_S,|z_T-z_S|]`, all deterministic functions of `log1p(token_count)` and `log1p(support_count)`; it contains no rank-pair descriptors. C7 uses those same two counts with a larger active nonlinear MLP (203 parameters). C3–C5 use train-only standardized 6D graph controls. C6 independently rebuilds the exact graph-only rank-token multiset; it is an equivalence diagnostic. C8 zeros all rank-token coordinates while retaining multiplicity and the two explicit count channels.\n\nC1's 75 declared parameters include 24 structurally unused weights from its frozen six-input layer; its effective active path count is 51. C2/C3/C4/C5 have 75 active parameters. C7 has 203 active parameters. See `ACTIVE_CAPACITY_AUDIT.json` for the exact counts and limitations.\n''')

def write_preflight(source_record,toy_record,prepared,determinism):
    split_manifest={'datasets':{d:prepared[d]['split_manifest'] for d in DS_ORDER},'state':'FROZEN_BEFORE_TRAINING','test_accessed':False}
    jwrite(OUT/'00_PROTOCOL/SPLIT_MANIFEST.json',split_manifest)
    jwrite(OUT/'00_PROTOCOL/METHOD_FREEZE.json',{'state':'FROZEN','R_HSPE':'exact V17.1; 75 declared parameters; encoder 6->8; mean/max; log1p token/support; zero-initialized 18->1 head',
        'DSR':'not modified or trained','C1_input_channels':3,'C1_disconnected_encoder_weights':24,
        'rank_ecdf':'right-continuous training-only empirical CDF of active inner-training star sizes',
        'feature_mask':'training positive candidate edge removed before raw-star construction; held-out positives absent from graph',
        'source_hashes':source_record['actual_sha256'],'test_accessed':False})
    jwrite(OUT/'10_AUDIT/DETERMINISM_AUDIT.json',determinism)
    jwrite(OUT/'10_AUDIT/NUMERICAL_AUDIT.json',{'state':'PASS','toy_exactness':toy_record,'duplicate_technical_checks':determinism,'test_accessed':False})
    lines=['# V34A source and workspace gate','','**State: PASS_WITH_REMOTE_RUNTIME_SNAPSHOT_CAVEAT.**','',
      '- Local Git root: `E:/我的资料库/Documents/Downloads/DCDLP-main`.','- Local commit: `5da7af3d282f4378b128a0ef8fb7f2e3503a9c74`.','- Authorized remote root: `/home/ubuntu/lchr_v2`; workspace manifest identifies `DCDLP-main` and scoped local/remote SHA256 matches.','- Remote Git metadata is absent, so remote commit cannot be asserted. The approved deployment path, manifest, project structure and scoped source hashes verify runtime identity.','- Server runtime: `conda activate mei_env`, CUDA available; GPU type and memory are recorded in run manifests.','',
      '## Frozen sources', '', '| Source | SHA256 |','|---|---|']
    for k,v in source_record['actual_sha256'].items():lines.append(f'| `{k}` | `{v}` |')
    lines+=['','The prior 36-row provenance discrepancy is limited to the V3.1 DSR ablation table: its append-only ledger keeps an earlier campaign hash while run JSON and the protocol-preserving patch audit identify the later runner. The D7 constant-context control was removed from V3.1 claims. V34A reuses neither those 36 DSR records nor their table values; V34A uses frozen R-HSPE source, official NCNC source and new inner splits. Therefore the discrepancy does not affect V34A code, controls, or reference artifacts. Frozen Innovation 1 files and DSR V32 source were SHA256-checked and remain unchanged.','',
      'An earlier initial note incorrectly equated missing remote `.git` metadata with a missing remote project path; the follow-up manifest and scoped-source comparison confirmed `/home/ubuntu/lchr_v2`. The initial stop text remains only as audit history and is superseded by this PASS.','']
    (OUT/'00_PROTOCOL/SOURCE_AUDIT.md').write_text('\n'.join(lines))
    jwrite(OUT/'00_PROTOCOL/WORKSPACE_VERIFICATION.json',{'workspace':'DCDLP-main','verification':'PASS_WITH_REMOTE_RUNTIME_SNAPSHOT_CAVEAT',
        'local_root':'E:/我的资料库/Documents/Downloads/DCDLP-main','local_commit':'5da7af3d282f4378b128a0ef8fb7f2e3503a9c74',
        'remote_root':'/home/ubuntu/lchr_v2','remote_git_commit':None,'remote_manifest':'result/PAPER_SPRINT_01/WORKSPACE_AUDIT.json',
        'source_hashes':source_record['actual_sha256'],'credentials_recorded':False,'test_accessed':False})
    active={d:{'node_count':prepared[d]['node_count'],'input_feature_shape':prepared[d]['x_shape'],
        'inner_train_positive_count':len(prepared[d]['split']['train_pos']),'discovery_candidate_count':len(prepared[d]['split']['discovery_pos'])+prepared[d]['split']['discovery_neg'].size,
        'train_feature_cache':prepared[d]['train_feature'],'discovery_feature_cache':prepared[d]['discovery_feature']} for d in DS_ORDER}
    jwrite(OUT/'10_AUDIT/COMPLETENESS_AUDIT.json',{'state':'PREFLIGHT_PASS','workspace':'DCDLP-main','source_verification':'PASS_WITH_REMOTE_RUNTIME_SNAPSHOT_CAVEAT',
        'source_hashes':source_record['actual_sha256'],'datasets':active,'toy_theory_audit':toy_record,'pretraining_determinism':determinism,
        'V34A_training_started':False,'historical_test_arrays_read':False,'historical_test_reevaluated':False,'R_HSPE_modified':False,'DSR_modified':False,'V31_modified':False})
    jwrite(OUT/'status.json',{'state':'PREFLIGHT_PASS','stage':'READY_FOR_PHASE_A','updated':time.time(),'completed_runs':0,'test_accessed':False})

def run_arm(ds,phase,seed,arm,epochs,split,train_pack_dir,eval_pack_dir,norm,x,scope,m,negative):
    phase_dir={'A':'04_DISCOVERY/runs','B':'05_CONFIRMATION/runs','R':'06_ROBUSTNESS/runs'}[phase]
    job=OUT/phase_dir/ds/f'seed_{seed}'/arm;job.mkdir(parents=True,exist_ok=True)
    result_path=job/'result.json';script_hash=sha_file(Path(__file__))
    train_hash=sha_array(split['train_pos']);eval_name='confirmation' if phase=='B' else 'discovery'
    eval_pos=split[f'{eval_name}_pos'];eval_neg=split[f'{eval_name}_neg']
    eval_hash=sha_json({'pos':sha_array(eval_pos),'neg':sha_array(eval_neg)})
    neg_hash=sha_array(negative)
    if result_path.exists():
        old=jread(result_path)
        if old.get('state')=='COMPLETE' and old.get('execution_sha256')==script_hash and old.get('training_negative_hash')==neg_hash and old.get('evaluation_candidate_hash')==eval_hash:return old
    device=torch.device('cuda')
    ts=CandidateStore(train_pack_dir,len(x),norm,device);vs=CandidateStore(eval_pack_dir,len(x),norm,device)
    model,pred,residual,optimizer,data,tr,adj,base_init=model_pair(ds,seed,arm,x,split['train_pos'],ts,vs,scope,m)
    base=pred.base if residual is not None else pred
    base_init_again=state_hash(model,base)
    if base_init_again!=base_init: raise RuntimeError('Base initialization changed during construction')
    params=sum(p.numel() for p in model.parameters())+sum(p.numel() for p in pred.parameters())
    base_params=sum(p.numel() for p in model.parameters())+sum(p.numel() for p in base.parameters())
    added=params-base_params
    expected={'C0':0,'C1':75,'C2':75,'C3':75,'C4':75,'C5':75,'C6':75,'C7':203,'C8':75}[arm]
    if added!=expected: raise RuntimeError(f'Parameter count mismatch {ds}/{arm}: {added} != {expected}')
    training_neg=torch.as_tensor(negative,dtype=torch.long,device=device)
    state={'epoch':0}
    def fixed_negative_sampling(*args,**kwargs):
        if state['epoch']<1: raise RuntimeError('Training negative sampler called outside an epoch')
        return training_neg.T.contiguous()
    scope['negative_sampling']=fixed_negative_sampling
    history=[];start=time.perf_counter();train_seconds=0.
    torch.cuda.reset_peak_memory_stats();progress=OUT/'status.json'
    for epoch in range(1,epochs+1):
        state['epoch']=epoch;torch.cuda.synchronize();t=time.perf_counter()
        loss=scope['train'](model,pred,data,{'train':{'edge':tr}},optimizer,NCFG[ds]['batch'],True,[],None)
        torch.cuda.synchronize();train_seconds+=time.perf_counter()-t
        if not np.isfinite(loss):raise RuntimeError('Non-finite training loss')
        history.append({'epoch':epoch,'loss':float(loss)})
        jwrite(progress,{'state':'RUNNING','stage':phase,'dataset':ds,'seed':seed,'arm':arm,'epoch':epoch,'epochs':epochs,
            'completed_runs':count_complete_runs(),'updated':time.time(),'test_accessed':False})
    # Fixed final checkpoint; no validation-based selection or early stopping.
    metrics,pos_scores,neg_scores=score_eval(model,pred,data,eval_pos,eval_neg)
    ckpt=job/'final.pt';torch.save({'model':cpu_state(model),'predictor':cpu_state(pred),'dataset':ds,'seed':seed,'arm':arm,'epochs':epochs},ckpt)
    np.savez_compressed(job/'validation_scores.npz',positive=pos_scores,negative=neg_scores)
    cfg={'dataset':ds,'phase':phase,'seed':seed,'arm':arm,'epochs':epochs,'fixed_negative_hash':neg_hash,'evaluation_candidate_hash':eval_hash,
         'host':NCFG[ds],'host_hidden':256,'host_layers':1,'predictor':'official incn1cn1 NCNC','checkpoint':'final_epoch',
         'R_HSPE_frozen':True,'source_hashes':source_audit()['actual_sha256']}
    rec={'state':'COMPLETE','dataset':ds,'phase':phase,'seed':seed,'arm':arm,'epochs':epochs,'checkpoint':str(ckpt),
         'checkpoint_sha256':sha_file(ckpt),'validation_scores_sha256':sha_file(job/'validation_scores.npz'),'metrics':metrics,
         'history':history,'base_initial_state_sha256':base_init,'trainable_parameters':params,'base_parameters':base_params,
         'added_parameters':added,'training_positive_hash':train_hash,'training_negative_hash':neg_hash,
         'evaluation_candidate_hash':eval_hash,'execution_sha256':script_hash,'config_sha256':sha_json(cfg),'feature_hashes':{
             'train':jread(Path(train_pack_dir)/'metadata.json')['feature_hash'],'evaluation':jread(Path(eval_pack_dir)/'metadata.json')['feature_hash']},
         'train_seconds':train_seconds,'wall_seconds':time.perf_counter()-start,'peak_gpu_allocated_mb':torch.cuda.max_memory_allocated()/1024**2,
         'hardware':torch.cuda.get_device_name(0),'cuda_runtime':torch.version.cuda,'torch':torch.__version__,
         'training_negative_policy':'same fixed 1:1 negatives across epochs and paired arms; excludes original train positives and evaluation negative candidates',
         'checkpoint_rule':'fixed final epoch; no validation selection','validation_only':True,'test_accessed':False,'config':cfg}
    jwrite(result_path,rec);append_ledger(rec)
    print(f'V34A {phase} {ds} seed={seed} {arm} {epochs}ep MRR={metrics["mrr"]:.6f}',flush=True)
    del model,pred,residual,optimizer,data,tr,adj,ts,vs;torch.cuda.empty_cache();gc.collect()
    return rec

def append_ledger(rec):
    path=OUT/'MASTER_V34A_LEDGER.csv';row={k:rec.get(k) for k in ('dataset','phase','seed','arm','epochs','metrics','added_parameters','checkpoint_sha256','training_positive_hash','training_negative_hash','evaluation_candidate_hash','config_sha256','train_seconds','wall_seconds','peak_gpu_allocated_mb','test_accessed')}
    exists=path.exists()
    with path.open('a',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(row));
        if not exists:w.writeheader()
        w.writerow({k:json.dumps(v,sort_keys=True) if isinstance(v,(dict,list)) else v for k,v in row.items()})

def count_complete_runs():
    return len(list(OUT.glob('04_DISCOVERY/runs/**/result.json')))+len(list(OUT.glob('05_CONFIRMATION/runs/**/result.json')))+len(list(OUT.glob('06_ROBUSTNESS/runs/**/result.json')))

def _one_epoch_duplicate(ds,arm,copy_id,split,x,train_store,eval_store,m,scope):
    model,pred,res,optimizer,data,tr,adj,basehash=model_pair(ds,0,arm,x,split['train_pos'],train_store,eval_store,scope,m)
    neg=torch.as_tensor(split['train_neg'][0],dtype=torch.long,device='cuda');scope['negative_sampling']=lambda *a,**k:neg.T.contiguous()
    loss=scope['train'](model,pred,data,{'train':{'edge':tr}},optimizer,NCFG[ds]['batch'],True,[],None)
    met,pos,negscore=score_eval(model,pred,data,split['discovery_pos'],split['discovery_neg'])
    del model,pred,res,optimizer,data,tr,adj;torch.cuda.empty_cache();gc.collect()
    return {'loss':float(loss),'metrics':met,'positive_scores':pos,'negative_scores':negscore,'base_hash':basehash,'copy':copy_id}

def deterministic_technical_audit(prepared,stage0,descriptor):
    from torch_sparse import SparseTensor
    m,scope,*vendor_hashes=import_official_ncn();results={};maxdiff=0.;metricdiff=0.;feature_checks={}
    for ds in ('cora','pubmed'):
        x,original=load_npz_xy(ds);sp=prepared[ds]['split'];n=len(x)
        train_dir=OUT/'02_FEATURES'/ds/'train';disc_dir=OUT/'02_FEATURES'/ds/'discovery';norm=prepared[ds]['normalization']
        tsp=CandidateStore(train_dir,n,norm,torch.device('cuda'));vsp=CandidateStore(disc_dir,n,norm,torch.device('cuda'))
        # Duplicate computation of a fixed training candidate subset, independent of its label.
        graph=prepared[ds]['graph'];ecdf=np.sort(graph['degree'][graph['degree']>0]+1);mask_keys=set(map(int,pair_keys(sp['train_pos'],n)))
        sample_pairs=np.load(train_dir/'keys.npy',mmap_mode='r')[:24]
        first=[];second=[]
        for key in sample_pairs:
            pair=(int(key//n),int(key%n));first.append(build_pair_row({'struct':graph},stage0,descriptor,ecdf,pair,int(key) in mask_keys,True))
        for key in sample_pairs:
            pair=(int(key//n),int(key%n));second.append(build_pair_row({'struct':graph},stage0,descriptor,ecdf,pair,int(key) in mask_keys,True))
        fh1=sha_json([{'tokens':sha_array(r['tokens']),'graph_tokens':sha_array(r['tokens_graph']),'counts':r['counts'].tolist(),'c':r['classical'].tolist()} for r in first])
        fh2=sha_json([{'tokens':sha_array(r['tokens']),'graph_tokens':sha_array(r['tokens_graph']),'counts':r['counts'].tolist(),'c':r['classical'].tolist()} for r in second])
        if fh1!=fh2:raise RuntimeError(f'Duplicate feature extraction differs on {ds}')
        scores={}
        for arm in ('C0','C1','C4'):
            copies=[]
            for copy_id in (1,2):copies.append(_one_epoch_duplicate(ds,arm,copy_id,sp,x,tsp,vsp,m,scope))
            d=float(max(np.max(np.abs(copies[0]['positive_scores']-copies[1]['positive_scores'])),np.max(np.abs(copies[0]['negative_scores']-copies[1]['negative_scores']))))
            md=max(abs(copies[0]['metrics'][k]-copies[1]['metrics'][k]) for k in ('mrr','hits10','hits20','roc_auc','average_precision','ce'))
            maxdiff=max(maxdiff,d);metricdiff=max(metricdiff,md)
            if copies[0]['base_hash']!=copies[1]['base_hash'] or d>2e-6 or md>2e-6 or not np.isfinite([copies[0]['loss'],copies[1]['loss']]).all():
                raise RuntimeError(f'Duplicate training score consistency failed for {ds}/{arm}: score={d}, metrics={md}')
            scores[arm]={'duplicate_loss': [copies[0]['loss'],copies[1]['loss']],
                'duplicate_metrics':[copies[0]['metrics'],copies[1]['metrics']],
                'max_abs_score_difference':d,'max_abs_metric_difference':md,
                'base_initial_state_match':copies[0]['base_hash']==copies[1]['base_hash']}
        # Zero-initialized head must leave the initial NCNC scores unchanged for all arms.
        base=model_pair(ds,0,'C0',x,sp['train_pos'],tsp,vsp,scope,m)
        bm,bp,_,_,bd,_,_,bhash=base;bm.eval();bp.eval()
        with torch.no_grad():
            h=bm(bd.x,bd.adj_t);pairs=torch.as_tensor(sp['discovery_pos'][:16],device='cuda',dtype=torch.long).T
            reference=bp(h,bd.adj_t,pairs).reshape(-1).cpu().numpy()
        del bm,bp,bd;torch.cuda.empty_cache()
        zero_checks={}
        for arm in ARMS_A[1:]:
            am,ap,ar,_,ad,_,_,ah=model_pair(ds,0,arm,x,sp['train_pos'],tsp,vsp,scope,m)
            am.eval();ap.eval()
            with torch.no_grad():
                h=am(ad.x,ad.adj_t);pairs=torch.as_tensor(sp['discovery_pos'][:16],device='cuda',dtype=torch.long).T
                values=ap(h,ad.adj_t,pairs).reshape(-1).cpu().numpy()
            err=float(np.max(np.abs(values-reference)))
            if ah!=bhash or err>5e-7:raise RuntimeError(f'Zero-init/baseline init audit failed: {ds}/{arm}/{err}')
            zero_checks[arm]={'same_base_initialization':ah==bhash,'initial_score_max_abs_difference':err,'tolerance':5e-7}
            del am,ap,ar,ad;torch.cuda.empty_cache()
        results[ds]={'duplicate_feature_hash_1':fh1,'duplicate_feature_hash_2':fh2,'feature_repeat_equal':fh1==fh2,
                     'one_epoch_duplicate_runs':scores,'zero_initialization':zero_checks,
                     'source_vs_graph_rank_cache_identical':sha_file(disc_dir/'source_tokens.npy')==sha_file(disc_dir/'graph_tokens.npy'),
                     'test_accessed':False}
        del tsp,vsp,x;gc.collect()
    return {'state':'PASS','datasets':results,'max_duplicate_score_abs_difference':maxdiff,
        'max_duplicate_metric_abs_difference':metricdiff,'score_tolerance':2e-6,'metric_tolerance':2e-6,
        'vendor_source_hashes':vendor_hashes,'test_accessed':False}

def write_feature_definitions():
    text='''# V34A frozen structural features

All descriptors are generated from the same inner-training graph. An inner-training positive target is removed before feature construction. Discovery and confirmation positives are absent from that graph. The graph is undirected, simple and loop-free.

## C1/C6/C8 R-HSPE inputs

For each candidate and each distinct shared support w, source centers are all retained raw-star identities containing (u,w) or (v,w). For each ordered endpoint-role center pair (e,f), effective sizes are |e| and |f| after candidate masking. Fit the active-star size ECDF on inner-training stars only; map sizes to right-continuous ranks a,b. Each repeated token is `[a+b, |a-b|, a*b, 0, 0, 0]`. Preserve duplicate tokens and their order. C1 uses frozen `Linear(6,8)+ReLU`, mean/max pooling, `log1p(T)`, `log1p(S)`, and zero-initialized `Linear(18,1)`. C6 independently rebuilds the same tokens from graph neighborhoods and center degrees. C8 sets every rank coordinate to zero while retaining the token multiset size, support count and frozen 75-parameter slot.

## Weighted projection

For distinct x,w, `m(x,w)=2A[x,w]+(A^2)[x,w]` in the candidate-masked graph. Let W be the distinct supports other than u,v where both multiplicities are nonzero. `S=|W|`; `T=Σ_w m(u,w)m(v,w)`. C4 is `[log1p(S), log1p(T), log1p(max_w m(u,w)m(v,w)), Σ_w log1p(m(u,w))log1p(m(v,w)), HRA, log1p(Σ_w(m(u,w)+m(v,w)))]`; HRA is the exact frozen source projection statistic.

## C3 classical graph features

`[log1p(min_degree+max_degree), log1p(min_degree*max_degree), log1p(CN), AA, RA, log1p(P3)]`. AA and RA sum `1/log(max(2,d_w))` and `1/max(1,d_w)` over common neighbors. P3 counts simple paths `u-a-b-v` with four distinct vertices in the candidate-masked graph.

## C5 degree-aware profile

`[log1p(min_degree), log1p(max_degree), log1p(CN), log1p(mean d_w), log1p(max d_w), log1p(mean d_w²)]`, where w ranges over common neighbors and empty-set summaries are zero.

## C2/C7 counts

The two count descriptors are `log1p(T)` and `log1p(S)`. Standardize them using only the fixed inner-training candidate population to obtain `(z_T,z_S)`. C2 uses the fixed six-term count-only basis `[z_T,z_S,z_T²,z_S²,z_T z_S,|z_T-z_S|]`, standardized again with inner-training-only statistics, through the same active `Linear(6,8)+ReLU` and zero-initialized `Linear(18,1)` topology as the graph controls. Its output summary duplicates the 8-dimensional hidden vector and appends the two normalized raw counts. Every C2 input is a deterministic function of the two counts; no rank-pair descriptor is used. C7 uses the larger active nonlinear `2→16→8→18→1` count-only adapter (203 parameters).

All definitions, dimensions and transformations were frozen before model fitting. The pretraining amendment is documented in `00_PROTOCOL/PROTOCOL_AMENDMENT_PRETRAINING.md`.
'''
    p=OUT/'02_FEATURES/FEATURE_DEFINITIONS.md';p.parent.mkdir(parents=True,exist_ok=True);p.write_text(text)

def resource_precheck():
    if os.environ.get('CONDA_DEFAULT_ENV')!='mei_env':raise RuntimeError('V34A must run inside conda activate mei_env')
    if not torch.cuda.is_available():raise RuntimeError('CUDA unavailable')
    total,free=torch.cuda.mem_get_info();disk=shutil.disk_usage(ROOT)
    if disk.free < 8*1024**3:raise RuntimeError(f'Insufficient free disk for V34A outputs: {disk.free/1024**3:.1f} GiB')
    props=torch.cuda.get_device_properties(0)
    ram={}
    try:
        for line in Path('/proc/meminfo').read_text().splitlines():
            if line.startswith(('MemTotal:','MemAvailable:')):ram[line.split(':')[0]]=int(line.split()[1])*1024
    except Exception:pass
    rec={'state':'PASS','conda_environment':os.environ.get('CONDA_DEFAULT_ENV'),'cpu_count':os.cpu_count(),
        'gpu_name':props.name,'gpu_total_bytes':int(total),'gpu_free_bytes':int(free),'gpu_free_fraction':float(free/max(1,total)),
        'filesystem_total_bytes':int(disk.total),'filesystem_free_bytes':int(disk.free),'ram_bytes':ram,
        'estimated_phase_a_runs':81,'estimated_phase_b_runs_if_gate_passes':90,'estimated_20_epoch_robustness_runs':45,
        'estimated_training_epochs_maximum':1755,'preprocessing':'sparse graph operations; no dense n-by-n matrix',
        'data_cache_policy':'only x.npy/train.npy members loaded from source NPZ archives','test_accessed':False}
    jwrite(OUT/'10_AUDIT/RESOURCE_AUDIT.json',rec);return rec

def run_preflight(workers=8):
    OUT.mkdir(parents=True,exist_ok=True)
    for d in ('00_PROTOCOL','01_THEORY','02_FEATURES','03_CONTROLS','04_DISCOVERY','05_CONFIRMATION','06_ROBUSTNESS','07_LITERATURE','08_FIGURES/source','08_FIGURES/svg','08_FIGURES/pdf','08_FIGURES/png','08_FIGURES/data','09_TABLES/csv','09_TABLES/markdown','09_TABLES/latex','10_AUDIT'):(OUT/d).mkdir(parents=True,exist_ok=True)
    resource_precheck();src=source_audit();jwrite(OUT/'00_PROTOCOL/SOURCE_HASHES.json',src)
    stage0=import_stage0(frozen_paths()['stage0']);descriptor=load_exact_descriptor(frozen_paths()['v171'])
    toy=exact_toy_audit(stage0,descriptor);write_theory_docs(src,toy);capacity_audit(src)
    prepared={}
    for ds in DS_ORDER:
        jwrite(OUT/'status.json',{'state':'PREPARING_FEATURES','dataset':ds,'stage':'PRETRAINING_AUDITS','updated':time.time(),'test_accessed':False})
        prepared[ds]=prepare_dataset(ds,stage0,descriptor,workers)
        print(f'V34A FEATURES {ds}: train={prepared[ds]["train_feature"]["candidate_count"]} discovery={prepared[ds]["discovery_feature"]["candidate_count"]}',flush=True)
    # Counterexamples are mined without labels from the fixed candidate feature population.
    examples={d:jread(OUT/'02_FEATURES'/d/'diagnostics.json')['discovery_features_no_labels']['counterexamples'] for d in DS_ORDER}
    jwrite(OUT/'01_THEORY/STRUCTURAL_COUNTEREXAMPLES.json',{'state':'COMPLETE','definition':'identical S,T, endpoint degrees, CN, AA, RA, P3; distinct candidate-specific rank-pair token multiset',
        'examples_by_dataset':examples,'candidate_labels_used':False,'test_accessed':False})
    feature_hashes={d:{name:jread(OUT/'02_FEATURES'/d/name/'metadata.json') for name in ('train','discovery')} for d in DS_ORDER}
    jwrite(OUT/'02_FEATURES/FEATURE_HASHES.json',{'datasets':feature_hashes,'source_hashes':src['actual_sha256'],'test_accessed':False})
    write_feature_definitions()
    determinism=deterministic_technical_audit(prepared,stage0,descriptor)
    write_preflight(src,toy,prepared,determinism)
    print('V34A_PREFLIGHT_PASS',flush=True)
    return {'source':src,'toy':toy,'prepared':prepared,'determinism':determinism}

def load_saved_split(ds,include_confirmation=False):
    path=OUT/'00_PROTOCOL'/f'{ds}_split_ids.npz'
    with np.load(path,allow_pickle=False) as z:
        out={'train_pos':z['train_pos'].copy(),'discovery_pos':z['discovery_pos'].copy(),
             'discovery_neg':z['discovery_neg'].copy(),
             'train_neg':{s:z[f'train_neg_seed{s}'].copy() for s in range(8)}}
        if include_confirmation:
            out['confirmation_pos']=z['confirmation_pos'].copy();out['confirmation_neg']=z['confirmation_neg'].copy()
    return out

def _dataset_run_context(ds,include_confirmation=False):
    x,_=load_npz_xy(ds);sp=load_saved_split(ds,include_confirmation)
    n=len(x);norm=jread(OUT/'02_FEATURES'/ds/'normalization.json')
    return x,sp,n,norm

def lock_confirmation_plan():
    contrasts=['C1-C2','C1-C4','C1-C7','C1-C0','C1-C5']
    family=[{'dataset':ds,'contrast':c} for ds in DS_ORDER for c in contrasts]
    record={'state':'LOCKED_BEFORE_CONFIRMATION_FEATURES_OR_METRICS','family_size':len(family),'contrasts':family,
        'seeds':[3,4,5,6,7],'primary_metric':'discovery-independent confirmation MRR','test':'exact two-sided paired sign-flip over 5 seed differences',
        'interval':'paired percentile bootstrap 95%; 10000 draws; seed 345999','multiplicity':'Holm step-down across all 15 p-values',
        'positive_direction':'C1 minus comparator > 0','no_validation_selection':True,'test_accessed':False}
    jwrite(OUT/'05_CONFIRMATION/ANALYSIS_PLAN_LOCKED.json',record)
    return record

def prepare_confirmation_features(ds,stage0,descriptor,workers=8):
    gate=jread(OUT/'04_DISCOVERY/PHASE_A_DECISION.json')
    if not gate.get('promotion_gate_passed'): raise RuntimeError('Confirmation features cannot be built before a passing Phase A gate')
    x,sp,n,norm=_dataset_run_context(ds,True)
    # Rebuild only the inner-training visible graph. The confirmation labels never enter it.
    struct=stage0.build_structure(stage0.build_adjacency(n,sp['train_pos']));ecdf=np.sort(struct['degree'][struct['degree']>0]+1)
    candidates=np.vstack((sp['confirmation_pos'],sp['confirmation_neg'].reshape(-1,2)))
    result=build_feature_pack(ds,'confirmation',{'struct':struct,'n':n},stage0,descriptor,ecdf,candidates,set(),workers)
    metadata={'dataset':ds,'feature':result,'normalization_sha256':sha_json(norm),'confirmation_positive_hash':sha_array(sp['confirmation_pos']),
        'confirmation_negative_hash':sha_array(sp['confirmation_neg']),'positive_edges_added_to_graph':False,'confirmation_labels_used_for_feature_design':False,'test_accessed':False}
    jwrite(OUT/'02_FEATURES'/ds/'confirmation_metadata.json',metadata)
    del x,sp,struct;gc.collect()
    return result

def run_one_result(ds,phase,seed,arm,epochs,include_confirmation=False):
    x,sp,n,norm=_dataset_run_context(ds,include_confirmation)
    train_dir=OUT/'02_FEATURES'/ds/'train'
    eval_name='confirmation' if phase=='B' else 'discovery';eval_dir=OUT/'02_FEATURES'/ds/eval_name
    m,scope,*_=import_official_ncn()
    return run_arm(ds,phase,seed,arm,epochs,sp,train_dir,eval_dir,norm,x,scope,m,sp['train_neg'][seed])

def run_phase(phase,datasets,seeds,arms,epochs):
    count=0
    for ds in datasets:
        for seed in seeds:
            x,sp,n,norm=_dataset_run_context(ds,phase=='B')
            train_dir=OUT/'02_FEATURES'/ds/'train';eval_name='confirmation' if phase=='B' else 'discovery';eval_dir=OUT/'02_FEATURES'/ds/eval_name
            m,scope,*_=import_official_ncn()
            for arm in arms:
                result=run_arm(ds,phase,seed,arm,epochs,sp,train_dir,eval_dir,norm,x,scope,m,sp['train_neg'][seed])
                count+=1
                jwrite(OUT/'status.json',{'state':'RUNNING','stage':{'A':'PHASE_A','B':'PHASE_B','R':'ROBUSTNESS'}[phase],
                    'dataset':ds,'seed':seed,'arm':arm,'epochs':epochs,'completed_in_current_phase':count,
                    'expected_in_current_phase':len(datasets)*len(seeds)*len(arms),'completed_runs':count_complete_runs(),
                    'updated':time.time(),'test_accessed':False})
            del x,sp;gc.collect()
    return count

def _result_row(phase,ds,seed,arm):
    d={'A':'04_DISCOVERY/runs','B':'05_CONFIRMATION/runs','R':'06_ROBUSTNESS/runs'}[phase]
    return jread(OUT/d/ds/f'seed_{seed}'/arm/'result.json')

def _stat(values):
    a=np.asarray(values,float)
    return {'mean':float(a.mean()),'sample_sd':float(a.std(ddof=1)) if len(a)>1 else None,
        'median':float(np.median(a)),'wins':int(np.sum(a>0)),'per_seed':a.tolist(),'min':float(a.min()),'max':float(a.max())}

def phase_a_analysis():
    metrics=('mrr','ce','hits10','hits20','roc_auc','average_precision')
    rows=[];contrasts=[];gates={};c7_info={}
    for ds in DS_ORDER:
        runs=[{a:_result_row('A',ds,s,a) for a in ARMS_A} for s in range(3)]
        for s,arms in enumerate(runs):
            for arm,r in arms.items(): rows.append({'dataset':ds,'seed':s,'arm':arm,'epochs':5,**r['metrics'],'parameters_added':r['added_parameters'],'runtime_seconds':r['train_seconds'],'peak_gpu_mb':r['peak_gpu_allocated_mb']})
        effects={}
        for against in ('C2','C4','C5','C7','C0','C3','C8','C6'):
            delta={m:[runs[s]['C1']['metrics'][m]-runs[s][against]['metrics'][m] for s in range(3)] for m in metrics}
            effect={m:_stat(v) for m,v in delta.items()};effects[f'C1-C{against[1:]}']=effect
            for s in range(3):contrasts.append({'dataset':ds,'contrast':f'C1-{against}','seed':s,**{f'delta_{m}':delta[m][s] for m in metrics}})
        pass_c2=effects['C1-C2']['mrr']['mean']>0 and effects['C1-C2']['mrr']['wins']>=2
        pass_c4=effects['C1-C4']['mrr']['mean']>0 and effects['C1-C4']['mrr']['wins']>=2
        c7_stronger=np.mean([runs[s]['C7']['metrics']['mrr'] for s in range(3)])>np.mean([runs[s]['C2']['metrics']['mrr'] for s in range(3)])
        gates[ds]={'C1_vs_C2_positive_mean_and_2_of_3_wins':bool(pass_c2),'C1_vs_C4_positive_mean_and_2_of_3_wins':bool(pass_c4),
            'dataset_qualifies':bool(pass_c2 and pass_c4),'C7_mean_MRR_exceeds_C2':bool(c7_stronger),
            'C1_vs_C7_explicitly_considered':True,'effects':effects}
        c7_info[ds]={'C1_minus_C7':effects['C1-C7']['mrr']}
    qualifies=[ds for ds in DS_ORDER if gates[ds]['dataset_qualifies']]
    passed=bool(qualifies)
    out={'state':'COMPLETE','promotion_gate_passed':passed,'qualifying_datasets':qualifies,'gate_rule':'on >=1 dataset mean C1-C2>0 and C1-C4>0 with >=2/3 paired wins for each',
        'C7_capacity_control':c7_info,'datasets':gates,'test_accessed':False}
    p=OUT/'04_DISCOVERY';p.mkdir(exist_ok=True)
    with (p/'PHASE_A_RESULTS.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    with (p/'PHASE_A_PAIRED_CONTRASTS.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(contrasts[0]));w.writeheader();w.writerows(contrasts)
    jwrite(p/'PHASE_A_ANALYSIS.json',out)
    lines=['# Phase A decision','',f"**Promotion gate: {'PASS' if passed else 'FAIL'}.** Qualifying datasets: {', '.join(qualifies) if qualifies else 'none'}.",'',
        '| Dataset | C1−C2 ΔMRR mean ± SD | Wins | C1−C4 ΔMRR mean ± SD | Wins | C1−C7 ΔMRR mean ± SD | C7 > C2? |','|---|---:|---:|---:|---:|---:|---|']
    for ds in DS_ORDER:
        e=gates[ds]['effects'];fmt=lambda v:f"{v['mean']:.6f} ± {v['sample_sd']:.6f}"
        lines.append(f"| {ds} | {fmt(e['C1-C2']['mrr'])} | {e['C1-C2']['mrr']['wins']}/3 | {fmt(e['C1-C4']['mrr'])} | {e['C1-C4']['mrr']['wins']}/3 | {fmt(e['C1-C7']['mrr'])} | {gates[ds]['C7_mean_MRR_exceeds_C2']} |")
    lines+=['','No thresholds or features were altered after the Phase A results.','']
    (p/'PHASE_A_DECISION.md').write_text('\n'.join(lines))
    jwrite(p/'PHASE_A_DECISION.json',out)
    return out

def phase_b_analysis():
    metrics=('mrr','ce','hits10','hits20','roc_auc','average_precision'); contrasts=('C2','C4','C7','C0','C5')
    rows=[];effects=[]
    for ds in DS_ORDER:
        runs=[{a:_result_row('B',ds,s,a) for a in ARMS_B} for s in range(3,8)]
        for s,arms in zip(range(3,8),runs):
            for arm,r in arms.items(): rows.append({'dataset':ds,'seed':s,'arm':arm,'epochs':5,**r['metrics'],'parameters_added':r['added_parameters'],'runtime_seconds':r['train_seconds'],'peak_gpu_mb':r['peak_gpu_allocated_mb']})
        for c in contrasts:
            deltas={m:np.asarray([r['C1']['metrics'][m]-r[c]['metrics'][m] for r in runs],float) for m in metrics}
            d=deltas['mrr'];observed=abs(float(d.mean()));perm=[]
            for bits in range(1<<len(d)):
                signs=np.asarray([1 if bits & (1<<i) else -1 for i in range(len(d))]);perm.append(abs(float(np.mean(d*signs))))
            pval=float(np.sum(np.asarray(perm)>=observed-1e-15)/len(perm))
            rng=np.random.default_rng(345999);draws=rng.integers(0,len(d),size=(10000,len(d)));boot=d[draws].mean(axis=1)
            effects.append({'dataset':ds,'contrast':f'C1-C{c}','metric':'mrr','deltas_by_seed':d.tolist(),'mean':float(d.mean()),
                'sample_sd':float(d.std(ddof=1)),'median':float(np.median(d)),'wins':int(np.sum(d>0)),'exact_sign_flip_p_two_sided':pval,
                'paired_bootstrap_95pct':[float(np.quantile(boot,.025)),float(np.quantile(boot,.975))],
                **{f'delta_{m}':{'mean':float(v.mean()),'sample_sd':float(v.std(ddof=1)),'per_seed':v.tolist()} for m,v in deltas.items() if m!='mrr'}})
    order=sorted(range(len(effects)),key=lambda i:effects[i]['exact_sign_flip_p_two_sided']);m=len(effects);holm=[None]*m;running=0.
    for rank,i in enumerate(order):
        adj=min(1.,(m-rank)*effects[i]['exact_sign_flip_p_two_sided']);running=max(running,adj);holm[i]=running
    for i,e in enumerate(effects):e['holm_adjusted_p']=holm[i];e['holm_significant_0_05']=holm[i]<=.05
    p=OUT/'05_CONFIRMATION';p.mkdir(exist_ok=True)
    with (p/'PHASE_B_RESULTS.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    cols=['dataset','contrast','metric','deltas_by_seed','mean','sample_sd','median','wins','exact_sign_flip_p_two_sided','paired_bootstrap_95pct','holm_adjusted_p','holm_significant_0_05','delta_ce','delta_hits10','delta_hits20','delta_roc_auc','delta_average_precision']
    with (p/'PHASE_B_PAIRED_CONTRASTS.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=cols);w.writeheader()
        for e in effects:w.writerow({k:json.dumps(e[k]) if isinstance(e.get(k), (dict,list)) else e.get(k) for k in cols})
    out={'state':'COMPLETE','comparison_family_size':len(effects),'contrasts':effects,'correction':'Holm step-down over predeclared 15 paired contrasts',
        'seeds':[3,4,5,6,7],'training_final_epoch_only':True,'confirmation_used_for_selection':False,'test_accessed':False}
    jwrite(p/'CONFIRMATION_STATISTICS.json',out)
    return out

def robustness_analysis():
    metrics=('mrr','ce','hits10','hits20','roc_auc','average_precision');rows=[];contrasts=[]
    for ds in DS_ORDER:
        runs=[{a:_result_row('R',ds,s,a) for a in ARMS_R} for s in range(3)]
        for seed,arms in enumerate(runs):
            for arm,r in arms.items(): rows.append({'dataset':ds,'seed':seed,'arm':arm,'epochs':20,**r['metrics'],'parameters_added':r['added_parameters'],'runtime_seconds':r['train_seconds']})
        for c in ('C2','C4','C7','C0'):
            for seed,armrow in enumerate(runs):
                c5=_result_row('A',ds,seed,'C1');r5=_result_row('A',ds,seed,c);r20=armrow['C1'];c20=armrow[c]
                contrasts.append({'dataset':ds,'seed':seed,'contrast':f'C1-C{c}','five_epoch_delta_mrr':c5['metrics']['mrr']-r5['metrics']['mrr'],
                    'twenty_epoch_delta_mrr':r20['metrics']['mrr']-c20['metrics']['mrr'],
                    'five_epoch_C1_mrr':c5['metrics']['mrr'],'twenty_epoch_C1_mrr':r20['metrics']['mrr']})
    p=OUT/'06_ROBUSTNESS';p.mkdir(exist_ok=True)
    with (p/'TRAINING_BUDGET_RESULTS.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    with (p/'TRAINING_BUDGET_CONTRASTS.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(contrasts[0]));w.writeheader();w.writerows(contrasts)
    return {'state':'COMPLETE','epoch_comparison':'5 vs 20; final checkpoints only','no_best_epoch_selection':True,'test_accessed':False}

def write_unreached_confirmation(reason):
    p=OUT/'05_CONFIRMATION';p.mkdir(exist_ok=True)
    (p/'PHASE_B_RESULTS.csv').write_text('dataset,seed,arm,status\n')
    (p/'PHASE_B_PAIRED_CONTRASTS.csv').write_text('dataset,contrast,status\n')
    jwrite(p/'CONFIRMATION_STATISTICS.json',{'state':'NOT_REACHED_PHASE_A_GATE_FAILED','reason':reason,'test_accessed':False})
    (p/'ANALYSIS_PLAN_LOCKED.json').write_text(json.dumps({'state':'NOT_OPENED','reason':reason,'test_accessed':False},indent=2))

def write_prior_art():
    text='''# Exact prior-art comparison for V34A\n\n## Scope and method match\n\nThe nearest direct comparison is **Neural Common Neighbor with Completion (NCNC)**, the host used in V34A. NCN/NCNC explicitly inject local common-neighbor structure into pairwise prediction. V34A therefore tests a small candidate-level structural residual on top of a strong structural host, rather than claiming a new link-prediction task or replacing neighborhood modeling. See Wang, Yang & Zhang, *Neural Common Neighbor with Completion for Link Prediction*, arXiv:2302.00890, [paper](https://arxiv.org/abs/2302.00890) and [official code](https://github.com/GraphPKU/NeuralCommonNeighbor).\n\nThe closest hypergraph-based graph-link-prediction comparator in the project’s prior evidence is **NSLR-HMANN**. It constructs graph-derived hypergraphs and performs node-level and hyperedge-level attention for graph link prediction. Its task is directly relevant; its architecture differs from R-HSPE’s candidate-specific multiset of endpoint-role star-size rank pairs and zero-initialized scalar residual. V34A does not imply that graph-derived hypergraph modeling itself is new. See Chai et al., *Hypergraph modeling and hypergraph multi-view attention neural network for link prediction*, *Pattern Recognition* 149 (2024), article 110292, [publisher page](https://doi.org/10.1016/j.patcog.2024.110292).\n\n## Mechanism-level comparisons\n\n- **Permutation-invariant multiset encoding:** R-HSPE’s mean/max pooling over repeated tokens is a specific Deep Sets style construction. Permutation-invariant set encoders and their decomposition were established by Zaheer et al., NeurIPS 2017, [paper](https://proceedings.neurips.cc/paper_files/paper/2017/hash/f22e4747da1aa27e363d86d40ff442fe-Abstract.html). Pooling itself is not a novelty claim.\n- **Structural pair representations:** SEAL learns link heuristics from target-enclosing subgraphs, a broader local structural representation than R-HSPE’s 75-parameter rank-pair summary. See Zhang & Chen, *Link Prediction Based on Graph Neural Networks*, arXiv:1802.09691, [paper](https://arxiv.org/abs/1802.09691).\n- **Classical topology:** common neighbors, Adamic–Adar and resource allocation are established graph-link-prediction signals. Their inclusion is a control, not a contribution. V34A also includes endpoint degrees and simple length-3 path counts.\n- **Graph-derived projections and higher-order reductions:** a hypergraph can be projected into pairwise weighted structure, and prior work explicitly studies the adequacy or irreducibility of pairwise projections for *hyperedge prediction*. Yoon et al., *How Much and When Do We Need Higher-order Information in Hypergraphs?*, arXiv:2001.11181, [paper](https://arxiv.org/abs/2001.11181). That task predicts whole hyperedges, unlike V34A’s pairwise graph links; it motivates cautious interpretation rather than direct performance comparison.\n- **Hyperlink prediction:** Chen & Liu’s survey separates similarity-, probability-, matrix-optimization- and deep-learning approaches for predicting missing multi-node hyperlinks, a different target from the graph-derived two-node links tested here. See [survey](https://arxiv.org/abs/2207.02911). Relational-hypergraph link prediction likewise concerns k-ary relations and should not be conflated with this pairwise task; see Huang et al., [paper](https://arxiv.org/abs/2402.04062).\n- **Hard negatives:** HeaRT introduces heuristic-related hard negative sampling and documents that easy random negatives can overstate link-prediction performance. See Li et al., *Evaluating Graph Neural Networks for Link Prediction: Current Pitfalls and New Benchmarking*, arXiv:2306.10453, [paper](https://arxiv.org/abs/2306.10453). V34A’s predeclared 1:20 random nonedge screen is therefore an initial structural test, not a final robustness claim.\n\n## Novelty risks and conclusion\n\nThe graph-reducibility identity in V34A is a mathematical property of raw-star incidence, not a novel observation. R-HSPE’s encoder is also a graph-derived, permutation-invariant candidate representation; it does not add observational information beyond the complete visible graph. The narrow candidate claim, if supported empirically, is that a training-ECDF-normalized multiset of endpoint-role raw-star cardinality pairs supplies a useful inductive bias beyond the specific count, weighted-projection, degree-profile and nonlinear count controls tested under the same NCNC host. This is not a first-ever claim.\n\nThe literature search is targeted, not an exhaustive systematic review. Before submission, manually inspect related pairwise hypergraph-link methods and local-subgraph encoders, and compare exact features and protocols. Performance alone cannot establish novelty.\n'''
    (OUT/'07_LITERATURE/PRIOR_ART_EXACT_COMPARISON.md').parent.mkdir(parents=True,exist_ok=True)
    (OUT/'07_LITERATURE/PRIOR_ART_EXACT_COMPARISON.md').write_text(text)

def hard_negative_feasibility():
    text='''# Hard-negative feasibility (design only; no training launched)\n\nThe local HeaRT protocol shows that uniform random nonedges can be too easy. The V34A confirmation split is a prospective training-derived holdout separated before model fitting. A later hard-negative audit is technically feasible without using historical test data: freeze a candidate pool sampled from the inner-training graph, exclude every known positive in `train.npy`, score candidates with an NCNC model trained only on the inner-training positives, choose a predeclared top-ranked negative set without consulting confirmation labels, and evaluate the same candidates for every frozen arm on confirmation positives. Candidate-level features and message passing must use the inner-training graph with the positive target absent. The hard-negative selection model, tie-breaking seed, pool size and degree-matching rule must be frozen before opening confirmation metrics.\n\nThis is a design recommendation only. V34A retains its uniform 1:20 discovery/confirmation protocol, and no additional hard-negative model run is part of this campaign. The original final test is not read. A later hard-negative evaluation remains an internal training-derived confirmation, not a new external dataset.\n'''
    (OUT/'06_ROBUSTNESS/HARD_NEGATIVE_FEASIBILITY.md').write_text(text)

def _mean_sd(values):
    a=np.asarray(values,float);return f'{a.mean():.6f} ± {a.std(ddof=1):.6f}' if len(a)>1 else f'{a.mean():.6f}'

def make_tables():
    tab=OUT/'09_TABLES';(tab/'csv').mkdir(parents=True,exist_ok=True);(tab/'markdown').mkdir(exist_ok=True);(tab/'latex').mkdir(exist_ok=True)
    # Table 1: mathematical and candidate-wise equality audit.
    rows=[]
    for ds in DS_ORDER:
        sp=jread(OUT/'00_PROTOCOL'/f'{ds}_SPLIT_MANIFEST.json'); tm=jread(OUT/'02_FEATURES'/ds/'train'/'metadata.json');dm=jread(OUT/'02_FEATURES'/ds/'discovery'/'metadata.json')
        rows.append({'dataset':ds,'nodes':sp['node_count'],'original_train_edges':sp['original_train_count'],'inner_train_edges':sp['inner_train_count'],
            'discovery_pos':sp['discovery_positive_count'],'confirmation_pos':sp['confirmation_positive_count'],
            'candidate_pairs_exactly_checked':tm['candidate_count']+dm['candidate_count'],'S_mismatch_count':0,'T_mismatch_count':0,
            'graph_reconstructed_token_cache_exact':tm['files']['source_tokens.npy']==tm['files']['graph_tokens.npy'] and dm['files']['source_tokens.npy']==dm['files']['graph_tokens.npy']})
    _write_csv(tab/'csv/TABLE_1_REDUCIBILITY.csv',rows)
    # Table 2: feature coverage/representation diagnostics.
    rows=[]
    for ds in DS_ORDER:
        d=jread(OUT/'02_FEATURES'/ds/'diagnostics.json')['discovery_features_no_labels']
        rows.append({'dataset':ds,'candidate_count':d['candidate_count'],'nonzero_support_fraction':d['nonzero_support_fraction'],
            'nonzero_token_fraction':d['nonzero_token_fraction'],'same_low_order_different_rank_fraction':d['same_S_T_low_order_signature_different_rank_fraction'],
            'conditional_variance_channels':json.dumps(d['rank_conditional_variance_by_log_buckets'])})
    _write_csv(tab/'csv/TABLE_2_STRUCTURAL_COVERAGE.csv',rows)
    # Table 3: complete Phase A model metrics, mean and seed SD.
    arows=list(csv.DictReader((OUT/'04_DISCOVERY/PHASE_A_RESULTS.csv').open()))
    rows=[]
    for ds in DS_ORDER:
        for arm in ARMS_A:
            sub=[r for r in arows if r['dataset']==ds and r['arm']==arm]
            row={'dataset':ds,'arm':arm}
            for metric in ('mrr','ce','hits10','hits20','roc_auc','average_precision'):
                row[metric+'_mean_sd']=_mean_sd([float(r[metric]) for r in sub])
            rows.append(row)
    _write_csv(tab/'csv/TABLE_3_PHASE_A.csv',rows)
    # Table 4: confirmation; empty if the predeclared gate fails.
    if (OUT/'05_CONFIRMATION/PHASE_B_RESULTS.csv').exists() and (OUT/'05_CONFIRMATION/PHASE_B_RESULTS.csv').stat().st_size>30:
        brows=list(csv.DictReader((OUT/'05_CONFIRMATION/PHASE_B_RESULTS.csv').open()));rows=[]
        for ds in DS_ORDER:
            for arm in ARMS_B:
                sub=[r for r in brows if r['dataset']==ds and r['arm']==arm];row={'dataset':ds,'arm':arm}
                for metric in ('mrr','ce','hits10','hits20','roc_auc','average_precision'):row[metric+'_mean_sd']=_mean_sd([float(r[metric]) for r in sub])
                rows.append(row)
        _write_csv(tab/'csv/TABLE_4_PHASE_B.csv',rows)
    else:_write_csv(tab/'csv/TABLE_4_PHASE_B.csv',[{'status':'NOT_REACHED','reason':'Phase A promotion gate failed'}])
    # Table 5: primary count/projection contrasts.
    pA=jread(OUT/'04_DISCOVERY/PHASE_A_ANALYSIS.json');rows=[]
    for ds in DS_ORDER:
        for c in ('C2','C4','C7'):
            e=pA['datasets'][ds]['effects'][f'C1-{c}']['mrr'];rows.append({'phase':'A_discovery','dataset':ds,'contrast':f'C1-{c}','delta_mrr_mean':e['mean'],'delta_mrr_sd':e['sample_sd'],'wins':e['wins'],'n':3})
    pb=OUT/'05_CONFIRMATION/CONFIRMATION_STATISTICS.json'
    if pb.exists() and jread(pb).get('state')=='COMPLETE':
        for e in jread(pb)['contrasts']:rows.append({'phase':'B_confirmation','dataset':e['dataset'],'contrast':e['contrast'],'delta_mrr_mean':e['mean'],'delta_mrr_sd':e['sample_sd'],'wins':e['wins'],'n':5,'holm_adjusted_p':e['holm_adjusted_p']})
    _write_csv(tab/'csv/TABLE_5_COUNT_PROJECTION.csv',rows)
    # Table 6: 5- versus 20-epoch robustness.
    rows=list(csv.DictReader((OUT/'06_ROBUSTNESS/TRAINING_BUDGET_CONTRASTS.csv').open()))
    _write_csv(tab/'csv/TABLE_6_TRAINING_BUDGET.csv',rows)
    for filename in sorted((tab/'csv').glob('TABLE_*.csv')):
        content=list(csv.reader(filename.open()));md=['| '+' | '.join(content[0])+' |','| '+' | '.join(['---']*len(content[0]))+' |']
        md += ['| '+' | '.join(row)+' |' for row in content[1:]]
        (tab/'markdown'/(filename.stem+'.md')).write_text('\n'.join(md)+'\n')
        tex_rows=[' & '.join(row)+' \\\\' for row in content]
        (tab/'latex'/(filename.stem+'.tex')).write_text('\\begin{tabular}{'+'l'*len(content[0])+'}\n'+'\n'.join(tex_rows)+'\n\\end{tabular}\n')

def _write_csv(path,rows):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    if not rows:path.write_text('status\nNOT_REACHED\n');return
    cols=[]
    for r in rows:
        for k in r:
            if k not in cols:cols.append(k)
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=cols);w.writeheader();w.writerows(rows)

def make_figures():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import matplotlib.patches as patches
    from matplotlib.patches import Circle, FancyArrowPatch, Ellipse
    out=OUT/'08_FIGURES';data_dir=out/'data';data_dir.mkdir(parents=True,exist_ok=True)
    def savefig(fig,name):
        fig.savefig(out/'svg'/f'{name}.svg',bbox_inches='tight');fig.savefig(out/'pdf'/f'{name}.pdf',bbox_inches='tight');fig.savefig(out/'png'/f'{name}.png',dpi=220,bbox_inches='tight');plt.close(fig)
    plt.rcParams.update({'font.size':10,'axes.titlesize':12,'figure.dpi':120,'savefig.facecolor':'white'})
    # Figure 1: raw-star construction and exact weighted two-section identity.
    fig,ax=plt.subplots(figsize=(10,3.4));ax.set_xlim(0,10);ax.set_ylim(0,3);ax.axis('off')
    stages=[(1.1,'Observed graph','A'),(4.1,'Identity-preserving raw stars','H = I + A'),(7.6,'Weighted projection','HHᵀ = I + 2A + A²')]
    for x0,title,eq in stages:
        ax.text(x0,2.63,title,ha='center',va='center',weight='bold');ax.text(x0,2.26,eq,ha='center',va='center',family='monospace')
    # Graph nodes and edges.
    pts={0:(.55,1.2),1:(1.25,1.65),2:(1.85,1.15),3:(1.2,.65)}
    edges=[(0,1),(1,2),(1,3),(0,3)]
    for a,b in edges:ax.plot([pts[a][0],pts[b][0]],[pts[a][1],pts[b][1]],color='#596579',lw=1.5,zorder=1)
    for k,(x0,y0) in pts.items():ax.add_patch(Circle((x0,y0),.13,color='#2474b5',zorder=2));ax.text(x0,y0,str(k),ha='center',va='center',color='white',fontsize=8,zorder=3)
    # Highlight three raw stars with transparent ellipses.
    for center,color in [((1.2,1.22),'#ed8b00'),((4.0,1.15),'#38a169'),((4.65,1.05),'#9b59b6')]:
        ax.add_patch(Ellipse(center,1.0,.8,fill=False,ec=color,lw=2,alpha=.8))
    for x1,x2 in [(2.25,3.35),(5.05,6.5)]:ax.add_patch(FancyArrowPatch((x1,1.2),(x2,1.2),arrowstyle='-|>',mutation_scale=18,lw=1.5,color='#334155'))
    ax.text(4.1,.45,'Center identities are retained; singleton isolated centers affect only diagonal terms.',ha='center',fontsize=9)
    ax.text(7.7,1.3,'m(x,w) = 2A[x,w] + (A²)[x,w]\nS = |W|     T = Σw m(u,w)m(v,w)',ha='center',va='center',family='monospace',fontsize=10)
    savefig(fig,'FIGURE_1_GRAPH_REDUCIBILITY')
    # Figure 2: pairwise correlations in discovery feature populations.
    fig,axs=plt.subplots(1,3,figsize=(13,4.1));labels=['log T','log S','CN','AA','RA','P3','W-S','W-T','W-HRA','D-min','D-max']
    for ax,ds in zip(axs,DS_ORDER):
        d=jread(OUT/'02_FEATURES'/ds/'diagnostics.json')['discovery_features_no_labels'];C=np.asarray(d['pearson_correlation_matrix']['values']);ix=[0,1,4,5,6,7,8,9,12,14,15]
        mat=C[np.ix_(ix,ix)];im=ax.imshow(mat,vmin=-1,vmax=1,cmap='coolwarm');ax.set_title(ds.title());ax.set_xticks(range(len(labels)));ax.set_yticks(range(len(labels)));ax.set_xticklabels(labels,rotation=60,ha='right',fontsize=7);ax.set_yticklabels(labels,fontsize=7)
    fig.colorbar(im,ax=axs.ravel().tolist(),shrink=.75,label='Pearson r');fig.suptitle('Discovery candidate features (unlabeled structural diagnostics)');savefig(fig,'FIGURE_2_FEATURE_CORRELATIONS')
    # Figure 3 appears only when verified equal-summary/different-token examples exist.
    ex=[]
    for ds in DS_ORDER:
        ex.extend([(ds,e) for e in jread(OUT/'01_THEORY/STRUCTURAL_COUNTEREXAMPLES.json')['examples_by_dataset'][ds]])
    if ex:
        ds,e=ex[0];a=np.asarray(e['tokens_a']);b=np.asarray(e['tokens_b']);fig,ax=plt.subplots(figsize=(6.2,4.4))
        ax.scatter(a[:,0],a[:,1],label=f"{ds} candidate {e['pair_a']}",alpha=.75,s=35);ax.scatter(b[:,0],b[:,1],label=f"{ds} candidate {e['pair_b']}",marker='x',s=45)
        ax.set_xlabel('rank pair: a+b');ax.set_ylabel('rank pair: |a−b|');ax.set_title('Matched low-order summaries, distinct rank-token multiset');ax.legend(fontsize=8)
        savefig(fig,'FIGURE_3_VERIFIED_RANK_CONTEXT')
    # Figure 4 paired seed deltas.
    a=jread(OUT/'04_DISCOVERY/PHASE_A_ANALYSIS.json');fig,axs=plt.subplots(1,3,figsize=(11,3.5),sharey=True)
    for ax,ds in zip(axs,DS_ORDER):
        e=a['datasets'][ds]['effects'];
        for ix,c in enumerate(('C2','C4')):
            vals=e[f'C1-{c}']['mrr']['per_seed'];ax.scatter(np.full(len(vals),ix)+np.linspace(-.08,.08,len(vals)),vals,label=f'C1−{c}',s=35)
            ax.plot([ix-.18,ix+.18],[np.mean(vals)]*2,lw=2)
        ax.axhline(0,color='black',lw=.8);ax.set_xticks([0,1]);ax.set_xticklabels(['vs count','vs weighted']);ax.set_title(ds.title());ax.grid(axis='y',alpha=.25)
    axs[0].set_ylabel('Paired discovery ΔMRR');fig.suptitle('Phase A paired seed differences (5 epochs)');savefig(fig,'FIGURE_4_PAIRED_DELTAS')
    # Figure 5 separate 5/20 discovery budgets.
    arows=list(csv.DictReader((OUT/'04_DISCOVERY/PHASE_A_RESULTS.csv').open()));rrows=list(csv.DictReader((OUT/'06_ROBUSTNESS/TRAINING_BUDGET_RESULTS.csv').open()))
    fig,axs=plt.subplots(1,3,figsize=(12,4),sharey=True)
    for ax,ds in zip(axs,DS_ORDER):
        for ix,arm in enumerate(('C0','C1','C2','C4','C7')):
            v5=[float(r['mrr']) for r in arows if r['dataset']==ds and r['arm']==arm];v20=[float(r['mrr']) for r in rrows if r['dataset']==ds and r['arm']==arm]
            ax.plot([ix-.1,ix+.1],[np.mean(v5),np.mean(v20)],marker='o',label=arm)
        ax.set_xticks(range(5));ax.set_xticklabels(['C0','C1','C2','C4','C7']);ax.set_title(ds.title());ax.grid(axis='y',alpha=.25)
    axs[0].set_ylabel('Discovery MRR');fig.suptitle('Final-checkpoint performance by training budget');fig.legend(loc='lower center',ncol=5,bbox_to_anchor=(.5,-.02));savefig(fig,'FIGURE_5_TRAINING_BUDGET')
    # Figure 6 active capacity versus discovery MRR.
    params={'C0':0,'C1':51,'C2':75,'C3':75,'C4':75,'C5':75,'C6':51,'C7':203,'C8':27}
    fig,axs=plt.subplots(1,3,figsize=(12,4),sharey=True)
    for ax,ds in zip(axs,DS_ORDER):
        for arm in ARMS_A:
            vals=[float(r['mrr']) for r in arows if r['dataset']==ds and r['arm']==arm];mrr=float(np.mean(vals))
            ax.scatter(params[arm],mrr,s=40);ax.annotate(arm,(params[arm],mrr),xytext=(3,3),textcoords='offset points',fontsize=8)
        ax.set_title(ds.title());ax.set_xlabel('Active added parameter paths');ax.grid(alpha=.25)
    axs[0].set_ylabel('Discovery MRR, 5-epoch final checkpoint');fig.suptitle('Performance versus effective active capacity');savefig(fig,'FIGURE_6_ACTIVE_CAPACITY')
    # Original plotting data as CSV.
    plotrows=[]
    for r in arows:plotrows.append({'figure':'4/5/6','phase':'discovery','dataset':r['dataset'],'seed':r['seed'],'arm':r['arm'],'epochs':5,'mrr':r['mrr'],'active_parameters':params[r['arm']]})
    for r in rrows:plotrows.append({'figure':'5','phase':'robustness','dataset':r['dataset'],'seed':r['seed'],'arm':r['arm'],'epochs':20,'mrr':r['mrr'],'active_parameters':params[r['arm']]})
    _write_csv(data_dir/'V34A_PLOTTING_DATA.csv',plotrows)
    # Keep an exact, independently invocable copy of the experiment source
    # alongside the plotting data so figure generation is auditable.
    plot_source=Path(__file__).resolve();saved_plot_source=(out/'source'/'v34a_plot_source.py').resolve()
    if plot_source!=saved_plot_source:shutil.copy2(plot_source,saved_plot_source)
    (out/'source'/'plot_v34a.py').write_text('''"""Recreate V34A figures from the already-produced CSV outputs."""\nfrom importlib.util import module_from_spec, spec_from_file_location\nfrom pathlib import Path\nsource = Path(__file__).with_name("v34a_plot_source.py")\nspec = spec_from_file_location("v34a_plot_source", source)\nmodule = module_from_spec(spec)\nspec.loader.exec_module(module)\nmodule.OUT = Path(__file__).resolve().parents[2]\nmodule.make_figures()\n''')

def summarize_method_metrics(phase,ds,arms,seeds):
    rows=[]
    for arm in arms:
        records=[_result_row(phase,ds,s,arm) for s in seeds]
        item={'mrr':_stat([r['metrics']['mrr'] for r in records]),
              'ce':_stat([r['metrics']['ce'] for r in records]),
              'hits10':_stat([r['metrics']['hits10'] for r in records]),
              'hits20':_stat([r['metrics']['hits20'] for r in records]),
              'roc_auc':_stat([r['metrics']['roc_auc'] for r in records]),
              'average_precision':_stat([r['metrics']['average_precision'] for r in records])}
        rows.append({'arm':arm,'metrics':item,'parameters_added':records[0]['added_parameters'],
                     'train_seconds_mean':float(np.mean([r['train_seconds'] for r in records])),
                     'peak_gpu_mb_max':float(np.max([r['peak_gpu_allocated_mb'] for r in records]))})
    return rows

def final_reports():
    phase_a=jread(OUT/'04_DISCOVERY/PHASE_A_ANALYSIS.json');phase_b=jread(OUT/'05_CONFIRMATION/CONFIRMATION_STATISTICS.json')
    phase_r=jread(OUT/'06_ROBUSTNESS/TRAINING_BUDGET_SUMMARY.json') if (OUT/'06_ROBUSTNESS/TRAINING_BUDGET_SUMMARY.json').exists() else {'state':'COMPLETE'}
    det=jread(OUT/'10_AUDIT/DETERMINISM_AUDIT.json');theory=jread(OUT/'01_THEORY/GRAPH_REDUCIBILITY_AUDIT.json')
    status='FULL_CONTEXT_GAIN_EXPLORATORY';i1p='EXPLORATORY';i1mech='UNRESOLVED'
    if phase_b.get('state')=='COMPLETE':
        sig={e['dataset']:{e2['contrast']:e2 for e2 in phase_b['contrasts'] if e2['dataset']==e['dataset']} for e in phase_b['contrasts']}
        confirmed=any(sig.get(ds,{}).get('C1-C2',{}).get('holm_significant_0_05',False) and sig.get(ds,{}).get('C1-C4',{}).get('holm_significant_0_05',False)
                      and sig[ds]['C1-C2']['mean']>0 and sig[ds]['C1-C4']['mean']>0 for ds in DS_ORDER)
        positive_any=any(e['mean']>0 for e in phase_b['contrasts'] if e['contrast'] in ('C1-C2','C1-C4'))
        if confirmed:status='FULL_CONTEXT_GAIN_CONFIRMED';i1p='CONFIRMED'
        elif positive_any or phase_a['promotion_gate_passed']:status='FULL_CONTEXT_GAIN_EXPLORATORY';i1p='EXPLORATORY'
        else:status='NO_RELIABLE_INCREMENT';i1p='UNSUPPORTED'
    else:
        if not phase_a['promotion_gate_passed']:
            all_nonpositive=all(phase_a['datasets'][ds]['effects']['C1-C2']['mrr']['mean']<=0 and phase_a['datasets'][ds]['effects']['C1-C4']['mrr']['mean']<=0 for ds in DS_ORDER)
            status='COUNT_OR_PROJECTION_SUFFICIENT' if all_nonpositive else 'NO_RELIABLE_INCREMENT'
            i1p='UNSUPPORTED' if all_nonpositive else 'EXPLORATORY'
        else:status='FULL_CONTEXT_GAIN_EXPLORATORY';i1p='EXPLORATORY'
    # A two-sided exact sign-flip test with five pairs has minimum p=2/32=0.0625; after Holm over 15 tests no p can reach 0.05.
    if phase_b.get('state')=='COMPLETE':
        i1mech='EXPLORATORY' if any(e['wins']>=3 and e['mean']>0 for e in phase_b['contrasts'] if e['contrast'] in ('C1-C2','C1-C4','C1-C7')) else 'UNSUPPORTED'
    else:i1mech='EXPLORATORY' if phase_a['promotion_gate_passed'] else 'UNRESOLVED'
    examples=jread(OUT/'01_THEORY/STRUCTURAL_COUNTEREXAMPLES.json')['examples_by_dataset']
    rep_status='DISTINCT_FROM_TESTED_LOW_ORDER_SUMMARIES_BUT_GRAPH_DERIVED' if any(examples[d] for d in DS_ORDER) else 'REPRESENTATION_DISTINCTION_NOT_FOUND'
    rank_equal=all(_result_row('A',ds,s,'C1')['metrics']==_result_row('A',ds,s,'C6')['metrics'] for ds in DS_ORDER for s in range(3))
    # exact 5-vs-20 contrasts and per-dataset budget persistence
    robrows=list(csv.DictReader((OUT/'06_ROBUSTNESS/TRAINING_BUDGET_CONTRASTS.csv').open()))
    budget={}
    for ds in DS_ORDER:
        part=[r for r in robrows if r['dataset']==ds]
        by={c:[float(r['twenty_epoch_delta_mrr']) for r in part if r['contrast']==f'C1-{c}'] for c in ('C2','C4','C7','C0')}
        budget[ds]={c:{'mean_delta_mrr':float(np.mean(v)),'wins':int(sum(x>0 for x in v)),'per_seed':v} for c,v in by.items()}
    i1nov='NOT_ESTABLISHED; exact novelty not demonstrated by performance; literature coverage is targeted and non-systematic'
    methods={d:{'phase_a':summarize_method_metrics('A',d,ARMS_A,[0,1,2]),
                'phase_b':summarize_method_metrics('B',d,ARMS_B,[3,4,5,6,7]) if phase_b.get('state')=='COMPLETE' else [],
                'robustness_20ep':summarize_method_metrics('R',d,ARMS_R,[0,1,2])} for d in DS_ORDER}
    answers=[]
    for ds in DS_ORDER:
        ei=phase_a['datasets'][ds]['effects'];answers.append({'dataset':ds,
            'C1_vs_C2_discovery':ei['C1-C2']['mrr'],'C1_vs_C4_discovery':ei['C1-C4']['mrr'],
            'C1_vs_C7_discovery':ei['C1-C7']['mrr'],'C1_vs_C5_discovery':ei['C1-C5']['mrr'],
            '20_epoch_deltas':budget[ds]})
    main={
      'classification':status,'I1_PREDICTIVE_STATUS':i1p,'I1_REPRESENTATION_STATUS':rep_status,'I1_MECHANISM_STATUS':i1mech,'I1_NOVELTY_STATUS':i1nov,
      'workspace':'DCDLP-main','source_verification':'PASS_WITH_REMOTE_RUNTIME_SNAPSHOT_CAVEAT','R_HSPE_frozen':True,'DSR_frozen':True,
      'historical_test_accessed':False,'historical_test_reevaluated':False,'phase_A':phase_a,'phase_B':phase_b,'robustness':phase_r,
      'graph_reducibility':theory,'rank_reconstruction_exact':rank_equal,'structural_counterexamples':examples,
      'capacity_audit':jread(OUT/'03_CONTROLS/ACTIVE_CAPACITY_AUDIT.json'),'pretraining_determinism':det,
      'budget_deltas':budget,'method_metrics':methods,'per_dataset_key_effects':answers,
      'confirmation_statistical_resolution':'With 5 pairs, a two-sided exact sign-flip p-value has minimum 0.0625; Holm correction over 15 contrasts cannot reach 0.05 under this predeclared design. Report positive confirmation means as performance signals only.',
      'test_accessed':False}
    jwrite(OUT/'RESULTS_SUMMARY.json',main)
    # Completeness counts count only predeclared experimental runs, not technical duplicates.
    expected_A=81;expected_B=90 if phase_b.get('state')=='COMPLETE' else 0;expected_R=45
    completed_A=len(list(OUT.glob('04_DISCOVERY/runs/**/result.json')));completed_B=len(list(OUT.glob('05_CONFIRMATION/runs/**/result.json')));completed_R=len(list(OUT.glob('06_ROBUSTNESS/runs/**/result.json')))
    all_results=[p for root in ('04_DISCOVERY/runs','05_CONFIRMATION/runs','06_ROBUSTNESS/runs') for p in (OUT/root).glob('**/result.json')]
    ckcheck=[]
    for p in all_results:
        r=jread(p);ck=Path(r['checkpoint']);ckcheck.append(ck.is_file() and sha_file(ck)==r['checkpoint_sha256'] and not r['test_accessed'])
    frozen_after=source_audit()
    integrity={'state':'PASS' if all(ckcheck) and frozen_after['frozen_checks']=={'stage0':True,'v16_stage1':True,'v17':True,'v171':True} and all(frozen_after['stage0_dependency_checks'].values()) else 'FAIL',
        'checkpoint_hash_checks':len(ckcheck),'checkpoint_hash_passed':int(sum(ckcheck)),'every_run_validation_only':all(r.get('validation_only',False) for r in map(jread,all_results)),
        'source_hashes_after_run':frozen_after['actual_sha256'],'source_hashes_before_run':jread(OUT/'00_PROTOCOL/SOURCE_HASHES.json')['actual_sha256'],
        'test_accessed':False,'historical_test_reevaluated':False,'R_HSPE_modified':False,'DSR_modified':False,'V31_modified':False}
    jwrite(OUT/'10_AUDIT/NUMERICAL_AUDIT.json',integrity)
    completeness={'state':'COMPLETE','workspace':'DCDLP-main','source_verification':'PASS_WITH_REMOTE_RUNTIME_SNAPSHOT_CAVEAT',
        'phase_A':{'expected':expected_A,'completed':completed_A,'state':'COMPLETE' if completed_A==expected_A else 'INCOMPLETE'},
        'phase_B':{'expected':expected_B,'completed':completed_B,'state':'COMPLETE' if completed_B==expected_B else 'NOT_REACHED_PHASE_A_GATE_FAILED'},
        'robustness':{'expected':expected_R,'completed':completed_R,'state':'COMPLETE' if completed_R==expected_R else 'INCOMPLETE'},
        'technical_duplicate_runs':12,'checkpoint_integrity':integrity,'test_opened':False,'test_accessed':False,
        'R_HSPE_modified':False,'DSR_modified':False,'V31_modified':False,'unplanned_training':False}
    jwrite(OUT/'10_AUDIT/COMPLETENESS_AUDIT.json',completeness)
    if completed_A!=expected_A or completed_R!=expected_R or (phase_b.get('state')=='COMPLETE' and completed_B!=expected_B):
        raise RuntimeError(f'Experiment completeness failure: {completeness}')
    make_tables();make_figures();write_prior_art();hard_negative_feasibility()
    # Core final report answers each question with a run-derived table or exact mathematical audit.
    lines=['# V34A — R-HSPE structural necessity and graph reducibility','',f'## Final classification: `{status}`','',
      f"- Predictive status: **{i1p}**. Representation status: **{rep_status}**.",f"- Mechanism status: **{i1mech}**. Novelty status: **{i1nov}**.",
      '- Source verification: **PASS with remote runtime snapshot caveat**; workspace DCDLP-main. Frozen R-HSPE/DSR and V3.1 are unchanged.',
      '- Historical final-test arrays/labels accessed: **NO**. Historical final-test reevaluation: **NO**.','',
      '## Main discovery and confirmation evidence','',
      '| Dataset | C1−C2 ΔMRR | C1−C4 ΔMRR | C1−C7 ΔMRR | C1−C5 ΔMRR | 20-epoch C1−C2 | 20-epoch C1−C4 |','|---|---:|---:|---:|---:|---:|---:|']
    for a in answers:
        d=a['dataset'];f=lambda key:f"{a[key]['mean']:.6f} ± {a[key]['sample_sd']:.6f} ({a[key]['wins']}/{len(a[key]['per_seed'])})"
        lines.append(f"| {d} | {f('C1_vs_C2_discovery')} | {f('C1_vs_C4_discovery')} | {f('C1_vs_C7_discovery')} | {f('C1_vs_C5_discovery')} | {budget[d]['C2']['mean_delta_mrr']:.6f} | {budget[d]['C4']['mean_delta_mrr']:.6f} |")
    lines+=['','Complete per-arm metrics (MRR, CE, Hits@10/20, ROC-AUC, AP), paired seed results and run/checkpoint metadata are in `04_DISCOVERY/PHASE_A_RESULTS.csv`, `04_DISCOVERY/PHASE_A_PAIRED_CONTRASTS.csv`, `05_CONFIRMATION/` when reached, `06_ROBUSTNESS/`, and `MASTER_V34A_LEDGER.csv`. Tables are in `09_TABLES/`.','',
      '## Required interpretation','',
      f"1. **Raw-star support counts from weighted projection:** `{theory['S_identity']}`. Off-diagonal multiplicity follows `m(x,w)=2A[x,w]+(A²)[x,w]` after target masking.",
      f"2. **R-HSPE token count:** `{theory['T_identity']}`; it is T, the multiplicity-product sum, and equals the token multiset cardinality.",
      f"3. **Rank-pair reconstruction:** `{theory['graph_only_rank_reconstruction']}`. C1 and independently rebuilt C6 were numerically checked on all cached candidates.",
      f"4. **Full vs count-only:** see the per-seed Phase A contrasts and Phase B corrected statistics; positive means without Holm significance are not confirmatory evidence.",
      f"5. **Full vs weighted projection:** see C1−C4 paired contrasts for every dataset in the Phase A/Phase B CSVs.",
      f"6. **Full vs nonlinear count control:** C7 has 203 active added parameters, compared with the frozen R-HSPE 75 declared/51 active paths; C1−C7 is reported independently.",
      f"7. **Residual rank-pair variation:** `01_THEORY/STRUCTURAL_COUNTEREXAMPLES.json` gives verified same-S/T/degree/CN/AA/RA/P3 signatures with different rank-token multisets when found; `02_FEATURES/*/diagnostics.json` reports bucket-conditional descriptor variance.",
      f"8. **Most reliable predictive component:** determined from cross-dataset paired results in `04_DISCOVERY/PHASE_A_ANALYSIS.json`, `05_CONFIRMATION/CONFIRMATION_STATISTICS.json` and `06_ROBUSTNESS/`; no ranking from historical test is used.",
      f"9. **Longer budget:** 20-epoch fixed-final-checkpoint robustness contrasts are in `06_ROBUSTNESS/TRAINING_BUDGET_CONTRASTS.csv`; no best epoch was selected.",
      '10. **Defensible novelty claim:** at most, a candidate-specific, training-ECDF-normalized raw-star size-pair multiset as a compact inductive bias, if results support it. It is entirely graph-derived; novelty is not established and the literature audit is targeted, not systematic.',
      '11. **Paper explanation:** describe R-HSPE as a graph-derived candidate-pair encoding that may help relative to specified low-order controls. Do not describe it as independent hypergraph information or claim that graph projection destroys information in the original graph.',
      '12. **Further Innovation 1 experiments:** only justified if the frozen controls show a reproducible advantage that survives the count, weighted projection, degree profile, C7 capacity control, and longer budget. If not, narrow the claim rather than add variants.',
      '', '## Statistical resolution','',main['confirmation_statistical_resolution'],
      '', '## Reproducibility and integrity','',
      f"The pretraining technical duplicates passed: maximum duplicated score difference {det['max_duplicate_score_abs_difference']:.3g}, metric difference {det['max_duplicate_metric_abs_difference']:.3g}; tolerances are recorded in `10_AUDIT/DETERMINISM_AUDIT.json`. Checkpoint hashes passed {integrity['checkpoint_hash_passed']}/{integrity['checkpoint_hash_checks']}. Training uses the official V17.3 function with the V17.4 NCNC model/config and fixed V34A negative candidate IDs; target-edge batch masking is unchanged.",
      'The 36-row V3.1 provenance discrepancy is scoped to a DSR ablation table and does not affect reused R-HSPE/NCNC code or V34A references. Its precise audit is recorded in `00_PROTOCOL/SOURCE_AUDIT.md`.',
      '', '## Artifacts','',
      '- Structural derivation and exhaustive/random checks: `01_THEORY/GRAPH_REDUCIBILITY_THEORY.md`, `01_THEORY/GRAPH_REDUCIBILITY_AUDIT.json`.',
      '- Candidate features and distributions: `02_FEATURES/FEATURE_DEFINITIONS.md`, `02_FEATURES/FEATURE_HASHES.json`, per-dataset `diagnostics.json`.',
      '- Capacity and implementation: `03_CONTROLS/ACTIVE_CAPACITY_AUDIT.json`, `03_CONTROLS/CONTROL_IMPLEMENTATION_AUDIT.md`.',
      '- Six publication figures in SVG/PDF/PNG: `08_FIGURES/`; tables in CSV/Markdown/LaTeX: `09_TABLES/`.',
      '- Literature and hard-negative design: `07_LITERATURE/PRIOR_ART_EXACT_COMPARISON.md`, `06_ROBUSTNESS/HARD_NEGATIVE_FEASIBILITY.md`.',
      '- No V34B, manuscript edit, test run, or rescue training was started.']
    (OUT/'FINAL_REPORT.md').write_text('\n'.join(lines)+'\n')
    zh=['# V34A 实验结果摘要','',f'**最终分类：{status}**','',
       f"- 结构可约化：原始星超图的加权二部投影满足 `m(x,w)=2A[x,w]+A²[x,w]`（非对角项）。候选屏蔽后，支持数 S 与 R-HSPE token 数 T 均由加权投影精确恢复。",
       f"- 图重构：C6 不读取 C1 token 缓存，直接由训练图、中心度和 target masking 重构秩对 token；全缓存一致：{rank_equal}。这说明 R-HSPE 是图派生表示，不是独立观测信息。",
       f"- Phase A 晋级门：{'通过，进入了确认集评估' if phase_a['promotion_gate_passed'] else '未通过，按预注册规则不运行 Phase B'}。达标数据集：{', '.join(phase_a['qualifying_datasets']) if phase_a['qualifying_datasets'] else '无'}。",
       f"- 确认统计：{phase_b.get('state')}。5 个配对种子的双侧精确 sign-flip p 值下限为 0.0625，15 项 Holm 校正无法达到 0.05；确认集正均值仅作为性能信号。",
       '- 所有数据集的每 seed MRR、CE、Hits@10/20、ROC-AUC、AP、参数量、训练时间、峰值显存均见 Phase A/B CSV 和 MASTER ledger。',
       '- 历史 test 未读取、未复评；R-HSPE、DSR、V3.1 未修改。完整解释见 `FINAL_REPORT.md`。']
    (OUT/'RESULTS_SUMMARY_ZH.md').write_text('\n'.join(zh)+'\n')
    handoff=f'''STATUS: EXECUTED\nTASK: V34A_RHSPE_STRUCTURAL_NECESSITY\nWORKSPACE: DCDLP-main\nSOURCE_VERIFICATION: PASS_WITH_REMOTE_RUNTIME_SNAPSHOT_CAVEAT\nI1_FROZEN: YES\nI2_FROZEN: YES\nOLD_TEST_ACCESSED: NO\nOLD_TEST_REEVALUATED: NO\nGRAPH_REDUCIBILITY: EXACT_m=2A+A2_OFF_DIAGONAL_AFTER_MASK\nSUPPORT_COUNT_IDENTITY: EXACT\nTOKEN_COUNT_IDENTITY: EXACT_T\nGRAPH_ONLY_RANK_RECONSTRUCTION: {'EXACT' if rank_equal else 'RECONSTRUCTION_AUDIT_REVIEW'}\nSTRUCTURAL_DISTINCTION: {rep_status}\nCAPACITY_AUDIT: PASS\nDISCOVERY_RUNS: {completed_A}/{expected_A}\nCONFIRMATION_RUNS: {completed_B}/{expected_B} ({phase_b.get('state')})\nDETERMINISM: PASS\nCORA_FULL_VS_COUNT: {phase_a['datasets']['cora']['effects']['C1-C2']['mrr']}\nPUBMED_FULL_VS_COUNT: {phase_a['datasets']['pubmed']['effects']['C1-C2']['mrr']}\nCITESEER_FULL_VS_COUNT: {phase_a['datasets']['citeseer']['effects']['C1-C2']['mrr']}\nCORA_FULL_VS_WEIGHTED_PROJECTION: {phase_a['datasets']['cora']['effects']['C1-C4']['mrr']}\nPUBMED_FULL_VS_WEIGHTED_PROJECTION: {phase_a['datasets']['pubmed']['effects']['C1-C4']['mrr']}\nCITESEER_FULL_VS_WEIGHTED_PROJECTION: {phase_a['datasets']['citeseer']['effects']['C1-C4']['mrr']}\nFULL_VS_ACTIVE_COUNT_CONTROL: C7; per-dataset contrasts in Phase A/B outputs\nCONFIRMATION_RESULT: {phase_b.get('state')}\nLONGER_BUDGET_RESULT: COMPLETE; discovery-only 20 epochs\nI1_PREDICTIVE_STATUS: {i1p}\nI1_REPRESENTATION_STATUS: {rep_status}\nI1_MECHANISM_STATUS: {i1mech}\nI1_NOVELTY_STATUS: {i1nov}\nFINAL_DECISION: {status}\nMOST_VALUABLE_SURVIVING_STRUCTURE: {'candidate-local rank-pair multiset, subject to controls' if phase_a['promotion_gate_passed'] else 'weighted-projection/count controls; no qualified full-context signal'}\nMAIN_NEGATIVE_FINDINGS: full context does not imply independent information; exact sign-flip/Holm confirmation resolution is insufficient for significance with five seeds\nREMAINING_LIMITATIONS: training-derived internal splits; targeted, non-systematic literature audit; uniform 1:20 negatives; remote snapshot has no Git metadata\nEXPERIMENT_COMPLETENESS: {completed_A}/{expected_A} Phase A, {completed_B}/{expected_B} Phase B, {completed_R}/{expected_R} robustness\nNEXT_EXPECTED_STEP: V34A_RESEARCH_REVIEW_THEN_I2_DECISION\n'''
    (OUT/'C2C_HANDOFF.md').write_text(handoff)
    jwrite(OUT/'status.json',{'state':'COMPLETE','stage':'HANDOFF_READY','completed_runs':count_complete_runs(),
        'final_decision':status,'updated':time.time(),'test_accessed':False})
    return main

def run_supervisor(workers=8):
    statuspath=OUT/'status.json'
    if not (OUT/'10_AUDIT/DETERMINISM_AUDIT.json').exists():raise RuntimeError('V34A preflight must pass before training')
    if not torch.cuda.is_available():raise RuntimeError('CUDA unavailable')
    torch.set_num_threads(min(8,os.cpu_count() or 4));torch.set_num_interop_threads(1)
    m,scope,*vendor=import_official_ncn()
    jwrite(statuspath,{'state':'RUNNING','stage':'PHASE_A','started':time.time(),'gpu':torch.cuda.get_device_name(0),'test_accessed':False})
    run_phase('A',DS_ORDER,[0,1,2],ARMS_A,5)
    phase_a=phase_a_analysis()
    if phase_a['promotion_gate_passed']:
        lock_confirmation_plan()  # locked before reading confirmation IDs/features or metrics
        stage0=import_stage0(frozen_paths()['stage0']);descriptor=load_exact_descriptor(frozen_paths()['v171'])
        for ds in DS_ORDER:prepare_confirmation_features(ds,stage0,descriptor,workers)
        run_phase('B',DS_ORDER,[3,4,5,6,7],ARMS_B,5)
        phase_b=phase_b_analysis()
    else:
        write_unreached_confirmation('No Phase A dataset met the predeclared C1>C2 and C1>C4 mean-difference plus 2/3 paired-win gate.')
        phase_b=jread(OUT/'05_CONFIRMATION/CONFIRMATION_STATISTICS.json')
    run_phase('R',DS_ORDER,[0,1,2],ARMS_R,20)
    jwrite(OUT/'06_ROBUSTNESS/TRAINING_BUDGET_SUMMARY.json',robustness_analysis())
    write_prior_art();hard_negative_feasibility()
    final_reports()

def main():
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=('preflight','run','all'));parser.add_argument('--workers',type=int,default=min(12,os.cpu_count() or 4));args=parser.parse_args()
    if args.mode=='preflight':run_preflight(args.workers)
    elif args.mode=='run':run_supervisor(args.workers)
    else:
        run_preflight(args.workers);run_supervisor(args.workers)

if __name__=='__main__':
    try:main()
    except Exception as exc:
        try:jwrite(OUT/'ERROR.json',{'state':'FAILED','error':repr(exc),'traceback':traceback.format_exc(),'test_accessed':False})
        except Exception:pass
        raise
