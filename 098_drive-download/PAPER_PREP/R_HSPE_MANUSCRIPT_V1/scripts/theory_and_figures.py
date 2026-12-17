"""Original diagrams, stored-scalar paired plots, and toy-only formula audits."""
import ast, hashlib, json, math, xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
import scipy.sparse as sp
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Ellipse, FancyArrowPatch
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parents[1];FIG=OUT/'figures'
evidence=json.loads((OUT/'audit'/'verified_evidence.json').read_text())
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'svg.fonttype':'none','pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
blue='#2166AC';orange='#B65B17';green='#287D72';grey='#65717A'
def extract(rel,names,scope):
 tree=ast.parse((ROOT/rel).read_text(encoding='utf-8'))
 sub=ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names],type_ignores=[])
 exec(compile(sub,str(rel),'exec'),scope);return scope
scope=extract('HYPERGRAPH_RESEARCH/NHMC_V16/scripts/nhmc_stage0.py',['build_structure','_pair_projection'],dict(np=np,sp=sp,math=math))
desc=extract('HYPERGRAPH_RESEARCH/HSPE_V17_1/scripts/hspe_v17_1.py',['descriptor'],dict(np=np))['descriptor']
def encode(adj,u,v,mask):
 ctx=scope['build_structure'](adj); S,*_=scope['_pair_projection'](ctx,u,v,mask)
 dist=np.sort(ctx['degree'][ctx['degree']>0]+1);tokens=[]
 for w in S:
  es=ctx['incident'][u]&ctx['incident'][int(w)];fs=ctx['incident'][v]&ctx['incident'][int(w)]
  if mask:es.discard(v);fs.discard(u)
  for c in sorted(es):
   a=int(ctx['degree'][c])+1-int(mask and c in (u,v))
   for d in sorted(fs):
    b=int(ctx['degree'][d])+1-int(mask and d in (u,v))
    if a>1 and b>1:
     tokens.extend(desc(np.array([np.searchsorted(dist,a,side='right')/len(dist)]),np.array([np.searchsorted(dist,b,side='right')/len(dist)])))
 return ctx,S,np.array(tokens).reshape(-1,6)
theory=[]
for rec in evidence['theory']['records']:
 adj=[set() for _ in range(4)]
 for a,b in rec['root_graph_edges']:adj[a].add(b);adj[b].add(a)
 ctx,S,t=encode(adj,0,1,False);co=ctx['co'].toarray();p=(co>0).astype(int);np.fill_diagonal(p,0)
 assert np.array_equal(p,rec['unweighted_two_section']) and np.array_equal(co,rec['weighted_incidence_Gram'])
 assert len(t)==rec['T'] and len(S)==rec['S'] and np.array_equal(t,np.array(rec['R_tokens_rank']))
 assert 1 not in adj[0]
 _,S2,t2=encode(adj,1,0,False)
 assert np.array_equal(np.sort(t,axis=0),np.sort(t2,axis=0)) and np.array_equal(S,S2)
 theory.append(dict(T=len(t),S=len(S),projection=p.tolist(),weighted=co.tolist()))
assert theory[0]['projection']==theory[1]['projection'] and theory[0]['weighted']!=theory[1]['weighted']
(OUT/'audit'/'FORMULA_THEORY_AUDIT.json').write_text(json.dumps({'status':'PASS','actual_source_functions':['build_structure','_pair_projection','descriptor'],'toy_counterexample':theory,'added_parameters':(6*8+8)+(18+1),'test_inputs_accessed':False,'scope':'unweighted raw-star projection only; does not distinguish original graph or weighted projection'},indent=2),encoding='utf-8')
def scene(name,width,height,nodes,edges,labels):
 # Author native draw.io XML first. Its semantic scene also drives vector export.
 graph=ET.Element('mxGraphModel',adaptiveColors='auto');root=ET.SubElement(graph,'root');ET.SubElement(root,'mxCell',id='0');ET.SubElement(root,'mxCell',id='1',parent='0')
 for n in nodes:
  ident,x,y,w,h,text,fill,shape=n
  c=ET.SubElement(root,'mxCell',id=ident,value=text,style=f'{"ellipse;" if shape=="ellipse" else "rounded=1;"}whiteSpace=wrap;html=0;fillColor={fill};strokeColor=#374151;fontSize=16;',vertex='1',parent='1')
  ET.SubElement(c,'mxGeometry',x=str(x*80),y=str((height-y-h)*80),width=str(w*80),height=str(h*80),attrib={'as':'geometry'})
 for i,edge in enumerate(edges):
  a,b,color,arrow=edge[:4]
  c=ET.SubElement(root,'mxCell',id=f'edge{i}',style=f'edgeStyle=orthogonalEdgeStyle;endArrow={"classic" if arrow else "none"};strokeColor={color};',edge='1',source=a,target=b,parent='1');g=ET.SubElement(c,'mxGeometry',relative='1',attrib={'as':'geometry'})
  if len(edge)>4:
   ar=ET.SubElement(g,'Array',attrib={'as':'points'})
   for x,y in edge[4][1:-1]:ET.SubElement(ar,'mxPoint',x=str(x*80),y=str((height-y)*80))
 for i,(x,y,text,size) in enumerate(labels):
  c=ET.SubElement(root,'mxCell',id='label'+str(i),value=text,style=f'text;html=0;strokeColor=none;fillColor=none;whiteSpace=wrap;fontSize={size*1.6};',vertex='1',parent='1');ET.SubElement(c,'mxGeometry',x=str((x-1.8)*80),y=str((height-y-.3)*80),width='288',height='48',attrib={'as':'geometry'})
 ET.ElementTree(graph).write(FIG/(name+'.drawio'),encoding='utf-8',xml_declaration=True)
 fig,ax=plt.subplots(figsize=(width,height));ax.set_xlim(0,width);ax.set_ylim(0,height);ax.axis('off');positions={n[0]:n for n in nodes}
 for edge in edges:
  a,b,color,arrow=edge[:4]
  na,nb=positions[a],positions[b];x1,y1=na[1]+na[3]/2,na[2]+na[4]/2;x2,y2=nb[1]+nb[3]/2,nb[2]+nb[4]/2
  if len(edge)>4:
   pts=edge[4]
   for p,q in zip(pts[:-2],pts[1:-1]):ax.plot([p[0],q[0]],[p[1],q[1]],color=color,lw=1.25,zorder=1)
   ax.add_patch(FancyArrowPatch(pts[-2],pts[-1],arrowstyle='-|>' if arrow else '-',mutation_scale=12,color=color,lw=1.25,zorder=1))
   continue
  dx,dy=x2-x1,y2-y1;dist=math.hypot(dx,dy)
  if abs(dx)>abs(dy): x1+=math.copysign(na[3]/2,dx);x2-=math.copysign(nb[3]/2,dx)
  else:y1+=math.copysign(na[4]/2,dy);y2-=math.copysign(nb[4]/2,dy)
  ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2),arrowstyle='-|>' if arrow else '-',mutation_scale=12,color=color,lw=1.25,zorder=1))
 for ident,x,y,w,h,text,fill,shape in nodes:
  ax.add_patch(Ellipse((x+w/2,y+h/2),w,h,facecolor=fill,edgecolor='#374151',lw=1,zorder=2) if shape=='ellipse' else FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.03,rounding_size=0.07',facecolor=fill,edgecolor='#374151',lw=1,zorder=2))
  ax.text(x+w/2,y+h/2,text,ha='center',va='center',fontsize=10.5,zorder=3,linespacing=1.4)
 for x,y,text,size in labels:ax.text(x,y,text,ha='center',va='center',fontsize=size)
 fig.subplots_adjust(left=.02,right=.98,bottom=.02,top=.98)
 for ext in ['png','svg','pdf']:fig.savefig(FIG/(name+'.'+ext),dpi=400,facecolor='white')
 plt.close(fig)
nodes=[('u',.5,1.8,.65,.65,'u','#E8F1FA','ellipse'),('v',6.1,1.8,.65,.65,'v','#F9EEE4','ellipse'),('w',3.3,1.8,.65,.65,'w','#E2F2EC','ellipse'),('e1',1.7,2.9,1,.65,'e1','#E8F1FA','rect'),('e2',1.7,.8,1,.65,'e2','#E8F1FA','rect'),('f1',4.6,2.9,1,.65,'f1','#F9EEE4','rect'),('f2',4.6,.8,1,.65,'f2','#F9EEE4','rect'),('pairs',7.5,1,3.4,2.2,'One shared support\n\n(e1,f1)   (e1,f2)\n(e2,f1)   (e2,f2)\n\nFour context tokens','#F3F4F6','rect')]
edges=[(a,b,c,False) for a,b,c in [('u','e1',blue),('u','e2',blue),('e1','w',blue),('e2','w',blue),('w','f1',orange),('w','f2',orange),('f1','v',orange),('f2','v',orange)]]
scene('figure1',11.3,4.3,nodes,edges,[(3.6,3.95,'Candidate-local incidence motif',13),(3.6,.28,'Other hyperedge members omitted; candidate u-v is unobserved',10)])
nodes=[]
def box(i,x,y,w,h,t,c):nodes.append((i,x,y,w,h,t,c,'rect'))
box('graph',.3,4.85,2.2,.75,'Training graph\nraw-star incidence','#E4EFEA');box('mask',3,4.85,2.2,.75,'Candidate (u,v)\npair-local masking','#E4EFEA');box('support',5.7,4.85,2.2,.75,'Shared supports\nincident pairs (w,e,f)','#E4EFEA');box('sizes',8.4,4.85,2.2,.75,'Effective sizes\nT and S counts','#E4EFEA')
box('cdf',.3,3.05,2.2,.9,'Training-only size CDF\nfit once on active stars','#E4EFEA');box('rank',3,3.05,2.2,.9,'Rank lookup\nr_e and r_f','#E4EFEA');box('token',5.7,3.05,2.2,.9,'6D token\nsum, gap, product\nthree zero channels','#E4EFEA');box('enc',8.4,3.05,2.2,.9,'Linear(6,8) + ReLU\nshared token encoder','#E9F0FA')
box('pool',8.4,1.45,2.2,.85,'Mean and max\n16 pooled dimensions','#E9F0FA');box('concat',5.7,1.45,2.2,.85,'18D context\n+ log(1+T), log(1+S)','#E9F0FA');box('head',3,1.45,2.2,.85,'Linear(18,1)\nzero-initialized residual','#E9F0FA');box('host',.3,1.45,2.2,.85,'Existing backbone\nlogit s_host','#F1F1F1');box('sum',3,.2,2.2,.65,'Final logit\ns_host + residual','#F9EEE4')
edges=[('graph','mask',green,True),('mask','support',green,True),('support','sizes',green,True),('graph','cdf',green,True),('cdf','rank',green,True),('rank','token',green,True),('token','enc',blue,True),('enc','pool',blue,True),('pool','concat',blue,True),('concat','head',blue,True),('head','sum',blue,True),('host','sum',grey,True),('sizes','rank',green,True,[(9.5,4.85),(9.5,4.45),(4.1,4.45),(4.1,3.95)]),('sizes','concat',green,True,[(10.6,5.22),(11,5.22),(11,1.02),(6.8,1.02),(6.8,1.45)])]
scene('figure2',11.4,6.45,nodes,edges,[(5.5,6.1,'R-HSPE data flow',14),(9.5,.45,'Blue: added trainable module\nGreen: nontrainable context',10),(6.8,4.65,'effective sizes',9),(9.4,1.18,'count features',9)])
nodes=[];edges=[]
for group,offset,extra,title in [('A',.4,False,'Graph A: four-cycle'),('B',4.35,True,'Graph B: + a-b')]:
 loc={'u':(offset,3.75),'v':(offset+2.4,3.75),'a':(offset+1.2,4.9),'b':(offset+1.2,2.6)}
 for n,(x,y) in loc.items():nodes.append((group+n,x,y,.55,.55,n,'#E8F1FA' if n in ['u','v'] else '#E4EFEA','ellipse'))
 for x,y in [('u','a'),('a','v'),('v','b'),('b','u')]+([('a','b')] if extra else []):edges.append((group+x,group+y,grey,False))
 nodes.append((group+'count',offset,0.15,3,2.05,'Raw-star hyperedges\ne_u = {u,a,b}\ne_v = {v,a,b}\n'+('e_a = {a,u,v}\ne_b = {b,u,v}' if not extra else 'e_a = e_b = {u,v,a,b}\n(two center identities)')+'\nS = 2; T = '+('8' if not extra else '18'),'#F9EEE4','rect'))
nodes.append(('same',8.4,3.2,3.1,1.5,'Same unweighted projection\nK4\n\nDifferent weighted Gram','#F3F4F6','rect'))
scene('figure4',12,6.2,nodes,edges,[(1.9,5.75,'Graph A: four-cycle',12),(5.85,5.75,'Graph B: add a-b',12),(9.95,1.35,'log(1+T) distinguishes\nR-HSPE contexts',11)])
# Paired plots read scalar registry evidence, never any score array.
fig,axes=plt.subplots(2,4,figsize=(12.6,6.8),gridspec_kw={'width_ratios':[1,1,1,1.1]})
for row,(protocol,dsarms,label) in enumerate([('V17.4',evidence['plugin'],'Final 10; historical test'),('PAPER-SPRINT-01',evidence['sprint'],'Final 5; validation')]):
 deltas=[]
 for col,ds in enumerate(['cora','pubmed','citeseer']):
  ax=axes[row,col]
  if row==0:
   if ds=='citeseer':a=evidence['transfer174']['C0']['per_seed'];b=evidence['transfer174']['C1']['per_seed']
   else:a=dsarms[ds]['C0']['mrr']['per_seed'];b=dsarms[ds]['C1']['mrr']['per_seed']
  else:a=dsarms[ds]['B0']['mrr']['per_seed'];b=dsarms[ds]['B1']['mrr']['per_seed']
  for i,(x,y) in enumerate(zip(a,b)):
   jitter=(i-(len(a)-1)/2)*.015;ax.plot([jitter,1+jitter],[x,y],color=grey,alpha=.5,lw=1);ax.scatter([jitter],[x],color=blue,s=20,zorder=3);ax.scatter([1+jitter],[y],color=orange,s=20,zorder=3)
  ax.set_xticks([0,1],['NCNC','+ R-HSPE'],rotation=15);ax.set_xlim(-.2,1.2);ax.set_ylabel('MRR' if col==0 else '');ax.set_title(ds.title()+('\nvalidation only' if row==0 and ds=='citeseer' else ''),fontsize=11);ax.grid(axis='y',alpha=.16);deltas.append(np.array(b)-np.array(a))
 ax=axes[row,3];ax.axhline(0,color=grey,lw=1)
 for i,d in enumerate(deltas):ax.scatter(np.full(len(d),i)+np.linspace(-.08,.08,len(d)),d,color=[blue,green,orange][i],s=25);ax.plot([i-.2,i+.2],[d.mean()]*2,color='#222222',lw=2)
 ax.set_xticks(range(3),['Cora','PubMed','Citeseer'],rotation=20);ax.set_ylabel('Paired change in MRR');ax.grid(axis='y',alpha=.16)
 axes[row,0].text(-.24,1.26,protocol+' | '+label,transform=axes[row,0].transAxes,fontsize=12,fontweight='bold',ha='left')
fig.subplots_adjust(left=.06,right=.98,top=.88,bottom=.12,hspace=.95,wspace=.45)
for ext in ['png','svg','pdf']:fig.savefig(FIG/('figure3.'+ext),dpi=400,facecolor='white')
plt.close(fig)
(FIG/'FIGURE_SOURCE_NOTES.md').write_text('Figures 1, 2 and 4 are authored as native draw.io XML and rendered from the same original semantic scene by this Python script. No draw.io Desktop CLI is installed. The XML remains editable; SVG text and PDF are vector exports. Figure 3 is plotted from stored per-seed scalar records. All PNGs are exported at 400 dpi. No figure is copied from another paper.\n',encoding='utf-8')
print('FORMULA_PASS; FOUR_FIGURES_CREATED')
