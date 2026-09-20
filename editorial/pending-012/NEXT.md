# 当前续做：第12批50/50，进入第13批训练预算与数据

2026-09-20，单代理。当前600主题/1200正文、1420来源、523Python+1Prolog，第12批50/50。012j新增tokenizer-bpe、sentencepiece、tokenizer-unigram、scaling-laws四题八篇、26公式对、16习题、16SVG。27原型→43实际MDX→10图→53联合→61正式候选。最终4498算法、60Vitest、156类型文件/2KaTeX守卫、1200索引、1270HTML/4866公式和4双语E2E（40.3秒）通过；实看12最终文章图和8独立图，24图浏览器组合。

下一步转到[第13批NEXT](../pending-013/NEXT.md)，首组三题compute-optimal-training、data-mixtures、data-deduplication。三PDF及两个作者仓库固定README/LICENSE缓存/private/tmp/aiwiki-training-data-013a；仅入口/摘要发现和下载，未核读方法、写程序或正文。复用012j Kaplan/Hoffmann v1时追加读取约束优化相关页，不能静默改旧Source。后续context-windows/long-context/kv-cache按独立目标分组，避免重复。

本批有效publication-validation-012j.json、preservation-012j-publication.json、quality-review-012j.json与docs/research/012-tokenization-scaling-publication.md。基线e44540df635c43128784200bf3f5aba5a8844c95；新稿插图可逆回43检查时的原稿，24冻结payload与正式候选不变。没有本文/数学/代码纠错；只纠正行内代码连续空格的显示。

注意：editorial/corrections/012j-inline-code-whitespace保留原CSS、旧E2E（.ts.txt）和原截图。全局article inline code只加white-space:break-spaces，最终E2E真实量两个空格宽度。最终types/build/links/e2e使用publication-evidence-012j/*-final.txt。4498算法/60Vitest/content/prose在本轮执行、代码和相关输入未变，明确复用，不声称重跑。原始报告保全。初稿reviewed报告也是确认所有输入原字节后的初始成功报告精确副本，见draft-evidence-reuse-012j.json。

SentencePiece依赖已实际安装并锁定0.2.1，PyPI2025-08-12发布；官方macOS ARM64 wheel，无源码构建，不执行缓存上游。真实训练12句×4记录，默认Unigram词表28、identity29、BPE48；未知雪仍变成UNK。仅本机环境实测，SWIG退出DeprecationWarning保留。其他例子BPE aaa计数2/替换1，Unigram Z=.42与后验5/7、固定词表EM；缩放合成拟合alpha=.502，原留出RMSE .003559与改条件 .298723，删点范围不是置信区间。

禁止重跑configure/prepare/integrate/publish-tokenization-scaling或assemble覆盖本组。prepare-tokenization-scaling-e2e.py保存初稿生成逻辑，正式测试另有已保全的空白回归，不能用生成器覆盖。新正式测试从实际MDX运行且校验冻结文件；renderer从实际双语程序取值。保全器verify-tokenization-scaling-publication.py只允许这次精确requirements追加和CSS一行，其余旧跟踪文件/对象必须保留。

预览4323/PID21614的cwd与九路由HTTP200已核，无新增标签；4325静态测试已退出。private codex/radiance-fields，main不操作，准确推送SHA/CI另核，不能把[]说成功。全目标仍缺400主题/800正文、200实质论文导读与配套深化/整版验收，goal active。

---

以下保留历史阶段记录。

# 当前续做：012i七题已出版，继续本批末四题

2026-09-20，单代理。当前596主题/1192正文、1412来源、519Python+1Prolog，第12批46/50。七题14篇42公式对、28习题、28SVG已出版；70实际MDX→15图→85联合→99正式候选。最终4437算法、155类型文件/2KaTeX守卫、1192索引、1262HTML/4814公式及7双语E2E（1.3分钟）通过。60Vitest本轮已执行，标题纠错未改运行时代码/其测试，明确复用；21张最终文章图与14张最终独立图实看。

下一组四题tokenizer-bpe、sentencepiece、tokenizer-unigram、scaling-laws，入口intake-012j.md。五PDF和两固定GitHub README/LICENSE缓存/private/tmp/aiwiki-tokenization-scaling-012j，清单research-inputs-012j、pdf-downloads-012j.json、github-sources-012j.json。只有入口/摘要发现与下载，还未核读PDF方法或写稿；不要当已研究完成。google/sentencepiece@ffb8e6591873cfeb21e04b4f8dcfcc7a5c19c161，rsennrich/subword-nmt@92d6139d07d30e12735a0af9e7f7f925ebe62c54。BPE/Unigram/工具层独立讲，scaling-laws不重复下一批compute-optimal-training。

当前有效publication-validation-012i.json、preservation-012i-publication.json、quality-review-012i.json和docs/research/012-pretraining-publication.md。基线edd41e8a7feb16c0902b6a763d8444895220e0f8；11079旧文件保全，8目标metadata只追加objectives；42冻结payload保持。69候选文件除明确BERT英文heading及review精确差异外一致。验证器verify-pretraining-publication.py严格检查例外，不能套用无例外通用验证器后随意放行。

特别保全：1）两个英文手机图标题越界，figure-revisions-012i/mobile-heading及browser-initial；2）初候选因每题只有1个学习目标拒绝，现各3项，draft-revisions-012i/learning-objectives保留旧元数据/七步日志；旧settings引起图checkpoint拒绝后，验证只有目标追加且资产/renderer/测试/截图及有序topic keys相同，15图测试重跑、42浏览器+14实看明确复用；3）E2E脚本外层数组截取错误，publication-revisions-012i/e2e-array及types.txt；4）最终实看BERT英文h2误称词元可见但标签隐藏，已改A prediction target need not be masked，中文及双语解释原正确不改。editorial/corrections/012i-bert-selection-heading保留manifest/原件/原截图/最终验证；冻结原文不能改。正式BERT测试证明原件+精确替换，E2E断言新双语h2。

最终日志publication-evidence-012i/*-final.txt；types-reviewed.txt/最初build与e2e属于标题纠错前，不能拿来证明最后版本。所有数据/程序/图在标题纠错中不变。Source4新4精确复用，T5/BERT追加读取范围在逐题review locator，旧Source不改。单AI自查，不是语言基准复现或独立人工专家。

已执行禁止重跑覆盖：configure/complete/prepare/integrate/publish-pretraining脚本、revalidate-pretraining-metadata.py、correct-bert-selection-heading.py。尤其旧draft/frozen仍保留错误旧英文h2，不得用它们覆盖正式纠错。render-pretraining --production能复算相同图，输出不同须先保全。

private codex/radiance-fields，main不操作；预览4323/PID21614原cwd及九路由HTTP200已核，无新增用户标签。静态4325测试结束。私有备份推送后核准确SHA及CI，不把[]说成功。整体还缺404题/808篇、200实质导读和配套深化/整版验收，goal active。

---

以下保留历史阶段记录。

# 当前续做：012i七题十四稿已检，继续计算图与正式出版

2026-09-20，单代理。生产保持589主题/1178正文、1408来源、512Python+1Prolog，第12批39/50。下一组encoder-decoder-llm、bert、gpt、t5、pretraining-objectives、next-token-prediction、masked-language-modeling已有十四篇完整written稿，42公式对、28解释习题、8去重引用（4新增+4精确复用）。42原创原型检查在70真实MDX检查中重新执行；十四稿schema/MDX/KaTeX/literal/文案与七别名通过。当前checkpoint-012i-drafts.json绑定最终全组，first-three/written-four是保留的阶段记录。没有图、正式候选、冻结或登记，不增加出版数。

下一步七题统一28计算SVG与数值/几何/独立浏览器检查：编码解码attention及真实loss差；BERT selection/corruption和NSP后验；GPT实际参数更新曲线及不同Bayes条件化；T5实际source/target串与长度；目标比较精确条件熵/互信息；NTP block mask/平均口径/有限串质量；MLM条件与joint/归一化/重排序。绘图只执行真实MDX，不退回prototype。复用通用图/草稿/候选检查，不每题重做工具。插图后图文联合及正式候选通过才冻结，然后最终构建和七题双语E2E。

settings-012i.json、preflight-012i、drafts-012i。逐篇审读source-evidence-012i-drafts.md，来源scope source-evidence-012i.md。T5旧Source只记位置偏置，新范围2.4、3.1.2/3.1.4、3.2.1、3.3.4、3.7开头放review locator；BERT3.1/5.1/Table5也是新范围。不得改旧Source备注/访问日期。GPT3会议版不同于旧arXivv4，单独新对象。总八源中四新增、BERT/T5/GPT2/RoBERTa四精确复用。十个实际看过PDF页有hash；三GitHub只读README及许可开头，不执行上游。

关键范围：3参数cross readout不是完整Transformer、直接lookup可解；BERT Bernoulli不是原generator舍入，NSP .75只是两主题toy；GPT梯度微调与Bayes例子是两个独立机制，不能作效果对比或断言GPT内部算法；T5指定span和逆变换不是原随机sampler，长度不含EOS，基线iid与最终15%/均长3分开；noisy parity损失不同是证据不同，不排名预训练目标；NTP EOS必须终止才有有限串joint，打包mask8边不是8错误，token/doc平均分别1.457308/1.422863；MLM expPLL质量1.494949不归一，归一也不恢复joint，wholemask独立与spanjoint不同。

已执行禁止覆盖：configure-pretraining-drafts.py和assemble-article-drafts.py对全部现存012i。仅配置目录ID最初被拒（cross-attention→attention，information-entropy→entropy），原件保留；七程序/十四正文检查无失败。临时schema --help失败不涉及文件变更。早期四题备份6bbf17a2748d5128b4240695e4fce4b1b6a4c314准确远端相同，CI[]，本次全七题推送后另核。

源缓存/private/tmp/aiwiki-pretraining-012i，BERT/T5/GPT2旧cache/private/tmp/aiwiki-position-models-012h。生产没有修改，当前阶段未重复全站构建，预览4323沿用，无新标签。private codex/radiance-fields；main不操作。出版后应为596主题/1192正文（目前绝不能先填），第12批46/50，接着剩四题分词与缩放；整体411未出版主题/822篇、200实质导读及配套深化仍待完成，goal active。

---

以下保留历史阶段记录。

# 当前续做：012i四题八稿已检，直接写剩余三题

2026-09-20，单代理。生产589主题/1178正文、1408来源、512Python+1Prolog，第12批39/50。012h正式出版已备份私有分支，准确提交909d54db8d3a27d48e143514e4d8bcf4a43b1d9b与远端一致，精确SHA的gh run list为[]，不是CI成功。预览沿用4323，不新开标签。

012i共享七题已核读来源并写七个原创原型，42独立检查通过。encoder-decoder-llm、gpt、t5、pretraining-objectives完成八篇written稿，24公式对、16解释习题、6去重引用，40真实MDX检查及八篇schema/公式编译/literal/文案、四别名通过。尚无图、正式候选、冻结或出版，不增加计数。

下一步直接续写bert、next-token-prediction、masked-language-modeling三题双语正文。settings-012i.json是七题总配置；formulas每题6、四习题、六固定锚点，程序在preflight-012i，数据stdout.json。已写四题不要重跑assemble覆盖。可为剩余三题取独立配置子集组装，然后用七题总配置统一check-draft-group，再按已有流程做28计算SVG/候选/出版。原型不是全部正文代码成功；当前实际MDX仅四题40项。

研究source-evidence-012i.md，十张实际核看PDF页绑定source-visual-reading-012i.json。四新Source：原GPT2018、GPT3会议版2020、BART ACL2020、MLM评分ACL2020；原BERT/T5/GPT2/RoBERTa四对象精确复用。T5旧Source只记位置偏置，本轮新读2.4、3.1.2、3.1.4、3.2.1、3.3.4及3.7开头，追加范围放逐篇review locator，不能改旧对象。GPT3会议版不同于旧arXivv4。三GitHub只读README及许可开头，不执行上游。

原型要点：编码解码3参数恒等encoder位置query，loss .325497459高于floor .325082973，模板预先提供请求位置，直接lookup更便宜；BERT Bernoulli教学选择不是原generator舍入，选中后80/10/10且random能等于原token，V10不变概率.11，NSP随机负例可能同主题、toy最佳accuracy.75；GPT梯度w±log9与固定两规则Bayes相互独立，不作性能对比；T5指定span可逆、计数不含EOS，500/75/25→450/101，原baseline iid与最终15%/均长3分开；目标比较noisy parity AR均.570459 vs单mask.325083，条件信息不同不能排名；NTP bigram+EOS、文档block mask、token均1.457308 vsdoc均1.422863、PPL4.294385；MLM双词片条件oracle/整词遮蔽/PLL不是joint，归一化也不恢复原条件，重排不能生出候选之外答案。

当前checkpoint-012i-written-four.json与source-evidence-012i-written-four.md绑定四题；first-three记录为先前三题阶段仍保留。config最初cross-attention和information-entropy不存在，原件在preflight-revisions-012i/catalogue-ids，已改attention/entropy且未触及生产。不要重跑configure或现存draft组装。原型/正文程序目前无失败；schema的--help调用因真实接口不支持而拒绝，无文件改变，正式八稿检查通过。

源缓存/private/tmp/aiwiki-pretraining-012i及复用/private/tmp/aiwiki-position-models-012h；缓存非唯一证据，读取范围/哈希/实现已落仓库。无生产变化故不重复全站构建。整体还缺411题/822篇、200实质论文导读和配套深化，目标active；private codex/radiance-fields，main不操作。

---

以下保留历史阶段记录。

# 当前续做：012h六题已验收，下一组共享预训练七题

2026-09-20，单代理。当前589主题/1178正文、1408来源、512Python+1Prolog，第12批39/50。六题37公式对、24解释习题、24SVG；48原型→72实际MDX→15图→87联合→99正式候选。最终4338算法、60Vitest、153类型文件/2KaTeX守卫、1178索引、1248HTML/4730公式与6双语E2E（1分钟）通过。实际查看18张最终文章图；独立图8新看、4与此前已看截图精确同字节复用，36浏览器组合通过。

当前证据publication-validation-012h.json、preservation-012h-publication.json、quality-review-012h.json与docs/research/012-position-models-publication.md。基线f53b6c06cb7324147b2a48d3fe4df2c28732aec0。60候选文件一致，十二图块可逆，冻结正文未改。初始文本坐标精度失败及三项图标签改进保存在figure-revisions-012h，最终15图检查通过。不重复运行compose/prepare/integrate/publish-position-models脚本覆盖现稿。

下一组七题：encoder-decoder-llm、bert、gpt、t5、pretraining-objectives、next-token-prediction、masked-language-modeling。intake-012i.md给出独立范围；research-inputs-012i、pdf-downloads-012i.json、github-sources-012i.json记录四PDF与三个固定版本仓库缓存/private/tmp/aiwiki-pretraining-012i。尚未读新范围，只下载不计研究完成。复用012h BERT/T5/GPT2/Attention缓存时另记新读取范围，不覆盖旧Source。集中研究与连续写稿，复用通用检查工具。之后本批剩四题分词和缩放。

例子边界：RoPE分数可振荡；编码器条件乘积质量1.64；十九参数解码器条件损失.548592563仍高于.548588613下界，简单Markov查表已能解决。不是语言基准复现。预览4323/PID21614保持，cwd与八路由HTTP200已核，不新开标签。private分支codex/radiance-fields，main不操作；准确推送SHA/CI另核。整体剩411题/822篇、200实质导读及配套深化，目标active。

---

以下保留历史阶段记录。

# 当前续做：012h六题十二篇已写完，继续计算图与正式出版

2026-09-20，单代理。生产保持583主题/1166正文、1400来源、506Python+1Prolog，第12批33/50。causal-masking、positional-encoding、rotary-embeddings、relative-position、encoder-only-models、decoder-only-models已有十二篇完整written稿、37公式对、24组解释习题、六个完整原创NumPy程序、10去重引用（8新对象+2精确复用）。72真实MDX检查、十二篇schema/MDX/KaTeX/literal/文案和六份别名通过，均有reviewed当前报告。checkpoint-012h-drafts.json绑定108个可恢复输入；没有图、正式候选、冻结或生产登记，不增加出版数量。

下一步直接生成24张计算SVG并完成候选/出版：mask画允许矩阵、未来隔离与缓存；正弦画移位/内容交叉项与真实外推误差；RoPE画旋转和完整振荡曲线，明确曲线是未缩放内积；Shaw画截断索引网格、value改动与query依赖；encoder画双向/左侧权重及实际交叉熵、1.64伪似然质量；decoder画学习曲线/理论下界、16序列概率和缓存一致性。复用computed_figure_checks.py、check-figure-group.mjs及图文检查点；正式测试执行实际MDX。不要每题复制同构框架。

settings-012h.json、drafts-012h、preflight-012h为当前输入。48独立算法+24正文结构/数学/代码/元数据=72；decoder19与encoder头2参数全差分。源码/研究source-evidence-012h.md，逐节语义双语与八维质量检查source-evidence-012h-drafts.md，习题独立算术exercise-numeric-audit-012h.json。原始研究缓存/private/tmp/aiwiki-position-models-012h，十页PDF实际查看。来源对象Attention/BERT保持原字节/访问日期，本轮补读位置必须在新逐篇review locator注明，不能只复制旧source note作为新增范围。

初次全部正文检查通过；随后只修正英文元数据Train19→Train 19、to1.64→to 1.64。旧settings、两题metadata/MDX保存在draft-revisions-012h/english-metadata-spacing；其余正文/公式/代码不变。72实际MDX与schema/prose/mdx/literal/aliases都真实重跑，使用reviewed报告。prototype-evidence-reuse-012h.json证明所有原型输入原字节仍在，仅新settings空格不同；没有改历史报告使哈希变绿。

内容边界不能美化：掩码不阻断未移位残差；固定因果mask已打破完全置换对称；正弦拟合训练近零但新位置MSE .516251；RoPE单对维度分数可上升且坐标布局需一致；Shaw的value只保证当前层权重不变，下一层可变；encoder固定attention只训二参数，条件乘积归一后也不能恢复原条件；decoder19参数任务用马尔可夫表已能解决，非完整Transformer/语言训练，损失 .54859256仍高于 .54858861。正文均有具体解释和反例。

已执行不能覆盖：configure-position-models-drafts.py、compose-position-models-drafts.py、assemble-article-drafts.py对本组。配置脚本保留初始英文缺空格，不能反写当前settings；composer只负责新body且拒绝覆盖。旧012g所有冻结/图文/纠错保全。基线a44647c304935ec2f5d5f60f7165e8371d811ba8已在private远端实核，准确提交CI=[]，不宣称远端成功。工作分支codex/radiance-fields；main不操作。

生产未变，因此本轮不重跑全站构建或浏览器；继续使用此前核实的4323/PID21614与用户已有目录标签，实际操作前再检查健康。全目标还缺417已出版主题/834正文、200实质论文导读和配套深化/整版验收，保持active。

---

以下保留历史阶段记录。

# 当前续做：012h六题研究和48项原型检查完成，直接连续写正文

2026-09-20，单代理。生产保持583主题/1166篇、1400来源、506Python+1Prolog，第12批33/50。012g已提交并推送6cc14743f96cb715948aedbf41b64d953a3c54c5，private远端准确分支SHA已核；该提交CI列表为空，不宣称CI成功。既有最终检查/18张页面视觉验收见publication-validation-012g.json。

下一步直接按settings-012h.json写六题十二篇完整body，再用assemble-article-drafts.py组装新drafts-012h。六题causal-masking、positional-encoding、rotary-embeddings、relative-position、encoder-only-models、decoder-only-models；六个原创程序与stdout在preflight-012h。48项独立代数/枚举/梯度/边界检查通过，19个decoder参数和2个encoder读出参数全差分；prototype-validation-012h.json绑定实际源码和结果。尚无本组正文、计算图、冻结或生产登记，不增加完成数量。

来源已限定核读：六新PDF、沿用Attention v5补读3.1/3.5、三个固定官方项目及明确文件，实看十页PDF。source-evidence-012h.md记录定位、许可和范围，source-visual-reading-012h.json绑定实际看过页；缓存/private/tmp/aiwiki-position-models-012h。10去重Source准备项中8新增、Attention/BERT原对象精确复用；新读取范围放逐篇review locator，不能覆盖旧Source备注/访问日期或把旧记录冒充新审校。RoFormer v5为2023-11-08且六作者，旧README2022五作者不是该版本元数据。GPT2许可标题Modified MIT；另两库Apache2仅查开头，不执行或复制。

实验要点：因果隔离与目标移位分开，正确矩形mask按绝对位置；四位置正弦读出训练近零但后续MSE .516251；RoPE范数/相对恒等成立却存在余弦振荡，缓存重置query位置错误；Shaw相对value可改输出而不改权重；encoder固定注意力+两参数读出双向交叉熵 .325083、左侧 .693147，条件乘积质量1.64不归一；decoder19参数条件熵 .54859256高于下界 .54858861，联合和1、缓存差0。此toy马尔可夫任务查表就能解决，不能说attention必要；无完整BERT/GPT训练或自然语言评测。详见preflight-012h/derivations.md。

唯一初始程序失败为rotary返回字典多一个括号导致IndentationError，原件/error保存在preflight-revisions-012h/initial-syntax，删除一个字符后48检查通过。原型尚未写入MDX，下一阶段须实际执行正文代码，不能拿原型成功代替。

configure-position-models-drafts.py已执行，拒绝覆盖settings；按当前配置续写。历史012g所有冻结、可逆图文和纠错保全。默认六题成组写完再集中核对，不每题复制检查工具或重建站点。原4323/PID21614已核健康、用户目录标签不新增；未改生产所以本阶段不重复全站构建。完整目标仍缺417主题/834篇、200实质论文导读及配套深化/整版验收，保持active。

---

以下保留历史阶段记录。

# 当前续做：012g六题已出版，继续掩码、位置与模型架构

2026-09-20，单代理。当前583主题/1166正文、1400来源、506Python+1Prolog，第12批33/50。video-generation、multimodal-alignment、generative-evaluation、synthetic-data-generation、generative-memorization、multihead-attention新增十二篇、37公式对、24解释习题及24SVG。55原型→79实际MDX→15图→94联合→106正式候选，七项候选命令通过后冻结36payload。最终4239ML、60Vitest、152类型文件/2KaTeX守卫、1166搜索索引、1236HTML/4656公式、6双语E2E（1.1分钟）通过。18张最终文章图与12张独立计算图实际查看。

下一组六题：causal-masking、positional-encoding、rotary-embeddings、relative-position、encoder-only-models、decoder-only-models。入口intake-012h.md；六份原论文已缓存/private/tmp/aiwiki-position-models-012h，pdf-downloads-012h.json只证明下载，尚未核读或写本组正文。复用Attention v5已读范围；重点区分目标移位、缓存矩形mask、位置平移/外推、旋转内积、相对key/value与架构/目标。后续BERT/GPT专章不重复泛化架构正文。继续集中研究、连续编写和统一检查，不每题重建工具。

当前有效证据publication-validation-012g.json、preservation-012g-publication.json、quality-review-012g.json及docs/research/012-generation-evaluation-publication.md。60候选文件精确匹配生产；插图块可逆回此前已审稿，无冻结后正文修改。CLIP来源复用完全相同对象，其余16Source新增；原文版本/作者/许可范围继续见source-evidence-012g.md。

数字不美化：相同单帧下匀向质量.016/.25/1；正交对齐不是ImageBind训练；矩距离0而TV1；独立合成实际得到.74，对应独立总体平局规则.5；人工canary最大6bits不代表概率一；64参数MHA全部差分，对照仅受限均值池化。图初稿英文标题越界及真实配对显示修正保留在figure-revisions-012g，最终浏览器36组合通过。

已执行不可覆盖重跑：integrate-generation-evaluation-figures.py、prepare-generation-evaluation-publication.py、publish-generation-evaluation-012g.py，以及原草稿配置/组装。renderer --production只允许相同计算字节。Portable checkpoint修正已在基线e5a808d93d1e036b8a261b5f91e6f390fc486986，旧缓存绑定证据仍保留。

private分支codex/radiance-fields；main上轮实核892cf6c175b8dc96c25b84ae6d4d31860a2c4193，不操作。复用4323/PID21614，cwd及目录/旧LeCun/六新题HTTP200实核；初次沙箱localhost请求被禁止，获授权网络访问后成功。用户现有目录标签不另开。整体仍缺417题/834篇、200实质论文导读和配套深化/整版验收，目标保持active。准确远端提交与CI在推送后另核，不预称成功。

---

以下保留历史阶段记录。

# 当前续做：012g六题十二篇已写完，继续计算图与出版

2026-09-20，单代理。生产保持577主题/1154正文、1384来源、500Python+1Prolog，第12批27/50。下一组video-generation、multimodal-alignment、generative-evaluation、synthetic-data-generation、generative-memorization、multihead-attention已有十二篇完整written稿，37公式对、24解释习题对、17去重来源（16新对象+复用原CLIP论文对象）。55独立算法、79真实MDX、十二篇schema/MDX/KaTeX/文案/literal和六份别名通过。checkpoint-012g-drafts.json绑定当前稿；无图/正式候选/冻结/生产登记，计数不变。

下一步一次完成24计算SVG：视频真实环上轨迹与连贯质量；对齐的共同锚点/未见方向；PRD曲线及矩碰撞；合成先验/下游用途差异；canary排名/概率分离；多头读取/训练/均值基线。复用computed_figure_checks.py与check-figure-group.mjs，程序只执行实际MDX。随后插图、正式候选验证、通过后冻结出版，再集中构建与六题双语E2E；不要每题复制检查框架。

配置settings-012g.json；程序preflight-012g；正文drafts-012g。研究source-evidence-012g.md，逐篇核读source-evidence-012g-drafts.md。原始材料在/private/tmp/aiwiki-generation-evaluation-012g，12PDF（含两早稿）、六固定GitHub仓库、八源码、12实际看过的PDF页；原材料不入Git、不执行上游。CTGAN v1称TGAN，最终引用v2；Attention v5含W^O，与v1公式不同；TTUR v1作者六位包含Klambauer，正文旧标题无Local，不倒填新元数据。ImageBind固定LICENSE为CC-BY-NC-SA，CTGAN为BSL1.1，均只读限定头部、不复用代码。

数字与范围不能美化：视频三模型单帧完全相同而连贯质量.016/.25/1，平衡方向倒放仍同分布；正交对齐不是ImageBind神经训练；Gaussian矩距离0却TV1；独立合成样本本次实际学到.74（总体独立平局基线.5），需解释多数子群偶合；全部行匹配不证明记忆；人工canary最大exposure6bits但单次概率65/2144；MHA64参数全差分、教师拟合/受限均值基线不能夸成所有单头必劣。

全部正文和算法初次通过。之后只改六题测验干扰项为具体技术误解，并分散正确位置，79真实MDX/元数据和别名重新通过；未改正文的schema/prose/mdx/literal明确同字节复用初次成功证据，reviewed-evidence-reuse-012g.json区分实际复用与新执行。原设置/旧检查点在draft-revisions-012g/quiz-distractors。两个先修slug及“real holdouts”标题在组装前修正；初版六程序和死分支清理保全。

恢复工具修正：record-draft-group-checkpoint.py过去会把被Git忽略的__pycache__/.pyc当作必需证据。现在只排除可再生成字节码，仍绑定源码/结果/原件；原工具、旧检查点、早期试验保存在draft-revisions-012g/cache-independent-checkpoint。新增通用临时目录恢复回归tests/test_draft_checkpoint_sources.py，不依赖012g是否已出版，纳入CI。没有降低事实/双语/数学标准。

已应用禁止覆盖重跑：configure-generation-evaluation-drafts.py、assemble-article-drafts.py对012g现存稿；后续按最终settings/metadata使用，配置生成器仍是一次性初稿历史，不拿它覆盖测验修订。当前基线acb2575933a39f3ab41db40375dc7e121bfb2d83，private分支codex/radiance-fields；main上轮实核892cf6c175b8dc96c25b84ae6d4d31860a2c4193，不操作。本轮生产未变，未重复全站构建或开新标签，继续复用4323。仍缺423已出版主题/846篇、200实质导读与配套深化/整版验收，整体目标active。

---

以下保留历史阶段记录。

# 当前续做：012f六题已出版，连续写下一组六题

2026-09-20，单代理。当前577主题/1154正文、1384来源、500Python+1Prolog，第12批27/50。CLIP、多模态融合、视觉语言模型、文生图、图像编辑和ControlNet正式新增六题十二篇、39公式对/24解释习题对/17新来源+1复用/24SVG。104正式候选通过后冻结36payload；最终4133ML、60Vitest、151类型文件/2KaTeX守卫、1154索引、1224HTML/4582公式与6完整双语E2E通过。实看18张最终文章图及12张最终独立图。

当前有效证据publication-validation-012f.json、quality-review-012f.json、preservation-012f-publication.json与docs/research/012-multimodal-publication.md。60候选文件精确等于生产，插图块移除后精确恢复原核读稿；原draft检查点适用于插图前。复用已核读Source generation-ldm-v2，原对象精确一致，没有新增第18项或覆盖旧源。

下一组video-generation、multimodal-alignment、generative-evaluation、synthetic-data-generation、generative-memorization、multihead-attention，范围/原始入口已在intake-012g.md。只有搜索定位，尚无012g全文核读、程序或正文。按共享来源批量研究，再六题连续写完整中英；沿用通用草稿/图检查，别每题重做脚手架。全部目标仍缺423题/846篇、200实质导读与配套深化/整版验收，保持active。

本组13图检查将五项同构检查抽成tests/computed_figure_checks.py，具体类继承mixin+unittest；正式候选必须复制并绑定此依赖。新publisher在已有来源ID时比对完整对象，完全相同才复用，差异则失败。stage seven checks含静态重复键、真实MDX程序、schema/编译/literal/别名/全站内容。

失败保全：figure-revisions-012f保存最初测试mixin发现错误与英文图空格修正前件；初次中文截图与新截图字节不同，不假定可复用，十二张最终图已重看。publication-revisions-012f/e2e-array保存一处多余括号修订，types.txt失败、types-reviewed.txt最终通过。生产/冻结正文未改。sources/papers/cache读取限制沿用source-evidence-012f.md，不冒充论文全读或基准复现。

已应用禁止重跑：assemble-article-drafts.py对现存012f稿、polish-multimodal-figure-labels.py、integrate-multimodal-figures.py、prepare-multimodal-publication.py、publish-multimodal-012f.py。render-multimodal-examples.py --production可以复算但输出不同须先保全。前轮DDPM登记、手机数字换行、KaTeX和WGAN纠错保持。

本增量基线38ab1ce42802fc974b797ccc7f761b8b3f50352a，private分支codex/radiance-fields。本轮git ls-remote实际返回main为892cf6c175b8dc96c25b84ae6d4d31860a2c4193，与旧交接fad58af不同；按当前远端记录，本轮未对main操作。现有4323/PID21614目录与八条HTTP200路由已核；不新增用户标签。静态4325验收结束。远端精确提交与CI另外核验，不把无触发运行说成成功。

---

以下保留历史阶段记录。

# 当前续做：012f六题十二篇完整草稿已检，继续计算图与出版

2026-09-20，单代理。生产仍571主题/1142篇、1367来源、494Python+1Prolog，第12批21/50。本轮连续完成clip、multimodal-fusion、vision-language-models、text-to-image、image-editing-models、controlnet六题十二篇完整written稿，39公式对、24组解释习题、18去重引用来源（17新对象+复用已出版generation-ldm-v2）。55原型/全部29学习参数差分、79实际MDX、十二篇schema/MDX/KaTeX/文案/字面AST及六份别名通过。当前checkpoint-012f-drafts.json绑定最终稿，没有冻结或登记，不增加出版数。

下一步一次完成24计算SVG：CLIP损失/重复配对与温度概率，融合交互/相关方差，VLM查询选择/丢失绑定，文生图八张真实像素格/依赖与候选预算，编辑噪声强度/有限步方差，ControlNet梯度开启/批次抵消。用实际MDX执行，复用check-figure-group.mjs、record-integrated-group-checkpoint.py及numeric geometry工具；再完整候选通过后冻结、出版、静态构建与六题双语E2E。不要重跑旧出版器覆盖历史内容。

配置settings-012f.json，正文drafts-012f，独立程序/55测试preflight-012f。通用assemble-article-drafts.py已组装十二篇，禁止覆盖；check-draft-group.py已79通过。正式来源登记必须允许相同ID且相同对象的既有来源复用，拒绝不同内容；本组LDM源沿用012e原对象，不是第18项新来源。其他本组来源实际参考17个新对象，不把下载数量当参考数量。

研究source-evidence-012f.md；逐篇双语/专业/易懂/反例检查source-evidence-012f-drafts.md。缓存/private/tmp/aiwiki-multimodal-012f取得10份PDF（SDEdit两版）、八元数据页、六官方仓库固定提交、九源码文件；实看12个限定PDF页，记录source-visual-reading-012f.json。原材料不入仓库、不执行上游代码。LDM只沿用012e已读段落，非本轮重新全读。ControlNet首版两位作者，最新arXiv总页三位不可倒填旧版。

关键限定：CLIP合成线性双塔9参数；融合OLS/相关传感器；VLM四参数桥接+冻结二元token头、不是LLM；文生图八图精确分布/三标签查表、不是自然语言模型；编辑解析一维高斯，无神经训练；ControlNet双通道16参数块，无U-Net。SDEdit v2印刷式4方差顺序与算法1不一致，采用正Delta并独立核Gaussian矩。ControlNet平衡纯条件目标可整批梯度抵消，不照抄必然首步非零断言。

修订保全：preflight-revisions-012f/initial-program-review保存初程序/stdout，现实际枚举VLM均值池化上界与标记无限KL；draft-revisions-012f/clip-vector-notation保存CLIP行/列向量措辞修正前四稿。最终采用reviewed报告；initial报告仅对应初稿。正文变更仅两处中英措辞，六组当前程序一致、数字/39公式对应。没有新生产内容，因此没有无谓重建网站或开启用户标签。

基线0c7dd5d059107a3dfe8b22d2a6b8bd8db9c52434，private分支codex/radiance-fields；上轮main实核fad58afb09ba8847588a919b6225f09f40b25bc9，本轮不操作main。4323预览沿用，使用前确认健康；全目标仍缺429已出版主题/858篇、200实质导读及配套深化/整版验收。用户要求连续批量编写、减少token，默认单代理，不反复复印工具或报告巨型日志。

---

以下保留历史阶段记录。

# 当前续做：012e六题已出版，继续多模态与可控生成

2026-09-20，单代理。生产571主题/1142篇、1367来源、494Python+1Prolog，第12批21/50。CFG、潜空间扩散、DiT、流匹配、整流流与一致性模型新增六题十二篇、41公式对、24解释习题对、15限定来源与24SVG。99正式候选通过后冻结36payload；最终4029算法、60Vitest、150文件类型/2KaTeX守卫、1142索引、1212HTML/4504公式、6完整双语E2E（1.0分钟）通过。实际查看18张最终页面图及12张独立计算图。

当前有效证据publication-validation-012e.json、preservation-012e-publication.json、quality-review-012e.json、docs/research/012-generation-paths-publication.md。60候选文件逐字匹配生产，没有冻结后内容改动。旧drafts检查点对应插图前；移除figure块精确还原。来源scope仍以source-evidence-012e.md为准，不冒称本轮重新完整核读论文。初次图标题/DiT横轴与工具TOPICS/E2E括号失败均保留；types-final.txt是失败记录，types-reviewed.txt是最终成功。

下一组六题按docs/batches/012.json连续推进clip、multimodal-fusion、vision-language-models、text-to-image、image-editing-models、controlnet，形成对比学习→融合/接口→条件生成/编辑/空间控制的独立问题。当前尚无012f研究/程序/正文；先锁原论文与作者代码，区分综述范围和选定最小实现，不重复已有CLIP相关提及或LDM文章计数。之后再video-generation、multimodal-alignment、generative-evaluation等。总目标仍缺429主题/858正文、200实质论文导读及配套深化/整版验收，不暂停、不缩减。

通用工具：check-draft-group.py、check-figure-group.mjs SETTINGS.json、record-integrated-group-checkpoint.py、check-static-object-keys.mjs、verify-publication-group.py。后续复用配置/共享来源，减少逐篇脚手架与全站重复检查。新对象键检查有3项回归，不覆盖动态计算键/spread；最终类型检查仍必需。render-generation-paths-examples.py --production可复算，输出不同需先保全。

已应用禁止重跑：assemble-article-drafts.py对本组现存稿、integrate-generation-path-figures.py、prepare-generation-path-publication.py、publish-generation-paths-012e.py。旧012d登记/手机段落、012bWGAN和KaTeX纠错保持原状。私有分支codex/radiance-fields，基线5fbf81b53d170254f4d11356df9323355c7e4a39，本轮核验main为fad58afb09ba8847588a919b6225f09f40b25bc9（旧交接892cf6c已过时），本轮未操作main。4323/PID21614目录和八条新旧路由200已核，不新增用户标签；4325独立验收结束。远端精确提交与CI另行核实，不将无触发运行说成成功。

---

以下保留历史阶段记录。

# 当前续做：012e六题十二篇草稿已检，继续计算图与出版

2026-09-20，单代理。生产保持565主题/1130篇、1352来源、488Python+1Prolog，第12批15/50。下一组classifier-free-guidance、latent-diffusion、diffusion-transformers、flow-matching、rectified-flow、consistency-models已有十二篇完整中英文written稿、41公式对、24解释习题对、15去重来源。52原型与76实际MDX检查通过，含全部66训练参数差分；12篇真实schema/MDX/KaTeX/文案及6份别名通过。当前checkpoint-012e-drafts.json、draft-validation-012e-reviewed.json绑定最终文件；未冻结/注册，不增加出版数。

下一步按六题共同完成24计算SVG：CFG固定时间分布倾斜；LDM丢失方差/缩放/注意力；DiT token成本/门控/真实读出训练；FM的CFM常数与插值误差；RF耦合成本/一步塌缩和reflow；CM边界/停止目标/Euler教师偏差。再一并做生产路径候选、重复TypeScript键检查、通过后冻结/出版/最终页面搜索验证。使用现有SVG和浏览器工具参数化复用，避免每题/小组复制同构检查器。用户强调更快连续写作及节省token，减少中间汇报和重复全站检查，保留必要事实/双语/计算验收。

通用新工具：assemble-article-drafts.py、check-draft-group.py、record-draft-group-checkpoint.py；本组配置唯一来源settings-012e.json，程序preflight-012e，正文drafts-012e。组装已执行，禁止覆盖修订稿。check-draft-group.py先加载全部真实MDX模块再导入独立测试，不退回原型；复用时传settings/drafts/programs/tests/report。新增extract-research-math.py只提取缓存HTML math alttext去重复，是阅读工具而非事实检查。

研究范围source-evidence-012e.md；缓存/private/tmp/aiwiki-generation-012e。CFG/Rectified PDF实看5/13页，其余四题读官方HTML方法。三个大PDF有界下载失败、Rectified仓库最初拼错404均保留；最终官方仓库gnobitab/RectifiedFlow根许可未确认。DiT/Flow Matching库CC BY-NC只读标题/开头，不复制执行；LDM/Consistency MIT全文读。Flow Matching库提交2026-01-05，不冒称2022原始实现。

数值与声明边界：CFG是固定时间精确密度，不保证整条引导采样边缘；LDM是总体PCA+精确高斯潜链，不是感知AE；DiT单头固定块仅训练16读出权重，第二通道零对照不是方差预测；FM34参数达最优后仍有约.00246时间插值误差；RF解析/加权LS不冒称神经训练，一步reflow精确只对本高斯构造；CM16参数的Euler教师也能近零损失却方差.2898，正epsilon目标为.37而非.36。全部保留真实局限。

原始失败：preflight-revisions-012e/initial-checks保存DiT通道排列修订与PCA浮点容差；draft-revisions-012e/consistency-inline-inequality保存MDX把tn<tn+1误识别为JSX的原稿。最终用reviewed报告，初始记录只作历史。前轮012d两个登记/排版纠错、012c及WGAN冻结记录不得覆盖。

本增量基线efce6121113366bc28d74916053d95caa7478ca4，private分支codex/radiance-fields；main892cf6c不动。生产未改，因此未重复全站构建或浏览器检查；复用4323及用户现有目录标签，不新增标签。全目标仍缺435已出版主题/870篇、200实质导读及配套深化/整版验收，保持active。

---

以下保留历史阶段记录。

# 当前续做：012d四题已出版，下一组六题连续写作

2026-09-20。DDPM、DDIM、分数匹配和分数SDE新增四题八篇，生产565主题/1130篇、1352来源、488Python+1Prolog，第12批15/50。39公式对、16解释习题对、10来源、16SVG；68正文+15图=83联合检查、91正式候选通过后冻结24payload。最终3930算法+37经典补充、60Vitest、146文件类型及2KaTeX守卫通过；最终1130索引、1200HTML/4422公式及4双语流程+2公式回归全部通过。最终publication-validation-012d.json与docs/research/012-diffusion-publication.md为入口，12张最终页面图已实看。

候选登记遗漏已有DDPM先修键，最终TypeScript发现重复；删除旧重复键，旧diffusion-models边仍在新超集，增加gaussian/elbo。声明纠错editorial/corrections/012d-ddpm-prerequisite-registration保留原TS为.ts.txt及两次类型失败；正文/冻结payload未改。候选原关系文件与最终只差该精确移除。另修正DDIM中文连续小数撑宽手机页面：仅正文段落CSS加overflow-wrap:anywhere，保留旧样式/失败图，最终重新构建/检查通过；见012d-numeric-prose-wrap。截图字节复用假设失败也已如实修订，最终8张代表图全部实看，采用checkpoint-012d-figures-reviewed而非旧观察。

下一批扩大为六题：classifier-free-guidance、latent-diffusion、diffusion-transformers、flow-matching、rectified-flow、consistency-models；按共享来源和先修成组核读/建模/连续写作，减少中间检查点和汇报，集中必要核验；复用参数化检查工具，避免每个小组重复生成同构工具。后续候选在冻结前检查TypeScript重复对象键，不能只依赖运行时对象值校验。用户新要求是加快正文写作并节省token，不降低事实/双语/实现标准。不要为了省token以资料卡或重复短文凑数。

已应用禁止重跑：compose-diffusion-drafts.py、clarify-ddim-zero-variance.py、insert-diffusion-figures.py、prepare-diffusion-publication-tools.py、publish-diffusion-012d.py、correct-diffusion-prerequisite-registration.py。render-diffusion-examples.py --production只能在同字节情况下复算。前轮StyleGAN/WGAN冻结与纠错不变。正式候选/private/tmp/aiwiki-012d-formal-candidate保留。

private分支codex/radiance-fields，本增量基线e24fe808193acaf74939e3e46ed3ace78725f05b；main892cf6c不改。单代理、正常复用4323/PID21614；用户只保留一个目录标签，不新增标签。全目标仍缺435题/870正文、200实质导读及配套深化/整版验收，保持active。

---

以下保留历史阶段记录。

# 当前续做：012d四题研究与原型已检，待完整双语正文

2026-09-20。生产仍561主题/1122篇、1342来源、484Python+1Prolog，第12批11/50。ddpm、ddim、score-matching、score-sde完成限定原论文/固定作者源码核读与四个原创原型；44项检查通过，含51个训练参数差分、独立概率/矩/似然/边界检查。未写012d正文、图或注册，不增加出版数。当前证据prototype-validation-012d.json、source-evidence-012d.md及preflight-012d/derivations.md，程序/stdout和真实检查日志均在repo。

下一步直接写四题八篇完整双语正文，每题至少两项已核读有效来源、四组解释习题；按生产六主锚点组织。实际MDX代码检查后再计算图、正式候选、通过后冻结与出版。区分DDPM条件均值/方差/ELBO权重，DDIM的η/累计alpha/有限步与条件噪声，score matching的空间梯度/配分函数/边界和DSM平滑目标，SDE负dt与正反向时钟及ODE的1/2系数。不要改标题复用通用diffusion样章。

代码细节：ddpm24步/48线性参数以Gaussian quadrature拟合人口MSE，非图像网络或随机数据集；DDIM另用exp(-5t)连续日程与解析去噪器，没有声称复用前文不同日程的参数。score_matching三参数quartic模型和双高斯合成分布，经典隐式目标可为负，DSM差值3.125与参数无关；uniform边界反例保留。score_sde使用精确Gaussian score隔离数值误差，RK4概率流/EM反向SDE与解析矩核对；不能冒充已经训练神经score或证明任意离散步长完全同分布。

来源缓存/private/tmp/aiwiki-diffusion-012d：DDPM v2(2020-12-16)、DDIM v4(2022-10-05，原首投2020)、Hyvarinen2005、Vincent2011期刊版。Score SDE v2 PDF未通过有界校验、OpenReview出现验证页，原失败记录保留；已改读同版本官方HTML方法与TeX公式，不声称看过其PDF。五页PDF实际查看；源码DDPM根许可未确认、DDIM MIT全文、SDE Apache头部范围如实记录，无上游执行/复制。正文应保留最优去噪器仍有有限步/方差误差等真实反例。

本阶段没有重建站点或新增用户标签。现有4323/PID21614状态在012c出版时已核，使用前再确认；private分支codex/radiance-fields，本阶段基线334cdd414bd804972c27f692576d3ecb491e288c，main892cf6c不改。旧012c/012b冻结与纠错继续保全，禁止重跑已应用的发布器。单代理，剩余439题/878篇和200实质导读、配套深化及整版验收，整体目标保持不变。

---

以下保留历史阶段记录。

# 当前续做：012c三题已出版，进入扩散与score方法

2026-09-20。当前561主题/1122篇、1342来源、484Python+1Prolog，第12批11/50。stylegan、normalizing-flows、realnvp正式新增三题六篇、23公式对、12习题对、9来源、12SVG。75正式候选通过才冻结18payload；最终3839算法+37经典补充=3876、60Vitest、144文件类型/2KaTeX守卫、1122索引、1192HTML/4344公式与3完整双语E2E34.9秒通过。最终证据publication-validation-012c.json、preservation-012c-publication.json、docs/research/012-style-flow-publication.md。

本组没有冻结后修改；保留图轴范围、手机标题和风格差值展示的前件与实际失败/通过报告。当前插图后稿与正式文章正文一致，checked元数据来自真实候选；旧drafts/figures检查点对应插图前哈希，不能当当前全文验收。stage-validation-012c.json对应/private/tmp/aiwiki-012c-formal-candidate。旧WGAN负斜率绝对值纠错保持原状，不能重跑旧生成器覆盖。

下一组按docs/batches/012.json推进ddpm、ddim、score-matching、score-sde，再classifier-free-guidance、latent-diffusion等。当前尚无012d研究/原型/正文，不把已有通用diffusion样章当作已核读这些具体原论文。先分别明确离散正向/反向链、非马尔可夫采样路径、score估计目标和连续SDE边界；锁定原论文版本与作者代码，做可独立求解的教学模型。实质200论文导读、配套深化和整版验收仍在目标内，不得删减。

已应用禁止重跑：compose-style-flow-drafts.py、insert-style-flow-figures.py、prepare-style-flow-publication-tools.py、publish-style-flow-012c.py。render-style-flow-examples.py可--production复算，同数据同图才复用，不同输出先保全。当前计算图全部来自实际MDX，无原型fallback；Real NVP泛化反例、StyleGAN监督拟合和StyleGAN3摘要范围必须保留。

private分支codex/radiance-fields；本次出版基线48ea7804e38a9a9de61ca1ecf055bbad057dc010，main892cf6c不改。复用4323/PID21614，目录与三题/旧LeCun HTTP200已核，无重启或用户新标签；4325静态验收结束。默认单代理，剩余439主题/878篇和200实质导读等；整版未完成。

---

以下保留历史阶段记录。

# 当前续做：012c六篇草稿已检，待计算图

2026-09-20。生产仍558主题/1116篇、1333来源，第12批8/50。stylegan、normalizing-flows、realnvp已完成六篇完整双语草稿、23公式对、12解释习题对、9去重限定来源；37原型与55实际MDX检查通过，六篇生产schema/MDX/KaTeX/文案和三份别名通过。当前checkpoint-012c-drafts.json绑定最终稿；未注册、冻结或出版。来源source-evidence-012c.md，逐节双语/质量记录source-evidence-012c-drafts.md，研究缓存/private/tmp/aiwiki-style-flow-012c。

下一步制作三题12张计算SVG（中英×桌面/手机）：流的伸缩/密度/双原像、Real NVP耦合/逆/训练与留出反例、StyleGAN的路由/截断与噪声/解调假设。用当前程序stdout，不能美化掉Real NVP留出NLL变差。先验证数值/几何、实际看响应式图，再插文重检、正式生产路径候选、通过后冻结和出版。现有55草稿检查不是正式验收。

程序独立原创：sinh二维参数解析MLE；四层20参数耦合手写反传；两层61参数一维风格生成器。83个参数差分通过。StyleGAN示例是监督合成信号拟合，无判别器，不是图像GAN复现；StyleGAN2只做独立解调算例，StyleGAN3仅读摘要。NVIDIA非商业许可仅按真实读取范围说明，无复制/执行上游代码。旧发现仓库404保留，nflows为后续维护者库，不能冒充原作者实现。

已应用禁止重跑：compose-style-flow-drafts.py。组装前SHA笔误/相关ID和后续六锚点对齐的前件保存在draft-revisions-012c；当前所有检查均指向修正后稿。before-anchor-alignment只改标题层级并增来源范围，没有改数学/代码。prototype-validation-012c.json仍匹配原型输入。源论文只缓存，不进入产品。

private分支codex/radiance-fields；本增量起点cd5a79e4556092b23a40f76020e5beb7a3740c85，main892cf6c不重试。正常复用4323和已有标签，本阶段未新开页面或重启服务；上次PID21614状态需要使用前再核。完整目标仍缺442题/884篇、200实质导读及配套深化，继续单代理，不把草稿增量计为整版完成。前轮WGAN纠错与KaTeX约束继续有效，见下方历史。

---

以下保留历史阶段记录。

# 当前续做：012b四题已出版，继续生成模型

2026-09-13。当前558主题/1116篇、1333来源、481Python+1Prolog，第12批8/50。vqvae/gans/gan-training/wgan正式新增四题八篇、28公式对/16习题对/8来源/16SVG。116正式候选通过后冻结24payload；最终3801算法、60Vitest、142文件类型/2KaTeX守卫、1116索引、1186HTML/4298公式通过。6E2E初次通过，WGAN措辞修正后完整双语流程另1次通过。最终证据publication-validation-012b.json、preservation-012b-corrected.json、docs/research/012-vqgan-publication.md。

WGAN冻结后纠错必须保留：负斜率-1.1对应的是绝对值超过1，两个生产句子及SVG标题已明确；冻稿/原测试/原sha未改。editorial/corrections/012b-wgan-slope-magnitude有原件、精确替换manifest与validation.json。当前test_wgan_ml_articles.py验证冻稿加该唯一替换；不能重跑旧准备器/发布器覆盖。质量记录与review指向当前文件，原review已存档。早期图/候选/检查点哈希只能按历史理解，最终corrected日志对应当前内容。

下一组按docs/batches/012.json继续stylegan、normalizing-flows、realnvp；随后再进入DDPM/DDIM与score方法。先做独立问题边界和源论文/作者GitHub固定版本核读，再原创可算模型、完整双语、计算图和正式候选。当前尚未开始012c的实际论文阅读，不把熟悉的模型名称当已核验。重复使用现有GAN/可逆变换先修，确认稳定ID与出版情况。剩余42个本批主题、200实质论文导读及配套深化不删减。

已应用禁止重跑：compose-vqgan-drafts.py、edit-vqgan-draft-anchors.py、insert-vqgan-figures.py、prepare-vqgan-publication-tools.py、publish-vqgan-012b.py、correct-wgan-slope-magnitude.py。render-vqgan-examples.py --production可复算当前结果，不同输出先保全。旧隔离候选/private/tmp/aiwiki-012b-formal-candidate及-reviewed保留，后者是冻结前版本，不等同纠错后生产全文。

继续private分支codex/radiance-fields，main892cf6c不重试。现复用4323/PID21614及已有标签（旧77224已确认新路由404后同端口重启；Astro启动器21611退出，实际监听21614已核实），4325独立静态验收已结束。单代理，完整目标保持1000题/2000篇；仍缺442题/884篇及200实质导读等，不能把当前增量当整版完成。

---

以下保留历史阶段记录。

# 当前续做：012b八篇草稿已检，待计算图

2026-09-13。生产554主题/1108篇、1325来源、477Python+1Prolog保持不变，第12批4/50。新组vqvae、gans、gan-training、wgan已有8篇完整双语草稿，28公式对、16解释习题对、8去重来源；实际MDX检查22+22+26+22=92通过，八篇schema/MDX/KaTeX/文案及四份别名通过。总检查点checkpoint-012b-drafts.json绑定最终文件；未冻结、未登记、未计入出版。

下一步直接做4题计算SVG及响应式版本：VQ码本/三路梯度与先验使用、最优D/JS与五参数GAN训练、二维轨迹/饱和/模式覆盖、一维运输/对偶/软罚/滞后gap。复用preflight-012b当前程序与stdout；先数值/几何、实际看图，再插八篇重检。之后正式生产路径候选通过才冻结、出版、完整构建与浏览器验收。不要只刷新哈希，更不能把92草稿检查当正式验收。

研究缓存/private/tmp/aiwiki-vqgan-012b；原GAN复用011o同SHA。source-evidence-012b.md记录限定方法段/五页实看/三个固定GitHub版本和许可，source-evidence-012b-drafts.md记录逐节双语对照。68原型检查包含7参数ST surrogate差分、5参数连续GAN、模式覆盖与有限抽样、独立运输/对偶。保留sigmoid补概率原始失败与修正、加模式诊断前版本、锚点原稿、检查点工具旧主题列表失败。源论文缓存不放入产品。

已应用禁止重跑：compose-vqgan-drafts.py、edit-vqgan-draft-anchors.py。当前所有新程序来自真正MDX代码，无原型fallback。组内文章链接在草稿集合解析；4题需共同进正式候选。正文四题不是已有主题复制；GAN训练覆盖模式坍塌而不仅是旋转。

private工作分支codex/radiance-fields；main保持892cf6c，不重试。复用现有4323及用户标签，不需因草稿启动新预览。全站KaTeX保持根与renderer同为0.16.47，旧回归仍有效。单代理，继续完成446主题/892篇、200实质论文导读及配套深化，不把当前草稿阶段当整版完成。

---

以下保留既有历史记录。

# 当前续做：012a四题已出版，下一组VQ-VAE与GAN

2026-09-13。当前554主题/1108篇、1325来源、477Python+1Prolog，批次012为4/50。pixelcnn、variational-autoencoders、elbo、reparameterization已正式出版；111候选通过后冻结24payload，42候选文件与合入由最终保全记录核对。103图文、3685算法、60Vitest，最终140文件类型/2版本回归、1108索引、1178HTML/4242公式、6E2E通过。以publication-validation-012a.json、preservation-012a-publication.json和docs/research/012-variational-publication.md为最终证据。

本轮额外修复全站KaTeX CSS版本错配：rehype实际0.16.47、原根CSS0.18.5，.base缺少样式造成平方指数手机断行。根依赖/锁已对齐0.16.47；npm check增加tests/katex-version.node.mjs，tests/e2e/math-style.spec.ts覆盖指数和16个新旧双语页。原依赖/截图/预期失败在katex-style-correction保留。正文、公式、代码、冻结稿未改。初始type/build/E2E日志只作历史，最终使用带corrected后缀日志；111正式测试也在修正后再次通过。不要把旧阶段依赖哈希与修正后包混称同一状态。

下一组按docs/batches/012.json推进vqvae、gans、gan-training、wgan；目前尚未建立本组新版来源清单、原型或正文。可复用011o对GAN论文v1的限定第2/3节阅读作为发现线索，不能称训练/收敛章节已核；VAE与重参数化先修已出版。先固定原论文与作者GitHub版本/许可，区分原GAN、训练稳定性、Wasserstein目标、权重裁切与梯度惩罚，再做独立算例和完整双语。其他46个批次主题不删减；200实质导读及配套深化仍待做。

已应用禁止重跑覆盖：compose-variational-drafts.py、insert-variational-figures.py、prepare-variational-publication-tools.py、publish-variational-012a.py。render-variational-examples.py可用--production复算，变图先保留原件。源稿/图/程序失误及空白patch审计完整保留；新纠错不要刷新旧审校哈希。

private分支codex/radiance-fields；main仍892cf6c，不重试。复用4323/PID77224及已有标签，E2E用空闲4325，单代理。之前自动编排在空白补丁审计失败后仍运行下一提交的问题已记录；今后依赖步骤必须检查exit_code后再继续。完整目标保持1000主题/2000正文，不能把本组验收当成整版完成。

---

以下为历史阶段记录。

# 012a当前续做：图文103项通过，待正式候选与出版

2026-09-13。当前生产550主题/1100篇，第12批0/50。四题八篇MDX已插入16张计算SVG；37公式对、16解释习题对、6去重来源。当前checkpoint-012a-integrated.json记录88正文+15插图=103项通过；8篇schema/MDX/文案通过，24独立图片浏览器组合通过，8张代表图实看。新每题报告是validation-integrated.json。旧drafts/figures检查点对应插图前文件，按历史看，不假装仍绑定当前MDX。

下一步直接准备正式测试和隔离候选，再实际通过后冻结/出版。可以参考prepare-generative-publication-tools.py、publish-generative-011o.py、validate-generative-stage.py，但本组是4题不是2题，37公式、6去重来源，测试类为PixelCNN/VAE/ELBO/Reparameterization，测试工具别名p/v/e/r需要指向实际生产MDX模块；保留共同finite-difference helper。不得盲目沿用011o数量或再执行已应用的旧发布器。

候选验证必须实际生产schema和正式导入路径，不可回退原型。生成正式测试后才能按真实结果确定候选总数，不能先填预计数量。冻结前无需刷新审校hash；出版后再完成check→build→静态链接/搜索→4题双语文章/流程浏览器检查，保全旧550题与所有Source/review。

已应用不要重跑覆盖：compose-variational-drafts.py、insert-variational-figures.py；后者有8个准确插入块的可逆patch。render-variational-examples.py拒绝静默覆盖不同SVG或数值快照；改图先保留旧版。VAE英文draw改estimate的小节标题及旧图/初始检查保存在figure-revisions-012a/estimate-label，数值未变。正文数据与标题标记都按source-evidence-012a-integrated.md记录。

正常复用4323/PID77224，cwd和HTTP200已核；Browser plugin不可用，现有Chrome/Playwright独立无头窗口做图检查，未修改用户标签。private分支codex/radiance-fields；main保持892cf6c且不重试，单代理。整版目标继续保持1000题/2000篇及200实质导读等，不以当前小组代替完整目标。

---

下面保留前一阶段历史。

# 012a当前续做：八篇正文已检，待计算图和正式候选

2026-09-13；当前生产550主题/1100篇，第12批0/50。四题pixelcnn、variational-autoencoders、elbo、reparameterization完整zh/en稿位于drafts-012a/；37公式对、16解释习题对、6限定来源，88项真实MDX代码/数学/结构检查及8篇生产schema/编译/文案通过。当前证据见checkpoint-012a-drafts.json与source-evidence-012a-drafts.md，原型及来源仍按前一检查点保全。

下一步直接制作四题计算SVG：依赖/盲区与训练、VAE后验/损失、ELBO界与差距、梯度方差与离散反例。复用已检程序输出；验证数值/几何并实际看响应式图后插文，再正式路径候选、冻结/登记、全站与双语页面验收。不要重跑compose-variational-drafts.py覆盖稿件。不要把阶段检查当正式验收或新增出版数。

初始检查器把NumPy内存对象直接比对JSON导致两项失败，现改为执行实际MDX并比较stdout JSON；未改数值/容差，原脚本和初始报告保留。所有正文/schema输入哈希仍匹配initial格式报告，四题测试新报告为validation-reviewed.json。正常复用这些证据，无输入变更不重跑全站。

继续private工作分支codex/radiance-fields，main保持892cf6c且不重试；复用4323与已有用户标签，默认单代理。完整目标继续，不将八篇草稿或后续首组出版当成整版完成。

---

以下保留上一阶段记录，按时间理解。

# 012a当前续做：四题研究与计算已完成，待正文

2026-09-13。当前生产550主题/1100篇，第12批仍0/50；新增的四个原型不计作正文。已读4份明确版本论文的方法段、2个固定GitHub实现片段，实际查看5页PDF；四原创程序64项检查通过。范围/许可/版本见source-evidence-012a.md，独立推导在preflight-012a/derivations.md，当前结果见prototype-validation-012a.json。

下一步直接写pixelcnn、variational-autoencoders、elbo、reparameterization八篇完整双语草稿，每题独立目标、至少两项实际支持论点的来源、解释习题与真实代码。复用preflight-012a当前程序及输出，核对生产先修ID；再做图、生产schema/MDX/文案和正式路径候选检查。未通过不得冻结或登记出版。不要把PixelCNN++当2016原始模型，也不要把VAE默认二节点精确积分写成随机SGVB，单次MC值不是逐次严格界。

保留initial-failure里的PixelCNN序列化原程序/堆栈、files-initial.json及manifest-correction.md；修正只涉及输出int类型/下载本地ID。下载资料仍在/private/tmp/aiwiki-variational-012a，仓库保存固定URL、SHA、方法定位和原创推导。原型检查不需要重建网站。继续private工作分支codex/radiance-fields，main保持892cf6c且不重试；复用4323及已有标签。单代理、批量研究，完成后继续200实质论文导读和全目标，不将当前里程碑视为整版完成。

---

以下保留启动时的历史状态，不表示当前仍未研究。

# 第12批：从生成基础进入图像与潜变量

2026-09-13。上一批011已完成50/50，generative-models/autoregressive-models正式验收通过；当前550主题/1100篇，准确数量见docs/coverage.json及pending-011/NEXT。这里仍只有发现线索，无012正文、原型或审校。

先读discovery-012a.md；首组按docs/batches/012.json选pixelcnn、variational-autoencoders、elbo、reparameterization。依赖现有自回归、最大似然、变分推断和梯度检查，具体稳定ID/已出版状态必须核对。先锁原论文版本并读取方法与条件，固定GitHub核心代码与许可，再原创程序/独立数学检查、四题完整双语、计算图和候选。

复用011o的CS236限定阅读与/private/tmp/aiwiki-generative-011o；原型和草稿输入不可覆盖。第12批共有50题，后续VQ-VAE、GAN/flow/diffusion、多模态与LLM基础见正式清单，不自行删减。首组完成不等于整版完成；200实质论文导读及配套深化仍待做。

继续private工作分支codex/radiance-fields，main892cf6c待原答复不重试。使用现有4323预览，E2E专用空闲端口；不新开用户标签或停止无关进程。当前默认单代理，按来源重叠集中研究与校验，保持原始证据。
