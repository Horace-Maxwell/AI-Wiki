# eu-ai-act — fact sheet (batch 020, research step only)

Prepared 2026-12-05 by the Claude research subagent. Prose is to be written by Gemini (Neon) from this file per `GEMINI-WRITER.md`. Every fact below carries its source ID and article locator. Do not add facts that are not here. **This article describes a dated legal text and a dated consolidated version of it. It gives no legal advice, does not say which rules apply to any real system, and says nothing about enforcement, fines actually imposed, guidance, standards or codes of practice.** Always name the version: "the text published in the Official Journal on 12 July 2024" or "the consolidated text as at 27 July 2026 shown on the Commission's AI Act Service Desk". Nothing after 2026-09-04.

## Scope

**This article answers:** what Regulation (EU) 2024/1689 (the AI Act) is and how it is built: its scope and key definitions; prohibited practices; how a system becomes high-risk and what providers and deployers of high-risk systems must do; transparency obligations; general-purpose AI (GPAI) models and the systemic-risk tier; the governance bodies (AI Office, European Artificial Intelligence Board, national authorities); penalties; and the dates of application in Article 113, first as published and then as amended in the consolidated text as at 27 July 2026. A teaching toy maps invented use cases to categories under both versions and computes fine ceilings.

**Not here (neighbours, by catalogue ID):**
- Published, link: `ai-risk-management` (already explains the Commission's four-level summary, Articles 5, 6, 9 (risk management system), 27 (fundamental rights impact assessment) and 50 via the Service Desk — this article may summarise Arts. 5, 6 and 50 briefly from the Official Journal text but must link there for Art. 9 and Art. 27 and not repeat its risk-register material), `responsible-ai`, `public-sector-ai`, `algorithmic-discrimination`, `ml-incident-response`.
- Batch-020 siblings, inline code only (unpublished): `ai-accountability` (roles along the value chain, logs, serious-incident reporting, Art. 86 explanation right, contestability — keep those to one or two sentences here and point there), `ai-copyright` (Art. 53(1)(c)–(d) copyright policy and training-content summary — mention, point there), `ai-audits`, `model-cards`, `deepfakes`, `provenance-watermarking` (Art. 50 marking), `global-ai-governance` (other jurisdictions).

## Kind, level, titles, descriptions

- kind: `concept`; level: `intermediate`.
- en title: **The EU AI Act: categories, obligations, dates and penalties in Regulation (EU) 2024/1689**
- zh title: **欧盟 AI 法案：第2024/1689号条例中的类别、义务、适用日期与罚则**
- en description: The EU AI Act, Regulation (EU) 2024/1689, regulates AI systems and general-purpose AI models by what they are used for and how capable they are. Learn its prohibited practices, the two routes to high-risk status and the duties that follow, the transparency and general-purpose AI model rules, the AI Office and the Board, the fine ceilings, and the dates of application as published in 2024 and as amended in the consolidated text of 27 July 2026.
- zh description: 欧盟 AI 法案（第2024/1689号条例）按用途和能力来规制 AI 系统和通用 AI 模型。本文介绍其中禁止的做法、成为高风险系统的两条路径及随之而来的义务、透明度规则和通用 AI 模型规则、AI 办公室和人工智能委员会、罚款上限，以及2024年公布文本和2026年7月27日合并文本中的适用日期。

## Sources actually read (fetched 2026-12-05 with curl)

| ID | URL (for reference links) | What was read |
|---|---|---|
| `eu-ai-act-2024-1689-scoped-020` (reused row from `ai-copyright`, byte-identical) | https://eur-lex.europa.eu/eli/reg/2024/1689/oj | Regulation (EU) 2024/1689 of 13 June 2024, OJ L series, 12.7.2024; English XHTML from the EU Publications Office cellar (resolved from http://publications.europa.eu/resource/celex/32024R1689; converter stamp 17 Oct 2024). For this topic read: title and preamble opening; Art. 1; Art. 2; Art. 3 points (1)–(17), (47), (49), (63)–(67); Art. 4; Art. 5; Art. 6; article headings of Chapters I–XIII and Sections; Art. 12; Art. 14(1)–(3); Art. 16; Art. 19(1); Art. 25; Art. 26; Art. 50; Arts. 51–53; Art. 55; Art. 64; Art. 65; Art. 66 opening; Art. 70(1)–(5); Art. 72; Art. 73; Arts. 85–86; Art. 99(1)–(6); Art. 101(1) opening; Art. 111; Art. 113; Annex III headings and points. Not read: recitals (except the first few), Arts. 7–11, 13, 15, 17–24, 27–49, 54, 56–63, 67–69, 71, 74–84, 87–98, 100, 102–110, 112; Annexes I, II, IV–XIII. |
| `eu-ai-act-service-desk-2026-scoped-020` (new row) | https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-113 | European Commission, AI Act Service Desk, "AI Act Explorer" pages for Articles 4, 5, 6, 12, 26, 50, 51, 73, 86, 99, 111 and 113, fetched 2026-12-05. Each page says the text is based on the EUR-Lex consolidated version "as at 27 July 2026" and marks passages "NEW" or "AMENDED" by the "Digital Omnibus on AI". Read the article text and the NEW/AMENDED marks on each page; the non-binding summaries only for Arts. 4 and 111. The Service Desk FAQ on the Digital Omnibus was also read but is undated and describes a proposal; it is **not used**. |
| `ec-ai-act-overview-scoped-019` (reused row, byte-identical) | https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai | Commission "AI Act" policy page, re-fetched 2026-12-05. Used only, as the existing row allows, for: the four-level risk summary (unacceptable, high, transparency, minimal or no risk) and entry into force on 1 August 2024. The page (last updated 27 November 2026) also reports later events; **none of that is used**. |

**Not read (must not be described):** the Digital Omnibus amending regulation itself (its number, date and recitals were not read — describe the amendments only as the Service Desk's consolidated text marks them); Commission guidelines (on prohibited practices, the AI system definition, high-risk classification, GPAI obligations, transparency); the GPAI Code of Practice and the training-content template; harmonised standards; Annexes other than III; any national implementing law; any enforcement decision, fine or court case.

## Key claims

**What the law is**

1. The AI Act is Regulation (EU) 2024/1689 of the European Parliament and of the Council of 13 June 2024 "laying down harmonised rules on artificial intelligence", published in the Official Journal (L series) on 12 July 2024. It also amends several earlier EU acts. [eu-ai-act-2024-1689 title]
2. It enters into force on the twentieth day after publication and is binding in its entirety and directly applicable in all Member States. [Art. 113] The Commission states it entered into force on 1 August 2024. [ec-ai-act-overview]
3. Its stated purpose is to improve the internal market and promote human-centric and trustworthy AI while ensuring a high level of protection of health, safety and fundamental rights against harmful effects of AI systems, and supporting innovation. [Art. 1(1)]
4. It lays down: harmonised rules for placing on the market, putting into service and using AI systems; prohibitions of certain practices; requirements for high-risk systems and obligations for their operators; transparency rules for certain systems; rules for general-purpose AI models; market monitoring, surveillance, governance and enforcement; and innovation support, especially for SMEs. [Art. 1(2)(a)–(g)]
5. Scope reaches providers placing systems or GPAI models on the EU market wherever they are established, deployers in the EU, and providers and deployers in third countries where the system's output is used in the EU. [Art. 2(1)(a)–(c)]
6. Exclusions include systems used exclusively for military, defence or national-security purposes; systems or models developed and put into service solely for scientific research and development; research, testing and development before market placement (but not real-world testing); purely personal non-professional use by natural persons; and systems under free and open-source licences unless they are high-risk or fall under Art. 5 or Art. 50. [Art. 2(3), (6), (8), (10), (12)]
7. An *AI system* is a machine-based system designed to operate with varying autonomy, that may adapt after deployment, and that infers from inputs how to generate outputs such as predictions, content, recommendations or decisions that can influence physical or virtual environments. *Risk* is the combination of the probability of harm and its severity. [Art. 3(1), 3(2)]
8. A *provider* develops an AI system or GPAI model (or has it developed) and places it on the market or puts it into service under its own name or trademark; a *deployer* uses an AI system under its authority (outside personal non-professional use). [Art. 3(3), 3(4)]
9. A *general-purpose AI model* displays significant generality and can competently perform a wide range of distinct tasks and be integrated into many downstream systems, excluding models used only for research, development or prototyping before market placement. *Systemic risk* is a risk specific to high-impact capabilities of GPAI models with significant impact on the Union market. [Art. 3(63), 3(65)]
10. The Act is organised in 13 chapters: I general provisions; II prohibited AI practices; III high-risk AI systems (five sections); IV transparency obligations for certain AI systems; V general-purpose AI models; VI innovation support; VII governance; VIII EU database for high-risk systems; IX post-market monitoring, information sharing and market surveillance; X codes of conduct and guidelines; XI delegation and committee procedure; XII penalties; XIII final provisions. [chapter headings]
11. The Commission summarises the Act as defining four levels of risk: unacceptable, high, transparency, and minimal or no risk. [ec-ai-act-overview] The text itself has no "minimal risk" chapter; GPAI models are a separate track (Chapter V) about models rather than uses. (Writer: present the four levels as the Commission's summary.)
12. Article 4 requires providers and deployers to take measures to ensure, to their best extent, a sufficient level of AI literacy of their staff and others operating AI systems on their behalf. [Art. 4] In the consolidated text as at 27 July 2026 this article is marked AMENDED: providers and deployers must take measures to *support the development of* AI literacy, the obligation does not require guaranteeing any individual's level, and the Commission and Member States must support these efforts. [service-desk Art. 4]

**Prohibited practices (Article 5)**

13. Article 5(1) prohibits placing on the market, putting into service or using AI systems for: (a) subliminal, purposefully manipulative or deceptive techniques that materially distort behaviour and cause or are reasonably likely to cause significant harm; (b) exploiting vulnerabilities due to age, disability or a specific social or economic situation with such effect; (c) social scoring leading to detrimental treatment in unrelated contexts or disproportionate to the behaviour; (d) assessing the risk of a person committing a crime based solely on profiling or personality traits (with an exception for supporting human assessment based on objective, verifiable facts); (e) building or expanding facial recognition databases by untargeted scraping of facial images from the internet or CCTV; (f) inferring emotions in workplaces and education institutions, except for medical or safety reasons; (g) biometric categorisation to infer race, political opinions, trade union membership, religious or philosophical beliefs, sex life or sexual orientation (with stated exceptions); (h) real-time remote biometric identification in publicly accessible spaces for law enforcement, except where strictly necessary for listed objectives. [Art. 5(1)(a)–(h)]
14. Each use under (h) needs prior authorisation by a judicial or independent administrative authority (in urgency, requested within 24 hours), and no decision with adverse legal effect may be based solely on the system's output. [Art. 5(3)]
15. In the consolidated text as at 27 July 2026, two NEW points are added: (ba) systems that generate or manipulate realistic images, video, audio or similar material of an identifiable person's intimate parts or of an identifiable person in sexually explicit activity without that person's explicit consent; and (bb) systems that generate or manipulate child sexual abuse material within the meaning of Directive 2011/93/EU. NEW paragraphs 1a–1b limit when placing such a system on the market is prohibited (that generation is its intended purpose, or a reasonably foreseeable and reproducible outcome without adequate safeguards) and when use is prohibited (the deployer uses it for that purpose). [service-desk Art. 5] (Writer: describe in neutral legal terms only.)

**High-risk systems (Chapter III)**

16. Route 1: a system is high-risk if it is a safety component of a product, or itself a product, covered by the EU harmonisation laws in Annex I, and that product must undergo third-party conformity assessment. [Art. 6(1)] Route 2: systems listed in Annex III are high-risk. [Art. 6(2)]
17. Annex III lists eight areas: biometrics; critical infrastructure; education and vocational training; employment, workers' management and access to self-employment; access to essential private and public services and benefits; law enforcement; migration, asylum and border control; administration of justice and democratic processes. [Annex III points 1–8] Creditworthiness assessment is listed, except systems used to detect financial fraud. [Annex III 5(b)]
18. Derogation: an Annex III system is not high-risk if it does not pose a significant risk of harm, including by not materially influencing decision outcomes, where it is meant for (a) a narrow procedural task, (b) improving the result of a completed human activity, (c) detecting decision-making patterns without replacing human assessment, or (d) a preparatory task. An Annex III system that profiles natural persons is always high-risk. [Art. 6(3)]
19. A provider relying on the derogation must document its assessment before market placement and register the system (Art. 49(2)). [Art. 6(4)] The Commission was to issue guidelines with practical examples by 2 February 2026 after consulting the Board. [Art. 6(5)] (Whether and when they were issued was not checked — do not say.)
20. In the consolidated text, NEW paragraphs 6(1a)–(1c) say systems used solely for non-safety aspects such as user assistance, performance optimisation, efficiency, automation, convenience or quality control do not qualify as safety components, unless their failure would endanger health and safety, and that third-party assessment required only for non-health-and-safety reasons (e.g., radio spectrum) does not meet condition 6(1)(b). [service-desk Art. 6]
21. Section 2 sets requirements for high-risk systems: risk management system (Art. 9), data and data governance (Art. 10), technical documentation (Art. 11), record-keeping/logs (Art. 12), transparency and information to deployers (Art. 13), human oversight (Art. 14), accuracy, robustness and cybersecurity (Art. 15). [article headings; Art. 12(1); Art. 14(1)] (Arts. 9 and 27 are explained in the published `ai-risk-management`; link there.)
22. Providers must, among other things: ensure compliance with Section 2; give their name and contact address; have a quality management system (Art. 17); keep documentation and logs; ensure the conformity assessment (Art. 43) before market placement; draw up an EU declaration of conformity (Art. 47); affix the CE marking (Art. 48); register (Art. 49(1)); take corrective action (Art. 20); and demonstrate conformity on a reasoned request. [Art. 16(a)–(l)]
23. Deployers must use systems according to instructions, assign human oversight to competent, trained people with authority, ensure input data under their control is relevant and sufficiently representative, monitor operation and report risks and serious incidents, keep logs at least six months, inform workers' representatives before workplace use, and inform people that they are subject to an Annex III system that makes or assists decisions about them. [Art. 26(1), (2), (4), (5), (6), (7), (11)]
24. Providers must run post-market monitoring (Art. 72) and report serious incidents within the Art. 73 deadlines (15 days; 2 days for widespread infringement or critical infrastructure; 10 days for a death). [Art. 72(1)–(2); Art. 73(2)–(4)] (Detail belongs in `ai-accountability`.)

**Transparency obligations (Article 50)**

25. Providers must design systems that interact directly with people so that people are informed they are interacting with AI, unless obvious; providers of systems generating synthetic audio, image, video or text must mark outputs in a machine-readable format detectable as artificially generated; deployers of emotion recognition or biometric categorisation must inform exposed people; deployers of deep fakes must disclose that content is artificial (limited disclosure for evidently artistic, satirical or fictional works), as must deployers of AI-generated text published to inform the public on matters of public interest, unless it underwent human review with editorial responsibility. [Art. 50(1)–(4)]
26. In the consolidated text, Art. 50(7) (codes of practice for detecting, marking and labelling) is AMENDED; and a NEW Art. 111(4) says providers of generative systems placed on the market before 2 August 2026 must comply with Art. 50(2) by 2 December 2026. [service-desk Arts. 50, 111]

**General-purpose AI models (Chapter V)**

27. A GPAI model has systemic risk if it has high-impact capabilities evaluated with appropriate tools and benchmarks, or if the Commission so decides (ex officio or after a qualified alert from the scientific panel) using Annex XIII criteria. [Art. 51(1)]
28. A model is presumed to have high-impact capabilities when the cumulative training compute exceeds $10^{25}$ floating-point operations; the Commission may amend the thresholds by delegated act. [Art. 51(2)–(3)] (Same wording in the consolidated text, no marks.) [service-desk Art. 51]
29. A provider must notify the Commission within two weeks after the threshold is met or it becomes known it will be met, and may argue that its model, exceptionally, does not present systemic risks. [Art. 52(1)–(2)]
30. All GPAI providers must: keep technical documentation for the AI Office and national authorities (Annex XI); give downstream providers information and documentation (Annex XII); have a policy to comply with EU copyright law, including text-and-data-mining opt-outs; and publish a sufficiently detailed summary of training content using an AI Office template. [Art. 53(1)(a)–(d)] (Copyright detail: `ai-copyright`.)
31. Points (a) and (b) do not apply to models released under a free and open-source licence with public weights, architecture and usage information, but this exception does not apply to models with systemic risk. [Art. 53(2)]
32. Providers of models with systemic risk must additionally: evaluate models with state-of-the-art protocols including documented adversarial testing; assess and mitigate systemic risks at Union level; track, document and report serious incidents to the AI Office without undue delay; and ensure adequate cybersecurity. Codes of practice may be relied on to show compliance until a harmonised standard is published. [Art. 55(1)–(2); Art. 53(4)]

**Governance**

33. The *AI Office* is the Commission's function for implementing, monitoring and supervising AI systems, GPAI models and AI governance (set up by Commission Decision of 24 January 2024); references to the AI Office are construed as references to the Commission. [Art. 3(47); Art. 64(1)]
34. The *European Artificial Intelligence Board* has one representative per Member State (three-year term, renewable once); the European Data Protection Supervisor is an observer; the AI Office attends without voting and provides the secretariat; a Member State representative chairs it. It advises and assists the Commission and Member States to apply the Regulation consistently. [Art. 65(1)–(3), (8); Art. 66]
35. The Act also creates an advisory forum (Art. 67) and a scientific panel of independent experts (Art. 68). [article headings] Each Member State must designate at least one notifying authority and at least one market surveillance authority, acting independently and impartially, and one market surveillance authority as single point of contact. [Art. 70(1)–(2)]

**Penalties**

36. Member States lay down penalties, which must be effective, proportionate and dissuasive and take account of SMEs' interests. [Art. 99(1)]
37. Fine ceilings: violating Art. 5 prohibitions — up to EUR 35 000 000 or, for an undertaking, 7% of total worldwide annual turnover of the preceding financial year, whichever is higher [Art. 99(3)]; violating listed operator obligations (providers Art. 16, authorised representatives, importers, distributors, deployers Art. 26, notified bodies, transparency Art. 50) — EUR 15 000 000 or 3% [Art. 99(4)]; supplying incorrect, incomplete or misleading information to notified bodies or authorities — EUR 7 500 000 or 1% [Art. 99(5)]. For SMEs, including start-ups, each ceiling is whichever of the two is *lower*. [Art. 99(6)]
38. The Commission may fine GPAI model providers up to 3% of worldwide annual turnover or EUR 15 000 000, whichever is higher, for intentional or negligent infringements and listed failures. [Art. 101(1)]
39. In the consolidated text, Art. 99 is AMENDED: para. 1 mentions administrative fines and small mid-cap companies (SMCs); NEW point (da) adds Art. 25(2) and (4) value-chain obligations to the 99(4) list; NEW para. 6a gives SMCs the lower-of-the-two rule for paras. 4 and 5. The amounts in paras. 3–5 are unchanged. [service-desk Art. 99]

**Dates of application**

40. As published (OJ 12 July 2024): the Regulation applies from 2 August 2026, except: Chapters I and II (general provisions incl. AI literacy, and prohibitions) from 2 February 2025; Chapter III Section 4 (notifying authorities and notified bodies), Chapter V (GPAI), Chapter VII (governance), Chapter XII (penalties) and Art. 78 from 2 August 2025, except Art. 101 (GPAI fines); Art. 6(1) and the corresponding obligations from 2 August 2027. [Art. 113]
41. Transition, as published: GPAI models placed on the market before 2 August 2025 must comply by 2 August 2027; high-risk systems already on the market before 2 August 2026 fall under the Regulation only if significantly changed in design from then on, but those intended for public authorities must comply by 2 August 2030; components of large-scale EU IT systems in Annex X placed before 2 August 2027 must comply by 31 December 2030. [Art. 111(1)–(3)]
42. In the consolidated text as at 27 July 2026, Art. 113 is AMENDED: the new Art. 5 points (ba) and (bb) and paras. 1a–1b apply from 2 December 2026; Chapter III Sections 1–3 (except Art. 6(5)) apply from 2 December 2027 for systems that are high-risk under Art. 6(2) and Annex III, and from 2 August 2028 for those under Art. 6(1) and Annex I; a NEW point (d) applies Arts. 102–110 from 27 July 2026. Point (b) (2 August 2025) is unchanged. [service-desk Art. 113]
43. Art. 111(2) is AMENDED to refer to "the date of application of Chapter III referred to in Article 113" instead of 2 August 2026; the 2 August 2030 deadline for public-authority systems and Art. 111(3) are unchanged. [service-desk Art. 111]

## Equations

Fine ceiling (Art. 99(3)–(6)), the same in both languages:

$$F_{\max}=\begin{cases}\max\bigl(A,\;p\cdot T\bigr) & \text{undertaking}\\[2pt] \min\bigl(A,\;p\cdot T\bigr) & \text{SME, incl. start-up}\end{cases}$$

Symbols: $A$ the fixed amount (EUR 35 000 000, 15 000 000 or 7 500 000), $p$ the percentage (7%, 3% or 1%), $T$ total worldwide annual turnover of the preceding financial year. Plain reading: for most firms the ceiling is whichever is larger, the fixed sum or the turnover share; for SMEs it is whichever is smaller. This is only a ceiling; Art. 99(7) lists circumstances authorities weigh when setting an actual fine (not read in detail).

GPAI systemic-risk presumption (Art. 51(2)):

$$C_{\text{train}}>10^{25}\ \text{FLOP}\;\Rightarrow\;\text{presumed high-impact capabilities}$$

Plain reading: a model trained with more than ten to the twenty-five floating-point operations is presumed to have high-impact capabilities; the provider may argue otherwise and the Commission may also designate models below it.

## Worked example (example.py → example.stdout.txt)

Teaching toy, not legal analysis; standard library only, deterministic (no randomness), runs instantly.

- Twelve invented use cases (U1–U12) are described by a few flags (prohibited practice type, Annex III area, profiling, narrow procedural task, fraud detection, Annex I product with third-party assessment, interacts with people, generates content, GPAI training compute). Rules encoded from Arts. 5, 6, 50, 51, 53, 55 and Annex III; each case gets a category, the main articles and the date its main obligations apply, once under the 2024 text and once under the consolidated text as at 27 July 2026.
- Printed table (quote these): U1 workplace emotion inference → prohibited, 2025-02-02 under both. U2 applicant ranking with profiling and U3 consumer credit scoring → high-risk (Annex III), **2026-08-02** (2024 text) vs **2027-12-02** (consolidated). U4 flagging duplicate job applications (narrow procedural, no profiling) → not high-risk via Art. 6(3) (must document and register), same dates as U2. U5 payment-fraud detection → minimal (only Art. 4), because Annex III 5(b) excludes fraud detection. U6 Annex I product safety component with third-party check → high-risk (Annex I), **2027-08-02** vs **2028-08-02**. U7 chatbot → transparency Art. 50(1); U8 marketing image generator → transparency Art. 50(2); both 2026-08-02. U9 an app made to sexualise real people without consent → transparency Art. 50(2) under the 2024 text but **prohibited under Art. 5(1)(ba) from 2026-12-02** in the consolidated text. U10 spam filter → minimal. U11 GPAI at 3×10^24 FLOP → GPAI (Art. 53), 2025-08-02. U12 GPAI at 2×10^25 FLOP → GPAI with systemic risk (Arts. 51(2), 52(1), 53, 55), 2025-08-02.
- Rows that differ between the two texts: **U2, U3, U4, U6, U9** (5 of 12). Category counts under the consolidated text: 6(3)-exempt 1, GPAI 1, GPAI-systemic 1, high-risk-I 1, high-risk-III 2, minimal 2, prohibited 2, transparency 2.
- Fine ceilings printed (EUR, by turnover 50M / 400M / 2000M): Art. 5 tier 35.0M / 35.0M / 140.0M; Art. 99(4) tier 15.0M / 15.0M / 60.0M; Art. 99(5) tier 7.5M / 7.5M / 20.0M. SME in the Art. 5 tier with turnover 50M: **3.5M** (lower of 35M and 7% × 50M).
- Simplifications the article must state: the toy returns only the first matching category, but real systems can carry several sets of duties at once (e.g., a high-risk system that also interacts with people; a GPAI model inside a high-risk system); it ignores the "significant risk" test in Art. 6(3), the exceptions inside Art. 5, and Annex I's product laws; dates are the main application dates only (e.g., Art. 4 and Art. 5 from 2 February 2025; Art. 101 fines from 2 August 2026; Art. 111 transition deadlines such as 2 December 2026 for older generative systems under Art. 50(2)); minimal-risk systems still fall under Art. 4. A design change during research: U4 was first an exam-form digitiser, replaced before any output was quoted because that use is not clearly within Annex III; U5 was re-encoded to apply the Annex III 5(b) fraud exception explicitly. The article should mention that the case list was revised during development.

## Exercises (with full answers)

1. **Understanding.** The Commission describes four risk levels. Why does the article call that a summary rather than the Act's own structure? Where do GPAI models fit?
   *Answer:* The text is organised by chapters on prohibited practices (II), high-risk systems (III), transparency obligations for certain systems (IV) and GPAI models (V); it has no chapter for "minimal risk" — systems outside these simply have no specific obligations beyond general ones such as AI literacy (Art. 4). GPAI rules attach to models, not uses, so a model can carry Chapter V duties while the systems built on it are classified separately by use.

2. **Hand calculation.** A company (not an SME) with worldwide annual turnover of EUR 400 million breaches an Art. 5 prohibition. What is the fine ceiling? What if it were an SME? What ceiling would the Commission face for a GPAI provider with EUR 1 billion turnover under Art. 101?
   *Answer:* 7% × 400M = 28M, lower than 35M, so the ceiling is the higher: EUR 35 000 000. For an SME the lower applies: EUR 28 000 000. Under Art. 101: 3% × 1 000M = 30M, higher than 15M: EUR 30 000 000. These are ceilings, not predicted fines.

3. **Boundary / counterexample.** A vendor says its CV-ranking tool "only prepares" a shortlist, so Art. 6(3)(d) takes it out of high-risk. A bank says its fraud-detection model is high-risk because it is about credit. Assess both claims from the text read here, without drawing a legal conclusion.
   *Answer:* Art. 6(3) says an Annex III system that performs profiling of natural persons is always high-risk, so if the ranking profiles applicants, the preparatory-task derogation cannot help; and any provider relying on 6(3) must document its assessment and register (Art. 6(4)). Annex III 5(b) covers creditworthiness and credit scoring but expressly excludes systems used to detect financial fraud, so fraud detection is not high-risk under that point (another point or law could still apply). Real classification needs the full text, guidance and legal advice.

4. **Transfer / method choice.** You are asked "from when must a recruitment AI system meet the high-risk requirements?" in September 2026. How should you answer using only these sources?
   *Answer:* Give both versions with dates: under the text published on 12 July 2024, Chapter III applies from 2 August 2026 for Annex III systems (Art. 113); under the consolidated text as at 27 July 2026 on the Commission's Service Desk, Chapter III Sections 1–3 apply from 2 December 2027 for Annex III systems (Art. 113(c)(i), amended by the Digital Omnibus on AI). Systems placed on the market before the date of application are caught only if significantly changed in design afterwards, while those for public authorities must comply by 2 August 2030 (Art. 111(2)). Say which version you used and that this is not legal advice.

## Chinese terminology

| English | 中文 |
|---|---|
| AI Act | 欧盟 AI 法案（《人工智能法》） |
| Regulation (EU) 2024/1689 | 第2024/1689号条例 |
| Official Journal | 《欧盟官方公报》 |
| consolidated text / version | 合并文本 / 合并版本 |
| Digital Omnibus on AI | 数字综合修正案（AI 部分） |
| AI Act Service Desk | AI 法案服务台 |
| entry into force / date of application | 生效 / 适用日期 |
| AI system | AI 系统 |
| general-purpose AI model (GPAI) | 通用 AI 模型 |
| systemic risk | 系统性风险 |
| high-impact capabilities | 高影响能力 |
| provider / deployer / operator | 提供者 / 部署者 / 运营者 |
| prohibited AI practices | 禁止的 AI 做法 |
| high-risk AI system | 高风险 AI 系统 |
| safety component | 安全组件 |
| Union harmonisation legislation | 欧盟协调立法 |
| third-party conformity assessment | 第三方合格评定 |
| derogation | 例外（豁免） |
| profiling | 画像分析 |
| quality management system | 质量管理体系 |
| EU declaration of conformity; CE marking | 欧盟符合性声明；CE 标志 |
| post-market monitoring | 上市后监测 |
| serious incident | 严重事件 |
| transparency obligations | 透明度义务 |
| deep fake | 深度伪造 |
| real-time remote biometric identification | 实时远程生物特征识别 |
| AI literacy | AI 素养 |
| AI Office | AI 办公室 |
| European Artificial Intelligence Board | 欧洲人工智能委员会 |
| scientific panel of independent experts; advisory forum | 独立专家科学小组；咨询论坛 |
| market surveillance authority; notifying authority | 市场监督机构；通报机构 |
| notified body | 公告机构 |
| administrative fine | 行政罚款 |
| SME; SMC | 中小企业；小型中型市值企业（small mid-cap） |
| worldwide annual turnover | 全球年营业额 |
| code of practice; harmonised standard | 行为准则；协调标准 |

(Existing `ai-risk-management` zh uses 欧盟 AI 法案, 第2024/1689号条例, 部署者, 提供者, 数字综合修正案, AI 法案服务台, 基本权利影响评估, 合格评定, 上市后监测; keep these.)

## Outline for the six sections

1. **intuition** — Plain summary: the AI Act is an EU regulation that sorts AI by use and capability; a few uses are banned, some are high-risk with heavy duties, some need disclosure, and large general-purpose models have their own rules. Analogy: product-safety law that asks what a tool is for, not how it works. State that the text has two versions that matter here (12 July 2024 and consolidated 27 July 2026) and that this is description, not advice. Link `ai-risk-management` for risk management practice.
2. **theory** — claims 1–39: scope and definitions; the Commission's four levels vs the chapters; Art. 5; Art. 6 two routes and derogation; Section 2 requirements and provider/deployer duties (brief, link out); Art. 50; Chapter V with the $10^{25}$ equation; governance bodies; penalties with the $F_{\max}$ equation; amendments marked in the consolidated text.
3. **implementation** — the toy classifier: table under both versions; the five rows that change and why; fine ceilings; simplifications; the revision of the case list.
4. **limitations** — teaching toy only; many articles, annexes, guidelines, standards and codes not read; consolidated text is a Commission service page, not the Official Journal; the amending regulation itself not read; no enforcement information; the four-level picture is a summary; dates are dated facts that a later amendment could change; nothing after 2026-09-04.
5. **exercises** — the four above.
6. **research** — timeline as dated: adopted 13 June 2024; published 12 July 2024; in force 1 August 2024 (Commission); Chapters I–II from 2 February 2025; GPAI and governance from 2 August 2025; consolidated text as at 27 July 2026 with Digital Omnibus amendments; open questions from the text itself: delegated acts may change the GPAI threshold (Art. 51(3)) and Art. 6(3) conditions (Art. 6(6)–(7)); see also `ai-accountability`, `ai-copyright`, `ai-audits`, `model-cards`, `global-ai-governance`.

**Links to published articles:** /en/wiki/ai-risk-management/, /en/wiki/responsible-ai/, /en/wiki/public-sector-ai/, /en/wiki/algorithmic-discrimination/, /en/wiki/ml-incident-response/ (zh: /zh/wiki/…). **Inline code only:** `ai-accountability`, `ai-copyright`, `ai-audits`, `model-cards`, `deepfakes`, `provenance-watermarking`, `global-ai-governance`.

## Pitfalls for the writer

- Never write "the Act applies from X" without naming the version. The 2024 text and the consolidated text give different dates for high-risk rules.
- Do not give the Digital Omnibus a regulation number or adoption date: those were not read. Say "an amending act the Service Desk calls the Digital Omnibus on AI".
- Do not say any fine has been imposed, any authority designated, any guideline published or any code approved.
- "Minimal risk" is the Commission's summary term, not a category defined in the Act.
- The $10^{25}$ FLOP figure is a rebuttable presumption, and the Commission can also designate models; it is not a hard line.
- Fine amounts are ceilings ("up to"), and the SME rule takes the lower value.
- Art. 5(1)(ba)–(bb): describe in neutral legal language; no examples beyond what the text says.
- The toy's categories are simplifications; label the table "teaching toy, not legal analysis" in both languages.
- Money: "EUR 35 000 000" / "3500 万欧元"; no dollar signs. Avoid "至关重要".

## Checker corrections (2026-12-10)

- Claim 15: in the Service Desk consolidated text as at 27 July 2026, only NEW paragraph 1a sets the limits on when placing on the market (intended purpose, or a reasonably foreseeable and reproducible outcome without adequate safeguards) and when use (deployer's purpose) is prohibited. NEW paragraph 1b is a separate, narrow rule on what does not count as manipulation under point (ba). Point (bb) refers to material or performance within the meaning of Article 2, points (c) and (e), of Directive 2011/93/EU, with an exception where a "without right" defence applies under national law. [service-desk Art. 5, re-read 2026-12-10]
