# Candidate second-order semantic background contrast (L3-SOC)

Task L3_SECOND_ORDER_CONTRAST_COLLAB_20261019,workspaceDCDLP-main. New user-requested strengthening selected after three independent agent reviews and primary literature check. OriginalL3/oldresults unchanged. No test,newgraphsplit,figures or manuscript changes.

## Method fixed before training

Unit-normalized raw nodeattributes x. On G minus candidate edge, let barx_i be the arithmetic mean of neighbor vectors and C_i=E[xxT]-barx_i barx_iT be the POPULATION centered covariance. Empty/single-neighbor covariances exactly0. This differs from the L2-normalized neighbor aggregate in originalL3; don't call it a Welch statistic.

Four candidate-conditioned variances:
a=xuT Cu xu, b=xvT Cv xv, c=xuT Cv xu, d=xvT Cu xv.
self=(a+b)/2,cross=(c+d)/2.
s=cross-self=-.5trace[(xu xuT-xv xvT)(Cu-Cv)].
Features: [s,s/(1e-8+self+cross)]. Ratio in[-1,1],all-zero covariance yields0. Preserve original cos/r head and originalr inL2router. Add a separate zero-output-initialized33parameter2->8ReLU->1 residual; originalweights train jointly in newfits from pairedoriginal initialization,oldcheckpoints untouched.

This is distributional information beyond first moments,not an independent nativehypergraph observation. Starhyperedges provide a set interpretation,not a claim covariance is hypergraph-unique. No claim of first variance/moment pooling.

## Fixed arms and capacity

OriginalProposed33semantichead reference reuse3seed5/20outputs. Fifteen new20epochfits,5arms×seeds0/1/2:
1. SOC: originalmodel+new[s,s_norm]33head.
2. CAPACITY: originalmodel+duplicated[cos,r]33head.
3. FOUR_MOMENT_MLP: originalmodel+ordinary33parameter4->4ReLU->2ReLU->1 on EXACT[a,b,c,d]. Symmetrize prediction .5*(f(a,b,c,d)+f(b,a,d,c)); shareweights. Tie trainingnormalization of a/b andc/d,so normalization commutes withswap. This is a strong equal-information control,not just oldfourfirstinnerproducts.
4. VARIANCE_MAG: originalmodel+33head[log1p(v_u+v_v),log1p(abs(v_u-v_v))],where v_i=Var_neighbor((xu-xv).xw). Tests general directionaldispersion without signed cross/selfbackgrounddifference.
5. SHUFFLED_AXES: originalmodel+same33head[s_perm,s_perm_norm],with covariance semanticcoordinates permuted by ONE fixed nonidentitypermutation,while endpoint directions heldfixed. Equivalent to querying originalcovariance with permuted endpointdirection only. Preserves covarianceeigenvalues/trace,counts and candidate-local masking; breaks coordinatealignment. Does NOT permute nodeattributes andcovariance simultaneously,which would beidentity. Not a node-correspondence shuffle; report this limitation and actualfeaturechange.

Allnewmodels39961totalparams,1814added beyond38147NCNChost,33beyond39928originalProposed. No pads/unreadableaddedparameters. MLPuses2smallforwards; sameparameters,not identicalarithmeticcost. Everynewheadfinalweight/biaszero; sameinitialhost/R/G/P/router/originalL3 perpairedseed. NewMLPhiddenwidths nottuned.

## Same experiment protocol

ogbl-collab officialtime split and SAMEtrain/validationcandidates/schedules fromPAPER_OGBL_COLLAB_20261019. 20epochs finalcheckpoint primary;5epoch secondary. AuthoradaptedNCNC64dimsettings,AdamLRhost.0082/predictor.0037,batch8192,maskinputTrue,uniformfixedtrainnegativepoolpersameoriginalseed. Standardization ONLY trainingpositive+seednegativeoccurrences. No labels in featuredesign, no valstatistics in normalization. No bestepoch/seedselection or freshpartition.

Primary officialfull-validationHits50,secondaryHits10/20/100,global_poolMRR,CE,AUC,AP. Same60084positive/100000sharednegativepool; don't mix Link-MoEcalibrationtailoroldcitation1:20MRR. Lowdegree=min masked endpointdegree<4,predefined; rank every positiveagainst SAMEfullnegativepool. Fullmacro results andperseedpairedcontrasts retained.

## Feasibility and minimal controls

Compute full128dim EXACTfourquadraticforms,notrandomprojection or sampledneighbors. GPUchunkCSRneighborprojections sum/sumsq,masktarget BEFORE count/mean/variance. Bound neighboroccurrencesperchunk to131072 andcandidateblock to8192/combineddegreebudget500000. No denseN×128²cache,no reference-neighborhoodmatching; fullpopulationfeaturesdefined includingisolates.

Beforefitting: compareGPUfeaturestobruteforceNumPycovariances onsmallgraphs;freshG-minustarget;symmetry;degree0/1;finite/nonnegativevariances;normalizedratio bound;constructsamegraph/degree/cos/firstmean/originalr/fourfirstinnerproducts/ordinaryvariance but s=±.36counterexample. Verify33parametercounts,MLPsymmetry aftertiedscaling,initialzerohead. Report populationvariation/correlations/shufflepower. Do not repeatSCESC's arbitrarycoveragegate: zero covariance is valid absence ofdistributionevidence,notmissingreference.

Preregister practicalretention: useful observedmetric/datasetgain canbe retained scoped; mainHits50 and secondaryHits10reported separately. StrongmechanismGO needspositivepairedmean and>=2/3wins forSOC vsoriginal,CAPACITY,FOUR_MOMENT_MLP,VARIANCE_MAG andeffectiveSHUFFLED_AXES onthe SAME namedmetric. Failure ofthe handcrafteddifferencevsMLP narrowsclaim tosecondorderinformation ratherthan deletingoverallgain. No automaticrescue,newcandidate,seedextension,test ormanuscript after15fits. NoveltyNOT_CONFIRMEDuntiladditionalreview.

## Resource

V10016GiB,40CPU;GPUpreprocess first,then up to3workers with>=4.5GiBfreeadmission,>=2GiBdiskreserve. Raw10float32moments≈177MiB for4636534keys;finalcheckpoints/scores<150MiBexpected. Reuseexistingpersistentdatasets andRAMRtoken cache; no deletion requiredunless measuredspacefails. Stopforegroundonceactualtrainingstable;userretrieveswhenfinished.
