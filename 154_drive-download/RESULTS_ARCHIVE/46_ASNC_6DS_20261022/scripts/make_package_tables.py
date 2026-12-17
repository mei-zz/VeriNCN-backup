"""Assemble the final evidence tables from the server JSONs."""
import json, os, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), 'RESULTS_ARCHIVE', '46_ASNC_6DS_20261022')
DS_ORDER = ['citeseer', 'cora', 'pubmed', 'amazon_photo', 'coauthor_cs', 'amazon_computers']
POOL_ORDER = ['random', 'hard', 'A_10_6_4', 'B_5_5_10', 'C_15_3_2', 'D_random2hop', 'E_7_7_6']


def load(name, default):
    p = os.path.join(HERE, name)
    return json.load(open(p)) if os.path.exists(p) else default


def agg_auto(auto, ds, arm, pool):
    rows = auto.get(ds, {}).get(arm, {}).get(pool, [])
    if not rows: return None
    return dict(n=len(rows),
                raw=float(np.mean([r['raw']['mrr'] for r in rows])),
                raw_auc=float(np.mean([r['raw']['auc'] for r in rows])),
                asnc=float(np.mean([r['asnc']['mrr'] for r in rows])),
                asnc_auc=float(np.mean([r['asnc']['auc'] for r in rows])),
                applied=float(np.mean([r['applied'] for r in rows])),
                votes={k: int(np.sum([r['votes'][k] for r in rows])) for k in ('cdf', 'mean')})


def agg_extra(extra, ds, arm, pool):
    for r in extra:
        if r['dataset'] == ds and r['arm'] == arm and r['pool'] == pool and r['rows']:
            rows = r['rows']
            return dict(n=len(rows), raw=float(np.mean([x['raw']['mrr'] for x in rows])),
                        asnc=float(np.mean([x['asnc']['mrr'] for x in rows])),
                        applied=float(np.mean([x['applied'] for x in rows])))
    return None


def main():
    auto = load('ASNC_AUTO_FINAL.json', {})
    extra = load('ASNC_EXTRA_HOSTS.json', [])
    abl = load('ABLATE_FINAL.json', [])
    heur = load('HEUR_FINAL.json', [])
    mech = load('MECHANISM.json', [])
    ci = load('ASNC_CI.json', [])
    print('loaded auto=%d abl=%d heur=%d mech=%d ci=%d' % (len(auto), len(abl), len(heur), len(mech), len(ci)))
    os.makedirs(OUT, exist_ok=True)
    L = []
    L.append('# ASNC — result tables\n')
    L.append('Validation-only.  Mean over seeds.  Δ = ASNC-auto − raw.\n')

    # T1 main M0
    L.append('## T1. Main result (M0 host)\n')
    L.append('| dataset | pool | raw MRR | ASNC MRR | Δ | raw AUC | ASNC AUC | applied | votes cdf/mean |')
    L.append('|---|---|---:|---:|---:|---:|---:|---:|---|')
    for ds in DS_ORDER:
        for pool in POOL_ORDER:
            r = agg_auto(auto, ds, 'M0', pool)
            if not r: continue
            L.append('| %s | %s | %.4f | %.4f | %+.4f | %.4f | %.4f | %.2f | %d/%d |' % (
                ds, pool, r['raw'], r['asnc'], r['asnc'] - r['raw'], r['raw_auc'], r['asnc_auc'], r['applied'],
                r['votes']['cdf'], r['votes']['mean']))
    L.append('')

    # T2 hosts
    L.append('## T2. Host generality (mixed pools A and D)\n')
    L.append('| dataset | host | A raw | A ASNC | ΔA | D raw | D ASNC | ΔD |')
    L.append('|---|---|---:|---:|---:|---:|---:|---:|')
    for ds in DS_ORDER:
        for arm in ['M0', 'RAW_SET', 'RESP_SET', 'ELPH', 'GCN_DOT']:
            a = agg_auto(auto, ds, arm, 'A_10_6_4') or agg_extra(extra, ds, arm, 'A_10_6_4')
            d = agg_auto(auto, ds, arm, 'D_random2hop') or agg_extra(extra, ds, arm, 'D_random2hop')
            if not a: continue
            L.append('| %s | %s | %.4f | %.4f | %+.4f | %.4f | %.4f | %+.4f |' % (
                ds, arm, a['raw'], a['asnc'], a['asnc'] - a['raw'],
                d['raw'] if d else float('nan'), d['asnc'] if d else float('nan'),
                (d['asnc'] - d['raw']) if d else float('nan')))
    L.append('')

    # T3 ablation
    L.append('## T3. Ablation on M0 (means; ASNC-auto from T1)\n')
    L.append('| dataset | pool | raw | LCN | SGC | SNC-all | SNC-neg | ASNC-auto |')
    L.append('|---|---|---:|---:|---:|---:|---:|---:|')
    for ds in DS_ORDER:
        for pool in ['random', 'A_10_6_4', 'B_5_5_10', 'D_random2hop']:
            r = next((x for x in abl if x['dataset'] == ds and x['arm'] == 'M0' and x['pool'] == pool), None)
            a = agg_auto(auto, ds, 'M0', pool)
            if not r: continue
            L.append('| %s | %s | %.4f | %.4f | %.4f | %.4f | %.4f | %s |' % (
                ds, pool, r['mrr']['raw'], r['mrr']['lcn'], r['mrr']['sgc'], r['mrr']['snc_all'], r['mrr']['snc_neg'],
                ('%.4f' % a['asnc']) if a else '—'))
    L.append('')

    # T4 external raw
    L.append('## T4. External baselines, raw MRR (pool A / random)\n')
    L.append('| dataset | CN | AA | RA | GCN-IP | ELPH | M0 |')
    L.append('|---|---:|---:|---:|---:|---:|---:|')
    for ds in DS_ORDER:
        def hv(arm, pool):
            r = next((x for x in heur if x['dataset'] == ds and x['arm'] == arm and x['pool'] == pool), None)
            return r['raw']['mrr'] if r else float('nan')
        def gv(arm, pool):
            r = agg_auto(auto, ds, arm, pool)
            return r['raw'] if r else float('nan')
        L.append('| %s | %.4f | %.4f | %.4f | %.4f | %.4f | %.4f |' % (
            ds, hv('CN', 'A_10_6_4'), hv('AA', 'A_10_6_4'), hv('RA', 'A_10_6_4'),
            gv('GCN_DOT', 'A_10_6_4'), gv('ELPH', 'A_10_6_4'), gv('M0', 'A_10_6_4')))
    L.append('')

    # T5 mechanism
    if mech:
        L.append('## T5. Error composition by structural bucket (pool A, seed 0)\n')
        L.append('Fixed SNC (CDF, diversity screen only, no gain gate); the Amazon/Coauthor rows show why the gain gate is necessary.\n')
        L.append('| dataset | raw MRR | fixed-SNC MRR | below/same/above before | below/same/above after |')
        L.append('|---|---:|---:|---|---|')
        for r in mech:
            L.append('| %s | %.4f | %.4f | %d/%d/%d | %d/%d/%d |' % (
                r['dataset'], r['raw']['mrr'], r['cal']['mrr'], r['lower_above'], r['same_above'], r['higher_above'],
                r['lower_above_cal'], r['same_above_cal'], r['higher_above_cal']))
        L.append('')

    # T6 CIs
    if ci:
        L.append('## T6. Per-query bootstrap 95% CIs (M0)\n')
        L.append('| dataset | pool | seed | ΔMRR | 95% CI | wins/losses |')
        L.append('|---|---|---:|---:|---|---:|')
        for r in ci:
            L.append('| %s | %s | %d | %+.4f | [%+.4f, %+.4f] | %d/%d |' % (
                r['dataset'], r['pool'], r['seed'], r['delta'], r['ci'][0], r['ci'][1], r['wins'], r['losses']))
        L.append('')

    open(os.path.join(OUT, 'TABLES.md'), 'w', encoding='utf-8').write('\n'.join(L))
    print('wrote', os.path.join(OUT, 'TABLES.md'), len(L), 'lines')


if __name__ == '__main__':
    main()
