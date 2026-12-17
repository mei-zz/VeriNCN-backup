import json,sys,shutil
from pathlib import Path
sys.path.insert(0,'E:/Z')
from v35a_ssh import connect
ROOT=Path('E:/我的资料库/Documents/Downloads/DCDLP-main');A=Path('E:/Z/后续实验结果_20261018/30_L3_WITNESS_CONTRAST_20261020');R='/home/ubuntu/DCDLP-main/L3_WITNESS_CONTRAST_20261020'
d=json.loads((A/'LATEST_STATUS.json').read_text());assert d['status']['state']=='RUNNING' and d['preflight']['state']=='PASS';assert any(r.get('epoch',0)>=2 for r in d['progress'].values())
(A/'STABILITY_SNAPSHOT.json').write_text(json.dumps(d,indent=2))
h='''# C2C HANDOFF

STATUS: RUNNING_STABLE
TASK: L3_WITNESS_CONTRAST_20261020
WORKSPACE: DCDLP-main
OLD_SOC_ATTRIBUTION: USER_STOPPED,51/60complete,allfilespreserved
MULTI_AGENT_DIAGNOSIS: SOC compression/optimization explanations plausible,not established causes
NEW_DIRECTION: same-neighborhood cross-vs-self nonlinear witness evidence with directional imbalance
DATASETS: Cora,CiteSeer,exploratoryselection
SCREEN: 4arms×2datasets×3seeds=24trajectories,20epochs
CONTROLS: LINEAR_PAIR,FOUR_LME,SHUFFLED_AXES;NO_SOC/CAPACITYreused
CONTINUATION: onlyqualifyingdataset,all4arms/3seeds,sameAdam/RNGto100
TEMPERATURE: training-edgecosstdclipped[.02,.2],nosweep
PREFLIGHT: exactGPU/bruteforce/targetdelete/swap/covariancecounterexamplePASS,4actualgradientsPASS
INDEPENDENT_IMPLEMENTATION_REVIEW: no execution-blocking defect found
SERVER: 10.16.126.245,mei_env
NEW_TEST_ACCESS: NO
NEW_SPLIT: NO
OLD_METHODS_MODIFIED: NO
FIGURES_GENERATED: NO
MANUSCRIPT_MODIFIED: NO
NOVELTY: UNCONFIRMED,attention/poolingpriorartdisclosed
NEXT_EXPECTED_STEP: RETRIEVE_SCREEN_AND_CONDITIONAL100RESULTS

Stable detached launch only,not a claim of predictive improvement. See README_运行与取结果.md,PROTOCOL.md,多Agent根因分析与执行决定.md andSTABILITY_SNAPSHOT.json. No automatic newcandidate or temperature rescue aftercompletion.
'''
(A/'C2C_HANDOFF.md').write_text(h,encoding='utf-8')
stopnote='''

## User stops remainingSOC and authorizes one boundedL3 improvement — 2026-10-20

User explicitly asks stopremainingSOC rather than spendhours waiting,agentsdiagnoseandmainexecutesnextimprovement. SOC_ATTRIBUTION100_20261020 USER_STOPPED at51/60:45citationcontrols+6collabcomplete;controllerand2owncollabworkersSIGTERMnormalexit,noSIGKILL,nodeletion.7unstartedremainunrun. USER_STOP_RECORD.jsonin29authoritative;olderRUNNINGandpartialprogressarehistorical. OriginalL3andallcompletedexternalpositivesretained.

ThreeagentsdiagnoseSOCcapacityconfounding/signedcompression/optimizationinteractionasplausible,notprovedcauses. Twofavorlogmeanexpneighborcross-selfevidence,onefinite-frequencyMMD. Mainselectsformerplusdirectionalimbalance,notlambda/variance/gate/newnegativepolicy. Independentimplementationreviewpassed. Methodnotclaimednovelattention/density/likelihood;LPFormer/PNApriorartdisclosed.

ActiveL3_WITNESS_CONTRAST_20261020 on10.16.126.245/mei_env. RetainNO_SOCfulloriginalL3host,add33parameterWITNESS[mean(du,dv),abs(du-dv)],du=Fu(v)−Fu(u),F=tau*logmeanexp(unitattributeneighborcos/tau),targetdeleted. tau=clip(train-edgecosstd,.02,.2),nosweep. ControlsLINEAR_PAIRsameformarithmean,FOUR_LME33symmetrichead,SHUFFLED_AXES33. Reuse29NO_SOC/CAPACITY. Cora+CiteSeerexploratoryselection,3seeds:24new20epochtrajectories. Onlydatasetswithsame-metricfavorablemeanand>=2/3winsvsbothNO_SOCandCAPACITYcontinueall4arms/3seedsfromsame20checkpointAdam/RNGtofixed100. Noqualifyingdatasets=>COMPLETEwithoutlongruns. Up to24trajectories,not48independentfits;noautomaticcollab/temperaturetuning/newvariant.

Exactfeatureprecheck/bruteforce/targetdeletion/swapandwholemean-covariancesamecounterexamplePASS;4realgradientchecksPASS,actualepochsadvance. FeaturecoverageCora~93%bothnonempty,nonlinearresidualnonzero;highcorrlinear~.94requiresLINEARcontrol. NewheadcapturescompleteprojecteddistributionviaLME,butdegree1islinear;trackneff/maxweights. Up to6smallgraphworkers,VRAMadmission. Free4.7GiB,under1.5GiBmaximumnewoutputprojected,2GiBreserve;noDeletion. LocalGit+remotepath/layout/sourcehashidentityPASS,remoteno.gitdisclosed. No test,newsplit,oldresultmodification,figuresormanuscript.

ArchiveE:/Z/后续实验结果_20261018/30_L3_WITNESS_CONTRAST_20261020;readREADME_运行与取结果.md,PROTOCOL.md,多Agent根因分析与执行决定.md,C2C_HANDOFF.md,STABILITY_SNAPSHOT.json. Runtime/home/ubuntu/DCDLP-main/L3_WITNESS_CONTRAST_20261020;sourceROOT/samename. E:/Z/witness_server.py status/fetch. Foregroundmonitoringstopsafterstability;userwillrequestresults. Do not restartold29queueorblindlyextendnewcandidate.
'''
for p in [ROOT/'CURRENT_RESEARCH_STATE.md',Path('E:/Z/CURRENT_RESEARCH_STATE.md')]:
 with p.open('a',encoding='utf-8') as f:f.write(stopnote)
old=Path('E:/Z/后续实验结果_20261018/29_SOC_ATTRIBUTION100_20261020')
(old/'USER_STOP_HANDOFF.md').write_text('# USER STOP — 2026-10-20\n\n51/60完成后按用户要求停止剩余训练；两活动任务正常SIGTERM，无删除，保留中间检查点。旧状态文件已标记USER_STOPPED。后续改进转实验30；不要恢复本队列。详见USER_STOP_RECORD.json。\n',encoding='utf-8')
for name in ['witness_server.py','witness_setup.py','witness_finish_handoff.py']:shutil.copy2('E:/Z/'+name,str(A/name))
c=connect()
try:
 s=c.open_sftp()
 for name in ['C2C_HANDOFF.md','多Agent根因分析与执行决定.md','README_运行与取结果.md','STABILITY_SNAPSHOT.json']:s.put(str(A/name),R+'/reports/'+name)
 for name in ['reports/SANITY.json','reports/PREFLIGHT_COMPLETE.json']:
  p=A/name;p.parent.mkdir(exist_ok=True,parents=True);s.get(R+'/'+name,str(p))
 for ds in ['cora','citeseer']:
  p=A/'feature_audits'/ds;p.mkdir(exist_ok=True,parents=True)
  for name in ['READY.json','norms.json']:s.get(R+'/cache/'+ds+'/'+name,str(p/name))
 s.close()
finally:c.close()
print(json.dumps(dict(state='STABLE_HANDOFF_SAVED',live_status=d['status'],old_stopped=51,test_opened=False)))
