"""Retrieve completed per-run JSONs and produce descriptive, source-linked tables."""
import csv
import hashlib
import json
from pathlib import Path
import sys
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'result/innovation3/CONTEXT_CONTRAST_20261017'
DATASETS = ('cora', 'pubmed', 'citeseer')
ARMS = ('COS', 'MEAN', 'CROSS', 'CONTRAST', 'SHUFFLE')
METRICS = ('ce', 'mrr', 'hits10', 'hits20', 'auc')


def write_json(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2), encoding='utf8')


def write_csv(name, rows):
    with (OUT / name).open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    data = json.loads((OUT / 'RESULTS.json').read_text(encoding='utf8'))
    assert data['state'] == 'COMPLETE' and len(data['records']) == 45
    sys.path.insert(0, 'E:/Z')
    from v35a_ssh import connect
    client = connect()
    sftp = client.open_sftp()
    sources, hashes = {}, {}
    try:
        for record in data['records']:
            relative = Path(record['source'])
            assert '..' not in relative.parts and relative.parts[0] == 'PAPER_CONTEXT_CONTRAST_20261017'
            local = ROOT / 'PAPER_CONTEXT_CONTRAST_20261017/downloaded_results' / record['dataset'] / str(record['seed']) / (record['arm']+'.json')
            local.parent.mkdir(parents=True, exist_ok=True)
            sftp.get('/home/ubuntu/DCDLP-main/'+relative.as_posix(), str(local))
            run = json.loads(local.read_text(encoding='utf8'))
            assert run['state'] == 'COMPLETE' and run['epochs'] == 20
            assert run['validation'] == record['metrics'] == run['curve']['20']
            assert not run['test_opened'] and not run['confirmation_opened']
            sources[(record['dataset'], record['seed'], record['arm'])] = run
            hashes[local.relative_to(ROOT).as_posix()] = hashlib.sha256(local.read_bytes()).hexdigest()
    finally:
        sftp.close()
        client.close()
    checks = []
    for ds in DATASETS:
        for seed in range(3):
            group = [sources[(ds, seed, arm)] for arm in ARMS]
            for key in ('initial_full_model_hash', 'initial_base_model_hash', 'total_parameters', 'schedule_hash'):
                assert len(set(r[key] for r in group)) == 1
            assert len(set(json.dumps(r['trace'], sort_keys=True) for r in group)) == 1
            checks.append(dict(dataset=ds, seed=seed, parameter_and_initialization_match=True,
                               sampling_permutation_and_recorded_rng_match=True,
                               added_head_parameters=group[0]['total_parameters']-group[0]['base_total_parameters']))
    all_rows = []
    for ds in DATASETS:
        for seed in range(3):
            for arm in ARMS:
                run = sources[(ds, seed, arm)]
                for ep in ('5', '20'):
                    all_rows.append(dict(dataset=ds, seed=seed, arm=arm, epoch=int(ep),
                                         **{m: run['curve'][ep][m] for m in METRICS},
                                         total_parameters=run['total_parameters'],
                                         added_head_parameters=run['total_parameters']-run['base_total_parameters'],
                                         wall_seconds=run['wall_seconds']))
    write_csv('ALL_PER_SEED_METRICS.csv', all_rows)
    paired = []
    for ds in DATASETS:
        for seed in range(3):
            for control in ('COS','MEAN','CROSS','SHUFFLE'):
                for ep in ('5','20'):
                    a, b = sources[(ds, seed, 'CONTRAST')]['curve'][ep], sources[(ds, seed, control)]['curve'][ep]
                    paired.append(dict(dataset=ds, seed=seed, epoch=int(ep), control=control,
                                       **{'delta_'+m: a[m]-b[m] for m in METRICS},
                                       mrr_win=a['mrr'] > b['mrr']))
    write_csv('ALL_PAIRED_CONTRASTS.csv', paired)
    # Recompute final contrasts independently from downloaded individual records.
    for contrast in data['paired_contrasts']:
        rows = [r for r in paired if r['dataset']==contrast['dataset'] and r['control']==contrast['control'] and r['epoch']==20]
        assert sum(r['mrr_win'] for r in rows) == contrast['mrr_wins']
        for metric in METRICS:
            assert abs(float(np.mean([r['delta_'+metric] for r in rows]))-contrast['mean'][metric]) < 1e-14
    write_json('CLOSEOUT_INTEGRITY.json', dict(state='PASS', completed_source_results=45,
                paired_initialization_audits=checks, source_hashes=hashes,
                final_contrasts_recomputed=True, raw_score_metrics_recomputed=False,
                old_test_opened=False, sealed_confirmation_opened=False,
                new_training=False, historical_metrics_modified=False))
    lines = ['# 邻域语义对比校正：完整实验结论', '',
             '45/45 次训练完成。3数据集、种子0/1/2、固定20epoch；第5epoch作为预先约定的辅助观察。所有方法均为冻结定义的NCNC+R-HSPE，并增加相同33参数的2→8→1残差头。', '',
             '**保留结论：EXPLORATORY_POSITIVE。按用户放宽后的标准，可保留为第三创新点的探索性候选模块。尚无独立新划分/新种子确认，不计为已完成的第三项算法创新。**', '',
             '## 最终20epoch：MRR均值±种子间样本标准差', '',
             '| 数据集 | COS | MEAN | CROSS | CONTRAST | SHUFFLE |', '|---|---:|---:|---:|---:|---:|']
    for ds in DATASETS:
        cells=[]
        for arm in ARMS:
            values=[sources[(ds,s,arm)]['curve']['20']['mrr'] for s in range(3)]
            cells.append('{:.6f} ± {:.6f}'.format(np.mean(values),np.std(values,ddof=1)))
        lines.append('| '+ds+' | '+' | '.join(cells)+' |')
    lines += ['', 'COS为端点余弦；MEAN为邻域均值相似度；CROSS为未校正的交叉邻域匹配；CONTRAST为交叉匹配减自身邻域匹配；SHUFFLE为条件桶内打乱对比特征。标准差描述同一图上的优化种子波动，不是跨独立数据集置信区间。', '',
              '## 主候选相对各对照：最终MRR差值及胜出种子数', '',
              '| 数据集 | 相对COS | 相对MEAN | 相对CROSS | 相对SHUFFLE |', '|---|---:|---:|---:|---:|']
    for ds in DATASETS:
        cells=[]
        for control in ('COS','MEAN','CROSS','SHUFFLE'):
            c=next(c for c in data['paired_contrasts'] if c['dataset']==ds and c['control']==control)
            cells.append('{:+.6f}（{}/3）'.format(c['mean']['mrr'],c['mrr_wins']))
        lines.append('| '+ds+' | '+' | '.join(cells)+' |')
    lines += ['', '## 主候选与COS的每种子MRR', '',
              '| 数据集 | 种子 | COS | CONTRAST | 差值 |','|---|---:|---:|---:|---:|']
    for ds in DATASETS:
        for s in range(3):
            a=sources[(ds,s,'COS')]['curve']['20']['mrr'];b=sources[(ds,s,'CONTRAST')]['curve']['20']['mrr']
            lines.append('| {} | {} | {:.8f} | {:.8f} | {:+.8f} |'.format(ds,s,a,b,b-a))
    lines += ['', '## 第5epoch的辅助稳定性观察（不据此选择checkpoint）', '',
              '| 数据集 | CONTRAST−COS | 胜数 | CONTRAST−MEAN | CONTRAST−CROSS | CONTRAST−SHUFFLE |','|---|---:|---:|---:|---:|---:|']
    for ds in DATASETS:
        values=[]
        for control in ('COS','MEAN','CROSS','SHUFFLE'):
            rows=[r for r in paired if r['dataset']==ds and r['control']==control and r['epoch']==5]
            values.append((np.mean([r['delta_mrr'] for r in rows]),sum(r['mrr_win'] for r in rows)))
        lines.append('| {} | {:+.6f} | {}/3 | {:+.6f} | {:+.6f} | {:+.6f} |'.format(ds,values[0][0],values[0][1],values[1][0],values[2][0],values[3][0]))
    lines += ['', '## 如何保留和解释', '',
              '- Cora和PubMed：最终MRR对所有4项对照均为3/3配对胜出，适合保留为需要独立确认的模块级正向结果。',
              '- CiteSeer：对COS与SHUFFLE是3/3胜出，但对MEAN和CROSS仅1/3，均值略低；该数据集不能支持“局部自身匹配扣除始终优于简单邻域语义”的主张。',
              '- CE越低越好。相对COS，Cora的CE增加0.018552，CiteSeer增加0.085587，PubMed降低0.004926。排序与概率校准的结论应分别报告；不能称全部指标同时改善。',
              '- 实际验证特征改变率：Cora98.84%、PubMed97.28%、CiteSeer96.21%。打乱有明显干预力度，但没有保持训练发生频次加权边际；其结果并非单独、无混杂的机制证明。',
              '- 既有发现划分已被多轮使用；3个优化种子不等于独立图复验。保留完整不利结果，当前不宣称统计显著、首创或零撞车风险。',
              '- 文献邻域聚合、同质性和双线性特征已有先例；具体实施差异见NOVELTY_REVIEW.md。按新标准保留实用候选，与“方法首创已证实”分开。', '',
              '## 完整性与后续', '',
              '已取回45份逐次运行JSON，核对各方法参数量、初始化、采样/排列/记录的RNG轨迹，并独立重算所有最终配对差值；本轮没有从原始分数重新计算指标。未训练新模型、未访问历史test或封存confirmation、未修改创新1/2和旧指标。', '',
              '建议冻结当前公式和33参数实现，下一步优先做Cora/PubMed的新训练派生划分复验，同时保留CiteSeer迁移与全部简单对照。目的为检查是否可稳定保留，不做公式或参数搜索。本次仅取回并报告结果，没有自动启动复验。', '',
              '完整CE/MRR/Hits10/Hits20/AUC均值表：FINAL_REPORT.md；90条种子×epoch指标：ALL_PER_SEED_METRICS.csv；72条配对×epoch差值：ALL_PAIRED_CONTRASTS.csv；来源与校验：CLOSEOUT_INTEGRITY.json。']
    (OUT / 'RESEARCH_CLOSEOUT.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
    print(json.dumps(dict(complete_runs=45, integrity='PASS', retained='EXPLORATORY_POSITIVE',
                         closeout=str(OUT/'RESEARCH_CLOSEOUT.md'))))


if __name__ == '__main__':
    main()
