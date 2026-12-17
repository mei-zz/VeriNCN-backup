import csv, hashlib, json, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'PAPER_PREP' / 'V3_REVIEWER_AUDIT'
TASK = ROOT / 'result' / 'PAPER_FINAL_EXPERIMENTS'
V3 = ROOT / 'PAPER_PREP' / 'SUBMISSION_DRAFT_V3'
STATS = json.loads((OUT / 'STATISTICAL_REVIEW.json').read_text(encoding='utf-8'))
D7 = json.loads((OUT / 'D7_ARTIFACT_AUDIT.json').read_text(encoding='utf-8'))

def read_csv(path):
    with path.open(newline='', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()

def write(name, body):
    (OUT / name).write_text(body.strip() + '\n', encoding='utf-8')

def fnum(x, n=6):
    return ('%.*f' % (n, float(x)))

def git(*args):
    return subprocess.check_output(['git', '-C', str(ROOT)] + list(args), universal_newlines=True, encoding='utf-8', errors='replace').strip()

lock = TASK / '00_FREEZE' / 'FINAL_PROTOCOL_LOCK.md'
run32 = ROOT / 'HYPERGRAPH_RESEARCH' / 'DSR_V32' / 'scripts' / 'run32.py'
campaign = ROOT / 'HYPERGRAPH_RESEARCH' / 'PAPER_FINAL_EXPERIMENTS' / 'scripts' / 'campaign.py'
tables = {r['output']: r for r in STATS['v3_provenance_checks']}
con = {(r['dataset'], r['contrast']): r for r in STATS['confirmatory_mrr']}

write('SOURCE_VERIFICATION.md', f"""
# Source and workspace verification

## Identity

- workspace: DCDLP-main
- verification route: local Git root, project layout, and configured remote. The workspace_info tool is not available in this session; no connector was changed.
- project root: {ROOT}
- Git root: {git('rev-parse', '--show-toplevel')}
- HEAD at audit: {git('rev-parse', 'HEAD')}
- origin: {git('remote', 'get-url', 'origin')}
- project evidence: Python research code, frozen R-HSPE/DSR modules, experiment ledgers, final result bundle, manuscript V3, and its figure/table provenance are present at this root.

The identity gate passes. The checked-out tree already contained unrelated modifications and untracked experiment artifacts before this audit. This audit's writes are confined to PAPER_PREP/V3_REVIEWER_AUDIT/. No existing result, model, or manuscript file was changed.

## Frozen implementation and protocol fingerprints

| Item | SHA-256 | Check |
|---|---|---|
| Frozen DSR V32 source, HYPERGRAPH_RESEARCH/DSR_V32/scripts/run32.py | {sha(run32)} | Matches the SHA recorded in the final validation artifacts |
| Final campaign wrapper, HYPERGRAPH_RESEARCH/PAPER_FINAL_EXPERIMENTS/scripts/campaign.py | {sha(campaign)} | Matches campaign_source_sha256 in all inspected D2/D7 result records |
| Final protocol lock, result/PAPER_FINAL_EXPERIMENTS/00_FREEZE/FINAL_PROTOCOL_LOCK.md | {sha(lock)} | Source of the test and ablation protocol |

The DSR V32 fingerprint is also present in the D7 artifact audit: {D7['frozen_v32_sha256_actual']}. The wrapper fingerprint is {D7['campaign_source_sha256']}; both are cross-checked against result metadata.

## Main manuscript table provenance

All eight CSV hashes listed in SUBMISSION_DRAFT_V3/tables/PROVENANCE.md match their frozen source files, and each V3 CSV is byte-identical to its declared frozen source. The main-table recomputation also matches every frozen mean, sample SD, and V3-reported main-table value exactly at stored precision. See STATISTICAL_REVIEW.json for per-field checks.

## Scope and access record

- New training: NO.
- Test reevaluation/model forward pass: NO.
- The statistical recomputation reads only the already stored per-seed metrics CSV and paired contrast CSV required by this audit. It does not load or score raw test candidates.
- The D7 audit reads only FINAL-phase validation result JSON, validation score arrays, router arrays, and checkpoints for B6/B10. It never reads test_scores/*.npz.
- Model definitions, frozen experiment artifacts, V1/V2/V3 manuscripts, and prior result bundles were not modified.

## Reproducible audit scripts

- scripts/recompute_statistics.py: recomputes the locked main-test statistics from frozen CSV records.
- scripts/audit_d7_records.py: compares all 30 stored final-validation B6/B10 pairs and source dispatch.
- scripts/build_reports.py: assembles this report package from the audit outputs and frozen tables.
""")

d7_src = D7['source_dispatch_evidence']
rep = D7['representative_pair']
write('DSR_D7_ROOT_CAUSE_AUDIT.md', f"""
# DSR D7 root-cause audit

## Finding

**D7_STATUS: IMPLEMENTATION_DEFECT**

The final campaign did not supply constant router context to the arm reported as D7. The D7 label maps to arm A10/B10, but the wrapper's monkey-patched DSR.alpha checks only whether CURRENT_VARIANT is exactly the string D7 before creating a zero tensor. The final campaign worker sets CURRENT_VARIANT to the requested final variant label, which the frozen protocol names B10. The B10 execution therefore skips the zero-context branch and indexes the learned candidate-specific context. This is a dispatch mismatch between the protocol's arm alias and the wrapper condition, not an inference from matching rounded means.

## Code path evidence

1. The final lock defines B10=A10 as the constant-router-context arm and D7=B10.
2. campaign.py maps D7 to A10 in variant_arm, and its worker sets CURRENT_VARIANT=variant before invoking the arm.
3. The wrapper replacement for DSR.alpha uses if variant == 'D7' for the zero context. For B10 it instead executes the context lookup and calls the learned router.
4. run32.py by itself has the intended A10 special case in DSR.alpha. That does not rescue the final run because the campaign wrapper replaces DSR.alpha and does not delegate to the original implementation.
5. The exact source fingerprints recorded by result artifacts match the local frozen run32.py and campaign.py. The defect is present in the recorded final runner, not inferred from an unknown binary or unverified source version.

Relevant source locations: result/PAPER_FINAL_EXPERIMENTS/00_FREEZE/FINAL_PROTOCOL_LOCK.md (B10/A10 and D7 alias); HYPERGRAPH_RESEARCH/PAPER_FINAL_EXPERIMENTS/scripts/campaign.py (patched alpha, variant_arm, and worker); HYPERGRAPH_RESEARCH/DSR_V32/scripts/run32.py (standalone A10 implementation).

## Existing artifacts: full-precision and tensor-level comparison

The read-only audit compared 30 paired jobs: Cora, PubMed, and CiteSeer; seeds 0–9; final-validation phase only.

| Evidence | Exact result |
|---|---:|
| Per-seed metric records with identical MRR, CE, Hits@10, Hits@20, AUC, AP | {D7['exact_counts']['metrics']}/30 |
| Validation score array pairs equal element by element | {D7['exact_counts']['validation_arrays']}/30 |
| Router alpha array pairs equal element by element | {D7['exact_counts']['router_arrays']}/30 |
| Epoch loss vectors equal | {D7['exact_counts']['loss_vectors']}/30 |
| Per-epoch RNG, negative-sample, and permutation trace equal | {D7['exact_counts']['traces']}/30 |
| Checkpoint tensor state dicts bitwise equal | {D7['exact_counts']['tensor_state_dicts']}/30 |
| Checkpoint files have different SHA-256 | {D7['n_paired_runs']}/30 |
| Dataset, seed, source, candidate input hashes, initial host state, and expert-slot hashes match | {D7['exact_counts']['config_inputs']}/30 |

For Cora seed 0, the validation score file SHA is {rep['validation_arrays_sha256_a']} in both arms; the router-array SHA is {rep['router_arrays_sha256_a']} in both arms. The checkpoint file hashes differ ({rep['checkpoint_sha256_a']} for B6 and {rep['checkpoint_sha256_b']} for B10), while every tensor in model and predictor state dictionaries is bitwise equal. The only differing checkpoint scalar metadata field is the arm label, A6 versus A10. The distinct result/checkpoint files are separately stored and list their own variant, seed, input hashes, and source hashes; this is not a result-path alias or an accidental CSV duplication.

The exact campaign fingerprint in the records is {D7['campaign_hash_recorded']}; the frozen V32 source fingerprint is {D7['v32_source_sha256_recorded']}. The D7 audit did not inspect or load raw test score artifacts.

The accompanying D7_ARTIFACT_AUDIT.json preserves the exact original B6 and B10 validation metric values (MRR, CE, Hits@10, Hits@20, AUC, and AP) for every dataset/seed pair, along with each arm's variant, arm ID, source/input hashes, initialization hashes, result/checkpoint hashes, and equality flags. Thus the conclusion is based on stored per-seed records and arrays, not rounded table means.

## Interpretation and consequences

Possibility C in the task is confirmed: the intended candidate-dependent context was not replaced. The identical metrics are not evidence that a valid constant-context model happened to match D2; the wrapper sent both arms through the same candidate context and deterministic training path. Possibilities A, B, D, and E are not supported as explanations: D7 is not functionally equivalent by intended design, the inputs were not changed, the metrics are not explained by a valid intervention, and the jobs do not point to shared result/checkpoint paths. The arm labels and result records are distinct, but the wrapper behavior made their effective training computation identical.

**Scientific use:** D7 is not a valid control. It must not be cited as evidence that candidate conditioning is unnecessary or that D2 and constant context are equivalent. Its values remain historical records and must not be silently edited or replaced. The D7 rows in manuscript Table 5 and D7 points in Figure 5 are invalid as mechanism evidence until the issue is reviewed. No replacement training or test evaluation was performed here.

This defect is confined to the D7 validation ablation/control. It does not alter the frozen M0–M3 test CSV, its paired test contrasts, or the direct measured M3-versus-M0 performance. It weakens the mechanism claim for candidate-adaptive routing and blocks the current V3 from submission without a targeted revision.
""")

rhspe = read_csv(TASK / '11_TABLES' / 'TABLE_5_RHSPE_ABLATION.csv')
write('I1_MECHANISM_AND_CLAIM_AUDIT.md', """
# Innovation 1: R-HSPE mechanism and claim audit

## Frozen model

The method definition is the frozen candidate-specific residual described in HYPERGRAPH_RESEARCH/R_HSPE_FROZEN/METHOD_DEFINITION.md. For a target-masked candidate (u,v), it forms a multiset of role-specific pairs of incident hyperedges at each shared support, maps training-fitted effective star-size ranks through a shared Linear(6,8)+ReLU encoder, mean/max pools token embeddings, appends log token and support counts, and predicts a zero-initialized scalar score residual to NCNC. The added head has 75 parameters. The evidence supports the existence and implementation of this recipe; it does not by itself establish that each component is causally responsible for its gains.

## Test evidence for the complete component

In the locked common five-epoch test protocol, M1−M0 mean MRR is +0.018057 on Cora (9/10 paired wins; Holm p=.035156), +0.029924 on PubMed (10/10; Holm p=.023438), and −0.019088 on CiteSeer (2/10; Holm p=.058594). This is evidence of a dataset-dependent predictive gain under this protocol. CiteSeer is a material adverse transfer result and rules out a universal improvement claim.

## Component interventions

The following are ten-seed, fixed-split validation-only diagnostics reused during iterative development. The recorded delta is intervention minus full R0. Wins are intervention wins versus R0. No confidence intervals or confirmatory p-values were declared for this exploratory family.

| Dataset | Arm | Mean ΔMRR vs R0 | Intervention wins | Interpretation |
|---|---|---:|---:|---|
"""+''.join("| {dataset} | {component} | {delta} | {wins}/10 | validation-only |\n".format(dataset=r['dataset'],component=r['component'],delta=fnum(r['delta_vs_R0']),wins=r['paired_wins_vs_R0']) for r in rhspe if r['component'] not in ('R0/full R-HSPE',)) + """
## What the controls identify

- **Ranks:** zeroing rank values (R1) is nearly neutral on Cora, slightly harmful on PubMed, and improves CiteSeer. Full minus R1 therefore is not consistently positive. R7 rank shuffling is also close to or above R0 in the recorded validation means. The rank coordinate mechanism is not established.
- **Counts/support:** R2 and R5 set both token count and support count to zero. Source inspection confirms the two labels execute the same transform in campaign.py, and their per-seed results are identical for every dataset. They are one control, not two independent replications. The full model is ahead in average validation MRR, especially on PubMed, but this intervention conflates two channels and comes from reused validation data.
- **Pooling and multiplicity:** R3 mean-only, R4 max-only, and R6 deduplicated-token controls are close to R0 and sometimes outperform it by dataset. These records do not show that both pooling operators or repeated token multiplicity are individually necessary.
- **Candidate-dependent structure versus constant input:** R8 gives a large loss relative to R0 on Cora and PubMed, but it improves CiteSeer. Because the constant-input operation also fixes count inputs and is an exploratory validation intervention, it supports dataset-specific usefulness of candidate-conditioned features on two datasets, not a general causal mechanism.
- **Capacity:** the compact residual head is lightweight. However, an ablation changing feature content can also change activation distributions and optimization; this set is not a full factorial or complete effective-capacity control.

## Strongest defensible contribution

Describe R-HSPE as a precisely specified, lightweight candidate-specific hyperedge-pair multiset residual integrated into a strong NCNC host, with positive final-protocol Cora and PubMed results and a reported negative CiteSeer transfer. Its technical representation is distinguishable as a particular construction. Do not state that rank/cardinality is the cause, that token multiplicity is necessary, or that it is the first such general principle. Present ablations as reused validation diagnostics.

## Claim boundary

**Supported:** definition and implementation of the frozen encoding; test MRR gain over M0 on Cora and PubMed in this fixed protocol; adverse CiteSeer result.

**Not supported:** universal cross-dataset gain; causal attribution to effective cardinality ranks, multiset multiplicity, mean/max pooling, or a single count; independent confirmatory status for R0–R8; any first/priority claim.

Source files: HYPERGRAPH_RESEARCH/R_HSPE_FROZEN/METHOD_DEFINITION.md; HYPERGRAPH_RESEARCH/PAPER_FINAL_EXPERIMENTS/scripts/campaign.py; result/PAPER_FINAL_EXPERIMENTS/11_TABLES/TABLE_5_RHSPE_ABLATION.csv; result/PAPER_FINAL_EXPERIMENTS/11_TABLES/TABLE_3_MAIN_RESULTS.csv; result/PAPER_FINAL_EXPERIMENTS/12_AUDIT/FINAL_PROTOCOL_AUDIT.md.
""")

dsr = read_csv(TASK / '11_TABLES' / 'TABLE_6_DSR_ABLATION.csv')
lines = []
for r in dsr:
    if r['component'] == 'D2/full DSR':
        lines.append('| {ds} | {arm} | D2/full DSR (reference) | +0.000000 | 0/10/0 | 10 | none stored | reference |'.format(ds=r['dataset'],arm=r['arm']))
        continue
    vals_a = [float(x) for x in r['per_seed_MRR'].split(';')]
    d2 = next(x for x in dsr if x['dataset'] == r['dataset'] and x['component'] == 'D2/full DSR')
    vals_b = [float(x) for x in d2['per_seed_MRR'].split(';')]
    cw = sum(a > b for a, b in zip(vals_a, vals_b))
    ties = sum(a == b for a, b in zip(vals_a, vals_b))
    dw = 10 - cw - ties
    if cw != int(r['paired_wins_vs_D2']):
        raise ValueError('Stored DSR paired-win count disagrees with per-seed values')
    special = 'INVALID CONTROL' if r['component'].startswith('D7/') else 'descriptive'
    lines.append('| {ds} | {arm} | {component} | {delta} | {cw}/{ties}/{dw} | 10 | none stored | {special} |'.format(ds=r['dataset'],arm=r['arm'],component=r['component'],delta=fnum(r['delta_vs_D2']),cw=cw,ties=ties,dw=dw,special=special))

write('I2_MECHANISM_AND_CLAIM_AUDIT.md', """
# Innovation 2: DSR architecture and routing audit

## Separate the performance and mechanism questions

DSR is the frozen three-slot R/G/P structural residual model with an 83-parameter router over six symmetric, target-masked structural coordinates. It retains the NCNC score as the additive host and has 308 declared added parameters. The architecture is fully specified in V3 Section 4. The primary direct performance result is M3 versus M0, not evidence for the router in isolation.

### Complete architecture versus NCNC

Final test MRR: Cora +0.017839 (9/10; Holm p=.035156), PubMed +0.039873 (10/10; Holm p=.023438), CiteSeer −0.011469 (2/10; Holm p=.093750). This supports the complete frozen architecture improving over NCNC on Cora and PubMed under the locked protocol, with negative CiteSeer transfer.

### Adaptive fusion versus fixed fusion

M3−M2 is +0.0000728 on Cora (5/10; Holm p=.875), +0.004484984 on PubMed (9/10; paired bootstrap 95% CI [.001841,.007184], exact p=.011719, Holm p=.058594), and +0.004067538 on CiteSeer (8/10; Holm p=.410156). The PubMed contrast is suggestive and fails the locked Holm threshold. There is no confirmatory dataset where this contrast survives familywise correction.

## D0–D12 validation comparisons

Rows below are validation-only, ten optimization seeds per fixed dataset split, five epochs, final checkpoint. ΔMRR is named-arm minus D2 from the frozen table. Wins are named arm / tie / D2 based on stored per-seed validation MRR. No confidence intervals were stored for this exploratory family. They must not be combined with final-test, historical V32 phase-B, host-transfer, or inner-validation populations.

| Dataset | Arm | Comparison | ΔMRR vs D2 | Paired wins/ties | Seeds | CI | Evidence |
|---|---|---|---:|---:|---:|---|---|
"""+'\n'.join(lines)+"""

## Interpretation by contrast

- **D2 vs D0 (equal weights):** nearly tied on Cora; D2 exceeds D0 in PubMed by about .00324 MRR (7/10 D2 wins) and CiteSeer by about .01286 (9/10 D2 wins). Validation-only; does not show routing is necessary.
- **D2 vs D1 (global learned weights):** nearly tied on Cora; D2 leads on PubMed by about .00368 (9/10) and CiteSeer by about .01364 (9/10). Again exploratory and not a confirmatory test.
- **D2 vs D6 (shuffled context):** D2 leads in PubMed and CiteSeer average MRR, but is slightly below D6 in Cora mean despite winning 6/10 Cora seeds, with two ties. The direction is dataset-dependent and the mean/win discrepancy reflects seed magnitudes.
- **D2 vs D7 (constant context):** invalid because of the wrapper dispatch defect documented in DSR_D7_ROOT_CAUSE_AUDIT.md. All apparent equality is uninformative. Do not retain any scientific inference from this contrast.
- **D2 vs D8 (repeated GRAPH):** D2's mean advantage is only +.001426 Cora and +.000125 PubMed, with 5/10 D2 wins on each; D2 trails by .002293 on CiteSeer, also 5/10. This is a major alternative explanation for a distinct multi-source effect.
- **D2 vs D9 (repeated R-HSPE):** D2 leads in mean validation MRR on all three datasets; the sizes vary, and these are exploratory validation results.
- **Expert removals D3–D5:** removing R is not consistently harmful; removing G or P lowers mean validation MRR on all datasets to varying extents. These arms still share the declared three-slot structure with a masked expert, so they are mask ablations, not clean parameter-free necessity tests.
- **Router coordinates D10–D12:** coordinate ablations are heterogeneous by dataset. Correlated structural inputs, reused validation, and no independent feature interventions prevent causal feature-importance claims.

Historical V32 independent seed diagnostics are a distinct validation population: the candidate-router advantage over repeated GRAPH on PubMed was negative (A6−A7 = −.001378, 2/5 wins); against equal mixture it was +.004410, 4/5. This fails to provide independent replication against the critical repeated-GRAPH alternative.

## Parameter, capacity, and optimization cautions

A4–A10 match declared parameter counts, but A4/A5 include disconnected pads, and some controls use constant or masked inputs. Declared equality does not imply equal active capacity. Candidate routing changes gradient flow and training dynamics even when parameter counts match. The final B6/B10 equality cannot be used to resolve this because B10 was executed with dynamic context. More generally, the result cannot isolate benefits from fixed source diversity, global weighting, the router, or candidate-conditioned routing with the current control set.

## Conclusion and claim boundary

**Architecture:** partially supported as a specific R/G/P residual fusion architecture that outperforms NCNC on two datasets and loses on CiteSeer. Keep dataset scope explicit.

**Routing mechanism:** unresolved. The only final-test contrast directly comparing dynamic to fixed fusion is not Holm-significant on any dataset; the repeated-GRAPH validation comparison is nearly tied on PubMed and does not replicate on historical new validation seeds; D7 is invalid. Router weights are descriptive, not causal attribution.

Do not claim a necessary adaptive router, a newly established routing principle, general complementarity, or cross-dataset robustness. Use DSR as an evaluated architecture instance and report its unresolved mechanism.

Source: result/PAPER_FINAL_EXPERIMENTS/11_TABLES/TABLE_6_DSR_ABLATION.csv, result/PAPER_FINAL_EXPERIMENTS/03_MAIN_RESULTS/CONFIRMATORY_MRR_CONTRASTS.csv, HYPERGRAPH_RESEARCH/DSR_V32/scripts/run32.py, HYPERGRAPH_RESEARCH/PAPER_FINAL_EXPERIMENTS/scripts/campaign.py, and PAPER_PREP/R_HSPE_DSR_MANUSCRIPT_V2/audit_sources/DSR_V32/DECISION_CORRECTION.md.
""")

write('STATISTICAL_REVIEW.json', (OUT / 'STATISTICAL_REVIEW.json').read_text(encoding='utf-8'))

metric_names = {'mrr':'MRR','ce':'CE','hits10':'Hits@10','hits20':'Hits@20','auc':'AUC','ap':'AP'}
main_summary = []
for ds in ('cora','pubmed','citeseer'):
    for m in ('M0','M1','M2','M3'):
        z = STATS['main_method_summaries'][ds][m]
        main_summary.append('| {ds} | {m} | {vals} |'.format(ds=ds,m=m,vals='; '.join('%s %s ± %s'%(metric_names[k],fnum(z['metrics'][k]['mean'],4),fnum(z['metrics'][k]['sample_sd'],4)) for k in metric_names)))
diff_lines=[]
for rec in STATS['paired_contrasts_all_metrics']:
    diff_lines.append('| {ds} | {contrast} | {vals} |'.format(ds=rec['dataset'],contrast=rec['contrast'],vals='; '.join('%s %+.6f'%(metric_names[k],rec['metrics'][k]['mean_delta']) for k in metric_names)))
sig_lines=[]
for rec in STATS['confirmatory_mrr']:
    ci=rec['bootstrap95_percentile_ci']
    sig_lines.append('| {ds} | {contrast} | {delta:+.9f} | {wins}/10 | {p:.6f} | {holm:.6f} | [{lo:.6f}, {hi:.6f}] |'.format(ds=rec['dataset'],contrast=rec['contrast'],delta=rec['mean_delta'],wins=rec['wins'],p=rec['exact_two_sided_signflip_p'],holm=rec['holm_adjusted_p_12_contrasts'],lo=ci[0],hi=ci[1]))
write('NUMERICAL_CLAIM_AUDIT.md', """
# Numerical and claim audit

## Independent recomputation

scripts/recompute_statistics.py recomputed the stored M0–M3 metrics from MAIN_TEST_PER_SEED.csv. It read no raw test scores and ran no model. All 120 rows (4 methods × 3 datasets × 10 seeds) are complete and paired. Means and sample SDs match TABLE_3_MAIN_RESULTS.csv at zero error in stored precision. V3 Table 3 matches all 12 frozen rows for its displayed numeric fields and rounded per-seed vector. All 8 CSV source hashes in V3 PROVENANCE.md match and the manuscript-side CSV copies are byte-identical. The locked contrast table, exact sign-flip p-values, Holm adjustment, and bootstrap intervals reproduce exactly. STATISTICAL_REVIEW.json reports PASS.

## Main stored test metrics: mean ± sample SD

| Dataset | Method | Metrics |
|---|---|---|
"""+'\n'.join(main_summary)+"""

## Paired mean test-metric differences

Each cell is the left-hand method minus the right-hand method. MRR is the only confirmatory metric. CE, Hits, AUC, and AP are descriptive and can point in different directions.

| Dataset | Contrast | Mean differences: MRR; CE; Hits@10; Hits@20; AUC; AP |
|---|---|---|
"""+'\n'.join(diff_lines)+"""

## Confirmatory MRR family

| Dataset | Contrast | ΔMRR | Wins | Exact p | Holm p (12 tests) | Paired bootstrap 95% CI |
|---|---|---:|---:|---:|---:|---|
"""+'\n'.join(sig_lines)+"""

The family is the predeclared four contrasts × three datasets, with seeds 0–9 paired by seed, exact two-sided sign-flip over 2^10 assignments, 10,000 paired bootstrap resamples using RNG seed 20261007, and Holm correction across 12 tests. The initially drafted 100,000-bootstrap count was corrected in the authoritative protocol before test access; the locked value is 10,000.

## Claim checks

- V3 correctly reports positive M1/M2/M3 versus M0 MRR on Cora and PubMed and negative transfer on CiteSeer.
- V3 correctly describes PubMed M3−M2 as suggestive, not Holm-significant: +.004484984, 9/10, paired CI [.001840743,.007183642], adjusted p=.058594.
- CiteSeer M2−M0 is negative and Holm-adjusted significant in the locked family (−.015536228, Holm p=.035156); this should remain prominent.
- V3's aggregate and seed statistics are numerically correct. The main numerical defect is not a Table 3 miscalculation: D7 Table 5/Figure 5 labels a dynamic-context execution as constant context.

## Figures and all tables: numerical lineage

Tables 1–7 correspond to the eight source CSVs listed in V3 tables/PROVENANCE.md (Table 6 is split into host and inner-split panels); all source hashes and manuscript copies passed. Figure 3 consumes the frozen main per-seed CSV; Figure 4 consumes paired contrast data; Figure 5 consumes R-HSPE/DSR ablation CSVs and consequently includes invalid D7 points; Figure 6 consumes stored router diagnostics and is descriptive; Figure 7 consumes frozen main MRR and efficiency data. Figures 1–2 are schematics from editable draw.io sources, not measured results. Full numerical traceability checks are in STATISTICAL_REVIEW.json and D7_ARTIFACT_AUDIT.json.
""")

write('NOVELTY_AND_PRIOR_ART_AUDIT.md', """
# Novelty and prior-art audit

## Scope

This is a focused audit of nearest work, not a systematic review or legal priority search. Bibliographic details below were checked against primary proceedings/publisher records where available. It assesses technical overlap, not novelty as a legal conclusion.

## Innovation 1: R-HSPE

| Work | Verified scope/mechanism | Overlap and distinction |
|---|---|---|
| NHP: Neural Hypergraph Link Prediction, Naganand Yadati, Vikram Nitin, Madhav Nimishakavi, Prateek Yadav, Anand Louis, Partha P. Talukdar, CIKM 2020. [ACM proceedings record](https://www.sigweb.hosting.acm.org/toc/cikm20.html) | Neural link prediction on directed/undirected higher-order hyperlinks. | Directly establishes hypergraph link prediction as prior art. Its prediction target is a higher-order hyperlink; R-HSPE predicts a pairwise edge from candidate-local incident-hyperedge-pair tokens. |
| Neighborhood overlap-aware heterogeneous hypergraph neural network for link prediction, Yifan Lu et al., Pattern Recognition 144 (2023), 109818, DOI 10.1016/j.patcog.2023.109818. [Publisher record](https://www.sciencedirect.com/science/article/pii/S0031320323005162) | Heterogeneous hypergraph VAE plus neighborhood-overlap-aware graph encoding for link prediction. | Closely adjacent: hypergraph and overlapped-neighborhood signals are used for link prediction. R-HSPE uses local role-specific hyperedge pairs and a residual score head; it is not a new general assertion that hypergraphs help LP. |
| Hypergraph modeling and hypergraph multi-view attention neural network for link prediction, Lang Chai, Lilan Tu, Xianjia Wang, Qingqing Su, Pattern Recognition 149 (2024), 110292, DOI 10.1016/j.patcog.2024.110292. [Publisher record](https://www.sciencedirect.com/science/article/pii/S0031320324000438) | NSLR constructs hypergraphs from graph structure and HMANN learns node-/hyperedge-level high-order structure for pair link prediction. | Important direct task overlap. The construction and learned node/hyperedge attention differ from R-HSPE's candidate-local multiset residual, but hypergraph-derived structure for pair LP is not itself novel here. |
| Hypergraph Motif Representation Learning, Alessia Antelmi et al., KDD 2025, DOI 10.1145/3690624.3709274. [ACM record](https://doi.org/10.1145/3690624.3709274) | Combines hypergraph and graph convolutions to capture hyperedge correlations within h-motifs; predicts higher-order motifs. | Adjacent higher-order motif context, but a different target and architecture. |
| Deep Sets, Manzil Zaheer et al., NeurIPS 2017. [Official proceedings record](https://proceedings.neurips.cc/paper/2017/hash/f22e4747da1aa27e363d86d40ff442fe-Abstract.html) | Permutation-invariant set representation through shared element maps and invariant pooling. | R-HSPE uses a multiset and symmetric pooling; set invariance is established machinery, not a standalone novelty claim. |
| HNHN: Hypergraph Networks with Hyperedge Neurons, Yihe Dong, Will Sawin, Yoshua Bengio, ICML Graph Representation Learning and Beyond Workshop 2020. [arXiv record](https://arxiv.org/abs/2006.12278) | Hyperedge neuron propagation and cardinality-aware normalization. | Relevant to hyperedge size/cardinality representation; it does not establish R-HSPE's candidate-pair mechanism. |
| Simplicial closure and higher-order link prediction, Austin R. Benson et al., PNAS 2018. [PubMed record](https://pubmed.ncbi.nlm.nih.gov/30413619/) | Predicts closure of higher-order simplicial sets. | Distinct target from pairwise edge prediction; include to bound higher-order completion terminology. |

**I1 classification: IMPLEMENTATION_SPECIFIC.** R-HSPE is technically distinguishable as an exact local encoding recipe. The current evidence does not make the mechanism or its novelty clear enough for a broad principle/priority claim. The closest-substantive distinction is the candidate-specific, endpoint-role incidence multiset and its lightweight score residual, not “using a hypergraph” or “using cardinality”.

## Innovation 2: DSR

| Work | Verified scope/mechanism | Overlap and distinction |
|---|---|---|
| Mixture of Link Predictors on Graphs, Li Ma, Haoyu Han, Juanhui Li, Harry Shomer, Hui Liu, Xiaofeng Gao, Jiliang Tang, NeurIPS 2024. [Official proceedings](https://proceedings.neurips.cc/paper_files/paper/2024/hash/1d0bcb52067128f826c86db234280dce-Abstract-Conference.html) | Link-MoE uses multiple GNN experts and selects/mixes them for each node pair using pairwise information. | Direct, high overlap with the central idea of candidate-conditioned expert weighting for link prediction. DSR's six structural router coordinates, R/G/P experts, and additive residual are a specific instantiation, not a new general routing principle. |
| NCNC, Wang et al., ICLR 2024. [Official proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2024/file/3efb4bdc6bfe13e1ff95b4407c37961d-Paper-Conference.pdf) | Strong candidate-pair-centric structural link prediction backbone. | Candidate conditioning and pairwise structural state are not novel by themselves. DSR's distinction is its three residual sources and router interface. |
| Graph Mixture of Experts: Learning on Large-Scale Graphs with Explicit Diversity Modeling, NeurIPS 2023. [Official proceedings record](https://proceedings.neurips.cc/paper_files/paper/2023/hash/9f4064d145bad5e361206c3303bda7b8-Abstract-Conference.html) | Gating among graph experts across graph tasks including link prediction. | Additional evidence that graph expert gating is an established family. |

**I2 classification: HIGH_OVERLAP_RISK.** DSR is technically a distinct wiring/configuration, but the routing principle overlaps directly with Link-MoE and graph MoE. Its experimental evidence does not establish a new adaptive-fusion principle: final M3−M2 is not Holm-significant; repeated-GRAPH validation is close; independent historical validation did not reproduce an advantage; D7 is invalid.

## Answers to the required questions

- Is R-HSPE technically distinguishable? **Yes**, at the recipe/implementation level.
- Is DSR technically distinguishable? **Yes as a specific architecture configuration**, but its central candidate-conditioned mixture principle is not distinct from Link-MoE.
- Are the differences sufficiently substantive to justify separate method contributions? **I1 may be presented as a bounded representation contribution with uncertain novelty/significance. I2 should not be sold as a separate novel routing principle; present it as an evaluated fusion architecture and controlled comparison unless a future approved study establishes a distinct mechanism.**
- No priority or “first” claim is supported. Expand the related-work treatment before venue submission, especially hypergraph pair-link prediction and pair-conditioned mixtures.
""")

write('EXTERNAL_BASELINE_RISK.md', """
# External baseline comparability and risk

| Method | Existing evidence | Status for Table 3 test comparison | Classification |
|---|---|---|---|
| CN | Exact training-graph common-neighbor count on fixed candidates; final bundle contains internal validation anchors. | No final test value in the comparative table. It is a classical sanity anchor, not a learned external SOTA comparator. | ACCEPTABLE_LIMITATION |
| Adamic–Adar | Training graph and fixed candidate validation results. | Validation-only internal anchor. | ACCEPTABLE_LIMITATION |
| Resource Allocation | Training graph and fixed candidate validation results. | Validation-only internal anchor. | ACCEPTABLE_LIMITATION |
| NCN | Vendored NCN, evaluated under frozen V17.4 host-generalization validation protocol. | Validation-only; not a common-protocol final test arm. | ACCEPTABLE_LIMITATION |
| NCNC | Frozen strong host, M0 in the same final protocol. | Fully compatible internal primary comparator; not an external-method comparison. | PRESENT / MATCHED |
| SEAL | No verified protocol-compatible frozen implementation/checkpoint/configuration. | Not comparable; no score inserted. | SUBMISSION_RISK |
| BUDDY | No verified protocol-compatible frozen implementation/checkpoint/configuration. | Not comparable; no score inserted. | SUBMISSION_RISK |
| Neo-GNN | No verified protocol-compatible frozen implementation/checkpoint/configuration. | Not comparable; no score inserted. | SUBMISSION_RISK |
| LPFormer | No compatible locked-stack adapter/configuration verified. | Not comparable; no score inserted. | SUBMISSION_RISK |

## Review

The internal M0 comparison is coherent and supports a carefully scoped same-protocol claim. External Table 2 is a comparability/status table, not evidence that R-HSPE or DSR is state of the art. Do not copy published numbers from different splits, negative-sampling policies, metrics, or training budgets into Table 3.

The lack of one or more reproducible strong external test baselines is a submission risk for a comparative-method paper, but not a critical gap for the narrower claim that the frozen additions improve over NCNC on two of these fixed datasets. If the paper retains broad “competitive” or SOTA positioning, a protocol-matched external reproduction would be needed; this audit did not start one.

Sources: result/PAPER_FINAL_EXPERIMENTS/02_BASELINES/BASELINE_AUDIT.md and .json; result/PAPER_FINAL_EXPERIMENTS/11_TABLES/TABLE_2_EXTERNAL_BASELINES.csv; final protocol audit.
""")

write('REVIEWER_A_REPORT.md', """
# Reviewer A — structural representation and novelty

## Strongest contribution

The paper provides a specific and reproducible candidate-local hyperedge-pair multiset residual around shared supports. The recipe is technically legible and its complete-model test comparison against NCNC is positive on Cora and PubMed.

## Three principal weaknesses

1. **P0 — The constant-context ablation is not a constant-context model.** V3 Sections 6.3 and Table 5 call D7 constant context, and Figure 5 plots it. The campaign wrapper receives B10 but only zeroes context for the literal label D7. All 30 stored validation D2/D7 pairs share metrics, loss vectors, router arrays, and model tensors. Concrete fix: remove D7 as mechanistic evidence and mark the historical arm invalid; do not silently rewrite source results. The existing manuscript cannot retain conclusions based on that control.
2. **P1 — The novelty boundary is too dependent on a precise recipe without a demonstrated causal mechanism.** Sections 2.2 and 4.1–4.3 need explicit comparison to NHP, NOH, NSLR-HMANN, Deep Sets, and hypergraph motif prediction. Table 4 shows zero ranks can improve CiteSeer and mean/max/dedup controls are often close. Concrete fix: frame R-HSPE as an implementation-specific encoding contribution; avoid asserting that cardinality ranks or token multiplicity explain gains.
3. **P1 — DSR's routing concept overlaps direct prior art.** Section 2.3 and Section 6.3 should state that Link-MoE already uses pairwise information to select link predictors per candidate pair. Concrete fix: limit DSR's contribution to this particular residual R/G/P fusion and its evaluation; do not claim a new general routing principle or priority.

## Recommendation

Major targeted revision. The manuscript is not submission-ready while D7 is presented as valid.
""")

write('REVIEWER_B_REPORT.md', """
# Reviewer B — experimental design and fairness

## Strongest contribution

The main M0–M3 comparison uses a frozen NCNC host, one dataset protocol, final five-epoch checkpoints, paired seeds, all three datasets, and transparent negative transfer.

## Three principal weaknesses

1. **P0 — D7 implementation defect invalidates one named mechanism control.** V3 Table 5 and Figure 5 must not report D7 as evidence about constant context. Concrete fix: withdraw the D7 inference and document the invalid arm; any corrected experiment requires a separate approved protocol and must not overwrite this record.
2. **P1 — External comparability is limited.** Table 2 has status labels but no protocol-compatible test results for SEAL, BUDDY, Neo-GNN, or LPFormer; NCN and CN/AA/RA are validation-only. Concrete fix: explicitly limit claims to the internal NCNC comparator and describe missing baselines as a limitation. If broad competitiveness is central, plan a separate predeclared matched reproduction.
3. **P1 — Nominal parameter matching is not full functional matching.** Section 4.3 and Table 5 disclose disconnected pads, constant inputs, and masks. Those change active gradients/optimization. Table 7 also lacks test inference time and isolated preprocessing time. Concrete fix: keep declared counts and unavailable timings explicit, avoid calling these controls capacity-equivalent or system-efficient, and add no unmeasured quantities.

## Recommendation

The main performance comparison is usable as a bounded result; the mechanism-control narrative and any broad baseline/efficiency claims require revision.
""")

write('REVIEWER_C_REPORT.md', """
# Reviewer C — statistics and generalization

## Strongest contribution

The manuscript preserves every main seed and dataset, uses a predeclared 12-test MRR family, recomputes exact paired sign-flip p-values and Holm adjustment, and reports paired bootstrap intervals.

## Three principal weaknesses

1. **P1 — Ten seeds do not represent ten independent data splits.** Section 5.1 fixes one train/validation/test split and changes optimization/sampling randomness. Concrete fix: call these paired seed replicates, not independent split replications; keep the three train-derived validation splits directional and exploratory.
2. **P1 — Validation reuse limits mechanism claims.** Section 5.3 states that component/router ablations were examined during iterative development. Concrete fix: label them exploratory throughout and do not use them to claim confirmed causal mechanisms. R2 and R5 are a single duplicated operation.
3. **P1 — Generalization is materially heterogeneous.** Table 3 has negative MRR for M1/M2/M3 versus M0 on CiteSeer; M2−M0 is Holm-significant negative. M3−M2 does not survive Holm on any dataset. Concrete fix: keep CiteSeer in the abstract, results, and conclusion; do not summarize the result as robust cross-dataset improvement or significant adaptive-routing benefit.

## Additional P0 note

D7 in Table 5 is invalid due to the wrapper alias bug documented in DSR_D7_ROOT_CAUSE_AUDIT.md. The confirmatory main contrast family is numerically correct, but mechanism evidence is affected.

## Recommendation

Statistical calculations for the main family pass. The scientific interpretation must stay fixed-split and dataset-scoped, with exploratory validation clearly separated from confirmatory test comparisons.
""")

write('FIGURE_TABLE_QA.md', """
# Figure and table quality review

## Figures

| Figure | Data/caption audit | Visual/presentation review | Required action |
|---|---|---|---|
| 1 | Schematic of candidate-local hyperedge-pair incidence; caption says schematic and target absent. | Editable draw.io and PDF/SVG/PNG retained; the graphic is conceptual, not a measured sample. | None. Preserve “schematic” language. |
| 2 | Host, R/G/P residual slots, six-value router, weighted residual, and frozen declared counts align with the described architecture. | Formats render; caption correctly warns declared equality is not effective-capacity equality. | None beyond claim revisions elsewhere. |
| 3 | Means, seed SDs, and individual final-test seed values trace to frozen main CSV. | Labels and dataset grouping readable. | None. |
| 4 | Paired M1−M0 and M3−M2 seed differences trace to paired records; all ten seed points are retained. | Paired nature and small n are stated; some point overlap is expected. | Optional: lightly jitter/annotate overlap if target venue requires. |
| 5 | Uses validation-only R-HSPE and DSR table CSVs. D7 is labeled constant context, but final execution was dynamic due to wrapper dispatch defect. | Other control deltas are descriptive. | P0: do not use D7 point as constant-context evidence. In a later approved revision, omit it or mark it invalid; regenerate only from corrected manuscript inputs. |
| 6 | Router weights and token-count bins are descriptive validation diagnostics; source counts are retained. | Caption disclaims causal feature importance; small bins should be read cautiously. | Keep the descriptive disclaimer. |
| 7 | MRR and recorded training time/model size are traced to stored result tables. | Cora/PubMed M2/M3 labels overlap slightly; error bars are seed SD. No test inference or isolated preprocessing cost is shown. | P2: separate labels for venue version; retain limitation that plotted runtime is not full deployment cost. |

## Tables

| Table | Audit |
|---|---|
| 1 | Dataset/split counts map to frozen metadata; no discrepancy found. |
| 2 | Correctly distinguishes protocol-compatible vs NR methods. Ensure “NR” is not read as a zero score; source keeps CN/AA/RA and NCN as validation-only anchors. |
| 3 | All 12 dataset×method rows reproduce frozen means, sample SDs, medians, paired deltas, and secondary means at stored precision. Ten-seed primary metric and negative CiteSeer values are retained. |
| 4 | Validation-only ablations; R2 and R5 are exact duplicate source transformations and produce identical per-seed values. The manuscript already notes this; count as one effective control. |
| 5 | Numeric values accurately copy the historical source CSV, but D7’s name/interpretation is false because B10 executed dynamic context. P0. Do not silently change historical values; exclude D7 from mechanism inference pending scientific review. |
| 6 | Host generalization and three train-derived inner-validation splits are validation-only and identified as directional. All datasets/splits are present. |
| 7 | Parameter/time/memory fields map to frozen efficiency sources; NR timing fields remain explicit. Avoid implying complete end-to-end efficiency. |

## Global checks

- Captions distinguish test results from validation-only diagnostics.
- Main per-seed comparisons remain paired by seed.
- MRR is labeled primary; other metrics are secondary.
- Figures 1–2 are schematics; Figures 3–4/7 are test; Figures 5–6 are validation diagnostics.
- All tables and figure formats are present. Existing rendering QA reports no clipping or missing math/citations; visual inspection found no clipped figure/table content.
- The only numerical presentation mismatch with scientific meaning is D7's invalid control label. Figure 7's label overlap is a minor P2 readability issue.
""")

write('FINAL_CONTRIBUTION_EVIDENCE_MATRIX.md', """
# Final contribution and evidence matrix

| Innovation | Technical component | Supporting evidence | Contradictory/limiting evidence | Novelty risk | Allowed manuscript claim | Claims to avoid | Reviewer risk |
|---|---|---|---|---|---|---|---|
| I1 R-HSPE | Candidate-specific endpoint-role hyperedge-pair multiset, training-relative rank descriptors, symmetric pooling/count channels, 75-parameter zero-initialized residual. | M1−M0 test ΔMRR: Cora +.018057 (9/10, Holm .035156); PubMed +.029924 (10/10, .023438). Frozen method and exact source exist. | CiteSeer −.019088 (2/10); rank zeroing/shuffle does not uniformly hurt; R2/R5 are one operation; validation ablations reused. | IMPLEMENTATION_SPECIFIC; adjacent hypergraph pair-LP literature. | **I1_STATUS: PARTIALLY_SUPPORTED.** A concrete compact representation with dataset-dependent gains over NCNC in this fixed protocol. | First hypergraph LP method; cardinality ranks cause the gain; multiplicity is necessary; universal transfer. | P1 novelty/mechanism not established; P1 negative transfer. |
| I2 DSR architecture | R/G/P residual experts with six-value candidate router; 308 declared parameters. | M3−M0 test: Cora +.017839 (9/10, Holm .035156); PubMed +.039873 (10/10, .023438). | CiteSeer −.011469; parameter counts do not imply active-capacity matching; D8 repeated GRAPH nearly ties on Cora/PubMed; historical new seeds fail repeated-G advantage. | HIGH_OVERLAP_RISK with Link-MoE/pair-conditioned MoE. | **I2_ARCHITECTURE_STATUS: PARTIALLY_SUPPORTED.** A specific fusion architecture that improves vs NCNC on two fixed datasets. | A new general routing principle, proven complementarity, robust universal gain. | P1 substantive novelty and external baseline risk. |
| I2 routing mechanism | Candidate-conditioned soft mixture rather than fixed, global, shuffled, or constant weights. | M3−M2 PubMed +.004485, 9/10, positive unadjusted paired CI. D2 often exceeds equal/global PubMed validation. | No M3−M2 contrast Holm-significant; Cora difference ~0; CiteSeer nonsignificant; D8 close/tied and historical replication negative; D7 invalid. | HIGH_OVERLAP_RISK. | **I2_ROUTING_MECHANISM_STATUS: UNRESOLVED.** PubMed fixed-fusion increment is suggestive only. | Necessary/adaptive routing established; D7 confirms context irrelevant or useful; causal expert specialization. | P0 D7 invalid; P1 statistical/power and overlap. |
| Empirical protocol/evaluation | Locked common five-epoch M0–M3 protocol, 10 paired seeds, three fixed datasets, complete metric/statistical reporting. | 120 main rows; exact test family recomputes; source hashes pass; one stored authorized test pass after validation gate. | Fixed splits, 1:20 negatives, three datasets, reused validation, external SOTA methods unavailable. | Not an algorithmic novelty claim. | Controlled evaluation and transparent limits. | Broad benchmark superiority or population-level generalization. | P1 external baseline and scope limitations. |

The complete models have measured performance gains on two datasets. That fact does not identify which representation mechanism caused the gains or establish novelty.
""")

write('SUBMISSION_REVISION_PLAN.md', """
# Finite submission revision plan

No manuscript edit or experiment was executed in this audit. The following is the next reviewable, bounded revision.

## MUST_FIX_BEFORE_SUBMISSION

| Issue | Location | Evidence | Action | New compute? | Existing evidence sufficient? |
|---|---|---|---|---|---|
| P0: invalid D7 constant-context control | manuscript.md Section 6.3; Table 5; Figure 5; related V3 evidence map | Wrapper dispatch records CURRENT_VARIANT=B10, checks only literal D7; 30/30 B6/B10 validation arrays, traces, metrics, and model tensors are identical. | Do not retain D7 as a constant-context result. Mark historical arm invalid or omit its plotted/table interpretation. Preserve source CSV unchanged. Any replacement is a separately approved experiment, never a silent edit. Scientific owner review is required before retaining a claim based on it. | Not to withdraw the invalid control. Replacement would require new training and explicit review. | Yes, for the correction and claim withdrawal. |
| Bound claims to dataset-specific evidence | Abstract; Sections 6.1, 6.4, Discussion, Conclusion | M1–M3 are negative on CiteSeer vs M0; M2−M0 is Holm-significant negative. | Keep adverse CiteSeer transfer prominent; limit gains to Cora/PubMed under the fixed protocol; avoid universal or robust-transfer phrasing. | No | Yes |
| Bound R-HSPE mechanism and DSR routing claims | Sections 4, 6.3, Discussion | R1/R7 do not establish rank necessity; R2/R5 duplicate; M3−M2 fails Holm; D8 is close; D7 invalid. | Separate architecture definition/performance from mechanism. Label reused validation as exploratory; count R2/R5 once; state I2 routing as unresolved. | No | Yes |
| Keep locked statistical wording | Abstract/results/Table 3 | Full independent recomputation passes; PubMed M3−M2 adjusted p=.058594. | Retain suggestive/not Holm-significant wording and complete the negative CiteSeer discussion. Do not promote secondary metrics as confirmatory. | No | Yes |

## SHOULD_FIX

| Issue | Location | Action | New compute? |
|---|---|---|---|
| Prior-art distinction | Related Work 2.2–2.3 and Discussion | Explicitly cite hypergraph pair-link prediction and Link-MoE. Describe I1 as implementation-specific; do not claim a novel general DSR routing principle or priority. The literature audit here is focused, so broaden it for a selected venue. | Literature review only |
| External comparability | Table 2, Abstract/Introduction positioning | State that NCNC is the matched test comparator; NCN and CN/AA/RA are validation anchors; SEAL/BUDDY/Neo-GNN/LPFormer lack compatible results. Avoid SOTA claims. | No for bounded claims; new baselines only if desired for broad comparisons |
| Capacity and efficiency wording | Sections 4.3, 5.4, Table 5 and Table 7 | Preserve distinction between declared parameter count and active capacity. Keep unmeasured pre-processing/test-inference costs as NR; avoid complete deployment-efficiency claims. | No |
| Validation selection bias | Section 5.3 and all ablation captions | Ensure every reused validation diagnostic is labeled exploratory and never pooled with test or historical populations. | No |

## OPTIONAL

- Improve Figure 7 label spacing (P2); source data need not change.
- After a venue is selected, apply its page limit, template, citation style, and author metadata.
- Add compatible external baselines only under a separate preregistered protocol if the target venue expects comparative leaderboard claims.

## Exit criteria

Submission can proceed to venue formatting after P0 D7 evidence is withdrawn from scientific interpretation, the manuscript claim boundaries are updated, and the manuscript source/result tables stay traceable. A corrected D7 retraining is not required to make a narrower paper that omits the invalid control.
""")

baseline_risk = 'see EXTERNAL_BASELINE_RISK.md'
write('FINAL_AUDIT_REPORT.md', """
# Final V3 reviewer audit

## Decision

**SUBMISSION_READINESS: BLOCKED_BY_P0**

The main M0–M3 result table, its stored per-seed metrics, predeclared MRR inference family, and V3 Table 3 all reproduce. The critical defect is isolated to the D7 constant-context validation control: the final wrapper routes B10 through candidate-dependent context, so Table 5 and Figure 5 misidentify the intervention. Do not submit V3 in its current form with D7 represented as a valid constant-context control.

## Principal findings

1. Workspace identity passes through the authorized Git-root/project-path/remote verification fallback. Frozen source fingerprints match experiment records.
2. D7 is an **IMPLEMENTATION_DEFECT**, not an unexplained coincidence, functional equivalence, or result-path duplication. Exact root cause and 30-pair artifact audit: DSR_D7_ROOT_CAUSE_AUDIT.md and D7_ARTIFACT_AUDIT.json.
3. I1 is **PARTIALLY_SUPPORTED** as a concrete candidate-local hyperedge-pair residual with Cora/PubMed gains and negative CiteSeer transfer. Ranks, multiplicity, and single-channel causal mechanisms remain unestablished.
4. I2 architecture is **PARTIALLY_SUPPORTED** versus NCNC on Cora/PubMed, with negative CiteSeer. I2 adaptive-routing mechanism is **UNRESOLVED**: the key D7 control is invalid, D8 is close, historical repeated-GRAPH replication failed, and M3−M2 survives no Holm-adjusted test.
5. Main statistical recomputation: PASS. Numerical/table-source audit: PASS for M0–M3 and all eight table CSV provenances. The D7 semantic label is the principal scientific inconsistency.
6. Novelty: R-HSPE is implementation-specific; DSR has high overlap risk with Link-MoE and should not be called a new general routing principle.
7. External methods SEAL, BUDDY, Neo-GNN, and LPFormer have no compatible frozen results and are submission risks for broad comparative claims. No incompatible scores were inserted.
8. Figures/tables render and trace to sources. Figure 5 inherits invalid D7; Figure 7 has minor label crowding. No data or artwork was regenerated.

## Main statistical result

MRR M1/M2/M3 exceed M0 on Cora and PubMed under the frozen test protocol. All three augmented variants are below M0 on CiteSeer. PubMed progression is 0.8294 → 0.8593 → 0.8647 → 0.8692. M3−M2 on PubMed is +0.004485, 9/10 wins, paired bootstrap 95% CI [.001841,.007184], Holm p=.058594; it is suggestive and not significant after correction.

## Required next step

Perform only the targeted manuscript revision in SUBMISSION_REVISION_PLAN.md: withdraw D7 as valid mechanism evidence, preserve its historical files unchanged, bound I1/I2 claims, retain negative CiteSeer transfer, and improve prior-art wording. No retraining is required for this narrower revision; any replacement D7 experiment requires separate approval. Do not rewrite V3 as part of this audit.

See the C2C handoff for the exact status fields and deliverable index.
""")

write('C2C_HANDOFF.md', """
STATUS: EXECUTED
TASK: PAPER_V3_REVIEWER_AUDIT_01
WORKSPACE: DCDLP-main
WORKSPACE_VERIFICATION: PASS
VERIFICATION_METHOD: LOCAL_GIT_AND_REMOTE_PATH
GIT_ROOT: E:/我的资料库/Documents/Downloads/DCDLP-main
GIT_COMMIT: 5da7af3d282f4378b128a0ef8fb7f2e3503a9c74
GIT_REMOTE: https://github.com/mei-zz/z.git

I1_FROZEN: YES
I2_FROZEN: YES
NEW_TRAINING: NO
TEST_REEVALUATED: NO
EXPERIMENTS_MODIFIED: NO

D7_ROOT_CAUSE: Campaign wrapper checks CURRENT_VARIANT == D7 for zero context, but final protocol runs alias B10/A10; B10 therefore uses candidate-dependent stored context. Exact source and 30 paired validation artifact comparisons confirm the defect.
D7_STATUS: IMPLEMENTATION_DEFECT

I1_FINAL_EVIDENCE: PARTIALLY_SUPPORTED — final test gains vs NCNC on Cora and PubMed; negative CiteSeer transfer; component mechanisms remain exploratory and noncausal.
I2_ARCHITECTURE_EVIDENCE: PARTIALLY_SUPPORTED — complete DSR improves over NCNC on Cora and PubMed; negative CiteSeer transfer.
I2_ROUTING_EVIDENCE: UNRESOLVED — PubMed M3−M2 is suggestive but Holm p=.058594; D8 nearly ties in validation; historical independent repeated-G comparison fails; D7 invalid.

NOVELTY_RISK_I1: IMPLEMENTATION_SPECIFIC; adjacent hypergraph link-prediction work limits broad novelty claims.
NOVELTY_RISK_I2: HIGH_OVERLAP_RISK with Link-MoE/pair-conditioned graph mixtures.

STATISTICAL_AUDIT: PASS
NUMERICAL_AUDIT: PASS — stored values, source CSVs, and all eight table-provenance hashes match. D7's invalid intervention is recorded separately as P0.

P0_ISSUES: D7 constant-context control was not implemented under the B10 alias; V3 Table 5 and Figure 5 must not treat it as a valid control.
P1_ISSUES: I1/I2 mechanism and novelty claims require limits; negative CiteSeer transfer; no protocol-compatible final results for four strong external baselines; fixed splits and reused validation restrict generalization.
P2_ISSUES: Figure 7 labels overlap slightly; venue-specific formatting remains.

EXTERNAL_BASELINE_RISK: SUBMISSION_RISK for broad comparative/SOTA framing; acceptable for a narrowly stated matched NCNC study.
MAIN_REVIEWER_OBJECTIONS: D7 invalid; I2 routing overlaps Link-MoE and is not established by confirmatory tests; dataset transfer is heterogeneous and external comparison is limited.
MANUSCRIPT_REVISION_REQUIRED: YES
SUBMISSION_READINESS: BLOCKED_BY_P0
NEXT_EXPECTED_STEP: PAPER_V3_TARGETED_REVISION

Deliverables: SOURCE_VERIFICATION.md; DSR_D7_ROOT_CAUSE_AUDIT.md; I1_MECHANISM_AND_CLAIM_AUDIT.md; I2_MECHANISM_AND_CLAIM_AUDIT.md; STATISTICAL_REVIEW.json; NUMERICAL_CLAIM_AUDIT.md; NOVELTY_AND_PRIOR_ART_AUDIT.md; EXTERNAL_BASELINE_RISK.md; REVIEWER_A_REPORT.md; REVIEWER_B_REPORT.md; REVIEWER_C_REPORT.md; FIGURE_TABLE_QA.md; FINAL_CONTRIBUTION_EVIDENCE_MATRIX.md; SUBMISSION_REVISION_PLAN.md; FINAL_AUDIT_REPORT.md; scripts/; D7_ARTIFACT_AUDIT.json.
""")

print('Wrote reviewer audit reports under', OUT)
