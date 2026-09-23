# 014j三题出版验收完成；第14批50/50

累计700题/1400正文、1541Sources、623Python+1Prolog。新增六篇、18公式对、12问答对、五新Source、12SVG；59正式候选后冻结18payload，33候选文件等于生产。6061算法、60Vitest、178类型文件、三双语E2E及9最终截图实看通过。见[验收](../../docs/research/014-dqn-publication.md)。

禁止重跑014j build/configure/materialize/assemble/revise/integrate/prepare/publish覆盖冻结稿。当前候选checkpoint-014j-integrated.json与stage-validation-014j.json，最终publication-validation-014j.json。初版literal失败的九文件/补丁保留，reviewed和integrated报告分别对应各自输入。图figure-inputs-014j-initial.json的MDX哈希为插图前，其余图/数据不变，当前正文由figure-insertion记录可逆插图。18图浏览器组合通过、六选定图直接查看；最终文章九截图另行实看。DQN八种子四失败保留，Lin仅摘要，全部为单AI自查。

基线7137aabfb402921e9b1d95a9f0efa108ee996b7d；旧生产/来源/冻结/恢复payload保全，六旧稿只有可逆插图。复用4323、最终静态4325；私有准确SHA与CI另核，空CI不是成功。

下一阶段见[第15批入口](../pending-015/NEXT.md)及[intake-015a](../pending-015/intake-015a.md)。尚缺300题/600正文、200实质导读及配套深化/整版验收，完整目标继续。默认单代理，任一已知额度窗口剩余≤20%保存并暂停，当前周余60%，另一窗口未返回。

---

# 014j六篇双语正文完成；接续12个计算SVG与出版

生产仍697题/1394正文，第14批47/50。dqn、experience-replay、target-networks六篇完整候选正文已写，18公式对、12解释问答对、三原程序、五个有范围的新Source候选。42实际MDX检查、真实schema、文案、MDX/KaTeX、literal AST、别名及额外精确算术通过。见[source-evidence-014j-drafts.md](source-evidence-014j-drafts.md)、[checkpoint-014j-drafts.json](checkpoint-014j-drafts.json)。单AI作者自查，仍written，未图/冻结/正式候选/出版。

下一步按正文核查末节制作12计算SVG，每题中英桌面/手机各一：DQN四状态价值与八种子四成四败；回放五次写入/物理与时间顺序/27批次重复；目标六步hard-used与hard-next时机/soft平均/实际网络目标变化。必须从实际MDX程序取数，标清教学规模，避免把规定的标量轨迹当学习曲线。完成数值/几何和实际浏览器检查后插图、重核集成稿、隔离候选、冻结出版与最终全站验收。

当前证据manuscripts-014j-reviewed.json、manuscript-checks-014j-reviewed/report.json、manuscript-math-014j-reviewed.json。initial42程序/结构通过，但literal未通过：裸集合花括号被识别为JS表达式；原九文件和补丁保存在draft-revisions-014j/literal-and-spacing，已改枚举文字并只整理英文词/数字间距。代码/公式/来源/metadata/数值与答案未改，原型checkpoint仍准确。不要重跑configure/build/materialize/assemble/revise/record覆盖现有稿件。通用check-manuscript-contracts.py可复用匹配SHA的算法报告，所有输出目录必须新建。

正文每题约四十余自然块，两语论证/例子/12答案逐节对照。保留DQN四失败种子，1/4096只用于固定全退出偏好的路径概率，不冒充精确失败解释。Lin1992仅摘要，不称全文；原论文梯度与方差印刷问题按独立推导处理。正式测试提取需保留row、Fraction、itertools、FrozenInstanceError及NumPy，普通模块导入须绑定真实MDX。

本轮基线fbf16a90ededd3e7ec1bab18d979151b43dec988，已核私有远端准确SHA、CI为空。旧生产/来源/冻结/恢复payload保全，NEXT仅前置，新备份SHA另核。无生产/UI变化，未重复全站构建/浏览器，复用4323。完整目标仍缺303题/606正文、200实质导读和配套深化/整版验收；默认单代理，任一已知额度窗口余量≤20%保存并暂停，最近周余61%，另一窗口未返回。

---

# 014j三题研究与程序预检完成；接续六篇双语正文

生产仍697题/1394正文、第14批47/50。本轮新增出版0；dqn、experience-replay、target-networks三题研究、契约及原创程序完成，30项数值/边界检查通过。见[source-evidence-014j.md](source-evidence-014j.md)、[prototype-review-014j.md](prototype-review-014j.md)、[checkpoint-014j-preflight.json](checkpoint-014j-preflight.json)。五个新Source候选：2013v1、2015方法、Farama2023、固定Spinning Up源码、仅Lin1992摘要；不能把后者称全文。单AI作者自查，无上游代码复用/执行、无Atari复现。

下一步按settings-014j写dqn、experience-replay、target-networks的en.body/zh.body.template，计划7/5/6共18公式对、每题四解释答案，六章节和@@PROGRAM@@。尚无正文，不计完整稿。network.py公共片段展开到dqn.py/target.py，replay.py为独立标准库；三程序和stdout已跑且绑定SHA，build/configure/record不得重跑覆盖。正式实际MDX测试需要保留辅助row函数、Fraction/itertools/FrozenInstanceError和模块绑定。

DQN是真实1-8-8-2非线性tanh网络，106参数全有限差分；3000步八种子只有0/5/6/7学到最优全右策略，另四个全退出，均值回报0.4645。保留失败，不改成全种子成功；探索不足的解释与普遍可靠性分开。环形缓存有/无放回、27批枚举、复制时钟、Polyak约定和终止NaN屏蔽均已测。程序细节/复杂度见原型核查。

原论文2013PDF3/5、2015PDF7源页实看；原文梯度符号/方差恒等式不照抄，按独立推导。2015目标每C更新与环境frame不同。Lin两个旧站404、出版方非PDF、作者存档TLS、AAAI403记录保留；只有出版方摘要可支持历史脉络。缓存/SHA在research-inputs-014j，不上传原论文图文。

本轮基线a36a97305bcce99f7b2d190e59ad0b05fc4df41d已核私有远端准确SHA、CI为空非成功；旧生产/来源/冻结/恢复payload保全，NEXT仅前置。新增增量备份和远端准确SHA另核。本阶段无生产/UI修改，不重复构建或浏览器；继续复用4323，已核HTTP200、监听PID21614。全目标仍缺303题/606正文、200实质导读及配套深化/整版验收。默认单代理；任一已知额度窗口剩余≤20%保存并暂停，最近周余62%，另一窗口未返回。

---

# 014i五题出版验收完成；接续014j最后三题

累计697题/1394正文、1536Sources、620Python+1Prolog，第14批47/50。新增十篇、32公式对、20问答对、四新Source、一精确复用、20SVG。92正式候选后冻结30payload，51候选文件等于生产。6002算法、60Vitest、177类型文件、五双语E2E和15最终文章截图实看通过。见[验收](../../docs/research/014-bandit-publication.md)。

禁止重跑014i configure/build/materialize/assemble/integrate/prepare/publish覆盖冻结稿。当前候选checkpoint-014i-integrated.json与stage-validation-014i.json，最终publication-validation-014i.json。旧书Source对象保持原样，新review带sourceLocators新范围；2020v3不能当2018版本字节，Silver错式以Auer原文为准。单AI自查，没有上游代码或原基准复现，冻结后正文未修改。

图当前输入figure-inputs-014i-final.json、数值figure-tests-014i-final.txt、浏览器figure-evidence-014i（来自final缓存）。initial/reviewed记录保留历史失败/旧版本；七张最终选定图直接重看，三张中文图实际字节相同于已看reviewed图。不要按SVG没变就猜PNG相同。箭头删除、AST读取模型、浮点断言、手机标题、实验说明与中文卡片的修订均在figure-revisions-014i。旧原型contextual.stdout.txt仍是0.55旧初版，当前stdout.json及冻结输出已为0.60。

基线69b367396a85691b36517dd19e44adb9c23f9456；旧生产/来源/冻结/恢复payload保全，十个既有MDX草稿只可逆插图。复用4323，最终静态4325；私有远端准确SHA与CI另核，空CI不是通过。

下一组[intake-014j.md](intake-014j.md)：dqn、experience-replay、target-networks，仅规划，未新研究/程序/正文。总目标尚缺303题/606正文、200实质导读和配套深化/整版验收。默认单代理，完整目标继续。任一已知额度窗口剩余≤20%时保存并暂停，最近周余66%，五小时未返回。

---

# 014i十篇双语正文完成；接续20个计算SVG与出版

生产仍692题/1384正文，第14批42/50。探索与利用、多臂老虎机、UCB、汤普森采样、上下文老虎机五题十篇完整候选已写，32公式对、20解释问答对、五独立程序。70实际MDX检查、生产schema、文案、MDX/KaTeX、literal AST、别名及额外精确算术通过。见[source-evidence-014i-drafts.md](source-evidence-014i-drafts.md)、[checkpoint-014i-drafts.json](checkpoint-014i-drafts.json)。单AI作者自查，仍written，未图/冻结/正式候选/出版。

下一步每题四张中英桌面/手机SVG，按正文自查末节设计：探索概率/四速度均值与SE；反馈与1.15−0.95=0.20；UCB均值+半径/时钟/理论界；TS参数分布与2/3概率；context表/0.60基线/均匀与非均匀replay。图须从实际MDX取数、正确绑定浏览器输入SHA、逐张实看，再可逆插图、集成复核、隔离正式候选、冻结出版和最终页面验收。不要继承014g初版缓存误归档脚本。

drafts-014i各题已有en.body、zh.body.template、zh.body、en/zh.mdx、metadata.json；materialize/assemble已执行，不可重跑覆盖。初次自动检查全部通过，实质复核后把UCB臂内i.i.d./跨臂独立写清，原五文件在draft-revisions-014i/iid-assumption。当前报告为reviewed，initial只证明历史输入。五程序、50原测试、settings与研究来源均同基线；额外数学脚本用Fraction、多项式积分/伴随矩阵核新手算，不计入70，也不冒充定理证明。

正式测试按settings提取五类各10项，需math/random/statistics/Fraction/NumPy；模块替换仅AST Name。当前check-draft-group已用实际MDX绑定ordinary imports。每题四PublicationChecks是草稿层，正式类的六项另算；以实际生成数为准。旧书Source对象原样复用，新sourceLocators仍需进入出版review。Source只有实际范围，未复现原论文基准或读完整教材。

本轮基线6421486a5793fc20b54a12a547b4365002a52676已核私有远端准确SHA、CI为空；本轮保全所有旧生产/来源/冻结/恢复payload，NEXT仅前置，新备份另核。没有生产/UI变化，未重复全站构建/浏览器，复用4323。总目标仍缺308题/616正文、200实质导读及配套深化/整版验收。默认单代理；任一已知额度窗口剩余≤20%保存并暂停，最近周余68%，五小时未返回，完整目标继续。

---

# 014i探索与老虎机五题研究/程序已核；接续十篇正文

生产仍692题/1384正文、1532Sources、615Python+1Prolog，第14批42/50。本轮新增出版0；完成exploration-exploitation、multi-armed-bandits、ucb、thompson-sampling、contextual-bandits五题研究、契约及五个原创程序。50项独立算术/反馈/边界检查通过；32公式对为写作计划，未写正文。见[source-evidence-014i.md](source-evidence-014i.md)、[settings-014i.json](settings-014i.json)、[checkpoint-014i-preflight.json](checkpoint-014i-preflight.json)。

下一步按settings顺序在drafts-014i/<topic>写en.body和zh.body.template；六章节锚点、@@PROGRAM@@、每题四解释答案，公式计划6/6/7/6/7。五程序和当前stdout.json在preflight-014i，普通imports可由check-draft-group预载实际MDX；正式提取类需math/random/statistics/Fraction/NumPy依赖。程序绑定module名仅替换AST Name，不能改字符串。contextual依赖NumPy；其余四程序标准库。已有素材仅研究/程序，不建立空壳页面。

实际核读四新Source：Auer2002 PDF1—3/8—9核心证明，Russo明确2020v3 PDF1/13—16（2017初稿/2018期刊另记），Silver2015讲义限定页码，Li2010§2.1/3.1/4。旧rl-draft-2015对象精确复用，新页码写入settings.sourceLocators，出版review也须保留。三张源页实看：Auer3、Li4、Silver20；Silver20遗憾公式错误用gap而非倒数，以Auer定理1为准。旧书历史“不存在实用UCB”不能当当前结论；TS先验不保证普遍最优；不把调参alpha写成任意自适应过程的置信保证。GitHub仅作者项目固定f28d3bbe的README/许可证，未读/执行/复制源码。

初检50项失败一项：replay误收float动作0.0，现显式整数校验。手算同时发现情境实验固定动作基线应0.60而非0.55，两个情境oracle0.85。补了测试与demo字段绑定；原模板/程序/测试/stdout在prototype-revisions-014i，tests-initial保留，当前tests-reviewed与stdout.json有效。contextual.stdout.txt是旧初版，contextual.reviewed.stdout.txt和contextual.stdout.json是修订后；不能盲取初版。旧/新其余结果完全相同。build/configure/record均已执行，禁止重跑覆盖。

实验约定：三个普通臂均值0.25/0.45/0.70，动作与逐臂奖励随机流分开。epsilon/UCB/TS的800步、30种子仅教学比较，不形成算法排名定理。UCB使用已完成总拉取数，先每臂一次；界有逆gap，不是路径证书。TS Beta(2,1)胜Uniform的概率2/3，与20000参数抽样比较。LinUCB二维one-hot情境，12×2000训练；冻结策略另用新均匀日志30种子、每次固定接受400条，有限流不足直接报错。非均匀匹配反例0.81≠0.85。未实现hybrid、IPS或Yahoo基准，不拿摘要12.5%当复现。

本轮基线fe1161fca578789957e3cf34e801832cb34e4bef，上一轮已核私有远端准确SHA、CI为空。本轮所有旧生产/冻结/来源/恢复文件保全，NEXT仅前置。无生产/UI修改，未重复全站构建或浏览器，继续复用4323。新备份SHA另核。剩余三题DQN/经验回放/目标网络接014j（原014i八题规划保留）；总目标仍缺308题/616正文、200实质导读和配套深化/整版验收。

默认单代理，完整目标继续。任一已知账户窗口剩余≤20%保存并暂停；最近周余69%，五小时未返回。不要在本阶段标记整版或主题已完成。

---

# 014h六题出版验收完成；接续014i剩余八题

累计692题/1384正文、1532Sources、615Python+1Prolog，第14批42/50。新增十二篇、37公式对、24问答对、四新Source、一精确复用、24SVG；99正式候选后冻结36payload，60候选文件等于生产。5910算法、60Vitest、176类型文件、六双语E2E及18最终截图实看通过。见[验收](../../docs/research/014-mc-td-publication.md)。

禁止重跑014h configure/materialize/assemble/integrate/prepare/publish覆盖冻结稿。当前候选checkpoint-014h-integrated.json与stage-validation-014h.json；最终publication-validation-014h.json。旧rl-draft-2015对象保持原样，新review含本次页范围。三项math_claims已独立纳入正式99；六实际MDX程序、图12与数学3有重叠计数，不当独立研究结论。单AI自查，上游未复制/执行，冻结后正文未修改。

本轮纠正014g独立图证据误归档：旧脚本错误指向initial且自比。正确包figure-evidence-014g-corrected、figure-evidence-correction-014g.json及研究纠错文档保留12张重看证据。旧正文/SVG及最终文章验收均未改变，旧错误记录保全。初次纠错器误判9张相同，未写结果即断言拒绝；原件/原因保留，后来全部12张实看，实际仅2张PNG相同。

基线e42501562ad4daa5e60f8ab17da461b892a42bc3；旧生产、来源、冻结、恢复payload保全，十二旧草稿只可逆插图。复用4323，最终静态4325。私有远端与准确SHA CI另核，空CI不是成功。

下一组[intake-014i.md](intake-014i.md)：exploration-exploitation、multi-armed-bandits、ucb、thompson-sampling、contextual-bandits、dqn、experience-replay、target-networks。当前仅规划，未新研究/程序/正文。还缺308题/616正文、200实质导读与配套深化/整版验收。默认单代理，完整目标继续；任一已知账户窗口余量≤20%保存并暂停，最近周余71%，五小时未知。

---

# 014h十二篇双语正文已写；接续计算图与出版

生产仍686题/1372正文、1528Sources，第14批36/50。六题十二篇完整候选已写，37公式对、24解释问答对、六独立标准库程序。72实际MDX检查加3项新增数学主张检查、真实schema、文案、MDX/KaTeX、literal及别名全部通过。见[逐题自查](source-evidence-014h-drafts.md)、[当前文件证据](checkpoint-014h-drafts.json)。单AI作者自查，review仍written，未图/冻结/正式候选/出版。

下一步做24个中英桌面/手机计算SVG，从实际MDX取数：MC首次/每次的访问与均值；TD两回合传播及截断；SARSA采样动作目标与行为价值；n步固定目标/可用时刻；两种迹的重复访问差异；lambda权重及离线/在线对照。具体范围见自查末节。图数值/几何和真实浏览器检查后可逆插入，再实际MDX重核、隔离候选、冻结、全站与最终页面验收。

drafts-014h/<topic>已有en.body、zh.body.template、zh.body、en/zh.mdx、metadata.json，materialize/assemble均已执行，不得重跑覆盖。首轮通过后明确SARSA折扣/epsilon范围、n为正整数，并改善中文措辞；两题各五原稿在draft-revisions-014h，当前报告均为reviewed。settings、六程序、stdout及原48测试与基线逐字节一致。新增test_math_claims.py以Fraction独立核目标方差、偏差恒等式及24种n步路径枚举条件，不是新增程序复现或收敛证明。

正式测试仍需close、invalid_sequences、weighted_returns辅助函数及math/random/Fraction；模块替换按AST Name。另将test_math_claims.py的3项检查纳入正式候选并绑定依赖，别漏掉它们。普通imports已经正确绑定实际MDX。旧书Source对象精确复用，新sourceLocators必须进入新review。来源阅读未因自推数学而扩大；未实现true-online算法，未复制教材例子或上游代码。

基线5ad647b38da84f41446cbc459ff8819ec9c29e9c，已核私有远端准确SHA、CI为空；当前增量备份另核。所有旧文件/冻结/来源/恢复payload保全，NEXT仅前置。只有候选正文及研究，不改生产/UI，未重复全站构建或浏览器，继续复用4323。完整目标仍缺314题/628正文、200实质导读与配套深化/整版验收。默认单代理，保持active；任一已知账户窗口余量≤20%保存并暂停，五小时仍未知，最新周余以工具为准。

---

# 014h六题研究与程序预检完成；接续12篇双语正文

生产仍686题/1372正文、1528Sources、609Python+1Prolog，第14批36/50。本轮出版新增0；MC、TD(0)、SARSA、n步回报、资格迹、TD(lambda)六题已完成研究与契约，六个独立标准库程序、48原型测试通过。见[研究](source-evidence-014h.md)、[设置](settings-014h.json)、[当前输入证据](checkpoint-014h-preflight.json)。四新Source候选、一精确复用，尚未登记生产。

核读旧书的新页范围、Silver2015两讲、Sutton1988前两页、true-online2014前三页；四张源页实看。书PDF183式7.1有真实漏项，不传播排版错；Silver偏差/方差概括不当无条件定理。普通在线与冻结价值离线等价有反例，未实现或审计true-online后文算法/证明。GitHub仅复用截点前固定README并扩读相关目录，未执行/复制上游。

preflight-014h下六程序及stdout完整，program-templates-014h保存原创片段。n_step初版重复验证全轨迹，修为入口一次验证，原件在prototype-revisions-014h/n-step-validation，输出字节相同。当前48测试有分数枚举、访问顺序、行为动作沿用、更新可用时刻、重复访问迹与30随机轨迹离线等价。first/every示例回合与固定训练策略数据分开讲；demo保存轨迹/逐步表的空间须计入正文。所有程序普通imports可供通用actualMDX检查绑定；正式提取须保留close、invalid_sequences、weighted_returns、math/random/Fraction，按AST Name替换模块别误改字典键。

下一步按settings顺序写en.body、zh.body.template：monte-carlo-rl、temporal-difference、sarsa、n-step-returns、eligibility-traces、td-lambda。六章节、@@PROGRAM@@、每题四解释答案；计划公式6/6/6/6/6/7共37对。尚无正文，目录/契约不计成稿。不要重跑build或旧014g生成器覆盖修订。稿件完成后实际MDX/schema/文案/MDX/KaTeX/literal/别名，再做24图、视觉、正式候选、冻结及全站验收。旧书sourceLocators应进入新review。

本轮基线c2ef1ac9b2e8544ba837d535f4fd512125a77305，已核为私有远端准确SHA，CI为空。所有旧文件/冻结/来源/恢复payload保全，NEXT仅前置；当前增量备份SHA另核。无生产/UI变更，未重复构建或浏览器，继续复用4323。完整目标仍缺314题/628正文、200实质导读与配套深化/整版验收。默认单代理，目标保持active；任一已知账户窗口余量≤20%保存并暂停，最近周余74%，五小时未返回。

---

# 014g六题出版验收完成；接续MC/TD六题

累计686题/1372正文、1528Sources、609Python+1Prolog，第14批36/50。新增十二篇、38公式对、24问答对、三新Source、一精确复用、24SVG；96正式候选后冻结36payload，60候选文件等于生产。5811算法、60Vitest、175类型文件、六双语E2E及18最终截图实看通过。见[验收](../../docs/research/014-rl-foundations-publication.md)。

禁止重跑014g configure/materialize/assemble/integrate/prepare/publish覆盖冻结稿。当前候选为checkpoint-014g-integrated.json和stage-validation-014g.json；最终证据publication-validation-014g.json。图初版已保留，当前为reviewed。旧书Source对象原样复用，新增review必须保留2026-09-23新页范围；不是2018终稿全书审查。上游代码未复制/执行，单AI自查。冻结后无正文修改。

基线20c363f237dd711e2afe6a60dc61680beb228cd7；旧生产、来源、冻结与恢复payload保全，十二旧草稿仅可逆插图。4323原预览复用，最终静态4325。私有远端与准确SHA的CI另核，不把空CI视为成功。

下一组[intake-014h.md](intake-014h.md)：monte-carlo-rl、temporal-difference、sarsa、n-step-returns、eligibility-traces、td-lambda；只有问题规划，未新研究/程序/正文。仍缺314题/628正文、200实质导读及配套深化/整版验收。目标继续，默认单代理；任一已知账户窗口余量≤20%保存并暂停，最近周余75%，五小时未知。

---

# 014g十二篇双语正文完成；接续计算图与出版

生产仍680题/1360正文、1525Sources，第14批30/50。六题完整中英文候选正文已写，38公式对、24解释问答对、六原程序、三新Source候选和一精确复用Source。72实际MDX检查、真实schema、文案规则、MDX/KaTeX、literal与别名全部通过。见[正文核查](source-evidence-014g-drafts.md)、[当前文件证据](checkpoint-014g-drafts.json)。单AI自查，review仍written，未图/冻结/正式候选/出版。

下一步制作24个中英桌面/手机计算SVG，从实际MDX程序取数：交互训练均值与独立评估/模型参照；回报平移反转与势边界；v/q与含终止的占据、两种混合；固定策略两更新顺序的残差/实际误差；PI三策略链及同分容差；VI早期同策略但值未收敛与折扣对照。具体设计与限制见正文核查末节。完成数值/几何及实际浏览器检查后可逆插图，再重核图文、隔离候选、冻结/出版、全站和最终页面。

稿件在drafts-014g/<topic>，均已有en.body、zh.body.template、zh.body、en/zh.mdx和metadata.json。materialize/assemble已经执行，不得重跑覆盖。48原算法检查普通导入已经正确绑定实际MDX，不需复制测试；正式测试提取仍须带rational_value、check_model_validation及itertools/random/Fraction/NumPy依赖。settings.sourceLocators必须进入正式review，保留旧书新阅读位置。

两语修订了interaction复杂度：训练当前轨迹与demo全测试轨迹的O(N_test H)分开。RL locator补充已读PDF84；原设置、配置脚本和两语初稿保存在draft-revisions-014g/scope-and-memory。记录器曾误认schema的path字段为file，在任何checkpoint写入前报错，原脚本/错误另保全。当前证据为reviewed和checkpoint-014g-drafts，初始/preflight只证明各自历史输入，不能刷新旧SHA。程序/原stdout/48测试及全部旧生产/冻结数据未改。

本阶段基线a1d6d6ec098511d06cb84fdcb29d8f5b37f5b588；仅两个旧契约文件有明确locator补丁，其他旧文件保全，NEXT仅前置。已有4323预览未改、不增标签；这阶段无生产/UI变更，未重复全站构建/浏览器。私有新提交和准确SHA CI另核。完整目标仍缺320题/640正文、200实质导读与配套深化/整版验收。

默认单代理；任一已知账户窗口余量≤20%保存并暂停goal，最近周余77%，五小时未返回。继续完整目标，不以本阶段自查当作整版完成。

---

# 014g六题研究与程序预检完成；接续12篇双语正文

生产仍680题/1360正文、1525Sources、603Python+1Prolog，第14批30/50。本轮出版新增0；完成reinforcement-learning、rewards-returns、policies-values、policy-evaluation、policy-iteration、value-iteration六题研究、契约与六个原创程序，48项原型测试通过。见[研究](source-evidence-014g.md)、[契约](settings-014g.json)、[预检](checkpoint-014g-preflight.json)。

主来源为已有rl-draft-2015的2014—2015工作稿，3新Source候选为1996综述、MIT2015折扣DP、Ng1999势函数塑形；1旧Source对象精确复用。作者2018站证书失败与TAMU404保留，不称为读过2018完成版。每题settings.sourceLocators记录旧书此次实际页范围，正式出版须写入新review，不能只复用旧通用note。Ng提取乱码，实际看1/3/4页；书111与MIT175公式/算法页实看。三GitHub仅已记录README/许可范围，未复制/执行上游。

六程序在preflight-014g，四DP文件由program-templates-014g原创片段展开，但均可独立运行。共享3状态2动作环境；交互候选搜索不是完整Q-learning；变长回合常数平移能改偏好；占据分布含终止后零奖励吸收续接；固定策略评估同步92/原地63扫描；PI需两次改进，近同分容差只给残差界；VI88扫描，第2/3次动作已同但值未收敛。分数消元、独立分布累计、逐扫描证书和预算失败均测试。全部stdout已经保存，不要覆盖预检输入/哈希。

下一步按settings顺序在drafts-014g/<topic>写en.body、zh.body.template，六章节锚点、@@PROGRAM@@、各四解释答案，计划38数学块：5/7/7/6/6/7。正文未写，目录/契约不计正文。用通用materialize-paired-equations.py、assemble-article-drafts.py、check-draft-group.py参数接口，先看用法再执行。普通imports将绑定预加载的实际MDX模块；正式测试生成必须另带rational_value、check_model_validation辅助函数及itertools/random/Fraction/NumPy导入。改契约/程序需保全旧版本并按改变重检。

尚需12正文、双语论证/答案、真实MDX检查、24计算SVG及实际浏览器核对、候选隔离/冻结/出版、全站与页面验证。当前没有生产/UI改动，未重跑构建或浏览器；沿用4323。完整目标仍缺320题/640正文、200实质导读及配套深化/整版验收。

基线9d8697ceeac44efc2910d9e14261b80a31348eb7已是私有远端准确SHA，CI为空非通过。当前增量备份及新SHA另核。任一已知账户窗口剩余≤20%保存并暂停；最近周余79%，五小时未返回。默认单代理，目标继续有效。

---

# 014f两题验收完成；接续强化学习基础六题

累计680题/1360正文、1525Sources、603Python+1Prolog，第14批30/50。两题四篇、11公式对、8问答对、5新来源、8SVG。40正式候选通过后冻结12payload，24候选文件等于生产；5715算法、60Vitest、174类型文件、两双语E2E通过，六张最终页面图实看。见[出版验收](../../docs/research/014-retrieval-evaluation-publication.md)。

禁止重跑014f configure/materialize/assemble/integrate/prepare/publish覆盖冻结稿。目录ID与未出版链接、图标题回退溢出/中文句号孤行的修订均保留；当前图为accepted，前面initial/reviewed/final是历史输入。当前候选证据checkpoint-014f-integrated.json和stage-validation-014f.json；冻结后正文未改。RN是研究简报，TREC2024题名年不当出版年；GitHub许可差异只读，无复制/执行。所有检查为单AI自查，非独立人工。

基线a1bc2abf95aeee229d699ca408064ccfe0ddb41b，所有旧生产/来源/冻结/恢复payload保全；这组草稿为本轮新建，不与旧baseline稿比。复用4323、静态4325。私有远端/准确SHA CI另查。下一组[intake-014g.md](intake-014g.md)：reinforcement-learning、rewards-returns、policies-values、policy-evaluation、policy-iteration、value-iteration，只规划，未新核资料/写作。完整目标仍缺320题/640正文、200实质导读和配套深化/整版验收。

用户停止线持续有效：任一已知账户窗口余量≤20%保存并暂停goal；最近周余81%，五小时未返回。默认单代理；保持原目标，不在小里程碑标记完成。

---

# 014e六题验收完成；接续检索指标与标注

累计678题/1356正文、1520Sources、601Python+1Prolog，第14批28/50。本组六题十二篇、37公式对、24问答对、8新来源、24SVG。91正式候选后冻结36payload，60候选文件等于生产；5675算法、60Vitest、173类型文件、六双语E2E通过，18最终页面截图实看。旧正文/来源/冻结和恢复payload保全，12已有草稿只可逆插图，契约/元数据只追加具体目标。见[出版验收](../../docs/research/014-knowledge-graphs-publication.md)。

禁止重跑014e configure/materialize/assemble/prepare/integrate/publish覆盖已冻结版本。别名重复、数字空格、TransE箭头方向，以及初次stage缺学习目标的原件与失败日志均保全。当前候选证据是checkpoint-014e-integrated-objectives.json和stage-validation-014e.json；早期preflight/drafts/figures/integrated的设置/元数据哈希只证明历史输入。最终六目标均有两条可检验能力。没有冻结后正文修改；所有研究仅实际页/节，Semantics只缓存、上游代码未执行/复制。

基线8ddc43efe25a31a31bc8a8284061de8c204ff6fb。已用原4323预览核13条路由，最终静态4325；私有远端与准确提交CI另查。下一组[intake-014f.md](intake-014f.md)：retrieval-metrics、search-relevance-judgments，只做问题规划，未核新资料或写作。仍缺322题/644正文、200实质导读及配套深化/整版验收。

用户额度停止线有效：任一已知账户窗口余量≤20%保存并暂停goal。最近周余85%，五小时未返回。默认单代理，继续完整目标，不把阶段验收当成整版完成。

---

# 014e十二篇双语正文已核查；接续计算图与出版

2026-09-23，当前工作起点`0be2440a270294a58de9f0ff1b7a49c6e6664a55`。六题十二篇完整候选正文已写，37公式对、24解释问答对、六原创程序、八项新Source候选。实际MDX65项、生产schema、文案规则、严格MDX/KaTeX、literal表达式及六份别名检查通过。见[正文核查](source-evidence-014e-drafts.md)、[当前检查输入](checkpoint-014e-drafts.json)。单AI作者自查，非独立人工审校；review仍written，未冻结/出版，生产仍672题/1344正文、1512Sources，第14批22/50。

下一步按`settings-014e.json`顺序从实际demo生成24个中英桌面/手机SVG：图谱事实/来源及证据路径；RDF集合/连接/投影计数；EL三上下文得分与拒绝/候选失败；补全同分数下原始/过滤排名及并列规约；TransE训练损失/单位实体/双尾三角界；DistMult/ComplEx方向分数与ln2下界。图形按题定表达方式、分清单位，不把代码或长免责声明塞进图里。完成数值/几何测试与12图实看、36响应式组合后，再合入正文并按正式路径隔离验证、冻结、出版、全站检查。没有图文/浏览器/最终出版证据前不得计入已完成数量。

正文位于`drafts-014e/<topic>/{en.body,zh.body.template,zh.body,en.mdx,zh.mdx,metadata.json}`。`materialize`只复制37数学块，完整中文另写；`assemble`注入六程序。两者已经运行，不能重跑覆盖。`test_knowledge_graphs_mdx.py`保留原41算法测试，只改为强制读取预加载MDX模块，无原型回退。当前65项=41算法+24正文检查，不和原型/初稿结果相加。

已保全的修订：初始TransE别名transe/TransE在lowercase规则下重复，改为TransE/平移嵌入模型，旧契约在`contract-revisions-014e/initial/`；原预检checkpoint只证明旧契约，不是当前契约SHA，禁止刷新。五篇英文的明确数字空格编辑保留en.body/en.mdx原件于`draft-revisions-014e/spacing/`，公式、程序、中文和论点不变；最终重检报告均带reviewed。六程序、stdout和原41测试自预检一字未改。

完整目标仍缺328题/656正文、200实质导读、配套深化与整版验收。上轮私有备份已核远端准确SHA，CI为空不代表通过。当前只有新增草稿和审校材料，无共享UI或生产页改动，未重复全站构建/浏览器。继续复用4323；用户任一已知Codex账户窗口余量≤20%时保存并暂停，最近已知周余87%、五小时未返回。默认单代理。

---

# 014e六题研究与程序预检完成；接续12篇双语正文

2026-09-23，基线`12e8c10a8753936b8ac561022a4f42c190fe11be`。本轮新增出版数为0，仍672题/1344正文、1512Sources、595Python+1Prolog，第14批22/50。上轮014d已推送该私有远端准确SHA，CI查询为空，不代表CI通过。完整目标仍缺328题/656正文、200实质论文导读、配套深化与整版验收。

014e六题：knowledge-graphs、rdf-sparql、entity-linking、knowledge-graph-completion、transe、knowledge-graph-embeddings。已有[候选契约](settings-014e.json)、[研究记录](source-evidence-014e.md)、[预检证据](checkpoint-014e-preflight.json)；8项实际范围明确的新Source候选、6原创程序、41原型测试通过。原始stdout在`preflight-014e/`。候选来源未登记生产，无正文/图/冻结/出版。三页论文公式实看，六论文/三W3C页缓存，Semantics仅缓存未核正文；四GitHub固定截点README/许可开头只读，ComplEx上游有非商业限制，不复制代码。

程序：graph保留事实/来源断言和两跳证据；rdf为显式项/BGP连接及投影核心，无文本解析/FILTER/OPTIONAL；linking为别名+TF-IDF，给定提及、英文分词、拒绝不是NIL证明；completion两跳+尾频次手工基线，用训练图评分、已知正例仅过滤评估；transe真实L2范数间隔训练，30全损坏配对、单位实体，训练loss0.597861→0；embeddings训练DistMult与ComplEx，前者对称方向反例loss≥ln2，后者合成训练数据loss0.008617，实参数8/16。41测试有独立笛卡尔连接、手算、三模型全梯度有限差分、自环、原生复数对照、边界与极端输入。

下一步直接在`drafts-014e/<topic>/`写完整`en.body`及`zh.body.template`；`@@PROGRAM@@`供通用assemble注入。候选公式数量为5/6/6/6/7/7，尚未写作，若实质论证需要调整可在未冻结阶段记录修改。先完成论点、原理/推导、复杂度、例子、运行说明、局限、四类问答和逐段引用，两语完整对应；再用`materialize-paired-equations.py`与`assemble-article-drafts.py`的参数接口，先读脚本，禁止覆盖。正式质量流程仍需实际MDX执行/结构/文案/渲染、原创图、候选隔离演练、保全与全站验收，不能把41原型检查冒称正文已通过。

`configure-knowledge-graph-drafts.py`及`record-knowledge-graph-preflight.py`已运行，拒绝重复输出；现有程序/契约如需修正，保留当前证据并写新检查记录，勿静默刷新旧SHA。旧014d及此前冻结禁止生成器覆盖。仅当前研究/程序增量，无共享UI或构建输入改动，因此未重跑全站构建/浏览器。预览继续沿用4323，不新增标签。

用户停止线仍有效：任一已知Codex账户窗口剩余≤20%时，保存续做并暂停goal。最近查询周余88%，五小时未返回；默认单代理。下一批次与原始目标不缩减。

---

# 014d五题验收完成；接续知识图谱六题

累计672主题/1344正文、1512Sources、595Python+1Prolog，第14批22/50。五题十篇、31公式对、20答案对、7新来源另3精确复用、20SVG。41原型/61实际MDX/10图/71联合/81正式候选通过，30冻结payload、51候选与生产一致；5584算法、60Vitest、172类型文件、五双语E2E通过。15最终页面图和10独立图实际查看，30响应式组合通过。见[验收](../../docs/research/014-recommendation-advanced-publication.md)。

禁止重跑014d configure/materialize/assemble/integrate/prepare/publish覆盖冻结。cold输出np.int64失败及修复、合图证据文件名错误/空checkpoint/过早报告均保全；后者停止于任何MDX修改前，修正后重做，不能把旧报告冒充最终图文通过。无冻结后正文改动。来源仅实际页/段，MMR采用TIPSTER清晰权重，ILS平均是明示变体；RankNet旧Source精确复用并另记新增核读，不冒称全文/上游执行/论文基准。

基线0a7e9f902d0fda71aa6332aa6a54714f56e38522，旧内容/来源/恢复payload保全。复用4323，最终静态4325；私有远端与CI另核准确提交。下一组[intake-014e.md](intake-014e.md)：knowledge-graphs、rdf-sparql、entity-linking、knowledge-graph-completion、transe、knowledge-graph-embeddings，目前只有问题规划。仍缺328题/656正文、200实质导读与配套深化。

额度停止线：任一已知Codex账户窗口余量≤20%保存并暂停goal。2026-09-23最近已知周余89%，五小时未返回。默认单代理，批量研究写作与集中检查；节省token不省掉核验。

---

# 014c六题验收完成；接续推荐架构与评估五题

累计667主题/1334正文、1505Sources、590Python+1Prolog，第14批17/50。六题十二篇、32公式对、24答案对、7新来源、24SVG。47原型/71实际MDX/11图/82联合/94正式候选通过，36冻结payload、60候选与生产一致；5503算法、60Vitest、171类型文件与六双语E2E通过。18最终文章截图实看，独立图36组合通过；12选定图实看后复看修订的矩阵分解图，其余11张与当前字节相同。见[验收](../../docs/research/014-recommendation-publication.md)。

禁止重跑014c configure/assemble/integrate/prepare/publish覆盖冻结。列表输入兼容性、MDX集合表达式及一次错误替换的SyntaxError原件已保全；“二维潜因子”与“二阶FM”修订也保留。无冻结后正文变更。来源仅记录实际物理页/README段落/许可开头，不冒称全文、上游执行、原论文基准或独立人工审校。

基线c9c3605c72f88017f76f326dadcc448d49d90ec9，旧内容/来源/恢复payload均保全。复用4323，静态E2E4325；私有远端和CI另核准确SHA。下一组[intake-014d.md](intake-014d.md)含two-tower-models、sequential-recommendation、ranking-objectives、cold-start、recommendation-diversity，只有问题规划，未方法核读。仍缺333题/666正文、200实质导读与配套深化。

额度停止线：任一已知Codex账户窗口剩余≤20%时，保存续做并将goal标paused；当前2026-09-23周余95%，五小时未返回。默认单代理，按来源重叠分组，高效写作但不省略必要核验。

---

# 014b七题验收完成；接续推荐系统六题

累计661主题/1322正文、1498Sources、584Python+1Prolog，第14批11/50。七题十四篇、37公式对、28答案对、8新来源另3精确复用、28SVG。50原型/78实际MDX/12图/90联合/104正式候选通过，42冻结payload、69候选与生产一致；5409算法、60Vitest、170类型文件、7双语E2E通过。21最终页面图和14独立图实际查看，42响应式组合通过。见[验收](../../docs/research/014-rag-systems-publication.md)。

禁止重跑014b configure/assemble/integrate/prepare/publish覆盖冻结证据。EM零计数/零噪声NaN的失败和修复已保全；初版分词/排序预期、查询扩展反例设计、先修ID及图条件/换行修订均保留。正文没有冻结后变更。来源核读限于记录的物理页/文本，不冒称全文、原论文基准或人工同行评审。

下一组见[intake-014c.md](intake-014c.md)：推荐系统、协同过滤、推荐矩阵分解、隐式反馈、内容推荐与因子分解机。暂只有来源发现线索，尚未方法研究/写稿。基线f45679fa6750c04b11baee3b5d3e1e2c705ae99e全部旧内容保全，私有远端与CI另按准确SHA核。额度规则继续有效：任一已知Codex账户窗口剩余≤20%保存并暂停；2026-09-23每周余98%，五小时未知。

---

# 2026-09-23续做与额度停止线

用户新指令：账户额度剩余20%时停下来。按Codex五小时或每周任一已知窗口剩余≤20%执行：先保存续做记录，再将当前goal标为paused并停止；不是仅剩20%上下文窗口。2026-09-23实际查询每周usedPercent=2，剩余98%；五小时窗口未返回，不能当零。批次边界与较长工作后重查，不消耗重置信用。此约束优先于此前“全部完成前不要停止”。

014b七题十四篇已完成真实写作、候选与冻结，当前生成报告661主题/1322正文。5409算法、60Vitest、170类型文件、构建/1322搜索索引、1392HTML/5602公式及7双语E2E通过；最终截图正在逐题实看，尚待文档验收/保全/私有提交。完整工具与证据均在pending-014，不能重跑旧发布脚本覆盖冻结。HEAD仍f45679fa6750c04b11baee3b5d3e1e2c705ae99e；最终验收未完成，未声称本组已交付。

---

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
