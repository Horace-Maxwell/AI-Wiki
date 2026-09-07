> 这是写作前的探索快照，后续实现、修正和验证见009-symbolic-planning-and-learning.md；当前计数见PROGRESS与coverage。

# 009g：下一组符号AI初步研究，尚未写稿

工作目录/tmp/ai-wiki-recovery-20260906。当前干净提交464ee1858240e5d7a7047a0ae2a02c58f633c8ac，已push private main；精确CI34131088687在本轮末已success（check与prolog均成功）。433主题/866正文/816来源/201事件，历史卷75已写，第9批33/50。下一组五题无作者脚本、无元数据、无正式/冻结稿；不要计为完成。

## 已取得的资料与实际阅读范围

- Temporal planning：Fox/Long PDDL2.1 JAIR2003原PDF https://www.cs.cmu.edu/afs/cs/project/jair/pub/volume20/fox03a.pdf 。实际读摘要/引言及find返回的印刷页附近片段：物理11–12页over all为开区间，起止另有at start/end；物理13页no moving targets句、21–23页duration片段。不等于完整64页核读，写正文前补读相关连续段。
- STN：初试Nebraska mirror TLS证书验证失败；没有关闭TLS验证。经作者UCI publications原链接423找到 https://www.ics.uci.edu/~csp/r10.pdf 。35页扫描已存/tmp/aiwiki-009g-evidence/stn1991.pdf；OCR抽取前3页到txt，实际读第一页摘要/头信息：1991卷49页61–95，1989received/1990revised不同；STP每对最多单区间多项式，TCSP允许一般区间集合。还未读完整算法或证明。
- ILP： https://www.doc.ic.ac.uk/~shm/Papers/ilp.pdf 原24页，实际web读物理1–2页头/摘要/历史开头；本地另抽1/3/4页到ilp1991.txt，3/4尚未完整核读，仅检索背景知识/学习术语。1991期刊与1990received分开。别把开头对逻辑实证主义历史的概括当独立核实事实。
- Common sense： https://cs.nyu.edu/~davise/papers/CommonsenseFinal.pdf 20页，抽前2页，实际读第一页摘要/开头；2015年份来自发现记录，仍须确认原出版记录。文章比较的是当时状态，不可套成2026当前能力结论。未读后文分类与实例。
- ATP： https://lean-lang.org/papers/lean4.pdf 原11页；抽取/实际读物理1–2页摘要与引言、Lean by Example开头。支持ITP+programmableautomation/2021初发布；还没有核读kernel小可信基等细节，不能据此写已核。旧robinson-resolution-1965等可复用已读段。
- Synthesis：发现Microsoft Research2017 Program Synthesis页面及NOW摘要；还没有打开/核读原综述或CEGIS原论文。须继续查证。

## 候选教学方案（尚未实现/验证）

1.temporal-planning：固定动作的整数时域排程穷举，A机器3→A检查台2，B机器4，共享单机器；A0–3/检查3–5/B3–7为makespan7，机器负载下界7；B先做得到9。明确这是选定动作的有界排程，不是完整PDDL规划器；半开资源区间可紧接，但不声称遵循完整PDDL2.1 no-moving-targets端点语义。需参数/输入拒绝、独立下界、无解/边界测试。
2.ATP：命题子句搜索产出proof certificate，独立小checker验证并拒绝伪造/不合法父节点；解释FO公平搜索半判定与命题有限完备区别，不能冒充Lean内核。
3.program-synthesis：有界AST grammar x/0/1 +/*，按大小枚举，两个例子无法区分x+1与x*x+1，独立oracle反例细化；只证明有限域/有界语言规格，不宣称所有整数正确。需真正实现验证器与最小性/歧义证据。
4.ILP：有限无函数Horn模板，背景parent关系、正负例与body join，枚举候选规则；说明一致与泛化区别，不冒充完整Progol/RLGG。
5.common-sense：候选可行世界与默认假设区分，明确物理简化、例外/未知；不要复写已有default-logic文章。方案仍需细化。

上轮009f五作者、prepare/stage/integrate/finalize/record已执行；不要重跑覆盖冻结稿。全部历史新稿通过73文件类型检查、866索引、936HTML/2564公式、2E2E3.2秒；speech/art手机截图已查看。旧2919跟踪文件及428旧审校/目标/别名、804来源、189事件完全保全。实时4323旧缓存404，已只重启确认归属进程56699；新18832，方法篇和LeCun均200。复用已有38个浏览器标签，勿再每批新开。
