import json,shutil
from pathlib import Path
A=Path('E:/Z/后续实验结果_20261018/28_SOC_EXTERNAL_LONG100_20261020');ROOT=Path('E:/我的资料库/Documents/Downloads/DCDLP-main')
check=json.loads((A/'analysis/FILE_RETRIEVAL_CHECK.json').read_text());assert check['state']=='PASS' and check['completed_result_json']==36
handoff='''# C2C CLOSEOUT — SOC external long100

STATUS: EXECUTED
TASK: SOC_EXTERNAL_LONG100_20261020
WORKSPACE: DCDLP-main
EXPERIMENT_COMPLETE: YES,36/36,100epochs
RESULTS_RETRIEVED: YES
RAW_VALIDATION_SCORES: 396
CHECKPOINTS_RETRIEVED: 144
SOC_PROBE_FILES: 132
SOURCE_FREEZE_MATCH: PASS
PAIRED_INPUT_AND_100EPOCH_NEGATIVE_HASHES: PASS
FINAL_SCORE_RANKING_AND_CE_REPLAY: PASS,36/36

FIXED100_CORA_MRR: SOC .874489 / NCNC .848855 / BUDDY .808827
FIXED100_PUBMED_MRR: SOC .951537 / NCNC .940737 / BUDDY .902937
FIXED100_CITESEER_MRR: SOC .918532 / NCNC .892586 / BUDDY .882769
FIXED100_COLLAB_HITS50: SOC .627599 / NCNC .636953 / BUDDY .610695
CITATION_PAIRED_PRIMARY_WINS: SOC3/3vs both baselines on each dataset
COLLAB_HITS50_WINS: SOC0/3vsNCNC,3/3vsBUDDY
COLLAB_SECONDARY: Hits10/global-poolMRR SOC3/3vs both
BEST_VALIDATION: Citation SOC3/3vs both on each dataset; collab bestHits50 belowNCNC,aboveBUDDY

PERFORMANCE_STATUS: RETAIN_EXTERNAL_POSITIVE
SOC_SPECIFIC_INCREMENT_AT100: UNRESOLVED,not isolated by these3arms
NEXT_EXPERIMENT_SUGGESTION: Same100epoch SOC removal/capacity/shuffle ablations using existing full results; suggestion only
NEW_TRAINING_AFTER_COLLECTION: NO
NEW_TEST_ACCESS: NO
OLD_RESULTS_MODIFIED: NO
FIGURES_GENERATED: NO
MANUSCRIPT_MODIFIED: NO
NEXT_EXPECTED_STEP: USER_RESEARCH_DECISION

Read 完整结果与外部比较分析.md and analysis/ CSV files. The earlier C2C_HANDOFF.md and STABILITY_SNAPSHOT.json are retained historical launch records, not the current state. No automatic follow-on training, test or variant was launched.
'''
(A/'C2C_CLOSEOUT.md').write_text(handoff,encoding='utf-8')
with (A/'README_运行与取结果.md').open('a',encoding='utf-8') as f:f.write('\n\n## 2026-10-20 收尾更新\n\n整批36/36已完成并取回。144份权重检查点、396份validation分数、132份SOC探针文件完整。阅读 `完整结果与外部比较分析.md`、`C2C_CLOSEOUT.md` 和 `analysis/`；此前启动状态保留为历史记录。未访问test，未追加训练或绘图。\n')
note='''

## SOC long100 completed and retrieved — 2026-10-20

SOC_EXTERNAL_LONG100_20261020 COMPLETE36/36. Entire archive retrieved including144checkpoints,396validation score files,132SOCprobes. Source freeze matches; all12dataset/seed cohorts have identical input and100epoch negative hashes across3methods,matchedinitialNCNChost. Fixed100 ranking/CE replay36/36 exactwithin1e-10. No test,newtraining,plots,manuscript changes or deletion after collection.

Fixed100 validation SOC/NCNC/BUDDY MRR: Cora .874489/.848855/.808827;PubMed .951537/.940737/.902937;CiteSeer .918532/.892586/.882769. SOC vs eachbaseline3/3on everycitationdataset. Uniform-grid best-validation comparison also favorsSOC3/3vsbothoncitations,so not solely weakBUDDYlateepochs. Collab Hits50 .627599/.636953/.610695: SOC−NCNC−.009354(0/3),SOC−BUDDY+.016904(3/3);Hits10/globalMRR SOC3/3vsboth. CollabSOCbestHits50eachseedat5epochs,not solved by100epoch budget;CEworse,AUCapproximatelyequal. Collablowdegree(unmaskedtraining minendpointdegree<4)Hits50 SOC−NCNC+.009336(3/3),butSOC−BUDDY−.006677(0/3);highdegreeSOC−NCNC−.013674andvsBUDDY+.022356.

RETAIN fullSOCsystem externalperformancecandidate peruserpreference. SOC-specific33parameter independent increment unresolved at100because no same-budget removeSOC/capacity/shuffle arms. Do not attribute allsystem gains toSOC or declare newnovelty. Recommendation only: focused100epoch componentcontrols; noautomatictraining. ExistingoldL3 comparisons are attributionevidence,notmandatoryvetoofpositiveexternalresults.

Archive E:/Z/后续实验结果_20261018/28_SOC_EXTERNAL_LONG100_20261020,read完整结果与外部比较分析.md,C2C_CLOSEOUT.md,analysis/FIXED100_MEAN_SD.csv,FIXED100_PAIRED_CONTRASTS.csv,BEST_VALIDATION_*,DEGREE_GROUP_*,EFFICIENCY_SUMMARY.csv,FILE_RETRIEVAL_CHECK.json. Prior launchhandoffhistorical,notcurrentstatus. Wait user decision. Three-seed validation only,common-protocol author adaptations,notfullleaderboard/testreproduction.
'''
for p in [ROOT/'CURRENT_RESEARCH_STATE.md',Path('E:/Z/CURRENT_RESEARCH_STATE.md')]:
 with p.open('a',encoding='utf-8') as f:f.write(note)
for name in ['long100_analyze.py','long100_collect_metadata.py','long100_verify_download.py','long100_write_report.py','long100_closeout.py']:
 shutil.copy2('E:/Z/'+name,str(A/name))
print(json.dumps(dict(state='CLOSEOUT_COMPLETE',archive=str(A),test_opened=False,new_training=False)))
