# Link-MoE on collab: named two-expert adaptation

Task PAPER_LINKMOE_COLLAB_20261019. Workspace DCDLP-main,10.16.126.245,mei_env.

This is the author's actual Link-MoE architecture/training objective, with the explicitly named NCNC20+BUDDY20 expert subset. It is NOT the complete eight-expert collab README recipe and NOT the old R/G/P gate diagnostic. Do not mark the full multi-expert external benchmark complete. Do not use Proposed as an expert in its own comparator.

Pinned upstream commit279872bc45776a396fbf22840d6a27d02e68b2f7. Extract mlp_model from gnn_model.py, mlp_score/train/test_edge from main.py via AST unchanged; avoid upstream entrypoint which unconditionally reads test. Train loss is author pos_loss+10*neg_loss. No loss-weight sweep, no score normalization or balanced-loss rescue.

Reuse ogbl-collab seed0/1/2 fixed20epoch validation logits from NCNC and BUDDY. No backbone retraining. Feature branch: raw128D endpoint attribute product. Structure branch: canonical endpoint target-deleted degrees and exact CN/AA/RA from the original train graph; five inputs. Candidate alignment and degree column construction explicitly correct, not the upstream stack/reshape indexing bug. No Katz/PPR/SP features in this named resource-bounded adaptation. Original expert graph/training protocols remain fixed.

Author ratio0.8: fit gate using the first80%of official validation positive/negative arrays, evaluate only remaining20%, with identical slicing on scores/features. This is internal calibration of the existing validation population, not a new graph split, fresh holdout or independent confirmation. No test opened. No complete-validation result mixing fitted and held-out labels. All four fixed baseline scores (NCNC,BUDDY,Proposed,unweighted mean of NCNC+BUDDY logits) are re-tabulated on the exact SAME evaluation tails. Tail negatives20000 differ from the original100000pool; never directly compare tailHits50 to the full-validation results.

Primary fixed final800gateepoch Hits@50; secondary fixed200checkpoint, Hits10/20/100, global_pool_MRR, CE,AUC,AP. No early stopping, no best-epoch or seed selection, all3seeds reported. Two64D,2layer MLP branches; concatenate128D into one linear2-expert softmax. Dropout0,AdamLR.001,weightdecay0. Upstream train_batch_size actually specifies approximate batches/epoch: pass8, giving ~6009positive/~10001negative examples per step; document this execution interpretation instead of claiming60048examples per minibatch. Save training losses,time,parameter count,final/budget200scores and gate weights.

Upstream test_edge returns sigmoid probabilities. Evaluate ranking/AUC/AP using those probabilities; CE computed as probability binary cross entropy, never as sigmoid(probability). Base models use saved raw logits. No test inputs/predictions, model changes, adaptiveL3, plots or manuscript updates.

Next: compare on like-for-like tails; preserve limitations of reduced expert/feature roster and calibration labels. Full Link-MoE needs remaining author expert predictions and Katz/PPR/SP features and stays pending. Original collab experiment shows20epoch Hits50 belowNCNC but top10/AUC positive; this alone does not isolate L3. Do not implement adaptive lambda from that aggregate result.
