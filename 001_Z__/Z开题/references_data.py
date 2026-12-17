# -*- coding: utf-8 -*-
"""Verified 37 GB/T 7714-2015 references for the proposal."""

REFERENCES = {
    # --- Core & Evaluation Protocols ---
    "edgebank": "Poursafaei F, Huang S, Pelrine K, et al. Towards better evaluation for dynamic link prediction[C]//Advances in Neural Information Processing Systems (NeurIPS). New Orleans: Curran Associates, 2022, 35: 32928–32941.",
    "tgb": "Huang S, Poursafaei F, Danovitch J, et al. Temporal graph benchmark for machine learning on temporal graphs[C]//Advances in Neural Information Processing Systems (NeurIPS). New Orleans: Curran Associates, 2023, 36: 2056–2073.",
    "tgbseq": "Yi L, Peng J, Zheng Y, et al. TGB-Seq benchmark: challenging temporal GNNs with complex sequential dynamics[C]//International Conference on Learning Representations (ICLR). Singapore: OpenReview, 2025.",
    "liben": "Liben-Nowell D, Kleinberg J. The link-prediction problem for social networks[J]. Journal of the American Society for Information Science and Technology, 2007, 58(7): 1019–1031.",
    "lu2011": "Lü L, Zhou T. Link prediction in complex networks: a survey[J]. Physica A: Statistical Mechanics and its Applications, 2011, 390(6): 1150–1170.",

    # --- Surveys & Foundational Temporal Graph Learning ---
    "kazemi": "Kazemi S M, Goel R, Jain K, et al. Representation learning for dynamic graphs: a survey[J]. Journal of Machine Learning Research, 2020, 21(70): 1–73.",
    "longa": "Longa A, Lachi V, Santin G, et al. Graph neural networks for temporal graphs: state of the art, open challenges, and opportunities[J]. Transactions on Machine Learning Research, 2023.",
    "zou2025": "邹慧琪, 史彬泽, 宋凌云, 等. 基于图神经网络的复杂时空数据挖掘方法综述[J]. 软件学报, 2025, 36(4): 1811–1843.",
    "du2024": "杜雪盈, 刘名威, 沈立炜, 等. 面向链接预测的知识图谱表示学习方法综述[J]. 软件学报, 2024, 35(1): 87–117.",

    # --- Discrete Snapshot & Continuous-Time Memory / Sequence TGNNs ---
    "dysat": "Sankar A, Wu Y, Gou L, et al. DySAT: deep neural representation learning on dynamic graphs via self-attention networks[C]//Proceedings of the 13th International Conference on Web Search and Data Mining (WSDM). Houston: ACM, 2020: 519–527.",
    "evolvegcn": "Pareja A, Domeniconi G, Chen J, et al. EvolveGCN: evolving graph convolutional networks for dynamic graphs[C]//Proceedings of the AAAI Conference on Artificial Intelligence (AAAI). New York: AAAI Press, 2020, 34(4): 5363–5370.",
    "jodie": "Kumar S, Zhang X, Leskovec J. Predicting dynamic embedding trajectory in temporal interaction networks[C]//Proceedings of the 25th ACM SIGKDD International Conference on Knowledge Discovery & Data Mining (KDD). Anchorage: ACM, 2019: 1269–1278.",
    "dyrep": "Trivedi R, Farajtabar M, Biswal P, et al. DyRep: learning representations over dynamic graphs[C]//International Conference on Learning Representations (ICLR). New Orleans: OpenReview, 2019.",
    "tgat": "Xu D, Ruan C, Korpeoglu E, et al. Inductive representation learning on temporal graphs[C]//International Conference on Learning Representations (ICLR). Addis Ababa: OpenReview, 2020.",
    "tgn": "Rossi E, Chamberlain B, Frasca F, et al. Temporal graph networks for deep learning on dynamic graphs[EB/OL]. (2020-06)[2026-11-26]. https://arxiv.org/abs/2006.10637.",
    "apan": "Wang X, Lyu D, Li M, et al. APAN: asynchronous propagation attention network for real-time temporal graph embedding[C]//Proceedings of the 2021 International Conference on Management of Data (SIGMOD). Xi'an: ACM, 2021: 2628–2638.",
    "graphmixer": "Cong W, Zhang S, Kang J, et al. Do we really need complicated model architectures for temporal networks?[C]//International Conference on Learning Representations (ICLR). Kigali: OpenReview, 2023.",
    "dygformer": "Yu L, Sun L, Du B, et al. Towards better dynamic graph learning: new architecture and unified library[C]//Advances in Neural Information Processing Systems (NeurIPS). New Orleans: Curran Associates, 2023, 36: 67686–67700.",
    "freedyg": "Tian Y, Qi Y, Guo F. FreeDyG: frequency enhanced continuous-time dynamic graph model for link prediction[C]//International Conference on Learning Representations (ICLR). Vienna: OpenReview, 2024.",
    "liu2024": "刘琳岚, 冯振兴, 舒坚. 基于时序图卷积的动态网络链路预测[J]. 计算机研究与发展, 2024, 61(2): 518–528.",
    "he2025": "何玉林, 赖俊龙, 崔来中, 等. 基于时空注意力的多粒度链路预测算法[J]. 软件学报, 2025, 36(9): 4311–4326.",
    "wang2026": "王天行, 张龙姣, 汪睿, 等. DualScale: 用于同时捕捉局部和全局依赖的图神经网络[J/OL]. 软件学报, 2026[2026-11-26]. DOI: 10.13328/j.cnki.jos.007746.",

    # --- Path / Subgraph / Temporal Walk / Motif & Structural Proximity ---
    "seal": "Zhang M, Chen Y. Link prediction based on graph neural networks[C]//Advances in Neural Information Processing Systems (NeurIPS). Montreal: Curran Associates, 2018, 31: 5165–5175.",
    "nbfnet": "Zhu Z, Zhang Z, Xhonneux L P, et al. Neural Bellman-Ford networks: a general graph neural network framework for link prediction[C]//Advances in Neural Information Processing Systems (NeurIPS). Curran Associates, 2021, 34: 29476–29490.",
    "redgnn": "Zhang Y, Yao Q. Knowledge graph reasoning with relational digraph[C]//Proceedings of the ACM Web Conference (WWW). Lyon: ACM, 2022: 912–924.",
    "paranjape": "Paranjape A, Benson A R, Leskovec J. Motifs in temporal networks[C]//Proceedings of the 10th ACM International Conference on Web Search and Data Mining (WSDM). Cambridge: ACM, 2017: 601–610.",
    "caw": "Wang Y, Chang Y Y, Liu Y, et al. Inductive representation learning in temporal networks via causal anonymous walks[C]//International Conference on Learning Representations (ICLR). OpenReview, 2021.",
    "nat": "Luo Y, Li P. Neighborhood-aware scalable temporal network representation learning[C]//Learning on Graphs Conference (LoG). PMLR, 2022, 198: 1–18.",
    "pint": "Souza A H, Mesquita D, Kaski S, et al. Provably expressive temporal graph networks[C]//Advances in Neural Information Processing Systems (NeurIPS). New Orleans: Curran Associates, 2022, 35: 32257–32269.",
    "tpnet": "Lu X, Sun L, Zhu T, et al. Improving temporal link prediction via temporal walk matrix projection[C]//Advances in Neural Information Processing Systems (NeurIPS). Vancouver: Curran Associates, 2024, 37.",
    "eagle": "Li H, Xu Y, Li Y, et al. When speed meets accuracy: an efficient and effective graph model for temporal link prediction[J]. Proceedings of the VLDB Endowment, 2025, 18(10): 3396–3405.",
    "timeppr": "Fei Y, Zheng Y, Yi L, et al. Revisiting temporal link prediction through structural proximity[EB/OL]. (2026-10)[2026-11-26]. https://arxiv.org/abs/2610.38385.",
    "motifsig": "Sandfelder D, Cucuringu M, Dong X. Temporal motif signatures for temporal graph neural networks[EB/OL]. (2026-06)[2026-11-26]. https://arxiv.org/abs/2606.01176.",

    # --- Candidate-Aware, Heterogeneity & Adaptive Routing ---
    "craft": "Yi L, Lei R, Mo F, et al. Future link prediction without memory or aggregation[C]//Advances in Neural Information Processing Systems (NeurIPS). San Diego: Curran Associates, 2025.",
    "tami": "Yu Z, Wu J, Wu Z, et al. TAMI: taming heterogeneity in temporal interactions for temporal graph link prediction[C]//Advances in Neural Information Processing Systems (NeurIPS). San Diego: Curran Associates, 2025.",
    "mambatg": "Nguyen H Q, Luan S, Zheng Y, et al. MambaTG: candidate-aware state space modeling for future link prediction on temporal graphs[EB/OL]. (2026-11)[2026-11-26]. https://arxiv.org/abs/2611.07569.",
    "linkmoe": "Ma L, Han H, Li J, et al. Mixture of link predictors on graphs[C]//Advances in Neural Information Processing Systems (NeurIPS). Vancouver: Curran Associates, 2024, 37.",
}
