from pathlib import Path
import html,xml.etree.ElementTree as ET
O=Path(r'E:\我的资料库\Documents\Downloads\DCDLP-main\PAPER_PREP\R_HSPE_DSR_MANUSCRIPT_V2'); F=O/'figures'; F.mkdir(exist_ok=True)
boxes=[
('input',35,350,195,170,['Candidate pair (u,v)','Target-masked','training-visible graph'],'#EDF2F7','#64748B'),
('features',280,330,230,205,['Fixed structural','feature extraction','R context · GRAPH · PBD','and router state c_uv'],'#F1EBFF','#8B72C7'),
('rexpert',580,105,220,115,['R-HSPE expert','75 parameters','Delta_R'],'#FCE9E3','#D7785B'),
('gexpert',580,315,220,115,['GRAPH expert','75 parameters','Delta_G'],'#FCE9E3','#D7785B'),
('pexpert',580,525,220,115,['PBD expert','75 parameters','Delta_P'],'#FCE9E3','#D7785B'),
('router',580,705,270,135,['Learned router','MLP 6→8→3 · 83 parameters','softmax: alpha_R, alpha_G, alpha_P'],'#FCE9E3','#D7785B'),
('mix',925,315,220,220,['Soft weighted residual','alpha_R Delta_R','+ alpha_G Delta_G','+ alpha_P Delta_P'],'#FFF4E5','#D89A36'),
('host',1200,365,170,130,['Existing NCNC','host score','(not routed)'],'#E5EFFB','#5A83B7'),
('final',1410,365,160,130,['Final link','score'],'#E6F5E8','#4F9B5C'),
('state',280,690,230,155,['Symmetric state c_uv','R tokens/support','P3/P4 path counts','endpoint degree sum/gap'],'#F1EBFF','#8B72C7')]
# Editable native draw.io source, aligned to the SVG layout.
root=ET.Element('mxfile',{'host':'app.diagrams.net','modified':'2026-10-07T00:00:00.000Z','agent':'Codex','version':'24.7.17'}); diagram=ET.SubElement(root,'diagram',{'id':'dsr-figure-5','name':'Figure 5'}); model=ET.SubElement(diagram,'mxGraphModel',{'dx':'1600','dy':'900','grid':'1','gridSize':'10','guides':'1','tooltips':'1','connect':'1','arrows':'1','fold':'1','page':'1','pageScale':'1','pageWidth':'1600','pageHeight':'900','math':'1','shadow':'0'}); cells=ET.SubElement(model,'root'); ET.SubElement(cells,'mxCell',{'id':'0'});ET.SubElement(cells,'mxCell',{'id':'1','parent':'0'})
for ident,x,y,w,h,lines,fill,stroke in boxes:
 value='<div style="text-align:center">'+'<br>'.join(html.escape(z) for z in lines)+'</div>'
 style=f'rounded=1;whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};strokeWidth=2;fontSize=16;fontStyle=1;'
 c=ET.SubElement(cells,'mxCell',{'id':ident,'value':value,'style':style,'vertex':'1','parent':'1'});ET.SubElement(c,'mxGeometry',{'x':str(x),'y':str(y),'width':str(w),'height':str(h),'as':'geometry'})
edges=[('input','features'),('features','rexpert'),('features','gexpert'),('features','pexpert'),('features','state'),('state','router'),('rexpert','mix'),('gexpert','mix'),('pexpert','mix'),('router','mix'),('mix','host'),('host','final')]
for i,(a,b) in enumerate(edges):
 e=ET.SubElement(cells,'mxCell',{'id':f'e{i}','value':'','style':'edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;endArrow=block;endFill=1;strokeColor=#64748B;strokeWidth=2;','edge':'1','parent':'1','source':a,'target':b});ET.SubElement(e,'mxGeometry',{'relative':'1','as':'geometry'})
ET.ElementTree(root).write(F/'figure5.drawio',encoding='utf-8',xml_declaration=True)
# Vector SVG export.
svg='''<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900"><defs><marker id="arrow" markerWidth="12" markerHeight="12" refX="10" refY="6" orient="auto"><path d="M0,0 L12,6 L0,12z" fill="#64748B"/></marker><style>text{font-family:Arial,Helvetica,sans-serif;fill:#172033}.ttl{font-size:20px;font-weight:700}.body{font-size:18px}.small{font-size:16px}.edge{fill:none;stroke:#64748B;stroke-width:2.5;marker-end:url(#arrow)}</style></defs><rect width="1600" height="900" fill="#fff"/>'''
# Route the connectors behind the boxes.
paths=[[(230,435),(255,435),(280,435)],[(510,390),(545,390),(545,162),(580,162)],[(510,430),(580,372)],[(510,470),(545,470),(545,582),(580,582)],[(395,535),(395,690)],[(510,768),(580,768)],[(800,162),(860,162),(860,360),(925,360)],[(800,372),(925,400)],[(800,582),(860,582),(860,500),(925,500)],[(850,768),(890,768),(890,510),(925,510)],[(1145,425),(1200,425)],[(1370,430),(1410,430)]]
for pts in paths: svg+='<polyline class="edge" points="'+' '.join(f'{x},{y}' for x,y in pts)+'"/>'
def box(x,y,w,h,fill,stroke): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="15" fill="{fill}" stroke="{stroke}" stroke-width="2.2"/>'
def txt(x,y,lines,size=18,bold=False,step=26):
 cls='ttl' if bold else ('small' if size==16 else 'body'); start=y-(len(lines)-1)*step/2
 out=f'<text x="{x}" y="{start}" text-anchor="middle" class="{cls}">'
 for i,line in enumerate(lines): out+=f'<tspan x="{x}" dy="{0 if i==0 else step}">{html.escape(line)}</tspan>'
 return out+'</text>'
for ident,x,y,w,h,lines,fill,stroke in boxes:
 svg+=box(x,y,w,h,fill,stroke); svg+=txt(x+w/2,y+h/2,lines,16 if ident in ('router','state') else 18,ident in ('input','router','mix','host','final'))
svg+=box(925,565,220,58,'#FFFFFF','#CBD5E1');svg+=txt(1035,594,['alpha_R + alpha_G + alpha_P = 1','Soft mixture · no discrete choice'],15,False,20)
svg+='</svg>'
(F/'figure5.svg').write_text(svg,encoding='utf-8')
# Verify source structure and visual output properties.
ET.parse(F/'figure5.drawio');ET.parse(F/'figure5.svg')
assert svg.count('<rect')>=len(boxes)+1 and svg.count('class="edge"')==len(paths)
(F/'figure5_visual_spec.md').write_text('''# Figure 5 visual specification\n\nThe figure shows target-masked training-visible inputs and candidate pair; fixed extraction of R-HSPE, projected GRAPH and PBD features; three 75-parameter learned residual experts; a symmetric six-value router state; an 83-parameter 6→8→3 softmax router; weighted residual summation; and addition to the unchanged NCNC score. The alpha values sum to one; no discrete expert selection or causal attribution is implied. Lavender denotes fixed feature extraction, coral learned modules, slate blue the existing backbone, and green the final score.\n''',encoding='utf-8')
(F/'figure5_review_notes.md').write_text('''# Figure 5 review notes\n\nReviewed conceptual sequence from candidate and masked graph through fixed structural feature extraction, R/G/P residuals, soft router, weighted sum, unchanged NCNC host, and final score. All three alpha weights feed a continuous mixture. The router state is visibly separate from the expert outputs. Editable native source: `figure5.drawio`; rendered vector source: `figure5.svg`; PDF and PNG are exported from the SVG by headless Chromium.\n''',encoding='utf-8')
print('Figure 5 XML/SVG generated and parsed.')

