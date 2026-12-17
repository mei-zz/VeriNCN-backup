# 数据版本与属性来源

两个真实异质LP数据的原始包已取得，来源为[HGB官方固定README](https://github.com/THUDM/HGB/blob/ca6fd5bb0c1ca32e63b132c8bfe8f11a4a6629fe/README.md)指向的公开LP Drive目录。实际读取node.dat、link.dat，以及LastFM的info.dat；测试边、标签成员只随原ZIP封存，没有打开/解压/参与特征或评分。文件清单中出现测试文件名不等于读取其内容。未调用会自动读test的HGB/DGL构造器。

GOOGLE_ACQUISITION_LastFM.json和GOOGLE_ACQUISITION_PubMed.json分别记录公开文件ID、下载URL、ZIP及每个白名单成员的SHA256。旧cloud.tsinghua地址返回7221字节HTML，两个失败记录及响应保留；没有将它们冒充数据。上游源码版本沿用62号固定提交；数据字节现在另有不可变指纹。

- LastFM：20612节点，user1892、artist17632、tag1088；3个原生关系。训练源122954条记录，目标r0 user→artist共74267条。原生节点文件只有ID/名称/类型，无属性；不是全零向量的“原生属性”。
- HGB-PubMed：63109节点，4类节点、10类关系；训练源236458条记录，所有节点均有200维有限、非零属性。目标r2是type1→type1的disease–disease；type1有20163个节点。不要与19717节点Planetoid PubMed混淆。

HGB论文总图规模与这里link.dat训练源规模不相同：本次没有读取测试成员来补齐论文的总边数。完整关系端点schema、权重范围、重复/自环数量在两个DRAFT_MANIFEST.json。

PubMed属性来源已进一步核实：其上游[HNE数据论文§4.1](https://pmc.ncbi.nlm.nih.gov/articles/PMC10619966/#S23)说明200维属性来自PubMed文本word2vec聚合，跨节点类型共享文本空间；不是本次用完整目标图拟合的嵌入。我们保留随版本提供的原属性，不用验证标签对齐或投影，也不重建未知测试边。这属于已有文本语料的transductive属性设置，不声称语料时间独立确认。

LastFM草案采用固定64维归一化随机ID向量，seed20261063，所有方法、所有训练种子复用同一矩阵，不搜索最优特征seed，不拟合标签，不引入可训练ID参数。其作用是让原有输入层/L3公式可计算；它不是语义属性，LastFM的新增“语义属性兼容”通道须关闭并报告缺失。已有[HNE基准论文](https://pmc.ncbi.nlm.nih.gov/articles/PMC10619966/)也使用随机特征处理无属性场景，但指出该场景会限制部分消息传递模型性能。该选择作为本项目新数据适配约定等待批准，不称创新，也不证明强宿主已充分收敛。
