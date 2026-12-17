# C2C scientific review before execution

## Inputs reviewed

- Frozen L3: PAPER_CONTEXT_CONTRAST_20261017/experiment.py,contexts/features.
- Current full collab host/data/sampler/evaluator: PAPER_OGBL_COLLAB_20261019/runner.py andPROTOCOL.md.
- Adaptive-lambda code and archive25 complete results, paired eightmetrics andlambda distributions.

OriginalL3is retained. Adaptive-lambda primary20epoch failed to exceed fixedlambda1 across allmeanmetrics; its extra conditional variation was real, but near-constant shuffle versions performedbetter. SCESC must therefore add a genuinely different counterfactual reference, not learn another multiplier ofb or hide extra capacity.

## Algebra and identifiability risks

SCESC excess = r + delta_null, delta_null=.5*(xu-xv).(mu_u-mu_v). If mu_u=mu_v,delta=0 and feature collapses to r. If conditional nulls are approximatelyalpha*x_i plus a common offset, correction can collapse into a cosine/degree function. If matching exactly reproduces actual neighborhood means, excess can collapse tozero. A large correction variance alone can also beMonteCarlo noise. All four risks have predeclared diagnostics.

The null remains deterministic/stochastic processing of observed graph+attributes; it does not create independent hypergraph information. No novelty/priority claim is inferred from this experiment.

## Leakage and masking review

Conditional reservoirs and samples use onlytrainadjacency,nodefeatures and fixed seeds. No label is consulted in degree/cosine matching, null estimates or feature scaling. Existingvalidation populations are used only as unlabeled feature-population feasibility checks before neural fitting; no validation metric is used to tune the null.

Remove candidate edge before constructing observed neighborhoods. Excludeanchor,counterpart andremainingneighbors fromreferencepool. Actual/reference neighbor degree changes from target removal affect onlythe two endpoints, which areexcluded fromremaining neighbors/referencevertices; fixed global degreepools withbothendpointsfiltered therefore implement the masked degree conditions correctly. Fresh masked-graph toyrebuildchecks test this claim directly.

Reference counts are exact asSETS; drawnormalization before averaging is essential. Binned degree/cosine matching is explicitlyapproximate distribution matching, not exactdegree/cosine equality. Failedstrata are notsilentlycoarsened orfilled.

## Minimal execution rationale

CPU-only toy+4096pair reference feasibility first. Predeclaredsupport/noise/redundancy gates decide whether fullcache+12neuralfits are justified. A failedgate yieldsNO_GO without anytraining. All numerical feature and failure evidence is preserved; no threshold/proposal-size/Krescue.

If pass,originalL3reference reused; SCESC,extra-capacity,coordinate-shuffledbackground,four-dotMLP each3seeds/20epochs. Alladdedheads33parameters; fullL3 retained. MainHit50full100000negative pool andlowdegree<4fixed beforehand. Othermetrics/exploratory signals reportedwithout changingmainbudget. ConditionalGO is a bounded developmentdecision,not independentconfirmation or proof ofunique mechanism.

## C2C stage state

REVIEW: COMPLETE
NULL_SPECIFICATION: FROZEN
FEATURE_PRECHECK: EXECUTING
NEURAL_TRAINING: NOT_STARTED
OLD_TEST_ACCESSED: NO
HISTORICAL_METHODS_MODIFIED: NO
NEXT_STAGE: READ_PRECHECK_GATES_BEFORE_TRAINING
