"""Close reviewer concerns using frozen reports, one new cell and read-only audits."""
from pathlib import Path
import json,csv,re,shutil,hashlib,itertools,statistics
import numpy as np

HERE=Path(__file__).resolve().parent;BASE=HERE.parent;P=HERE/'paper_v4_5'
OLD=BASE/'10_BUDDY论文修订V4_4/manuscript';E=HERE/'experiment';R=E/'reports';RAW=E/'raw_and_code'
P.mkdir(exist_ok=True)
for sub in ('figures','tables'):
    for f in (OLD/sub).rglob('*'):
        if f.is_file():
            q=P/f.relative_to(OLD);q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(str(f),str(q))
for name in ('build_pdf.py','layout.tex','references.bib'):shutil.copy2(str(OLD/name),str(P/name))
pdfcode=(P/'build_pdf.py').read_text(encoding='utf8')
extra=r"""
text=text.replace(r'\addcontentsline{toc}{section}{References}',r'\addcontentsline{toc}{section}{References}'+'\n'+r'\small\setlength{\parskip}{3pt}',1)
"""
pdfcode=pdfcode.replace("text=(HERE/'main.tex').read_text(encoding='utf8')","text=(HERE/'main.tex').read_text(encoding='utf8')"+extra)
(P/'build_pdf.py').write_text(pdfcode,encoding='utf8')
def read(p):return json.loads(p.read_text(encoding='utf8'))
def export(p,rows):
    with p.open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
d=read(R/'RESULTS.json');timing=read(R/'ISOLATED_VALIDATION_TIMING.json')['records'];audit=read(R/'CANDIDATE_AND_CACHE_AUDIT.json')['datasets'];replay=read(R/'VALIDATION_GENERATOR_REPLAY.json')
assert len(d['records'])==120 and sum(x['new_fit'] for x in d['records'])==30
assert all(v['exact_array_match'] for v in replay['datasets'].values())
signs=np.array(list(itertools.product((-1,1),repeat=10)));maxerr=0.;raws={}
for p in (RAW/'training').glob('*/seed_*/*/result.json'):
    r=read(p);assert r['state']=='COMPLETE' and r['all20_trace_match'] and not r['test_accessed']
    raws[r['dataset'],r['seed']]=r
    with np.load(p.parent/'validation_epoch20.npz') as z:ps=z['positive'];ns=z['negative']
    rank=1+.5*((ns>=ps[:,None]).sum(1)+(ns>ps[:,None]).sum(1));m=float(np.mean(1/rank));maxerr=max(maxerr,abs(m-r['validation']['mrr']))
    assert abs(m-r['validation']['mrr'])<1e-12
assert len(raws)==30
for q in d['primary']:
    x=np.array(q['per_seed']);p=float(np.mean(np.abs(signs.dot(x)/10)>=abs(x.mean())-1e-15));assert abs(p-q['p'])<1e-12
mean=lambda ds,cell,m:float(np.mean([v[m] for v in d['records'] if v['dataset']==ds and v['cell']==cell]))
sd=lambda ds,cell,m:float(np.std([v[m] for v in d['records'] if v['dataset']==ds and v['cell']==cell],ddof=1))
joint=['| Dataset | A R/routed | B count/routed | C R/fixed | D count/fixed | A−D | Wins | Holm p |','| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
for q in d['primary']:
    ds=q['dataset'];joint.append('| '+ds+' | '+' | '.join(f"{mean(ds,k,'mrr'):.6f}" for k in 'ABCD')+f" | {q['mean']:+.6f} | {q['wins']}/10 | {q['holm_p']:.6f} |")
joint='\n'.join(joint)
latency=['| Dataset | A R/routed (s) | B count/routed (s) | C R/fixed (s) | D count/fixed (s) | D reduction vs A |','| --- | ---: | ---: | ---: | ---: | ---: |']
for ds in ('cora','pubmed','citeseer'):
    vals=[next(v['median_seconds'] for v in timing if v['dataset']==ds and v['cell']==k) for k in 'ABCD']
    latency.append('| '+ds+' | '+' | '.join(f'{v:.6f}' for v in vals)+f' | {(1-vals[3]/vals[0])*100:.1f}% |')
latency='\n'.join(latency)
text=(OLD/'manuscript.md').read_text(encoding='utf8')
text=text.replace('existing publication splits of the citation benchmarks [@planetoid2016].','fixed historical project edge splits on the Planetoid citation graphs [@planetoid2016].',1)
text=text.replace('## 5.2. Models and matched controls','''The historical split entry point loads the standard seed-0 prepared artifact. Its source uses an undirected RandomLinkSplit with validation/test fractions 0.05/0.10; the exact frozen prepared arrays, including the historical CiteSeer selection, define this study. These are project link partitions, not the Planetoid node-classification splits. The validation-candidate generator has been recovered and replayed exactly on all three datasets. It draws a global pool of 20Q distinct unordered non-self pairs uniformly from the training-edge complement with seed 72200, then uses seed 72201 to assign that pool without replacement to Q groups of 20. A query's own positive is explicitly excluded by a reserve-pool rule (seed 72202); no replacement is required in the frozen arrays. These negatives are arbitrary node pairs, not endpoint-corruption candidates.

The validation generator does not exclude other heldout positive identities. A read-only audit finds 0/2/1 negative occurrences overlapping other validation positives on Cora/PubMed/CiteSeer, out of 5,260/44,320/4,540 occurrences. There are no training-edge intersections, self-loops, own-query positives, within-query duplicates, repeated negative pairs across validation queries, or repeated groups. The fixed primary scores and candidates are unchanged. Supplementary Table S7 reports a post hoc sensitivity calculation from stored scores after omitting only these known collisions. The historical test construction separately excludes all known positives, as specified in its frozen protocol; the current audit does not reopen test arrays or assert a newly replayed test generator. Candidate labels used during historical benchmark construction are distinct from label use in model training and scoring.

Thirty further validation-only trajectories complete the joint simplification cell, count encoding plus fixed fusion. The other three cells reuse 90 existing20-epoch trajectories. The new study uses the same initialization, occurrence normalizers,20-epoch negative schedules and final-checkpoint rule; per-epoch negative, permutation and CPU/CUDA RNG hashes match the count-routed reference for all20 epochs. It raises the documented training count to1,080, without adding test scores.

## 5.2. Models and matched controls''',1)
text=text.replace('These seeds vary optimization on fixed graphs and splits.','The separate Holm families control multiplicity only within their declared batches. They do not provide study-wide error control over the full development history or turn reused test data into a fresh confirmation.\n\nThese seeds vary optimization on fixed graphs and splits.',1)
text=text.replace('## 5.4. Efficiency and integrity','The joint-simplification primary family contains full minus count-plus-fixed validation MRR on the three datasets, with Holm correction across these three tests. Encoding/fusion marginal differences and A−B−C+D interaction are descriptive paired analyses. No application equivalence margin is declared; non-significance is not equivalence.\n\n## 5.4. Efficiency and integrity',1)
text=re.sub(r',?\s*(?:with\s+)?(?:a\s+)?(?:descriptive\s+)?binomial p\s*=\s*0\.033', '',text)
text=text.replace('queries share the 20 negatives','methods share the 20 negatives assigned to each query')
text=text.replace("The test labels are used only in the metric step; the scores use the training adjacency only.","During scoring, labels are used only for metrics and scores use the training adjacency. The historical construction of the test candidate set excluded all known positive edges.")
text=text.replace("This is validation-only and uses the same fixed candidate pool.","The numbers in this paragraph refer specifically to the validation table; corresponding test comparisons were reported separately. Both use the existing candidate population.")
text=text.replace("when the router's 83-parameter capacity is matched","when the router's declared parameter count is retained")
new='''## 7.6. Joint encoding and fusion simplification

The individual substitutions leave a missing practical comparison. We therefore complete the2×2 design with cell D, count encoding plus fixed1/3 fusion, while retaining the frozen GRAPH/PBD experts and context head. Cell A uses R-HSPE and routing, B uses counts and routing, and C uses R-HSPE and fixed fusion. Only D is newly trained. Its258 added parameters match C, versus341 for A/B; these declared counts do not imply equal effective function classes between R-HSPE and the count MLP.

**Table JOINT. Joint-simplification validation MRR at20 epochs, ten paired seeds. Only D is new. Holm adjustment covers the three A−D tests.**

JOINT_TABLE

The complete model exceeds the jointly simplified cell by0.002108 on Cora (6/10 positive seed differences, Holm0.582031),0.002584 on PubMed and0.007708 on CiteSeer (9/10 each, Holm0.029297). This supports retaining the full combination over this specific joint replacement on the latter two graphs under the fixed validation protocol. It does not establish that the full token representation and candidate-dependent routing are independently necessary. The descriptive interaction A−B−C+D is0.005932,0.000177 and0.001108; its paired95% intervals include zero on all three graphs. The earlier count-routed and shuffled/global-routing controls remain relevant adverse evidence. Figure8 shows the four-cell performance and cached-latency tradeoff; there is no new test evaluation or test-based replacement of the frozen method.

![Encoding-by-fusion factorial and cached validation cost. Top panels show mean MRR and sample SD across all ten seeds. Bottom panels combine those means with isolated seed-0 latency, one warmup and five trials. A/B/C are reused trajectories, D is newly trained; no test scores enter these panels.](figures/png/Figure8.png)

'''.replace('JOINT_TABLE',joint)
text=text.replace('# 8. Efficiency',new+'# 8. Efficiency',1)
cost='''## 8.1. Cost of the structural choices

The small33-parameter semantic increment should not be confused with the cost of the full structural system. In the existing isolated five-epoch measurements, full versus NCNC validation latency increases by approximately36.6%,41.3% and42.2%, whereas adding the semantic head to DSR accounts for2.3%–5.1%. We additionally measure the four20-epoch cells in isolation using seed0, one warmup and five repeated validation trials, verifying that loaded checkpoint metrics match their saved results.

**Table LATENCY. Isolated cached validation latency for the four20-epoch cells. Values are medians over five trials, not averages across optimization seeds. Preprocessing and initialization are excluded.**

LATENCY_TABLE

The joint replacement reduces cached inference time by about10.4%–11.2% in this implementation, while the PubMed/CiteSeer MRR differences favor the full model. The prototype reuses the legacy caches, including dormant token arrays, so these timings do not demonstrate end-to-end preprocessing savings. Physical compressed train/validation feature-cache sizes and available construction times are reported in Supplementary Table S8. Shared R/GRAPH storage cannot be uniquely assigned to one expert, and some historical preprocessing times were not recorded. Neither missing measurements nor concurrent training times are substituted for those quantities.

'''.replace('LATENCY_TABLE',latency)
text=text.replace('# 9. Discussion and limitations',cost+'# 9. Discussion and limitations',1)
claims='''**Table CLAIMS. Contribution boundaries and direct evidence.**

| Component | Specified design | Direct evidence | Conclusion not established |
| --- | --- | --- | --- |
| R-HSPE | Candidate-local size-rank pair multiset and pooled residual | Graph reconstruction and matched-statistic descriptor examples; explicit count controls | Stable token-level predictive advantage beyond counts |
| DSR | Shared-host fusion of three prescribed structural experts | Package gain and joint-simplification comparison; fixed/global/shuffle controls retained | Candidate correspondence is the unique cause of gain |
| Context contrast |33-parameter cross-minus-self neighborhood correction | Matched semantic-head contrasts at5/20 epochs and NCN validation transfer | Priority for general contrastive or bilinear operations |

'''
text=text.replace('**Information and novelty boundary.**',claims+'**Information and novelty boundary.**',1)
text=text.replace('**Budget dependence.**','**Joint simplification.** Simultaneously replacing the detailed encoder and router lowers validation MRR on PubMed and CiteSeer, while Cora remains unresolved. This is evidence about one combined practical alternative. It does not overturn the competitive count-routed model or prove a routing-specific mechanism. The information content of the raw-star construction is characterized in Appendix E.\n\n**Budget dependence.**',1)
text=text.replace('The added BUDDY comparison favors','The new validation-only factorial favors the full model over count-plus-fixed fusion on PubMed and CiteSeer, with lower cached cost for the simplified alternative. This result concerns the combined replacement, not independent token or routing necessity. The added BUDDY comparison favors',1)
defs='''The historical intervention identifiers are defined below. R2 and R5 execute the same no-count path and are not independent evidence. Every row belongs to the pre-context validation protocol.

| Identifier | Frozen intervention |
| --- | --- |
| R0 | Original R-HSPE |
| R1 | Set all rank-descriptor coordinates to zero, retaining token multiplicity and T/S |
| R2 / R5 | Zero explicit log token-count and support-count channels |
| R3 | Copy mean pool into both pool positions |
| R4 | Copy max pool into both pool positions |
| R6 | Deduplicate rank descriptors within each candidate; use unique-token count, retain support S |
| R7 | Move rank-token multisets within matched T/S strata, retaining candidate count channels |
| R8 | Constant all-one six-vector embedding and constant count channels, preserving nominal interface |

'''
text=text.replace('# Appendix B. Historical R-HSPE component ablations','# Appendix B. Historical R-HSPE component ablations\n\n'+defs,1)
appendix=r'''# Appendix E. Information retained by the raw-star representation

Let A be the undirected training adjacency after candidate-target deletion. With one raw star per active center, its incidence is the non-isolated-column restriction of H=I+A. For distinct vertices x,w,
$$
m(x,w)=(HH^\top)_{xw}=2A_{xw}+(A^2)_{xw}.
$$
Removing isolated-center singleton columns affects only diagonal terms. For candidate(u,v), the support and token counts are
$$
S=|\{w\ne u,v:m(u,w)>0,\ m(v,w)>0\}|,\qquad
T=\sum_{w\ne u,v}m(u,w)m(v,w).
$$
Thus S is the common-neighbor count in the binary raw-star projection, already represented by the GRAPH expert, while T weights these supports by incident-star multiplicities. Effective star sizes and their ranks are also determined by the original graph and the training-only CDF. The raw-star encoder introduces a representation bias, not independent native hypergraph observations.

The token descriptors can nevertheless distinguish some pairs that share selected scalar summaries. A retained Cora example has pairs(5,246) and(246,1355) with identical S=T=1, endpoint-degree summaries, CN/AA/RA and P3, but respective rank descriptors approximately(1.758691,0.241309,0.758691) and(1.960736,0.039264,0.960736). An allowed encoder row selecting the nonnegative first coordinate, followed by a mean-pool readout, distinguishes these descriptors. This is an existence statement about the representation class, not a trained-model improvement or a proof of distinction from the complete original graph or all path statistics.

If every token in two candidates has the same rank-pair descriptor and the candidates have the same T/S, shared encoding and mean/max pooling return the same representation. In particular, equal-rank regimes can collapse the extra detail to the explicit count channels. Permuting token order is invariant in the mathematical definition. Existing reconstruction audits and descriptor counterexamples support these boundaries; the count-replacement experiments determine the separate question of predictive utility.

# Appendix F. Candidate and resource audit

## Supplementary Table S7. Validation-candidate integrity and post hoc sensitivity

The recovered seed72200/72201 generator reproduces all frozen validation negatives exactly. Each dataset has zero training-positive intersections, self-loops, own-query collisions and within-query duplicate negative pairs. Other-validation-positive overlaps are0/2/1 for Cora/PubMed/CiteSeer. The diagnostic below drops only these known overlaps from the stored score arrays, without changing any primary record or rerunning a model. It changes the affected query populations to19 negatives and is not a replacement benchmark or an additional significance claim.

| Dataset | Original full−D_COS | Diagnostic full−D_COS | Original full−COUNT | Diagnostic full−COUNT |
| --- | ---: | ---: | ---: | ---: |
| Cora |0.013159|0.013159|0.003163|0.003163|
| PubMed |0.005235|0.005257|0.000461|0.000484|
| CiteSeer |0.011337|0.012218|0.000054|0.000274|

## Supplementary Table S8. Physical compressed train/validation feature caches

Sizes include the frozen candidate population across optimizer seeds and exclude test caches, schedules, raw attributes and checkpoints. They are physical implementation sizes, not minimum sufficient storage. NR denotes a historical construction time not recorded in the located metadata.

| Dataset | R/GRAPH(MiB) | PBD(MiB) | Router(MiB) | Semantic(MiB) | PBD time(s) | Semantic time(s) | R/GRAPH time |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
'''
for ds in ('cora','pubmed','citeseer'):
    a=audit[ds]['caches'];appendix+='| '+ds+' | '+' | '.join(f"{a[k]['bytes']/2**20:.3f}" for k in ('R_GRAPH_shared','PBD','router','semantic'))+f" | {a['PBD']['recorded_timing']['seconds']:.3f} | {a['semantic']['recorded_timing']['seconds']:.3f} | NR |\n"
allmetrics=['## Supplementary Table S6. Complete factorial validation metrics','',
    'Mean and sample SD across all ten seeds; cells A/B/C are reused, cell D is new. CE is lower-is-better.','',
    '| Dataset | Cell | MRR | CE | Hits@10 | Hits@20 | AUC | AP |','| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |']
for ds in ('cora','pubmed','citeseer'):
    for cell in 'ABCD':allmetrics.append('| '+ds+' | '+cell+' | '+' | '.join(f'{mean(ds,cell,m):.6f} ± {sd(ds,cell,m):.6f}' for m in ('mrr','ce','hits10','hits20','auc','ap'))+' |')
appendix=appendix.replace('# Appendix F. Candidate and resource audit','\\clearpage\n\n# Appendix F. Candidate and resource audit\n\n'+'\n'.join(allmetrics)+'\n')
sensitivity=read(R/'VALIDATION_COLLISION_SENSITIVITY.json')['datasets']
extra=['','The same sensitivity check for the newly completed factorial retains the primary A−D direction on every dataset. These are descriptive recalculations, without a new significance test.','',
       '| Dataset | Original A−D | Diagnostic A−D |','| --- | ---: | ---: |']
for ds in ('cora','pubmed','citeseer'):
    v=sensitivity[ds]['full_minus_control']['COUNT_FIXED_CONTEXT'];extra.append(f"| {ds} | {v['original']:.6f} | {v['diagnostic']:.6f} |")
appendix=appendix.replace('## Supplementary Table S8.','\n'.join(extra)+'\n\n## Supplementary Table S8.',1)
appendix+=r'''

\clearpage

## Supplementary Table S9. Scope relative to close methodological precedents

| Prior principle | Shared ingredient | Specified implementation here | Claim boundary |
| --- | --- | --- | --- |
| Deep Sets [@deepsets2017] | Shared token maps and invariant pooling | Candidate-local size-rank hyperedge pairs, mean/max summaries and count channels | General set encoding and pooling are established principles |
| Hypergraph networks [@hgnn2019; @hnhn2020] | Incidence-derived representations | Stars derived from the observed graph, used at the candidate residual interface | No independent native hypergraph observations are introduced |
| Link-MoE [@linkmoe2024] | Pair-conditioned expert mixing | Three prescribed residuals over a shared NCNC host, joint training and zero-output initialization | Generic candidate-adaptive mixtures are prior work; routing-specific gain remains unresolved |
| Feature heterophily [@heterophily2024] | Distinguishing ego and neighbor information | Normalized cross-minus-self affinity plus cosine in a33-parameter head | No priority claim for neighborhood aggregation or bilinear comparison |
| LPFormer [@lpformer2024] | Candidate-dependent pair representation | Explicit structural summaries and an additive semantic correction | External comparison uses different architectures and training conventions |

These are concrete design differences, not evidence that general principles are newly invented or that all nearest alternatives are exhausted. Performance and mechanism claims are evaluated separately.
'''
text=text.replace('# References',appendix+'\n# References',1)
for old,new in [('fixed20','fixed 20'),('at20','at 20'),('all20','all 20'),('by0.','by 0.'),('and0.','and 0.'),('three20-epoch','three 20-epoch'),('four20-epoch','four 20-epoch'),('count to1,080','count to 1,080'),('seed0','seed 0'),('seed72200','seed 72200'),('Holm0.','Holm 0.'),('),0.', '), 0.'),('is0.','is 0.'),('paired95%','paired 95%'),('Figure8','Figure 8'),('the2×2','the 2×2'),('fixed1/3','fixed 1/3'),('Its258','Its 258'),('versus341','versus 341'),('small33','small 33'),('approximately36.6%','approximately 36.6%'),(',41.3%',', 41.3%'),('and42.2%','and 42.2%'),('for2.3%','for 2.3%'),('about10.4%','about 10.4%'),('are0/2/1','are 0/2/1')]:text=text.replace(old,new)
text=text.replace('figures/png/Figure 8.png','figures/png/Figure8.png')
labels=re.findall(r'\*\*Table (\d+|JOINT|LATENCY|CLAIMS)\.',text);mapping={old:str(i+1) for i,old in enumerate(labels)}
assert len(labels)==19
text=re.sub(r'\bTable (\d+|JOINT|LATENCY|CLAIMS)(?![\da-z])',lambda m:'Table '+mapping[m.group(1)],text)
(HERE/'TABLE_NUMBER_MAP.json').write_text(json.dumps(mapping,indent=2),encoding='utf8')
(P/'manuscript.md').write_text(text,encoding='utf8')
for name in ('RESULTS.json','ALL_PER_SEED_VALIDATION.csv','ISOLATED_VALIDATION_TIMING.json','CANDIDATE_AND_CACHE_AUDIT.json','VALIDATION_GENERATOR_REPLAY.json','VALIDATION_COLLISION_SENSITIVITY.json'):shutil.copy2(str(R/name),str(P/'tables'/('review_source_'+name)))
for m in re.finditer(r'\*\*Table (\d+)\.[^\n]*\*\*\s*\n\n((?:\|[^\n]*\n)+)',text):
    q=P/'tables'/('V45_Table'+m.group(1).zfill(2));q.with_suffix('.md').write_text(m.group(0)+'\n',encoding='utf8')
    rr=[[x.strip() for x in line.strip().strip('|').split('|')] for line in m.group(2).strip().splitlines()]
    with q.with_suffix('.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.writer(f);w.writerow(rr[0]);w.writerows(rr[2:])
(HERE/'EXPERIMENT_QA.json').write_text(json.dumps(dict(new_fits=30,reused_cells=90,all20_stochastic_trace_matches=True,validation_score_mrr_max_deviation=maxerr,new_test_accessed=False,generator_replay_exact=all(v['exact_array_match'] for v in replay['datasets'].values()),validation_overlap_counts=[0,2,1],reviews_frozen=3,main_tables=19),indent=2),encoding='utf8')
print(json.dumps(dict(main_tables=19,new_fits=30,primary=d['primary'],timing_cells=len(timing)),ensure_ascii=False))
