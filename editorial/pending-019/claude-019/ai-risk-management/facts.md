# ai-risk-management — fact sheet (batch 019)

## Scope

**This article answers:** how organisations manage the risks of AI systems in a structured way: what "risk" means in the NIST AI Risk Management Framework 1.0 (probability × magnitude of consequence), its four functions (Govern, Map, Measure, Manage) and seven trustworthiness characteristics; how risks are identified, scored on likelihood and impact, ranked, treated (mitigate, transfer, avoid, accept) and tracked as residual risk; the limits of ordinal risk matrices and how a quantitative Monte Carlo estimate of annual loss complements them; how the EU AI Act sorts AI uses into risk categories (described from the consolidated text displayed on the Commission's AI Act Service Desk and the Commission's summary page, without legal conclusions); and how impact assessments and internal audits (Raji et al.'s SMACTR, the Act's fundamental-rights impact assessment) fit in. A synthetic risk register for a billing-support chatbot shows scoring, a 5×5 matrix, residual risk, a tolerance check, a Monte Carlo loss distribution and a ranking comparison.

**Neighbouring topics (catalogue IDs):**
- Published, link: `ml-incident-response`, `stress-testing`, `slice-evaluation`, `ml-monitoring`, `evaluation-reporting`, `dataset-documentation`, `robot-safety`, `public-sector-ai`, `clinical-prediction`, `credit-modeling`, `human-ai-teaming`, `privacy-engineering`.
- Batch-019 siblings, inline code only: `responsible-ai` (principles and practice), `application-failure-analysis` (FMEA of failures; being written in parallel), `build-buy-decisions` (third-party risk), `fairness-definitions`, `ai-privacy`, `membership-inference`.
- Later catalogue topics, inline code only: `eu-ai-act` (the law itself in depth), `ai-audits`, `ai-accountability`, `ai-red-teaming`, `global-ai-governance`.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `nist-ai-rmf-2023-scoped-019` (reused row, byte-identical to build-buy-decisions) | NIST AI 100-1, "Artificial Intelligence Risk Management Framework (AI RMF 1.0)", January 2023, PDF (48 PDF pages) from nvlpubs.nist.gov, pdftotext. For this topic I read the whole document: front matter and update schedule, executive summary, Part 1 §§1–4 (framing risk; risk measurement, tolerance, prioritization, organizational integration; audience; trustworthiness characteristics §§3.1–3.7; effectiveness), Part 2 §5 Core (Govern, Map, Measure, Manage with Tables 1–4) and §6 profiles, Appendices A–D. Figures read only through captions. Cited by section, page and subcategory. |
| `eu-ai-act-service-desk-scoped-019` (new) | European Commission AI Act Service Desk, "AI Act Explorer" pages for Article 5 (prohibited AI practices), Article 6 (classification rules for high-risk AI systems), Article 9 (risk management system), Article 27 (fundamental rights impact assessment) and Article 50 (transparency obligations), fetched 2026-12-04. Each page states the text is "based on the EUR-Lex consolidated version of the AI Act as at 27 July 2026", marking passages added or amended by the Digital Omnibus on AI. Read the full article texts and the non-binding summaries. Not read: other articles, annexes (Annex III list only through Art. 6 and the Commission summary), recitals. The Official Journal text on EUR-Lex was NOT read: eur-lex.europa.eu returned an automated-access challenge (HTTP 202, empty body), so it was left unread. |
| `ec-ai-act-overview-scoped-019` (new) | European Commission, Shaping Europe's digital future, "AI Act" policy page (digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai), fetched 2026-12-04, read in full. Used only for: Regulation (EU) 2024/1689; risk-based approach with four levels (unacceptable, high, transparency, minimal or no risk) and the examples given; entered into force 1 August 2024. The page is a live summary that also reports later events (after 2026-09-04) — those are NOT used. |
| `raji-internal-audit-2020-scoped-019` (reused row, byte-identical to application-failure-analysis) | arXiv:2001.00973v1, whole body read as pdftotext. Used: §1 (internal audits before deployment; may lead to abandoning a product), §2 (reliability vs societal harm), §2.4 (external auditors see outputs only), §3.1.3 (FMEA), §3.2.2 (intended use determines risk class in medical devices), §3.4 (risk register built by asking "what could go wrong"; risk-only governance criticised for missing profound impacts), §4 (SMACTR), §4.2.2 (social impact assessment), §4.5.2 (ethical risk analysis chart: likelihood from adversarial testing, severity from social impact assessment, high/mid/low), §4.6.2 (risk threshold under which risk is tolerable), §5 (limits). |

Not read (not cited): ISO/IEC 42001 — iso.org returned a bot check (HTTP 403) and no other open official description was read, so the article does not describe it beyond saying it was not read; ISO 31000 and ISO Guide 73 (cited only as NIST quotes them); the NIST AI RMF Playbook; the EUR-Lex Official Journal text (see above); Cox's and others' critiques of risk matrices (not read — the article demonstrates the ranking issue only through its own toy and does not cite them); the Commission's guidelines on high-risk classification.

## Key claims

1. In the AI RMF, risk is the composite measure of an event's probability and the magnitude of its consequences; for negative impacts it is a function of the harm and the likelihood of occurrence (adapted from ISO 31000:2018 and OMB A-130). [nist §1.1 p. 4]
2. The AI RMF is voluntary, rights-preserving, non-sector-specific and use-case agnostic; it was directed by the National AI Initiative Act of 2020. [nist Exec. Summary p. 2]
3. Measurement challenges: third-party software, hardware and data; tracking emergent risks; lack of reliable metrics (metrics can be oversimplified, gamed, lack nuance); risk differs by lifecycle stage; lab vs real-world; inscrutability; human baseline. Inability to measure a risk does not imply it is high or low. [nist §1.2.1 pp. 5–6]
4. The AI RMF does not prescribe risk tolerance; tolerance is contextual and may be set by law, policy or the organisation. [nist §1.2.2 p. 7]
5. Eliminating negative risk entirely can be counterproductive; where risk is unacceptable (imminent significant impacts, severe harm occurring, catastrophic risk), development and deployment should cease safely until managed. [nist §1.2.3 pp. 7–8]
6. Residual risk is risk remaining after treatment (ISO Guide 73); documenting it informs end users. MANAGE 1.4 defines negative residual risks as "the sum of all unmitigated risks" to be documented. [nist §1.2.3 p. 8; Table 4 p. 32]
7. AI risks should be integrated into enterprise risk management with cybersecurity and privacy. [nist §1.2.4 p. 8]
8. Seven trustworthiness characteristics: valid and reliable (the base); safe; secure and resilient; accountable and transparent (relates to all); explainable and interpretable; privacy-enhanced; fair with harmful bias managed. Trade-offs are usual. [nist §3 p. 12; Fig. 4 caption]
9. Four functions: GOVERN (cross-cutting culture, policies, accountability), MAP (context; informs a go/no-go decision), MEASURE (quantitative, qualitative or mixed methods; TEVV), MANAGE (allocate resources, respond, recover, communicate). Actions are not a checklist or ordered steps; after GOVERN most users start with MAP. [nist §5 pp. 20–21; §5.2 p. 25]
10. GOVERN 1.6: mechanisms to inventory AI systems; GOVERN 1.7: safe decommissioning; GOVERN 2.3: executive leadership takes responsibility for AI risk decisions. [nist Table 1 pp. 22–23]
11. MAP 1.5: organisational risk tolerances are determined and documented; MAP 5.1: likelihood and magnitude of each identified impact are identified and documented, based on expected use, past uses, public incident reports, external feedback or other data. [nist Table 2 pp. 26–27]
12. MEASURE 1.1: metrics selected starting with the most significant risks; risks that cannot be measured are documented. MEASURE 1.3: internal experts not on the front-line team and/or independent assessors. MEASURE 2.6: residual negative risk does not exceed tolerance; system can fail safely. [nist Table 3 pp. 29–30]
13. MANAGE 1.2: treatment prioritised by impact, likelihood and available resources; MANAGE 1.3: responses include mitigating, transferring, avoiding or accepting; MANAGE 2.4: mechanisms to supersede, disengage or deactivate. [nist Table 4 p. 32]
14. Profiles: use-case, temporal (current vs target) and cross-sectoral; comparing current and target profiles reveals gaps. [nist §6 pp. 33–34]
15. NIST plans a formal review with community input no later than 2028. [nist, Update Schedule]
16. Appendix B lists AI-specific risks, e.g. data not representative, ground truth unavailable, datasets becoming stale, difficulty predicting failure modes of large pre-trained models, more frequent maintenance due to drift. [nist App. B p. 38]
17. The Commission summarises the AI Act (Regulation (EU) 2024/1689) as defining four levels of risk: unacceptable (prohibited), high, transparency, and minimal or no risk (no new rules); it entered into force on 1 August 2024. [ec overview]
18. Commission examples of high-risk use cases include safety components in critical infrastructure, education (exam scoring), employment (CV sorting), access to essential services (credit scoring), law enforcement, migration and border control, administration of justice. Examples of minimal risk: AI-enabled video games, spam filters. [ec overview]
19. Article 5(1) lists prohibited practices; in the original points (a)–(h) these include manipulative or deceptive techniques causing significant harm, exploiting vulnerabilities, social scoring with detrimental treatment, criminal-offence risk prediction based solely on profiling, untargeted scraping for facial recognition databases, emotion inference in workplaces and education (with medical/safety exceptions), biometric categorisation to infer sensitive traits, and real-time remote biometric identification in public spaces for law enforcement except for listed objectives. The consolidated text as at 27 July 2026 adds points (ba) and (bb) (marked NEW); the Service Desk summary says these apply from 2 December 2026. [service desk, Art. 5]
20. Article 6: an AI system is high-risk if (a) it is a safety component of, or itself, a product covered by Annex I legislation and (b) that product requires third-party conformity assessment; systems listed in Annex III are also high-risk, unless they do not pose a significant risk of harm (narrow procedural task, etc.) — but an Annex III system that profiles natural persons is always high-risk; a provider who considers an Annex III system not high-risk must document that assessment. [service desk, Art. 6(1)–(4)]
21. Article 9 requires a risk management system for high-risk AI systems: a continuous iterative process across the lifecycle with steps (a) identify and analyse known and reasonably foreseeable risks to health, safety or fundamental rights; (b) estimate and evaluate risks under intended use and reasonably foreseeable misuse; (c) evaluate other risks from post-market monitoring data; (d) adopt targeted measures. Residual risk per hazard and overall must be judged acceptable; testing against prior defined metrics and probabilistic thresholds; consideration of persons under 18 and other vulnerable groups. [service desk, Art. 9(1)–(9)]
22. Article 27 requires certain deployers (bodies governed by public law, private entities providing public services, and deployers of certain Annex III point 5(b)–(c) systems) to perform a fundamental rights impact assessment before first use, describing processes, period and frequency, affected groups, specific risks of harm, human oversight, and measures if risks materialise. [service desk, Art. 27(1)–(2)]
23. Article 50 requires providers to ensure people are informed they are interacting with an AI system (unless obvious), machine-readable marking of synthetic content, and disclosure of deep fakes by deployers, with exceptions. [service desk, Art. 50(1)–(4)]
24. Raji et al. separate auditing for reliability from auditing for societal harm: a system can pass engineering QA without meeting declared ethical expectations. [raji §2]
25. Raji et al.: most internal audit functions outside heavily regulated industries take a risk-based approach, asking "what could go wrong" at each step to build a risk register; governance based solely on risk has been criticised for failing to anticipate the most profound impacts (the 2008 financial crisis example). [raji §3.4]
26. Raji's ethical risk analysis chart combines likelihood (from failures in adversarial testing) and severity (from the social impact assessment and interviews) into high, mid or low priority. [raji §4.5.2]
27. Raji et al.: in safety engineering a risk threshold is usually defined under which risk is tolerable; similar standards could be developed for ethics, though this is hard (e.g. how close to parity is acceptable). [raji §4.6.2]
28. Raji et al.: the intended use of a medical device determines its risk class (tongue depressor Class I vs brain implant Class III); the same algorithm can have different risk profiles depending on intended use. [raji §3.2.2]
29. Internal auditors share organisational interests with the audit target; internal audits are one part of a broader system of checks. [raji §5]

## Equations

$$S_i=L_i\times I_i,\qquad L_i,I_i\in\{1,\dots,5\}$$

Ordinal risk score (common practice; scales and bands are our choice; Raji's chart uses high/mid/low; NIST defines risk as a composite of probability and magnitude without prescribing a formula).

$$\mathrm{EAL}=\mathbb E\Big[\sum_i\sum_{k=1}^{N_i}X_{ik}\Big]=\sum_i\lambda_i\,e^{\mu_i+\sigma_i^2/2},\qquad N_i\sim\mathrm{Poisson}(\lambda_i),\; X_{ik}\sim\mathrm{LogNormal}(\mu_i,\sigma_i)$$

Expected annual loss of a compound Poisson–lognormal model; $\lambda_i$ events per year, $e^{\mu_i}$ median loss per event, $\sigma_i$ log-sd. In the code the yearly rate is itself drawn from a gamma distribution with mean $\lambda_i$ (shape 4), which widens the spread but leaves the mean unchanged. Model and parameters ours.

## Worked example (example.py output; seed 19, 20 000 years; all invented)

- Register (L, I, score, band → treatment → L', I', residual): R1 wrong refund 4,3,12 high → mitigate 2,3,6; R5 minority languages 4,3,12 high → 3,2,6; R2 data leak 2,5,10 high → 1,5,5; R9 formatting errors 5,2,10 high → accept 10 ESCALATE; R6 outage 3,3,9 medium → accept 9 ESCALATE; R7 over-trust 3,3,9 → 2,3,6; R4 injection 2,4,8 → 1,3,3; R8 no disclosure 2,4,8 → avoid 1,4,4; R3 toxic 3,2,6 → 2,2,4. Tolerance: residual > 6 escalated.
- Sum of scores 84 → 53; high-band risks 4 → 1.
- Same score 10: R2 EAL 92.4 $k vs R9 9.1 $k.
- Monte Carlo before: mean 331.2 (exact 333.9, s.e. 2.4), median 249.7, 90% range 99.5–800.2, 99th pct 1744.4, P(>200) 0.657. After: mean 134.2 (exact 133.9, s.e. 1.6), median 97.5, 90% range 34.5–298.9, 99th pct 848.5, P(>200) 0.114.
- Ranking: by score R1, R5, R2, R9, R6, R7, R4, R8, R3; by EAL R2 92.4, R1 79.1, R5 37.5, R4 33.0, R7 29.7, R6 25.6, R8 16.5, R3 11.0, R9 9.1.
- Treatment net benefit ($k/yr): R1 37.8 (cut 52.8, cost 15), R2 51.6, R3 2.5, R4 18.4, R5 12.0, R7 10.8, R8 13.9 — all positive in this toy.

## Exercises

1. (Understanding) What do the four NIST functions do, and why is Govern drawn differently? — Answer: Map sets context and identifies risks; Measure analyses and tracks them; Manage prioritises and treats them; Govern is cross-cutting (policies, roles, culture, tolerance) and informs the others. [nist §5]
2. (Hand calculation) A risk occurs 0.5 times a year with median loss 40 $k and log-sd 1.0. Mitigation cuts the rate to 0.2 and the median to 20 $k and costs 8 $k/yr. Compute EAL before/after and the net benefit. — Answer: $e^{0.5}\approx1.6487$; before $0.5\times40\times1.6487=33.0$; after $0.2\times20\times1.6487=6.6$; cut 26.4; net 18.4 (matches R4).
3. (Boundary) Two risks both score 10. Are they equally urgent? — Answer: not necessarily; the ordinal product hides scale. In the toy R2 (2×5) has EAL 92.4 $k and R9 (5×2) 9.1 $k; and some harms (privacy, rights) are not captured by money at all (NIST MAP 3.2 non-monetary costs). Look at the distribution, the tail and who bears the harm.
4. (Evidence/law reading) A team says "our CV-screening tool is minimal risk because it only ranks candidates." What does the Commission summary and Art. 6 say, without drawing a legal conclusion? — Answer: the Commission lists employment tools such as CV sorting among high-risk use cases; Art. 6(3) allows exceptions for Annex III systems not posing significant risk, but an Annex III system that profiles natural persons is always high-risk, and a provider claiming the exception must document its assessment. Whether the exception applies is a legal question for qualified advice.
5. (Transfer) Design a risk process for a hospital triage model using the sources. — Answer: Govern: assign an accountable owner, set tolerance, inventory; Map: intended use (intended use drives risk class, Raji §3.2.2), affected groups, likelihood and magnitude (MAP 5.1); Measure: slice metrics and stress tests, independent assessors (MEASURE 1.3); Manage: treatments, residual risk documented (MANAGE 1.4), deactivation path (MANAGE 2.4), incident response; audit per SMACTR before launch.

## Chinese terminology

risk management 风险管理; AI Risk Management Framework AI 风险管理框架; Govern/Map/Measure/Manage 治理/映射/度量/管理; trustworthiness characteristics 可信特征; valid and reliable 有效且可靠; secure and resilient 具备安全保障且有韧性; accountable and transparent 可问责且透明; explainable and interpretable 可解释且可理解; privacy-enhanced 隐私增强; fair with harmful bias managed 公平且有害偏差受控; likelihood 可能性; impact 影响; risk register 风险登记册; risk matrix 风险矩阵; risk tolerance 风险容忍度; residual risk 剩余风险; treatment 风险处置; mitigate/transfer/avoid/accept 缓解/转移/规避/接受; expected annual loss 年期望损失; Monte Carlo 蒙特卡洛; Poisson 泊松; lognormal 对数正态; tail 尾部; percentile 分位数; impact assessment 影响评估; fundamental rights impact assessment 基本权利影响评估; internal audit 内部审计; FMEA 失效模式与影响分析; high-risk AI system 高风险 AI 系统; prohibited practices 禁止的做法; transparency obligations 透明度义务; conformity assessment 合格评定; post-market monitoring 上市后监测; TEVV 测试、评估、验证与确认.

## Pitfalls for the writer

- The AI RMF is voluntary and law-agnostic; do not present it as a legal requirement.
- EU AI Act: describe categories and article contents only; no statements about whether a given system is covered or about current application dates beyond what the dated sources state; say the article does not give legal advice. Avoid timelines except entry into force (1 Aug 2024) and the consolidated-text date (27 July 2026).
- "Four levels" is the Commission's summary framing; the regulation's articles are organised as prohibited practices, high-risk systems, transparency obligations, GPAI models.
- ISO/IEC 42001 was not read; do not describe its content.
- L×I scoring, bands, tolerance 6, Monte Carlo model and all numbers are ours and invented.
- Raji's chart is high/mid/low, not a product formula.

## Checker corrections (2026-12-04)

- Claim 26: Raji et al. §4.5.2 call the result a "severity indication" of high, mid or low, not a priority label as such; the article now says each risk gets a rating of high, mid or low.
- Claim 1: the harm version of the definition is adapted from OMB Circular A-130, the composite definition from ISO 31000:2018; the article now attributes the two separately.
- Article 6: the "profiling is always high-risk" rule applies to Annex III systems (Art. 6(3), last subparagraph); the article text and exercise 4 now say "an Annex III system that profiles people".
- The Commission policy page states it was last updated on 27 November 2026; only long-standing content (Regulation 2024/1689, the four-level summary and its examples, entry into force on 1 August 2024) is used, as before. The same page says the "AI Omnibus" amending regulation entered into force on 27 July 2026, which matches the Service Desk consolidation date.
