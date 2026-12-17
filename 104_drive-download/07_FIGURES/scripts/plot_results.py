#!/usr/bin/env python3
"""Create editable-vector, reproducible figures from frozen analysis tables."""
import csv, json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[2]
FIG=ROOT/'07_FIGURES'
STAT=ROOT/'06_STATISTICS'
ROUTE=ROOT/'05_ROUTER_DIAGNOSTICS'
COLORS={'F0':'#0072B2','F1':'#D55E00','F3':'#009E73','F4':'#CC79A7'}
SLOTS=['#0072B2','#E69F00','#009E73']
CONTROLS=('F0','F1','F3','F4')
DATASETS=('cora','pubmed','citeseer')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.labelsize':8,'axes.titlesize':9,
                     'xtick.labelsize':7,'ytick.labelsize':7,'legend.fontsize':7,
                     'axes.linewidth':.8,'lines.linewidth':1.0,'pdf.fonttype':42,'ps.fonttype':42,
                     'svg.fonttype':'none'})

def read_csv(path):
    with open(path,newline='',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def write_csv(path,rows,fields):
    path.parent.mkdir(parents=True,exist_ok=True)
    with open(path,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def save(fig,fid):
    fig.tight_layout()
    for ext,folder in [('pdf','pdf'),('svg','svg'),('png','png')]:
        fig.savefig(FIG/folder/f'{fid}.{ext}',bbox_inches='tight',dpi=600 if ext=='png' else None)
    plt.close(fig)

def fig_primary():
    obj=json.loads((STAT/'PRIMARY_CONFIRMATION_TESTS.json').read_text(encoding='utf-8'))
    rows=obj['tests'];source=[]
    for r in rows:
        source.append({'dataset':r['dataset'],'control':r['control'],'mean_delta_mrr':r['mean_equal_split_weighted_delta'],
          'ci95_low':r['ci95_hierarchical_split_seed_bootstrap'][0],
          'ci95_high':r['ci95_hierarchical_split_seed_bootstrap'][1],
          'split_wins':r['split_wins'],'exact_p':r['exact_two_sided_signflip_p'],
          'holm_adjusted_p':r['holm_adjusted_p'],'strict_gate':r['strict_contrast_pass']})
    write_csv(FIG/'source_data'/'FIG1_PRIMARY_MRR.csv',source,list(source[0]))
    fig,axs=plt.subplots(1,3,figsize=(7.2,2.65),sharey=True)
    x=np.arange(4)
    for ix,(ax,ds) in enumerate(zip(axs,DATASETS)):
        sub={r['control']:r for r in rows if r['dataset']==ds}
        for j,c in enumerate(CONTROLS):
            r=sub[c];mean=r['mean_equal_split_weighted_delta'];lo,hi=r['ci95_hierarchical_split_seed_bootstrap']
            ax.vlines(j,lo,hi,color=COLORS[c],lw=1.1)
            ax.hlines([lo,hi],j-.045,j+.045,color=COLORS[c],lw=.8)
            ax.scatter([j],[mean],s=22,marker='o',color=COLORS[c],edgecolor='black',linewidth=.35,zorder=3)
        ax.axhline(0,color='#555555',lw=.8)
        ax.axhline(.002,color='#777777',lw=.8,ls='--')
        ax.set_xticks(x,[f'F2−{c}' for c in CONTROLS],rotation=0)
        ax.set_title(f"({chr(97+ix)}) {ds.title()}")
        ax.grid(axis='y',color='#dddddd',lw=.5)
        ax.spines[['top','right']].set_visible(False)
    axs[0].set_ylabel('Confirmation ΔMRR (F2 minus control)')
    fig.suptitle('Candidate-conditioned DSR routing: paired confirmation effects',y=1.03,fontsize=9)
    save(fig,'FIG1_PRIMARY_MRR')
    caption=('Figure 1. Paired confirmation-set MRR differences for frozen candidate-conditioned DSR (F2) versus each control. '
      'Points are the equally weighted mean of 12 split-level means; 95% intervals use 10,000 hierarchical bootstrap draws, '
      'resampling split IDs outside and paired optimizer seeds inside. The solid line marks zero; dashed line marks the preregistered '
      '+0.002 MRR effect threshold. Exact two-sided sign-flip tests use the 12 split means and Holm correction covers the 12 dataset-by-control tests. '
      'Twelve partitions per dataset share one source graph; they are not independent graphs.')
    (FIG/'captions'/'FIG1_PRIMARY_MRR.md').write_text(caption+'\n',encoding='utf-8')

def fig_router():
    rows=read_csv(ROUTE/'router_candidate_control_summary.csv')
    source=[]
    for r in rows:
        q={'dataset':r['dataset'],'split_seed':int(r['split_seed']),'optimizer_seed':int(r['optimizer_seed']),'arm':r['arm'],
           'mean_entropy':float(r['mean_entropy']),'context_changed_unique_fraction':float(r['context_changed_unique_fraction']) if r['context_changed_unique_fraction'] else ''}
        for j in range(3):
            q[f'candidate_alpha_sd_slot{j}']=float(r[f'candidate_alpha_sd_slot{j}'])
            q[f'mean_alpha_slot{j}']=float(r[f'mean_alpha_slot{j}'])
        source.append(q)
    write_csv(FIG/'source_data'/'FIG2_ROUTER_VARIATION.csv',source,list(source[0]))
    fig,axs=plt.subplots(1,3,figsize=(7.2,2.75),sharey=True)
    arms=('F2','F3','F4');offsets=(-.18,0,.18)
    rng=np.random.default_rng(20261012)
    for pi,(ax,ds) in enumerate(zip(axs,DATASETS)):
        sub=[r for r in rows if r['dataset']==ds]
        for ai,arm in enumerate(arms):
            rr=[r for r in sub if r['arm']==arm]
            for slot in range(3):
                vals=np.asarray([float(r[f'candidate_alpha_sd_slot{slot}']) for r in rr])
                xs=ai+offsets[slot]+rng.uniform(-.035,.035,len(vals))
                ax.scatter(xs,vals,s=6,alpha=.20,color=SLOTS[slot],linewidths=0,rasterized=True)
                ax.plot(ai+offsets[slot],vals.mean(),marker='D',ms=4,color=SLOTS[slot],markeredgecolor='black',markeredgewidth=.35)
        ax.set_xticks(range(3),arms)
        ax.set_title(f"({chr(97+pi)}) {ds.title()}")
        ax.grid(axis='y',color='#dddddd',lw=.5)
        ax.spines[['top','right']].set_visible(False)
    axs[0].set_ylabel('Within-model SD of candidate router α')
    handles=[plt.Line2D([0],[0],marker='o',color='w',markerfacecolor=SLOTS[j],markersize=5,label=f'Slot {j+1}') for j in range(3)]
    fig.legend(handles=handles,loc='upper center',ncol=3,frameon=False,bbox_to_anchor=(.5,1.08))
    fig.suptitle('Candidate-wise router-weight variability across fitted models',y=1.15,fontsize=9)
    save(fig,'FIG2_ROUTER_VARIATION')
    caption=('Figure 2. Candidate-level routing-weight variability for F2 (R/G/P), F3 (shuffled context) and F4 (three GRAPH experts). '
      'Each small point is one trained model: 12 split seeds × 10 paired optimizer seeds per dataset and arm (120 models). '
      'The y value is the standard deviation across that model’s confirmation candidates for one router slot; diamonds show the mean across models. '
      'Slots are labeled generically because F4 contains GRAPH in all three slots. This descriptive plot is not an uncertainty interval or causal test.')
    (FIG/'captions'/'FIG2_ROUTER_VARIATION.md').write_text(caption+'\n',encoding='utf-8')

def main():
    (FIG/'source_data').mkdir(parents=True,exist_ok=True)
    (FIG/'pdf').mkdir(parents=True,exist_ok=True);(FIG/'svg').mkdir(parents=True,exist_ok=True);(FIG/'png').mkdir(parents=True,exist_ok=True);(FIG/'captions').mkdir(parents=True,exist_ok=True)
    fig_primary();fig_router()
    print('FIGURES_WRITTEN',FIG)
if __name__=='__main__':main()
