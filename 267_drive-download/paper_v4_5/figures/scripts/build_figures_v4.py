"""Publication figures derived only from archived experiment outputs."""
import csv
import hashlib
import json
from pathlib import Path
import shutil
import xml.etree.ElementTree as ET
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,FancyArrowPatch
from PIL import Image,PngImagePlugin

ROOT=Path(__file__).resolve().parent.parent
SOURCE=ROOT/'result/PAPER_THREE_INNOVATIONS_FINAL_20261017'
PAPER=ROOT/'PAPER_PREP/SUBMISSION_DRAFT_V4'
FIG=PAPER/'figures'
for sub in ('source_data','scripts','pdf','svg','png','captions'):(FIG/sub).mkdir(parents=True,exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.labelsize':8,'axes.titlesize':9,
 'xtick.labelsize':7,'ytick.labelsize':7,'legend.fontsize':7,'axes.spines.top':False,
 'axes.spines.right':False,'axes.linewidth':.7,'lines.linewidth':1.2,'svg.fonttype':'none',
 'pdf.fonttype':42,'savefig.dpi':600})
DATASETS=('cora','pubmed','citeseer');TITLES={'cora':'Cora','pubmed':'PubMed','citeseer':'CiteSeer'}
COLORS=['#0072B2','#E69F00','#009E73','#D55E00','#CC79A7','#56B4E9','#777777','#111111','#B79F00','#3B4CC0']
METHOD_COLOR={'B0':'#0072B2','B1':'#E69F00','B2':'#009E73','B3':'#CC79A7','D_CONTEXT':'#D55E00',
 'P_COS':'#56B4E9','P_COUNT_COS':'#777777','N_CONTEXT':'#111111','LPFORMER':'#B79F00',
 'D_COS':'#E69F00','D_MEAN':'#009E73','D_CROSS':'#0072B2','D_SELF':'#CC79A7','D_SHUFFLE':'#56B4E9','D_NO_COS':'#777777'}
LABEL={'B0':'NCNC','B1':'+ R-HSPE','B2':'Fixed R/G/P','B3':'DSR','D_CONTEXT':'Full model',
 'P_COS':'NCNC + cosine','P_COUNT_COS':'COUNT + cosine','N_CONTEXT':'NCNC + context',
 'R_CONTEXT':'R-HSPE + context','LPFORMER':'LPFormer (100 ep)',
 'D_COS':'Cosine only','D_MEAN':'Neighbor mean','D_CROSS':'Cross matching','D_SELF':'Self affinity',
 'D_SHUFFLE':'Shuffled contrast','D_NO_COS':'No endpoint cosine'}
with (SOURCE/'11_TABLES/ALL_METRIC_SUMMARIES.csv').open(encoding='utf-8-sig') as f:SUMMARY=list(csv.DictReader(f))
with (SOURCE/'11_TABLES/ALL_PER_SEED_METRICS.csv').open(encoding='utf-8-sig') as f:SEEDS=list(csv.DictReader(f))
CONTRASTS=json.loads((SOURCE/'PAIRED_CONTRASTS.json').read_text())


def export_csv(name,rows):
    with (FIG/'source_data'/(name+'.csv')).open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def save(fig,name,caption,rows=None):
    if rows is not None:export_csv(name,rows)
    fig.savefig(str(FIG/'pdf'/(name+'.pdf')),bbox_inches='tight',pad_inches=.05)
    fig.savefig(str(FIG/'svg'/(name+'.svg')),bbox_inches='tight',pad_inches=.05)
    fig.savefig(str(FIG/'png'/(name+'.png')),dpi=600,bbox_inches='tight',pad_inches=.05)
    (FIG/'captions'/(name+'.md')).write_text(caption+'\n',encoding='utf8');plt.close(fig)


def select(ds,arm,split='test',host=None):
    return next(r for r in SUMMARY if r['dataset']==ds and r['arm']==arm and r['split']==split and (host is None or r['host']==host))


def dot_panels(name,arms,caption):
    fig,axs=plt.subplots(1,3,figsize=(7.2,3.45),sharey=True)
    rows=[]
    for j,(ax,ds) in enumerate(zip(axs,DATASETS)):
        for i,arm in enumerate(arms):
            r=select(ds,arm);mean=float(r['mrr_mean']);sd=float(r['mrr_sd'])
            color=METHOD_COLOR[arm]
            ax.errorbar(mean,i,xerr=sd,fmt='D' if arm=='D_CONTEXT' else 'o',color=color,ms=4,capsize=2,lw=.8)
            rows.append(dict(dataset=ds,arm=arm,metric='test_mrr',mean=mean,sample_sd=sd,n=10))
        ax.set_title('('+chr(97+j)+') '+TITLES[ds]);ax.set_xlabel('Test MRR');ax.grid(axis='x',alpha=.18)
        ax.set_yticks(range(len(arms)));ax.set_yticklabels([LABEL.get(a,a) for a in arms]);ax.set_ylim(len(arms)-.5,-.5)
        means=[float(select(ds,a)['mrr_mean']) for a in arms]
        sds=[float(select(ds,a)['mrr_sd']) for a in arms]
        lo=min(m-s for m,s in zip(means,sds))-.012;hi=max(m+s for m,s in zip(means,sds))+.012
        ax.set_xlim(lo,hi);ax.tick_params(axis='y',length=0)
    fig.tight_layout(w_pad=.9)
    save(fig,name,caption,rows)


def architecture():
    # Native XML is the semantic source; rendering below reads the same cells.
    mx=ET.Element('mxfile',host='app.diagrams.net');page=ET.SubElement(mx,'diagram',name='Three-module architecture')
    graph=ET.SubElement(page,'mxGraphModel',page='1',pageWidth='1200',pageHeight='590');root=ET.SubElement(graph,'root')
    ET.SubElement(root,'mxCell',id='0');ET.SubElement(root,'mxCell',id='1',parent='0')
    def box(i,label,x,y,w,h,color):
        cell=ET.SubElement(root,'mxCell',id=i,value=label,style='rounded=1;whiteSpace=wrap;html=0;fillColor='+color+';strokeColor=#354052;fontSize=20;',vertex='1',parent='1')
        ET.SubElement(cell,'mxGeometry',x=str(x),y=str(y),width=str(w),height=str(h),attrib={'as':'geometry'})
    def edge(i,s,t):
        cell=ET.SubElement(root,'mxCell',id=i,source=s,target=t,edge='1',parent='1',style='endArrow=block;strokeColor=#566273;strokeWidth=2;')
        ET.SubElement(cell,'mxGeometry',relative='1',attrib={'as':'geometry'})
    box('input','Training graph\n+ node attributes\nCandidate (u, v)',15,225,200,95,'#F1F4F8')
    box('host','NCNC host\nBase logit',270,25,230,75,'#EDF0F5')
    box('mask','Delete candidate edge\nAuxiliary context',270,160,230,75,'#F1F4F8')
    box('R','I1: R-HSPE\nRank-pair encoder',555,130,240,68,'#E5F0F9')
    box('GP','GRAPH and PBD\nStructural experts',555,230,240,68,'#E4F4ED')
    box('route','I2: DSR\n6 → 8 → 3, softmax',835,170,235,78,'#FFF0DA')
    box('context','I3: context contrast\nCross minus self',270,380,280,90,'#FBECE4')
    box('head','[cosine, contrast]\n33-parameter head',625,385,245,80,'#FBECE4')
    box('sum','Sum\nlogits',1100,245,82,105,'#F0EEF8')
    box('train','Joint BCE training; zero-initialized residual heads\nTraining-visible auxiliary inputs',555,505,570,60,'#F5F6F8')
    for i,s,t in [('e1','input','host'),('e2','input','mask'),('e3','mask','R'),('e4','mask','GP'),
                    ('e5','R','route'),('e6','GP','route'),('e7','mask','context'),('e8','context','head'),
                    ('e9','host','sum'),('e10','route','sum'),('e11','head','sum')]:edge(i,s,t)
    native=FIG/'scripts/Figure2.drawio';ET.ElementTree(mx).write(str(native),encoding='utf-8',xml_declaration=True)
    parsed=ET.parse(str(native));cells={cell.attrib['id']:cell for cell in parsed.iter('mxCell')}
    fig,ax=plt.subplots(figsize=(7.2,3.58));ax.set_xlim(0,1200);ax.set_ylim(590,0);ax.axis('off')
    geometry={}
    for ident,cell in cells.items():
        if cell.get('vertex')!='1':continue
        g=cell.find('mxGeometry');x,y,w,h=[float(g.get(k)) for k in ('x','y','width','height')];geometry[ident]=(x,y,w,h)
    for cell in cells.values():
        if cell.get('edge')!='1':continue
        s=geometry[cell.get('source')];t=geometry[cell.get('target')]
        begin=(s[0]+s[2],s[1]+s[3]/2);end=(t[0],t[1]+t[3]/2)
        if cell.get('source')=='host':begin=(s[0]+s[2],s[1]+s[3]/2);end=(t[0]+t[2]/2,t[1])
        if cell.get('source')=='head':end=(t[0]+t[2]/2,t[1]+t[3])
        ax.add_patch(FancyArrowPatch(begin,end,arrowstyle='-|>',mutation_scale=8,lw=.75,color='#566273',connectionstyle='arc3,rad=0',zorder=1))
    rows=[]
    for ident,(x,y,w,h) in geometry.items():
        cell=cells[ident];color=cell.get('style').split('fillColor=')[1].split(';')[0]
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0,rounding_size=8',facecolor=color,edgecolor='#354052',lw=.7,zorder=2))
        ax.text(x+w/2,y+h/2,cell.get('value'),ha='center',va='center',fontsize=7.7 if ident!='train' else 7,zorder=3)
        rows.append(dict(node=ident,label=cell.get('value'),x=x,y=y,width=w,height=h))
    save(fig,'Figure2','Overall architecture. The original NCNC logit is added to the DSR-weighted R/GRAPH/PBD residual and the context-contrast residual. The host is jointly trained; frozen refers to module definitions, not weights. Auxiliary features individually delete the target; the host retains batch masking. Diagram dimensions are source coordinates, not tensor shapes. Native editable source: scripts/Figure2.drawio.',rows)
    # Keep diagram XML embedded in the SVG metadata as well as the native file.
    svg=FIG/'svg/Figure2.svg';content=svg.read_text(encoding='utf8');xml=native.read_text(encoding='utf8')
    content=content.replace('</svg>','<metadata id="drawio-source"><![CDATA['+xml+']]></metadata></svg>');svg.write_text(content,encoding='utf8')
    png=FIG/'png/Figure2.png';im=Image.open(str(png));meta=PngImagePlugin.PngInfo();meta.add_text('mxfile',xml);im.save(str(png),pnginfo=meta,dpi=(600,600))


def paired_figure():
    fig,axs=plt.subplots(1,3,figsize=(7.2,2.7),sharey=True);rows=[]
    for j,(ax,ds) in enumerate(zip(axs,DATASETS)):
        for i,control in enumerate(('B3','D_COS')):
            r=next(r for r in CONTRASTS if r['dataset']==ds and r['candidate']=='D_CONTEXT' and r['control']==control)
            values=np.array(r['paired_seed_deltas']);x=i+np.linspace(-.12,.12,10)
            ax.scatter(x,values,s=16,color=COLORS[i],marker=('o','s')[i],alpha=.8)
            ax.errorbar(i+.22,r['mean_delta_mrr'],yerr=[[r['mean_delta_mrr']-r['ci_low']],[r['ci_high']-r['mean_delta_mrr']]],fmt='D',ms=4,color='#111111',capsize=2,lw=1)
            for seed,value in enumerate(values):rows.append(dict(dataset=ds,control=control,seed=seed,delta_mrr=float(value),mean=r['mean_delta_mrr'],ci_low=r['ci_low'],ci_high=r['ci_high'],holm_p=r['holm_p']))
        ax.axhline(0,color='#777777',lw=.8,ls='--');ax.set_title('('+chr(97+j)+') '+TITLES[ds]);ax.set_xticks([0,1]);ax.set_xticklabels(['vs DSR','vs DSR + cosine']);ax.set_xlim(-.35,1.5)
        ax.grid(axis='y',alpha=.15)
    axs[0].set_ylabel('Paired test ΔMRR');fig.tight_layout(w_pad=1)
    save(fig,'Figure4','Paired test-MRR gains of the complete model. Each colored point is one of10paired optimizer seeds. Black diamonds show means and95%paired-bootstrap intervals(10,000resamples). All six displayed comparisons have Holm-adjusted p=.035156 across18predeclared contrasts. These intervals quantify optimizer-seed uncertainty conditional on fixed graphs/splits; they are not independent-graph confidence intervals.',rows)


def router_figure():
    fig,axs=plt.subplots(1,3,figsize=(7.2,2.65),sharey=True);rows=[]
    for j,(ax,ds) in enumerate(zip(axs,DATASETS)):
        p=ROOT/'PAPER_THREE_INNOVATIONS_FINAL_20261017/training/NCNC'/ds/'seed_0/D_CONTEXT/router_context_diagnostics.npz'
        with np.load(str(p),allow_pickle=False) as z:raw=z['semantic'];alpha=z['router_alpha']
        assert np.allclose(alpha.sum(1),1,atol=1e-6)
        cuts=np.unique(np.quantile(raw[:,4],[0,.2,.4,.6,.8,1]));group=np.digitize(raw[:,4],cuts[1:-1],right=True)
        for expert,label in enumerate(('R-HSPE','GRAPH','PBD')):
            means=[];ids=[]
            for b in range(len(cuts)-1):
                mask=group==b
                if not mask.any():continue
                value=float(alpha[mask,expert].mean());means.append(value);ids.append(b+1)
                rows.append(dict(dataset=ds,seed=0,group=b+1,expert=label,mean_weight=value,n_unique_candidates=int(mask.sum()),contrast_low=float(raw[mask,4].min()),contrast_high=float(raw[mask,4].max()),split='validation'))
            ax.plot(ids,means,marker=('o','s','^')[expert],color=COLORS[expert],label=label,ms=4)
        ax.set_title('('+chr(97+j)+') '+TITLES[ds]);ax.set_xlabel('Context-contrast quantile');ax.set_ylim(0,1);ax.grid(axis='y',alpha=.15)
    axs[0].set_ylabel('Mean router weight');axs[-1].legend(frameon=False,loc='upper right');fig.tight_layout(w_pad=1)
    save(fig,'Figure6','Descriptive router behavior for the fixed seed0 complete model on unique validation-candidate keys. Groups are empirical validation quantile bins of the frozen context-contrast scalar; duplicate boundaries are merged. Curves average the R-HSPE, GRAPH and PBD router weights within each group. This visualization uses saved diagnostics, no test predictions or new forward passes, and establishes association rather than routing-context causality.',rows)


def efficiency_figure():
    with (SOURCE/'11_TABLES/ISOLATED_VALIDATION_INFERENCE.csv').open(encoding='utf-8-sig') as f:timings=list(csv.DictReader(f))
    fig,axs=plt.subplots(1,3,figsize=(7.2,2.8));rows=[]
    arms=('B0','B3','D_CONTEXT','LPFORMER')
    for j,(ax,ds) in enumerate(zip(axs,DATASETS)):
        for k,arm in enumerate(arms):
            t=next(t for t in timings if t['dataset']==ds and t['arm']==arm);r=select(ds,arm)
            x=float(t['median_seconds']);y=float(r['mrr_mean'])
            ax.errorbar(x,y,yerr=float(r['mrr_sd']),fmt=('o','s','D','^')[k],color=METHOD_COLOR[arm],ms=5,capsize=2,lw=.8)
            offsets={'B0':(5,-10),'B3':(5,-8),'D_CONTEXT':(5,6),'LPFORMER':(-64,9)}
            if ds=='citeseer':offsets['LPFORMER']=(4,7)
            ax.annotate({'B0':'NCNC','B3':'DSR','D_CONTEXT':'Full','LPFORMER':'LPFormer'}[arm],(x,y),xytext=offsets[arm],textcoords='offset points',fontsize=7,arrowprops=dict(arrowstyle='-',color='#888888',lw=.4))
            rows.append(dict(dataset=ds,arm=arm,validation_median_seconds=x,test_mrr_mean=y,test_mrr_sd=float(r['mrr_sd']),timing_trials=5,metric_seeds=10))
        ax.set_title('('+chr(97+j)+') '+TITLES[ds]);ax.set_xlabel('Validation inference (s)');ax.grid(alpha=.15)
        xs=[r['validation_median_seconds'] for r in rows if r['dataset']==ds];ax.set_xlim(min(xs)*.75,max(xs)*1.16)
    axs[0].set_ylabel('Test MRR');fig.tight_layout(w_pad=.8)
    save(fig,'Figure7','Performance and measured inference cost. Test MRR means±sampleSD use all10optimizer seeds; latency is isolated validation inference for the fixed seed0checkpoint, median of five trials after one warmup. Each dataset has a different candidate count, so compare methods within panels. LPFormer uses100training epochs, hosts5; no test pass was repeated for timing. Axis ranges vary between panels and are explicitly labeled.',rows)


def main():
    old=ROOT/'PAPER_PREP/SUBMISSION_DRAFT_V3_1/figures'
    for ext,sub in (('pdf','pdf'),('svg','svg'),('png','png')):shutil.copy2(str(old/('Figure1.'+ext)),str(FIG/sub/('Figure1.'+ext)))
    shutil.copy2(str(old/'Figure1.drawio'),str(FIG/'scripts/Figure1.drawio'))
    (FIG/'captions/Figure1.md').write_text('R-HSPE incidence illustration. One shared support w with two endpoint-u and two endpoint-v incident hyperedges yields four hyperedge-pair tokens. Other members are omitted. This is a schematic of the frozen constructor, not independent native hypergraph observations. Reused without method changes from V3.1; native draw.io source retained.\n',encoding='utf8')
    export_csv('Figure1',[dict(source=str((old/'Figure1.drawio').relative_to(ROOT)),role='schematic_no_experimental_values')])
    architecture()
    dot_panels('Figure3',['B0','B1','B2','B3','D_CONTEXT','P_COS','P_COUNT_COS','N_CONTEXT','LPFORMER'],
               'Main test results on fixed publication splits. Points show means and horizontal bars sampleSD over10paired optimizer seeds. Dataset panels have explicitly different MRR ranges. LPFormer uses100epochs; all other rows use5. NCNC+context is retained because it exceeds the complete model on CiteSeer. No best epoch, seed or dataset is selected for this figure.')
    paired_figure()
    dot_panels('Figure5',['D_CONTEXT','D_COS','D_MEAN','D_CROSS','D_SELF','D_SHUFFLE','D_NO_COS'],
               'Matched33parameter semantic-head ablations on the DSR host. Test MRR means±sampleSD across10paired seeds. The full[c,r]head is predeclared. Removing endpoint cosine slightly increases PubMed mean MRR but decreases Cora/CiteSeer, so direct-cosine necessity is dataset-dependent. No variant is substituted for the main method after test inspection.')
    router_figure();efficiency_figure()
    shutil.copy2(str(Path(__file__)),str(FIG/'scripts/build_figures_v4.py'))
    manifest={}
    for p in FIG.rglob('*'):
        if p.is_file():manifest[p.relative_to(FIG).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
    (FIG/'MANIFEST.json').write_text(json.dumps(dict(files=manifest,source=str(SOURCE),new_forward_pass=False,test_repeated=False),indent=2),encoding='utf8')
    print('Seven figures generated: PDF, SVG, PNG, source data, scripts and captions')


if __name__=='__main__':main()
