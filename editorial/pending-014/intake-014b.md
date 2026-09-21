# 014b：向量数据库、分块、查询扩展与RAG工程七题

接续docs/batches/014.json：vector-databases、chunking、query-expansion、rag、rag-evaluation、graph-rag、retrieval-feedback。014a四题正式稿和工具已保全，不重跑旧生成器。

## 资料准备状态：仅发现/下载

八份原PDF和四公开仓库截点前README/许可已成功缓存于/private/tmp/aiwiki-rag-systems-014b，清单及SHA见pdf-downloads-014b.json、github-sources-014b.json。尚未读取这些缓存的首页/方法、README或完整许可；不能把下载当核验。

PDF：Milvus SIGMOD2021作者Purdue副本；RAG arXiv2005.11401v1；Dense X Retrieval2312.06648v1；HyDE2212.10496v1；RAGAS2309.15217v1；ARES2311.09476v1；GraphRAG2404.16130v1；Zhai/Lafferty2001反馈作者CMU副本。正式作者/题名/年份和引用范围必须看具体版本再登记，尤其不能混同GraphRAG具体方法与全部图检索增强方法。

GitHub固定提交：milvus-io/milvus@88997528bb78437217d795d3fc995cf9a8f4f0a8；microsoft/graphrag@f40e9a26ce62ba0b3fef8837d24aafdcc6e6c704；explodinggradients/ragas@298b68274234c060deacab3cf5fb52aa3a20e885；stanford-futuredata/ARES@c7c9018a755faf8347c4da415632bae1593ef104。只取公开文本，不执行上游脚本或接付费API。

已有Source精确对象在research-inputs-014b/existing-sources.json。另可复用013i已读IIR2009在线书，缓存/private/tmp/aiwiki-retrieval-013i/iir-online-book.pdf；查询扩展/反馈第9章尚未在本组读取，需要增加真正阅读locator，不改既有Source对象。

## 独立教学问题与可运行任务

1. vector-databases：区别向量索引与数据库管理，围绕ID、元数据过滤、更新/删除、持久化、快照和编码器版本。原创本地小数据库可用标准库持久化及精确向量扫描，明确不是Milvus性能复现；检验重启、删除可见性、过滤后top-k与版本拒绝。
2. chunking：检索单元与上下文单元可不同，比较固定长度/重叠/边界/父子恢复，追踪原文偏移和引用。示例需真实分块与答案证据跨界反例，不把人工边界当语义模型能力；测候选覆盖、重复上下文和实际token预算。
3. query-expansion：手工/词典、伪相关与生成式扩展的机制及漂移。至少一个原创可手算扩展评分，HyDE只在实际方法核读后解释；人为设定假想文档不能冒充调用LLM。
4. rag：非参数检索与生成的组合，区分原论文RAG-Sequence/Token边际化与现代提示拼接。可用真实训练小型条件生成/有限语言模型与检索概率，或明确限定为可核查抽取式系统；若标题声称生成，不能只有复制文档假装实现生成模型。
5. rag-evaluation：检索、上下文、答案正确性、忠实性、引用和拒答分别测；原创证据标注与失败矩阵，模型裁判偏差/置信区间要有明确假设。不要把字符串包含当成通用忠实性判定器，或把未运行API评分当实验。
6. graph-rag：实体关系来源、社区与全局问题，区分图算法计算、生成摘要和实际证据。小原创图可真实聚类/聚合并回答局部/全局问题，但人工实体/模板摘要必须标明；不能声称重现LLM自动抽取。
7. retrieval-feedback：显式相关反馈、伪相关反馈和点击偏差分别讨论；原创Rocchio/语言模型更新、正负标签、查询漂移与多轮对照。与query-expansion复用来源，但本题核心是反馈信号及更新规则，不能重复文章。

七题至少两有效来源/篇，两种语言完整。优先共享原创语料和来源，但各题必须有独立目标、数学/工程论证、运行实验与四类解释答案。所有数据、数字、简化和错误例在写前跑通；需要拆组时按依赖拆，不能以省token省去实质正文。

## 最近流程与注意点

参考014a通用assemble/check-draft-group、计算图和正式候选工具；不要重跑已冻结014a出版。正式测试绑定article_module，patch.object等裸模块参数也要处理，不能只替换module.；正文集合用代码字面量，元数据先核真实ID及不区分大小写的别名去重。手机图标题保持短，检查字体回退。图与数字由正文代码demo实际生成。

原型、正文、图、正式候选先局部统一检查；check/build串行，最终构建后才跑链接/搜索/完整页面，既有4323预览复用，静态E2E4325。冻结前失败及修订保留；私有备份授权已在范围内。当前654主题/1308正文，本批4/50，仍缺346主题、200实质导读和配套深化。
