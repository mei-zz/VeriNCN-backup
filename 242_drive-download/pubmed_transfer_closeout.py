import json,shutil,sys
from pathlib import Path
A=Path('E:/Z/后续实验结果_20261018/32_L3_WITNESS_PUBMED_TRANSFER_20261020');ROOT=Path('E:/我的资料库/Documents/Downloads/DCDLP-main');check=json.loads((A/'analysis/FILE_RETRIEVAL_CHECK.json').read_text());assert check['state']=='PASS'
h='''# C2C CLOSEOUT — fixed PubMed transfer

STATUS: EXECUTED
TASK: L3_WITNESS_PUBMED_TRANSFER_20261020
WORKSPACE: DCDLP-main
COMPLETE: YES,6/6newtrajectories,100epochsfrominitialization
REUSED_PRIMARY: NO_SOC/CAPACITY6
REUSED_CONTEXT: SOC/NCNC/BUDDY9
CHECKPOINTS_RETRIEVED: 24
VALIDATION_SCORE_FILES: 66
BRANCH_PROBE_FILES: 66
SOURCE_FREEZE_AND_INPUT_INIT_NEGATIVE_HASHES: PASS
RANK_AND_CE_REPLAY: PASS6/6
PUBMED_FIXED100_MRR: WITNESS.951001,FOUR_LME.953281,NO_SOC.952806,CAPACITY.952983
WITNESS_VS_NO_SOC_MRR: -.001806,0/3
WITNESS_VS_CAPACITY_MRR: -.001982,0/3
WITNESS_VS_FOUR_MRR: -.002280,0/3
SCOPED_HITS10: vsNO/CAP+.000451,2/3and3/3;oneadditionaltop10positiveperseedvsCAP
WITNESS_VS_NCNC_BUDDY_MRR: +.010264/+.048064,3/3both,fullsystemnotsole33parameterattribution
BEST_VALIDATION_MRR: doesnotreversevsNO/CAP/FOUR
PRIMARY_MRR_TRANSFER: NOT_SUPPORTED_ON_PUBMED
HITS10_TRANSFER: RETAIN_SMALL_GAIN_AT_CEILING
UNIVERSAL_L3_UPGRADE: NOT_ESTABLISHED
NOVELTY: UNCONFIRMED
ORIGINAL_L3: retainedcore
WITNESS: scopedoptionalcomponent,evidencepreserved
NEW_TRAINING_AFTER_COLLECTION: NO
NEW_TEST_ACCESS: NO
NEW_SPLIT: NO
FIGURES_GENERATED: NO
MANUSCRIPT_MODIFIED: NO
OLD29: USER_STOPPED,notresumed
NEXT_EXPECTED_STEP: USER_RESEARCH_DECISION

Read 完整结果与迁移收敛判断.md andanalysis/CSV includingTHREE_DATASET_FIXED100_*.Do notautomaticallytune temperature,newformula,seedsorcollab.OriginalL3andpreviousscopedWITNESSrankrelianceevidenceremainvalid;PubMeddoesnotestablishuniversalMRRsuperiority.
'''
(A/'C2C_CLOSEOUT.md').write_text(h,encoding='utf-8')
with (A/'README_运行与取结果.md').open('a',encoding='utf-8') as f:f.write('\n\n## 2026-10-20 完成更新\n\n6/6已完成并取回，24份检查点、66份验证分数、66份分支探针完整。阅读完整结果与迁移收敛判断.md和C2C_CLOSEOUT.md：PubMed主MRR迁移不支持统一升级，小幅Hits@10正向保留。没有追加调参/模型/test/图表/改稿；原L3继续保留。\n')
note='''

## Fixed PubMed WITNESS transfer completed and retrieved — 2026-10-20

L3_WITNESS_PUBMED_TRANSFER_20261020 COMPLETE6/6newfits100frominit.24checkpoints,66validation scores,66branchprobesretrieved;sourcefreeze/input/hostinit/100negativehashmatchesandranking/CEreplayPASS.No test,newsplit,newinferenceortrainingaftercollection,plotsormanuscript. Reused29NO_SOC/CAP6and28SOC/NCNC/BUDDY9. Old29USER_STOPPEDnotresumed.

PubMedfixed100WITNESS MRR .951000518,FOUR .953280866,NO_SOC .952806121,CAP .952982527. WITNESS−NO−.001805603(0/3),−CAP−.001982010(0/3),−FOUR−.002280349(0/3). BestvalidationalsofailsvsNO−.000907(1/3),CAP−.000749(1/3),FOUR−.001619(0/3).SmallH10positive .999398315vsNO/CAP .998947052,delta+.000451264(2/3and3/3):exactlyoneextraTop10positiveperseedvsCAP(2216queries). Meetsloosesamedatasetmetricretentionrulebutceilinggain,notprimaryMRRupgrade. TotalCEW.100011717vsNO.099374165,CAP.092424433;positiveCE.148361vsNO.139318,negativeCE.097594vsNO.097377,notuniversalclassimprovement. WfullsystemvsNCNC/BUDDYMRR+.010264/+.048064(3/3both)retained,notsole33parametercredit.

ThreeDSfixed100WITNESS−NO MRR:Cora+.005047(3/3),Cite+.003623(2/3),Pub−.001806(0/3);vsCAP−.000807(1/3)/+.001054(3/3)/−.001982(0/3). ConclusionretainoriginalL3coreandscopedWITNESSoptionalcomponent/H10signal,notuniversalL3replacement. Previous31directrankingdependenceCora/Citestillvalid;noPubMedfrozenbranchinterventionperformed. Fixedtaurule.167278755,norescue.Itistransferonpreviouslystudiedvalidation,notnewblindtest.

ArchiveE:/Z/后续实验结果_20261018/32_L3_WITNESS_PUBMED_TRANSFER_20261020;read完整结果与迁移收敛判断.md,C2C_CLOSEOUT.md,analysis/FIXED100_*,BEST_VALIDATION_*,CLASS_CE_*,THREE_DATASET_FIXED100_*,FILE_RETRIEVAL_CHECK.json. reports/ALL_RESULTS_AND_REFERENCES.jsoncontains6newrecords15refs66diagnosticsandfilesmanifest.Waituserdecision,donotautomaticallychangeformula/tau/MLP,seedsorcollab.Resumepaperwriting/figuresonlywhenuserasks.
'''
for p in [ROOT/'CURRENT_RESEARCH_STATE.md',Path('E:/Z/CURRENT_RESEARCH_STATE.md')]:
 with p.open('a',encoding='utf-8') as f:f.write(note)
for name in ['pubmed_transfer_collect_metadata.py','pubmed_transfer_analyze.py','pubmed_transfer_verify.py','pubmed_transfer_write_report.py','pubmed_transfer_closeout.py']:shutil.copy2('E:/Z/'+name,str(A/name))
print(json.dumps(dict(state='CLOSEOUT_COMPLETE',new_training_after_collection=False,test_opened=False,archive=str(A))))
