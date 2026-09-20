# 012j：第十二批末四题，分词与缩放

主题tokenizer-bpe、sentencepiece、tokenizer-unigram、scaling-laws。新一组仅通过ACL与arXiv原始入口定位并准备缓存：Sennrich等BPE ACL2016、Kudo unigram ACL2018、Kudo/Richardson SentencePiece EMNLP2018、Kaplan scaling v1、Hoffmann compute-optimal v1。网页仅确认入口/摘要；未核读新PDF方法，不计完成。不得把摘要发现写成全篇核验。

分别解释BPE频次合并及应用时rank、SentencePiece工具的正规化/空白/模型封装、Unigram分段概率/Viterbi/边缘与采样、缩放拟合的单位/残差/外推范围。compute-optimal-training属于下一批独立主题，本篇缩放规律不能用重复优化正文代替。计划用小词表和可枚举语料训练/检查真实算法，以合成测量说明拟合误差；不冒称复现大型语言模型训练。

需要优先核对：字符BPE与byte-level的区别、词边界标记、Unicode正规化可能不可逆、SentencePiece不等于单一算法、unigram候选分段求和与Viterbi最大路径之别、固定数据或固定算力曲线不可混用、Kaplan与后续不同实验方案。两个公共GitHub项目只缓存固定版本资料，读取/许可证另记，不执行未知上游脚本。

原始PDF缓存/private/tmp/aiwiki-tokenization-scaling-012j；pdf-downloads-012j.json及github-sources-012j.json仅证明下载，后续新增实际阅读记录。
