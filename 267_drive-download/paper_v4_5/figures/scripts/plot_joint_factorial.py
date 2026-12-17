"""Reviewer-driven 2x2 validation factorial and isolated cached-latency tradeoff."""
from pathlib import Path
import json,csv,statistics,hashlib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image,ImageOps
FIG=Path(__file__).resolve().parent.parent;HERE=FIG.parents[1];R=HERE/'experiment/reports'
d=json.loads((R/'RESULTS.json').read_text(encoding='utf8'));timing=json.loads((R/'ISOLATED_VALIDATION_TIMING.json').read_text(encoding='utf8'))['records']
data=d['records'];summary=[]
for ds in ('cora','pubmed','citeseer'):
    for cell in 'ABCD':
        v=[r['mrr'] for r in data if r['dataset']==ds and r['cell']==cell];assert len(v)==10
        t=next(r for r in timing if r['dataset']==ds and r['cell']==cell)
        summary.append(dict(dataset=ds,cell=cell,n=10,mrr_mean=statistics.mean(v),mrr_sd=statistics.stdev(v),isolated_seconds=t['median_seconds'],latency_seed=0,latency_trials=5))
for name,rows in (('Figure8_per_seed.csv',data),('Figure8.csv',summary)):
    with (FIG/'source_data'/name).open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.titlesize':10,'axes.labelsize':8,'xtick.labelsize':7,'ytick.labelsize':7,'svg.fonttype':'none','pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
fig,axs=plt.subplots(2,3,figsize=(7.2,4.8))
for col,ds in enumerate(('cora','pubmed','citeseer')):
    get=lambda c:next(r for r in summary if r['dataset']==ds and r['cell']==c)
    ax=axs[0,col]
    for cells,color,marker,label in [('AB','#0072B2','o','Candidate router'),('CD','#E69F00','s','Fixed 1/3')]:
        ax.errorbar([0,1],[get(c)['mrr_mean'] for c in cells],yerr=[get(c)['mrr_sd'] for c in cells],color=color,marker=marker,label=label,capsize=2,linewidth=1)
    ax.set_xticks([0,1]);ax.set_xticklabels(['R-HSPE','Counts']);ax.set_xlabel('Encoding');ax.set_xlim(-.22,1.22)
    ax.set_title('('+chr(97+col)+') '+['Cora','PubMed','CiteSeer'][col]);ax.grid(axis='y',alpha=.2)
    if col==0:ax.set_ylabel('Validation MRR')
    ax=axs[1,col]
    for cell,color,marker in zip('ABCD',['#0072B2','#CC79A7','#E69F00','#009E73'],['o','D','s','^']):
        r=get(cell);ax.plot(r['isolated_seconds'],r['mrr_mean'],marker=marker,color=color,ms=5)
        ax.annotate(cell,(r['isolated_seconds'],r['mrr_mean']),xytext=(5,5 if cell!='C' else -10),textcoords='offset points',fontsize=8,color=color)
    ax.margins(x=.25,y=.28);ax.set_xlabel('Cached validation time (s)');ax.ticklabel_format(style='plain',axis='x',useOffset=False);ax.grid(alpha=.2)
    ax.set_title('('+chr(100+col)+') '+['Cora','PubMed','CiteSeer'][col])
    if col==0:ax.set_ylabel('Mean validation MRR')
handles,labels=axs[0,0].get_legend_handles_labels();fig.legend(handles,labels,loc='upper center',bbox_to_anchor=(.54,1),ncol=2,frameon=False,fontsize=8)
fig.subplots_adjust(left=.1,right=.985,bottom=.12,top=.88,wspace=.4,hspace=.7)
for ext in ('pdf','svg','png'):fig.savefig(str(FIG/ext/('Figure8.'+ext)),dpi=600)
plt.close(fig)
caption='Figure8. Encoding-by-fusion validation factorial and cached inference cost at fixed20epochs. A=R/routed, B=count/routed, C=R/fixed, D=count/fixed. Top panels show means and sample SD across all ten optimizer seeds; onlyD was newly trained. Lower panels use the same mean MRR with isolated seed0 median latency from five trials after one warmup; latency uncertainty across seeds is not measured. All candidate groups and seeds are retained. Labels do not indicate significance; the primary A−D Holm3 tests appear in the table. Preprocessing is excluded, and dormant legacy caches remain loaded.'
(FIG/'captions/Figure8.md').write_text(caption+'\n',encoding='utf8')
im=Image.open(FIG/'png/Figure8.png');im.thumbnail((1440,960));im.save(FIG/'Figure8_review.png');ImageOps.grayscale(im).save(FIG/'Figure8_grayscale.png')
(FIG/'Figure8_PROVENANCE.json').write_text(json.dumps(dict(seed_rows=120,exclusions=0,error_bars='sample SD',latency='one seed,5 trials,one warmup',inputs={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (R/'RESULTS.json',R/'ISOLATED_VALIDATION_TIMING.json')}),indent=2),encoding='utf8')
print('Figure8 generated from120 source seed records and12 measured latency records.')
