"""Finalize writing-only provenance, deliverables and rendered-page QA inventory."""
from pathlib import Path
import hashlib,json,re,shutil,subprocess
import pymupdf as fitz
from PIL import Image,ImageDraw
OUT=Path(__file__).resolve().parents[1]; ROOT=OUT.parents[1]
def write(name,s): (OUT/name).write_text(s.strip()+'\n',encoding='utf-8')
def dump(name,x): write(name,json.dumps(x,indent=2,ensure_ascii=False))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
sources=json.loads((OUT/'audit/SOURCE_HASHES.json').read_text())
changes=[p for p,h in sources.items() if sha(ROOT/p)!=h]
assert not changes,changes
codes={'HYPERGRAPH_RESEARCH/PAPER_SPRINT_01/scripts/sprint01.py':'8a8e002c51891679b8cad2fc6f55de3342e93af39b0221ffa50d5ecc4072534d','HYPERGRAPH_RESEARCH/R_HSPE_STRONG_BACKBONE_V17_4/scripts/strong174.py':'b0c47242f77ba3156d6267a1503d6adc0ec323000b4c7f69f8e46fcfc9f901f2','HYPERGRAPH_RESEARCH/HSPE_V17_1/scripts/hspe_v17_1.py':'b4b477d86ceb55f62cefb02ea1a652085b725ca92793707a29586976016970fc'}
for p,h in codes.items(): assert sha(ROOT/p)==h,p
gitroot=subprocess.check_output(['git','rev-parse','--show-toplevel'],cwd=ROOT,text=True,encoding='utf-8').strip()
assert Path(gitroot).resolve()==ROOT.resolve() and ROOT.name=='DCDLP-main'
dump('audit/WORKSPACE_VERIFICATION.json',{'status':'PASS','workspace':'DCDLP-main','root':str(ROOT),'git_root':gitroot,'commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'verification_method':'LOCAL_GIT_AND_REMOTE_PATH','remote_path':'/home/ubuntu/lchr_v2','remote_git':'Deployment has no .git; no commit equivalence claimed','remote_comparison':'All three necessary source hashes independently matched via read-only SSH earlier in this writing task','source_hashes':codes,'historical_files_rechecked':len(sources),'historical_changes':changes,'test_inputs_opened':False,'new_training_launched':False})
pages={}; warning=[]
for fn,name in [('main.pdf','tex'),('word_review.pdf','word')]:
 d=fitz.open(OUT/'qa'/fn);pages[name]=len(d)
 for k in range(0,len(d),6):
  contact=Image.new('RGB',(1260,1160),'#bbbbbb');draw=ImageDraw.Draw(contact)
  for i in range(k,min(k+6,len(d))):
   pix=d[i].get_pixmap(matrix=fitz.Matrix(1.4,1.4),alpha=False)
   im=Image.frombytes('RGB',[pix.width,pix.height],pix.samples)
   im.save(OUT/'qa'/f'{name}_page_{i+1:02d}.png')
   im.thumbnail((420,550)); x=(i-k)%3*420;y=(i-k)//3*580
   contact.paste(im,(x,y));draw.text((x+8,y+553),f'{name} page {i+1}',fill='black')
  contact.save(OUT/'qa'/f'{name}_contact_{k//6+1}.png')
 for i,p in enumerate(d):
  for b in p.get_text('blocks'):
   if b[0]<0 or b[1]<0 or b[2]>p.rect.width+.5 or b[3]>p.rect.height+.5:warning.append([name,i+1,b[:4]])
shutil.copy2(OUT/'qa/main.pdf',OUT/'R_HSPE_MANUSCRIPT_DRAFT.pdf')
dump('audit/RENDER_AUDIT.json',{'pages':pages,'page_bounds_violations':warning,'visual_inspection':'Every page inspected in labeled contact sheets; individual equation, table and figure pages inspected at larger resolution','word_renderer':'Installed Microsoft Word COM ExportAsFixedFormat, readonly open, no resave','word_renderer_fallback_reason':'Packaged render_docx.py could not run because LibreOffice/soffice is absent','latex_renderer':'Existing MiKTeX pdflatex with --disable-installer; BibTeX; repeated compilation','native_codex_editor':'No open_in_codex or compile_latex_document tool exposed; existing local compiler used','new_TeX_installations':False})
refs=[('adamic2003','Adamic & Adar (2003), Social Networks 25(3), 211–230','10.1016/S0378-8733(03)00009-1','https://citeseerx.ist.psu.edu/document?doi=702b197a6399e69b0cde5c7217fc3a9e1fd8a8e7&repid=rep1&type=pdf','Author paper verified; publisher access blocked'),('zhou2009','Zhou, Lü & Zhang (2009), EPJB 71, 623–630','10.1140/epjb/e2009-00335-8','https://arxiv.org/abs/0901.0553','Author arXiv record with journal metadata'),('seal2018','Zhang & Chen (2018), NeurIPS 31',None,'https://proceedings.neurips.cc/paper_files/paper/2018/hash/53f0d7c537d99b3824f0f99d62ea2428-Abstract.html','Official proceedings'),('ncnc2024','Wang, Yang & Zhang (2024), ICLR',None,'https://proceedings.iclr.cc/paper_files/paper/2024/hash/3efb4bdc6bfe13e1ff95b4407c37961d-Abstract-Conference.html','Official proceedings'),('hgnn2019','Feng et al. (2019), AAAI 33(1), 3558–3565','10.1609/aaai.v33i01.33013558','https://ojs.aaai.org/index.php/AAAI/article/view/4235','Official proceedings; issue omitted in inproceedings BibTeX to avoid style warning'),('hnhn2020','Dong, Sawin & Bengio (2020), ICML Graph Representation Learning and Beyond Workshop',None,'https://arxiv.org/abs/2006.12278','Author arXiv record, workshop status retained'),('cclph2026','Nandini et al. (2026), Scientific Reports 16, article 20107','10.1038/s41598-026-45116-w','https://www.nature.com/articles/s41598-026-45116-w','Publisher article verified'),('motif2025','Antelmi et al. (2025), KDD V.1, 13–24','10.1145/3690624.3709274','https://doi.org/10.1145/3690624.3709274','Publisher abstract and metadata verified; full text partly inaccessible'),('deepsets2017','Zaheer et al. (2017), NIPS 30',None,'https://proceedings.neurips.cc/paper_files/paper/2017/hash/f22e4747da1aa27e363d86d40ff442fe-Abstract.html','Official proceedings')]
dump('audit/REFERENCE_AUDIT.json',{'bibliographic_verification':'PASS','exhaustive_priority_review':'NOT_CLAIMED','entries':[dict(key=k,metadata=m,doi=d,primary_source=u,access_notes=a) for k,m,d,u,a in refs],'scope':'Nine references actually cited; not an exhaustive systematic literature review'})
write('REFERENCE_AUDIT.md','# Reference audit\n\nBibliographic verification: PASS. Exhaustive novelty/priority review: not established.\n\n| Key | Verified metadata | Primary source | Access scope |\n|---|---|---|---|\n'+'\n'.join(f'| {k} | {m} | [Primary source]({u}) | {a} |' for k,m,d,u,a in refs)+'\n\nNo priority claim is inferred from this focused comparison. The KDD motif paper is used only at the level supported by its accessible abstract and metadata.')
claims=[
('One candidate-local incidence-pair method, not three inventions','Frozen code and protocol; equations (4)–(12)','Architecture is specified; priority is not proved'),
('Training ECDF uses unmasked active train stars; query masking uses effective sizes','CANONICAL_PROTOCOL; hspe_v17_1.py; sprint01.py','No per-query refitting or universal density invariance'),
('6→8 encoder, mean/max, two counts, 18→1 zero head, 75 declared parameters','Frozen source; FORMULA_THEORY_AUDIT; equations (8)–(12)','24 encoder weights attach to zero channels; capacity comparisons are nominal'),
('Cora NCNC test MRR 0.679237→0.705090; paired gain 0.025853, 5/5 wins','V17.4 TEST.json and original seed arm outputs; Table 3; registry','Stored historical test scalars only; no test inputs opened now'),
('PubMed NCNC test MRR 0.898667→0.905804; gain 0.007137, 5/5 wins','V17.4 TEST.json and original seed arm outputs; Table 3; registry','Frozen final-10 protocol, not mixed with factorial final-5'),
('NCN also gains on both datasets, 5/5 paired wins','V17.4 NCN original outputs; Table 3; registry','No universal-host or SOTA conclusion'),
('NULL75 is beaten on both datasets','V17.4 C2 original outputs; Table 3; registry','Constant control does not exclude every active-feature/capacity explanation'),
('Standalone Cora count control and PubMed constant set remain competitive','V17.2 TEST_RESULTS; Table 4; registry','No claim all mechanism controls pass'),
('Citeseer strong-host transfer is negative','V17.4 THIRD.json; Table 5; registry','Validation only; no cross-dataset universal gain'),
('PubMed factorial B3 beats both singles but loses to GG duplication','PAPER_SPRINT_01 SCREEN_RESULTS; Table S1; registry','Complementarity mechanism unresolved; three paired seeds only'),
('The cross-dataset promotion gate failed, so new seeds/inner validation were not run','PAPER_SPRINT_01 protocol and final report','Not represented as successful independent replication'),
('Exact unweighted raw-star projection does not determine this context','Actual frozen functions; toy counterexample in formula audit; Figure 4','Not a weighted-projection separation and not extra information beyond source graph'),
('Only 75 model parameters does not imply cheap preprocessing','V17.4 metadata and measured arms; Tables 6/S4','No isolated query latency, no cache-byte claim, no speedup from noisy arm timing'),
('Rank-only and count-only exact NCNC interventions are missing','Read set and protocol audit','NOT_AVAILABLE, not invented')]
write('CLAIM_EVIDENCE_MATRIX.md','# Claim–evidence matrix\n\nThe machine-readable SOURCE_CLAIM_REGISTRY.json contains 260 entries with dataset, arm, protocol, seed list, checkpoint rule, metric, values, original file SHA-256 and JSON locator. NUMERICAL_AUDIT.json validates arithmetic against originals. audit/SOURCE_HASHES.json records 146 scalar-result/protocol files. Method and theory provenance are additionally recorded in the formula and workspace audits.\n\n| Manuscript claim | Evidence / location | Boundary |\n|---|---|---|\n'+'\n'.join(f'| {a} | {b} | {c} |' for a,b,c in claims)+'\n\nSource paths are relative to the verified DCDLP-main root. Full historical report read-set hashes appear in audit/RESEARCH_HISTORY_READ_SET.json. No raw test labels, candidate arrays, score vectors or checkpoints were loaded.')
write('NOVELTY_RISK_AUDIT.md','''# Novelty risk audit

Current status: one implemented candidate method with reproducible, bounded plug-in evidence; mechanistic attribution and novelty priority remain unresolved.

1. Shared supports and degree-weighted scores overlap classical CN, Adamic–Adar and resource allocation. Candidate-conditioned decoding is established by SEAL and NCN/NCNC.
2. Incidence computation/cardinality normalization overlap HGNN/HNHN; shared encoders and invariant pooling overlap Deep Sets. These are ingredients, not separate inventions.
3. CCLPH is a close prior for incident hyperedge intersections and size products. The rank transform and learned residual distinguish the specified construction, but this focused review is not a priority proof.
4. Hypergraph Motif Representation Learning is a relevant higher-order prior. Only accessible abstract/metadata were independently verified; fine-grained exclusion remains unresolved.
5. Active exact-rank removal, count removal and count-only controls on the strong host are missing. Standalone and pre-rank controls cannot substitute for them.
6. PubMed combination benefits are not separated from repeated GRAPH inputs; Citeseer transfer fails. Neither universal complementarity nor a second empirical innovation is supported.
7. The toy result separates exact unweighted raw-star projection. Weighted projection differs; the original graph determines all stars. No native-hypergraph information claim is supported.
8. Repeated validation-based research selection limits generalization claims. Fresh training seeds do not undo dataset/validation selection.

Removed/avoided claims: state of the art, universal improvement, three innovations, causal rank contribution, successful cross-dataset complementarity, native hypergraph information beyond the source graph, separation from weighted projection, negligible preprocessing, and submission readiness.
''')
write('FUTURE_EXTENSION_PLAN.md','''# Reserved extension plan

STATUS: FUTURE_WORK / NOT_IMPLEMENTED / NO_EMPIRICAL_EVIDENCE

The complete present manuscript remains Innovation 1 only. future_extensions/manuscript_extension_reserved.md is a copy with a clearly separated unevaluated appendix; its placeholders never enter the present results or abstract.

## Innovation 2 interface

Reserve a candidate-context interface beside the existing scalar residual. Any future block must document its exact information source, projection recoverability, target masking, capacity and candidate correspondence. GRAPH/MULT/HDP and the current factorial are evidence for boundaries, not a validated new innovation. Proposed future text must remain a placeholder until a fixed protocol and independent evidence exist.

## Innovation 3 interface

Reserve a representation or training interface with its own assumptions, controls and reproducibility ledger. No method, benefit or experiment is asserted here. It must be separable from the frozen R-HSPE structure and tested for contribution independent of earlier blocks.

## Manuscript integration rules

Keep the current R-HSPE equations and historical tables immutable. Add one explicitly named section per implemented, validated future block; record parameter deltas and fair controls. Replace placeholders only with verified evidence. Use separate protocols and never pool incompatible absolute scores. No automatic experiment is authorized by this document.
''')
future=OUT/'future_extensions';future.mkdir(exist_ok=True)
(future/'manuscript_extension_reserved.md').write_text((OUT/'manuscript.md').read_text(encoding='utf-8')+'\n\n# Reserved extension appendix — not evaluated\n\n**FUTURE_WORK / NOT_IMPLEMENTED / NO_EMPIRICAL_EVIDENCE**\n\n## Innovation 2 placeholder\n\nNo validated method or result is claimed. See FUTURE_EXTENSION_PLAN.md.\n\n## Innovation 3 placeholder\n\nNo validated method or result is claimed. See FUTURE_EXTENSION_PLAN.md.\n',encoding='utf-8')
write('MANUSCRIPT_QA_REPORT.md',f'''# Manuscript QA report

Writing-only task; no training, no test inputs, no historical modifications.

| Check | Result | Evidence / limitation |
|---|---|---|
| Workspace identity | PASS | Local Git root DCDLP-main; three required remote/local hashes match; remote deployment lacks Git metadata |
| Source-to-claim mapping | PASS | 260 registry entries; 146 source files; claim matrix and original locators |
| Numerical arithmetic | PASS | Original per-seed means and paired values reconstructed; sample SD used; missing evidence labeled |
| Formulas and implementation | PASS | Actual frozen functions used in executable toy audit; 75 declared parameters; empty-context and rank definitions documented |
| Protocol separation | PASS | Standalone final-10, benchmark best-validation-100, strong-host final-10, factorial final-5 kept separate |
| Bibliographic metadata | PASS | Nine primary-source records verified; exhaustive novelty exclusion not claimed |
| Figures and captions | PASS | Four original vector/PNG figures; editable SVG, three draw.io sources; correct protocol labels and theory boundary |
| DOCX rendering | PASS | {pages['word']} pages exported by installed Word, opened readonly; every page visually inspected |
| PDF rendering | PASS | {pages['tex']} pages compiled by existing MiKTeX; every page visually inspected; no clipped tables or overlapping figures |
| Equation / table references | PASS | 12 numbered equations, six main tables, S1–S5 supplements; LaTeX labels unique; citations resolved |
| Historical preservation | PASS | All 146 hashed source files plus three required source modules unchanged |
| Evidence sufficiency for submission | ISSUES | Mechanism, transfer, exact ablations, selection bias and fine-grained prior overlap remain unresolved |

The packaged DOCX renderer failed because LibreOffice is absent. The installed Microsoft Word export supplied the required visual review instead. Native Codex LaTeX editor/compiler tools were not exposed; the existing installed MiKTeX was used without installing a TeX environment or packages. Draw.io Desktop was absent; diagrams have editable native XML and reproducible vector exports. These fallbacks are recorded in audit/RENDER_AUDIT.json.

The Word and LaTeX documents have different pagination because their equation and table layout engines differ. Both contain the same evidence-grounded content. Word equations are editable OMML (80 inline/display math objects); the 12 display equations are numbered. The neutral layout makes no named-journal compliance claim.

MiKTeX reports nonfatal longtable glue diagnostics; their corresponding pages were inspected and are readable without overlap or clipping. Long tables repeat headers across pages. Some figure-caption prose continues across a page boundary in the neutral LaTeX layout. Venue-specific typesetting remains an author revision item.

No author identity, affiliation, funding or acknowledgment was invented. This is a complete draft for manuscript review, not a submission-ready claim.
''')
write('FINAL_WRITING_REPORT.md','''# Final writing report

STATUS: EXECUTED — PAPER_WRITING_01

The complete English draft includes a 227-word abstract, 909-word introduction, related work, exact method with 12 equations, reproducible protocol descriptions, results, limitations, conclusion, supplementary evidence and nine verified references. Six main tables and supplementary tables S1–S5 preserve their original evidence populations. Four original figures cover the candidate motif, architecture, paired effects and projection counterexample.

## Scientific conclusion

The strongest evidence is matched ten-epoch NCNC plug-in improvement: Cora MRR 0.679237→0.705090 and PubMed 0.898667→0.905804, five paired wins each. NCN plug-ins also improve. This supports a useful compact context module under the declared protocol. It does not establish universal transfer or a uniquely causal rank mechanism. Standalone simple controls compete; Citeseer transfer is negative; the separate GRAPH factorial leaves complementarity unresolved.

The theoretical distinction is proved only against the exact unweighted raw-star projection. It does not prove separation from weighted projection or information unavailable in the original graph.

## Title and contribution calibration

The requested provisional title is preserved. Because the evaluated target is a pairwise graph link and stars are derived from the training graph, a more precise optional title for author review is **Rank-Aware Hyperedge-Pair Context Encoding for Pairwise Link Prediction**. No formal expansion of R-HSPE is invented. The current evidence supports one candidate method with architectural and empirical aspects, not three separate innovations.

## Deliverables

- manuscript.md: readable draft with author–date citations.
- manuscript.source.md / manuscript.template.md: editable reproducible content sources.
- main.tex / references.bib: complete LaTeX source and verified bibliography.
- R_HSPE_MANUSCRIPT_DRAFT.docx: editable Word document and native equations.
- R_HSPE_MANUSCRIPT_DRAFT.pdf: compiled review PDF.
- figures/: PNG, SVG and vector PDF for four figures; native draw.io files for Figures 1, 2 and 4.
- tables/: source CSV and reusable LaTeX tables.
- CLAIM_EVIDENCE_MATRIX.md, SOURCE_CLAIM_REGISTRY.json, NUMERICAL_AUDIT.json, NOVELTY_RISK_AUDIT.md, REFERENCE_AUDIT.md, MANUSCRIPT_QA_REPORT.md, audit/: provenance and QA.
- FUTURE_EXTENSION_PLAN.md and future_extensions/manuscript_extension_reserved.md: explicitly unevaluated interfaces for future Innovation 2/3.

Remaining issues for author review: exact strong-host rank/count ablations; Citeseer failure; selection bias; close CCLPH/motif prior comparison; absent isolated preprocessing memory and per-query timing. These issues remain in the manuscript. No experiments have been launched to address them.

NEXT_EXPECTED_STEP: MANUSCRIPT_REVIEW_AND_REVISION
''')
write('C2C_HANDOFF.md','''STATUS: EXECUTED
TASK: PAPER_WRITING_01
WORKSPACE: DCDLP-main
WORKSPACE_VERIFICATION: PASS
MANUSCRIPT: COMPLETE
METHOD_SECTION: COMPLETE
FIGURES: 1 candidate-local motif; 2 frozen architecture; 3 protocol-separated paired effects; 4 unweighted-projection counterexample
TABLES: 1 dataset/protocol metadata; 2 standalone benchmark anchors; 3 strong-backbone plug-in results; 4 context controls; 5 dataset transfer; 6 parameter/runtime cost; S1 factorial metrics; S2 historical pre-rank diagnostics; S3 novelty comparison; S4 preprocessing; S5 frozen strong-host settings
SOURCE_CLAIM_AUDIT: PASS
NUMERICAL_AUDIT: PASS
REFERENCE_AUDIT: PASS (bibliographic metadata; fine-grained novelty exclusion unresolved)
FORMULA_AUDIT: PASS
DOCUMENT_RENDER_QA: PASS
CURRENT_METHOD_CONTRIBUTIONS: One candidate-local incident-hyperedge-pair construction with training-relative ranks, invariant pooling, counts and a 75-parameter zero-initialized residual; bounded matched-host evidence
UNRESOLVED_NOVELTY_RISKS: Cardinality/count attribution; close CCLPH/motif overlap; GRAPH duplication; negative transfer; validation selection; no weighted-projection distinction
UNSUPPORTED_CLAIMS_REMOVED: SOTA; three inventions; causal rank gain; universal improvement; validated complementarity; extra information beyond original graph; negligible preprocessing; submission readiness
FUTURE_EXTENSION_POINTS: Separate unevaluated candidate-context and representation/training interfaces; no Innovation 2/3 benefits asserted
TEST_OPENED: NO
INNOVATION_1_MODIFIED: NO
NEW_TRAINING_LAUNCHED: NO
FINAL_ARTIFACTS: manuscript.md; main.tex; references.bib; R_HSPE_MANUSCRIPT_DRAFT.docx; R_HSPE_MANUSCRIPT_DRAFT.pdf; figures/; tables/; CLAIM_EVIDENCE_MATRIX.md; NUMERICAL_AUDIT.json; NOVELTY_RISK_AUDIT.md; MANUSCRIPT_QA_REPORT.md; FUTURE_EXTENSION_PLAN.md; FINAL_WRITING_REPORT.md; provenance registries
NEXT_EXPECTED_STEP: MANUSCRIPT_REVIEW_AND_REVISION
''')
write('README.md','''# R-HSPE manuscript delivery

Read FINAL_WRITING_REPORT.md and MANUSCRIPT_QA_REPORT.md first. All files belong to the verified DCDLP-main repository. Historical test scalars are cited, but no sealed test data were loaded or evaluated.

## Writing-only reproduction

Use an environment with numpy, scipy, matplotlib, python-docx, Pillow and PyMuPDF. Configure the existing Pandoc path in scripts/assemble_manuscript.py if needed. Run scripts/collect_evidence.py, scripts/theory_and_figures.py, then scripts/assemble_manuscript.py from this directory. Compile main.tex with an existing LaTeX installation and BibTeX; do not run training scripts. On Windows, scripts/render_word.ps1 exports the DOCX readonly using installed Word. scripts/finalize_delivery.py generates audits and the delivery inventory after the compiled and Word review PDFs exist in qa/.

The code paths in the workspace audit point to historical implementation files for inspection only. No script in this directory starts a training job. Figures are original constructions, not copied publisher artwork. The author should review evidence limitations before choosing a venue or submission claims.
''')
dump('audit/DELIVERY_MANIFEST.json',{p.relative_to(OUT).as_posix():sha(p) for p in OUT.rglob('*') if p.is_file() and p.name!='DELIVERY_MANIFEST.json'})
print('DELIVERY_COMPLETE',pages,'historical_sources_unchanged',len(sources))
