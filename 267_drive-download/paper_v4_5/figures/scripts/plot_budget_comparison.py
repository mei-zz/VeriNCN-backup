"""Figure 3: all ten saved seed MRRs, separated by host training budget."""
from pathlib import Path
import csv,statistics,json,hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image,ImageOps

FIG=Path(__file__).resolve().parent.parent
SRC=FIG.parents[2]
with (SRC/'06_V4_2_manuscript/tables/source_ALL_PER_SEED_METRICS.csv').open(encoding='utf-8-sig') as f:old=list(csv.DictReader(f))
with (SRC/'03_TEST20_20epoch_test/reports/ALL_PER_SEED_TEST_METRICS.csv').open(encoding='utf-8-sig') as f:new=list(csv.DictReader(f))
methods=['B0','B3','D_COS','N_CONTEXT','D_CONTEXT','LPFORMER']
labels=['NCNC','DSR','DSR + cosine','NCNC + context','Complete','LPFormer (100 ep)']
dslist=['cora','pubmed','citeseer'];titles=['Cora','PubMed','CiteSeer']
rows=[]
for ep in (5,20):
    for ds in dslist:
        for arm in methods:
            rr=[r for r in old if r['dataset']==ds and r['arm']==arm and r['split']=='test'] if ep==5 or arm=='LPFORMER' else [r for r in new if r['dataset']==ds and r['arm']==arm]
            assert len(rr)==10,(ds,arm,ep,len(rr))
            for r in rr:rows.append(dict(dataset=ds,panel_host_epochs=ep,method=arm,method_epochs=100 if arm=='LPFORMER' else ep,seed=int(r['seed']),mrr=float(r['mrr'])))
with (FIG/'source_data/Figure3.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.titlesize':10,'axes.labelsize':8,'xtick.labelsize':7,'ytick.labelsize':7,'svg.fonttype':'none','pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
fig,axes=plt.subplots(2,3,figsize=(7.2,4.6),sharey=True)
colors=['#0072B2','#CC79A7','#E69F00','#009E73','#D55E00','#666666']
markers=['o','s','^','D','*','v']
summary=[]
for ri,ep in enumerate((5,20)):
    for ci,ds in enumerate(dslist):
        ax=axes[ri,ci]
        for j,arm in enumerate(methods):
            vals=[r['mrr'] for r in rows if r['dataset']==ds and r['panel_host_epochs']==ep and r['method']==arm]
            avg,sd=statistics.mean(vals),statistics.stdev(vals)
            ax.errorbar(avg,j,xerr=sd,fmt=markers[j],color=colors[j],ms=6 if arm=='D_CONTEXT' else 4,capsize=2,elinewidth=.9)
            summary.append(dict(dataset=ds,host_epochs=ep,method=arm,mean=avg,sd=sd,n=10))
        ax.set_yticks(range(6));ax.set_yticklabels(labels)
        if ci==0:ax.set_ylabel(str(ep)+' host epochs',labelpad=6)
        ax.set_ylim(5.65,-.65)
        ax.set_title('('+chr(97+ri*3+ci)+') '+titles[ci])
        ax.set_xlabel('Test MRR')
        ax.grid(axis='x',alpha=.2,linewidth=.5)
        bounds={(0,0):(.64,.84),(0,1):(.77,.97),(0,2):(.81,.93),(1,0):(.67,.86),(1,1):(.89,.95),(1,2):(.84,.93)}
        ax.set_xlim(*bounds[ri,ci]);ax.tick_params(direction='out',length=3)
fig.subplots_adjust(left=.19,right=.985,bottom=.11,top=.94,hspace=.56,wspace=.28)
for ext in ('pdf','svg','png'):
    fig.savefig(str(FIG/ext/('Figure3.'+ext)),dpi=600)
plt.close(fig)
with (FIG/'source_data/Figure3_summary.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(summary[0]));w.writeheader();w.writerows(summary)
caption='Figure 3. Test MRR at five (a–c) and 20 (d–f) host-training epochs on Cora, PubMed, and CiteSeer. Points show means and horizontal bars sample SD across all ten optimizer seeds. The same 100-epoch LPFormer reference appears in both rows; its budget and PPR/masking conventions differ. Axis ranges are explicitly dataset- and panel-specific. The 20-epoch study extends the fixed training-negative pool and reuses the canonical test candidates. No significance symbols are used; paired tests are reported separately.'
(FIG/'captions/Figure3.md').write_text(caption+'\n',encoding='utf8')
im=Image.open(FIG/'png/Figure3.png');im.thumbnail((1440,920));im.save(FIG/'Figure3_review.png')
ImageOps.grayscale(im).save(FIG/'Figure3_grayscale_review.png')
meta=dict(raw_rows=len(rows),unique_source_seed_records=240,repeated_reference_rows=60,
          n_per_point=10,error_bars='sample SD',figure_inches=[7.2,4.6],png_dpi=600,
          excluded_runs=0,model_evaluation=False,caption=caption,
          inputs={str(p.relative_to(SRC)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (SRC/'06_V4_2_manuscript/tables/source_ALL_PER_SEED_METRICS.csv',SRC/'03_TEST20_20epoch_test/reports/ALL_PER_SEED_TEST_METRICS.csv')})
# 30 old host cells + 30 new host cells + 30 LPFormer cells are the 330 unique points;
# the 30 external seed records are shown once in each budget row.
meta['unique_source_seed_records']=330;meta['repeated_reference_rows']=30
(FIG/'Figure3_PROVENANCE.json').write_text(json.dumps(meta,indent=2),encoding='utf8')
print(json.dumps(dict(rows=len(rows),figure=str(FIG/'png/Figure3.png'))))
