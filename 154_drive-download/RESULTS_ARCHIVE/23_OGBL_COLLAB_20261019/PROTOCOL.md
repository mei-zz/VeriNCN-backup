# OGBL-COLLAB: frozen-method transfer, first-stage validation

Task: PAPER_OGBL_COLLAB_20261019. Workspace: DCDLP-main.

## Ordered scope

1. Official ogbl-collab time split; Proposed / NCNC / author BUDDY.
2. Subsequently implement the complete Link-MoE comparison, preserving its multi-expert dependencies. Source is staged now; it is not replaced by the earlier Link-MoE-style three-expert diagnostic.
3. Inspect original L3 failure cases before considering adaptive background correction. No adaptive-L3 code or tuning in this task.

## Frozen before validation

- Seeds0,1,2; train20epochs, fixed checkpoints5/20,20primary. Nine full fits; no early stopping or sweep. This is bounded transfer, not a claim to reproduce fully tuned published OGB scores. Further budgets/seeds require an explicit continuation, not automated rescue.
- Official train/validation files only. No historical or new test scoring; no test split deserialization. Same official validation positive edges and the full shared official negative pool for every method. Primary official Hits@50; secondary Hits@10/20/100, AUC, AP, CE. `global_pool_mrr` ranks each positive against the shared pool and is not citation-graph 1:20 MRR or the official primary metric.
- Train-only unweighted simple graph, no validation edges as input. OGB edge timestamps/multiplicity/weights are not features in this first shared protocol. Official train occurrences retained; graph duplicates coalesced. No edge-year restriction beyond official split.
- One uniform train-nonedge per train occurrence, fixed pool separately for each seed, shared across all three models for20epochs. No validation/test-label filtering of training negatives. No reuse of evaluation negatives as the training population.
- NCNC host follows author collab configuration: GCN64,one message layer,layer norm,residual, xdropout.25,tail.05,gnndrop.1,gnn edge dropout.25; predictor hidden64,3layers,dropout.3,probscale2.5,offset6,pt.1,alpha1.05,LRs.0082/.0037. Train batch8192 is a disclosed memory adaptation from author65536; same on Proposed and NCNC, not a selected score setting. Completion splitsize131072 changes execution memory only. Exact completion, no neighbor cap.
- Proposed = retained CONTRAST_JOINT on this collab NCNC host, not the old D_CONTEXT gate. Frozen R75/G75/P75,gate1523,L3head33,total1781added parameters. Original lambda=1. Initialization paired with NCNC. R raw stars/ECDF and mean/max unchanged; identical tokens may be multiplicity-compressed, with weighted mean and unweighted maximum over distinct tokens. No token/path sampling/cap. Independent toy reconstruction, pooling and symmetry sanity precede training.
- G is the existing exact frozen GRAPH adapter, P is exact PBD. The richer gate uses the same10 pair summaries+r+12 structural inputs. Per-seed standardization fit on training occurrence features only. Candidate auxiliary target deletion per positive; official NCNC batch-positive mask retained. BUDDY uses exact candidate-local target-deleted sketches and normalized endpoint features, as in existing adapter.
- BUDDY uses pinned upstream class3562d94a07d1166faa0949030824bf75ad9bb2c4,hidden1024,2hashhops,minhash128,HLLp8,SIGN0,dropouts.5,Adam1e-4,batch1024. This is the frozen adapted BUDDY recipe, not a tuned collab leaderboard reproduction.
- Save all fixed validation scores, checkpoints, per-epoch loss/time/peak memory, all arms/seeds. No figures/manuscript changes.

## Resource and storage

V10016GB,40CPU,~126GiB RAM. CPU exact-feature preprocessing runs alongside GPU host fitting. Admission considers live free VRAM and measured pilot use; no excessive GPU process count. Heavy derived feature arrays may use a scoped /dev/shm cache with a project symlink, never datasets; volatile cache must be regenerated after reboot. Disk reserve>=2GiB; budget and paths recorded. Existing datasets/dependencies/source are preserved. Historical checkpoint/cache duplicates are removed only after local byte-count/SHA256 verification and a per-file removal manifest.

OGB official zip121625147bytes (~116MiB), expanded161936304bytes (~154MiB); input arrays, feature arrays, derived tokens, sketches and final outputs are budgeted separately. Local download/upload is allowed where server networking fails. Checkpoints5/20 gzip-compressed; new data/results are not automatically deleted.

## Link-MoE next stage

Pinned https://github.com/ml-ml/Link-MoE commit279872bc45776a396fbf22840d6a27d02e68b2f7. Official source requires multiple pretrained expert prediction files and graph heuristics; its README full collab recipe includes NCNC,NeoGNN,BUDDY,MLP,n2v,SEAL,GCN,NCN. The current3-model run does not fulfill that complete dependency set. After first-stage results, prepare the missing expert predictions and a fair validation-only gate protocol; keep it separate from adapted-gate diagnostics. No silent substitution or accidental test-reading in upstream main.py.

Sources: https://ogb.stanford.edu/docs/linkprop/#ogbl-collab ; https://github.com/GraphPKU/NeuralCommonNeighbor ; https://github.com/melifluos/subgraph-sketching ; https://github.com/ml-ml/Link-MoE
