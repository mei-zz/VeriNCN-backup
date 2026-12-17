import json,shutil,sys
from pathlib import Path
sys.path.insert(0,'E:/Z')
from v35a_ssh import connect
ROOT=Path('E:/我的资料库/Documents/Downloads/DCDLP-main');A=Path('E:/Z/后续实验结果_20261018/32_L3_WITNESS_PUBMED_TRANSFER_20261020');R='/home/ubuntu/DCDLP-main/L3_WITNESS_PUBMED_TRANSFER_20261020'
d=json.loads((A/'LATEST_STATUS.json').read_text());assert d['status']['state']=='RUNNING' and d['preflight']['state']=='PASS';assert any(v['epoch']>=2 for v in d['progress'].values())
(A/'STABILITY_SNAPSHOT.json').write_text(json.dumps(d,indent=2))
h='''# C2C HANDOFF

STATUS: RUNNING_STABLE
TASK: L3_WITNESS_PUBMED_TRANSFER_20261020
WORKSPACE: DCDLP-main
USER_AUTHORIZATION: explicitstartofpreviouslyproposed6fitPubMedtransfer
WORKSPACE_VERIFICATION: PASS,localGit+remoteprojectlayout/path/sourcehashes
REMOTE_GIT: absent_runtimedeployment_disclosed
SERVER: 10.16.126.245
ENVIRONMENT: mei_env
DATASET: PubMed,existingvalidation
NEW_ARMS: WITNESS,FOUR_LME
SEEDS: 0,1,2paired
NEW_TRAJECTORIES: 6
TRAINING_EPOCHS: fixed100frominitialization,no20promotion
REUSED_PRIMARY_REFERENCES: NO_SOC,CAPACITY,6recordsfrom29
REUSED_CONTEXT: SOC,NCNC,BUDDY,9recordsfrom28
FORMULA_AND_TEMPERATURE_RULE: unchangedfrom30
PUBMED_TAU_TRAIN_ONLY: 0.1672787552346759
PREFLIGHT: exactcacheand2actualgradientstepsPASS
NEW_TEST_ACCESS: NO
NEW_SPLIT: NO
HISTORICAL_SOURCES_MODIFIED: NO
FIGURES_GENERATED: NO
MANUSCRIPT_MODIFIED: NO
OLD29_QUEUE: remainsUSER_STOPPED
NEXT_EXPECTED_STEP: RETRIEVE_ALL6_AND_REVIEW_TRANSFER_SCOPE

Read README_运行与取结果.md,PROTOCOL.md,SOURCE_FREEZE.json,STABILITY_SNAPSHOT.json. Stopforegroundmonitoringafterstablelaunch. Resultdirectoryconfirm/pubmedislegacyfoldername;100epochsstartfrominitializationandarenotblindconfirmation. Noautomaticcollab,tauchange,newformulaorseedextensionafter6fits.
'''
(A/'C2C_HANDOFF.md').write_text(h,encoding='utf-8')
note='''

## User-approved fixed PubMed WITNESS transfer running — 2026-10-20

User explicitly said开始下一步afterproposalPubMedWITNESS+FOUR_LMEeach3seeds100epochs=6newtrajectories.NO_SOC/CAPACITY6referencesreusedfrom29;SOC/NCNC/BUDDY9contextrecordsfrom28notretrained. ActiveL3_WITNESS_PUBMED_TRANSFER_20261020 on10.16.126.245/mei_env. Frozen30formula,temperaturealgorithmand33parameterheads,originalL1/L2/L3host,existing100negativepool/optimizer/batch/masking/initretained. Wrapperredirects30moduleHEREandactivearms/datasetinmemoryonly,notoldfiles. NewPubMedtemperature0.1672787552346759fittrain-edgecosstdalgorithm,nosweep.

Fixed100frominitialization,20onlyintermediate,noceilingmetricpromotion.11validationpointsplusbestseparate,sixmetrics/rawscores/lowdegreegroups/branchprobes/20/50/100Adam-RNGweightsretained. Reusedlegacyfolderconfirm/pubmeddoesnotmeanblindconfirmationorscreenresume;resultmetadatarecordsprotocolrole/startfrominitialization. No test,newsplit,newformula,oldresultmodification,figuresormanuscriptchanges.Old29stillUSER_STOPPED,notresumed.

WorkspaceidentityPASSlocalGit+remoteprojectlayout/path/necessarysourcehashes;remoteno.gitdisclosed. Initialdisk3.6GiB,newoutputs+cacheestimated<600MiB,2GiBreserve,nodeletion. Up to4VRAMadmittedworkers,12secstagger. ExactPubMedcacheprepared79.5sec,trainnewfeaturestdnonzeroandnonlinearresidualnonzero;2actualgradientchecksPASS. Stablelaunchsnapshot4active,seed0WITNESSepoch10,FOURepoch3,GPU88%,noerrors.STABILITY_SNAPSHOT.jsonishistoriclaunch,notlivecompletionstate. Stopforegroundmonitoringnow.

ArchiveE:/Z/后续实验结果_20261018/32_L3_WITNESS_PUBMED_TRANSFER_20261020;readREADME_运行与取结果.md,PROTOCOL.md,C2C_HANDOFF.md. Runtime/home/ubuntu/DCDLP-main/L3_WITNESS_PUBMED_TRANSFER_20261020;localsourceROOT/samename. E:/Z/pubmed_transfer_server.py status/fetch. COMPLETErequires6/6. Onretrievalreportfixed100first,allperseedandpairedvsNO/CAP/FOUR,externalcontext,bestvalidationseparate,andpositive/negativeCEdecomposition.Noallmetric/significancegate;CEnegativeclassbenefitnotrankingmechanism. Finish6regardlessresult,thenstop,noautomaticcollab/tau/newcandidate.
'''
for p in [ROOT/'CURRENT_RESEARCH_STATE.md',Path('E:/Z/CURRENT_RESEARCH_STATE.md')]:
 with p.open('a',encoding='utf-8') as f:f.write(note)
for name in ['pubmed_transfer_setup.py','pubmed_transfer_server.py','pubmed_transfer_finish_handoff.py']:shutil.copy2('E:/Z/'+name,str(A/name))
c=connect()
try:
 s=c.open_sftp()
 for name in ['C2C_HANDOFF.md','README_运行与取结果.md','STABILITY_SNAPSHOT.json']:s.put(str(A/name),R+'/reports/'+name)
 for name in ['reports/PREFLIGHT_COMPLETE.json','reports/REFERENCE_RESULTS.json']:
  p=A/name;p.parent.mkdir(exist_ok=True,parents=True);s.get(R+'/'+name,str(p))
 p=A/'feature_audits/pubmed';p.mkdir(exist_ok=True,parents=True)
 for name in ['READY.json','norms.json']:s.get(R+'/cache/pubmed/'+name,str(p/name))
 s.close()
finally:c.close()
print(json.dumps(dict(state='STABLE_HANDOFF_SAVED',status=d['status'],progress=d['progress'],test_opened=False)))
