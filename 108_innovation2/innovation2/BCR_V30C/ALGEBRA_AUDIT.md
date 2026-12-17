# Exact BCR/PBD algebra

For P=P3>=2, S_u=sum c_u² and D_u=P²/S_u. Hence C_u=(S_u-P)/(P(P-1))=(P/D_u-1)/(P-1), and D_u=P/[1+(P-1)C_u]. Both endpoints obey this formula.

Old PBD gives log1p(m),log1p(d), where m=(D_u+D_v)/2 and d=abs(D_u-D_v). Decode m,d and the unordered pair D=m±d/2, then apply C. Conversely BCR mean and absolute difference reconstruct the unordered C pair; use the inverse to recover m,d and the original PBD feature. For P=0 both descriptors are zero; for P=1 BCR=0 and PBD=[log2,0]. Therefore the joint descriptors (P3,PBD) and (P3,BCR) have identical structural information. BCR alone does not determine P3; equivalence to PBD alone is not asserted.

In closed form, q=m²-d²/4>0: Cmean=[P*m/q-1]/(P-1), Cbalance=P*d/[(P-1)*q].

Finite-distinct-path collision is an established concentration statistic, not claimed mathematically novel. Performance over PBD can reflect the nonlinear input transform, scaling or representation bias. A6 is an extra generic invertible bounded transform of staticP3/P4; it does not establish all nonlinear parameterizations equivalent. Exact GRAPH/P3 within-stratum variation establishes variation beyond those summaries, not new information beyond the complete original graph.

Float64 direct and inverse mapping audits are in feature READY records; float32 storage has ordinary quantization. No test labels used.
