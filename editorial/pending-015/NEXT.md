# 第15批完成（50/50）；下一批 016

2026-12-02，Claude 接手。015j 起剩余 23 题由六个 Claude 写作子代理分组撰写，再由另外六个 Claude 检查子代理逐题独立 AI 技术检查后并入；流程、写作与检查说明、每题稿件、程序输出和 review.json 在 `claude-015k/`，并入工具 `scripts/integrate-claude-015k.py`（拒绝覆盖或刷新已有哈希）。015j 先前的研究记录和 function-calling 原型保留，原型经改写后用于本组 function-calling 示例。

生产 750 题/1500 正文，`validate:preview` 通过；整版 `validate:release` 仍按设计失败（缺 250 题/500 正文、200 篇论文导读）。本组未做计算插图；无人工专家审校。下一批见 `docs/batches/016.json`，从 browser-agents 等智能体工程主题开始。

---

# 已按20%剩余额度暂停；015i已出版，015j保留研究与一个原型

2026-09-24实时额度used80%，可见周剩20%；另一窗口未知，未当零。遵用户停止线，保存后暂停，不继续新研究/写作。生产727题/1454正文，第15批27/50，仍缺273题/546正文、200实质论文导读及配套深化/整版验收。

最近出版015i三题六篇已完整验收，准确提交d6b2012dd7bad88486acc13d369a184b9f9b289d已推送，远端一致、PRIVATE；该SHA的CI列表为空，不是CI成功。58正式候选、6580算法、68Vitest、198类型、1454索引、1524HTML/6428公式、三双语E2E和九张最终PNG实看；publication-validation-015i绑定正式输入。私有新交接提交SHA另核。

015j的agent-architectures/react-agents/tool-use/function-calling已定独立范围；原始论文/标准指定页段已读，作者ReAct固定6bdb3a1代码仅参考。具体读取和未读范围见source-evidence-015j-partial.md及research-inputs-015j。Brooks扫描视觉读1—4页，1985-09报告不是1986期刊版；Toolformer第3页公式实看。JSON-RPC仅定位，尚未读正文；许可证未核，不能复制上游。

function-calling原创原型与12检查实际通过，见prototype-review-015j-partial.md；无模型/网络/并发/持久事务，不能冒充生产网关或分布式恰好一次。其余三原型、八正文、配置/来源登记、图及出版尚未做，本组新增正文0。下一次先核余额与用户恢复授权，再续三个原型和双语写作，不重做已核源段。

缓存/private/tmp/aiwiki-agent-foundations-015j；仓库保存版本、URL、SHA与scope，不再分发未授权论文/扫描图。cache-agent-foundations-015j.py是一轮缓存，已有目录/报告时拒绝覆盖；不可直接重跑。015i冻结稿、原型、草稿修订/失败、图插入前原件、检查点和正式验收保留；禁止重跑旧生成器或只刷哈希。原始类型日志尾空格使通用暂存审计首次拒绝；015i专用审计仅增该确切原始日志白名单，记录保留。

复用4323预览，不增用户标签；PID21614 cwd已核当前仓库。最终静态4325已结束。默认单代理，目标未完成，仅按用户阈值暂停。

---

# 015i强化学习最后三题出版验收完成，接着智能体

累计727题/1454正文、1591Sources、650Python+1Prolog，第15批27/50。六篇21公式对、12解释问答、六限范围来源、12SVG，58正式候选、18冻结payload、33候选文件精确合入。6580算法、68Vitest、198类型文件、三双语E2E和九张最终PNG实看通过。见[验收](../../docs/research/015-rl-scope-publication.md)。

当前publication-validation-015i对应最终出版。原型、稿件review/integrated、契约、checkpoint和stage只对应各自输入；24+8+8设置及草稿修订前原件全部保留，禁止重跑配置/拼稿/插图/出版一轮脚本或只刷新哈希。早期validator锚点替换错误、HTML间距、公式格式、中文比较符MDX失败及quiz间距修复均保留；无本组图形失败。

Options随机时长折扣不同于平均时长折扣；技能决策与真实环境步/建模成本分开。CMDP期望预算不保证逐轨迹安全，五次经验成本通过但真实超支保留。评测为合成数据，四独立训练单位与十评价回合分开，全部八区间保留；有限样本名义覆盖非保证。来源只核指定范围，单AI自查不是独立专家或全论文复现。

下一组agent-architectures/react-agents/tool-use/function-calling，按docs/batches/015.json；仍缺273题/546正文、200实质导读及配套深化/整版验收。单代理，复用4323，不增加用户标签；任一已知额度≤20%保存暂停，未知窗口不当零。保全基线a50df308076445243f4932e0c4df3001c8d6ad9b已核私有远端，CI为空。本出版准确SHA/CI另核；空CI不等于成功。

---

# 015i三题六篇双语稿已通过检查，下一步绘图及正式出版

2026-09-24，hierarchical-rl/safe-rl/rl-evaluation六份written稿、21公式对、12解释习题、六来源。30实际MDX数学/控制/统计检查、六CLI、五生产契约、48双语种子行/144数字通过。当前manuscripts-015i-review、contracts-015i-review与checkpoint-015i-drafts对应最新输入；旧尝试保留原范围。见[实质自查](manuscript-review-015i.md)。生产仍724题/1448正文、第15批24/50，本组三题未出版。

技能24设置真实值均最优但预测有正负偏差，差绕路技能15步/1决策反例保留。安全学习8种子5个实际违约，200步对偶126次超标、平均.65仍未达.5；精确最优本身允许5%事件。评测明确合成6任务×4训练×10回合，八组全部raw/episode/bootstrap draws保留；IQM差跨零、错误回合独立与小样本未覆盖都写明。不能冒称真实深度模型或安全部署复现。

排版修订与失败在manuscript-revisions-015i及多个历史attempt：复制validator误伤limitations，宽泛空格处理误伤HTML与LaTeX，中文<A被MDX解析。均窄修并保全原稿，未改程序或数字；不要重跑拼稿或旧修订脚本覆盖当前稿。最后三处quiz空格已同步settings/metadata，并由review重新验收。retain必须传目录，当前检查点已直接绑定实际全种子。

下一步从实际MDX和绑定种子做三组原创计算图、数值/响应式/实看，再可逆插图、隔离正式候选、冻结与全站/完整页面验收。随后进入agent-architectures等。仍缺276题/552正文、200实质导读和配套深化/整版验收，全目标active、单代理。复用4323不加标签；任一已知额度≤20%保存暂停，最近可见周余23%，未知窗口不当零。

基线94859547dba98565c3572fe723b52894a30bedb3已核准确私有远端/PRIVATE、CI为空；本稿备份SHA另核。冻结旧正文、来源及所有历史记录不动。

---

# 015h模仿与逆奖励两题出版验收完成，接着强化学习最后三题

累计724题/1448正文、1585Sources、647Python+1Prolog，第15批24/50。新增四篇、14公式对、8解释问答、四来源和8SVG，43正式候选，冻结12payload、24候选文件准确合入。6522算法、68Vitest、196类型文件、两双语E2E及六张最终PNG实际查看通过。见[验收](../../docs/research/015-imitation-publication.md)。

当前publication-validation-015h.json；drafts/complete/integrated/stage只对应各自输入。旧checkpoints、KeyError前renderer、seed6色标越界资产/失败日志、可逆插图与全部种子保留。禁止重跑一轮配置/拼稿/插图/出版脚本覆盖冻结稿。

DAgger保留末轮两次次优与同预算专家基线；每臂416/共享32/实际800查询。IRL保留常数/尺度/势歧义，有限NLL凸性、确定路径与随机因果控制分开；换地图三次失败，未泄漏真实奖励。来源仅所列页段，单AI自查，非完整论文或独立专家复现。

下一组hierarchical-rl/safe-rl/rl-evaluation，再开始agent-architectures等，见docs/batches/015.json。仍缺276题/552正文、200实质论文导读与配套深化/整版验收。全目标active，单代理；复用4323不增标签。已知额度≤20%保存暂停，未知窗口不当零，余额另核。

保全基线9b23aec51e330edfa61fac40a3a95bb89fde24f6已核准确私有远端/PRIVATE，CI为空。本出版准确SHA与CI另核；空CI不是成功。

---

# 015h四篇双语稿通过实际程序与契约检查，接着做图和出版

2026-09-24；imitation-learning/inverse-rl四篇written稿，14公式对、8解释问答、四唯一限范围Source。两个原创程序全部16种子保留；22实际MDX检查、四CLI、五生产契约和32表格行核数通过。见[自查](manuscript-review-015h.md)、[绑定](checkpoint-015h-drafts.json)。生产仍722题/1444正文，第15批22/50，本组新增出版0。

DAgger每臂416标签、共享32/总800实际转移，末轮0/3仍次优；IRL常数不可辨识、NLL凸/似然凹、确定路径与因果随机控制分开，换地图种子1/5/7失败保留。真实评价/造数据奖励不进入拟合，源文/固定源码只核source-evidence-015h-partial所列范围。Ng文本提取损坏改视觉1—3页；MaxEnt作者更正版不要与会议日期/版权行混淆。

下一步从实际MDX和SHA绑定种子绘两组图、核数值与响应式并实看，再可逆插图、隔离正式候选、冻结与全站/页面验收。尚无本组图或正式页面验证。禁止重跑configure/assemble覆盖现有稿，旧正文/冻结/来源/记录不动。bind初次把contracts文件误传为目录，未生成检查点；改为真实目录后通过，未放宽验证。

本增量基线8994af4b0edc7acd92da609cdf1010899be8e6d7已核准确私有远端/PRIVATE，CI为空，本稿备份SHA另核。仍缺278题/556正文、200实质导读与配套深化/整版验收，全目标active，单代理。复用4323，不加标签。最近可见周余27%，另一窗口未知；任一已知余量≤20%保存暂停。

---

# 015g离线学习与评价出版验收完成；继续模仿学习与逆强化学习

累计722题/1444正文、1581Sources、645Python+1Prolog，第15批22/50。新增四篇、14公式对、8解释问答、四限范围来源和8SVG；42正式候选，冻结12payload，24候选文件准确合入。6479算法、68Vitest、194类型文件、两双语E2E及六张最终页面PNG实看通过。见[验收](../../docs/research/015-offline-evaluation-publication.md)。

当前publication-validation-015g.json；旧draft/integrated/stage仅对应各自输入，禁止刷新哈希或重跑生成/插图/出版一轮脚本覆盖冻结稿。原型两阶段拓扑验证及OPE非零继续成本修订前版本/输出、全部种子、可逆插图保留。没有本组图形失败，不移植其他组失败记录。

CQL有限表格程序不是无条件保守保证；24设置保留零覆盖失败与过强惩罚机会成本。OPE五路径精确期望、独立Q拟合与评价、全部八种子保留；高ESS不证覆盖，DR不消除奖励噪声，归一化/截断带偏。四来源仅核source-evidence所列范围，不冒称完整论文复现。

下一组imitation-learning/inverse-rl，按docs/batches/015.json推进，再hierarchical-rl/safe-rl/rl-evaluation等。仍缺278题/556正文、200实质导读与配套深化/整版验收。全目标active，默认单代理，复用4323不增标签。任一已知额度≤20%保存暂停；另一窗口未知不当零，余额另核。

保全基线6c4238d1a34444439667a57ca0e713fa57e958af已核私有远端匹配/PRIVATE、CI为空；本出版准确SHA与CI另核，空CI不等于成功。

---

# 015g四篇双语稿和完整计算已完成，接着做图与正式出版

2026-09-23；offline-rl/off-policy-evaluation四篇written，14公式对、8解释问答、四限范围Source。实际MDX提取代码21检查、四次CLI、五契约与双语数字表核对通过，结果与原型完整运行一致。见manuscript-review-015g、checkpoint-015g-drafts。生产仍720题/1440正文，第15批20/50，新增出版0。

离线例：64完整回合，rare0/.05/.5各八种子；每alpha24轮×80全批梯度，另有24N目标计算、支持集FQI与克隆。零覆盖普通FQI全失败，.05的seed4/6失败；alpha.1和supported都.9，alpha1/BC都.4。未知奖励−2/+2两世界同日志，最优.9/1.8。默认alpha1预测.61343而greedy真实.4，不把有限max-backup/CQL(H)当固定policy下界证书。

OPE例与离线例有意不同：继续成本−.05，末步奖励均值1/−2再加±1噪声，目标真值−.752、行为.4945。256独立拟合/64评价轨迹，全部8种子。五路径枚举核IS/PDIS/DR期望、正确Q配错误propensity、皆错偏差、WIS/clip偏差；真实Q单轨迹DR方差17.0981/PDIS84.6596。默认ESS2.78205/maxweight37.3333；seed2/4/6缺罕见坏动作却ESS约48。逐轨迹输出完整，CLI只省展示，不声称小样本或高ESS保证准确。

源读取限source-evidence-015g-partial：教程7/9/10/18/19，CQL3—4，DR2016的2—4，固定CQL代码指定段，原文两张p4实看。Dudik2011只定位缓存，不计已读正式来源。初版OPE无继续成本导致IS=PDIS、两程序后继契约修订完整保留；current才是当前CLI，旧initial保存历史。所有审校单AI，不是独立专家。

下一步从实际MDX与绑定的all-seeds绘图，保留全种子及覆盖失败/惩罚折衷/ESS反例，再可逆插入、隔离正式候选、冻结登记与全站/页面验收。目前没有015g图或正式候选。OPE正式stdout必须匹配CLI摘要（estimates去rows），图/全种子保留完整；offline-rl默认选seed0且rare=.05（不是all-seeds首行rare0）。禁止重跑旧生成器覆盖此前冻结稿。

上一出版准确私有SHA a69866a703b794f66929a82f73d2ce1ebcce6940已核远端匹配/PRIVATE，CI为空列表；本草稿备份另核。仍缺280题/560篇、200实质导读与配套深化/整版验收，目标active，默认单代理。最近周剩30%，另一窗口未知；任一已知窗口≤20%保存暂停。复用4323，不加用户标签。

---

# 015f世界模型出版验收完成，继续离线强化学习

累计720题/1440正文、1577Sources、643Python+1Prolog，第15批20/50。两篇8公式对/4解释习题对/三Source/4SVG；30正式候选、15文件精确合入，冻结6payload。6437算法、68Vitest、192类型文件、一次双语E2E及三张最终PNG实看通过。见[验收](../../docs/research/015-world-models-publication.md)。

当前publication-validation-015f，旧draft/integrated/stage各自输入不冒充新版本。PCA线性模型+CEM控制器并非VAE/RSSM/Dreamer复现；8种子全保留，一维误差可乐观/悲观，二维精确由任务可表达性决定。观察历史、KL/ELBO、有限lambda边界及真实/模型预算完整。原CLI/间距修订与旧记录保留，禁止重跑一轮脚本覆盖冻结稿。

下一组优先offline-rl与off-policy-evaluation，再imitation-learning/inverse-rl等；按docs/batches/015.json。仍缺280题/560正文、200实质导读及配套深化/整版验收。全目标active，默认单代理；复用4323，不加用户标签。任一已知额度剩≤20%保存暂停，另一窗口未知不能当零，当前余额另核。

保全基线5b3f3b01825e52426b8bc610ff93581bfeed879f已核私有远端匹配/PRIVATE，CI为空列表；本出版准确私有SHA与CI另核，空CI不是成功。

---

# 015f世界模型双语稿与计算图已就绪，接着集成和出版

2026-09-23；world-models两篇完整written稿、8公式对、4解释习题对、3限范围Source，生产仍719题/1438正文，第15批19/50。实际MDX程序13检查、两次CLI执行、五契约通过；另3独立KL/ELBO/lambda探针和双语8行实验表检查通过，见manuscript-review-015f、checkpoint-015f-drafts。

原创模型用PCA压缩两帧观察，拟合仿射动力学与二次奖励，在模型内用CEM训练控制器，真实环境不进入想象。256训练查询/128留出查询；每维184640训练模型步，32独立评价回合。全部8种子保留：1D迁移误差有高估/低估，2D误差低于1e-9因为任务可精确表达，非深度基准。CLI改摘要只省逐回合展示，原程序/输出保留，experiment和全部种子仍完整。

四张SVG与数据已生成，8数值/几何检查和6响应式场景通过；实际查看world-models-zh-390、en-390、en-1536三PNG。当前缓存实际路径/private/tmp/aiwiki-015f-figure-review（工具读取环境变量，位置参数未改变默认目录），日志/private/tmp/aiwiki-015f-figures-reviewed.log；不能误用不存在的figures-reviewed目录。初次两处英文间距和原资产保留在figure-revisions-015f/english-spacing。尚未插入文章或建立figure-evidence永久观察记录。

下一步可逆插图、重验稿件/契约/8图检查，绑定13正文+3推导+8图的24集成检查；正式候选应16数学+6出版+8图=30项。publisher/stdout需用程序的CLI摘要（去掉real_returns/dream_returns），图形完整结果在data.result.runs[0]；all-seeds始终完整保留。禁止草稿缺失时fallback。候选、冻结、登记与最终全站/页面验收尚未做。

来源仅核2018会议PDF2—6、Dreamer预印本v3的2—6与固定作者TF2指定段；v3不是DreamerV3算法。源PDF两页实看，全部页段和限制见source-evidence-015f-partial，原文件只/tmp缓存。后续off-line RL等按第15批清单继续；仍缺281题/562正文、200实质导读和配套深化/整版验收。

上一出版准确私有SHA d2e94c79a9451fd9346f74dd26c75ca0e94f809a已核远端匹配/PRIVATE，CI为空列表，不是成功。本草稿备份另核。已知周剩33%，另一窗口未知；任何已知窗口≤20%保存并暂停，全目标active。默认单代理，复用4323，不加用户标签。

---

# 015e三题完成出版验收，接续世界模型

累计719题/1438正文、1574Sources、642Python+1Prolog，第15批19/50。新增MCTS、AlphaZero、MuZero六篇、22公式对、12问答对、六限范围Source与12SVG。53正式候选、33文件准确合入，冻结18payload；6407算法、68Vitest、190类型文件与三双语E2E通过，九张最终页面PNG实际查看。见[验收](../../docs/research/015-tree-planning-publication.md)。

当前权威publication-validation-015e；initial/drafts/integrated/stage记录各自输入，不可刷新SHA冒充重验。禁止重跑configure/assemble/refine/integrate/prepare/publish/finalize覆盖冻结稿。保留原型共享G失败、全部种子、负均值色标失败/修订和出版器漏传seed失败/修订；没有放宽容差或抹去次优结果。

MCTS保留128模拟错过必胜动作与非单调种子；AlphaZero259参数小型已知规则游戏不代表棋力；MuZero220参数八种子一个次优，真实环境不进搜索，MC目标/完整边归一/普通BPTT差异明确。原文与固定代码只核source-evidence-015e-partial记录范围，未声称Nature最终排版/上游执行/独立专家审校。

下一步world-models，再按第15批清单推进。仍缺281题/562正文、200实质导读与配套深化/整版验收；全目标active，默认单代理。复用4323，不加用户标签。任一已知额度窗口≤20%保存并暂停，另一窗口未知时不当作零。最近额度另核。

保全基线183543cf8ca398fb581c241fbee4cc9dc03a1d4c，准确私有远端已匹配、CI为空列表；本出版增量私有SHA与CI另核，空列表不是成功。

---

# 015e六篇完整双语稿通过检查；接着制作三组计算图

2026-09-23；MCTS、AlphaZero、MuZero三题六篇written稿在drafts-015e；22公式对、12解释习题对、六唯一限范围Source。26项实际MDX提取程序测试、六篇main逐篇执行、生产schema/套话/MDX与KaTeX/裸表达式/别名通过。见[实质自查](manuscript-review-015e.md)、[当前绑定](checkpoint-015e-drafts.json)。生产仍716题/1432篇、第15批16/50，新增出版0。

当前程序/契约报告为manuscripts-015e-initial与contracts-015e-initial；全种子与原型已比对，未沿用原型记录冒充正文执行。MCTS288搜索案例保留128预算错选；AlphaZero8种子在所测小状态集最终全对；MuZero8种子有1个次优，模型对两好路线排反。各教学简化、价值视角、奖励下标和成本单位均写明，非原论文棋力/Atari复现。

原始六稿、AlphaZero中英条件/预激活符号修订保留；禁止重跑configure/assemble/refine覆盖已有稿。初版MuZero失败及长预算、动作条件架构变更、梯度与边界证据完整保留。研究来源沿source-evidence-015e-partial，下载不冒充全文核读。

下一步从实际MDX与SHA绑定的全种子画三组原创图：UCT探索/最终推荐与误选数、AlphaZero访问目标/训练前后、MuZero模型反序/实际预算。核数值几何、响应式并实际查看，再可逆插图、隔离正式候选、冻结登记与最终全站/页面验收。现在没有本组图或页面验收。复用4323，不增用户标签。

当前正文增量基线5c34f26f35db1ab0bf88561ac5072399cd41fbd9（原型备份准确远端匹配、PRIVATE、CI为空）；本增量SHA另核。仍缺284题/568正文、200实质导读及配套深化/整版验收，全目标active，默认单代理。最近周余37%，另一窗口未知；任一已知窗口≤20%保存暂停。

---

# 015e三个原创完整原型通过26检查；接着写六篇双语稿

2026-09-23；mcts、alphazero、muzero三程序位于program-templates-015e。26项原型检查通过；MCTS288搜索场景、AlphaZero/MuZero各8训练种子全部保留，三main实际运行且输出与记录吻合；AlphaZero259参数/MuZero220参数全差分。当前绑定[prototype-validation](preflight-015e/prototype-validation.json)，范围见[原型自查](prototype-review-015e.md)。生产仍716题/1432正文、第15批16/50，本组未写六篇完整稿，新增出版0。

- MCTS是1/2取石子游戏，最优穷举只评价不用作搜索；128模拟仍保留seed0/11石子错选。AlphaZero同任务，已知规则PUCT+selfplay+policy/value联合训练，8种子最终所测12状态全部选对；非棋类残差网络复现。
- MuZero另用两步4观察任务，h/g/f端到端训练，搜索不调用真实environment。原共享动力学156参数版本梯度通过但学习不足，长预算失败完整保留；改动作条件矩阵到220参数，仍8种子有1个选次优.82（最优.9）。检查真实覆盖、模型错误排序和有限搜索，不删错误种子。原始程序/结果/修订在prototype-revisions-015e和preflight-015e。
- 当前MuZero以完整真实小回合MC值、搜索policy和reward监督，unroll3、吸收padding、完整边回报归一、固定PUCT与depth3，均属明确教学简化；不能声称逐字实现v2伪代码或真实Atari。AlphaZero无平局小任务也不能冒称程序已覆盖平局；正文应讲明一般零和/平局约定。
- 下一步编三题契约和六篇完整正文，逐题四解释练习、双语推导/源证据，再从实际稿程序计算图、隔离候选/冻结及全站验收。研究继续沿source-evidence-015e-partial；OpenSpiel固定版本部分旧TF1文档与JAX实现不同，价值视角/PUCT实现以实际已读段为准。未读文件不计审校。
- 基线8804d5e865f96f906b970521e9e2853d5a2c51b1（研究备份准确私有SHA，CI为空）；本原型增量SHA另核。旧正文/冻结/来源/研究不变，NEXT仅前置。仍缺284题/568正文、200实质导读与配套深化/整版验收，全目标active，默认单代理。已知周余37%，另一窗口未知；任一已知窗口≤20%保存暂停。复用4323，不加用户标签。

---

# 015e已完成首轮原文核读与六个算术探针，继续完整程序

2026-09-23；生产仍716题/1432正文，第15批16/50。上一组出版及补充审计已推送，准确私有SHA6c414524f48350f7e30ff01a18ecfc4c008debf8，远端匹配、PRIVATE核实、CI为空列表。此次mcts、alphazero、muzero尚无正文，不增加计数。

[首轮研究](source-evidence-015e-partial.md)已核UCT PDF2—7，AlphaZero接受稿2/3/16—19，MuZero v2的2—4/12—13；三张源页图实看。固定OpenSpiel4840189的MCTS与AlphaZero循环指定段、evaluator完整80行、子目录README91行核读；其他缓存范围如实区分。MuZero随文伪代码只核指定段，不执行/复制；Nature授权跳转失败，不冒称最终排版版。原文件在/private/tmp/aiwiki-tree-planning-015e，永久版本/SHA/read-scope在research-inputs-015e。

六原创探针实际验证未访问UCT/PUCT差异、对手视角、count温度和CE梯度、奖励回传、归一化位置差异、错误潜状态合并。不是完整训练。重要约定：UCT原文根按平均值，常见实现按访问数；OpenSpiel文档TF1说明已旧于该提交的JAX/Flax代码；第一玩家值与当前玩家值不可混用；MuZero根合法接口与内部潜动力学分开，伪代码含占位，不是可运行库。

下一步建立原创完整有限游戏MCTS、自博弈策略/价值训练和潜状态模型循环，梯度/预算/终止/全种子实测，再写六篇完整双语稿、图形和正式出版。world-models随后深入。已冻结015d不重跑生成器；旧PDF/截图/失败/审校不覆盖。

仍缺284题/568正文、200实质导读及配套深化/整版验收，全目标active，默认单代理。复用4323，不加用户标签。最近周余39%，另一窗口未知，任一已知窗口≤20%保存暂停。本研究基线6c414524，只有NEXT前置和新研究文件，正文/程序/冻结payload不变。

---

# 015d两题出版验收完成；接着研究MCTS、AlphaZero、MuZero

累计716题/1432正文、1568Sources、639Python+1Prolog，第15批16/50。新增四篇、13公式对、8问答对、三Source与8SVG；42正式候选通过，冻结12payload，24候选文件与生产完全一致。6354算法、68Vitest、188类型文件、两双语E2E通过，六张最终页面截图已实看。见[验收](../../docs/research/015-model-planning-publication.md)。

当前权威记录publication-validation-015d.json；旧initial/drafts/integrated/stage各自保存历史范围，不能冒充变化后文件验证。禁止重跑configure/assemble/refine/integrate/prepare/publish/finalize覆盖015d冻结稿。英文标题裁切、tuple/list比较失败及修复、正文英语间距、四处可逆插图、全种子均保留。审查均为单AI作者，不是独立专家。

模型篇区分生成式查询与在线轨迹、求解/模型/策略误差；Dyna保留同真实预算不同模拟成本、首次发现奖励相同与非逐种子单调结果。工作稿©2014/2015非2018版，1990原文未取得，MBPO与固定源码只核记录范围，无论文基准复现。

下一组[intake-015e.md](intake-015e.md)为mcts、alphazero、muzero，仅问题规划，尚无本组三题新核读或正文；world-models随后。仍缺284题/568正文、200实质导读和配套深化/整版验收，全目标active，默认单代理。最新已知周余39%，另一窗口未知；任一已知窗口≤20%保存暂停。复用4323，最终静态4325，不加用户标签。

保全基线14fb6eb52d971631f0acb0f9f3864e3854ef6c5d（正文备份准确私有SHA，CI为空列表）；本出版增量远端/PRIVATE/准确SHA CI另核，空列表不是成功。

---

# 015d 两题四篇完整双语稿通过检查，接着做计算图与出版

2026-09-23；model-based-rl、dyna 的四篇 written 稿位于 drafts-015d。新增13公式对、8解释习题对、三限范围来源；21项实际MDX提取程序测试和四篇逐次执行、生产schema/套话/MDX与KaTeX/裸表达式/别名通过。见[实质自查](manuscript-review-015d.md)、[当前绑定](checkpoint-015d-drafts.json)。生产仍714题/1428篇，第15批14/50，不增加出版计数。

- 两原创标准库程序在program-templates-015d；保留preflight全部48种子设置、manuscripts-015d-initial实际正文运行结果。模型每对2/10/100查询，四/二/零个种子选错；真实策略独立二元线性求值，极小负regret如实解释数值误差。Dyna比较同3000真实动作与0/15000/60000模拟更新；三组首次奖励时间相同、最终最短长度均10，20规划非逐种子超过5。不是深度控制基准或墙钟性能结论。
- 来源沿source-evidence-015d-partial；未新增未读论文主张。工作稿非2018完成版、1990原文不可得、MBPO只读记录页段、固定GitHub未执行/复制。模型/固定策略误差推导独立核算，Dyna-Q+只解释不声称完整实现。英语间距修订保留原稿、映射和保护检查。
- 算法/契约当前证据为manuscripts-015d-initial/report.json、contracts-015d-initial/report.json，checkpoint绑定最终草稿。禁止重跑configure/assemble/refine覆盖已有文件；后续插图需可逆保全，更新后重验相应输入。现在没有本组图、正式候选、冻结或最终页面检查。
- 下一步从实际MDX与SHA绑定的全种子输出画模型预测/真实得分、Dyna传播/预算/路线图；核数值几何、响应式并实看图片，再做隔离正式候选/生产登记及最终验收。复用4323，不加用户标签。
- 当前写稿增量基线a6b60d131f01635d212b1774e04cdac26d2b6a44；该研究备份准确远端匹配、PRIVATE已核、CI为空列表，不能称CI成功。本增量私有SHA另核。仍缺286题/572正文、200实质导读及配套深化/整版验收，全目标active，默认单代理。最新已知周剩40%，另一窗口未知；任一已知窗口≤20%保存暂停。

---

# 015d已完成第一段研究，继续模型程序与Dyna实验

2026-09-23；015c四题出版已推送私有仓库，准确SHA f141dec71c129e7ce09224297530c52c285b6666，远端匹配、PRIVATE已核、CI为空列表。累计714题/1428正文；新组model-based-rl与dyna尚无正文，不增加计数。

本组[限范围研究](source-evidence-015d-partial.md)已读©2014/2015工作稿物理209—220页、MBPO会议PDF2—6；实际看工作稿215与MBPO4/6。2018教材/1990原论文取回失败，保留错误，不绕过证书、不假称2018完成版；1990只有书目定位。固定GitHub提交96bc203617a70eba6b7784a8f876aaf218b2c914的maze相关段、完整54行expectation_vs_sample和MIT许可证已读，trajectory_sampling只缓存未读。原文/代码仅缓存/private/tmp/aiwiki-model-planning-015d，不提交也不执行上游。

四个原创探针已执行：模型误差随时域累积、零观测误差不能保证未覆盖动作、两级状态/动作抽样不同于均匀动作对、两次逆序模型备份传播链值。它们不是完整训练程序。书中抽样描述/伪代码约定和参考实现MAE算式/RMS标签差别已记；工作稿Dyna-Q+还包含未试动作零奖励自环，不能只复制bonus。曾误写参考代码58行，实际54行，原记录和修正原因保留于research-revisions-015d。

下一步建立有限经验模型估计/规划程序，以及有明确真实交互与模拟预算、独立随机流的Dyna完整采样循环；保留全部种子，不预设规划必然更好。随后双语契约、四篇正文、图形、正式候选及出版验收。当前没有本组全文/程序训练/页面验证。

全目标仍active，仍缺286题/572正文、200实质论文导读及配套深化/整版验收。默认单代理，复用4323，不新开标签。最新周额度剩余42%，另一窗口未知；任一已知窗口≤20%保存并暂停。本研究增量保全基线f141dec71c129e7ce09224297530c52c285b6666，NEXT仅前置，已出版与旧证据字节保留。

---

# 015c四题出版验收完成；第15批14/50

累计714题/1428正文、1565Sources、637Python+1Prolog。新增八篇、25公式对、16问答对、九Source、16SVG；60正式候选后冻结24payload，42候选文件与生产一致。6312算法、68Vitest、186类型文件、四双语E2E和12张最终截图实际查看通过。见[验收](../../docs/research/015-continuous-control-publication.md)。

禁止重跑015c configure/assemble/refine/integrate/prepare/publish/finalize覆盖冻结稿。当前最终publication-validation-015c.json；旧draft/initial/integrated/stage保留各自输入，不能用于给变化后的文件刷新哈希。原稿、英语间距修改、测试修订、插入块与截图均保留。检查为单AI作者自查，非人工专家或独立评审。

DDPG/TD3在本低维两步任务中回报几乎相同；SAC固定温度、随机奖励/软回报/确定性评价不同，不能拿不同目标分数排名。最大熵程序是已知有限表格精确迭代。原论文读取范围、版本/记号问题与固定Spinning Up源码分别记录；未执行或复制上游，不冒充完整深度基准复现。

下一组[intake-015d.md](intake-015d.md)：model-based-rl、dyna。只完成问题规划，尚未新核读或写稿；其后继续mcts、alphazero、muzero、world-models。仍缺286题/572正文、200实质论文导读及配套深化/整版验收，全目标active。默认单代理；任一已知额度窗口剩余≤20%保存并暂停，最近周余43%，另一窗口未知。复用4323，正式静态4325。保全基线879dff8a135ca74ed5727865f47dd90903e498d7；私有准确SHA与CI另核，空列表不是成功。

---

# 015c八篇图文稿已集成，下一步正式候选与出版

2026-09-23；DDPG、TD3、最大熵强化学习、SAC八篇完整双语稿已插入四组原创计算图（16SVG）。36项检查通过：26实际MDX数学/边界/全种子训练，10图形数值/几何；schema/文案/MDX与KaTeX/裸表达式/别名通过。24响应式场景通过，八张当前选定中文手机/英文桌面截图确实查看。见[当前绑定](checkpoint-015c-integrated.json)、[图文自查](figure-review-015c.md)与[实际截图记录](figure-evidence-015c/observations.json)。生产仍710题/1420篇，新增出版0。

- 当前算法/契约报告为manuscripts-015c-integrated与contracts-015c-integrated；checkpoint-015c-drafts和initial报告对应插图前历史，不能冒充当前SHA。八次插入可逆，before-figures原稿、插入块和patch完整保留。图的原始数据来自实际MDX函数及SHA绑定的已执行训练结果；未重复声称绘图重训。
- 图形解释了DDPG值/导数差别、TD3两次裁剪与更新时钟、软价值里的熵、SAC密度/温度/三评价量。SAC表格显示3位有效数字，图注已说明。保持“DDPG与TD3回报几乎相同”“SAC固定温度、评价方案不同”“有限表格/低维模型非深度基准”的范围。
- 下一步新增正式生产绑定的算法/图形测试与受保护publisher/隔离stage，按真实候选运行后冻结与登记九新来源、四题目标/别名/测验/关系。可读015b prepare/validate/publish的组织方式，但禁止执行旧一轮脚本覆盖冻结稿。四题共25公式对/16解释习题；不能沿用015b的59或111测试数。
- 实际图容器检查不等于完整文章页面验收。正式候选、冻结、生产注册、最终全站build/search/links/E2E和页面截图均未做。Browser plugin not available，复用现有4323和已安装Chrome；不增加用户标签。
- 本图文增量基线879dff8a135ca74ed5727865f47dd90903e498d7（八篇文字稿已推送的准确私有SHA，CI当时为空列表）。保全允许八篇稿的明确插图片段及QA/NEXT前置说明；私有当前准确SHA另核，空CI不是成功。完整目标仍active，仍缺290题/580正文、200实质论文导读及配套深化/整版验收。默认单代理；最新周余45%，另一窗口未知；任一已知窗口≤20%保存并暂停。

---

# 015c四题八篇完整双语稿通过检查；接着制图与出版

2026-09-23；ddpg、td3、maximum-entropy-rl、sac的八篇完整written稿位于drafts-015c。生产仍710题/1420篇，本轮新增出版0。25公式对、16解释习题对、九限范围来源候选；26项独立数学/边界/实际训练检查导入正文提取程序，八篇程序逐篇执行，生产schema/套话/MDX与KaTeX/裸表达式/别名五项通过。见[实质自查](manuscript-review-015c.md)和[当前绑定](checkpoint-015c-drafts.json)。

- 研究接续source-evidence-015c-partial.md，新增方法范围在[source-evidence-015c-methods.md](source-evidence-015c-methods.md)。读TD3 PDF2—6、soft Q2—4、SAC2018 3—5、SACv2 4—8及16；实际看TD3第6页和SACv2第6页。九份固定Spinning Up缓存按记录范围核读，未执行/复制上游，也未复现论文基准。原PDF/源图只缓存，不提交。
- 四原创标准库程序、全部种子/早期结果保留于program-templates-015c/preflight-015c。DDPG与TD3平均回报均约1.899931，未显示有意义优势；SAC固定温度0.1，三种评价明确分开。最大熵是已知有限表格精确计算；低维控制器不叫深神经基准。
- 当前26测试脚本为test-continuous-control-015c.py，复验须以AIWIKI_015C_SEED_REPORT指定全新报告文件。初始26测试已通过；仅移除无效候选赋值并增加报告路径参数，原版和原因在prototype-revisions-015c。英文原稿/明确间距修订保存在draft-revisions-015c。
- manuscripts-015c-initial及contracts-015c-initial均对应当前实际草稿；checkpoint绑定最终SHA。不要重跑configure/assemble/refine脚本覆盖当前稿。先制作四组基于实际程序的原创计算图，核数值、几何与响应式，实际查看PNG后可逆插入，再做正式生产路径隔离候选、冻结/注册及整站验收。
- 新组尚未制图、页面查看或构建，不把上一组英文间距修复的页面证据移用。生产配置/正文保持不变，本轮无需重跑整站算法/build；复用4323预览，不新增用户标签。
- 基线4309eae03951aad832abeddbc6d8501c3a914faf。保全只允许QA/NEXT前置记录；私有准确SHA与CI另核，空CI不算成功。仍缺290题/580正文、200实质论文导读与配套深化/整版验收，全目标active。默认单代理。最新周额度剩余45%，另一窗口未知；任一已知窗口剩余≤20%保存并暂停。

---

# 英文间距已修复；015c已开始限范围研究

2026-09-23；生产仍710题/1420篇，第15批10/50。英文引用标签和限定数字列表在remark渲染层补间距，冻结原稿无变化。1420篇AST审计仅9篇英文/40节点变化；68Vitest、184类型文件、1420索引、1490HTML/6194公式、九条页面流程通过，四张最终截图实际查看。见[修复范围](../../docs/research/015-english-spacing.md)。初始失败均保留；旧/新HTML比较未完成，不冒称执行。旧6252算法结果基于源文件/依赖未改而复用，不重跑凑数。

下一步继续015c研究：ddpg、td3、maximum-entropy-rl、sac。六篇论文加DPG补充材料、Spinning Up固定提交九文件已缓存。仅DPG主文PDF2—5与补充材料指定段、DDPGv6 PDF2—5完成核读；三张源页实看；其他四篇仅第一页身份/部分摘要，九份GitHub源码未读。实际范围见[source-evidence-015c-partial.md](source-evidence-015c-partial.md)。两个原创探针验证离策略局部方向与完整目标梯度不同、值逼近好不保证动作导数好；不是完整算法程序。接着读TD3、soft Q和SAC两个版本及固定实现，再准备四题正文。

禁止覆盖015b已冻结payload或旧研究、失败及审校记录。此次保全基线d1ac975dbd47b3e7ba185614e68e0af99aa252ef，只允许astro.config.mjs的明确插件接线变更及QA/NEXT前置记录；其余旧跟踪文件字节不变。仍缺290题/580正文、200实质论文导读及配套深化/整版验收，全目标active。默认单代理，继续复用4323。最近周额度剩余47%，另一窗口未知；任一已知窗口≤20%保存并暂停。

---

# 015b六题出版验收完成；第15批10/50

累计710题/1420正文、1556Sources、633Python+1Prolog。新增十二篇、35公式对、24问答对、九Source、24SVG。111正式候选后冻结36payload，60候选文件与生产一致；6252算法、60Vitest、180类型文件、六双语E2E及18最终页面截图实看通过。见[验收](../../docs/research/015-policy-optimization-publication.md)。

禁止重跑015b configure/assemble/refine/integrate/prepare/publish覆盖已冻结稿。publication-validation-015b.json对应本次最终验收；旧initial/reviewed/drafts/integrated/stage分别保留其当时输入，不能拿历史报告冒充当前SHA。所有失败、原稿与图形修订/旧截图保留，十二处插图可逆。所有检查为单AI自查，未冒称人工或独立评审。

REINFORCE与Actor–Critic是两步游戏，GAE是有限片段计算，TRPO是精确上下文bandit，PPO为真实采样单步bandit；全部种子与残差保留，不冒充控制基准或一般优越性证明。KL方向、目标折扣和基线/自举条件不得在后续摘要中省略。

已记录排版余项：六篇英文部分引用标签紧贴前句句号，少量数组前间距偏紧。下一轮先检查能否在MDX渲染阶段改善英文引用间距并验证，不盲改冻结正文；若改正文须走保全纠错流程。

下一组[intake-015c.md](intake-015c.md)：ddpg、td3、maximum-entropy-rl、sac，仅完成规划，尚未新研究或写稿。仍缺290题/580正文、200实质论文导读及配套深化/整版验收。全目标active，默认单代理。任一已知额度窗口剩余≤20%保存并暂停，最近周余49%，另一窗口未知。复用4323预览，最终静态4325。保全基线bad8cb27a1dfa34ee9d5e6d1b915e11ce9e29766，私有准确SHA与CI另核，空CI不是成功。

---

# 015b六题十二篇双语草稿完成，下一步做计算图和正式候选

2026-09-23；策略梯度、REINFORCE、Actor–Critic、优势估计、TRPO、PPO的完整双语written稿位于drafts-015b。当前生产仍704题/1408篇，第15批4/50，本次新增出版0。35公式对、24解释习题对、9限范围来源候选；从实际MDX提取程序后59项测试通过，12篇程序各自执行，schema/套话/MDX/KaTeX/裸表达式/别名五检查通过。见[实质自查](manuscript-review-015b.md)、[当前程序证据](manuscripts-015b-reviewed/report.json)、[当前契约证据](contracts-015b-reviewed/report.json)。

- 研究读六篇原论文指定页和Spinning Up固定提交038665d指定范围，九页源图实际看过。PDF/原码只缓存，不在仓库分发；永久版本和SHA见research-inputs-015b、versions-015b.json及source-evidence-015b.md。GAE v6为2018文件、会议2016；PPO v2有限轨迹式末项指数笔误经原页和独立展开核实。
- 六原创标准库程序和全部种子结果在program-templates-015b/preflight-015b。REINFORCE、Actor–Critic及PPO各自小任务全部种子达到其记录检查线；不是基准结论或算法优越性证明。TRPO仅精确上下文bandit，PPO仅单步采样bandit，GAE为片段计算。保持稿内范围说明。
- 初始配置无效先修ID、metadata外壳错误及英文排版修订都有前版和失败记录；不要重跑configure/assemble/refine覆盖当前稿。manuscripts/contracts的initial是历史，reviewed对应当前文件。59测试包含后补的真实全步拒绝/半步接受及单次失败恢复；7研究探针与其重叠，不累加计数。
- 下一步给六题各做原创计算图（可复用render-dqn-extension-examples.py的绘图底座，但不能重跑旧脚本覆盖已出版图）；使用实际MDX程序和数值。完成数值/几何检查、响应式捕获与实际查看后，可逆插入图文，再走正式候选/冻结/注册/整站验收。当前没有本组图片或页面验收，不把程序检查替代它们。
- 仍缺296题/592正文、200实质论文导读及配套深化和整版验收。全目标保持active，默认单代理。用户要求任一已知额度窗口剩余≤20%保存并暂停；最新周额度51%，另一窗口未知。复用4323预览，不新增用户标签。此次旧文件保全基线86862108777274d096566b09b786b4026cb88f51，私有备份准确SHA另核。

---

# 015a四题出版验收完成；第15批4/50

累计704题/1408正文、1547Sources、627Python+1Prolog。新增八篇、25公式对、16问答对、六Source、16SVG；80正式候选通过后冻结24payload、42候选文件与生产一致。6141算法、60Vitest、179类型文件、四双语E2E和12最终截图实看通过。见[验收](../../docs/research/015-dqn-extension-publication.md)。

禁止重跑015a配置、拼稿、修稿、插图、prepare或publish覆盖冻结稿。当前最终publication-validation-015a.json；旧draft/preflight/integrated/stage各自对应当时输入。所有失败、正文修订、图修订、原稿与旧截图保留。Double控制实验未见平均提升；Dueling监督拟合、PER缓存算术、五原子投影不冒充完整基准。所有检查是单AI自查。

保全基线b36f7757f70b53b0b37a09d5a87637c8b880578b为插图前版本；生产应用前HEAD为6135ee08b7320bdd1dc92035909318b26e4d963b。旧JSON对象保留，TS只增加条目，八篇草稿仅可逆插图；24冻结payload不可覆盖。私有准确SHA与CI另核，空CI不是成功。复用4323，最终静态4325。

下一组六题见[intake-015b.md](intake-015b.md)：policy-gradients、reinforce、actor-critic、advantage-estimation、trpo、ppo。仍缺296题/592正文、200实质导读及配套深化和整版验收，完整目标继续。默认单代理；任一已知额度窗口剩余≤20%保存并暂停，最近周余55%，另一窗口未知。

---

# 015a图文已集成，接着做正式隔离候选与出版

2026-09-23；四题八篇正文已插入四组原创计算图（16个双语响应式SVG）。72项检查通过：58实际MDX/算法及14图形数值/几何；另有独立精确分数手算、schema/套话/MDX/KaTeX/裸表达式/别名检查。24个当前响应式场景通过，八张当前选定中文手机/英文桌面截图均实际查看。证据见[checkpoint-015a-integrated.json](checkpoint-015a-integrated.json)、[figure-evidence-015a/report.json](figure-evidence-015a/report.json)与[观察记录](figure-evidence-015a/observations.json)。生产仍700题/1400正文，新增出版0。

- 已修正Dueling“拟合Q”标签与颜色上界（实际最大略大于4，现范围±5），PER更新矩阵明确为概率。前版图、renderer、tests及全部初始截图保留。未变Double/Categorical复用实际看过的原捕获，改过的两组用新捕获；不根据SVG相同推断PNG相同。
- 八次图文插入可逆，before-figures保留原稿，figure-insertion-015a.json记录逐文件前后SHA与完整块。原正文、公式、程序、元数据和来源均未改动；当前图文用manuscripts-015a-integrated及contracts-015a-integrated检查。
- 下一步新增正式生产绑定测试与受保护publisher/隔离stage，预计从已核验42算法加出版契约和14图形检查组织（按实际数计，勿硬套前批59）。固定六新来源，四题稳定ID，先通过候选再冻结/登记。
- 可参考scripts/prepare-dqn-publication.py、validate-dqn-stage.py、publish-dqn-014j.py，但旧脚本不可执行覆盖。当前独立手算脚本check-dqn-extension-manuscript-math.py支持--production，正式stage要明确使用该模式。
- 未做正式候选、冻结、生产注册、整站build/search/links/E2E/实际文章截图；图的隔离容器不是文章页面验收。Browser plugin not available，沿用现有4323预览和安装Chrome的Playwright，无新增用户标签。
- 本段基线b36f7757f70b53b0b37a09d5a87637c8b880578b。周额度最近56%，另一窗口未知；任一已知窗口剩余≤20%保存并暂停。全目标保持active。

---

# 015a八篇双语正文完成初稿与检查，接着做计算图和正式候选

2026-09-23；四题八篇完整草稿位于drafts-015a，生产仍700题/1400正文，本次新增出版0。最终草稿58项检查通过（42算法/边界，16正文程序/元数据/公式引用/实际stdout），25公式对、16解释习题对、六来源。生产schema、套话扫描、MDX/KaTeX、裸表达式和别名五项均通过。逐题六节语义、条件、数字、来源与双语自查见[manuscript-review-015a.md](manuscript-review-015a.md)，SHA绑定见[checkpoint-015a-drafts.json](checkpoint-015a-drafts.json)。

- 正文完整但未出版：未做计算图、正式隔离候选、冻结、生产注册、最终构建/搜索及页面验收；保持written，不增加覆盖数量。
- Double Q2010随机选表措辞已纠正，dueling激活空间、分类投影空间和支持选择习题补充；每次修改保全在draft-revisions-015a。使用final检查报告，initial/reviewed是保留的历史，不再匹配所有当前字节。
- 下一步给四题各做能从真实程序输出验证的计算SVG，再完成双语图文、正式候选和冻结/出版流程。Double的估计偏差与实际控制结果不可混说，Dueling为监督拟合，PER为缓存算术，C51为五原子投影/logit拟合。完整文章已有这些限制，不得在制图中删掉。
- 可复用新增scripts/bind-manuscript-checkpoint.py，只绑定当前程序/契约报告和AI实质自查；不是生产晋级器。旧脚本均一次性，不重跑覆盖正文或纠错。
- 本段保全基线41fdbdc31cc024f896ec83c6e621465c403a72f8。周额度最近57%，另一窗口未知；任一已知窗口剩余≤20%保存并暂停；全部建设目标仍active。

---

# 015a研究与原型已核验，接着写八篇双语正文

2026-09-23；生产仍为700题/1400正文，本次新增出版0。四题double-dqn、dueling-dqn、prioritized-replay、distributional-rl已有六项原论文限范围核读、Dopamine固定提交参考、四个原创可执行程序、42项通过测试及双语主题契约。证据见[source-evidence-015a.md](source-evidence-015a.md)、[prototype-review-015a.md](prototype-review-015a.md)及[checkpoint-015a-preflight.json](checkpoint-015a-preflight.json)。不把准备工作计为新文章。

- 所有修正前程序/测试/失败输出保留在prototype-revisions-015a；最终日志preflight-015a/tests-final.txt。两次边界修正后的教学stdout与初始示例相同；正式正文必须用当前程序，不能重跑旧构建器覆盖。
- Double DQN与DQN在本教学环境的八种子平均回报同为0.4645，四个种子失败；不能宣称实验已证实性能提升。Dueling是固定监督目标拟合；PER是有限缓存梯度算术；分类分布只做五原子投影/目标拟合，均不冒充完整基准复现。
- 下一步按settings-015a.json写四题八篇完整正文、25公式对及每题四解释习题，使用现有preflight程序/输出和已核论文范围。保留分布中文别名以便搜索；正文用“回报分布强化学习”区分分布式计算。
- 完整MDX、计算图、正式候选、冻结出版、最终构建/链接/E2E及实际截图仍未做；不要据此增加覆盖计数。源PDF与上游代码只在临时缓存，永久研究清单存research-inputs-015a，不分发原文。
- 工作基线40cbec15be580db631034251963d087fcea7f05c；旧文件只能保全，本交接prepend。最新实测周额度剩余57%，另一窗口未知；任一已知窗口到20%保存并暂停。全部目标未达成，goal继续active。

---

# 第15批：先写四种DQN扩展

第14批50/50完成了记录范围内的写作与验收，全站700题/1400正文；整版仍未完成。前批证据见[014j验收](../../docs/research/014-dqn-publication.md)与[交接](../pending-014/NEXT.md)。

本批正式50题来自docs/batches/015.json。先按[intake-015a.md](intake-015a.md)研究double-dqn、dueling-dqn、prioritized-replay、distributional-rl四题；现只有问题规划，尚无新来源核读、程序或正文，不计完成。原论文/版本与开源固定提交核实后，沿研究→程序→完整中英→计算图→隔离候选→冻结出版→最终验收推进。

不得覆盖前14批冻结稿、源对象或纠错记录；新程序可参考014j原创教学环境，但独立保存。本批仍需完整双语和逐题四解释习题，失败种子不能删掉。200实质论文导读及配套深化也仍未完成。默认单代理，优先复用缓存和健康4323预览；任一已知额度窗口剩余≤20%保存并暂停，最近周余60%，另一窗口未知。
