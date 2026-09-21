# 014a：后期交互与向量索引四题

下一组按docs/batches/014.json：late-interaction、ann-search、hnsw、product-quantization。vector-databases及RAG工程链留给后续组，避免把系统运维内容塞进索引算法文章。

## 已缓存，尚未方法核读

缓存/private/tmp/aiwiki-vector-index-014a，输入清单research-inputs-014a/pdfs.json及repos.json，结果pdf-downloads-014a.json、pdf-downloads-014a-pq-fallback.json、github-sources-014a.json。

- ColBERT arXiv2004.12832v1。
- HNSW arXiv1603.09320v1和v4；网页只确认身份/摘要与版本日期，算法需分别核对，不混用初稿与修订稿的伪代码。
- Faiss GPU arXiv1702.08734v1。
- PQ作者旧站链接404，保留失败；HAL https://inria.hal.science/inria-00514462/document 成功，缓存pq-jegou-hal.pdf。必须先读首页确认版本/年份/标题作者，再登记正式Source。搜索摘要不当方法证据。
- stanford-futuredata/ColBERT@cc4f3dc91c0b45d2d08c251d9d95178285c65f1c、nmslib/hnswlib@d9b3608c83d83b46c96e25088cb1d729b29dcfe9、facebookresearch/faiss@2ed4c106e9fb9686e7727e5daf8ad6ad1e164109：事实截点前README和LICENSE已缓存，未读这些固定文件、未审源码或执行上游程序。

## 写作分工与原创计算建议

1. late-interaction：查询/文档词元表示独立编码，MaxSim延后交互；区分双编码单向量与真正联合编码。算多向量匹配、词元掩码、长度/重复效应；若用设定向量，明确没有训练ColBERT。
2. ann-search：以精确近邻为参照，比较近似误差、距离/内积约定、建库/查询/存储预算及过滤；从算法族选择出发，不复写稠密检索的语义表示篇。
3. hnsw：真实小规模分层图构建和搜索，核层数采样、贪心上层、候选/结果堆、邻居选择与双向边维护；不要仅用固定图贪心冒充完整HNSW。
4. product-quantization：训练子空间码本、编码、查表距离与重构，解释ADC/SDC、码长、码本成本与失真；可共享原创点集，但实验问题独立。

至少两项已实际阅读且支持论点的来源/题。先查现有Source URL/ID，复用对象时保留原对象，新增阅读范围写locator。使用固定随机种子、独立手算/穷举结果和边界检查；确定性训练例不得冒称行业性能。双语完整、公式/答案一致，先完整写再统一校验。

## 复用工作流

013j为最近五题完整示例；不要重跑它的configure/assemble/integrate/prepare/publish以覆盖历史。通用assemble/check-draft-group/record-checkpoint工具可直接用于新settings。每组先查别名和先修ID；正文集合花括号写行内代码，冻结前跑literal检查。原型/正文demo统一JSON，正式测试全局article_module避免变量冲突。图可复用neural-retrieval→finetuning→training-data→pretraining→position-models→codecs-metrics→audio-foundations→language-task→structured-nlp。

预览4323已健康，静态E2E用4325；不新开用户标签。当前650主题/1300正文，第13批50/50，本批0/50。还缺350主题、200实质论文导读、配套深化及整版验收；内容结构通过不代替知识审校。
