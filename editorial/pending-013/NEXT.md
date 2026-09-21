# 第13批50题已出版；转入第14批

013j新增五题十篇、27公式对、20答案对、六新来源、五原创程序与20SVG。累计650主题/1300正文、1485Sources、573Python+1Prolog。35原型/55实际MDX/10图/65联合/75正式候选通过；冻结30payload，51候选等于正式文件。最终5244算法、60Vitest、168类型文件、五双语E2E通过，15最终页面图及10独立图实看，30响应式组合通过。见[验收](../../docs/research/013-neural-retrieval-publication.md)。

禁止重跑013j configure/assemble/integrate/prepare/publish覆盖冻结和证据。冻结前保留修正先修loss-functions、测验一项英文干扰项及正文集合字面量（原花括号会被MDX执行）。35原型首次通过，无程序错误掩盖、无冻结后改稿。六原论文12方法页实看；DPR首稿七作者，SPLADE v2含Carlos Lassance。三项目README30/许可10仅限定阅读。

程序demo返回JSON；dense/hybrid为设定算子实验，bi/sparse/cross为真实小训练集回代，不称公共基准复现。kind按settings（两engineering、三concept），公式5/6/6/5/5。正式测试绑定article_module；图复用neural-retrieval→finetuning等既有链。最终输出JSON规范化，所有旧正文与纠错相对f292df12ef6125172b528f8f16526bb356741226保全。

下一步转[第14批NEXT](../pending-014/NEXT.md)与[014a四题](../pending-014/intake-014a.md)。五PDF和三固定作者仓库已缓存，尚未方法核读；PQ旧站404已保存，HAL存档成功但首页版本待核。继续late-interaction、ann-search、hnsw、product-quantization，随后向量数据库/RAG。还缺350主题、200实质导读、配套深化和整版验收。

4323健康预览复用，静态E2E独占4325，不新开标签。私有备份与CI需提交后核准确SHA，空CI不是成功。

---

# 013i经典检索五题已出版；接续本批最后五题

累计645主题/1290正文、568Python+1Prolog、1479Sources，第13批45/50。见[验收](../../docs/research/013-classic-retrieval-publication.md)。五题十篇、23公式对、20答案对、七新来源与20SVG；35原型/55实际MDX/10图/65联合/75正式候选通过，冻结30payload，51候选与生产完全一致。最终5169算法、60Vitest、167类型文件、五双语E2E通过，15最终页面图与10独立图实看。

禁止重跑013i write/configure/refine/assemble/integrate/prepare/publish覆盖冻结与证据。初始极大/极小向量范数失败已稳定缩放修复；原件、stdout和失败日志保留。先修inner-product错误在写settings前被拒绝，改为inner-products。向量缩放等式记号在冻结前澄清；无冻结后改稿。位置查询原生整数键与JSON字符串键通过显式序列化语义对齐，未修改API或跳过原生测试。

程序均demo()返回可JSON序列化对象；信息检索engineering，其余concept，公式4/4/4/6/5按settings。图绘制链classic-retrieval→finetuning→training-data→pretraining→position-models→codecs-metrics→audio-foundations→language-task→structured-nlp。正式算法绑定article_module，避免与局部m冲突；含整数键的demo在输出/资产测试先做JSON往返。

下一组见[intake-013j.md](intake-013j.md)：dense-retrieval、sparse-neural-retrieval、hybrid-search、cross-encoder-reranking、bi-encoders。PDF及固定作者仓库缓存沿用013i，后五题尚未方法核读或写稿；六PDF1各前七非空行仅做身份定位，见research-inputs-013j/discovery.json。DPR首稿作者不要照抄后版；SPLADE首篇/v2需分别核pooling和正则。优先真实微型计算和共享语料比较，不把设定分数冒充神经训练。

本轮基线606fb5a98203da32a7cbc299933c2713d067665c。预览4323复用11路径200，静态Chrome4325，无新增用户标签。私有备份及CI必须提交后核准确SHA，空列表不是成功。仍缺355主题/710正文、200实质导读、配套深化和整版验收。

---

# 013h六题已出版；续写检索十题

累计640主题/1280正文、563Python+1Prolog、1472Sources，第13批40/50。见[验收](../../docs/research/013-reliability-publication.md)。本组六题十二篇、29公式对、24解释答案，11新来源另2精确复用；42原型/66实际MDX/11图/77联合/89正式候选通过，冻结36payload，60候选与生产完全一致。最终5094算法、60Vitest、166类型文件、6双语E2E通过，18最终页面图实看，无冻结后正文变动。

禁止重跑013h configure/assemble/refine/integrate/prepare/publish覆盖已冻结与验收证据。原型首次测试前修正了概率闭端点指标及答案变化算术；测验干扰项在冻结前具体化；手机图标题越界修复、E2E生成词Tokenizer大小写修复全保留。初始typecheck.txt只有165文件，最终types.txt含新E2E的166文件；其余报告适用范围见source-evidence-013h-integrated.md。

六题程序均demo()返回JSON。两篇concept为蒸馏/合并，四篇engineering，其公式分别按settings-013h保存，不统一硬编码。正式测试统一article_module绑定。图复用reliability→finetuning→training-data→pretraining→position-models→codecs-metrics→audio-foundations→language-task→structured-nlp链。

下一组见[intake-013i.md](intake-013i.md)：information-retrieval、inverted-index、boolean-retrieval、bm25、vector-space-retrieval，随后dense-retrieval、sparse-neural-retrieval、hybrid-search、cross-encoder-reranking、bi-encoders。八PDF/四公开仓库按清单缓存成功，目前仅发现/下载，未核读或写稿。复用原ir-book与TF-IDF Source时保留原对象，新阅读写locator。一般knowledge-distillation、uncertainty-calibration、calibration-metrics尚待后续批次，不能称已出版；本组六题的导航均指已出版或同组主题。

本轮基线30fe9a87ce564725cae1cab7386c2f7cbfc8bd64。预览4323/PID21614复用，静态E2E独占4325，无新增用户标签。备份准确SHA及PRIVATE可见性须在提交后核，CI空列表不等于成功。仍缺360主题/720正文、200实质导读、配套深化及整版验收。

---

# 013g四题已出版；续写可靠性、迁移与推理评测六题

累计634主题/1268正文、557Python+1Prolog、1461Sources，第13批34/50。见[出版验收](../../docs/research/013-prompting-publication.md)。四题八篇、24公式对、16答案对，7新来源另2精确复用；53图文联合/61最终正式候选，冻结24payload，42候选保留原件；出版英文随后按精确插空格清单修订。最终5005算法、60Vitest、165类型文件、4双语E2E通过，12最终页面图实看。

禁止重跑013g configure/write/assemble/refine/prepare/integrate/publish覆盖证据。两篇engineering、两篇concept，公式7/6/7/4，程序均demo()返回JSON。结构化例子有显式4096字节/深度16/小数位数与指数256边界；原Decimal精度、深度、巨指数修订全保留，正常stdout不变。图测试浮点等号修复和正式候选模块别名冲突全保留，未变正文/图；误提前启动的回归在publication-revisions-013g/premature-regression，不属于最终验收证据。

下一组按docs/batches/013.json：llm-hallucinations、llm-calibration、llm-distillation、model-merging、reasoning-evaluation、llm-limitations。尚未核读或写稿；先批量定位原论文与已有Source再写，避免与已出版的一般校准/蒸馏/评测重复。随后是本批检索十题。仍缺366主题/732正文、200实质论文导读和配套深化及整版验收。

英文排版纠错见editorial/corrections/013g-english-spacing。保护公式/程序/链接/科学计数法，167处仅插空格；冻结稿不变，最终检查重跑。

基线377b1866599dc71f0df890d1438c1e92fa8db4c4。预览4323/PID21614复用，首页及八篇共9路由200；静态Chrome验收独占4325，未新开标签。私有备份及CI须核准确SHA，空CI不等于成功。

---

# 013f六题已出版；续写013g上下文与提示四题

累计630主题/1260正文、553Python+1Prolog、1454Sources，第13批30/50。见[出版验收](../../docs/research/013-reasoning-publication.md)。89正式候选后冻结36payload；最终4944算法、163类型文件、6完整双语E2E通过，18最终页面图实看。初始NaN边界失败和英文图标签间距改动完整保留；无冻结后改稿。禁止重跑013f configure/assemble/record/integrate/prepare/publish/refine覆盖证据。

下一组in-context-learning、prompt-engineering、few-shot-prompting、structured-output见[intake-013g.md](intake-013g.md)。六固定PDF、三规范网页和三作者仓库README已缓存，仅发现及下载，尚未方法核读。已有GPT3 v4与RFC8259 Source保留，补实际locator而不重复登记。两项目根目录未检出许可不能当复制授权。

本组42公式对、24解释习题、6新来源和24计算SVG，77图文联合检查。绘图链reasoning→finetuning→training-data→pretraining→position-models→codecs-metrics→audio-foundations→language-task→structured-nlp，程序均demo()返回JSON。阶段60候选文件与出版完全一致；六题分别说明合成分布、相关投票、精确搜索、成本、步骤标签及严格验证器，不冒充实际LLM训练/推理。

基线4a129048514815070614f259ab5204bcc8971e15。预览4323/PID21614复用，目录与十二新文章共13路由200，未新增标签；静态E2E独占4325。私有备份和CI另核准确SHA，空CI不是成功。仍缺370主题/740正文、200实质导读及配套深化与整版验收。

---

# 013e五题已出版；续写013f推理六题

累计624主题/1248正文、547Python+1Prolog、1448Sources，第13批24/50。见[出版验收](../../docs/research/013-alignment-publication.md)。75正式候选后冻结30payload；最终4855算法、162类型文件、5完整双语E2E通过，15最终页面图实看，旧数据和纠错保全。禁止重跑013e configure/assemble/record/integrate/prepare/publish/refine覆盖当前证据。

下一组chain-of-thought、self-consistency、tree-of-thoughts、test-time-compute、process-supervision、verifiable-rewards见[intake-013f.md](intake-013f.md)。6原论文与3作者仓库README/许可按清单缓存；下载状态见报告，尚未方法核读。检索摘要仅作发现，固定首版与最新摘要不得混用。优先共享来源和原创有限任务，一次写完双语、统一验证。

013e数值程序都demo()返回JSON。35公式对、20解释习题、6新Source与20SVG；绘图复用alignment→finetuning→training-data→pretraining→position-models→codecs-metrics→audio-foundations→language-task→structured-nlp链。三手机英文标题裁切及中文首句错误在冻结前已保留修正，数字不变。

本轮基线fe641815f4b636b631daaeb337c8f6564fb91a0a。预览4323复用（目录与11路由200已核），静态E2E独占4325。私有备份准确SHA在提交后核对，CI空列表不等于成功。仍缺376主题/752正文、200实质导读及配套深化和整版验收。

---

# 013d六题已出版；续写013e对齐五题

累计619主题/1238正文、542Python+1Prolog、1442Sources，第13批19/50。见[出版验收](../../docs/research/013-finetuning-publication.md)。最终4780算法、161类型文件、6双语E2E通过，18最终页面图已直接查看；36冻结payload保全。禁止重跑013d configure/assemble/record/integrate/prepare/publish/label-refinement/correction覆盖现有证据。

适配器49点网格含全部9训练点；生产正文已按[精确纠错](../corrections/013d-adapter-grid-scope/manifest.json)改为插值网格，并新增集合交集和渲染措辞检查。冻结稿保留修前版本，manifest的applied-validation-pending是历史状态，最终publication-validation-013d.json记录重新验收。不要用冻结稿覆盖生产纠错。

下一组rlhf、reward-modeling、dpo、constitutional-ai、rlai-feedback，见[intake-013e.md](intake-013e.md)。6篇论文、3个固定GitHub README/许可已缓存，仅发现/下载，尚未方法核读；已有InstructGPT Source精确保留并补记录实际locator。共享来源、原创小模型、双语正文集中检查后再出版。预览4323/PID21614复用；静态E2E独占4325。

本轮基线81406cc598d850fa0e23d4ca39abac569725ddfb。私有备份准确SHA在提交后核对，CI空列表不得称成功。仍缺381主题/762正文、200实质导读及配套深化与整版验收。

---

# 013c四题已出版；续写013d微调六题

累计613主题/1226正文、536Python+1Prolog、1435Sources，第13批13/50。见[出版验收](../../docs/research/013-decoding-publication.md)。61正式候选、4690算法、159类型文件、4完整双语E2E通过；实看12最终页面图和8独立图，24冻结payload与旧内容保全。禁止重跑013c的configure/assemble/record/integrate/prepare/publish覆盖当前证据。

下一组instruction-tuning、supervised-finetuning、lora、qlora、adapters、prompt-tuning见[intake-013d.md](intake-013d.md)。八篇原论文与四个作者仓库固定README/许可已缓存，仅发现/下载及方法位置检索，尚待限定核读、原创程序与双语写作。InstructGPT v1已有Source须精确保留原对象并另记新locator。预览4323/PID21614复用；最终静态验收独占4325。

013c程序统一demo()返回JSON；53图文/61正式候选。原型三项初始失败及修复保全；所有正文/图和最终检查通过后才计数。013b基线1593c1429ec48ecca4798ef3861fb2bfb7d4f16b未改旧正文和工具依赖。私有备份准确SHA在提交后核对，CI空列表不得称成功。仍缺387主题、200实质导读及配套深化与整版验收。

---

# 013b六题已出版；续写013c解码四题

累计609主题/1218正文、532Python+1Prolog、1429Sources，第13批9/50。见[出版验收](../../docs/research/013-context-attention-publication.md)。84正式候选、最终4629算法、158类型文件、6完整双语E2E通过；实看18最终页面图，36冻结payload与旧内容保全。禁止重跑013b的configure/assemble/integrate/prepare/publish覆盖现有证据。

下一组speculative-decoding、sampling-temperature、top-k-top-p、decoding-constraints见[intake-013c.md](intake-013c.md)。六原论文、三个截点前固定GitHub README/许可已缓存；仍只是发现/下载与方法位置检索，尚待限定核读、原创程序和双语写作。私有备份准确SHA在提交后核对，CI空列表不得称成功。预览4323/PID21614复用，最终静态E2E独占4325。仍缺391主题、200实质导读及配套深化与整版验收。

---

# 013b图文稿已检查，下一步正式出版

六题context-windows、long-context、kv-cache、multiquery-attention、grouped-query-attention、flash-attention已完成12完整双语稿、37公式对、24解释习题、24计算SVG。72联合检查、36图浏览器组合通过，12张最终选定图全部直接查看。见[source-evidence-013b-integrated.md](source-evidence-013b-integrated.md)及checkpoint-013b-integrated.json。

下一步准备正式候选/隔离校验/冻结/生产写入，再单次整站构建与6双语页面验收。不要重跑configure、assemble或integrate；它们已执行，原失败与修订全保留。程序统一为main()打印JSON，旧出版脚本使用demo()时需明确适配，不能覆盖已审正文。kv-cache是engineering类型。渲染依赖链与源码阅读范围见联合记录。所有来源对象已在settings-013b中，6新+1精确复用。

生产仍603主题/1206正文，013a已推送e4cf2768fae59b30904e6e4b7f358a1076f136fc，远端PRIVATE且精确SHA一致，CI查询为空而非成功。013b尚未出版，不能提前加数。预览4323/PID21614复用；最终静态E2E独占4325。

---

# 013a已出版；续写013b六题

累计603主题/1206正文，第13批3/50；以coverage与[验收](../../docs/research/013-training-data-publication.md)为准。013a47候选、最终4545算法及3双语E2E通过，旧文件和18冻结payload保全；禁止重跑其publication/assemble/integrate。

下一组见[intake-013b.md](intake-013b.md)：context-windows、long-context、kv-cache、multiquery-attention、grouped-query-attention、flash-attention。六论文/三个作者仓库固定版本已缓存；方法阅读与程序、正文需分别留证。仍缺397主题、200实质导读及配套深化。预览4323复用，静态验收4325。

---

# 第十三批续做入口：训练预算与数据三题

当前应以`docs/coverage.json`、`docs/PROGRESS.md`和第十二批最终验收为准。首组三题compute-optimal-training、data-mixtures、data-deduplication，见[intake-013a.md](intake-013a.md)。随后按`docs/batches/013.json`推进其余47题。

三份新PDF与两个作者仓库固定README/LICENSE已经缓存，仍仅是发现/下载。先限定核读方法与关键页，再一次写完双语正文和真实小程序，集中检查，不逐题重建站点。复用012j缩放论文时补读约束分配页，避免重复scaling-laws的拟合教程。正文/来源/figure/实际MDX检查沿用仓库规范；单代理。

缓存缺失时按research-inputs与下载报告重取，不能将临时目录作为唯一交付物。禁止重跑旧publication脚本覆盖已有冻结或纠错。预览4323及已有标签复用；最终静态E2E使用独占4325。
