import csv, hashlib, json, re, subprocess, sys
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
ROOT=Path(__file__).resolve().parents[3];OUT=Path(__file__).resolve().parents[1]
PANDOC=Path('C:/Users/Administrator/AppData/Local/Pandoc/pandoc.exe')
data=json.loads((OUT/'audit'/'verified_evidence.json').read_text(encoding='utf-8'));tables=data['tables']
def mdtable(t,headers=None,rows=None,caption=None):
 h=headers or t['headers'];r=rows or t['rows']
 return '\n\n**'+(caption or t['caption'])+'**\n\n'+'| '+' | '.join(h)+' |\n| '+' | '.join(['---']*len(h))+' |\n'+'\n'.join('| '+' | '.join(row)+' |' for row in r)+'\n\n'+t['notes']+'\n\n'
risks=[['Local heuristics','Adamic–Adar; Zhou et al.','Shared support and degree weighting','Classic statistics; no first-use claim'],['Candidate decoding','SEAL; NCN/NCNC','Query-specific structural input','Candidate conditioning is established'],['Incidence encoders','HGNN; HNHN','Incidence and cardinality normalization','Different representation unit, not new incidence learning'],['Hyperedge-pair context','CCLPH','Incident intersections and size products','Close overlap; analytic community scorer'],['Higher-order motifs','Antelmi et al.','Hyperedge correlation patterns','Different prediction task; fine-grained overlap partly unresolved'],['Invariant aggregation','Deep Sets','Shared encoder and pooling','Standard architectural ingredient'],['Size ranks','Frozen R-HSPE implementation','Training ECDF on effective cardinalities','Distinct construction; causal gain unestablished'],['Residual integration','Frozen strong-host adapter','Zero-initialized scalar addition','Implementation contribution within one method'],['GRAPH/MULT/HDP','V27–V29 and sprint controls','Topology and multiplicity features','No validated additional innovation']]
tables['tableS3']={'caption':'Table S3. Novelty-risk comparison','headers':['Component','Evidence / prior','Overlap','Claim boundary'],'rows':risks,'notes':'Primary references are verified in references.bib. The historical focused novelty matrix contains partially accessible sources. Absence of an exact collision in that scope is not an exhaustive priority proof.'}
p=json.loads((ROOT/'HYPERGRAPH_RESEARCH/R_HSPE_FINAL_FROZEN/CANONICAL_PROTOCOL.json').read_text(encoding='utf-8'))
c=p['training']['per_dataset'];keys=list(c['cora']);tables['tableS5']={'caption':'Table S5. Dataset-specific frozen strong-host settings','headers':['Setting','Cora','PubMed','Citeseer'],'rows':[[k,*[str(c[ds][k]) for ds in ['cora','pubmed','citeseer']]] for k in keys],'notes':'V17.4 official host settings; the five-epoch factorial retains these configurations and changes only its predeclared capacity/feature interfaces, budget, and deterministic numerical backend. Hidden width 256, one pure-GCN layer, three predictor layers, two Adam parameter groups, weight decay zero.'}
number={k:'Table '+(k.replace('table','')) for k in tables}
template=(OUT/'manuscript.template.md').read_text(encoding='utf-8')
for k,t in tables.items():
 cap=number[k]+'. '+t['caption'] if not t['caption'].startswith('Table ') else t['caption']
 if k=='tableS1':
  # Narrow panels retain every metric and SD without seven long columns.
  text=''
  for ds in ['Cora','Pubmed','Citeseer']:
   rows=[r for r in t['rows'] if r[0]==ds]
   text+=mdtable(t,['Arm','CE','MRR','AUC'],[[r[1],r[2],r[3],r[6]] for r in rows],cap+' — '+ds+' classification and ranking')
   text+=mdtable(t,['Arm','Hits@10','Hits@20'],[[r[1],r[4],r[5]] for r in rows],'Table S1 (continued). '+ds+' hit rates')
 elif k=='table5':
  text=mdtable(t,['Dataset / split','NCNC MRR','+ R-HSPE MRR','ΔMRR','Wins'],[[r[0]+' / '+r[1],r[3],r[4],r[5],r[6]] for r in t['rows']],cap)+'Seeds: Cora and PubMed 0–4; Citeseer 0–2.\n'
 else:text=mdtable(t,caption=cap)
 template=template.replace('{{TABLE:'+k+'}}',text)
 with (OUT/'tables'/f'{k}.csv').open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(t['headers']);w.writerows(t['rows'])
 template=template.replace('Pubmed','PubMed')
 # Each separate LaTeX table is reusable and reproducible, without fictitious cells.
 tex=subprocess.check_output([str(PANDOC),'-f','markdown','-t','latex'],input=mdtable(t,caption=cap).encode('utf-8'))
 (OUT/'tables'/f'{k}.tex').write_bytes(tex)
assert '{{TABLE:' not in template
(OUT/'manuscript.source.md').write_text(template,encoding='utf-8')
# Source markdown contains citation keys; readable markdown expands its verified bibliography.
subprocess.run([str(PANDOC),'manuscript.source.md','--citeproc','-f','markdown','-t','markdown+tex_math_dollars','--wrap=none','-o','manuscript.md'],cwd=OUT,check=True)
readable=OUT/'manuscript.md';readable.write_text('# Rank-Aware Hyperedge-Pair Context Encoding for Hypergraph Link Prediction\n\n*Pairwise graph links with training-derived hypergraph context*\n\n'+readable.read_text(encoding='utf-8'),encoding='utf-8')
subprocess.run([str(PANDOC),'manuscript.source.md','--standalone','--natbib','-t','latex','-V','documentclass=article','-V','fontsize=11pt','-V','geometry:margin=1in','-o','main.tex'],cwd=OUT,check=True)
tex=(OUT/'main.tex').read_text(encoding='utf-8')
# Make every displayed equation a numbered, addressable environment.
def equation(m):
 content=m.group(1);tag=re.search(r'\\qquad\s*\((\d+)\)\s*$',content)
 if tag:
  n=tag.group(1);content=content[:tag.start()]
  return '\\begin{equation}\n'+content.strip()+'\\label{eq:'+n+'}\n\\end{equation}'
 return m.group(0)
tex=re.sub(r'\\\[(.*?)\\\]',equation,tex,flags=re.S)
# Use vector figures in TeX, retain PNG for editable Word import.
tex=tex.replace('.png}', '.pdf}')
tex=tex.replace(r'\includegraphics[width=6.1in,height=\textheight,keepaspectratio]{figures/figure2.pdf}',r'\includegraphics[width=5.7in,height=\textheight,keepaspectratio]{figures/figure2.pdf}')
tex=tex.replace('Δ',r'\ensuremath{\Delta}').replace('−',r'\ensuremath{-}')
tex=tex.replace(r'\real{0.1429}',r'\real{0.142857}')
tex=tex.replace('\\begin{document}','\\begin{document}\n\\setlength{\\emergencystretch}{3em}')
# Add figure/table target labels adjacent to the manually numbered captions.
tex=re.sub(r'(\\textbf\{Figure (\d+)\.)',lambda m:'\\label{fig:'+m.group(2)+'}\n'+m.group(1),tex)
tex=re.sub(r'(\\textbf\{Table (S?\d+)\.)',lambda m:'\\label{tab:'+m.group(2)+'}\n'+m.group(1),tex,count=0)
# Repeated continuation captions must not create duplicate labels.
seen=set()
def dedup(m):
 key=m.group(1)
 if key in seen:return ''
 seen.add(key);return m.group(0)
tex=re.sub(r'\\label\{(tab:[^}]+)\}',dedup,tex)
(OUT/'main.tex').write_text(tex,encoding='utf-8')
# Reference DOCX built using the bundled runtime. Pandoc emits editable OMML.
ref=OUT/'qa'/'reference.docx';ref.write_bytes(subprocess.check_output([str(PANDOC),'--print-default-data-file=reference.docx']))
doc=Document(ref)
sec=doc.sections[0];sec.page_width=Inches(8.5);sec.page_height=Inches(11);sec.top_margin=Inches(.85);sec.bottom_margin=Inches(.85);sec.left_margin=Inches(.9);sec.right_margin=Inches(.9)
for s in doc.styles:
 if s.type==1:
  s.font.name='Times New Roman';s.font.color.rgb=RGBColor(0,0,0)
  s.paragraph_format.space_after=Pt(6);s.paragraph_format.line_spacing=1.08
doc.styles['Normal'].font.size=Pt(11)
for name,size in [('Title',18),('Subtitle',11),('Heading 1',14),('Heading 2',12),('Heading 3',11),('Caption',10)]:
 s=doc.styles[name];s.font.size=Pt(size);s.font.name='Times New Roman';s.font.bold=name.startswith('Heading');s.paragraph_format.keep_with_next=name.startswith('Heading')
sec.header.paragraphs[0].text='R-HSPE  |  Research manuscript draft'
sec.header.paragraphs[0].style='Caption';sec.header.paragraphs[0].alignment=WD_ALIGN_PARAGRAPH.RIGHT
foot=sec.footer.paragraphs[0];foot.alignment=WD_ALIGN_PARAGRAPH.CENTER
field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');foot._p.append(field)
doc.save(ref)
subprocess.run([str(PANDOC),'manuscript.source.md','--citeproc','--reference-doc=qa/reference.docx','-o','R_HSPE_MANUSCRIPT_DRAFT.docx'],cwd=OUT,check=True)
doc=Document(OUT/'R_HSPE_MANUSCRIPT_DRAFT.docx')
for table in doc.tables:
 table.autofit=False
 for i,row in enumerate(table.rows):
  trpr=row._tr.get_or_add_trPr();cant=OxmlElement('w:cantSplit');trpr.append(cant)
  if i==0:trpr.append(OxmlElement('w:tblHeader'))
  for cell in row.cells:
   for p in cell.paragraphs:
    p.paragraph_format.space_after=Pt(3);p.paragraph_format.space_before=Pt(3);p.paragraph_format.line_spacing=1.0
    for run in p.runs:run.font.size=Pt(9);run.font.name='Times New Roman';run.font.bold=i==0
 # Equal columns by default; a longer method column gets more room in result tables.
 n=len(table.columns);widths=[6.7/n]*n
 if n==5 and 'Method' in table.rows[0].cells[1].text:widths=[.65,1.65,1.47,1.47,1.46]
 if n==5 and 'Dataset / split' in table.rows[0].cells[0].text:widths=[1.6,1.6,1.6,1.05,.85]
 if n==3:widths=[1,3,2.7]
 for col,w in zip(table.columns,widths):col.width=Inches(w)
 for row in table.rows:
  for cell,w in zip(row.cells,widths):cell.width=Inches(w)
# Keep figure with its caption and avoid stranded headings/table captions.
for i,p in enumerate(doc.paragraphs):
 if p._p.xpath('.//w:drawing'):p.paragraph_format.keep_with_next=True
 if re.match(r'^(Table|Figure) (S?\d+)',p.text):
  p.paragraph_format.keep_with_next=p.text.startswith('Table');p.paragraph_format.space_before=Pt(8)
 # Preserve the specified title; strip inherited borders and author metadata.
 if p.style.name=='Title':
  pr=p._p.get_or_add_pPr()
  for border in list(pr.findall(qn('w:pBdr'))):pr.remove(border)
doc.core_properties.author='';doc.core_properties.last_modified_by='';doc.core_properties.title='Rank-Aware Hyperedge-Pair Context Encoding for Hypergraph Link Prediction';doc.core_properties.subject='Provisional evidence-grounded research manuscript'
doc.save(OUT/'R_HSPE_MANUSCRIPT_DRAFT.docx')
# Capture complete supporting read set without touching any score/candidate archives.
reports=[ROOT/'HYPERGRAPH_RESEARCH/PAPER_PREP/INNOVATION_1_R_HSPE'/x for x in ['INNOVATION_1_MANUAL.md','METRIC_TABLES.md','CLAIM_BOUNDARY.md','EXPERIMENT_TIMELINE.md','PAPER_WRITING_NOTES.md','innovation1_summary.json']]
reports += [ROOT/'HYPERGRAPH_RESEARCH'/d/'FINAL_REPORT.md' for d in ['HMC_V15','NHMC_V16','HSPE_V17_2','R_HSPE_BENCHMARK_V17_3','R_HSPE_STRONG_BACKBONE_V17_4','R_HSPE_PROTOCOL_AUDIT_V17_5']]
reports += list((ROOT/'result/innovation2').glob('*/FINAL_REPORT.md'))
reports += [ROOT/'result/innovation2/TOPOLOGY_V28/V28_FINAL_RESEARCH_REVIEW.md']
reports += list((ROOT/'result/PAPER_SPRINT_01').glob('*.md'))
inventory=[]
for pth in reports:
 text=pth.read_text(encoding='utf-8');inventory.append({'path':pth.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(pth.read_bytes()).hexdigest(),'status_lines':re.findall(r'^.*(?:FINAL_STATUS|FINAL_DECISION|FINAL_INNOVATION_2_STATUS|REASON|COMPETITIVENESS|DECISION:|GRAPH_STATUS|MULT_STATUS|HDP_CONDITIONAL_STATUS).*$',text,re.M)[:6]})
(OUT/'audit'/'RESEARCH_HISTORY_READ_SET.json').write_text(json.dumps(inventory,indent=2,ensure_ascii=False),encoding='utf-8')
counts={'abstract':len(re.findall(r"\b[\w'-]+\b",template.split('# Abstract')[1].split('**Keywords')[0])),'introduction':len(re.findall(r"\b[\w'-]+\b",template.split('# 1 Introduction')[1].split('# 2 Related work')[0])),'body_with_tables':len(re.findall(r"\b[\w'-]+\b",template)),'equations':len(re.findall(r'\\begin\{equation\}',tex)),'word_math_objects':len(doc._element.xpath('.//m:oMath')),'tables':len(doc.tables)}
(OUT/'audit'/'ASSEMBLY_AUDIT.json').write_text(json.dumps(counts,indent=2),encoding='utf-8')
assert 180<=counts['abstract']<=250 and 800<=counts['introduction']<=1100
assert counts['equations']==12
print('ASSEMBLED',counts)
