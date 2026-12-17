import itertools, json, math, time
from bisect import bisect_right
from pathlib import Path

OUT = Path(__file__).resolve().parent / 'SUPPORT_PARTITION_EXHAUSTIVE_TOY_AUDIT.json'

def pair_feature(n, edge_bits, edge_list, uv):
    base_adj = [0] * n
    edge_present = False
    for idx, (a,b) in enumerate(edge_list):
        if (edge_bits >> idx) & 1:
            base_adj[a] |= 1 << b
            base_adj[b] |= 1 << a
            if (a,b) == uv:
                edge_present = True
    adj = list(base_adj)
    if edge_present:
        u,v = uv
        adj[u] &= ~(1 << v); adj[v] &= ~(1 << u)
    deg = [x.bit_count() if hasattr(int, 'bit_count') else bin(x).count('1') for x in adj]
    base_deg = [x.bit_count() if hasattr(int, 'bit_count') else bin(x).count('1') for x in base_adj]
    ecdf = sorted(d+1 for d in base_deg if d > 0)
    if not ecdf:
        ecdf = [1]
    # Each non-isolated center defines its raw star {center} U N(center).
    incident = [0] * n
    for c in range(n):
        if deg[c] == 0:
            continue
        members = adj[c] | (1 << c)
        for x in range(n):
            if (members >> x) & 1:
                incident[x] |= 1 << c
    u,v = uv
    groups=[]
    for w in range(n):
        if w == u or w == v:
            continue
        left = incident[u] & incident[w]
        right = incident[v] & incident[w]
        if not left or not right:
            continue
        tokens=[]
        for c in range(n):
            if not ((left >> c) & 1):
                continue
            size_c = deg[c] + 1
            if size_c <= 1:
                continue
            r_c = bisect_right(ecdf, size_c)
            for d in range(n):
                if not ((right >> d) & 1):
                    continue
                size_d = deg[d] + 1
                if size_d <= 1:
                    continue
                r_d = bisect_right(ecdf, size_d)
                # The frozen descriptor (r+s, |r-s|, r*s) is one-to-one
                # with the unordered rank pair {r,s}; common denominator=len(ecdf).
                tokens.append((min(r_c,r_d), max(r_c,r_d)))
        if tokens:
            groups.append(tuple(sorted(tokens)))
    groups=tuple(sorted(groups))
    flat=tuple(sorted(t for g in groups for t in g))
    # Existing simple summaries, all computed after target masking.
    nu=[x for x in range(n) if (adj[u]>>x)&1]
    nv=[x for x in range(n) if (adj[v]>>x)&1]
    cn_mask=adj[u] & adj[v]
    cn=cn_mask.bit_count() if hasattr(int,'bit_count') else bin(cn_mask).count('1')
    p3=0
    for a in nu:
        p3 += (adj[a] & adj[v]).bit_count() if hasattr(int,'bit_count') else bin(adj[a] & adj[v]).count('1')
    signature=(flat,len(groups),tuple(sorted((deg[u],deg[v]))),cn,p3)
    return signature, groups, flat

start=time.time(); summaries=[]; total_graphs=0; total_candidate_contexts=0; found=None
for n in (4,5,6):
    edges=list(itertools.combinations(range(n),2)); graph_count=1<<len(edges); contexts=0; graph_hit=None
    for bits in range(graph_count):
        seen={}
        for uv in edges:
            sig,groups,flat=pair_feature(n,bits,edges,uv); contexts+=1
            old=seen.get(sig)
            if old is not None and old['groups'] != groups:
                graph_hit={'n':n,'edge_bitmask':bits,'edges':[list(edges[i]) for i in range(len(edges)) if (bits>>i)&1],
                           'candidate_1':old['pair'],'candidate_2':list(uv),
                           'same_flat_rank_pair_multiset':True,'same_support_count':len(groups),
                           'same_masked_endpoint_degree_pair_cn_p3':True,
                           'flat_token_count':len(flat),'grouping_1':[list(map(list,g)) for g in old['groups']],
                           'grouping_2':[list(map(list,g)) for g in groups]}
                found=graph_hit; break
            if old is None:
                seen[sig]={'pair':list(uv),'groups':groups}
        if found:
            break
    summaries.append({'n':n,'graphs_exhausted':graph_count if not found else bits+1,'candidate_contexts_checked':contexts,
                      'counterexample_found':graph_hit is not None})
    total_graphs += summaries[-1]['graphs_exhausted']; total_candidate_contexts += contexts
    if found:
        break
result={'state':'COMPLETE','definition':'candidate-masked raw-star incidence; candidate tokens use the exact V17.1 descriptor rank pair represented losslessly as unordered empirical-rank integers; group is the unordered per-support token multiset','counterexample_requirement':'same graph, same exact flat rank-pair multiset, same support count, same candidate-masked endpoint degree pair/CN/P3, but different unlabeled support-group partition','search':summaries,'graphs_visited':total_graphs,'candidate_contexts_checked':total_candidate_contexts,'counterexample':found,'elapsed_seconds':time.time()-start,'test_data_used':False,'labels_used':False}
OUT.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:result[k] for k in ('state','search','graphs_visited','candidate_contexts_checked','counterexample','elapsed_seconds')},indent=2))

