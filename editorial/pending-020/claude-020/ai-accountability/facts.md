# ai-accountability — fact sheet (batch 020, research step only)

Prepared 2026-12-05 by the Claude research subagent. Prose is to be written by Gemini (Neon) from this file per `GEMINI-WRITER.md`. Every fact below carries its source ID and locator. Do not add facts that are not here. **This article explains concepts from two research papers and describes what a dated legal text says. It gives no legal advice, says nothing about how any law has been enforced, and makes no claim about the current legal status of anything beyond the dated texts listed.** The example is synthetic and illustrative; its numbers are not evidence about real systems.

## Scope

**This article answers:** who is answerable when an AI system causes harm, and how that answerability is made possible in practice. Four parts:
1. *What accountability is* — Cooper, Moss, Laufer and Nissenbaum's reading of Bovens's relational definition (an accountable actor, a forum, an obligation to explain and justify, possible sanctions) and their four parameters (who, for what, to whom, under which circumstances), joined with blameworthiness from moral philosophy.
2. *Why it dissolves* — the four barriers (many hands, "bugs", the computer as scapegoat, ownership without liability) as Cooper et al. update them for machine learning: the ML pipeline, reused pre-trained models, statistical error, nondeterminism, trade secrecy, the "human user as scapegoat".
3. *Tools that make answering possible* — logs and traceability, incident reporting, role allocation along the value chain, as the EU AI Act text states them (Articles 3, 12, 19, 25, 26, 73, 85, 86, 99(4)); contestability and recourse through counterfactual explanations (Wachter, Mittelstadt and Russell) — used only for the recourse/contest point.
4. *Liability vs accountability* — only as Cooper et al. §4 states it (accountability = answering; liability = compensating; their argument for strict liability). No statement about any actual liability regime.

A synthetic four-contributor loan pipeline shows how a "but-for" test traces wrongful denials to contributors, how missing logs leave cases open, and how a counterfactual explanation gives an applicant grounds to contest.

**Not here (neighbours, by catalogue ID):**
- Published, link: `responsible-ai` (principles; Mittelstadt's critique; NIST documentation and OECD traceability — do not repeat), `ai-risk-management` (NIST AI RMF, risk registers, EU AI Act risk tiers and Articles 5, 6, 9, 27, 50 via the Service Desk — do not repeat), `public-sector-ai` (its "Accountability and appeal" subsection: Allegheny overrides, appeal arithmetic $R\cdot a\cdot w$ — link, do not repeat), `algorithmic-discrimination`, `ml-incident-response` (incident roles, mitigation, postmortems — link for the operational side), `application-failure-analysis`, `human-ai-teaming` (automation bias, over-reliance), `counterfactuals` (causal counterfactuals with structural models — note the Wachter counterfactual explanation is a different, non-causal notion), `ml-observability`, `dataset-documentation`.
- Batch-020 siblings, inline code only (unpublished): `eu-ai-act` (the Act as a whole: structure, dates, governance, penalties, amendments), `ai-audits` (audits — Cooper et al. mention stage-wise auditing; keep to one sentence), `model-cards`, `global-ai-governance`.

## Kind, level, titles, descriptions

- kind: `concept`; level: `intermediate`.
- en title: **AI accountability: who answers when an AI system causes harm**
- zh title: **AI 问责：AI 系统造成损害时由谁来回答**
- en description: Accountability means that an identifiable party must explain and justify an AI system's outcomes to someone who can question them and impose consequences. Learn the "many hands" problem and three other barriers that hide responsibility in machine learning, how logs and incident reports make tracing possible, how counterfactual explanations give people grounds to contest a decision, and what the EU AI Act's text says about roles, logs, serious incidents and explanations.
- zh description: 问责是指一个可以识别的主体，必须向有权质询和施加后果的一方解释并说明 AI 系统的结果。本文介绍“多手问题”以及另外三种在机器学习中掩盖责任的障碍，说明日志和事件报告如何让追溯成为可能，反事实解释如何为当事人提供申诉依据，以及欧盟 AI 法案文本对角色、日志、严重事件和解释的规定。

## Sources actually read (fetched 2026-12-05 with curl; PDFs read as pdftotext output)

| ID | URL (for reference links) | What was read |
|---|---|---|
| `cooper-accountability-2022-scoped-020` | https://arxiv.org/abs/2202.05338v3 | A. Feder Cooper, Emanuel Moss, Benjamin Laufer, Helen Nissenbaum, "Accountability in an Algorithmic Society: Relationality, Responsibility, and Robustness in Machine Learning", arXiv:2202.05338 v3 (13 May 2022); the PDF header says FAccT '22, 21–24 June 2022, Seoul, DOI 10.1145/3531146.3533150. Read the whole body: abstract, §1 and §1.1, §2 (2.1, 2.2), §3 (3.1–3.4), §4, §5, footnotes 1–12. References list skimmed only. |
| `wachter-counterfactual-explanations-2018-scoped-020` | https://arxiv.org/abs/1711.00399v3 | Sandra Wachter, Brent Mittelstadt, Chris Russell, "Counterfactual Explanations without Opening the Black Box: Automated Decisions and the GDPR", arXiv:1711.00399 v3 (21 Mar 2018); arXiv journal reference: Harvard Journal of Law & Technology, 2018. Read: §I Introduction (pp. 3–5); opening of §II (pp. 5–6); definition passage (pp. 9–10); §III opening with Equations 1–2 (p. 16, equation checked on the rendered page image); §IV opening (p. 22); §V.B.1 "Contesting through counterfactuals" (pp. 40–41); §V.C (pp. 42–43); Conclusion (pp. 43–44). Not read: §II.A–D, §III.A–C experiments, §V.A, §V.B before p. 40, appendices. Page numbers are the PDF's printed page numbers. |
| `eu-ai-act-2024-1689-scoped-020` (reused row from `ai-copyright`, byte-identical) | https://eur-lex.europa.eu/eli/reg/2024/1689/oj | Regulation (EU) 2024/1689, OJ L, 12.7.2024, English XHTML from the EU Publications Office cellar (resolved from http://publications.europa.eu/resource/celex/32024R1689). For this topic read: Article 3 points (3), (4), (8), (49); Article 12; Article 14(1)–(3); Article 19(1); Article 25(1)–(5); Article 26(1)–(12); Article 73(1)–(11); Article 85; Article 86; Article 99(4). |
| `eu-ai-act-service-desk-2026-scoped-020` (new row, shared with `eu-ai-act`) | https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-113 | European Commission AI Act Service Desk, "AI Act Explorer" article pages, each stating the text is based on the EUR-Lex consolidated version "as at 27 July 2026" and marking passages "NEW"/"AMENDED" by the Digital Omnibus on AI. For this topic used only: Articles 12, 26, 73 and 86 carry no NEW/AMENDED marks; Article 99 has a NEW point (da) adding "obligations of providers and operators pursuant to Article 25(2) and (4)" to the Art. 99(4) fine list. |

**Not read (must not be described as read):** Nissenbaum 1996 "Accountability in a computerized society" (only as Cooper et al. quote and summarise it); Bovens 2007 and Bovens et al. 2014 (only as Cooper et al. read them — attribute: "Cooper and colleagues read Bovens as…"); Wieringa 2020 "What to account for when accounting for algorithms" (FAT* 2020) — the ACM Digital Library PDF returned HTTP 403 to an ordinary request and no repository copy was found, so it is **not used**; Kroll et al. "Accountable Algorithms"; the GDPR text itself (only Wachter et al.'s reading, dated 2017–18); any EU or national liability law (Product Liability Directive, AI liability proposals); any enforcement or court decision.

## Key claims

**Accountability as a relationship**

1. Cooper and colleagues revisit Nissenbaum's 1996 paper, which named four barriers to accountability in a computerized society: many hands, "bugs", the computer as scapegoat, and ownership without liability. [cooper §1, abstract]
2. They say twenty-five years of work in professional practice, management and civil law has addressed the barriers, but the effort to restore accountability "remains incomplete" (quote ≤15 words; may paraphrase). [cooper §1]
3. Following Feinberg, Nissenbaum treats blame as resting on causation and faultiness; actors are accountable when they step forward to answer for harms for which they are blameworthy. [cooper §2.1]
4. Cooper and colleagues read the political scientist Mark Bovens as defining accountability as a relation between an accountable actor and a forum: the actor has an enforceable obligation to explain and justify itself, answer the forum's questions and judgments, and possibly suffer sanctions. [cooper §2.2] (Attribute as their reading of Bovens; Bovens was not read.)
5. They draw four parameters from this definition that any accountability framework must fill: who is accountable, for what, to whom, and under which circumstances. [cooper §2.2]
6. Accountable actors can include people who did not directly cause the harm but are designated because of deep pockets, capacity to explain, or position (e.g., corporate officers, government procurers). The forum can include those harmed, their advocates (lawyers, advocacy groups), and oversight bodies such as journalists, elected officials, agencies and professional societies. [cooper §2.2]
7. The authors argue the moral and relational views fit together: being blameworthy for harm is "almost always" sufficient to be an accountable actor, and being harmed by blameworthy action is "almost always" sufficient for a place in the forum. [cooper §2.2]
8. Proponents of Bovens's framework, as Cooper et al. report, hold that transparency and explainability are necessary for accountability but not sufficient by themselves; the authors add that model interpretability is not sufficient for identifying the actors accountable for harms. [cooper §2.2, footnote 6]

**The four barriers, updated for machine learning**

9. *Many hands*: when many actors design, build and deploy a system, it may be hard to isolate the component and the agent responsible for a harm. Nissenbaum analysed it at four levels: no single actor responsible for all development decisions in an organisation; many groups of engineers building modules and relying on others' software; systems that depend on other, possibly unreliable systems; and hardware as well as software. [cooper §3.1]
10. Machine learning adds the ML pipeline — problem formulation and data collection, choice of model and training procedure, repeated training and evaluation with model selection, then deployment and monitoring — with different actors at each stage; harm could originate at any stage or a combination (e.g., bias from the dataset magnified during model selection). [cooper §3.1]
11. Reuse of pre-trained, general-purpose models and toolkits adds a "recursive" many-hands problem: components are themselves products of many hands, and there is a gap between general design goals and specific deployment. If intended use is under-specified, blame could lie at least partially with the pre-trained model's creator. The authors still call tracing such harms "an addressable technical challenge". [cooper §3.1]
12. *"Bugs"*: Nissenbaum's term covers modelling, design and coding errors treated as inevitable. Cooper et al. argue ML adds misclassification, statistical error and nondeterminism, which can likewise be presented as inevitable and so impede the attribution of blame; examples are faulty modelling premises, individual errors, and unexpectedly bad overall performance excused as a "bug". [cooper §3.2]
13. Their hypothetical: a skin-cancer detector expected to be 94% accurate; individual misclassifications may be called expected, and a later drop in accuracy may be blamed on a "bug" rather than on negligence, poor generalisation or distribution shift. (A hypothetical, not a study.) [cooper §3.2]
14. *Computer as scapegoat*: blaming the system diverts attention from people and institutions with moral agency; the authors criticise the phrase "accountable algorithms" for making algorithms the subject of accountability; they argue that meeting a model-level error guarantee can be used to excuse individual-level harms, and that randomness in training (e.g., data order) can be blamed for harms. [cooper §3.3]
15. *Ownership without liability*: the authors list industry patterns that weaken accountability, including refusing independent auditors on trade-secret grounds and shifting blame to humans-in-the-loop, which they call treating "the human user as scapegoat". [cooper §3.4]
16. To weaken the barriers, the authors call for persistent institutional frameworks that identify accountable parties and empower others to call them to account; for example, auditing at each stage of the pipeline rather than only end to end or after the fact. [cooper §4]
17. They distinguish being accountable (blameworthy parties step forward to answer) from being liable (parties step forward to compensate victims). They argue that strict liability — compensation without proof of fault — for harms produced by many hands would shift "bad luck" from victims to those best positioned to prevent harm. This is the authors' policy argument, not a description of any law. [cooper §4]

**Contestability and recourse (Wachter et al., only for this point)**

18. Wachter, Mittelstadt and Russell propose three aims for explanations to the people decisions are about: to understand why a decision was reached, to provide grounds to contest an adverse decision, and to understand what could change to get a desired result in future. [wachter p. 4]
19. A counterfactual explanation states how the world would have to differ for a desired outcome, e.g., a loan denied at an annual income of £30,000 that would have been offered at £45,000. [wachter p. 5]
20. Their definition: score p was returned because variables had certain values; had they had other values, with everything else constant, score p′ would have been returned. The ideal changes values as little as possible ("closest possible world"); in many situations a diverse set of counterfactuals is more helpful. [wachter pp. 5–6, 9–10]
21. Such explanations describe a dependency on external facts, not the system's internal logic, and do not rely on knowing the causal structure of the world. [wachter pp. 6, 9]
22. They compute a counterfactual by fixing the trained model and minimising Equation 2 (below) over the input; in practice λ is increased until a sufficiently close solution is found. [wachter p. 16]
23. For contesting: telling an applicant that low income led to a declined loan could help them contest on grounds of inaccurate or incomplete data about their finances, without opening the black box. [wachter p. 41]
24. Limits they state: unanticipated dependencies between variables (e.g., income rising through a career change) can undermine counterfactuals as guides to future behaviour; they are most useful when the model stays fixed for the individual. The choice of distance metric and of a "sufficient" set is case-specific. [wachter pp. 10, 42–43]
25. Their legal reading, dated 2017–18: the GDPR offers little support for these three aims and does not mandate that algorithms be explainable; they treat the right to contest under Article 22(3) GDPR as a legally binding safeguard. Present only as the authors' analysis at that date. [wachter pp. 4, 41, 43–44]

**What the EU AI Act text says (Regulation (EU) 2024/1689, OJ 12 July 2024)**

26. It names roles: a *provider* develops an AI system or general-purpose AI model (or has it developed) and places it on the market or puts it into service under its own name or trademark; a *deployer* uses an AI system under its authority (except personal non-professional use); *operator* covers provider, product manufacturer, deployer, authorised representative, importer and distributor. [eu-ai-act-2024-1689 Art. 3(3), 3(4), 3(8)]
27. Roles can shift along the value chain: a distributor, importer, deployer or other third party becomes the provider of a high-risk system if it puts its name or trademark on it, makes a substantial modification, or changes the intended purpose so the system becomes high-risk; the initial provider then stops being the provider of that system but must cooperate and hand over information. [Art. 25(1)–(2)]
28. Providers of high-risk systems and third parties supplying components must agree in writing on the information and access the provider needs to comply; this does not apply to third parties offering components (other than general-purpose AI models) under a free and open-source licence. [Art. 25(4)]
29. High-risk systems must technically allow automatic recording of events (logs) over their lifetime, to give traceability appropriate to the intended purpose. [Art. 12(1)–(2)]
30. Providers keep these logs, to the extent under their control, for at least six months unless other law provides otherwise; deployers likewise keep logs under their control for at least six months. [Art. 19(1); Art. 26(6)]
31. Deployers must use high-risk systems according to the instructions, assign human oversight to people with the necessary competence, training and authority, monitor operation, and, on identifying a serious incident, immediately inform first the provider and then the importer or distributor and the market surveillance authorities. [Art. 26(1), (2), (5)]
32. A *serious incident* is an incident or malfunction that directly or indirectly leads to death or serious harm to health; serious and irreversible disruption of critical infrastructure; infringement of Union-law obligations protecting fundamental rights; or serious harm to property or the environment. [Art. 3(49)]
33. Providers must report serious incidents to market surveillance authorities immediately after establishing a causal link (or its reasonable likelihood) and no later than 15 days after becoming aware; no later than 2 days for a widespread infringement or a critical-infrastructure incident; no later than 10 days in case of a death. An incomplete initial report may be followed by a complete one. [Art. 73(1)–(5)]
34. After reporting, the provider must investigate (risk assessment, corrective action) and must not alter the system in a way that could affect later evaluation of the incident's causes before informing the authorities. [Art. 73(6)]
35. Any natural or legal person with grounds to consider the Regulation infringed may complain to the market surveillance authority. [Art. 85]
36. A person subject to a deployer's decision based on output from an Annex III high-risk system (except point 2, critical infrastructure) that has legal or similarly significant effects they consider adverse to their health, safety or fundamental rights has the right to obtain clear and meaningful explanations of the AI system's role and the main elements of the decision — only to the extent this is not otherwise provided under Union law. [Art. 86(1), (3)]
37. Breaches of provider obligations (Art. 16) and deployer obligations (Art. 26) are subject to administrative fines of up to EUR 15 000 000 or, for undertakings, up to 3% of worldwide annual turnover, whichever is higher. [Art. 99(4)] In the consolidated text as at 27 July 2026, a new point (da) adds the Article 25(2) and (4) value-chain obligations to this list. [eu-ai-act-service-desk-2026 Art. 99]
38. On the Service Desk's consolidated text as at 27 July 2026, Articles 12, 26, 73 and 86 carry no "NEW" or "AMENDED" marks. When the obligations start to apply is covered in `eu-ai-act`; this article should not state application dates. [eu-ai-act-service-desk-2026, pages for Arts. 12, 26, 73, 86]

## Equations

Counterfactual search (Wachter et al., Equation 2), same in both languages:

$$x^{*}=\arg\min_{x'}\,\max_{\lambda}\;\lambda\,\bigl(f_w(x')-y'\bigr)^{2}+d(x_i,x')$$

Symbols: $x_i$ the original input; $x'$ a candidate counterfactual; $f_w$ the trained model with weights $w$ held fixed; $y'$ the desired output; $d$ a distance between inputs; $\lambda$ a weight increased until $f_w(x')$ is close enough to $y'$. Plain reading: find the input closest to the person's own that the fixed model would score as the desired outcome.

Closed form used in the example (a linear score with one feature allowed to change; the example's own construction, not from the paper):

$$s(x)=b+\sum_j w_j x_j,\qquad x_{\text{inc}}^{*}=-\,\frac{b+\sum_{j\neq\text{inc}} w_j x_j}{w_{\text{inc}}}$$

Plain reading: hold every other input fixed and solve the score for the income at which it reaches the approval threshold 0.

But-for test used in the example (the example's definition): a contributor $k$ is a but-for cause of a wrongful denial $e$ if removing only $k$'s fault turns the decision into an approval:

$$C(e)=\{\,k:\ D_{-k}(e)=\text{approve}\,\}$$

where $D_{-k}$ is the pipeline's decision with contributor $k$'s fault removed. Plain reading: a contributor counts as a cause if fixing their part alone would have prevented the error.

## Worked example (example.py → example.stdout.txt)

Synthetic, illustrative only; seed 0, chosen before running and not tuned (the article must say this next to the numbers). numpy only, runs in well under a second.

- 2000 synthetic loan applications. Four contributors each own one injected fault: **vendor** — one data batch (applications 1200–1399) stores income at 0.6× its true value; **developer** — model version 2 (applications 1000 onward) wrongly subtracts 1.0 from the score of self-employed applicants; **deployer** — routes small-business applicants (about 15%) through a consumer model outside its intended purpose, so their extra assets (worth +0.8 in score) are ignored; **operator** — one of four operators applies an unwritten rule that overturns approvals when the debt ratio exceeds 0.4. Eligibility is the true score plus noise, so some wrongful denials happen with no fault at all ("residual model error").
- A **wrongful denial** is an eligible applicant who is denied. Causes are found with the but-for test above. If no single fix helps but removing all faults does, the case is **overdetermined** (each fault alone was enough to deny; the example then lists all active faults).
- Printed results to quote: 2000 applications, 1414 eligible, **236 wrongful denials**. One but-for cause: vendor **43**, developer **17**, deployer **20**, operator **65**. Two or more but-for causes (each needed): **25**. Overdetermined (no single fix helps): **19**. No fault (residual model error): **47**. (43+17+20+65+25+19+47 = 236.)
- Attribution from logs, where each contributor's log reveals only that contributor's fault: with all four logs, 189 cases have a visible cause and 47 are confirmed residual, 0 open. Remove one log and every residual case becomes **open** (no visible fault, but the missing log could hide one): no vendor log → 90 open (38.1%); no developer log → 64 (27.1%); no deployer log → 67 (28.4%); no operator log → 112 (47.5%); operator log only → 162 open (68.6%), with 74 cases traced.
- Recourse: application #1200 (vendor batch). Debt ratio 0.306, 17 years employed, model-version bug not applicable. Recorded income 30.5k → denied. Counterfactual: approve if income ≥ **33.0k** with other inputs fixed. Actual income 50.8k, so the counterfactual gives the applicant concrete grounds to contest the record — the point Wachter et al. make on p. 41.
- Score used: $s = -3.0 + 0.06\,\text{income} - 5.0\,\text{debt} + 0.15\,\text{years}$ (income in thousand EUR), approve if $s \ge 0$. Hand check: $(3.0 + 5\times0.306 - 0.15\times17)/0.06 = 1.98/0.06 = 33.0$.

What the prose may say: in this toy, missing logs do not just hide the faulty contributor; they also make blameless errors impossible to confirm as blameless, which leaves room for scapegoating (Cooper et al. §3.3–3.4). Logs here are idealised: each reveals its owner's fault perfectly. Real logs are incomplete and can be wrong; the toy does not model that. No claim that real pipelines have these proportions.

Design disclosure for the article: the first version reported each multi-fault case under one combined label and mislabelled overdetermined cases as "no fault"; after seeing that output, the program was changed to separate "2+ but-for causes" from "overdetermined" cases and to treat only fault-free errors as residual. The seed and fault sizes were not changed. The article should say the example was revised after the first run to fix this classification.

## Exercises (with full answers)

1. **Understanding.** A city uses a vendor's risk model to rank benefit claims for review. A wrongly flagged claimant asks "who answers for this?" Fill in Cooper et al.'s four parameters.
   *Answer:* Who: candidates include the city as deployer and the vendor as provider; under the relational view, those whose faulty action contributed are contenders, and officials may be designated for their position. For what: the wrongful flag and its consequences, including harms not yet recognised in law. To whom: the claimant, their advocates, and oversight bodies such as journalists, elected officials or agencies. Under which circumstances: what the city owes the forum — explanation, answering questions, possible sanctions — depends on the norms of that relationship. Explanation tools help but are not sufficient on their own. [cooper §2.2]

2. **Hand calculation.** In the example's score, application #1200 has debt 0.306 and 17 years employed. (a) What income makes $s=0$? (b) If the model-version bug (−1.0) had applied, what income would be needed? Would the applicant (true income 50.8k) still have grounds to contest the recorded 30.5k?
   *Answer:* (a) $(3.0+1.53-2.55)/0.06 = 1.98/0.06 = 33.0$k. (b) $(1.98+1.0)/0.06 = 2.98/0.06 \approx 49.7$k. The true income 50.8k still exceeds it, so correcting the record alone would still flip the decision. Fixing only the bug would not: 30.5k is below 33.0k. So under the but-for test the vendor would remain the only cause, even though the developer's fault was also present — a reminder that "present" and "but-for cause" differ.

3. **Boundary / counterexample.** In the example, 19 wrongful denials are overdetermined, so the but-for test finds no single cause. Does that mean nobody is responsible? And why do the 47 residual cases become "open" as soon as any log is missing?
   *Answer:* No. In an overdetermined case each fault alone was enough to deny, so removing any single one changes nothing; the but-for test fails although every contributor acted faultily. Responsibility then needs another rule (e.g., each faulty contributor answers), which is a normative choice, not a computation. The residual cases can be confirmed fault-free only by checking every contributor; with one log missing, "no fault found" can no longer be told apart from "fault hidden in the missing log". That gap is where blame can be shifted onto whoever is visible — the scapegoat barriers Cooper et al. describe.

4. **Transfer / method choice.** A company deploys a third-party general-purpose chatbot, then repurposes it to screen job applicants. Under the AI Act text read here, what changes in roles, and which records and reports would later let a forum trace a harm?
   *Answer:* Changing the intended purpose so the system becomes high-risk makes the company the provider of that high-risk system under Art. 25(1)(c); the original provider is no longer the provider of that specific system but must cooperate (Art. 25(2)). As provider it must meet Art. 16 obligations, including keeping logs under its control (Arts. 12, 19); as deployer it must assign competent human oversight and keep logs at least six months (Art. 26(2), (6)). Serious incidents go to the market surveillance authority within the Art. 73 deadlines. An affected applicant may ask for an explanation under Art. 86 and anyone may complain under Art. 85. Whether this classification applies to a real case is a legal question for qualified advice.

## Chinese terminology

| English | 中文 |
|---|---|
| accountability | 问责 |
| accountable actor | 问责主体（应负责的行为者） |
| forum | 问责论坛（质询方） |
| answerability | 可答责性 / 回答义务 |
| blameworthiness | 可归责性 |
| liability; strict liability | 法律责任；严格责任 |
| problem of many hands | 多手问题 |
| computer as scapegoat | 把计算机当替罪羊 |
| ownership without liability | 有所有权而无责任 |
| ML pipeline | 机器学习流水线 |
| pre-trained model | 预训练模型 |
| but-for test / but-for cause | “若无”检验 / “若无”原因 |
| overdetermined | 多因过度决定（每个原因单独都足以导致结果） |
| traceability; logs | 可追溯性；日志 |
| serious incident | 严重事件 |
| incident reporting | 事件报告 |
| contestability; contest a decision | 可申诉性；对决定提出申诉 |
| recourse | 补救途径（追索） |
| counterfactual explanation | 反事实解释 |
| closest possible world | 最近可能世界 |
| provider / deployer / operator | 提供者 / 部署者 / 运营者 |
| intended purpose | 预期用途 |
| substantial modification | 实质性修改 |
| market surveillance authority | 市场监督机构 |
| value chain | 价值链 |
| human oversight | 人类监督 |
| data subject | 数据主体 |

(Existing zh articles use 问责, 提供者, 部署者/部署方, 高风险, 申诉; keep 部署者 as in `ai-risk-management`.)

## Outline for the six sections

1. **intuition** — Plain summary: accountability means someone identifiable must explain and answer for an AI outcome to people who can question them and impose consequences. A loan wrongly refused after passing through a data vendor, a model developer, a deploying bank and a human operator: everyone can point at someone else. That is the many-hands problem. Preview: barriers, tools (logs, incident reports, explanations), a toy that traces errors.
2. **theory** — Bovens's actor–forum relation as read by Cooper et al.; four parameters; blame vs relation; the four barriers updated for ML (claims 9–15); accountable vs liable and the strict-liability argument (claim 17, attributed); contestability and recourse with Wachter et al. (claims 18–25) and Equation 2; the AI Act's role and traceability provisions (claims 26–37), dated 12 July 2024, with the note on consolidated text (claim 38). State that the counterfactual explanation is non-causal and differs from the published `counterfactuals` article.
3. **implementation** — the synthetic pipeline; the but-for definition; the attribution table; the recourse example with hand check. Disclose seed and the post-run revision.
4. **limitations** — toy logs are perfect and single-owner; but-for fails for overdetermination; responsibility rules are normative; Wachter et al.'s GDPR reading is dated 2017–18 and is theirs; counterfactuals can mislead when variables depend on each other; the AI Act text describes obligations, not how they are enforced; Wieringa 2020, Bovens and Nissenbaum 1996 were not read directly; no liability law was read.
5. **exercises** — the four above.
6. **research** — Nissenbaum 1996 → Cooper et al. 2022 (FAccT); Wachter et al. 2017–18 (counterfactual explanations); the AI Act adopted 13 June 2024 and published 12 July 2024; open questions the authors name: how to justify concrete values for the four parameters, stage-wise auditing (`ai-audits`), documentation (`model-cards`), and see also `eu-ai-act`, `global-ai-governance`.

**Links to published articles:** /en/wiki/responsible-ai/, /en/wiki/ai-risk-management/, /en/wiki/public-sector-ai/, /en/wiki/ml-incident-response/, /en/wiki/counterfactuals/, /en/wiki/human-ai-teaming/, /en/wiki/algorithmic-discrimination/, /en/wiki/ml-observability/ (zh: /zh/wiki/…). **Inline code only:** `eu-ai-act`, `ai-audits`, `model-cards`, `global-ai-governance`.

## Pitfalls for the writer

- Do not say Wieringa, Bovens or Nissenbaum 1996 were read; attribute Bovens and Nissenbaum to Cooper et al.'s account.
- The strict-liability point is Cooper et al.'s policy argument, not law. Do not say any jurisdiction applies strict liability to AI.
- The 94% detector is the authors' hypothetical.
- Wachter et al.'s GDPR conclusions are dated (2017–18) and are their interpretation; do not present them as current law or as a court's view.
- Wachter's counterfactual explanations are not causal claims; they describe how the model's output depends on inputs.
- AI Act: say "the text published on 12 July 2024 says"; do not state when obligations apply or that anyone has been fined. Art. 86 covers only Annex III systems (except point 2) and only where Union law does not already provide the right.
- The example's numbers come from invented fault sizes; never present them as rates for real pipelines. Say seed 0 was not tuned and that the classification was revised after the first run.
- Avoid "至关重要" in Chinese; avoid bare dollar signs; money as "EUR 15 000 000" or "1500 万欧元".

## Checker corrections (independent check, 2026-12-06)

- Claim 27 (Art. 25(2)): the duty of the initial provider to cooperate and hand over information does not apply where that provider has clearly specified that its AI system is not to be changed into a high-risk system (last sentence of Art. 25(2)). The article now states this exception in the theory section and in exercise 4.
- Claim 37 (Art. 99(4)): the 3% ceiling applies "if the offender is an undertaking" and refers to total worldwide annual turnover for the preceding financial year; the article now says so.
- Claim 38: on re-fetch (2026-12-06) the Service Desk pages for Articles 12, 26 and 73 carry no NEW or AMENDED marks, as stated; the Article 86 page returned HTTP 429 twice and was not re-checked by the checker. The Article 99 page also marks paragraph 1 AMENDED and a new paragraph 6a NEW; the article mentions only point (da), which is correct as far as it goes.
