# 010aa：平滑、词袋与 TF-IDF 的限定来源核读

访问及记录日期2026-09-08，首版事实截点仍为2026-09-04。`discovery-010aa.json`保留此前入口范围；本记录追加本轮实际核读，下载文件URL、字节数及SHA见 `source-downloads-010aa.json`。读到的资料不能扩大为完整书籍或库的审查。

## 词袋与权重

- [scikit-learn 1.7.2固定文档源码](https://github.com/scikit-learn/scikit-learn/blob/1.7.2/doc/modules/feature_extraction.rst)：实读244—297行的词袋/矩阵/稀疏表示，436—485行的默认平滑IDF、L2以及关闭平滑后仍保留外部加一。网页[1.7 feature extraction](https://scikit-learn.org/1.7/modules/feature_extraction.html)显示1.7.2；检索摘录亦读到停用词一致性提醒，但没有通读整页。没有采用其典型99%稀疏率或大语料数字作为本项目事实。
- [固定text.py](https://github.com/scikit-learn/scikit-learn/blob/1.7.2/sklearn/feature_extraction/text.py)：实读1535—1576行的norm/use_idf/smooth_idf/sublinear_tf接口说明，1648—1685行的DF转换与自然log+1计算，1705—1725行的sublinear/IDF/normalize顺序。未运行上游库，未检查完整分词器、输入矩阵检查或所有稀疏格式。
- [IR书词频/词袋](https://nlp.stanford.edu/IR-book/html/htmledition/term-frequency-and-weighting-1.html)、[DF](https://nlp.stanford.edu/IR-book/html/htmledition/inverse-document-frequency-1.html)、[TF-IDF](https://nlp.stanford.edu/IR-book/html/htmledition/tf-idf-weighting-1.html)沿用上轮限定读取。这里的纯log(N/df)与scikit-learn文档中的另一种“textbook notation”不是同一公式；正文应命名具体公式，不声称所有教材唯一约定。
- [IR书点积页](https://nlp.stanford.edu/IR-book/html/htmledition/dot-products-1.html)：网页工具初次只返回标题，后从已下载HTML实读112—179行的式24、点积及欧氏范数，包括HTML内完整TeX和图像alt；没有将不完整工具片段冒充公式核读。[查询向量页](https://nlp.stanford.edu/IR-book/html/htmledition/queries-as-vectors-1.html)实读网页4—6行的同空间查询点积，缓存153—182行只有示例表头，不作为完整评分算例证据。所有数值例子由本项目另行构造。

## 语言模型平滑

- [SLP3 2026-08-19章3](https://web.stanford.edu/~jurafsky/slp3/3.pdf)：沿用原缓存及SHA；上一轮已实读本地pdftotext884—967行，插值、开发集选择与Stupid Backoff不是概率分布的区别。未扩大成整章或高级平滑实验复现。
- [Chen–Goodman TR-10-98](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/tr-10-98.pdf)：63页文件，封面August1998、内页July24,1998。实际读取本地布局文本335—408行（§2.2原始Good-Turing与缺失频数问题），520—761行（§2.4结尾、§2.5—2.7、续接概率推导及表2开头）。另实际查看pdftoppm生成的页13—17，核清Witten-Bell式14—17、绝对折扣式18—20、插值KN式22、不同前驱数/全部bigram种类数及表2。未通读实验部分，不采用性能排名或语音错误率数字。
- [MSR落地页](https://www.microsoft.com/en-us/research/publication/an-empirical-study-of-smoothing-techniques-for-language-modeling/)标1996，但其PDF链接是上述1998技术报告；[ACL P96-1041](https://aclanthology.org/P96-1041/)是另一个已定位的会议版本（310—318页），尚未打开该会议PDF。1999期刊版也没有核读，不能把三个版本合并署年。

原型实现用的是单折扣、插值形式的bigram KN，低阶分布按不同前驱数计算；不是论文描述的原始仅向未见项回退的形式，也不是§3修改版KN。Witten-Bell和绝对折扣的低阶基线为本文明确给定的unigram MLE。原型的Good-Turing部分只作全局bigram频数的频数诊断，缺少下一桶时标记未给出估计，不构成完整概率模型。

## 原创与待办

程序、词表、例句、计数、反例、测试和解释组织均为本项目原创；规范算法与公式有明确来源。原材料只供限定阅读，不复制上游实现或图表，不分发缓存。当前没有双语新正文或正式审校登记。后续写作需要把概率质量、IDF版本和零向量政策放在有关论断旁，补独立来源与适用条件，四个解释练习及对应双语后再进入出版步骤。
