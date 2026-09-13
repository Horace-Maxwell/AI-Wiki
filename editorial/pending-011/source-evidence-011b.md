# 011b：主题模型与LDA共享研究（进行中）

记录日期2026-09-12；正式内容仍506题/1,012篇。本组尚无原型、正文、图或出版登记。缓存位置`/private/tmp/aiwiki-topic-models-011b`；来源链接、下载SHA与失败/版本区别记录在本批source-downloads-011b.json及source-downloads-011b-chang-final.json。仅供核读的论文缓存不作为可再分发资产提交。

## 已实际读取的范围

- **Blei, Ng, Jordan，Latent Dirichlet Allocation，JMLR3(2003)993–1022**。JMLR原页面及原PDF。Web提取0—152行：出版/提交信息、词袋与条件交换性、pLSI背景及生成过程开头；本地layout164—247行：§3生成过程、固定K、暂作待估计固定词分布beta、长度条件处理、Dirichlet密度、联合与边缘概率Eqs1—4及层级解释开头。未核读完整变分更新、实验或所有历史主张。初版beta是话题词概率矩阵，不要与后续全贝叶斯模型的Dirichlet浓度beta混写。
- **Griffiths & Steyvers，Finding scientific topics，PNAS101(suppl.1)，2004，DOI10.1073/pnas.0307752101**。Harvard课程托管的原论文PDF。layout151—229行读取Gibbs模型与局部条件，194—217行补看因输出截断的采样/估计公式。实际查看PDF第2、3页（印刷5229、5230）：积分消去theta/phi的Eqs2—3，排除当前词的条件Eq5，以及单个样本的平滑估计Eqs6—7；第5230页脚注明不同样本的话题标签不可直接对应，须排列匹配或使用置换不变统计。图1及限定合成实验页面已看到，未复现或核实后续真实PNAS语料成绩。不要把一次样本或平滑训练似然当收敛证明。
- **Hofmann，Probabilistic Latent Semantic Indexing，SIGIR1999**。原Brown作者路径返回访问错误；通过检索取得Cleveland State课程托管的原论文。layout1—24行题名/作者及摘要开头；63—151行§2/3，另读107—121行补输出截断：非对称P(w|d)=sum_z P(w|z)P(z|d)与对称参数化、标准EM责任与重估、训练和未见数据区别，以及tempered EM开头。字形抽取有乱码，公式最终核对还应查看原PDF印刷51页；未读完TEM退火策略、fold-in和检索实验，不可声称重现原完整算法。
- **Chang, Boyd-Graber, Gerrish, Wang, Blei，Reading Tea Leaves: How Humans Interpret Topic Models，NIPS2009**。最初作者站点不带a的文件实际是匿名稿，保留但不得当正式作者/页码来源。随后下载具名`ChangBoyd-GraberWangGerrishBlei2009a.pdf`，实际读取1—17行确认署名，174—231行§3.1/3.2：五个高概率词加一个当前低/他主题高概率干扰词；文档标题/片段配三个高概率话题和一个低概率干扰话题。只理解评测任务，不把自动词一致性或合成正确答案当人类实验；完整实验统计尚未核读。匿名稿160—217行读取只作为版本发现过程保留，不混充定稿范围。
- **Blei2012，Probabilistic topic models** 已下载并定位段落，尚未完整核读方法或结论。打开的`SteyversGriffiths.pdf`另为15页语义表示材料，不是目标PNAS论文；未采用为本组来源。scikit-learn检索返回0.22旧示例，仅是线索，尚未作为现行实现参考。

## 实现分工与独立核验计划（尚未执行）

1. **topic-models**：解释文档混合、主题词分布、与聚类/LSA/NMF的区别；以完整标准pLSA EM作一个可算基线，声明不实现TEM。给定词元计数，训练词表，固定词分布的未见文档fold-in需补核来源。用责任手算、计数守恒、似然单调和置换不变性检验；保留主题数/词表/划分的评测边界。不要把词频排序命名成天然真实主题。
2. **latent-dirichlet-allocation**：原始三层模型与全贝叶斯词分布先验分清；实现标准collapsed Gibbs，删当前计数后重采样。用极小词元集穷举z和Dirichlet积分联合概率检验条件比例，检查计数/空文档/正先验/单主题/随机种子。比较时处理标签交换，逐样本算置换不变预测，不把两个平均参数的乘积冒充平均预测。不能把随机对数联合轨迹要求成EM式单调，也不能用固定轮数证明收敛。

两题各用自己的问题、公式、练习和最小实现，数学先修复用现有词袋、EM、NMF、Beta/Dirichlet及MCMC条目。还需核实具体先修是否已出版。后续普通MDX正文先跑literal-prose AST检查，避免011a集合花括号问题再次冻结。
