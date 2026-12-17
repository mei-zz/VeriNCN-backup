"""Aggregate Stage 0 JSONs into facts and Markdown. Read-only."""
import json, csv
from pathlib import Path
import numpy as np

OUT = Path('/home/zhoulihui/cspi_stage0_20261115')


def load(name):
    p = OUT / name
    return json.loads(p.read_text()) if p.exists() else {}


def mean(vals):
    vals = [v for v in vals if v is not None and np.isfinite(v)]
    return float(np.mean(vals)) if vals else None


def fmt(v, n=4):
    return 'NA' if v is None else f'{v:.{n}f}'


def main():
    ana = load('STAGE0_ANALYSIS.json')
    part = load('STAGE0_PARTITION_SUMMARY.json')
    tail = load('TAIL_PROBE.json')
    mathc = load('MATH_CHECKS.json')
    collab = load('COLLAB_AUDIT.json')
    facts = {}
    # evidence aggregate
    ev = ana.get('evidence', [])
    datasets = ['Cora', 'Citeseer', 'Pubmed']
    variants = ['ncnc', 'b2', 'row', 'unary_capacity', 'exact', 'meanfield',
                'no_pair', 'no_card', 'independent', 'pair_null']
    evagg = {}
    for ds in datasets:
        for v in variants:
            rows = [r for r in ev if r['dataset'] == ds and r['variant'] == v and r['point'] == 'best']
            if not rows:
                continue
            evagg[f'{ds}/{v}'] = {k: mean([r.get(k) for r in rows]) for k in ('hits20', 'hits50', 'hits100', 'ap', 'auc', 'pauc1')}
    facts['evidence_best_mean'] = evagg
    # partition aggregate
    pagg = {}
    for key, c in part.get('cases', {}).items():
        ds, seed, variant = key.rsplit('_', 2)
        d = pagg.setdefault(f'{ds}/{variant}', {'n': 0})
        for k in ('Dout', 'Din', 'A1', 'gpos', 'gneg', 'gap_diff', 'gap_common', 'cancellation', 'route', 'partition'):
            d[k] = mean([d.get(k), c[k]['rms']])
        for k in ('unary', 'pair', 'cover', 'triad'):
            d[k] = mean([d.get(k), c['channel_desc'][k]['rms']])
        d['gpos_rms'] = mean([d.get('gpos_rms'), c['gpos']['rms']])
        d['gneg_rms'] = mean([d.get('gneg_rms'), c['gneg']['rms']])
        d['gap_diff_rms'] = mean([d.get('gap_diff_rms'), c['gap_diff']['rms']])
        d['cancellation_mean'] = mean([d.get('cancellation_mean'), c['cancellation']['mean']])
        d['class_gap_corr'] = None
        d['cancellation_gt_0_8'] = None
        d['post_disp_mean'] = mean([d.get('post_disp_mean'), c['post_disp']['rms']])
        d['post_contrast_rms'] = mean([d.get('post_contrast_rms'), c['post_contrast']['rms']])
        d['entropy_pos_mean'] = None
        d['entropy_neg_mean'] = None
        d['n'] += 1
        d['hit100_best'] = c['metrics']['final']['hits100']
        d['hit20_best'] = c['metrics']['final']['hits20']
        d['pauc_best'] = c['metrics']['final']['pauc1']
    facts['partition_aggregate'] = pagg
    # D0 aggregate
    d0agg = {}
    for ds, seeds in ana.get('d0', {}).items():
        d0agg[ds] = {}
        for key in ('metrics_original', 'metrics_full', 'metrics_partition'):
            d0agg[ds][key] = {m: mean([s[key][m] for s in seeds.values()]) for m in ('hits20', 'hits50', 'hits100', 'ap', 'auc', 'pauc1')}
        d0agg[ds]['r2_full'] = mean([s['r2_full'] for s in seeds.values()])
    facts['d0_aggregate'] = d0agg
    # calibration aggregate
    calagg = {}
    for ds, seeds in ana.get('calibration', {}).items():
        calagg[ds] = {}
        for key in ('original', 'din_scaled', 'din_affine', 'a1_scaled', 'a1_affine',
                    'partition_scaled', 'simple_channel_logistic', 'simple_cov_logistic'):
            calagg[ds][key] = {m: mean([s['metrics'][key][m] for s in seeds.values()]) for m in ('hits20', 'hits50', 'hits100', 'ap', 'auc', 'pauc1')}
    facts['calibration_aggregate'] = calagg
    # route aggregate
    routeagg = {}
    for ds, seeds in ana.get('cases', {}).items():
        pass
    for key, c in ana.get('cases', {}).items():
        ds = key.rsplit('_s', 1)[0]
        d = routeagg.setdefault(ds, {'n': 0})
        for k in ('base', 'final', 'route1', 'route0', 'ref0'):
            for m in ('hits20', 'hits50', 'hits100', 'ap', 'auc', 'pauc1'):
                d.setdefault(k + '_' + m, []).append(c[k][m])
        for k, v in c['route_stats'].items():
            if isinstance(v, (int, float)):
                d.setdefault('route_' + k, []).append(v)
        d['n'] += 1
    for ds, d in routeagg.items():
        for k in list(d):
            if isinstance(d[k], list):
                d[k] = mean(d[k])
    facts['route_aggregate'] = routeagg
    # tail aggregate
    tailagg = {}
    for key, c in tail.get('cases', {}).items():
        ds = key.rsplit('_s', 1)[0]
        d = tailagg.setdefault(ds, {'n': 0})
        for k in ('tail_mass_mean', 'tail_mass_median', 'tail_mass_p90', 'tail_count_mean', 'gap_mean',
                  'gap_nonpositive_fraction', 'kv_mean', 'kv0_fraction', 'spearman_tail_resid', 'spearman_tail_partition'):
            d[k] = mean([d.get(k), c.get(k)])
        d['n'] += 1
    facts['tail_aggregate'] = tailagg
    facts['math_checks'] = mathc
    facts['collab'] = dict(
        partition_gib=collab.get('partition_cache', {}).get('total_gib'),
        utility_gib=collab.get('utility_cache', {}).get('total_gib'),
        identical=collab.get('comparison', {}).get('identical_files'),
        common=collab.get('comparison', {}).get('common_files'),
        source_gib=collab.get('source_cache', {}).get('size_gib'),
        network=collab.get('network'), external=collab.get('external'),
        run_refs=len(collab.get('run_references', [])), deps=len(collab.get('dependency_files', [])))
    (OUT / 'STAGE0_FACTS.json').write_text(json.dumps(facts, indent=2))
    # markdown
    L = []
    L.append('# Stage 0 实际诊断结果（2026-11-15）\n')
    L.append('固定已有 checkpoint / 逐边结果 / same-checkpoint 势；不训练、不打开 test。所有数值为 validation。\n')
    L.append('## 1. 证据矩阵（best，三 seed 均值）\n')
    L.append('| 数据集 | 方法 | H20 | H50 | H100 | AP | AUC | pAUC |')
    L.append('|---|---:|---:|---:|---:|---:|---:|---:|')
    for ds in datasets:
        for v in variants:
            r = evagg.get(f'{ds}/{v}')
            if r:
                L.append(f'| {ds} | {v} | {fmt(r["hits20"])} | {fmt(r["hits50"])} | {fmt(r["hits100"])} | {fmt(r["ap"])} | {fmt(r["auc"])} | {fmt(r["pauc1"])} |')
    L.append('\n## 2. Partition 通道与单类误差\n')
    L.append('| 数据集/推理 | channel unary | pair | cover | triad | D_out RMS | D_in RMS | A1 RMS | g+ RMS | g- RMS | gap corr | cancel | route RMS |')
    L.append('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    for key, d in pagg.items():
        L.append(f'| {key} | {fmt(d.get("unary"))} | {fmt(d.get("pair"))} | {fmt(d.get("cover"))} | {fmt(d.get("triad"))} | {fmt(d.get("Dout"))} | {fmt(d.get("Din"))} | {fmt(d.get("A1"))} | {fmt(d.get("gpos_rms"))} | {fmt(d.get("gneg_rms"))} | {fmt(d.get("class_gap_corr"))} | {fmt(d.get("cancellation_mean"))} | {fmt(d.get("route"))} |')
    L.append('\n## 3. D0：去掉 query-level 残差成分\n')
    L.append('| 数据集 | R² | 原 H100 | 去残差 H100 | 去 partition H100 | 原 pAUC | 去残差 pAUC | 去 partition pAUC |')
    L.append('|---|---:|---:|---:|---:|---:|---:|---:|')
    for ds, d in d0agg.items():
        L.append(f'| {ds} | {fmt(d["r2_full"],3)} | {fmt(d["metrics_original"]["hits100"])} | {fmt(d["metrics_full"]["hits100"])} | {fmt(d["metrics_partition"]["hits100"])} | {fmt(d["metrics_original"]["pauc1"])} | {fmt(d["metrics_full"]["pauc1"])} | {fmt(d["metrics_partition"]["pauc1"])} |')
    L.append('\n## 4. D_in/A1 与同容量简单校准（cross-seed oracle 校准，上界而非可选模型）\n')
    L.append('| 数据集 | 读出 | H20 | H50 | H100 | pAUC |')
    L.append('|---|---:|---:|---:|---:|---:|')
    for ds, d in calagg.items():
        for key in ('original', 'din_affine', 'a1_affine', 'simple_channel_logistic', 'simple_cov_logistic'):
            r = d[key]
            L.append(f'| {ds} | {key} | {fmt(r["hits20"])} | {fmt(r["hits50"])} | {fmt(r["hits100"])} | {fmt(r["pauc1"])} |')
    L.append('\n## 5. Route 前后排序\n')
    L.append('| 数据集 | base H100 | final H100 | raw(w=1) H100 | ref(w=0) H100 | ref0 H100 | route mean | w<=1 fraction |')
    L.append('|---|---:|---:|---:|---:|---:|---:|---:|')
    for ds, d in routeagg.items():
        L.append(f'| {ds} | {fmt(d.get("base_hits100"))} | {fmt(d.get("final_hits100"))} | {fmt(d.get("route1_hits100"))} | {fmt(d.get("route0_hits100"))} | {fmt(d.get("ref0_hits100"))} | {fmt(d.get("route_mean"))} | {fmt(d.get("route_w_le1_fraction"))} |')
    L.append('\n## 6. D-HCP0 候选 tail\n')
    L.append('| 数据集 | tail mass mean | median | p90 | tail count | Spearman(tail,resid) | Spearman(tail,partition) |')
    L.append('|---|---:|---:|---:|---:|---:|---:|')
    for ds, d in tailagg.items():
        L.append(f'| {ds} | {fmt(d.get("tail_mass_mean"))} | {fmt(d.get("tail_mass_median"))} | {fmt(d.get("tail_mass_p90"))} | {fmt(d.get("tail_count_mean"))} | {fmt(d.get("spearman_tail_resid"))} | {fmt(d.get("spearman_tail_partition"))} |')
    L.append('\n## 7. Collab 缓存审计（只报告，不删除）\n')
    L.append(f'- partition cache: {facts["collab"]["partition_gib"]} GiB; utility cache: {facts["collab"]["utility_gib"]} GiB; identical files: {facts["collab"]["identical"]}/{facts["collab"]["common"]}; source cache: {facts["collab"]["source_gib"]} GiB.')
    L.append(f'- run refs: {facts["collab"]["run_refs"]}; dependency files: {facts["collab"]["deps"]}; network: {facts["collab"]["network"]}.')
    L.append('\n## 8. 数学检查\n')
    L.append('```json')
    L.append(json.dumps(mathc.get('report', {}), indent=2))
    L.append('```')
    (OUT / 'STAGE0_REPORT.md').write_text('\n'.join(L))
    print('WROTE', OUT / 'STAGE0_REPORT.md')


if __name__ == '__main__':
    main()
