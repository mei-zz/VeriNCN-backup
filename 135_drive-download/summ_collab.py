import json, glob, statistics, os
roots = {
    'MAIN': '/home/zhoulihui/DCDLP_MAIN/L3_RESP_SET_COLLAB100_20261021/results',
    'ANCHOR': '/home/zhoulihui/DCDLP_MAIN/L3_COLLAB_ANCHOR_20261022/results',
}
for tag, root in roots.items():
    rows = {}
    for p in sorted(glob.glob(root + '/*/seed*/result.json')):
        p = p.replace('\\', '/')
        arm = p.split('/')[-3]; seed = p.split('/')[-2]
        d = json.load(open(p)); v = d['validation']
        rows.setdefault(arm, {})[seed] = {e: v[e].get('hits50', v[e].get('hits@50')) for e in v if e in ('20', '50', '100')}
    for arm, sd in rows.items():
        print(tag, arm, sd)
        for e in ('20', '50', '100'):
            vals = [sd[s][e] for s in sd if e in sd[s] and sd[s][e] is not None]
            if vals:
                print(f'   epoch{e} hits50 mean={statistics.mean(vals):.6f} n={len(vals)}')
