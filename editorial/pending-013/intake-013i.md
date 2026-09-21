# 013i：检索基础与检索器比较

接续013h后，第13批剩十题：information-retrieval、inverted-index、boolean-retrieval、bm25、vector-space-retrieval、dense-retrieval、sparse-neural-retrieval、hybrid-search、cross-encoder-reranking、bi-encoders。

先完成前五个经典检索题，再推进后五个神经检索/融合/重排题；保持主题独立，可共用一份原创小语料的语义设定，但每篇实际程序应可独立运行。目标包括用户信息需求与相关性、倒排/位置索引、布尔代数与执行计划、BM25词频饱和和长度归一、余弦向量排序；后组再讲双编码、对比训练、学习稀疏表示、融合分数与候选截断的影响。不要把TF-IDF已有文章重新计数，也不要把手造向量冒充神经编码器训练效果。

八项原PDF与四个作者项目已按research-inputs-013i缓存，下载状态见pdf-downloads-013i.json与github-sources-013i.json。当前只有搜索发现和下载/文字提取，尚未方法核读、查看方法页、完整许可核对或写稿。搜索摘要不充当方法证据。

- IIR教材：作者站在线阅读版，需记录实际所读章节页与下载哈希；不是新的出版年份。
- Robertson/Zaragoza 2009：BM25框架、IDF与长度归一的不同约定需核对，必要时与固定Lucene官方文档对照。
- Cormack等2009：RRF需核实公式、排名起点、缺失文档和原文实验范围。
- DPR、SPLADE首篇与v2首稿、Sentence-BERT、monoBERT：都固定arXiv版本，尚未核读；比较架构与学习目标，不能混用后续仓库实现为首版。
- Pyserini、DPR、SPLADE、sentence-transformers固定提交和README/许可证文本仅缓存，未读内容、未执行代码，不能据下载就声称获准复制。

已有相关Source清单见research-inputs-013i/existing-sources.json；尤其ir-book、tfidf-ir-idf/weighting/cosine、bow-ir-counts及NB章节。复用时保留原对象，在本次研究记录补实际新locator。每篇仍需至少两项支持实际论点的有效引用，当前发现清单不表示已经满足。

建议先核读共享经典来源，建立原创六至十文档语料、明确分词/大小写/词形/停用词政策，指定相关性标签并暴露词汇不匹配。检验空查询、未知词、重复词、空文档、长度与同分排序；统计评价用固定分母，测试集不用于调BM25或融合权重。神经部分可在小语料真的训练微型双编码器/稀疏器，或明确只做算子教学，不能虚报模型复现。
