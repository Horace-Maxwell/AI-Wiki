# 010ac：五题正式登记至500主题/1,000正文，本地验收收尾

2026-09-12；基线da4d9fc。词性、NER、成分/依存句法、上下文表示五题已完成先演练后冻结和正式登记：十正文、42对应公式、20解释练习、五完整程序、12来源、20计算图。114草稿+9图、133正式候选及完整内容/schema/MDX/别名检查通过；30冻结payload与候选SHA绑定。publish-structured-nlp-010ac.py已apply，不可重跑。旧代码、图数据和正文保全，草稿只明确插入figure。

当前500/1,000、1,168来源、423Python、第10批50/50；2,348算法、60Vitest、101文件类型零诊断、1,000页索引/1,070HTML/3,494公式通过。初次schema缺报告参数、E2E拼装方括号错误均已纠正且保留失败；桌面长图截图固定导航遮挡只改取景，最终完整浏览器与私有提交CI状态见publication-validation-010ac.json及本批后续CI记录，不借用旧CI。

下一步完成本批私有备份并核对准确新提交CI，继续第11批六题semantic-role-labeling/coreference/information-extraction/relation-extraction/sentiment-analysis/text-classification。011/discovery-011a.json仅来源线索，未读方法或写稿；不能算出版。完整目标仍缺500题/1,000正文、200导读和配套深化。预览4323已原位重启、新文章HTTP200；测试4325，4324有其他服务，勿停止。旧CI34237840484终态成功，不再轮询。

---

# 010ac：五题十篇完整稿、114项检查与20张图，待插图和正式候选验收

2026-09-08；本轮基线611e8c0b635f67bc11f7ef280389fcb11a0810cf。contextual-embeddings两语已写（10公式/完整程序/四解释习题/三来源），25项直接MDX及真实schema/MDX/别名/文案扫描通过。扩展共享检查器后其余四题重跑24/26/21/18，共114，无跳过；非上下文题当前报告validation-all-five.json，上下文validation.json，详细路径在drafts-010ac/README.md。五题共42组对应公式；还未插图、冻结或登记。

public/examples/nlp五题目录新增20个SVG和5个data.json，由scripts/render-structured-nlp-examples.py执行真实MDX得到，数值JSON不可静默覆盖。tests/test_structured_nlp_figures.py九项通过；scripts/check-structured-nlp-figures.mjs以4323已核cwd服务+Chrome做390/768/1536三宽、四字体30组检查，通过。最终绑定证据figures-010ac/validation.json、browser-final.json和实际目视10张截图；前端图形容器不是完整文章页验收。

视觉发现嵌套依存弧假交叉，已改为跨度成比例的弧高。原坏图/渲染器/首轮自动通过报告保留arc-correction；新增几何检查先证实故障，再修复浮点求根的相切端点误判，改有理系数/高精度根且未放宽阈值。最终几何检查仍拒绝原坏图，父数组与data.json未改。原NER45参数纠错继续保留，不重跑旧出版器。

下一步：将图嵌入十篇双语稿（保持旧正文只有明确插入差异），核最终MDX/schema/alias/数值输入，再建立五题正式测试与候选metadata集成，在隔离目录演练通过后冻结、正式登记及全套验证。此组正文和来源已齐，不重做发现研究。正式仍495主题/990正文、1156来源、418Python、第10批45/50；全目标仍缺505题/1010篇、200实质导读和配套深化。预览4323继续使用，不新增用户标签；最终测试端口空闲时4324。0756352的CI34237840484已终态成功，勿再轮询，不代替未来出版CI。

---

# 010ac：四题八篇完整稿，89项当前MDX检查通过

2026-09-08；本轮保全基线301a9b14db6347d6e11ab3a5da483b05c7fac8f5。新增named-entity-recognition、constituency-parsing、dependency-parsing完整双语稿（26/21/18检查），已有part-of-speech因共享检查器更新重跑24检查；合计89，无跳过。32组对应显示公式、每题四解释练习、代码逐字对应原型，六篇新稿真实schema/MDX/KaTeX/别名/文案扫描通过。有效报告见drafts-010ac/README.md，POS用validation-current.json，旧validation.json原样保留。没有图、冻结或生产登记。

发现旧preflight README把NER差分模型写为50参数，实际UNK+x是10+25+5+5=45；已改说明并保留editorial/corrections/010ac-crf-parameter-count原件、数组计数与精确diff。原型代码、测试、86项报告未改。新正文明确45只指差分模型。其他登记初稿中的不存在ID已在检查前替换为真实目录项，没有进入冻结或生产。

补读Penn Treebank引言/§4.1—4.2开头、Collins§3.3；新增McDonald2005原论文的弧分解/图/环收缩和投射比较，准确读取范围及截断补读记录在source-evidence-010ac.md，PDF SHA在source-downloads-010ac-dependency.json。未运行原作者代码、MST或真实树库基准。

下一步完成最后一题contextual-embeddings双语全文，复用已有两层tanh biLM及19原型检查、ELMo/BERT/固定bilm-tf资料，重点防目标泄漏、区分双向目标乘积与归一化句子概率、说明层混合梯度及语义评测边界。然后为整组生成真实计算图，先验证实际metadata/schema/正式路径再冻结。旧出版器禁止重跑。正式仍495/990、1156来源、418Python、第10批45/50；完整目标尚缺505题/1010篇、200导读和配套深化。用户预览4323、测试4324，不新增标签。0756352的CI34237840484已终态成功，勿再轮询，也不代替未来出版CI。

---

# 010ac：五原型 86 检查 + 词性标注双语完整稿 24 检查

2026-09-08；本轮保全基线 050abfb2ddfaa7cbda1b7ce511071e5b07c64078。preflight-010ac 五份原创 NumPy 程序、五组测试、最终 JSON 输出与 SHA 已保存，86 项通过（POS18、NER20、成分15、依存14、上下文19）。source-evidence-010ac.md 接续早期发现记录，限定方法/固定 GitHub 文件核读；原论文与上游代码未分发或运行。PDF 五张方法页的视觉核读与未读范围分别记录，BERT 只读相关方法，Penn Treebank 仍只有标题/作者线索。

part-of-speech 完整双语稿在 drafts-010ac/part-of-speech，9 组对应公式、完整 HMM 程序、四解释习题及两来源。24 项直接 MDX 检查、两稿真实 schema、MDX/KaTeX、实际 metadata 别名及限定文案扫描通过；当前报告见 drafts-010ac/README.md。没有本组计算图、冻结或正式登记，状态 written。其余 contextual-embeddings、named-entity-recognition、dependency-parsing、constituency-parsing 尚无正文，下一步写这些完整双语稿并补各题需要的来源主张，再做整组图与正式候选验证。不能重跑旧出版器。

0756352cbebe7129ee8c50622172622ecae8e649 的 CI34237840484 已 completed success（check/prolog成功），ci-010ab-terminal-success.json 保留原始终态；不要再轮询。050abfb 元指导 D008 已备份 PRIVATE 工作分支，要求冻结前实际别名检查，后续照办。正式仍495主题/990正文/1156来源/418Python，第10批45/50；完整目标仍缺505题/1010篇、200实质导读和配套深化。用户预览4323、测试空闲时选4324，复用既有标签。此次草稿/原型变动没有改生产，不为此重建网站。

---

# 010ab已推私有main；新CI34237840484运行中，010ac原资料已定位

0756352cbebe7129ee8c50622172622ecae8e649已核实同步PRIVATE main与codex/radiance-fields。ci-010ab-dispatch.json记录准确新CI34237840484，当次观察check运行中、prolog成功；不能以旧CI或本地检查替代。工作区已有本组完整本地证据，后续查询同一运行，终态后保存且不反复轮询。

第10批剩余五题的7份原始PDF已缓存到/private/tmp/aiwiki-structured-nlp-010ac，URL/指纹在source-downloads-010ac.json，有限读取范围在discovery-010ac.json。当前只读PDF文本前15行和可取得的网页元数据/摘要，未读方法全文、运行原作者代码、写新程序或MDX。ELMo Notes链接404，Collins采用Cornell课程副本，Eisner公式OCR异常需视觉核对。不能把这组发现当作完成研究。

下一步读各自方法、明确教学算法与原模型差异、核固定上游实现与许可，再写可复现原型。正式495主题/990篇/1156来源/418Python、第10批45/50不变；还缺505题、1010正文、200导读及配套深化。旧出版、冻结、恢复载荷和纠错继续保全。

---

# 010ab：495主题/990篇本地验收通过，待私有备份

2026-09-08，保全基线1a5894aa8d6883670eddbdd6af1792236db25816。word2vec、glove、fasttext三题已正式登记，25组对应公式、四解释习题每题、13来源和12计算图。95项正式检查、2215项算法、60项Vitest、99文件类型、990索引页/1060HTML/3410公式及8项相关E2E36.7秒通过。当前1156来源、418Python，第10批45/50。

publish-word-vectors-010ab.py已经apply，禁止重跑。18原冻结payload保留；fastText生产别名去掉大小写重复项，原metadata/冻结测试不改，现行正式测试用editorial/corrections/010ab-aliases精确diff绑定。以后冻结前运行scripts/check-draft-aliases.mjs；旧010ab metadata会如实报重复，不能用新检查器覆盖旧证据。publication-input/stage报告反映初次登记，当前报告和纠错范围另见publication-validation-010ab.json。

全站搜索原“掩码”遗漏已修复：增加从最终HTML生成的分片汉字位置索引，只在纯汉字或相应引号短语查询时按需加载。保留Pagefind及原字段过滤，支持缓存/重试/旧请求隔离。详见docs/research/010-chinese-substring-search.md。共享搜索变动需要准确提交的完整远端CI，旧a8669c5的CI34230174235终态成功不能代替，勿再轮询旧运行。

下一步核实并备份私有main和工作分支、保存准确新CI句柄；随后完成第10批余五题contextual-embeddings、part-of-speech、named-entity-recognition、dependency-parsing、constituency-parsing的原资料研究与实质双语正文。目前这五题未写。原目标仍缺505题/1010篇和200篇实质导读，以及配套深化；预览4323，测试4324。

---

# 010ab：六篇双语稿与当前证据已核对，下一步计算图

2026-09-08；基线20804c2327d0d1bcc1074d664f4c7936a06e9d36。word2vec、glove、fasttext完整双语稿在drafts-010ab，共25组显示公式、四解释习题每题、13项来源。81项MDX程序/数学/结构检查及六稿真实schema、MDX/KaTeX通过；当前报告文件指纹已逐项比对。fastText与schema采用带current后缀的报告，旧报告保留；精确路径见drafts-010ab/README.md。

尚无本组图、冻结或生产登记，正式492/984不变。下一步生成与真实正文代码绑定的计算图，完成浏览器检查，再按D007先演练正式路径测试与schema后冻结。元指导更新20804c2已备份PRIVATE工作分支；main仍a8669c5，其CI34230174235已经成功，不再轮询。原研究和19项来源缓存清单均保留，不重读已核范围或重跑临时写作器。整版仍缺508题/1016正文、200导读和配套深化。

---

# 010ab：三原型及60项检查完成；010aa完整CI已成功

2026-09-08，基线0b981f073acf0cde522128e2750c78a1bcf4d724。main的准确提交a8669c5c40b36c3370d38f623434672d28947a07对应CI34230174235已completed success（check/prolog均成功），完整证据ci-010aa-terminal-success.json已保存。不要再轮询这个终态运行。

preflight-010ab现有word2vec.py、glove.py、fasttext.py三份完整原创NumPy程序、三组各20项检查、最终JSON输出及validation.json。60项通过，Python3.12.4/NumPy1.26.4；全部输出已在.venv逐字节重现。Word2vec全softmax/CBOW/固定SGNS，GloVe正计数半平方和及参数不唯一性，fastText字符子串/兼容哈希/重复桶/严格sum和mean梯度，均有手算和中心差分。还没有这组MDX、图、冻结或生产登记，正式492/984不变。

source-evidence-010ab.md记录原论文方法与固定作者代码的实读范围，source-downloads三个010ab文件记录19项临时缓存URL/SHA。实际查看Word2vec扩展论文页3、GloVe页4（1535）、fastText子词页3（137）；另核同名fastText分类论文方法。未分发或执行上游材料。三个作者提交固定，根LICENSE身份为Apache-2.0/Apache-2.0/MIT；没有认证所有预训练权重许可。

下一步写word2vec、glove、fasttext三篇完整双语MDX与四解释习题，再从MDX执行全部计算。重点保留0.75与0.5负采样、跳过与重抽、论文sum与库mean/梯度缩放、GloVe半系数/xmax教学值的区别；不把优化目标下降称作语义表现。fastText需说明监督分类另一用途，Huffman复杂度按正确平均/最坏口径展开。资料、独立原型和文案研究起点都已在仓库，不需重读全部上游。整版仍缺508题/1016正文、200实质论文导读及配套深化。

---

# 010aa已推私有main；新准确CI34230174235运行中，开始010ab发现

a8669c5c40b36c3370d38f623434672d28947a07已核对同步至PRIVATE main与codex/radiance-fields。新CI34230174235实际in_progress，句柄和准确headSha见ci-010aa-dispatch.json。后续查询同一运行；不要轮询旧34224693550，不把本地验收或旧成功当作本提交完整CI成功。交接记录只推工作分支，避免取消正在进行的main CI。

正式492主题/984篇、1143来源、415Python，第10批42/50；完整本地出版证据见publication-validation-010aa.json。新18冻结payload、旧489审校/导读对象、466旧别名对象、4555其他基线blob和137恢复载荷均按范围保全。用户预览4323保持。

下一组word2vec、glove、fasttext已定位四个原始论文入口，限定读取在discovery-010ab.json：Word2vec两文的arXiv作者/摘要/版本，GloVe的EMNLP2014元数据，fastText的TACL2017摘要与元数据；尚未读这些PDF方法正文、核作者代码或写新程序/稿件。下一步补原方法及固定版本作者项目，再做独立小规模梯度/目标检查。尤其不从摘要性能主张推导独立结论，也不把未查的fastText预印本年份混进期刊版。完整目标仍缺508题/1016篇、200实质导读和配套深化。

---

# 010aa：三题本地出版验收通过，492主题/984篇，待私有备份

2026-09-08，保全基线4eaa069c900309460770c8fb5f6f8f4c10a2c6c4。本组三题为bag-of-words、tf-idf、smoothing-language-models，已生产登记；23对应公式、四解释习题每题、9项来源和12SVG。当前492/984、1143来源、415Python，第10批42/50。

publication-validation-010aa.json及publication-evidence-010aa保存正式本地结果：83文章+7图检查，完整2120算法、55Vitest、91类型零诊断，984双语索引，1054HTML/3360公式，3项完整双语E2E28.5秒。图首轮等宽字体英文UNK标签越界，缩短后18组合/四字体通过，原失败留figures-010aa。实际查看三题zh桌面/en手机首屏和zh手机完整图，按design/article.png对照。用户预览4323，静态测试4324；Browser插件缺席，使用Chrome/Playwright。

本次先在/private/tmp/aiwiki-010aa-publication-stage演练90项正式测试及六稿实际schema，再按候选SHA原样apply。每题在pending-010/{topic}冻结6payload，共18；written草稿在drafts-010aa只加图，原文本不动。publish-text-features-010aa.py已经执行，绝不能重跑修复；未出现上一组kind或模块遮蔽问题。新测试和图检查直接执行生产MDX。详见docs/research/010-text-features-publication.md。

下一步核对私有远端并提交推送本次增量，记录准确新CI句柄；当前main51a30ce的旧CI34224693550已成功，不能代替新提交验收或继续轮询。随后研究word2vec、glove、fasttext的原论文与作者实现，尚未写这组稿；第10批另余contextual-embeddings、part-of-speech、named-entity-recognition、dependency-parsing、constituency-parsing。整版还缺508题/1016正文、200实质论文导读及配套深化。

---

# 010aa：三题六篇完整双语稿，77项MDX检查已通过

2026-09-08，基线4132fa2f179e233775c5e81b37433384d5329b94。三题稿件在drafts-010aa/{bag-of-words,tf-idf,smoothing-language-models}/，各有en/zh.mdx、metadata与validation。共23组对应显示公式、四组解释习题每题、九项新增限定来源。77项检查直接执行正文代码，六稿真实schema和MDX/KaTeX编译通过；schema提取器另有3项回归。详见drafts-010aa/README.md及docs/research/010-text-features-drafts.md。

稿件仍written，尚未冻结、制作图或正式出版；生产489主题/978篇、1134来源、412Python、第10批39/50不变。代码与preflight-010aa完全一致。不要重跑临时写作脚本覆盖复杂度等编辑。可复用新检查器已在scripts：check-text-features-drafts.py、check-draft-schema.mjs；报告要求新路径。普通Node无法导入astro:content，最终schema检查用TS AST提取真实z.object并调用astro/zod，没有更改生产配置。

下一步从三篇实际MDX生成计算图与数据，验证双语桌面/移动渲染；随后演练正式检查、冻结、生产登记与全套验收。保留原来源限定范围及1998TR版本，不能冒充modified KN/完整Katz、scikit-learn执行或真实检索质量。main51a30ce对应旧完整CI34224693550已成功，不必再轮询；新稿未触发生产CI。完整目标仍缺511题/1022正文、200实质论文导读及配套深化，继续推进。

---

# 010aa：三原型及56项检查已完成；010z完整CI成功

2026-09-08，基线b04256c3404276dfc5c05d89fbd25f698e981d0e。上一main51a30cef0111c5b57fc0c5710a54c2b66b6f0470的CI34224693550已terminal success，保存ci-010z-publication-terminal-success.json；不要再轮询或拿它替代将来的提交。

smoothing-language-models、bag-of-words、tf-idf的三个完整标准库原型、最终完整JSON输出、56项检查与哈希在preflight-010aa。词袋18项，TF-IDF18项，平滑20项；保留fsum溢出异常与Fraction截断零导致float的初次失败，修复后不放宽测试。平滑用12句/36事件/12bigram类型/9词表，Stupid Backoff质量61/45而拒绝概率PP；KN四种折扣的边缘概率精确相符。词袋小CSR27项对稠密24单元，不作内存节省假主张。TF-IDF具名公式、零向量、参考集变化各自明确。

source-evidence-010aa.md与source-downloads-010aa.json记录固定scikit-learn1.7.2文档/实现片段、IR向量公式和1998TR的限定阅读及PDF页13—17核图；上游文件不分发。研究总览docs/research/010-text-features-preflight.md。没有本组三题正文或冻结，正式仍489/978、1134来源、412Python，第10批39/50。

下一步写三篇完整双语MDX与metadata、四解释习题各题，再直接执行MDX、图与审校。冻结前核真实kind schema和正式测试演练，避免重复010z准备错误。原型与资料先私有工作分支备份，main保留已成功的出版SHA；完整目标仍缺511题/1022正文、200实质导读和配套深化，继续推进。

---

# 010z已进入私有main，新准确CI34224693550在运行

main与工作分支已核实51a30cef0111c5b57fc0c5710a54c2b66b6f0470，PRIVATE确认；出版、纠错及下一组发现记录均已备份。新CI34224693550实际in_progress，保存ci-010z-publication-dispatch.json；后续查同一运行，不再把旧34222907907当活跃。当前交接只推工作分支，避免取消完整CI。

正式489主题/978正文、1134来源、412Python，第10批39/50；本地出版证据和原失败完整保留。下一步按discovery-010aa.json推进平滑、词袋、TF-IDF；先补来源细节与原创程序，冻结前核正式schema和正式测试。整版仍缺511题/1022正文、200实质导读与配套深化，不缩小目标。

---

# 010z本地出版已备份；旧CI终态搜索断言已修正，准备推主分支

bad3544fbd21a3c41b5f188a7a835cb1af1e04e8已推私有工作分支，三题489/978完整本地验收与全部保全证据在仓库。上一main8105187的CI34222907907已terminal failure：127项E2E通过，1项把未知查询链接数量固定40而实际0。不可继续等待为运行中。新修正只让原查询UI路径/顺序与同页真实Pagefind前40目标严格一致，保留引号空查询、键盘及存储失败检查，1项2.1秒本地通过、87类型零诊断，未改搜索组件或索引。详见../corrections/010z-search-result-contract，旧失败保留。

下一步将本次修正与此前出版快进备份至private main/工作分支，记录新准确CI句柄，不能拿旧失败或单项本地通过当新提交CI成功。正式489主题/978正文、1134来源、412Python，第10批39/50；完整仍缺511题/1022正文、200实质导读与配套深化。

下一组smoothing-language-models、bag-of-words、tf-idf已做限定来源读取，discovery-010aa.json保存范围与缺口。尤其MSR落地页标1996，但链接PDF实际TR-10-98封面August1998、内页July24,1998；ACL1996记录另存入口，不能混淆版本。SLP缓存§3.6.3—3.6.4已读插值与非规范化Stupid Backoff，IR书读词袋/df/TF-IDF；没有下一组程序或正文，不增加计数。

---

# 010z：三题已通过正式本地验收，待私有出版备份

2026-09-08，保全基线0a6fc033ca8c9de28edf41f7db98bbd34e2df436。tokenization、stemming-lemmatization、ngram-models正式489主题/978正文、1134来源、412Python，第10批39/50。三题19对应公式、四习题各题、8项新限定来源和12SVG；68项生产MDX检查、6项图检查，全套2030项经典检查，87类型零诊断、55Vitest、978索引构建、1048HTML/3314公式链接及3项完整双语E2E32.9秒通过。见docs/research/010-segmentation-publication.md和publication-validation-010z.json。

保留18原冻结payload，不能重跑publish-segmentation-010z.py。初次登记kind算法值不属于schema，现生产仅algorithm→concept；正式测试迁移造成m局部遮蔽，改为fitted。原冻结文章和测试保持首次字节，生产测试以明确diff验证继承，不把失败藏掉；editorial/corrections/010z-registration有原日志、旧reviews和范围。旧written-only检查器不适用于这些checked冻结稿；新正式tests读取生产MDX。

实际查看三题中文桌面/英文手机首屏及中文手机图，对照design/article.png；图的最初脚注越界已修并保留。原预览4323可读新n-gram页，没有新增标签，E2E独立4324。复制是clipboard桩，不声称系统权限验证。

上一主提交8105187的CI34222907907最近仍in_progress且在E2E，后续只查同一句柄；等终态后再推本次main，工作分支可先备份。不能用旧提交结果替代本次出版CI。接下来完成本批余11题以及后续卷；整版仍缺511题/1022正文、200实质导读和配套深化。保持目标进行中。

---

# 010z稿件与数值修正已私有备份，新CI在运行

main与工作分支已核实到8105187318172d674d750c605069d2169dcb9ebe，PRIVATE确认。新CI34222907907实际in_progress，记录ci-010z-drafts-dispatch.json；下轮查询同一运行，勿用34221690757旧失败代替。此交接只推工作分支，避免取消main的完整检查。

三题六份完整written稿、62项MDX检查、19公式、每题四解释答案、Porter42589支持输入核对，以及1956项正式经典/机器学习检查全部已保存。下一步继续三题计算图和最终双语/浏览器验收，再冻结、登记；正文尚未增加到正式486/972计数。全部原文件保全比对4393项，137恢复原件无丢失；仅两份明确纠错的正式测试和NEXT追加有变化。整版目标仍未完成。

---

# 010z：三题六份完整双语初稿已检查；旧视觉数值契约修正

2026-09-08，基线475cc2751d4e64d36ffee3f086879d510fefb019。tokenization、stemming-lemmatization、ngram-models现在各有完整中英文written稿和metadata，共19个对应展示公式、每题四个解释答案及完整相同程序。直接MDX检查20+20+22=62项通过，六稿MDX/KaTeX编译通过；Porter参考数据再次执行MDX，42,589个支持输入无差异，14个域外不计通过。ngram的两个无效目录ID已改为markov-chains、entropy，前两次失败保留。详见docs/research/010-segmentation-first-drafts.md；草稿证据在draft-evidence-010z和各报告，工具scripts/check-segmentation-drafts.py要求新报告路径。

下一步：补三题真实计算图、字体/手机边界检查与最终双语来源核验，再冻结六文件、生产登记、最终构建文章交互/搜索验收。尚未出版三题，正式仍486主题/972正文、1126来源、409Python，第10批36/50；不能把初稿或原型计为新增验收。

475cc27的CI34221690757已terminal failure：1950项经典检查中SfM两处接受次数14/16、超分辨率一项PSNR末位差异。已保存完整失败并用本机三种BLAS线程实际复现SfM接受次数15/16而终值稳定。只修正两份正式测试的输出比较，原算法/正文/数据/图/冻结/review不动；SfM仍用1e-12比较有效下降与最终值，PSNR仅learned.mean_image_psnr使用1e-8dB绝对报告界。六项新回归与完整1956项本地检查通过，细节在../corrections/010z-vision-numerics。首次冻结测试相等断言失败也保留，现以明确继承diff校验，不覆盖冻结文件。

下一步把本轮稿件、修正及证据推送私有main/工作分支，记录新的准确CI句柄。不要再等终态34221690757，也不能把本地通过写成远端通过。完整目标仍缺514题/1028正文、200实质导读和配套深化，持续推进。

---

# 010z：三原型及限定来源已保存；010y CI 总时限修正

2026-09-08。基线17f7736aff056dedef113e3b4fffcfd5c772ddad。tokenization、stemming-lemmatization、ngram-models的三个完整标准库原型、47项测试、最终完整输出与哈希已落preflight-010z；Porter固定参考数据42,589个支持输入全部一致，14个不支持输入未计通过。保留seated阶段测试的最初失败，修正预期为1b的seate、最终seat，没有改算法迎合错误测试。

新增source-evidence-010z.md记录固定版本与实际读取位置；三份下载元数据保留URL/字节/SHA，上游材料不分发。原始nlp-discovery-010z.json仍只证明当时入口定位，不覆盖。下一步写三题完整双语正文，补公式/解释答案、计算图、直接MDX检查后再冻结出版；当前三题只有原型。

010y CI34219125706已经terminal cancelled，GitHub明确原因是check job超过15分钟总时限，非已证实的新断言失败。完整证据在../corrections/010y-ci-timeout。只将总限改为30分钟，保留全部检查和单项30秒超时。下一步提交推送到私有main与工作分支并记录新的准确CI句柄；不要再将34219125706当活跃运行。

正式计数保持486主题/972正文、1126来源、409Python，第10批36/50；完整目标仍缺514题/1028正文、200实质导读与配套深化。元指导22份及manifest已逐字节核实与私有main一致，结构154链接和4项回归通过；此处不将规范存在当内容验收。

---

# 010y主提交已备份，010z开始资料定位

私有main与工作分支已核实到7986b40db568d228963aebf2abe5110a310bc5f0，三题正式出版和全部证据已上传，PRIVATE已确认。新CI34219125706实际in_progress，准确快照ci-010y-publication-dispatch.json；下一轮查询这个运行。e7dc2c3的旧CI已成功终止，不再查询或替代新提交。

下一组tokenization、stemming-lemmatization、ngram-models的边界与入口记录于nlp-discovery-010z.json。仅资料定位：NLTK当前chapter3返回前186行，采用开头范围和tokenization定义；后文算法未读。Snowball Porter只返回标题/页面范围，算法未读；SLP3.pdf只是从已读路线定位的候选URL，未打开。不要把这些入口当作正文核验或完整方法读取。下一步固定版本、限定核读、原创程序及反例，然后双语正文。

正式计数保持486/972、1126来源、300事件、409Python，第10批36/50；完整目标仍缺514题/1028正文、200实质导读和配套深化。当前只给工作分支保存交接，避免文档推送取消main正在运行的完整CI。

---

# 010y：NLP基础三题已正式验收，待私有主提交新CI

2026-09-08，基线137f017d6b17eb27e5300af1e471d96727218bd7。nlp-overview、linguistic-structure、text-normalization已登记并各六文件冻结，不要重跑scripts/publish-nlp-010y.py。正式486主题/972正文/1126来源/300事件/409Python，第10批36/50；实质论文导读仍0。新增11来源，ir-naive-bayes原对象复用。

正式21+20+21=62项测试直接运行生产MDX；6项图绑定检查通过并由test_nlp_figure_bindings_ml_articles.py接入既有CI模式。64项出版前稿/图检查和18组隔离浏览器结果保持历史范围，不用written-only草稿检查器重跑冻结checked稿。旧初稿失败与两次图字体越界记录不覆盖。三题12张SVG、实际程序数据、19对应公式、四习题各题全部绑定。

最终类型85零诊断、55Vitest、972篇索引构建、1042HTML/3276展示公式检查通过。完整双语E2E最终3项31.2秒：真实先修跳转、章节键盘、测验、复制桩、同锚点语言切换、NLP/dependency tree/NFC缩写及hotels/酒店、demonstrative/指示表达、surrogate/代理码点正文查询、三宽/四字体；无相关控制台错误。已查看三题中文桌面/英文手机正文和配图，对照design/article.png。详见docs/research/010-nlp-publication.md。

上一主提交e7dc2c39058272ebf1d1f393fd217361ecccab9e的CI34216358878已terminal success，保存ci-010y-terminal-success.json；不要继续查它，也不能拿它替代本轮新提交CI。下一步提交推送本次出版到私有main与工作分支，记录新准确SHA/句柄；继续本批14题，先tokenization、stemming-lemmatization、ngram-models，按来源重叠组合研究并实际运行例子。完整目标仍缺514主题/1028正文、200导读和配套深化，保持进行中。

---

# 010y：三篇双语初稿已齐，准确主提交CI仍在E2E

2026-09-08。搜索修正与首篇规范化初稿已提交并原子推送私有main/工作分支至e7dc2c39058272ebf1d1f393fd217361ecccab9e；PRIVATE与两远端SHA核实一致。新CI34216358878实际in_progress：prolog成功，check已进入完整E2E。具体观察ci-010y-dispatch.json。后续查询同一运行，不因观察到进行中而重启，也不推文档到main取消它。

随后完成nlp-overview/linguistic-structure的中英written稿及metadata。当前三题六稿齐全、19个对应展示公式、每题4组解释答案，19+18+21=58项直接MDX检查通过，六稿MDX/KaTeX编译通过。新来源与阅读范围见source-evidence-010y-drafts.md和nltk-source-downloads-010y.json；研究总览docs/research/010-nlp-first-drafts.md。ir-naive-bayes生产来源对象原样复用。

引用验证器首次把Python矩阵连续方括号误判为引用；只修正为排除代码围栏和行内代码，旧失败报告/日志保留，最终NLP19项、规范化21项另报告。scripts/check-nlp-drafts.py有两行新增处理。没有修改任何生产文章或冻结记录。

下一步：给三题补真实计算图（任务三条件/表示上限，结构两棵树与Number约束，规范化碰撞/跨度/拼接），核最终双语与来源、补图和正文联合检查，再六文件冻结/登记与完整文章验收。尚未完成这三题出版，正式仍483/966，batch10仍33/50。其余517主题/1034正文、200实质导读及配套深化继续保留完整目标。

---

# 010y：搜索空结果修正通过；NLP原型和首篇双语初稿

2026-09-08，基线c5800b2e0c9ddf5eec4d918557dcf99426559dbf。先前CI34212694812已终止失败：124项E2E通过、1项空结果测试失败；终态ci-010x-terminal-failed.json。不要继续查询为运行中或重跑原SHA。

Pagefind1.5.2的最长前缀回退令no-such-topic-827442真实返回472篇。修正保留该行为，添加整体引号短语提示；既有测试核对原词40条完成结果，再用同一文本加引号核对真正0条。未更换算法或拆分连字符。修正、旧源码、准确diff、原始失败与本地日志见../corrections/010x-search-empty-query。最终类型83零诊断、55个Vitest、966篇构建、1036HTML/3238公式检查通过；联合8项E2E20.4秒，补截图断言后原用例再1项2.3秒。已查看英文手机分页和桌面/手机空结果。完整新CI仍待新的主提交触发。

NLP三原型及44项检查、完整实际输出、文件哈希已落preflight-010y。限定来源阅读补source-evidence-010y.md，下载摘要两个JSON；Unicode正式15.0.0测试文件保留在/private/tmp/aiwiki-nlp-010y，数据不分发，检查器已落scripts。原始nlp-discovery-010y.json保留其当时阅读范围，不覆盖。

text-normalization已有两种语言完整written稿、metadata、六公式、四解释答案与同一完整程序。21项直接MDX计算/对应检查通过，官方Unicode1460240次比较也重新执行实际MDX。第一次发现data-leakage未出版链接，已改目录入口，失败报告保留。尚无计算图、最终审校、冻结、注册或浏览器文章验收。nlp-overview和linguistic-structure仍只有原型；结构篇形态/语义/语用来源还需补核。

正式仍483主题/966正文/1115来源/300事件/406Python程序；第10批33/50，实质论文导读0。后续：备份此次代码和证据到私有main，保存新CI准确句柄；完成本组三篇稿/图及验收，再按17个NLP主题继续。保全旧正文/冻结/来源/review/alias/137恢复原件，目标仍未完成。

---

# 当前主提交CI与NLP下一组入口

本轮私有main已到0b26d960e18a6916ee7e90daaf67e07467af7f77，工作分支同提交已备份。对应CI34212694812实际观测in_progress，prolog成功、check仍运行；原始快照ci-010x-dispatch.json。下轮查询同一运行，不用旧成功代替，也不为记录提交重新触发main流水线。

下一组nlp-overview/linguistic-structure/text-normalization已有nlp-discovery-010y.json。仅入口和限定阅读：Stanford实时目录为2026-08-19版本，搜索旧缓存的2026-01-06不能作为当前版本；intro PDF只返回前四页摘录。Unicode17 UAX15 revision57只核元数据及等价关系，尚未核形式/算法/一致性测试。NLTK只核目录与入口许可标记，未固定Git提交或复制代码。具体任务边界和待核项在JSON；尚无本组正文/原型/注册。

---

# 010x：两题正式验收与搜索分页修复完成，待私有主提交CI

2026-09-08，基线f251cf961f4777cabf190e9fbd2f09fb6ea7d9f2。正式483主题/966正文/1115来源/300事件/406Python示例，第10批33/50，视觉卷45/45。两题各六文件已冻结，正式正文与冻结稿一致。不要重跑scripts/publish-vision-010x.py覆盖登记；后续错误走纠错档案。

两套正式检查各22项通过，执行生产MDX；41项稿件/图数据检查通过。最终类型83零诊断、55个Vitest、文案/内容、966篇索引构建及1036HTML/3238展示公式检查通过。两题完整文章E2E最终2项15.3秒，分页专门4项3.5秒；旧学习基础与延迟入口回归另有通过记录。

真实filters查询暴露旧前25条截断，已补40条一批的继续加载、缓存、重试和旧查询隔离。完整52条含目标；125条受控结果与真实双语手机45视觉主题/键盘操作通过。初次功能失败、两次测试等待竞态及归档扩展名类型错误均保留于editorial/corrections/010x-search-pagination。不能把之前组合运行的失败总态改称成功。

4175旧blob、481旧review/guide、458旧alias、137恢复原件与12冻结文件保全；三个TS容器只插入，时间线不变。搜索原组件和准确diff单独保留。详见docs/research/010-vision-publication.md与publication-validation-010x.json。用户预览4323继续，E2E用4324，无新标签。

下一步提交推送私有main并记录准确SHA的CI句柄；不能用010w旧成功替代。随后本批17个NLP主题，先nlp-overview/linguistic-structure/text-normalization，建立限定来源与独立目标。完整目标仍缺517题/1034正文、200实质导读和配套深化，目标保持进行中。

---

# 010x：八张计算图与41项正文/数值检查

2026-09-08，初稿基线227988e42d15b0b78a04d233d9a7d6c41bc7e12b。两题四篇written稿已嵌入中英桌面/手机SVG，各有原始data.json。仍未冻结/注册；正式481主题/962正文/300事件/0实质导读不变。

41项检查实际通过（1.807秒）；32项数值检查直接执行MDX提取模块，新增真实视图、框/掩码、41候选轨迹、序列有效性、校准桶及指纹检查。旧38项报告保留。最终图标题明确逐图取最大交叉熵再求均值，未改变数值。

最终配图浏览器12组（两题×两语×三宽）与四字体边界通过；每题中文桌面/英文手机均已实际查看。使用现有4323，未增用户标签。仅隔离picture验证，完整正文搜索/导航/测验/复制未测，不能提前宣称生产验收。

细节docs/research/010-vision-figures.md；figure-validation-010x.json绑定最终文件，figure-browser-validation-010x.json保存浏览器原输出。四稿去掉新增figure后与227988e字节一致。下一步最终双语/来源核读、正式测试、六文件冻结和生产注册，再串行check/build、链接/完整E2E。两题完成后第10批尚有17个NLP主题。

---

# 010x：四篇完整双语初稿与38项正文检查

2026-09-08，基线1caf7d5cbbe21a8a611a48510ef31409d49fb853，分支codex/radiance-fields。visual-data-augmentation与vision-robustness各en/zh.mdx及metadata.json已写完；仍written，无冻结/注册，正式仍481/962、300事件、0导读。

增强每语14展示公式、189行完整330参数程序；鲁棒性每语13公式、216行完整330参数程序，各四解释答案。程序与原型字节一致。scripts/check-vision-drafts.py执行MDX提取模块，32数值+6正文=38项通过（1.226秒），四稿MDX/KaTeX编译通过。规划对抗主题改为目录q入口，避免空壳链接。

本轮补FGSM/Madry威胁集合/投影与Guo校准原始定义；ECE分箱端点与NLL聚合区别已写明，候选上界只对同一有限测试集。来源补充source-evidence-010x-drafts.json，原记录不覆盖。详见docs/research/010-vision-drafts.md、draft-review-scope-010x.json、draft-validation-010x.json。

下一步原创真实数值图与浏览器阅读验证，再最终审校、六文件冻结、生产注册和完整页面E2E。不要重跑/tmp写稿脚本覆盖现有稿件。保持负面结果和标签/序列修正证据。旧主提交fad58af的CI已成功，不再查询或用它代替本组未来CI。

---

# 010x：两个完整视觉原型与32项检查；上次CI成功

2026-09-08，基线cd8027075043ac60b78160aaa7f7b8d35eab4c0a，分支codex/radiance-fields。preflight-010x内visual_augmentation.py189行、vision_robustness.py216行，各完整330参数模型。32项检查（16+16）通过，最终0.726秒；没有双语正文、图、冻结或生产注册，正式仍481/962、300事件、0实质导读。

五种增强模式保留真实对比：平移测试由0.5375到1；错误旋转标签在居中原图仍1，但正确标签的旋转图准确率0；受限混合增强位置测试0.475，没有强行调成获胜。论文方法与教学模型的区别明确：自定义池、JS系数2，无PIL量化/通道归一化，不是原AugMix或RandAugment复现。

鲁棒性比较三自定义腐蚀×三强度，常类别0.5参考，不是ImageNet-C。平移模型干净1、FGSM0.4、含原图/FGSM/三次12步PGD候选池鲁棒准确率0；epsilon0.2、步长0.04。原平移序列可能丢失条纹，已改独立居中seed47，检查每帧至少三亮像素；原输出保留，其它模型/评测字段保持。新FP为0.25/0。

来源范围见source-evidence-010x.json、docs/research/010-vision-augmentation-preparation.md。已核三论文指定HTML方法/指标和原作者固定代码；AugMix9b9824c7、robustness8190fe32。原代码有m互补权重、JSclamp/权重12；C/test.py输出19类未归一化误差，不能当15类mCE；P/test.py区别相邻与首帧。许可只读开头标识，无上游复制/执行。

下一步补Goodfellow/Madry攻击方法和校准指标原始来源，写完整两题中英正文、公式/四题答案，再做真实数值图与正式验收。1807.01697与1903.12261关系未核，别写最早公开日期。Mixup/CutMix已独立出版，不重复计数。

上次主提交fad58afb09ba8847588a919b6225f09f40b25bc9的CI34206835692已completed/success，check与prolog均成功；终态ci-010w-terminal.json。不要再查询下方旧in_progress快照或拿旧CI代替未来本组出版。

---

# 当前主提交与CI运行句柄

私有main已推fad58afb09ba8847588a919b6225f09f40b25bc9，两题正式页面本地完整验收通过。对应CI34206835692实际观测in_progress，prolog成功、check仍运行；快照ci-010w-dispatch.json。继续查询同一运行，不能用旧高斯CI或当前工作分支的后续记录提交替代。

下一组visual-data-augmentation/vision-robustness已有原始检索线索augmentation-robustness-discovery-010w.json，尚未核读算法/指标或编写程序/正文。Mixup/CutMix为已有独立主题，避免重复；1903.12261与更早1807.01697的关系要核对，不能由新编号推最早公开日期。

---

# 010w：两题本地正式出版验收完成，待私有提交CI

2026-09-08，基线8095946c6fe6fded23e7b19714437ad56dbaf8fe，分支codex/radiance-fields。正式481主题/962正文/1104来源/300事件/404Python示例，第10批31/50；实质导读仍0。super-resolution/image-restoration各双语完整正文与四原创SVG；两组六文件已冻结，无冻结后纠错。不得重跑/tmp/aiwiki-publish-restoration-010w.py覆盖冻结或重复注册。

正式两套22+22检查直接执行生产MDX；另40稿件/图数据检查通过，旧报告另存。类型80零诊断，文案/内容、962索引构建和1032HTML/3184公式片段通过。完整文章E2E两题15.7秒，键盘/同锚点语言切换/复制桩/测验/缩写和仅正文词搜索/事件日期/三宽度四字体均过；已看两题桌面手机与设计稿。用户4323保留，测试独立4324，无新标签。

详细docs/research/010-restoration-publication.md、publication-validation-010w.json；4105旧blob、479旧reviews/guides、456alias对象、137恢复原件和12冻结文件保全。src/data四TS容器只插入。新增DnCNN 2016-08-13首次arXiv事件使数量达到300，但不等于全体史实验收完成。

下一步推私有main并查本次准确SHA的完整CI，然后visual-data-augmentation与vision-robustness，接17个NLP主题。原型与图示老记录保留；scripts/check-restoration-drafts.py能识别冻结后的checked状态，正式套件是tests/test_{super_resolution,image_restoration}_ml_articles.py。全部目标仍缺519主题/1038正文、200导读和配套深化，不停在阶段计数。

---

# 010w：八张计算图与40项正文/数值检查

2026-09-08，起点e2e7fdaeac8536f76390c8a84ed9dc14cbef78af。两主题四篇written初稿已嵌入中英桌面/手机原创SVG；public/examples/vision/{super-resolution,image-restoration}/各有data.json及四图。正式计数不变479/958、299事件、0导读。

scripts/render-restoration-examples.py从MDX真实计算数据，重跑保留已有JSON字节；未来生产可用--production。scripts/check-restoration-drafts.py通过40项，包含所有原梯度检查和新增图像/轨迹/雅可比/指纹/资产引用。旧37项快照保存在draft-validation-010w-before-figures.json。

配图浏览器12组（两题×两语×三宽）及四字体边界通过；首次英文手机说明溢出已修，初次失败保留。已实际看每题中文桌面和英文手机，未新增用户标签。浏览器只是隔离picture测试，不是整篇文章验收。详情docs/research/010-restoration-figures.md、figure-validation-010w.json。

下一步最终来源/双语审校，冻结六文件，生产注册和直接执行生产MDX的正式测试；随后串行类型/构建、静态链接与两题完整E2E。目前没有冻结、注册或新CI；不要把图示测试当作正文搜索/导航/测验通过。旧研究和原型仍保留，所有新增可复用检查在scripts。

---

# 010w：四篇完整双语初稿与37项正文检查

2026-09-08，基线7582935eef1ef861e5b94a698d8b165ba01273c0，分支codex/radiance-fields。super-resolution、image-restoration各en/zh.mdx和metadata.json已写完；全部written，尚未冻结/注册，不增加正式479/958、299事件、0导读计数。

两程序160/189行、157/233参数保持原型字节。`scripts/check-restoration-drafts.py --report`直接执行MDX提取模块，通过37项（31数值+6正文检查）；四稿MDX/KaTeX编译通过。每篇四解释答案、六锚点、两语公式/代码一致。SR手写MSE链接已改为目录真实mean-squared-error。细节 `docs/research/010-restoration-drafts.md`、`draft-validation-010w.json`。

补核FSRCNN物理页4–5和官方ESPCN/SRGAN/Real-ESRGAN摘要，限定方法方向、不采用成绩；原证据不覆盖，新记录source-evidence-010w-drafts.json。CVF403已如实记载。原型负面结果保留：三次略胜SR网络，复原二次基线变差，学习插件数据残差非单调，4×4雅可比只是局部诊断。

下一步两主题真实数值图/数据和浏览器稿件检查，然后最终审校、六文件冻结、生产注册和正式测试/最终E2E。不要重跑/tmp写作脚本覆盖已编写稿件；新可复用检查已在scripts内。旧记录的tools/verify-010w.py当前不存在，本轮实际保全工具为scripts/verify-preservation.py，基线全部blob逐字节比较，NEXT只允许前置新内容。

---

# 010w：超分辨率/复原两个原型；高斯 CI 已成功

2026-09-08，基线f0ae41ae7bca3dc1517524cdfc053bda9ee5fee4，分支codex/radiance-fields。正式仍479/958、299事件、0实质导读；本组无正文、配图、冻结或生产注册。

`preflight-010w/` 已有独立完整SR160行/157参数、复原189行/233参数程序和实际输出；31项检查通过，最终1.992秒。SR采用3-1-3有效卷积、半像素三次预放大和相同中央裁边，三次基线略胜模型；复原包含完整残差CNN/BN梯度、非对称循环模糊/伴随、FFT数据步与平方梯度先验，学习插件无一般收敛保证。不要隐藏这些结果。BN测试首轮期望形状不匹配，显式广播后通过；没有为通过测试改变算法。

研究范围见 `docs/research/010-restoration-preparation.md`、`source-evidence-010w.json` 和原下载/代码记录。SRCNN v3只核PDF3—6，DnCNN v1只核3—4，去噪先验只核2—3；FSRCNN只下载，ESPCN只发现摘要。DnCNN原作者固定DagNN构图把分支与输入相加，训练标签未读，不能把它误称为论文正噪声残差；上游未复制/执行，许可未确认。

下一步补必要方法来源及现代SR路线，写两题完整双语稿与数值图，再正式审校/注册/测试。SRCNN官方首次arXiv为2014-12-31，不能由1501编号猜年份。两个原型只是教学缩小版，数据/退化/优化/BN统计与论文不同。

高斯主提交30f406ec5996ab8bd01be761e17a3f008396beba的CI34201908520已确认completed/success，check与prolog均成功；终态存 `ci-010v-terminal.json`。不再轮询下方旧in_progress快照，不拿旧CI替未来两题出版。

---

# 最新主分支与高斯 CI 句柄

私有main与codex/radiance-fields已推30f406ec5996ab8bd01be761e17a3f008396beba；对应完整CI34201908520实际观察为in_progress，见ci-010v-dispatch.json。继续查同一运行，不拿NeRF的成功或本地检查代替。当前工作分支codex/radiance-fields，下一组super-resolution/image-restoration，已有线索和待核范围在下方。

---

# 010v：三维高斯本地出版验收完成，待私有提交 CI

2026-09-08，基线37862020d5b7e64e99a4cb2f271196797f8a476a，分支codex/radiance-fields。正式479主题/958正文/1094来源/299事件/402Python程序，第10批29/50，实质导读仍0。高斯每语14公式/200行完整程序/四解释答案/九来源；27正式检查全通过，六文件冻结与五图示依赖已绑定。没有冻结后纠错，正式两语与冻结稿一致。

四图来自真实训练、投影椭圆和克隆/分裂核积分比例，渲染器 `scripts/render-gaussian-examples.py` 保存原数据字节。78文件类型零诊断；文案/内容、958索引构建、1028HTML/3134公式片段通过。高斯与NeRF两组最终页面E2E 14.7秒通过：键盘、同章节切换、复制、测验、缩写及正文词、日期、三尺寸、四字体、公式真实滚动，无页面/控制台错误。实际看中文桌面、英文手机、中文手机图；复用4323，测试独立4324，无新用户标签。

详情 `docs/research/010-gaussian-splatting-publication.md`、`publication-validation-010v.json`；4054旧文件/旧稳定对象/137恢复原件保全，工具 `tools/verify-010v-publication.py`。旧初稿22项和快照仍保留原范围，不刷新旧SHA；正式入口 `tests/test_gaussian_splatting_ml_articles.py`。不得重跑/tmp中的作者、注册、冻结脚本。

下一步推送并核实本次准确SHA的CI，然后超分辨率/图像复原。`restoration-discovery-010v.json` 只有原论文检索摘要线索；SRCNN arXiv编号1501不直接等于首次提交年，需官方历史核对。两新题未读全文或代码，也无程序/稿件。NeRF旧CI已成功，不能代替本次；全目标仍缺521主题、1事件、200导读及配套深化。

---

# 010v：高斯完整小模型与两语初稿；NeRF CI 成功

2026-09-08，基线 30a0dd7c860a0376e52878c782619fbd8e8f5e8e，分支 codex/radiance-fields。`gaussian-splatting/en.mdx`、`zh.mdx` 为 written 完整初稿，各14展示公式、200行相同完整程序、4解释答案、9限定来源。没有冻结、注册或增加正式计数；仍478/956、298事件、0实质论文导读。

原型 `preflight-010v/gaussians.py` 训练3图元/69参数，位置/尺度/四元数/不透明度/一阶方向颜色都有完整梯度；包括投影形状随中心变化和方向颜色的中心路径。4个8×8合成训练视图，另2位姿留出；固定数量训练，克隆/分裂/剪枝单独演示，无CUDA/真实数据复现。18核心+4稿件检查通过，最终1.126秒；MDX/KaTeX两稿编译通过。引用扫描首次误认代码下标，改为代码块外扫描后通过，不是正文事实错误。

来源范围和差异见 `docs/research/010-gaussian-splatting-preparation.md`、`source-evidence-010v.json`，原数据与指纹在preflight目录。完整许可证已读，无上游复制或执行；distCUDA2统计、原文归属指代及出版月份冲突仍未采用。下一步原创计算图及浏览器检查，然后最终双语审校、冻结、正式注册/测试和页面E2E。不要重跑临时 `/tmp/aiwiki-write-gaussian-drafts-010v.py` 覆盖稿件。

NeRF主提交7252ef2170fedb52a7616f0ef8628d2c39cae5dd的CI34199736844已确认completed/success，check与prolog都成功；终态存 `ci-010u-terminal.json`。不再查询下方旧queued快照，也不拿NeRF CI代替未来高斯出版检查。

---

# 最新私有主分支与 CI 句柄

NeRF 已推私有 main 与 codex/radiance-fields：7252ef2170fedb52a7616f0ef8628d2c39cae5dd。对应 CI 34199736844 实际观察为 queued，记录在 ci-010u-dispatch.json；继续查询同一运行，未到终态前不声称成功。当前工作分支 codex/radiance-fields，继续三维高斯表示；上方派发记录与下方本地验收是不同证据。

---

# 010u：NeRF 本地出版验收完成，待精确提交远端 CI

2026-09-08，基线 661b65ec8721820c419586cb9f75abba28f8022f，分支 codex/radiance-fields。正式 478 主题/956 正文/1085 来源/298 事件/401 Python 程序，第10批28/50；实质论文导读仍0。NeRF 两语各13公式、218行完整训练程序、4解释答案及4限定来源；29项正式检查通过，六原件冻结且reviews绑定五项数据/图依赖。

76文件类型零诊断；文案/内容通过，最终956索引构建、1026HTML/3106公式与片段检查通过。修正后完整文章E2E 14.9秒，通过目录键盘跳转、同章节中英切换、复制、测验、NeRF缩写及仅正文关键词搜索、首次提交事件及三尺寸/四字体/公式实际滚动。已看中文桌面、英文手机及中文手机图，与设计图对照。首轮静态与页面检查发现中文裸双星号，七个确切片段修正并保留原件、原审校、逆向验证，见 `editorial/corrections/010u-chinese-emphasis/`，不能覆盖冻结中文。完整记录见 `docs/research/010-nerf-publication.md` 与 `publication-validation-010u.json`。

4020旧文件与稳定对象、137恢复原件保全，工具 `tools/verify-010u-publication.py`；旧 `verify-010u.py` 和预检24项快照对应初稿状态，不重跑后刷新旧记录。正式入口 `tests/test_nerf_ml_articles.py`。不得重跑本次临时注册、冻结或作者脚本。

下一步推送并核实本次准确SHA的CI，再继续Gaussian splatting。固定模型与渲染核新核读范围见 `gaussian-code-reading-010u.json`；已确认克隆没有立即位移、分裂不保持简单体积和、反向T除以1-alpha等。许可证全文已读，有限制，未复制上游代码。distCUDA2具体统计、SH/四元数辅助、完整训练流程、论文归属/发表日期冲突仍待核；高斯无程序或正文。完整目标仍缺522主题、2事件、200实质导读及配套深化，不缩减。

---

# 010u：NeRF 双语初稿、完整训练与四图已落仓

2026-09-08，分支 codex/radiance-fields，基线 1cb95b369fbca23f905b30ed7bb6759dfa43dbef。`nerf/en.mdx`、`zh.mdx` 为完整 written 稿，各 13 公式、完整同源 NumPy 程序、实际输出、4 解释答案和 3 项限定来源；未冻结或注册，正式仍 477/954、297 事件、0 实质论文导读。两套各 427 参数网络已实际训练，另有两留出位姿及训练均值基线。

原型 20 项加稿件 4 项检查、两稿 MDX/KaTeX 与全站内容结构通过。四图及 data.json 来自实际训练，渲染器 `scripts/render-nerf-examples.py` 保持旧数据字节。隔离图容器六组检查覆盖两语三尺寸、四字体、资源切换与页面错误；首轮英文手机两行越界已修，失败/成功快照均保留。已实际看英文手机与中文桌面图，不冒充整篇文章验收；复用 4323/PID12822，未开用户标签。

研究及确切来源范围见 `docs/research/010-radiance-fields-preparation.md`、`source-evidence-010u.json`；原下载日志保留。20 项测试在缩小网络检查全部 85 参数，完整训练用 427 参数/网络；不能混写规模。初始输出原件保持，当前概率归一化更稳，最大末位差异约 6.51e-19。不要重跑 `/tmp/aiwiki-write-nerf-drafts-010u.py` 或元数据写入器覆盖当前稿。

下一步：NeRF 最终双语/内容/图示审校、冻结六文件与正式测试、注册后完成文章 E2E 和构建，方可增加出版计数。Gaussian splatting 仅核 PDF 3—6 页，尚无程序或正文；固定上游文件已下载，模型/核函数及许可完整条款仍待核读。论文与代码的克隆、分裂、尺度、反向透明度疑点见来源记录，不采纳未核结论。全量旧文件保全用 tools/verify-010u.py；010t 的精确 SHA CI 已成功，不重跑无改动网站测试。

---

# 元指导已核验，010t CI 已成功

2026-09-08：用户要求先确保全部元指导落仓。22 份规范逐字节匹配私有 main 558c0545b15c53ce94948840651a1a106d42ed6c；154 个本地链接及 4 项规范回归通过。证据见 `editorial/checkpoints/2026-09-08-guidance/`，入口与要求对照仍使用既有规范，不新增重复政策。

010t 修正提交的 CI 34195865486 已实际核实 completed/success，check 与 prolog 均成功；终态保存于 `editorial/corrections/010t-output-tolerances/ci-terminal.json`。下方 in_progress 记录是历史快照，不再轮询该运行。

当前分支 codex/radiance-fields；`preflight-010u/` 的 NeRF 程序与测试仍为未出版准备资料，本次规范核验未修改或纳入审校。后续先整理其实际来源读取范围与数值检查证据，再推进 NeRF/Gaussian splatting。本次不增加正式内容数量。

---

# 最新修正远端与运行句柄

私有main与工作分支已推558c0545b15c53ce94948840651a1a106d42ed6c；新CI34195865486已实际观察为in_progress，见editorial/corrections/010t-output-tolerances/ci-dispatch.json。继续查这一运行，旧34195281809已失败并已归档。两处比较修正的1738项本地检查通过，内容/冻结/图示均未改；不要重建或反复重跑无变化的本地网站。

---

# 010t CI 浮点比较已修，待新提交完整检查

14c3fe73e66fa8013ae492e9555b7fe4b588f142的CI34195281809已确认completed/failure，不再运行。失败为两处字典浮点逐位相等；同输出既有1e−12容差核对已通过。现仅复用原equivalent助手改两处，新增2项错误拒绝回归；34+30+2通过，原经典/ML范围1738项6.737秒通过。更改与原件/失败日志/指纹见editorial/corrections/010t-output-tolerances。

十二冻结文件、正文、程序、输出、SVG与原reviews保持不变；当前正式测试两文件与冻结测试副本的差异有上述纠错链，不要覆盖冻结副本或刷新旧publication-validation-010t.json。新完整CI必须按推送后的新SHA核实；随后继续NeRF/Gaussian splatting。当前477/954、297事件、400Python程序、0实质论文导读不变。

---

# 最新远端：SfM/点云已推 main，新完整 CI 正在运行

主分支与私有远端已核实为14c3fe73e66fa8013ae492e9555b7fe4b588f142。CI34195281809实际观察为in_progress；最近check在validate:content、Prolog成功。继续查同一运行，不拿旧结果或本快照冒充终态。四新页实时预览4323均HTTP200，派发记录ci-010t-dispatch.json。

下一组NeRF/Gaussian splatting仅完成官方arXiv元数据与摘要发现，见radiance-source-discovery.json；全文、补充与代码尚未核读。3DGS的arXiv首次提交日不能冒充TOG发表或首次公开日期。当前477/954、297事件、0实质论文导读及全部缺口保持；下文出版验证仍有效。

---

# 010t：SfM 与点云已完成本地出版验收，下一步推送核实 CI

2026-09-08，基线424122bc3b719039f5fa5516723562b5e91333bf，分支codex/sfm-point-clouds。当前477主题/954正文/1081来源/297事件/400Python程序，第10批27/50；实质论文导读仍0。两题四正文checked，SfM每语15公式/288行程序，点云每语14公式/211行程序，均有四解释答案和四张原创图。15来源、三条首次提交UTC事件、目标/别名/关系/测验已注册。

正式34+30=64项检查、类型75文件零诊断、文案/内容、954索引最终构建、1024HTML/3080公式链接通过。最终新旧四组E2E17.8秒；截图取景调整后新两组10.0秒通过，涵盖切换/复制/测验/双语缩写/日期、三尺寸、长公式真实滚动及四字体边界。普通figure默认边距挤窄手机图，唯一CSS规则恢复阅读栏宽度；原深度/立体回归通过。复用4323/PID12822，静态E2E独立4324，未增用户标签。实际截图与设计对照范围见publication-validation-010t.json及docs/research/010-sfm-points-publication.md。

每题sha256.json固定六原件，共12文件；正式reviews绑定十图示依赖，渲染器单独在illustration-renderer-010t.json登记，未放宽依赖契约。原53/62项准备快照保留旧SHA；当前用tests/test_structure_from_motion_ml_articles.py和tests/test_point_clouds_ml_articles.py验证生产文章。3962旧文件与旧对象、旧E2E和137恢复原件保全，工具tools/verify-010t.py，报告preservation-010t-publication.json。

下一步核对本次私有远端实际SHA与新CI；此前e9e8743/34191289951成功不能代替新CI。然后继续nerf、gaussian-splatting，剩523主题、3事件、200实质论文导读及配套深化/整版验收。不得重跑/tmp/aiwiki-register-written-010t.py、/tmp/aiwiki-freeze-review-010t.py或旧初稿写入器覆盖冻结。

---

# 010t：SfM/点云四稿与八图已齐，下一步正式接入及整页验收

2026-09-08，分支 codex/sfm-point-clouds，基线 f62335bbde93b0a913028d5d59981b2f116c92b7。structure-from-motion 两语完整 written 稿已新增，每语 15 展示公式、288 行完整程序、四解释答案、四限定来源；point-clouds 两语稿补了计算图与坐标变化解释，每语仍 14 公式、211 行程序、11 来源。两题元数据均在对应 pending 目录，未冻结、未 checked、未正式注册；正式仍 475/950、294 事件和 0 实质论文导读。

八张原创建模图和两个 data.json 在 public/examples/vision/{point-clouds,structure-from-motion}，生成器 scripts/render-sfm-points-examples.py 先运行原程序并与记录核对，保留已有 JSON 字节。62 项检查通过（26+23+4+5+4，1.058 秒）；四稿 MDX/KaTeX 和定向文案检查通过。图示脚本 scripts/check-sfm-point-figures.mjs 在健康本项目 4323/PID12822 上复用预览，检查隔离 picture 容器的 390/768/1536、四种字体和真实 currentSrc，12 案例通过；实际查看两题中文手机/英文桌面截图，未新开用户标签。它不证明完整文章页面验收。

最新指纹与范围在 preflight-010t/draft-figures-validation.json、figure-browser-validation.json；旧 validation.json 是加入图示前的历史快照，不刷新其 SHA。原两个程序、输出和原 53 项测试均未改；只新增九项检查。Hartley 新来源在 source-evidence-010t-sfm.json：原镜像超时/证书失败，另一大学镜像成功，正文编码损坏，实际看物理页 4—5，不能声称全文核读。

下一步：逐篇核对最终稿/来源/双语与图示，按既有流程冻结六文件、创建正式自包含测试和最终审校记录、注册来源/目标/别名/关系/测验；运行类型、内容、文案、构建/搜索、链接/公式与真实两语文章 E2E，检查全文阅读、复制、测验、切换、搜索和三尺寸。全部通过才计入出版，继续 NeRF/Gaussian splatting。不得重跑临时 SfM 或点云初稿写入器覆盖当前稿件。剩余完整目标不变，私有备份与旧内容保全继续执行。

---

# 010t：点云双语完整初稿与 SfM 程序已保存，待图示及 SfM 正文

2026-09-08，分支 codex/sfm-point-clouds，基线 e9e8743498270441e69264baad7c484bcf7bef5b。正式仍 475 主题/950 正文/294 事件/0 实质论文导读；本次准备不增加出版计数。point-clouds/en.mdx、zh.mdx 为 written 完整稿，每语 14 展示公式、211 行完整程序、实际输出、四解释答案、11 个限定来源。元数据未注册；尚未冻结或 checked。

preflight-010t 包含 SfM 程序、点云模型及实际输出，53 项检查通过（26+23+4），最新合跑 0.509 秒；两语 MDX/KaTeX 与定向文案检查通过。指纹和范围见 preflight-010t/validation.json；资料见 docs/research/010-sfm-points-preparation.md、source-evidence-010t.json，原始下载日志另存 research-downloads-010t.json 和 research-code-downloads-010t.json。PDF 不在 repo，仅保留 URL/版本/指纹及真实核读范围；缓存 /private/tmp/aiwiki-sfm-points-010t。

重要边界：点云玩具模型与方差基线在 16 个测试物体上均 100% 分类，逐点标注 351/384；不是榜单或优越性证据。DGCNN 首次提交已纠正为 2018-01-24 UTC。SfM 使用受污染的同一份观测、57 次可见观测、非最小 DLT 和密集 J/H；单位基线不代表米制尺度。不得将 42 变量导数检查说成所有场景完整验证。上游代码未执行。

下一步：点云计算图与真实阅读页面、逐篇双语复核；继续 structure-from-motion 完整双语正文/元数据，再按规范完成冻结、注册、构建与保全。不要重跑临时 /tmp/aiwiki-assemble-point-draft-010t.py 覆盖新稿；复用仓库中的完整 MDX 与程序。此前下载但未核读的 SfM 文献不能当成已解决来源。完整目标仍缺 525 主题、6 历史事件、200 实质论文导读及配套深化/整版验收。

上一元指导提交 e9e8743 的 CI 34191289951 已实际确认 completed/success，终态见 editorial/checkpoints/2026-09-08-governance-traceability/ci-terminal.json。该成功不代表本次准备材料的独立远端 CI。下文旧状态保留为历史。

---

# 元指导对照表已补齐；上一出版 CI 已确认成功

2026-09-08：规范现为 22 份，新增 docs/governance/REQUIREMENTS.md，将原方案要求按 R01—R19 对应到执行规范与验收证据。规范检查 22 文件/154 本地链接及 4 项回归通过；指纹与实际检查范围见 editorial/checkpoints/2026-09-08-governance-traceability/verification.json。内容数量与生产文件不变。

上一出版提交 82cc4a1134422dae631cea5f14013973552cb8e3 的 CI 34189587883 本次已实际核实 completed/success，终态见 ci-010s-terminal.json；下文 in_progress 是旧观察，不能用于新提交的 CI 声明。

当前分支 codex/sfm-point-clouds，preflight-010t 中已有未跟踪的 SfM 准备程序、测试和输出，本次只处理规范，保留这些文件，不宣称本轮重新运行或审校。后续继续前核读并保存其研究与验证范围；不能按下文旧“尚未开始”记录覆盖它们。规范提交只包含明确列出的规范和检查记录。

---

# 最新发布与CI定位

主分支与私有远端已核实为82cc4a1134422dae631cea5f14013973552cb8e3。新CI34189587883已实际观察到in_progress；继续查询同一运行，不能拿旧成功或本快照代替实时终态。派发记录见ci-010s-dispatch.json。工作区出版内容与保全已检查，下一步SfM/点云研究尚未开始。

---

# 续做：深度估计与立体视觉正式出版，下一题SfM与点云

基线ccb0aca71919b37d1458d826ce57992e3aaee015，分支codex/depth-stereo。当前475主题/950正文/1066来源/294事件/398Python程序，第10批25/50；实质论文导读仍0。两题四正文各语12公式、200/175行完整程序、真实输出、四解释答案、八张原创图与54项正式检查（28+26，其中数值42）通过。

类型73文件零诊断，文案/内容、950索引最终构建、1020HTML/3022公式链接与最终两组E2E命令9.3秒通过。两语交互/搜索/九事件精度、390/768/1536及四字体边界均检查；手机长公式的实际局部滚动另核实。复用4323/PID12822，四页HTTP200，测试独立4324，未新开用户标签。

十二冻结文件在depth-estimation和stereo-vision的sha256.json，原件不改。正式中文粗体修正在editorial/corrections/010s-chinese-emphasis；立体两语随后补足极点条件/共面推导，见010s-epipolar-explanation，中文修正链按原件SHA接续。生成器scripts路径不属原review依赖契约，初始记录保存在review-generator-binding-010s.json，另以illustration-renderer-010s.json绑定脚本；正式review每题五图示依赖。没有放宽校验器。

3871旧文件与旧对象、原E2E和137恢复原件保全，报告preservation-010s.json，可复跑tools/verify-010s.py。原42/47/53项预检是阶段证据；部分稿件用例只断言written，出版后请用tests/test_depth_estimation_ml_articles.py、tests/test_stereo_vision_ml_articles.py，不能倒改文章状态。不得重跑/tmp/aiwiki-publish-depth-stereo-010s.py或临时初稿写入脚本覆盖冻结和纠错。

下一步structure-from-motion与point-clouds，可联合研究几何重建和点集表示但保持独立主题；接着NeRF、Gaussian splatting。尚未开始这两题研究。剩525主题、6历史事件、200实质论文导读及配套深化和整版验收，完整目标不变。上一主分支66b0fda/CI34186601511已核实成功；本次新提交CI必须另查准确SHA。

---

# 最新核实：主分支字体修复 CI 成功，继续深度图示与立体视觉稿

CI34186601511已按headSha66b0fda9aa02104df2712bdcdb17787691bb2e45确认completed/success，终态见editorial/corrections/010r-tracking-fonts/ci-result.json。下文“运行中”是之前观察，已被此终态更新；不要重启或沿用旧失败。当前工作分支已有947348916de23f39494131766fde3e9144692f60的完整深度双语初稿及47项检查，后续文档提交保存终态和保全证据。正式仍473主题/946正文。

---

# 续做：深度估计双语完整初稿已写，待图示与立体视觉稿

基线66b0fda9aa02104df2712bdcdb17787691bb2e45（已推私有main），分支codex/depth-stereo。该提交的远端CI34186601511已确认运行中，最近进入E2E，Prolog任务成功；须继续查同一运行，不把旧失败或局部成功当最终状态。

深度估计en.mdx/zh.mdx在depth-estimation目录，每语12展示公式、200行完整代码、真实输出、四解释答案；metadata含14限定来源、五拟增首次提交日、目标/测验/关系。MDX/KaTeX和定向文案检查通过；47项联合测试0.086秒通过（42预检+5新增稿件检查），文件指纹绑定在draft-validation.json。两语论点/公式/代码/习题对应；状态written，未冻结、未注册，正式仍473主题/946正文。

下一步：深度估计原创计算图与响应式检查，完成stereo-vision双语正文，再执行正式审校/冻结/注册/出版。两个已验证程序和九论文范围见preflight-010s、source-evidence-010s.json及docs/research/010-depth-stereo-preparation.md。不要重跑临时写稿脚本覆盖新稿；保留先前预检42项和既有纠错证据。完整目标与缺口不变。

---

# 续做：字体溢出已修，深度与立体视觉研究/42项预检完成

2026-09-08，分支 codex/depth-stereo，基线49e0166a306132ef396651c747a8b5ec70746952。正式仍473主题/946正文/1046来源/285事件/396Python程序，第10批23/50，实质论文导读0；预检程序不增加这些数量。

目标跟踪英文两标题简化，四图×四字体全部无越界，原图/生成器/原测试/审校保存于 editorial/corrections/010r-tracking-fonts。28项正式测试、类型73文件零诊断、最终946索引构建、1016HTML/2974公式链接与双语E2E8.7秒（命令9.3秒）通过。没有重跑生成器或改data.json；原六冻结和旧纠错保全。首次类型错误由原测试归档后缀造成，改存.ts.txt保留字节；首次E2E误用另一项目Logic Wiki的4322服务而404，现禁止自动复用并支持AI_WIKI_E2E_PORT，使用4324通过，未停止用户其他进程。预览4323/PID12822正常。旧主分支CI34184936259失败记录真实保留；新提交完整CI须单独核实。

深度/立体研究见 docs/research/010-depth-stereo-preparation.md；来源证据 source-evidence-010s.json；两个独立程序及输出/42项测试/检查指纹见 preflight-010s。九PDF只读列明范围，七arXiv首次提交日已核实，固定Monodepth2代码只读未运行。Eigen v1成对误差系数与DA3 v1射线/相机恢复约定的冲突已看原PDF并独立验证；不能照搬未协调的公式。深度29参数/36输入梯度，立体6参数/60输入梯度及八方向SGM穷举核验、遮挡误通过/双峰反例全部保留。

下一步写 depth-estimation 与 stereo-vision 两篇完整双语稿、各四解释答案、元数据引用和原创计算图，再做MDX/数学/双语审校、冻结保全与正式出版。暂未创建正式正文，不能标checked。临时缓存 /private/tmp/aiwiki-depth-stereo-010s 可供继续核读；可复用元数据获取器已存 scripts/research-depth-stereo-metadata.py。完整目标仍缺527主题/15事件/200论文导读及配套深化和整版验收。

---

# 续做：元指导远端已核实，先修复跟踪图的 CI 字体溢出

2026-09-08：21 份元指导已存在于 PRIVATE 远端 main a02807bfea45c187314096b45501b7c44c52ad71，结构检查与四项校验器回归通过，逐文件指纹见 editorial/checkpoints/2026-09-08-governance/verification.json。规范未变，旧记录继续保留。

该提交 CI 34184936259 实际为 completed/failure：110 项 E2E 通过，目标跟踪失败。英文手机图标题“3. Keep the low-score third frame”“4. Direction of circular alignment”在 CI 字体下越界。先按纠错规程保留原 SVG、生成器和审校，缩短标题或调整换行，不修改边界断言。勿重跑旧生成器覆盖已经保全的 data.json 末位或历史纠错。

当前分支 codex/depth-stereo，正式数量仍 473 主题/946 正文，论文导读 0。工作区 preflight-010s 已有 depth.py、stereo.py 和两组计算测试，属于尚未出版的准备材料；不要清理。论文/代码核读缓存位于 /private/tmp/aiwiki-depth-stereo-010s，研究范围、代码版本与源文潜在公式歧义仍需完整整理入库，不能仅凭缓存存在声称完成研究。原续做记录以下原样保留。

---

# 续做：目标跟踪正式检查通过，待继续深度与立体视觉

本增量基线9f1be1defb8cc09d569e27ca0bffc639ca8bb78f，分支codex/object-tracking。当前473主题/946正文/1046来源/285事件/396Python程序，第10批23/50；论文导读仍0。新提交CI须按实际新SHA单独查；上一8dd2c477054e09835521ade1dae342ff7e4fe87e/CI34182734244已确认success。

object-tracking两语言正式checked，28项计算/双语/图示检查、每语12公式/四解释答案/342行程序通过，22来源与七事件按ID唯一合入。六文件冻结在object-tracking/sha256.json，sources.json原注册表另保留。正式测试tests/test_object_tracking_ml_articles.py自包含，不重复计算审计副本。

类型73文件零诊断，文案/内容、946索引最终构建、1016HTML/2974公式链接通过。最终双语E2E8.9秒/命令10.0秒，HOTA搜索、测验、复制、切换、七日期、390/768/1536布局与SVG文字边界均通过。查看了中文桌面/英文手机首屏、双语手机图、中文手机Joseph公式和修后英文页脚；复用4323，未新开用户标签。

冻结后英文图页脚裁切已修，三原件和原审校在editorial/corrections/010r-tracking-figure；重渲染循环核产生约1e−17末位差异，保护断言拦截，验证1e−14以内一致后保留原data.json，不能刷新历史SHA。初次Source年份null导致七处类型错误，已在新TS行改undefined。正文、数学和程序未改。出版/纠错/保全详见docs/research/010-object-tracking-publication.md与preservation-010r.json；3826旧文件及137恢复文件完整保全。

不得重跑/private/tmp/aiwiki-formal-tracking-010r.py或旧初稿生成器。下一步depth-estimation与stereo-vision联合核读几何、标定、匹配与深度歧义，但两篇保持独立；目前尚未研究。仍缺527主题、15条事件、200实质论文导读和配套深化/整版验收，目标保持完整。

---

# 续做：目标跟踪完整双语、四计算图与28项检查通过

分支codex/object-tracking，基线ee358dce5b34f8ada674a6a6f2a1c98fdbf9348e。正式仍472主题/944正文/1024来源/278事件/395Python程序，第10批22/50。上一视频/动作8dd2c477054e09835521ade1dae342ff7e4fe87e的CI34182734244已实际确认completed/success。

完整初稿位于object-tracking/en.mdx、zh.mdx，metadata.json与sources.json同目录。每语12展示公式、342行完整程序/真实输出、四解释答案、22限定来源，七拟增事件。新增MOTR/CoTracker方法范围及HOTA出版社日期单独保存在source-evidence-010r-supplement.json，不覆盖旧证据。两MDX带图编译、24KaTeX公式及新稿定向套话扫描通过。

preflight-010r/test_tracking_drafts.py直接执行正文代码，包含22数值+6双语/输出/元数据/事件/范围/图示，共28项0.070秒通过。draft-validation.json绑定十一文件；初始validation、validation-v2及audit-core-v1不改。scripts/render-tracking-example.py生成双语桌面/手机四SVG与data.json，数值来自正文；已用实际Chrome同源img查看四图，PNG/OCR补核标签，不能把OCR误读的数字当成结果。现有4323预览复用，未开新用户标签。

失败已在研究记录说明：检查器先漏remark-math；英文正文集合花括号又触发MDX，改为等义文字；JSON列表/元组直接比较导致图示测试失败，改为结构和容差比较；about:blank本地img解码失败，同源页面成功。不得重跑/private/tmp/aiwiki-write-tracking-draft.py覆盖修改后的稿件。

下一步正式测试副本/六文件冻结/审校，按ID去重合入22来源与七事件、别名/导读/测验/关系，再跑类型、文案、内容、最终构建、静态链接、整篇双语浏览器与保全后出版。当前written，不是checked；正式源文件尚未创建，完整流程验收未做。仍缺528主题、22事件、200篇实质论文导读和配套深化/整版验收。下一题depth-estimation可与stereo-vision共用研究，尚未开始。

---

# 续做：目标跟踪研究与22项计算预检完成

基线8dd2c477054e09835521ade1dae342ff7e4fe87e，分支codex/object-tracking。正式仍472主题/944正文/1024来源/278事件/395Python示例，第10批22/50；目标跟踪尚未写双语正文，不计入正式数量。上一视频/动作提交的CI34182734244已按准确headSha查询，最近状态in_progress，不能写成功。

当前入口docs/research/010-object-tracking-preparation.md和editorial/pending-010/preflight-010r/README.md。七篇原始论文限定核读、七项首版历史与三个截止日期前固定GitHub版本已记录；17个PDF/代码缓存文件中两份只下载未读，证据如实区分。随后补读KCF5—7页/SiamFC5—6页，HOTA8页和DeepSORT2页实际视觉核对。

原创tracking.py包含矩形Hungarian、允许未匹配的门控分配、真实dt的中心Kalman/Joseph更新、两轮跟踪与寿命、原始模板相关、循环高斯核FFT、单类MOTA/全局IDF1/TrackEval约定HOTA。22项测试0.061秒通过，含分配穷举、信息形式后验、全部两ID时序排列账本和32组FFT/稠密核对照。当前三文件SHA在validation-v2.json；原20项validation.json对应三文件逐字保全于audit-core-v1，勿刷新历史SHA。

关键区别：HOTA论文公式15与固定TrackEval实际匹配不同；CLEAR空帧偏好重置、ByteTrack严格阈值与本例包含等号的门限有明确范围。程序不复现检测器/Re-ID、完整KCF图像流程或基准预处理。两个对象框全对但后半交换ID时MOTA0.75、IDF1为0.5、HOTA约0.57735；低分例仅产生漏帧而无ID交换，别写成必然切换。

下一步完整双语、metadata（先修候选object-detection/matrix-multiplication/covariance-correlation均已查目录）、引用/七事件去重、计算图、四解释答案、正式测试与浏览器/保全。仍缺528主题、22事件、200实质论文导读和配套深化/整版验收。已确认健康的4323预览继续复用，不开新用户标签。不要重跑010q一次性出版脚本。

---

# 续做：视频理解与动作识别已合入，正式检查通过

本增量基线36eefed16957831846a37c1f64827d25c1e34f16，工作分支codex/video-action。本地正式472主题/944正文/1024来源/278事件/395Python示例，第10批22/50；论文导读仍0，完整百科未完成。本提交的远端CI须按实际新SHA另查；上一图像检索987d10d0ce5851363133355086376e63a5b05ac3的CI34180451101已确认completed/success。

两篇各8组公式、四组解释答案，完整中英文论证/程序/输出对应。36项联合正式检查通过；八张双语桌面/手机SVG与两份实际data.json绑定10个依赖SHA，12个原稿/程序/输出/测试文件冻结。保留72参数时空核与24参数3D分类器的简化范围，以及分类预测[0,0]对真值[1,0]仍有错误。没有完整TimeSformer、真实视频性能或AVA框评测复现声明。

Astro73文件零诊断，文案/内容、944索引构建、1014HTML/2950展示公式及内部链接通过。最终两组双语浏览器检查各7.5秒、总11.6秒通过；390/768/1536宽度检查、测验/复制/切换/TimeSformer与SlowFast检索/11事件均有证据。实际查看两篇的双语手机图、中文桌面图和手机公式，另看视频中文桌面首屏与动作英文手机首屏。长公式局部横向滚动。保全3774旧文件、旧对象/关系/测验、137恢复原件与新冻结依赖，见preservation-010q.json。

完整范围与重建命令见docs/research/010-video-action-publication.md。复用4323现有预览，不开新用户标签。已执行fill/formal/publish-video-action-010q一次性脚本，不得重跑；源证据、原validation和draft-validation历史SHA保留，不能更新成新稿SHA。正式测试入口tests/test_video_action_ml_articles.py；原审计测试副本不重复计数。

下一主题object-tracking；先核对目录和先修，再研究跟踪关联与评测。尚未完成该主题的来源核读。仍缺528个主题、22条事件、200篇实质论文导读以及配套深化与整版验收。元指导21文件/101本地链接及四项校验器测试本轮复查通过，继续按AGENTS.md按需读取。

---

# 续做：视频理解/动作识别四份完整双语初稿与34项检查通过

分支codex/video-action，基线91f554c5df528c222797c610eaa1c59b971a951c。正式仍470主题/940正文/999来源/267事件/393Python示例，第10批20/50。上一图像检索987d10d0ce5851363133355086376e63a5b05ac3/CI34180451101已确认completed/success。

新增两个主题各自en.mdx、zh.mdx、metadata.json，完整正文、每篇八组公式/全部程序/真实输出/四组解释答案。视频14引用、动作13引用，两个共享来源一致，源映射共25个稳定ID；11拟增事件唯一归属且可关联两题。video-action-source-registry.json只用于批次准备，正式合入必须按ID去重，不能把共享源或事件写两次。四份MDX及32展示公式编译/KaTeX渲染通过。

test_video_action_drafts.py直接执行正文里的两个完整程序：27数值+7双语/输出/元数据/共享契约，共34项0.122秒通过。draft-validation.json记录当前稿SHA；原validation.json及其六个文件SHA未更新/未变。保持72参数时空核合成目标损失2.1837587307→2.1636389033和24参数3D分类器0.7000520421→0.6988404730、预测仍[0,0]而真值[1,0]。不冒充完整TimeSformer、真实动作基准或AVA框评测。

文案数字空格清理曾改坏小写c3d/i3d引用别名，34项中的双语引用检查失败；已完整恢复，重跑34项与四MDX/32公式通过。不要重跑该未保存的宽泛清理代码；必须保护引用用法与定义。已执行/private/tmp/aiwiki-fill-video-action-010q.py不得重跑覆盖初稿。

下一步原创双语响应式计算图、正式测试图示绑定、六文件冻结/审校、生产来源与时间线去重合入、类型/文案/内容/构建/双语浏览器/保全后出版。当前written，尚无冻结清单或正式正文；不要启动旧发布脚本。video-understanding侧重时间证据、顺序/因果/遮挡/多模态，action-recognition侧重动作目标、3D全梯度、共识与时间AP，保持独立。仍缺530主题、33事件、200篇实质论文导读及配套深化/全版验收。

---

# 续做：视频理解/动作识别共用研究与27项计算检查完成

工作分支codex/video-action，出版基线987d10d0ce5851363133355086376e63a5b05ac3。该图像检索提交的CI34180451101已确认completed/success。正式470主题/940正文/999来源/267事件/393Python示例不变，第10批20/50，论文导读0。

新增preflight-010q两个原创程序和27项测试：video_time.py为72参数分离时空单头注意力全前后向、PTS采样、可选因果遮罩、管状遮挡/掩码梯度与摄像机歧义；action_model.py为24参数3D像素分类器全前后向、BCE、时间IoU与单类跨视频包络AP。全部72参数/18输入及24参数/60输入中心差分，27项合并检查0.112秒通过。实际输出与SHA在video-output.json、action-output.json、validation.json。

保留真实反例：稀疏采样漏掉.08秒短事件；无位置编码反转平均不变，加位置后差0.0008100412；注意力合成目标损失2.1837587307→2.1636389033。3D模型一步损失0.7000520421→0.6988404730，预测仍[0,0]而真值[1,0]，不能替换成全对。I3D静态有效窗口等价但零填充边界2/3；TSN平均logits/平均概率预测类别相反；重复时间检测TP[1,0,1]、包络AP5/6。完整范围见docs/research/010-video-action-preparation.md。

source-evidence-010q.json含19文件指纹、8实际arXiv历史、3固定仓库。11论文从Two-Stream/C3D/TSN/I3D/SlowFast/TimeSformer/VideoMAE/AVA到LongVideoBench/Video-MME及2026-04-06首版Video-MME-v2，逐项限定页/段，不采用榜单或作者强保证。MMAction2/TimeSformer/ActivityNet只读；TimeSformer CC-BY-NC与MMAction Apache仅核读许可开头，不复制上游。TimeSformer页4、I3D页4、SlowFast页3已实际视觉核对。缓存/private/tmp/aiwiki-video-action-010q仅辅助，证据与程序已落repo。

下一步四份双语正文和metadata、来源/事件查重、各自计算图、正式冻结/审校/页面/保全出版。video-understanding重时间采样、表示、因果、长视频与多模态；action-recognition重监督目标、架构脉络、训练/定位与评测，不能重复计题。共享Source/Timeline ID复用；新篇仍不存在于正式正文目录。无010q出版器执行，不重跑旧010p发布脚本。剩余530主题、33事件、200篇实质导读和配套深化/整版验收。

---

# 续做：图像检索双语本地完成，第10批20/50

基线ae07453388d5b0a34446cd8f1a963eff5c754f6f，分支codex/image-retrieval。当前470主题/940正文/999来源/267事件/393Python示例，实质论文导读0；新增12限定来源、5事件。上一OCR提交a9b9a814c97606e2874d92567a253265a0c6d83e/CI34179180587已确认completed/success，本次提交与准确CI待推送查询。

完整中英文含八组公式、所有程序/实际输出、四组解释答案；22项正式检查直接执行正文代码。六原始文件冻结，四SVG+data.json绑定五依赖。21项初稿检查先通过，后加入图示；原18项preflight validation.json保持历史SHA不更新。不要重跑已执行/private/tmp/aiwiki-fill-010p.py、aiwiki-prepare-formal-010p.py或aiwiki-publish-010p.py。最终范围见docs/research/010-image-retrieval-publication.md。

真实打乱图与平移图全局分数并列，平移共识1/6内点才改变排名；14参数聚合层合成目标训练不冒充CNN/检索训练。普通AP/Oxford梯形、固定k/作者P@K、GeM正域/clamp、Faiss教程注释/声明均有明确区别。冻结后补核NetVLAD物理页6 Evaluation metric段，证明Recall命名的查询成功率含义，不采用性能数字；补核记录在出版文档，原冻结来源范围保留。

类型73文件零诊断、文案/内容、940索引构建、1010HTML/2918公式链接通过。双语浏览器组7.3秒/命令8.4秒通过：测验、复制、切换、NetVLAD搜索、五日期和390/768/1536布局。实际查看中英手机图、中文桌面图/首屏、英文手机首屏及中文手机损失公式。Browser plugin not available，复用仓库Playwright；现有4323/PID12822正确目录HTTP200。普通沙箱curl000是连接限制，重新核对原服务后成功，没有重启或新增标签。

3736旧文件、469旧审校/目标、446别名、987来源、262事件、关系/测验、137恢复文件、六新冻结与五图依赖保全通过。下一组video-understanding/action-recognition尚未研究；可共同核读时序建模、片段/长视频任务与动作评测，但不能合并凑成重复主题。仍缺530主题、33事件、200篇实质论文导读及配套深化和全版验收。

---

# 续做：图像检索来源与18项计算检查完成，待双语正文

当前工作分支codex/image-retrieval，出版基线a9b9a814c97606e2874d92567a253265a0c6d83e（OCR）。OCR已推送私有main与原工作分支；CI34179180587最近实际查询in_progress，尚不能写成功。正式469主题/938正文/987来源/262事件/392Python示例不变，第10批19/50，实质论文导读0。

新增preflight-010p/image_retrieval.py、18项独立检查、实际output.json和validation.json。代码包含原始2×2像素块、BoW/VLAD、GeM完整输入/p梯度、14参数NetVLAD全前后向、离线建库/候选扫描、两种AP、E/M/H协议及平移重排。全部14参数/12输入中心差分、长度1—6全部二值排名等通过。独立目标训练0.9930459801→0.9911978620只说明聚合层更新，不是CNN或检索损失训练。候选搜索建库在离线，查询不扫描未选列表。

六相同图块打乱位置仍全局分数约[1,1]，错误首位使普通AP0.5；描述子门限+平移共识给1和6内点，重排AP1。普通AP与Oxford梯形AP在[无关,相关]分别0.5/0.25。固定作者P@K有截分母细节，本例固定k，须明示差异。Faiss教程默认inner-product注释与同提交IndexIVFFlat.h默认METRIC_L2冲突，按代码声明及显式参数处理。NetVLAD零簇残差显式拒绝；GeM仅正激活，未冒充上游clamp的边界梯度。

source-evidence-010p.json保存13份来源指纹、3个实际首版日期、3个固定GitHub提交。docs/research/010-image-retrieval-preparation.md逐项记录实际页/代码范围与缺口；GeM/NetVLAD物理页4已经视觉核对。原始PDF/只读上游代码缓存/private/tmp/aiwiki-image-retrieval-010p；不可把缓存当唯一交付依据，上游未执行/图片未再分发。五拟增事件尚未加入，发表前再次查重。

下一步写完整中英正文和metadata：实例/语义目标、非AI基线、表示/索引/几何/评测各自失败来源，完整推导/代码/四组解释答案；补可计算双语图，之后冻结、正式审校、构建/浏览器与保全出版。目前没有image-retrieval正式正文，也没有出版脚本执行。不要重跑OCR一次性发布器。剩余531主题、38事件、200篇实质论文导读及配套深化/整版验收。

---

# 续做：OCR双语本地完成，第10批19/50

基线 `0f4d784bf1238758d95a7309a210e30469ed3808`，分支 `codex/ocr-transcription`。当前469主题/938正文/987来源/262事件/392Python示例；实质论文导读0。新增15限定来源和5事件，复用graves-ctc-paper-2006。

24项正式检查通过：20项计算加4项正文/双语/输出/图示绑定，全部93参数及20输入中心差分。实际AA损失5.859007→4.692159但贪心仍AAAA；不得改成正确答案。完整范围见docs/research/010-ocr-publication.md。六份冻结稿及五项图依赖SHA已保存。renderer冻结前w[14]越界，改末项后恢复剩余步骤；不要重跑已执行的/private/tmp/aiwiki-publish-010o.py或aiwiki-resume-publish-010o.py。原初稿validation.json保留历史范围，不刷新哈希。

类型73文件0错误警告提示、文案/内容、938搜索索引构建、1008HTML/2902公式链接及双语浏览器组7.4秒/命令8.7秒通过。实际看了中英手机图、中文桌面图/首屏、英文手机首屏及中文手机公式。390/768/1536无整页溢出，测验/复制/切换/CRNN搜索/日期精度通过。Browser plugin not available，复用仓库Playwright；现有4323/PID12822正确目录、OCR HTTP200，没有新增用户标签。

保全报告preservation-010o.json：3714旧文件、468旧审校/目标、445别名、972来源、257事件、既有关联/测验、137恢复文件均保留。上一人脸识别afc1872b5e77fb74defe216abb8a266b46b1de9c/CI34177820343已确认成功；本次提交及准确CI待推送查询，不能沿用旧结果。

下一主题image-retrieval，尚待核读；先区分实例/语义检索、局部特征/全局聚合、索引近似与检索评测。仍缺531主题、38事件、200篇实质论文导读及配套深化和整版验收。

---

# 续做：OCR完整双语初稿与23项检查完成，待图示/出版

基线 `afc1872b5e77fb74defe216abb8a266b46b1de9c`，分支 `codex/ocr-transcription`。该人脸识别提交的CI34177820343已确认completed/success。正式468主题/936正文/972来源/257事件/391Python程序不变；论文导读0。

新增ocr/en.mdx、zh.mdx、metadata和preflight-010o原创93参数CNN/BiRNN/CTC全前后向。20项独立计算测试通过，全部93参数和20输入中心差分；加完整双语/输出/元数据共23项通过。八组公式、15限定来源、四组解释答案、5拟增事件（CTC2006复用已有graves-ctc-paper-2006，不重复计数）。两份含完整代码的MDX编译通过；状态written，尚未冻结或合入生产。

真实合成AA一步训练损失5.859007→4.692159，但贪心仍AAAA；必须保留该错误。独立两帧空串贪心概率0.16，标签A总概率0.4025；有限束宽1仍错。CTC使用未来发射型beta，原论文beta含当前发射，勿混公式。最短帧U+相邻重复数；不可行目标inf/None，不静默零损失。DB只是局部sigmoid；CER3/5=0.6，字符码点/词空白切分/NFC明确声明。

来源证据source-evidence-010o.json含12指纹、3实际首版日期和2固定GitHub版本，研究记录docs/research/010-ocr-preparation.md。原始CTC/DBNet指定页已视觉核读。保留Tesseract起始1984/1985分歧（2005开源一致）；v4LSTM与2007旧引擎分开。Paddle固定README已到PP-OCRv6/VL1.6/HPD-Parsing，不把v5称最新；2026论文5M指mobile检测+识别配置。

草稿检查发现并修正动态规划ID、数字引用别名、代码下标误报；最后23项通过，不冒充此前失败已通过。下一步原创计算图、正式审校/冻结、集成/构建/双语页面与保全检查后出版。尚无OCR发布脚本执行，不重跑旧010m/010n一次性发布器。

---

# 续做：人脸识别双语本地完成，第10批18/50

基线 `fa8ca91deb470daa95ba007a0c8f262b8e43d955`，分支 `codex/face-verification`。正式468主题/936正文/972来源/257事件/391Python程序；新增1题、10项限定来源、5历史事件（三条日精度、两条年精度），实质论文导读仍0。

23项正式检查直接提取MDX程序运行：全部64参数/48输入中心差分、归一化/角度/三元组、阈值与开放集、九组公式/四组解释答案/引用、图示绑定。原written双语、metadata、程序、stdout和测试六份冻结；四SVG与data.json五依赖SHA绑定。合成图案CNN与手工评测分数分开，不冒充真实人脸基准。图示由scripts/render-face-example.py重建。

类型73文件0错误警告提示、文案/内容、最终936搜索索引构建、1006HTML/2886公式链接检查通过。双语浏览器组7.0秒/命令7.9秒通过：ArcFace搜索、未知拒绝测验、复制、语言切换、五事件精度及390/768/1536布局。实际查看双语手机图、中文桌面图/首屏、英文手机首屏和中文手机角度公式；长公式局部滚动无整页溢出。Browser plugin not available，复用Playwright；现有4323/PID12822正确目录，新中文页HTTP200，无新用户标签。

3688旧文件、467旧审校/导读、444旧别名、962来源、252事件、旧关系/测验、137恢复文件全部保留；6冻结、5图依赖校验通过。详见preservation-010n.json和docs/research/010-face-publication.md。不要重跑已执行/private/tmp/aiwiki-publish-010n.py；初稿验证快照保留原始SHA，不冒充加入图后的当前SHA。

上一姿态提交14237f119caf61d42f07131691de732b40a97b52/CI34176941436已确认completed/success。本次私有提交和准确CI待推送后查询。下一组OCR，尚未开始核读：先区分文本检测/行识别/版面结构、CTC对齐与解码、词错率/字错率和语言模型影响。仍缺532主题、43事件、200篇论文导读及配套深化/全版验收。

---

# 续做：人脸识别完整双语初稿与22项检查完成

基线 `14237f119caf61d42f07131691de732b40a97b52`，分支 `codex/face-verification`。正式467主题/934正文/962来源/252事件/390Python程序不变。姿态估计CI34176941436最近实际观察仍in_progress，prolog成功，不能写成整体成功。

`face-recognition/{en,zh}.mdx` 和metadata已完成：九组公式、完整64参数CNN/全部梯度、三元组挖掘与开放集评测、四组解释答案、10限定来源与5拟增历史事件。19项数值检查直接运行于正文程序，加双语/输出/元数据共22项通过；两份完整MDX编译通过。状态written、尚未冻结或合入正式目录。

研究记录docs/research/010-face-preparation.md；来源证据source-evidence-010n.json含7文件指纹、2预印本历史与NIST发布日期。ArcFace会议版/期刊版作者与内容分开；Eigenfaces扫描本实际看了1/3/4页；InsightFace固定losses.py的no_grad路径与本例解析反向不同；LICENSE404如实保留。没有真实人脸数据、上游权重或性能复现。

下一步：计算图示、正式审校与冻结、数据/页面集成、构建/浏览器/保全验收，再出版。所有已出版正文与旧记录未修改。继续查询同一姿态CI句柄，不因观察过期重启。

---

# 续做：姿态估计双语本地完成，第10批17/50

基线 `b366aa8860c6d52781fa82a2f8b2a5ec09952163`，分支 `codex/pose-keypoints`。正式467主题/934正文/962来源/252事件/390Python程序；新增1主题、20项限定来源、6条精确首版日期。实质论文导读仍0。

23项正式检查直接提取双语MDX程序运行，包含全部127参数/36输入中心差分、积分解码、PAF与精确小匹配、坐标/OKS/MPJPE、八组公式/四组解释答案/引用和计算图绑定。六份正文/元数据/程序/输出/测试已冻结，四SVG与data.json绑定五依赖。正式代码是完整小CNN加独立oracle关联夹具，不冒充HRNet/OpenPose/3D训练。

类型检查73文件0错误警告提示、文案/内容、934搜索索引构建、1004HTML/2868公式与内部链接通过。姿态双语浏览器组7.6秒/命令8.8秒通过：MPJPE搜索、切换、测验、复制、六条日期、390/768/1536布局。实际查看中英手机图、中文桌面图/首屏、英文手机首屏、中文手机PAF公式；无整页溢出。Browser plugin not available，复用仓库Playwright；现有4323/PID12822在本repo，中文新页HTTP200。

保全检查：3662旧跟踪文件、466旧审校/导读、443旧别名、942旧来源、246旧事件、旧关系/测验、137恢复文件全部保留。只在明确允许范围修改数据/当前文档，三份尚未冻结的pose初稿在本次加入图示/时间线元数据；基线中保留其旧版本。详见preservation-010m.json。

上一SAM提交7221b8f1ba5d6442f5689e40b34519f70c074be7/CI34175683954已确认completed/success。本次准确提交与CI待推送后查询，不混用旧结果。不要重跑已执行 `/private/tmp/aiwiki-publish-010m.py`。

下一组face-recognition，之后OCR/image-retrieval。尚未开始该组来源核读；先区分验证/识别、人脸检测/表征、度量损失与阈值/人群误差评测，避免把身份推断与检测混为一谈。仍缺533主题、48事件、200篇实质论文导读及配套深化、整版验收。

---

# 续做：姿态估计双语初稿与计算检查完成，待正式出版

工作分支 `codex/pose-keypoints`，基线 `7221b8f1ba5d6442f5689e40b34519f70c074be7`。该提交的SAM CI34175683954现已确认completed/success，check与prolog均成功。正式计数仍466主题/932正文/942来源/246事件/389Python程序，实质论文导读0。

新增 `pose-estimation/{en,zh}.mdx` 完整初稿、metadata及 `preflight-010m` 原创完整127参数热图CNN、独立真值PAF关联和几何/指标算子。19数值检查加3双语/输出/元数据检查，共22项通过；已编译两份带完整代码的MDX。初稿状态written，尚未冻结或合入生产。不能将目标热图argmax当模型定位性能，不能把oracle方向场当训练结果。

14份来源指纹与6项实际首版历史核读保存于source-evidence-010m.json；精确阅读范围/目标与解码差异见docs/research/010-pose-preparation.md。COCO演示PDF TLS失败，已核官方固定网站和评测器，不声称演示PDF已读。

下一步：补计算图示、正式文章测试/审校/关联和适量时间线事件，核类型/内容/构建/页面与旧文件保全后正式出版。保留以下旧交接历史，不重跑已执行的一次性SAM发布器。

---

# 续做：Segment Anything双语本地完成，第10批16/50

基线 `9622d66c1abdfe904ce571a99a0a541e64d7f031`，工作分支 `codex/sam-prompts`。正式466主题/932正文/942来源/246事件/389Python程序；新增1题、20项限定来源、5条精确日期事件，不把SAM各版本拆作凑数主题。实质论文导读仍0。

22项正式检查通过，提取正式MDX完整程序并核两语言、8组展示公式、4组解释答案、引用定义/使用、实际图示数据。原written双语/元数据/程序/stdout/测试副本共6份及SHA冻结。正式数据图含4SVG/data.json并绑定5依赖。代码包含完整小提示/掩码解码前向，无图像骨干、训练或预训练权重；SAM2/3概览范围明确。发表记录 `docs/research/010-sam-publication.md`。

最终MDX先编译再冻结；类型/文案/内容、静态构建932索引、1002HTML/2852公式和链接通过。SAM双语浏览器组7.8秒/命令8.7秒通过：SAM1搜索、切换、测验、复制、5条日期、390/768/1536图示和局部滚动。实际查看中文桌面、英文手机首屏、最终手机/桌面计算图及中文手机公式；长图截图采用更高画布避开固定导航遮挡，不改变站点。现有4323/PID12822在本repo，新页HTTP200。

正式测试对浮点图示结果改为明确1e-12容差，其他字段严格相等，防跨平台末位差异；仅测试修改，文章/图不变，原冻结副本保留，独立纠错有记录。旧文件与对象保全详见preservation-010l.json。上一实例对提交3bb7256aaac01e7653f47fd95a68d513589cff74/CI34174391588已确认completed/success；本次私有提交/准确SHA CI尚需查询，勿混用结果。

下一组pose-estimation，再到face-recognition/OCR/image-retrieval等。姿态估计尚未核读；需明确2D/3D、单/多人、自顶向下/自底向上、热图/坐标解码、骨架与评测，先读原始来源再写程序。仍缺534主题、54事件、200篇实质导读以及实验/项目/路线深化和整版验收。

一次性010f/g/h/i/j/k/l出版脚本均已执行，不可重跑。原冻结、纠错、137恢复载荷均保全。preflight-010l是原准备，不覆盖为正式稿；复用4323，默认单代理，不新增标签或重复元指导搭建。

## 上一增量记录（保留历史状态）

# 续做：SAM提示与完整小解码前向准备，21项检查通过

当前分支 `codex/sam-prompts`，正式基线 `3bb7256aaac01e7653f47fd95a68d513589cff74`。实例分割/Mask R-CNN已推私有main，CI34174391588最近仍in_progress、prolog成功，必须继续查同一运行。正式465主题/930正文/922来源/241事件/388Python程序，第10批15/50；新准备不增加数量。

新增 `docs/research/010-sam-preparation.md`、source-evidence-010l.json与preflight-010l/sam_decoder.py、21项检查及真实输出。固定SAM1 dca509f、SAM2 2b90b9f、SAM3 660a5e9均在截点前；17份外部文件指纹、实际页/行范围已存，没有运行上游或下载权重。SAM1主方法和附录关键部分已核，SAM2/3只读概览/更新，不冒充完整方法审校。

原创完整小前向包含随机Fourier点/框/占位、dense mask卷积、两层双向注意力及最后交叉注意力、转置上采样、动态mask投影和独立质量头。给定2x3x32特征，7个token，内部4张8x12logit；多输出索引1–3，单输出索引0。21项独立检查通过；没有图像编码器、训练反传、实际分割准确率。随机质量可为负，不是负真实IoU。

关键差异保留：首版文本是修改训练的概念实验，默认公开predict无text；首个self-attention没有额外PE/残差；最终token到image注意力在上采样前；no mask与零mask、无点与空点、三个候选与专用单mask不同。稳定性使用logit阈值，空并集NaN；坐标按取整后的宽高分别缩放。论文数据生成专门模型/裁剪配方不等于公开默认自动生成器。

版本日期：SAM1预印本2023-04-05；SAM2预印本2024-08-01/修订2024-10-28，2.1 README发布2024-09-30；SAM3官方研究条目2025-11-19、预印本2025-11-20，3.1发布2026-03-27、论文v2次日。不能混称首次日期。不同版本许可分别核，不说全家族Apache。

下一步组织segment-anything完整双语正文、公式/四组解释练习和实际计算图，补正式来源/先修/别名/事件、MDX代码检查与冻结，然后构建/手机/搜索/保全出版。预检尚未冻结；暂无SAM正文或新网站页面。后续姿态/OCR等按目录继续。仍缺535主题、59事件、200篇实质导读及配套深化/整版验收。

旧010f/g/h/i/j/k出版脚本已执行不可重跑，所有旧冻结、纠错、137恢复载荷保全。复用4323不新增标签，默认单代理，规范不重复搭建。

## 上一增量记录（保留历史状态）

# 续做：实例分割与 Mask R-CNN 双语本地完成，第10批15/50

基线 `f93ffb360bf4ee7861c9d5286093888f580e6306`，工作分支 `codex/instance-masks`。正式465主题/930正文/922来源/241事件/388Python程序。两题32项正式检查（实例14、掩码18），分别6/8组公式、四组解释答案。10个限定Source和2017-03-20首版事件已接入；实质论文导读仍0。

出版记录 `docs/research/010-instance-mask-publication.md`；准备范围和30项旧测试保留，不能与正式32项重复相加。两个主题各6份初始稿及SHA冻结；正式测试从MDX提取程序。实例图由正式掩码生成四SVG/data.json，五个依赖绑定review。第一次构建因原始比较符号被MDX当标签失败，正式中英改为行内数学并留纠错，冻结不动；目视手机图后增加字号/调整viewBox，只有两个手机SVG及绑定变化，另有记录。

最终构建930索引/1000HTML/2836公式及链接通过；手机图调整后的两组浏览器最终8.0秒通过，实际查看最终图。3592旧文件、旧生产对象、137恢复载荷、12新冻结和5图示依赖保全通过。尚需核本次私有提交/准确SHA CI，不把上一提交3a5b500/CI34172572543成功当成本次结果。复用4323，PID12822工作目录已核为本repo，两新页HTTP200；不新增标签。

下一组segment-anything及后续视觉主题需原始论文与固定官方实现核读。SAM尚未读，不能沿用Mask R-CNN范围。正式仍缺535主题、59事件、200篇实质导读及实验/项目/路线深化和整版验收。先完成本次最终保全、提交/CI确认，再继续按先修推进。

一次性010f/g/h/i/j/k出版脚本已执行，禁止重跑。preflight-010k保留原准备证据；正式冻结、全部旧纠错、137恢复载荷都要保全。默认单代理；规范已齐，无需重复搭建元指导。

## 上一增量记录（保留历史状态）

# 续做：实例掩码准备，30 项检查通过，尚未增加出版数

当前工作分支 `codex/instance-masks`，正式基线 `3a5b5000ecc71860c198a2f56583f7039a159a73`。该 U-Net 提交的 CI34172572543 已按完整 SHA 核实 completed/success，私有远端 main 一致。正式仍为463主题/926正文/912来源/240事件/386Python程序，第10批13/50；本目录准备不计入这些数量。

本次新增研究 `docs/research/010-instance-mask-preparation.md`、source-evidence-010k.json 和 preflight-010k 原创程序/真实输出/17项测试。已读 Mask R-CNN v3 方法与部分实验设置、固定 COCO 掩码/匹配和 Torchvision v0.17.0 ROIAlign/掩码头/损失。准确范围和SHA均在证据文件；上游程序均未执行。原生CPU与Python远端边界差异只称源码推导，不冒充跨后端运行结果。

小掩码分支已完整实现固定/自适应ROIAlign和特征反传、四个same卷积、上采样、类别输出与全参数梯度；给定正框/身份/类别，默认176参数、3到6像素区域，seed0损失0.693168248→0.693036111。另有全49参数/25输入逐项中心差分。初次seed7前层ReLU截断导致测试失败；现作为明确反例保留，不能只看损失下降便声称梯度贯通。17项实际通过。准备文件尚未冻结，可继续修改。

另已补instance_baseline.py及13项测试：阈值/连通分量、可重叠掩码栈、普通实例贪心匹配、单图单类别单阈值101点AP。两个12像素物体添加一桥接像素后前景IoU0.96、逐实例IoU0.48、AP50从1变0，实际运行并保存。固定COCO累积360–410行已补读；没有crowd/面积过滤或多图合并，不能叫完整COCO AP。两模块合计30项准备检查。

下一步将instance-segmentation与mask-rcnn写成完整双语正文，解释身份表示、基线失败、软目标、类别分支、坐标边界和训练/推理次序。尚无这两题正式正文/冻结/图示/生产元数据；不能把准备程序计作已完成文章。随后需实际正式代码与来源、保全、构建/页面验收；SAM尚未核读。仍缺537主题、60事件、200篇实质论文导读及配套深化。

原010f/g/h/i/j出版脚本均已执行不可重跑。所有旧冻结、纠错、137恢复载荷均保持。复用4323，默认单代理，不新增标签。元指导21文件/101链接与4测试已通过，不必重新建规范。

## 上一增量记录（保留历史状态）

# 续做：U-Net本地出版完成，第10批13/50

当前分支 `codex/unet-architecture`，基线 `9225c47b84b8ab05d661899e1dc5db17069d69b8`。正式463主题/926正文/912来源/240事件/386Python程序。U-Net17项正式检查、完整小前后向、真实空间路径图、类型/文案/结构、最终构建/996HTML/2808公式、双语交互/页面与旧3557文件保全通过。尚需按新私有提交SHA核CI。上一语义分割09de8d20594099f5ba0660cf45dd59abf634db58/CI34170895200已确认completed/success。

研究 `docs/research/010-unet-publication.md`，新增来源source-evidence-010j-unet.json。preflight-010j现有16项数值检查和完整1886参数网络反传/边界权重/损失；unet/六份初始稿及SHA冻结。四SVG/data.json由scripts/render-unet-example.py从正式程序生成并绑定5个SHA。原23层空间和缩减13层训练清楚区分，默认sum1361.797915、mean一步0.692955→0.692813，不声称原医学数据/增强/dropout/高动量复现。

注意：010j出版器因main guard空格差异漏插结构测试，初次实际16；已补正式tests入口并跑17。原冻结16项审计副本不覆盖，独立纠错保留。语义分割两处U-Net链接更新为正式路由，同样独立纠错、15项原检查通过。010f/g/h/i/j出版脚本均已执行，不得重跑；所有旧冻结/纠错/137恢复载荷保持。

下一组instance-segmentation与mask-rcnn，再到segment-anything。需要先核原始实例任务与mask评测定义、COCO工具的匹配/忽略/crowd约定，以及Mask R-CNN/RoIAlign原论文和固定官方实现；当前尚无这些题的程序或完整方法核读。不能把已有U-Net语义mask当实例身份，不能把RoIPool量化和RoIAlign混用。来源范围、有效小实现、双语和整版验收继续推进；仍缺537主题、60事件、200篇实质导读与配套深化。复用4323，不新增标签，默认单代理。

## 上一增量记录（保留历史状态）

# 续做：U-Net完整小前向已验证，损失与双语待补

当前分支 `codex/unet-architecture`，来自正式main `09de8d20594099f5ba0660cf45dd59abf634db58`。已核私有远端main与该SHA一致；其CI34170895200最后实际状态in_progress，prolog成功、check运行中，不能写成完整成功。此前DETR的607682eea2241fed9a0d9d5a8adffb747df18657/CI34169695557已确认success。

正式462主题/924正文/908来源/239事件/385Python程序，第10批12/50。语义分割15项正式检查、真实预测响应式图示、最终构建/994HTML/2794公式链接、双语交互和旧3529文件保全完成。整版仍缺538主题、61事件、200篇实质导读及配套深化/整版审查。U-Net前向准备不增加数量。

新增 `docs/research/010-unet-forward-preparation.md`、source-evidence-010j.json、preflight-010j/unet.py及6项测试/输出。小模型已包含全部有效卷积/池化/upconv/crop/concat路径：64输入24输出，通道2/4/8；另外实际跑过四级、少通道的572→388原空间拓扑。转置算子经过字面相位与显式矩阵转置/内积伴随检查，不冒充卷积真逆。PyTorch v2.2.0 ConvTranspose2d802–946行文档已核读，源码只读未执行，指纹已保留。

下一步补U-Net边界权重/负交叉熵及裁剪后的目标对齐，独立核算距离定义（最近和第二近不同细胞边界）、少于2个实例的本地约定，再写完整双语、练习、来源与图示并冻结验收。现在没有U-Net训练损失或双语正文；完整网络反向传播也未实现，勿混称训练复现。原论文v1物理2–5页已核读，图1与4–5页已目视；式1正加权log的印刷符号差异要明确说明，不能照抄成错误最小化方向。实例分割/Mask R-CNN/SAM仍需独立方法核读。

010i及010f/g/h出版脚本均已运行，不可重跑。已有冻结/纠错/137恢复载荷保持，preflight-010j尚未冻结可继续编辑。复用4323实时预览、4322静态测试，不增加用户标签；默认单代理。优先继续实际内容，不重复读取全部规范或旧检查日志。

## 上一增量记录（保留历史状态）

# 续做：语义分割本地出版完成，第10批12/50

当前分支 `codex/segmentation-foundations`，基线 `c19b9617f7021951982014e83b939b01e109360c`。正式462主题/924正文/908来源/239事件/385Python程序。语义分割15项正式检查、类型/文案/结构、最终构建/994HTML/2794公式、双语页面/图示/交互/搜索与旧3529文件保全通过，详情见QA。新的私有提交与CI仍待按实际SHA核实。此前DETR提交607682eea2241fed9a0d9d5a8adffb747df18657的CI34169695557已最终确认completed/success，两job均成功。

新增研究 `docs/research/010-semantic-segmentation-publication.md`；preflight-010i包含14项检查的小模型与早期算术夹具；semantic-segmentation/六份冻结不改。代码确实对50个参数反传更新，但只用一张训练/一张保留的合成图，阈值0.913866优于网络0.837681，不能声称自然图像优势。4份响应式SVG及data.json由scripts/render-semantic-example.py从正式代码生成，5个SHA绑定review，正式测试核实际混淆计数。

E2E首次因懒加载时序检查过早失败，已改为等待实际加载及正确currentSrc，最终通过；不改正文或算例。010i出版脚本已经执行，禁止重跑；010f/g/h同样禁止。旧冻结/纠错/137恢复载荷完整保留。还缺538主题、61事件、200篇实质导读及配套深化/整版审查。

下一步优先U-Net（语义分割先修已具备），随后实例分割/Mask R-CNN/Segment Anything。原U-Net v1物理2–5页、图1及第4–5页公式已限定核读，572→388尺寸与4/16/40/88裁剪已核算；式1正加权log的符号差异必须保留说明。下一步明确小网络的有效卷积、池化、2×2上采样算子和crop/concat，再做完整前向/算子检查与双语。尚无U-Net完整程序；实例/Mask R-CNN/SAM方法还需新核读。继续复用4323预览，不新增标签，默认单代理。

## 上一增量记录（保留历史状态）

# 续做：分割基础研究已开始，DETR已推送

当前分支 `codex/segmentation-foundations`，来自正式main `607682eea2241fed9a0d9d5a8adffb747df18657`。已核实该SHA在私有远端main；对应CI34169695557仍in_progress，prolog已成功，check的代码运行/数学/构建/链接均已成功，最后观察在全站E2E，尚不能记为整次成功。继续检查同一个运行，不重启或用其他提交结果代替。

正式461主题/922正文/904来源/238事件/384Python程序；第10批11/50。DETR22项本地正式检查、最终构建/页面和旧3510文件保全已完成；具体证据见下方及QA。整版仍缺539主题、62事件、200篇实质导读及配套深化/最终审查。

新增 `docs/research/010-segmentation-foundations-preparation.md`、source-evidence-010i.json及preflight-010i算术程序/实际输出。FCN v2物理2–5页、U-Net v1物理2–5页和固定作者FCN score.py已限定核读；已目视FCN第3页、U-Net架构第2页/损失第4–5页。作者FCN仓库固定1305c7378a9f0ab44b2c936f4d60e4687e3d8743。缓存 `/private/tmp/aiwiki-segmentation-010i` 存原资料；固定README只有下载、未核读。

关键核算：全背景预测可有99%准确率而mean IoU仅0.495；逐图mean IoU平均0.5与汇总矩阵后25/26不同；同时缺失类未定义、有假阳性类为0。原U-Net572→388，skip单边裁剪4/16/40/88；第4页式1印正加权log，最小化CE需明确负号，不能将印刷符号直接用于错误优化方向。算术夹具已执行，但不是完整分割程序/正文，不增加数量。

下一步完成真正稠密像素预测及有效标签损失/梯度/指标检查，写semantic-segmentation双语；再实现有效卷积/crop/上采样的完整小U-Net。instance-segmentation、mask-rcnn、segment-anything仍需原始方法核读。保留原冻结/纠错/137恢复载荷；010f/010g/010h出版脚本均已执行，不能重跑。复用4323实时预览，默认单代理，不新增用户标签。

## 上一增量记录（保留历史状态）

# 续做：DETR完成本地出版验收，第10批11/50

当前分支 `codex/detr-transformer`，基线 `762426cef5f790ae3997e325d7ebf7c77f575608`。DETR双语、12来源、1事件和完整小前向已完成本地验收：22项正式检查、类型/文案/结构、最终构建、992HTML/2778公式链接、双语桌面/手机/交互/搜索均通过。正式461主题/922正文/904来源/238事件/384Python程序。还缺539主题、62事件、200篇实质导读及配套深化/整版审查。准确新提交和远端CI须在私有推送后核对。

研究 `docs/research/010-detr-publication.md`；21项预检在preflight-010h，六份冻结在detr/，来源增补在source-evidence-010h-forward.json。固定匹配下只对分类logit走一步，不是完整检测器训练；CNN、框/Transformer反向传播、辅助损失、基准复现均不在程序内。源码宽高注释与cxcywh实际契约冲突、负概率/负对数不同分配、空图log2与类别权重分母都已说明并检验。

旧3510文件/结构化对象、137恢复载荷和6新冻结保全通过；SSD两处“待建设DETR”链接更新为正式路由，单独纠错且15项SSD检查通过。`/private/tmp/aiwiki-publish-010h.py`已运行，不能重跑；010f/010g旧出版器也禁止重跑。保留全部冻结与历史纠错。复用4323预览、4322静态测试，不再开用户标签。

下一组按010清单推进 semantic-segmentation、instance-segmentation、unet、mask-rcnn、segment-anything。先核已有资料与共享分割基础，明确像素分类、实例身份、上采样/跳接、RoIAlign与提示分割各自独立范围；原始论文方法/代码核读后再写程序和完整双语。不要用资料卡计入200篇导读，不补虚构成绩。元指导已落21份，默认单代理。

## 上一增量记录（保留历史状态）

# 续做：DETR全局分配已实现，模型前向待补

当前分支 `codex/detr-transformer`，从私有main的SSD提交 `1bfd85aeac4d1cbb04a9a33c96fa3021247c33a6` 开始。该提交CI34167712650已核实completed/success；正式460主题/920正文/237事件。SSD15项正式检查、最终构建/链接/页面、六份冻结和旧文件保全均完成，行内排版纠错保持。

新增[DETR架构与分配研究](../../docs/research/010-detr-architecture-preparation.md)、source-evidence-010h.json及detr-probability-cost-fixture.json。preflight-010h已有原创长方形原始—对偶全局分配，7项组件检查通过，标准输出已保存；不是完整DETR，不能计数。源码额外核读模型前向、位置进入Q/K的后归一化路径、框转换与GIoU，原GIoU论文3–4页和Kuhn原文1–2/5页也已限定核读并实际查看重要公式页。SciPy1.12底层为JV，与本地Hungarian变体分开记录。

下一步把给定特征编码、零初始内容+可学习query位置的并行解码、三层框MLP/sigmoid、GIoU及归一化集合损失接起来；测试数组cxcywh顺序、空目标CE、查询/位置置换与完整小前向。不要只交一个分配矩阵冒充检测器。保持已有负概率与负对数概率选择不同配对的反例；分类mean按目标权重之和归一化，框项按目标数且下限1。完整双语与正式检查/页面/保全随后推进。

仍缺540主题、63事件、200篇实质导读与配套深化/整版审查；默认单代理，复用4323，不新增用户标签。010f/010g出版脚本均已执行，禁止重跑；原冻结/纠错/137份恢复载荷全部保留。

## 上一增量记录（保留历史状态）

# 第10批：10/50主题已合入并通过本地验收

当前分支 `codex/ssd-detr`，基线 `886954d0e7d1810f1cdc1a17e36197ac2e31f42a`。新增SSD双语、七项来源、一条首版日期，正式460主题/920正文/237事件。15项正式检查、最终构建/990 HTML/2760展示公式、浏览器目标组2.5秒与旧3485文件/对象保全通过。原YOLO提交d2baf40的CI34165853619已核实success；本次SSD远端提交与CI尚须按实际新SHA核对。

研究见[SSD出版记录](../../docs/research/010-ssd-publication.md)，新增来源范围在source-evidence-010g-ssd.json。完整小卷积头/14项预检/实际输出在preflight-010g；六份冻结文件和元数据在ssd/。正式版目视后只改行内符号排版，代码/展示公式/数值不变，独立纠错保留冻结稿。`/private/tmp/aiwiki-publish-010g.py`已执行，禁止重跑。正文从给定特征出发，不能冒充完整图像主干或训练复现。

下一题DETR：先前已核3.1/3.2部分及criterion/matcher和加权交叉熵定义；本轮又读了DETR模型前向、Transformer顶层前向和box_ops。模型docstring的height/width顺序与实际cxcywh转换函数有出入，实际数组契约应按转换/损失代码核对。另有尚待保存为下一增量的概率代价反例和后续资料定位；完整DETR程序/双语稿未完成，不计数。仍缺540主题、63事件、200篇实质导读与配套深化/整版审查；单代理，复用4323，不新增标签。

## 上一阶段记录（保留历史状态）

# 续做：SSD与DETR方法已核读，等待实现

当前分支 `codex/ssd-detr`，从已推送私有main的YOLO提交 `d2baf40bc0d3d9cd9ad3f4a12308ea418e08e875` 开始。该提交CI运行34165853619最后实际状态为in_progress，尚未确认终态。正式计数459主题/918正文/236事件，YOLO本地最终检查和保全均已通过。

本阶段新增[SSD/DETR研究记录](../../docs/research/010-ssd-detr-preparation.md)、source-evidence-010g.json及ssd-matching-fixture.json。SSD v5物理2–6页、DETR v3物理4–7页与指定官方源码已限定核读，公式图也已查看；其余下载文件继续明确标为未读。实际矩形IoU反例已核对，但SSD/DETR完整程序与双语稿仍未做，不能增加计数。 后续又单独核定PyTorch v2.2.0类别索引交叉熵的加权mean分母；全无目标时统一正权重会抵消，测试预期与SSD空正例不同，详见研究记录。接下来按研究记录补配置/前向/归一化定义，再实现两章。

原YOLO八份冻结文件与两项纠错全部保留，不能重跑010f出版脚本。仍缺541主题、64事件、200篇实质导读及配套深化/整版审查；保持单代理，复用4323，不增加用户标签。

## 上一增量记录（保留历史状态）

# 第10批：9/50主题已合入并通过本地验收

当前分支 `codex/detection-heads`，基线 `68decdb1073100d6700c63a3a8b69b90a0253743`（规范 CI 34164669563 已核实 success）。新增 YOLO 系列双语正文、19 项限定来源、11 条事件；正式 459 主题/918 正文/236 事件。14 项正式检查、最终构建、988 HTML/2748 公式链接检查与浏览器目标组 3.1 秒通过，实际查看桌面和手机截图。旧 3461 文件/对象、137 恢复载荷与8份冻结文件保全通过，详见 QA 与 preservation-010f.json。新的远端提交/CI 尚须按本次实际 SHA 核对。

研究见 [YOLO记录](../../docs/research/010-yolo-preparation.md)，证据在 source-evidence-010f-yolo.json，原型/测试/实际输出在 preflight-010f，冻结双语、程序、元数据及测试审计副本在 yolo/。冻结后正式版修正了独热标签的平方级分配和两组多行公式分隔符；两个纠错记录保留原稿，不重写 SHA 清单。`/private/tmp/aiwiki-publish-010f.py` 已执行，禁止重跑。正文提供初版小线性头和 v3 解码，不宣称完整图像训练或所有家族实现；较新论文只核摘要的范围仍明确记录。

下一组 SSD、DETR：目前仍只有旧准备记录中的标题/作者/摘要与版本页脚核读，不能据缓存存在声称已读方法。先核 SSD 的默认框、匹配、负例采样、损失和多尺度，再核 DETR 的全局匹配代价、训练损失及无目标类别。按独立教学目标做程序、双语和事实检查。整版仍缺541主题、64事件、200篇实质导读及配套深化/整版审查。复用4323实时预览与4322静态检查，不新增用户标签，默认单代理。

## 上一阶段记录（保留历史状态）

# 续做：YOLO、SSD、DETR研究分支

2026-09-07 用户要求优先落实所有元指导。本轮已补为 21 份登记文件，入口见 [规范索引](../../docs/governance/README.md)，规范/101 个本地链接检查与 4 项校验器测试通过，迁移见 D004；没有增加正文计数。现有 `preflight-010f/` 包含未提交的 YOLO 原型，保留原样；本轮没有运行或审校它，不把文件存在当程序通过。恢复内容工作前先查看该目录和实际证据，下方较早的“没有程序”属于当时状态。

当前分支codex/detection-heads，从R-CNN正式提交3c62d59c60d8ee1a6f50638a0c826fbb878805f5开始。该提交已推送私有main；CI运行34163163544已实际确认completed/success，对应本次R-CNN提交。正式458主题/916正文/225事件，R-CNN的12项正式检查、构建/链接/页面和保全均通过。

下一组准备见[检测头研究](../../docs/research/010-detection-heads-preparation.md)及source-evidence-010f.json。YOLO v1已核读物理2–4页方法/损失/推理/限制并目视第4页损失；SSD v5与DETR v3目前只核标题/作者/简介/版本页脚，方法尚未核读。没有这三题的程序或双语正文，不能计数。

先补YOLO的另一项原始来源与家族版本边界，再实现可验证的网格/责任/损失/解码；置信IoU目标、同分、非负责框和平方根参数化须核具体实现，不靠推测。目录题目是YOLO系列，v1不能冒充所有后续版本。SSD/DETR按各自独立目标核方法，再成组写作与测试。原PDF可以凭URL与SHA重取，禁止把缓存存在当全文审校。

保留全部旧文件、冻结稿、来源/审校对象、纠错及137份恢复档案；默认单代理。继续复用4323预览及4322静态测试，不额外开标签。整版仍缺542主题、75事件、200篇实质导读和配套深化/全版审查。

## 上一增量记录（历史状态）

# 第10批：8/50主题已合入并通过本地验收

当前分支codex/rcnn-chapter，基线928af2d4e352784af00a482a0788da6b552c8586。新增rcnn双语正文、四项来源和三条事件（R-CNN首版2013-11-11、Fast会议2015、Faster首版2015-06-04）。12项正式测试通过：11项计算加1项双语结构，另在框变换测试增加共同缩放断言。预检11项重叠不重复计数。生成报告458主题/916正文/225事件，原稿与证据在rcnn/、source-evidence-010e*.json。

来源沿用[准备记录](../../docs/research/010-rcnn-preparation.md)三篇论文，另读arXiv提交历史核定首次提交日；后者只用于日期，未把当前v5摘要的成绩挪给CVPR方法。正式版在冻结后补充了已读概览中的ILSVRC监督预训练/PASCAL微调背景，两种语言同步，检查记录已说明并绑定SHA。未改变程序、公式与答案。

Astro73文件0错误/警告/提示；最终构建/916索引、986HTML/2736公式、浏览器组2.3秒及旧3442文件/对象保全均通过。新提交CI需按准确SHA单独核对。上一NMS正式提交9026bb84685f6f566e89f76ce9bfdd67e908fdf9的CI34161075506已确认success，不用于替代本次结果。/tmp/aiwiki-publish-010e.py已经合入，禁止重跑；续做所需原稿、元数据、程序、输出、正式测试都在仓库。

下一组yolo、ssd、detr：统一核对每种候选/输出表示、匹配目标、损失和推理流程，再写独立正文。目前尚无这三题本轮的新来源或代码。不要把R-CNN给定特征上的小RPN当完整检测训练；跨界anchor、标准化目标、原Caffe量化与v1四步训练的界限都要保留。

整版仍缺542主题、75事件、200篇实质论文导读及实验/项目深化和全版实质审查。保留全部旧正文/对象/冻结稿/纠错和137份桌面档案。预览复用4323，静态测试4322，先核HTTP，不开新标签。

## 先前阶段记录（历史状态）

# 续做：R-CNN工作分支

当前分支codex/rcnn-chapter，从正式NMS提交9026bb84685f6f566e89f76ce9bfdd67e908fdf9开始。NMS已经推送私有main，CI运行34161075506尚需查询终态，不能拿13e2cae的成功替代。正式计数457主题/914正文/222事件，NMS本地验收见下文及QA。

rcnn已完成三篇原论文的限定核读、两张公式页目视检查和11项NumPy原型测试；详见[准备记录](../../docs/research/010-rcnn-preparation.md)、preflight-010e/与source-evidence-010e.json。完整程序、测试、标准输出都在仓库；还没有rcnn双语正文。下一步直接写对应六节、三项目标和四组习题，核对后冻结合入；不能把给定特征上的小RPN说成完整训练检测器。

保留现有冻结稿和137份桌面恢复载荷。预览沿用4323（NMS页面已经实际HTTP200），静态测试4322；不要额外开标签。单代理执行，原型检查与正式迁移测试不重复计数。

## 上一增量记录（历史状态）

# 第10批：7/50主题已合入并通过本地验收

当前工作分支codex/nms-chapter，基线28787b2c117665d22609eebddba143364a2886f3。新增nonmaximum-suppression双语正文、两项来源、2017会议论文年份事件和一个完整标准库程序。正式9项测试通过（8项计算加1项双语结构），预检8项与之重叠。生成报告457主题/914正文/222事件；全文与元数据已冻结并绑定正式审校。最终构建/914索引、984HTML/2726公式、浏览器组2.3秒与旧3426文件/对象保全均通过。上一正式13e2cae的CI34159923277已确认成功，本次NMS提交CI需按新SHA核对。

研究范围沿用[准备记录](../../docs/research/010-nms-preparation.md)，新增出版核查另记QA。保留preflight-010d和source-evidence-010d的历史原貌；原稿、程序、输出、元数据、测试审计副本与SHA在nonmaximum-suppression/。正式测试读取正式MDX，不能只测试原型。已运行/tmp/aiwiki-publish-010d.py，禁止重跑；续做所需材料均在仓库，不依赖该临时合入器。

下一组rcnn、yolo、ssd、detr：先统一读论文并给出独立教学目标。R-CNN应区分逐区域CNN、Fast R-CNN共享特征/RoI池化与Faster R-CNN的RPN；不能把单个框变换例冒充完整训练。当前这些题尚无本轮新来源或程序，不借旧临时目录里已找不到的材料当证据。

整版仍缺543主题、78事件、200篇实质论文导读及实验/项目深化与全版实质审查。预览沿用4323，最终静态测试用4322，先验HTTP和进程，不新增标签。旧137文件保全归档在仓库，后续改动须继续保留全部旧正文、对象、冻结稿和纠错。

## 先前阶段记录（历史状态）

# 第10批：6/50主题已合入并通过本地验收

续做分支：codex/nms-chapter。正式内容提交13e2cae21abebac4b4589b47946777cb3872f5cc已推送私有main；CI运行34159923277当前已通过构建和静态链接，正在浏览器回归，尚未记录最终结论。此工作分支先保存NMS研究和8项预检，不增加正文计数；完成正文后再统一验收合入。

当前生成报告为456双语主题、912正文、221历史事件。新增object-detection：完整像素连通区域检测器、IoU/匹配/三种AP推导、四组双语练习、10项正式检查（9项计算加1项结构），原型9项重叠不重复计数。研究见[检测基础](../../docs/research/010-detection-foundations.md)，冻结稿及SHA在本目录object-detection/，正式测试读取正式MDX。最终构建/912索引、982HTML/2720公式、Playwright组2.3秒通过；旧3267文件及全部旧对象保全。详情见QA。远端CI必须核对准确新提交，不借用前次成功。

桌面检出已从fc68176安全快进到2d0ea15。137个旧工作文件逐字节保存在editorial/recovery-2026-09-07-desktop，Git stash也保留；没有把旧稿覆盖进新出版版本。旧临时恢复目录不在磁盘上，原010c临时稿不能作为已交付材料，本题重新研究与实现。

下一题nonmaximum-suppression，再rcnn、yolo、ssd、detr。 NMS已完成两项限定来源核读、第4页公式目视检查和8项原创程序预检，详见[准备记录](../../docs/research/010-nms-preparation.md)及preflight-010d/；尚无双语正文，不增加计数。先读硬NMS与Soft-NMS原始定义，统一精确阈值、同分规则、类别隔离、分数更新和重新选择；程序与反例要实际跑通。不要重跑已冻结/合入脚本。本次临时合入器已完成，不应再次运行；继续所需正文、代码、元数据、证据及测试都在仓库。

整版仍缺544主题、79事件、200篇实质论文导读，以及实验/项目深化和全版实质审查。完成状态保持未完成。预览先确认实际进程，本机4323已重新启动且目标检测页面实际HTTP200；不以旧记录代替HTTP验证，不开新标签。

## 上一阶段记录（历史状态）

# 第10批：5/50主题已发表

当前生成报告为455双语主题、910正文、220历史记录；第10批已发表DenseNet、MobileNet、EfficientNet、vision-transformers、swin-transformer五题。整版仍缺545主题、80事件、200篇实质论文导读及实验/项目深化与全版审查。

本组ViT/Swin新增四项精确来源、两个完整小型NumPy前向及19项正式检查（9/10）；17项原型检查与其重叠，不重复计数。限定核读原论文和事实截点前的固定官方代码，位置信息、移位掩码、相对偏置与patch合并都有独立参照。Swin图由真实掩码生成并验证；它表示允许邻域，不是学到的注意力热图。

原稿、程序、输出、元数据与SHA冻结于本目录相应两题子目录；正式版只做记录中的出版导航和英文词数间距修正。原图与生成器都在仓库，正式审校绑定图SHA并记生成器指纹。不要重跑已出版作者/冻结/合入脚本。详见[研究记录](../../docs/research/010-vision-transformers.md)和[外部源文件指纹](source-evidence-010b.json)。

最终980HTML/2,714展示公式检查通过，19项正式测试、910篇索引和新浏览器组3.3秒通过。图/表在中英文390/768/1536宽度无整页溢出；实际查看ViT桌面/手机公式与Swin手机/桌面图。以26f6d9c为基线保全3,239旧文件、453旧审校/目标、430旧别名、854旧来源、218旧事件及全部旧关系/测验。准确新提交CI需按实际SHA查，不能借上批绿色结果。

下一组：object-detection、rcnn、yolo、ssd、detr、nonmaximum-suppression。先统一框坐标/IoU/匹配与评测约定，再按候选区域、单阶段/集合预测分别核方法。必须给各题独立学习目标和真实可运行的小实现；NMS不是检测器，IoU阈值不是概率，不把单个合成框例冒充完整CNN训练或COCO复现。这六题目前没有本批新来源或作者稿。

继续复用4323开发预览和4322静态测试，不新增标签。默认单代理。实验、研究、冻结与审校保存在仓库，不依赖聊天或临时文件作为唯一续做依据。

## 先前阶段记录（历史状态，非当前计数）

# 第10批：3/50主题已发表

当前生成报告为453个双语主题、906篇正文、218条历史记录；前9批各50题，第10批已完成densenet、mobilenet、efficientnet三题的记录范围内检查。全版仍缺547主题、82历史记录、200篇实质论文导读，以及实验/项目深化和整版审查。

本组新增六项精确来源、三份完整小型NumPy程序及26项正式检查（8/9/9）。23项原型测试与正式检查重叠，不相加计为独立测试。原稿、代码、标准输出、元数据与SHA冻结于本目录三个主题子目录；正式版只在出版导航和长公式分行上有记录的排版变化。不要重跑临时作者、冻结或合入脚本覆盖已出版文件。

证据见[研究记录](../../docs/research/010-efficient-architectures.md)与[源文件指纹](source-evidence-010a.json)。源内容为限定读取，不把下载全文等同核读全文。MobileNet只讲V1/V2，后续版本仍需整版扩充；EfficientNet数量规划不是B0完整前向/训练。旧内容按fbe8d7c基线保全；976HTML/2,696公式、26项正文测试、最终浏览器组2.8秒通过，手机长公式改为分行并实际查看。详情在QA。

下一组：vision-transformers与swin-transformer，然后object-detection、rcnn、yolo、ssd、detr。ViT要覆盖patch/token/位置编码、编码器与数据规模条件；Swin必须真正计算窗口、移位/绕回掩码及层级合并，并用边界例验证。目前这两题没有本批新来源或作者稿。

先查本组准确SHA的CI，再继续上述队列；复用4323预览及4322静态测试服务，不新增标签。源码与正式测试均在仓库，临时路径不作为唯一交付。默认单代理。

## 先前研究准备记录（历史状态，非当前计数）

# 第10批：研究与预检中

出版进度以docs/coverage.json为准：前9批450主题/900正文。第10批清单在docs/batches/010.json，共50题，包含剩余33个视觉主题及17个NLP主题。这里没有新增正文或完成计数。

建议先5题：densenet、mobilenet、efficientnet、vision-transformers、swin-transformer，再object-detection、rcnn、yolo、ssd、detr等。先核其独立目标与原始方法，按来源重叠批量处理。不得把已有convolution、Transformer、残差/注意力基础或历史来源的局部读取当成完整新架构核验。

- DenseNet：区分跨层拼接、增长率、瓶颈与压缩；不等同Inception并行拼接或ResNet相加。
- MobileNet：区分v1深度可分离卷积、v2倒残差/线性瓶颈及后续版本；原始源已存在部分引用，但需检查新论点位置。
- EfficientNet：复合缩放约束、整数取整与B0基础架构；不把经验缩放当普适定理。
- ViT：patch/token/位置编码及完整编码器；沿用已核Transformer基础但解释图像数据、预训练条件和规模边界。
- Swin：窗口、移位窗口、掩码和层级合并；需要真实计算与绕回边界检查，不能用画格子冒充注意力。

已完成DenseNet两项方法来源的限定读取、表1目视核对及原创NumPy预检，7项测试通过；尚无新正文。详见[研究记录](../../docs/research/010-densenet-preparation.md)与`preflight-010a/`，来源范围、参数口径和一次手算测试修正均已记录。其余四个首组主题还未研究。开始前读AGENTS.md、规范索引、当前进度，确认上一提交实际CI及未提交文件；默认单代理。沿用README锁定环境；代码/图/翻译/来源逐项验证，再冻结与合入。不要重跑任何已出版批次脚本。
