# misuse-dual-use — fact sheet (batch 020)

## Scope

**This article answers:** what "dual use" means for AI (the same systems and knowledge serve beneficial and harmful ends) and what "malicious use" or "misuse" covers; what the 2018 Malicious Use of AI report said (properties that make AI security-relevant, three changes to the threat landscape, three security domains, four recommendations, four priority research areas), as stated; how evidence on misuse is assessed through marginal risk (Kapoor et al. 2024's six-step framework; NTIA's three conditions) and why uplift evidence is hard to get; how release decisions trade openness against control (Solaiman 2023's six-level gradient, structured access, staged release, safety controls); and policy responses only as described by dated sources read (Brundage 2018 recommendations; Kapoor 2024 recommendations; NTIA July 2024 report). Safety rule: no capability details in any domain; misuse vectors are named only as the sources list them; the toy is an abstract three-step pathway with invented numbers.

**Neighbouring topics (catalogue IDs):**
- Published, link: `open-models-history` (what releases shared; do not repeat release histories), `responsible-ai`, `ai-risk-management` (risk registers and the NIST framework; this article is about intentional misuse specifically), `cybersecurity-ai` (security tooling), `adversarial-examples`, `data-poisoning` (attacks on AI, which Brundage lists as a new vulnerability class), `model-extraction` (stealing models, a release-security issue), `statistical-power` (power of uplift studies), `monte-carlo-integration`.
- Batch-020 siblings, inline code only: `ai-red-teaming` (pair sibling: how failures are searched for), `deepfakes`, `provenance-watermarking`, `global-ai-governance`, `eu-ai-act`, `ai-accountability`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `brundage-malicious-use-ai-2018-scoped-020` (new) | Brundage, Avin, Clark, Toner, Eckersley, Garfinkel, Dafoe, Scharre, Zeitzoff, Filar, Anderson, Roff, Allen, Steinhardt, Flynn, Ó hÉigeartaigh, Beard, Belfield, Farquhar, Lyle, Crootof, Evans, Page, Bryson, Yampolskiy, Amodei, "The Malicious Use of Artificial Intelligence: Forecasting, Prevention, and Mitigation", February 2018 report, arXiv:1802.07228 (v1 20 Feb 2018; v2 1 Dec 2024, same report PDF dated February 2018). pdftotext read: Executive Summary (pp.3–7); Contents; Introduction incl. Scope and Related Literature (pp.9–11); General Framework: AI Capabilities (pp.12–15), Security-Relevant Properties of AI (pp.16–17), the opening of General Implications incl. Expanding Existing Threats and the start of Introducing New Threats (pp.18–20); Interventions: Recommendations #1–#4 and Priority Areas for Further Research (pp.50–57); Strategic Analysis (pp.58–63) and Conclusion (pp.64–65), read in the extracted text, where margin notes are interleaved. Not read: Scenarios (pp.23–29), Security Domains (pp.30–49), the rest of General Implications, Appendices A–B, references. |
| `kapoor-open-foundation-models-2024-scoped-020` (new) | Kapoor, Bommasani, Klyman, Longpre, Ramaswami, Cihon, Hopkins, Bankston, Biderman, Bogen, Chowdhury, Engler, Henderson, Jernite, Lazar, Maffulli, Nelson, Pineau, Skowron, Song, Storchan, Zhang, Ho, Liang, Narayanan, "On the Societal Impact of Open Foundation Models", arXiv:2403.07918v1 (27 Feb 2024), position paper. pdftotext read: abstract; §1; §2 background; §3 distinctive properties; §4 benefits; §5 risks incl. §5.1 risk assessment framework, Table 1 caption and Table 2 (cybersecurity and NCII instantiations, read but used only at framework level); §6 recommendations; §7 conclusion. Not read: appendices A–B (history of the debate, row-by-row assessments), Table A1, references. Table 1 symbols did not extract cleanly; only its caption and the prose about it are used. |
| `solaiman-gradient-release-2023-scoped-020` (new) | Irene Solaiman (Hugging Face), "The Gradient of Generative AI Release: Methods and Considerations", arXiv:2302.04844v1 (5 Feb 2023), preprint. pdftotext read: abstract; §1–§9 in full (introduction, previous work, what is released, key considerations, the gradient of system access incl. §5.1–5.4, trends, safety controls and guardrails §7.1–7.5, necessary investments §8.1–8.6, conclusion). Not read: Appendix A, references; Figures 2–3 only through captions and prose. |
| `ntia-open-model-weights-2024-scoped-020` (new) | National Telecommunications and Information Administration (US Department of Commerce), "Dual-Use Foundation Models with Widely Available Model Weights", NTIA Report, July 2024, 71-page PDF from ntia.gov (PDF metadata: created 29 Jul 2024, modified 7 Aug 2024). pdftotext read: Contents; Executive Summary and Overview (pp.1–4); Glossary (pp.5–6); Background: AI Model Weights, The Spectrum of Model Openness, An Approach to Analysis of Marginal Risks and Benefits (pp.7–11); opening of Risks and Benefits (p.12); Uncertainty in Future Risks and Benefits, Summary of Risks and Benefits (pp.33–34); Policy Approaches (pp.36–40: restrict, continuously evaluate, accept or promote openness). Not read: the risk and benefit sections pp.13–32, the detailed Recommendations steps pp.40–47 (only their summary in the Overview), the appendix, footnotes. |

## Key claims

### Definitions and the 2018 report

1. Brundage et al. define "malicious use" loosely as all practices intended to compromise the security of individuals, groups or a society. [brundage p.9]
2. The report came from a workshop at the University of Oxford in February 2017 and covers AI that is available or plausible within five years, mainly machine learning; it considers only intentional attacks on, or with, AI, and excludes indirect threats such as mass unemployment and system-level threats such as a "race to the bottom" on safety. [brundage pp.10–11]
3. They call AI a dual-use area of technology: systems and the knowledge to design them can serve civilian and military, beneficial and harmful ends, in the same sense as human intelligence; it may not be possible for researchers simply to avoid producing work that can be turned to harm; for example, tools that examine software for vulnerabilities have offensive and defensive uses. [brundage p.16]
4. Other security-relevant properties they list: AI systems are often efficient and scalable; can exceed human capabilities; can increase anonymity and psychological distance; diffuse rapidly (software and findings are easy to copy, and research culture is open); and have novel unresolved vulnerabilities such as data poisoning and adversarial examples. [brundage pp.16–17]
5. Absent adequate defences, they expect three changes: expansion of existing threats (lower attack costs expand the set of actors, the rate of attacks and the set of targets), introduction of new threats (tasks impractical for humans; attacks on AI systems themselves), and a change in the typical character of threats (more effective, finely targeted, hard to attribute, exploiting AI vulnerabilities). [brundage pp.4–5; p.18]
6. They structure the analysis by three domains: digital, physical and political security. [brundage pp.5–6]
7. Their four high-level recommendations: (1) policymakers should collaborate closely with technical researchers to investigate, prevent and mitigate malicious uses; (2) AI researchers and engineers should take the dual-use nature of their work seriously, let misuse considerations influence research priorities and norms, and reach out when harmful applications are foreseeable; (3) best practices should be imported from fields with more mature methods for dual-use concerns, such as computer security; (4) the range of stakeholders and domain experts involved should be expanded. [brundage p.4; pp.51–52]
8. Recommendation 1 also asks policymakers to avoid measures that impede research unless they bring commensurate benefits; recommendation 3's example is extensive use of red teaming. [brundage pp.51–52]
9. Four priority research areas: learning from and with the cybersecurity community (red teaming, formal verification, responsible disclosure of AI vulnerabilities, security tools, secure hardware); exploring different openness models (pre-publication risk assessment in areas of special concern, central access licensing, sharing regimes that favour safety and security, lessons from other dual-use technologies); promoting a culture of responsibility (education, ethical statements and standards, whistleblowing measures, nuanced narratives); developing technological and policy solutions (privacy protection, coordinated use of AI for public-good security, monitoring of AI-relevant resources, other legislative and regulatory responses). [brundage pp.6–7; pp.52–57]
10. On openness they stress clear reasons to favour it, say misuse concerns should not be used as an excuse to reduce openness more than required (for example when the real motive is competitiveness), and ask that any rethinking be done transparently. [brundage "Exploring Different Openness Models", within pp.52–57]
11. They analyse but do not resolve the long-term balance between attackers and defenders; the same properties that enable cheap attacks also allow scalable defences; restricting access may have uncertain effectiveness; co-authors disagree on many points, which they say should not prevent precautionary action. [brundage p.3; pp.58–63]

### Marginal risk and evidence (Kapoor et al. 2024; NTIA 2024)

12. Kapoor et al. define open foundation models as foundation models with widely available weights and list five distinctive properties: broader access, greater customizability, local adaptation and inference, inability to rescind access, and inability to monitor or moderate use. [kapoor Abstract; §3]
13. Releasing weights is irreversible: existing copies cannot be revoked, and restrictions on downstream use are hard to enforce and easy for malicious actors to ignore. [kapoor §2; §3]
14. They define marginal risk as the extent to which open models increase societal risk from intentional misuse beyond closed models or pre-existing technologies such as web search. [kapoor §1; §5]
15. Their six-step framework, based on threat modelling in computer security: threat identification (incl. actors and resources), existing risk absent open models, existing defences absent open models, evidence of marginal risk, ease of defending against new risks, and uncertainty and assumptions. [kapoor §5.1]
16. Marginal risk can be measured against other baselines, such as a restricted API release; one should not assume closed releases are intrinsically safer, since API safeguards can fail. [kapoor §5.1, step 4]
17. Applied to seven past misuse analyses, they found the risk analysis incomplete for six of seven; incomplete does not mean flawed, only that the studies alone do not show increased marginal risk. [kapoor §5.1; Table 1 caption]
18. In two instantiations, they judged the current marginal risk of open models for automated vulnerability detection to be low, with defences available (including AI for defence), and the marginal risk for digitally altered non-consensual intimate imagery to be considerable, with plausible defences hard. [kapoor §5.1; Table 2]
19. They report in a footnote that two 2024 studies found language-model access did not significantly increase access to information needed for one class of attack compared with internet access, and that information may not be the main barrier, with stronger interventions possibly lying downstream. [kapoor §5.1 fn. 4] (Those studies were not read here.)
20. Limits they state: the framework is not a complete release-decision method (it does not weigh benefits or the opportunity cost of not releasing), does not cover unknown unknowns, and does not solve coordination among actors. [kapoor §5.1]
21. Recommendations: developers of open models should be transparent about responsible-AI practices they implement and those they delegate downstream; researchers should articulate the status quo, build realistic threat models and consider the full misuse supply chain; policymakers should fund independent research and weigh compliance burdens on open developers, since obligations for downstream use are hard or impossible for them to meet; competition regulators should measure benefits. [kapoor §6]
22. NTIA's July 2024 report was mandated by the October 2023 Executive Order 14110; NTIA's request for comment in February 2024 drew 332 comments. [ntia pp.1–2]
23. NTIA defines marginal risks and benefits as those that widely available weights add compared with non-open foundation models or other technologies, and requires three conditions: a difference between open- and closed-weight dual-use models; a difference from non-AI technologies and models below the dual-use definition; and arising from future releases over and above models already released. [ntia pp.10–11]
24. NTIA notes an evidence problem: research is done on already released models, so evidence of risks that would justify restrictions might arise only after such models are released. [ntia pp.2–3; p.11]
25. NTIA considered three policy approaches (restrict availability of weights; continuously evaluate and build capacity to respond; accept or promote openness) and concluded that the government should not restrict wide availability of weights at that time, but should collect evidence, evaluate it and act on evaluations, keeping open the option of future restrictions. [ntia pp.2–4; p.36]
26. Restriction options NTIA lists include prohibitions on wide distribution, export controls, licensing, limiting access to APIs or web interfaces, structured access regimes and mandated staged release. [ntia p.36]
27. NTIA suggests leading indicators, such as capabilities of leading closed models, which tend to appear in open models within months or years. [ntia p.12; pp.2–3]

### Release decisions and structured access (Solaiman 2023)

28. Solaiman proposes six levels of access along a gradient: fully closed; gradual or staged; hosted; cloud-based or API; downloadable; fully open; based on publicised generative systems from 2018 to 2022. [solaiman Abstract; §5]
29. More open releases better enable audits and community research but are harder to control for risks; the core tension is between openness that shares power and closedness that reduces harm. [solaiman §2; §5 Fig. 1]
30. A release can include access to the model, components for risk analysis (documentation, data information, evaluations) and components for replication (training code and details). [solaiman §3]
31. Considerations: concentration of power; disparate performance and harmful social impacts; malicious use and unintentional misuse; auditability; accountability in case of harm; value judgments for gating. Limiting access can prevent some malicious uses, but systems with only query access can still be attacked. [solaiman §4]
32. Staged release example: GPT-2 was released in four sizes over nine months in 2019; Stable Diffusion's weights leaked 12 days after a hosted release in 2022. [solaiman §5.2]
33. API access is favourable for structured access: research is possible but can be tracked, and safety controls such as rate limits are easier to enforce; gating downloadable systems is unreliable but still raises barriers. [solaiman §5.3; §5.3.2]
34. Trends: language models with fewer than six billion parameters were generally towards the open end, while more powerful models, especially from large companies, tended to be closed; the most open systems came from organisations founded on openness. [solaiman Abstract; §6.1–6.2]
35. Safety controls listed: documentation (datasheets, model cards), rate limiting, safety filters, detection models, hardcoded responses, watermarking, weight encryption, retraining, bounty programmes and community moderation, platform policies, and licences such as RAIL (hard to enforce for downloadable systems); no one control is a panacea, and controls work best when deployed at release. [solaiman §7]

### Related: sharing red-team data

36. Ganguli et al. treated releasing their red team dataset as a dual-use decision: it can help build safer systems but could be used to train more harmful ones; they released it and called for a neutral forum on such decisions. [ganguli §5.2; A.5]

## Equations (our toy model, labelled as ours)

$$R=N\,(1-d)\prod_{k=1}^{3}p_k$$

$R$ expected harmful outcomes per year; $N$ attempts per year; $p_k$ the chance an attempt gets through step $k$ of an abstract pathway; $d$ the share of otherwise-successful attempts stopped by existing defences. Reading: harm needs every step to succeed and defences to fail.

$$\Delta R=N\,(1-d)\,g\,(1-p_1)\,p_2\,p_3$$

If a model closes a share $g$ of the remaining gap on step 1, $p_1\to p_1+g(1-p_1)$, the increase over the reference is $\Delta R$. Reading: the increase scales with the uplift and with how likely the other steps are; if a later step is the bottleneck, even a large uplift adds little.

## Worked example (example.py, seed 2024 fixed before the first run, not tuned; every number illustrative)

Point estimates, $N=1000$, $d=0.5$, uplift $g$ = 0 (no model), 0.15 (closed model behind an API), 0.30 (open weights):
- Know-how bottleneck ($p$ = 0.02, 0.50, 0.40): 2.00 | 16.70 | 31.40; marginal vs no model +29.40, vs closed +14.70, ratio 15.7x.
- Means bottleneck ($p$ = 0.40, 0.02, 0.40): 1.60 | 1.96 | 2.32; marginal +0.72, vs closed +0.36, ratio 1.5x.
- Downstream defence needed to bring open-weights harm back to the no-model level (know-how case): 0.968 (now 0.50).

Monte Carlo (100,000 draws; uncertain $N$, $p_k$, $d$, $g$; closed uplift = open uplift × U(0.2, 0.8)):
- Open vs no model: median +16.94, 90% interval [+1.75, +106.65], P(increase > 5) = 0.828.
- Open vs closed: median +7.89, 90% interval [+0.75, +54.93], P(increase > 5) = 0.637.
- Rank correlations with the increase: attempts +0.55, $p_1$ −0.02, $p_2$ +0.26, $p_3$ +0.32, defence −0.19, uplift +0.63.
- If uplift were known: 0.05 → median +4.21, P = 0.424; 0.25 → +21.05, 0.935; 0.50 → +42.10, 0.986.

Uplift study power (binary task, control 0.20, true with-model 0.30, two-sided 5% test): 15 per arm power 0.099, CI half-width 0.308; 50 per arm 0.211, 0.169; 200 per arm 0.643, 0.084.

Readings: the same uplift gives a 15.7x or 1.5x increase depending on where the bottleneck is; the conclusion depends on the reference point (no model vs closed model); uplift is the most influential and least known input; small uplift studies usually miss a real 10-point uplift, so "no significant difference" is weak evidence of no uplift.

## Exercises (with answers)

1. Understanding — What does "marginal" add to "risk"? Answer: it asks how much risk a release adds compared with a reference (existing technologies such as web search, or a closed model), not how much harm could be done with it at all (Kapoor §1, §5; NTIA pp.10–11). Risk that would exist anyway is not marginal.
2. Hand calculation — $N = 500$, $d = 0.6$, $p = (0.10, 0.20, 0.50)$, uplift $g = 0.2$ on step 1. Compute $R$ before, after and $\Delta R$. Answer: before $500 \times 0.4 \times 0.10 \times 0.20 \times 0.50 = 2.0$; after $p_1 = 0.10 + 0.2 \times 0.9 = 0.28$, so $R = 500 \times 0.4 \times 0.28 \times 0.1 = 5.6$; $\Delta R = 500 \times 0.4 \times 0.2 \times 0.9 \times 0.2 \times 0.5 = 3.6$.
3. Boundary — An uplift study with 15 people per arm finds no significant difference. Can we conclude the model gives no uplift? Answer: no. In the toy, a real 0.20 → 0.30 uplift is detected only 9.9% of the time at that size, and the 95% interval half-width is about 0.31. Absence of significance is weak evidence; report the interval. Also, the task measured may not be the bottleneck step.
4. Transfer / method choice — A lab must choose between hosted, API and downloadable release for a new model. Which considerations and controls apply? Answer: Solaiman's considerations (power concentration, disparate performance, misuse, auditability, accountability, gating value judgments); API access allows tracking, rate limits and revocation but limits research; downloadable allows research and local use but cannot be revoked or monitored (Kapoor §3); staged release buys time for research; marginal risk should be assessed against realistic references with Kapoor's six steps, and benefits weighed separately, since the framework does not do that.
5. Evidence judgment — A report says "the model can answer questions about a dangerous topic, so releasing it is dangerous". What is missing? Answer: Kapoor's steps 2–6: what risk exists already (information may be available elsewhere), which defences exist, evidence of marginal risk against a stated reference, how defences could adapt, and stated assumptions. Kapoor found six of seven past analyses incomplete in this sense.

## Chinese terminology

| English | Chinese |
|---|---|
| dual use | 双重用途 |
| malicious use / misuse | 恶意使用 / 滥用 |
| marginal risk | 边际风险 |
| uplift | 能力提升（uplift） |
| threat model / threat identification | 威胁模型 / 威胁识别 |
| existing risk / existing defences | 既有风险 / 既有防御 |
| open foundation model, open weights | 开放基础模型，开放权重 |
| model weights | 模型权重 |
| release, staged release | 发布，分阶段发布 |
| structured access | 结构化访问 |
| fully closed / hosted / API / downloadable / fully open | 完全封闭 / 托管访问 / API 访问 / 可下载 / 完全开放 |
| gating | 准入限制（门控） |
| rate limiting | 速率限制 |
| responsible disclosure | 负责任披露 |
| pre-publication risk assessment | 发表前风险评估 |
| offense–defence balance | 攻防平衡 |
| leading indicator | 先行指标 |
| bottleneck | 瓶颈 |
| statistical power | 统计功效 |
| confidence interval | 置信区间 |
| Monte Carlo | 蒙特卡洛 |
| rank correlation | 秩相关 |

## Pitfalls for the writer

- No capability details for any domain; name vectors only as the sources list them (e.g. Kapoor's seven vectors) and keep the toy abstract.
- Brundage 2018 is a forecast made in 2017–2018 about the next five years; present its expectations as expectations, not findings.
- Kapoor et al. is a position paper; its judgments (low marginal risk for automated vulnerability detection; considerable for NCII) are the authors' assessments at February 2024.
- The two 2024 uplift studies are cited only through Kapoor's footnote; they were not read.
- NTIA's conclusion ("not restrict at this time") is dated July 2024 and is one agency's recommendation, not law; no claim about later US policy.
- EU AI Act: Kapoor (Feb 2024) says open models are partially exempt under the "recently-negotiated" Act; do not elaborate beyond that; link sibling `eu-ai-act` as inline code.
- The toy's uplift numbers, defence rates and attempt counts are invented; the structure, not the values, is the lesson.

## Checker corrections (independent check, 2026-12-05)

- Claim 27 (NTIA leading indicators): the passage is on report p.13, not p.12 (p.12 is a section title page).
- Exercise 4 answer: Solaiman (§5.3) ties the deployer's ability to revoke access to gated, hosted access; for API access (§5.3.2) she names tracking and easier rate limiting. The article no longer lists revocation as an API property.
- Pitfall on the EU AI Act: Kapoor et al.'s remark that open foundation models are partially exempt under the recently negotiated AI Act is in §1 (Introduction), and is cited there.
- Claim 3: Brundage et al. say it "may not be possible" for researchers simply to avoid dual-use work; the hedge is kept.
- Claim 11: the co-authors' disagreement is stated generally ("many disagreements", p.63), not specifically about the offence–defence balance.
