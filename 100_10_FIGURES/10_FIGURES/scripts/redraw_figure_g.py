from __future__ import print_function
import csv
import re
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

TASK = Path(__file__).resolve().parent.parent.parent
FIG = TASK / '10_FIGURES'
rows = list(csv.DictReader((FIG / 'source_data' / 'FIGURE_G_PERFORMANCE_EFFICIENCY.csv').open('r', newline='', encoding='utf-8-sig')))
datasets = ['cora', 'pubmed', 'citeseer']
methods = ['M0', 'M1', 'M2', 'M3']
colors = ['#555555', '#2878B5', '#59A14F', '#E15759']
offsets = {
    'cora': {'M0': (-18, -12), 'M1': (9, 10), 'M2': (-18, 10), 'M3': (9, -13)},
    'pubmed': {'M0': (-18, -14), 'M1': (-20, 10), 'M2': (9, 10), 'M3': (-18, -14)},
    'citeseer': {'M0': (8, 10), 'M1': (8, -13), 'M2': (-18, 10), 'M3': (-20, -13)},
}
fig, axes = plt.subplots(1, 3, figsize=(12, 4.5), sharey=True)
for ax, ds in zip(axes, datasets):
    ds_rows = {r['method']: r for r in rows if r['dataset'] == ds}
    for i, method in enumerate(methods):
        r = ds_rows[method]
        runtime = float(r['mean_train_wall_seconds'])
        perf = float(r['mean_test_MRR'])
        ax.scatter(runtime, perf, s=45, color=colors[i], zorder=3)
        ax.annotate(method, (runtime, perf), xytext=offsets[ds][method], textcoords='offset points', fontsize=7)
    ax.set_title(ds.title())
    ax.set_xlabel('Mean train wall seconds')
    ax.grid(alpha=.25)
    param_text = '  |  '.join('{} {:,}'.format(m, int(ds_rows[m]['parameters'])) for m in methods)
    param_values = ['{} {:,}'.format(m, int(ds_rows[m]['parameters'])) for m in methods]
    ax.text(.5, -.30, 'Parameters:\n' + '  |  '.join(param_values[:2]) + '\n' + '  |  '.join(param_values[2:]),
            transform=ax.transAxes, ha='center', va='top', fontsize=7)
axes[0].set_ylabel('Test MRR')
fig.subplots_adjust(bottom=.35, top=.88, wspace=.30)
for ext in ('pdf', 'svg', 'png'):
    fig.savefig(FIG / ('FIGURE_G_PERFORMANCE_EFFICIENCY.' + ext), dpi=600, bbox_inches='tight')
plt.close(fig)

cap = FIG / 'FIGURE_CAPTIONS.md'
text = cap.read_text(encoding='utf-8')
new = ('## FIGURE_G_PERFORMANCE_EFFICIENCY\n\n'
       'Test MRR versus mean logged training wall time over 10 seeds. Points are labeled by method; exact parameter counts are listed under each dataset panel and in the source CSV. Per-model test inference time was not persisted by the frozen runner and is marked NR in the source data.\n')
pattern = r'(?ms)^## FIGURE_G_PERFORMANCE_EFFICIENCY\n.*?(?=^## |\Z)'
if not re.search(pattern, text):
    raise RuntimeError('Figure G caption heading not found')
cap.write_text(re.sub(pattern, new, text), encoding='utf-8')
print('regenerated Figure G PDF/SVG/PNG and updated its caption')
