# 014a四题已出版；接续RAG工程七题

累计654主题/1308正文、1490Sources、577Python+1Prolog，第14批4/50。四题八篇、23公式对、16答案对、五新来源另一精确复用、16SVG。28原型/44实际MDX/9图/53联合/61正式候选通过，冻结24payload，42候选与生产一致。最终5305算法、60Vitest、169类型文件、四双语E2E通过；12最终页面图、8独立图实看，24图响应式组合通过。见[验收](../../docs/research/014-vector-index-publication.md)。

禁止重跑014a configure/assemble/integrate/prepare/publish覆盖冻结与证据。原型初测通过，但代码复核去掉ADC校验隐藏解码并新增防重建检查；输出未变，原件保留。先修ID纠正；两手机标题fallback溢出及数字空格修复保留。首次正式61项中patch.object(pq,...)裸模块未被生成器绑定导致一项NameError，保全后只修测试；fresh stage-014a-reviewed七命令全通过再apply。正文查找词改用实际存在的死角，最终E2E后类型169文件重跑。无冻结后改稿。

四程序demo返回JSON；ANN为engineering，其余concept；公式6/5/6/6。HNSW按v4真实增量图，M4/efC20/cap12，剪枝只改局部出表、不保证永久互反；PQ为真实码本训练，uint8未打包；late为设定词元算子，不冒称ColBERT训练。正式算法统一article_module，包括patch.object裸模块参数。图复用vector-index→finetuning及既有链。

下一组见[intake-014b.md](intake-014b.md)：vector-databases、chunking、query-expansion、rag、rag-evaluation、graph-rag、retrieval-feedback。八PDF与四项目固定README/许可已缓存，尚未读首页/方法/许可内容；已有IIR2009 Source原对象另存existing-sources.json。先核论点再写，不能用下载代替研究或用模板抽取冒称生成模型。

本轮基线e5ae0dffa4b919a3b983d1c4d54a659c350482f5，旧内容/来源/纠错保全。预览4323复用9路径200；静态Chrome4325，不新增用户标签。私有备份准确SHA及CI提交后核，空CI非成功。仍缺346主题/692正文、200实质导读及配套深化和整版验收。

---

# 第14批开始：检索索引、推荐、知识图谱与强化学习

当前650主题/1300正文；第13批50/50。正式计数以docs/coverage.json为准。此批50题见docs/batches/014.json，尚无本批已出版主题。

下一组四题见[intake-014a.md](intake-014a.md)。五个成功PDF（HNSW两版本算两份）及三作者仓库README/许可已缓存，但尚未方法核读；PQ旧站404，HAL存档下载成功。先核原文版本和算法，再写原创可运行程序与完整两语言正文。

默认单代理，复用缓存及通用校验。不要重跑013j旧生成器覆盖冻结内容。先修/别名、MDX集合字面量、显式计算成本与实验范围在冻结前检查；本轮不更改质量标准。所有来源与审校绑定实际读取范围和最终文件SHA。
