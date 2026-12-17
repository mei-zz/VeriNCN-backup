# CORRECTABLE_MRR_HEADROOM

使用原始L3固定100轮三种子、同一FINAL验证候选。设a_p/a_n表示候选具备可修正支撑；正例若可修正，放宽oracle允许其升至第一；正例若不可修正，仅允许可修正负例降分：

r_best=1 + sum_{n:inactive}1[s_n>s_p] + 0.5 sum_{n:inactive}1[s_n=s_p]。

不能只看正例覆盖；负例降分也能纠错。若所有候选均不可修正，本式严格回到原排名；第四台机器独立重算通过。Oracle为逐查询、无限幅度、忽略共享候选全局一致性/参数容量的放宽上界，不是可实现增益，更不允许把oracle标签当训练特征。

| 种子 | 可修正条件 | 原MRR | Oracle MRR | 最大ΔMRR |
|---|---|---|---|---|
| 0 | two_natural_groups | 0.871734 | 0.908609 | +0.036875 |
| 0 | two_groups_with_observed_edge_rho | 0.871734 | 0.906058 | +0.034324 |
| 0 | two_groups_with_source_overlap_rho | 0.871734 | 0.908609 | +0.036875 |
| 1 | two_natural_groups | 0.870180 | 0.913135 | +0.042955 |
| 1 | two_groups_with_observed_edge_rho | 0.870180 | 0.909485 | +0.039305 |
| 1 | two_groups_with_source_overlap_rho | 0.870180 | 0.913135 | +0.042955 |
| 2 | two_natural_groups | 0.861664 | 0.905467 | +0.043804 |
| 2 | two_groups_with_observed_edge_rho | 0.861664 | 0.902030 | +0.040366 |
| 2 | two_groups_with_source_overlap_rho | 0.861664 | 0.905467 | +0.043804 |

**存在约+0.037至+0.044的宽松理论空间。** 当前NO_GO不是由“完全没有可纠错空间”推出的；实际问题是信息探针没有把空间转化成超越普通结构控制的独立收益。
