# 60号训练策略验证已完成：NO_GO for adding KD as a core L3 method

24/24 fits finished on four servers. Cora and PubMed used the existing split, three paired seeds and four matched training arms. Test stayed sealed; inference architecture and parameters were unchanged.

The ranking distillation candidate failed the predeclared GO gate: it did not beat both supervised controls by the target margin on both datasets. In particular Cora margin-KD−augmentation was−0.000309, while PubMed margin-KD−clean-continuation was−0.000238. Ordinary augmentation gave Cora+0.002382 (3/3) but PubMed−0.000905 (1/3); both query-bootstrap intervals cross0. The prior52 robustness-AP result remains separate.

See FINAL_ANALYSIS.md for full MRR, Hits@1, AUC, AP, seed values, paired query intervals, compute cost, literature overlap and decision. SCORE_REPLAY max error 2.22e-16. Final decision NO_GO; stop this distillation branch and preserve all outcomes.
