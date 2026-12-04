# responsible-ai — fact sheet (batch 019)

## Scope

**This article answers:** what "responsible AI" means as a set of principles and practices; which principles recur across published AI ethics guideline documents (Jobin, Ienca & Vayena's review of 84 documents); why agreement on principles does not settle how to act on them (Jobin's divergence findings; Mittelstadt's four differences between medicine and AI development); how one widely adopted intergovernmental statement words its principles (the OECD AI Principles, adopted 2019, updated May 2024); and how principles are turned into practice through documentation, traceability, risk management and internal audits. A synthetic example codes 12 invented guideline documents into principles, counts frequencies and co-occurrence, and runs a documentation-completeness gate on three invented model records.

**Neighbouring topics (catalogue IDs):**
- Published, link: `dataset-documentation` (datasheets etc.), `evaluation-reporting`, `slice-evaluation`, `interpretable-models`, `privacy-engineering`, `public-sector-ai`, `human-ai-teaming`, `ml-incident-response`, `stress-testing`, `clinical-prediction`, `credit-modeling`, `robot-safety`, `ml-lifecycle`.
- Batch-019 siblings, inline code only: `ai-risk-management` (structured risk process; owns NIST AI RMF detail and EU AI Act tiers), `fairness-definitions`, `fairness-tradeoffs`, `dataset-bias`, `representation-harms`, `algorithmic-discrimination`, `ai-privacy`, `differential-privacy`, `membership-inference`.
- Later catalogue topics, inline code only: `model-cards`, `ai-audits`, `ai-accountability`, `eu-ai-act`, `global-ai-governance`, `ai-red-teaming`.

## Kind and level

`concept`, level `beginner`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `jobin-ethics-guidelines-2019-scoped-019` (new) | A. Jobin, M. Ienca, E. Vayena, "Artificial Intelligence: the global landscape of ethics guidelines", arXiv:1906.11668v1 (24 Jun 2019), authors' preprint ("Preprint version, © The authors 2019"), 42 pp. incl. SI. A journal version appeared in Nature Machine Intelligence (2019, per the batch brief); its bibliographic details were not verified and the journal version was NOT read. Read pdftotext output of the main article in full: abstract, introduction, results (84 documents, issuer types, geography, audience, Table 2 eleven principles with counts and included codes, thematic sections on each principle), discussion, limitations, methods (scoping review, PRISMA-adapted protocol, search strategies, two coders, NVivo, 3457 codes of which 1180 on principles; monitoring until 23 Apr 2019). Not read: SI tables S1–S3, reference list beyond spot checks. Cited by section heading (preprint page numbers in brackets where useful). |
| `mittelstadt-principles-2019-scoped-019` (new) | B. Mittelstadt, "Principles alone cannot guarantee ethical AI", arXiv:1906.06668v2 (revised 18 Feb 2020; arXiv comment: an earlier preprint was titled 'AI Ethics - Too Principled to Fail?'). A journal version in Nature Machine Intelligence is named in the batch brief; it was NOT read or verified. Read pdftotext output in full: abstract, §1 introduction, §2.1–2.4, §3 recommendations 1–5, acknowledgements and competing-interests note. Not read: reference list. Cited by section. |
| `oecd-ai-principles-scoped-019` (new) | OECD.AI, "OECD AI Principles overview" (https://oecd.ai/en/ai-principles) plus the five values-based principle pages 1.1–1.5 (oecd.ai/en/dashboards/ai-principles/P5 to P9), fetched 2026-12-04 as HTML and converted to text. Read: overview (adopted May 2019, updated May 2024; five values-based principles; five recommendations for policymakers; AI-system definition) and the full text plus "rationale" of principles 1.1–1.5. Not read: the legal instrument page itself (legalinstruments.oecd.org renders by script; not read), the five policy-recommendation pages, the adherents list beyond a glance. The live adherent count on the page is NOT used (it may postdate the cutoff). |
| `nist-ai-rmf-2023-scoped-019` (reused row, byte-identical to build-buy-decisions) | NIST AI 100-1, January 2023, PDF from nvlpubs.nist.gov, pdftotext. For this topic I read the whole document (pp. 1–42, incl. appendices A–D). Used here: executive summary (responsible AI core concepts; voluntary; seven trustworthiness characteristics), §3.4 accountable and transparent, GOVERN 4.2, MAP 2.2, MEASURE 2.1, MEASURE 3.3. |
| `raji-internal-audit-2020-scoped-019` (reused row, byte-identical to application-failure-analysis) | arXiv:2001.00973v1, whole body read as pdftotext. Used here: §1 (audits check engineering processes against declared ethical expectations such as AI principles; can inform abandoning development), §2.2 (principles as customized ethical standards; lack of proven translation methods; cites Mittelstadt as "at least 63" initiatives — an earlier version count), §4 (SMACTR), §4.4.1–4.4.2 (design checklist, model cards, datasheets), §5 (limits). |

Not read (not cited): the Nature MI published versions of Jobin and Mittelstadt; the OECD legal instrument text OECD-LEGAL-0449; ISO/IEC 42001 (iso.org returned a bot check, HTTP 403 — left unread); Floridi & Cowls; HLEG guidelines (named by Mittelstadt only); Mitchell et al. model cards and Gebru et al. datasheets (described here only through Raji §4.4.2 and the published dataset-documentation article).

## Key claims

1. Jobin et al. identified 84 documents containing ethical principles or guidelines for AI; 88% were released after 2016. [jobin, Results]
2. Most documents came from private companies (19; 22.6%) and governmental agencies (18; 21.4%). [jobin, Results]
3. The USA (20) and UK (14) together account for more than a third; African and South American countries are not represented independently of international organisations. [jobin, Results; Fig. 1 caption]
4. Their content analysis found eleven principles; by number of documents: transparency 73/84, justice & fairness 68/84, non-maleficence 60/84, responsibility 60/84, privacy 47/84, beneficence 41/84, freedom & autonomy 34/84, trust 28/84, sustainability 14/84, dignity 13/84, solidarity 6/84. [jobin, Table 2]
5. No single principle appeared in all documents; five — transparency, justice and fairness, non-maleficence, responsibility, privacy — appear in more than half, which the authors call an emerging convergence. [jobin, Results; Discussion]
6. Each principle groups several codes: e.g. transparency includes explainability, interpretability, communication, disclosure; justice includes fairness, (non-)bias, (non-)discrimination, redress and others. [jobin, Table 2]
7. The thematic analysis found substantive divergence on four points: how principles are interpreted, why they matter, what issue/domain/actors they pertain to, and how they should be implemented. [jobin, Abstract; Discussion]
8. Recommendations differ even within one principle: for transparency, sources ask for disclosure of very different things (use of AI, source code, data use, limitations, …); audits are mainly proposed by data protection offices and NPOs, technical solutions mostly by the private sector. [jobin, Transparency]
9. Jobin et al. note tensions between principles, e.g. calls for ever larger, more diverse datasets to reduce bias versus giving individuals more control over their data. [jobin, Discussion]
10. Jobin et al. name a gap between formulating principles and implementing them; they say the next step must shift from principle formulation to translation into practice. [jobin, Discussion]
11. Limitations stated by Jobin et al.: grey literature is less replicable to retrieve; possible English-language bias; qualitative coding (mitigated by two independent coders); literature monitored only until 23 April 2019. [jobin, Limitations; Methods]
12. Method: scoping review with a PRISMA-adapted protocol; three search strategies (link hubs, Google keyword search, citation chaining) plus monitoring; one coder tagged 3457 codes, 1180 of which related to ethical principles; two researchers mapped codes into categories. [jobin, Methods]
13. Mittelstadt argues AI development, compared with medicine, lacks (1) common aims and fiduciary duties, (2) professional history and norms, (3) proven methods to translate principles into practice, and (4) robust legal and professional accountability mechanisms. [mittelstadt, Abstract; §2]
14. Mittelstadt notes that critics see many (particularly industry) initiatives as virtue signalling intended to delay regulation — he presents this as a critique, i.e. a contested view. [mittelstadt, §1]
15. Abstract concepts such as fairness and dignity are "essentially contested concepts"; high-level compromise can mask principled disagreement. [mittelstadt, §2.2]
16. Translation means specifying high-level principles into mid-level norms and low-level requirements; each step needs its own justification; no universally accepted hierarchy of principles exists. [mittelstadt, §2.3]
17. A meta-analysis cited by Mittelstadt found that the mere existence of a code of ethics has no discernible effect on unethical behaviour; an effect appears only when codes are embedded in organisational culture and actively enforced. [mittelstadt, §2.4]
18. Mittelstadt's recommendations include binding accountability structures; clear requirements for inclusive design, transparent ethical review, documentation of models and datasets and independent ethical auditing; bottom-up case studies; licensing developers of high-risk AI; organisational (not only professional) ethics; ethics as a process. [mittelstadt, §3]
19. The OECD AI Principles were adopted in May 2019 and updated in May 2024; there are five values-based principles and five recommendations for policymakers. [oecd, overview]
20. The five values-based principles: 1.1 inclusive growth, sustainable development and well-being; 1.2 human rights and democratic values, including fairness and privacy (page title "Respect for the rule of law, human rights and democratic values, including fairness and privacy"); 1.3 transparency and explainability; 1.4 robustness, security and safety; 1.5 accountability. [oecd, overview; P5–P9]
21. OECD 1.3 asks AI actors to provide meaningful information so people know they are interacting with AI and so those adversely affected can challenge outputs; the rationale says transparency does not in general extend to disclosing source code or proprietary datasets. [oecd, P7]
22. OECD 1.4 says mechanisms should let AI systems that risk undue harm be overridden, repaired and/or decommissioned safely; the rationale names traceability and a risk management approach as the two ways to keep systems robust. [oecd, P8]
23. OECD 1.5 asks AI actors to ensure traceability of datasets, processes and decisions and to apply systematic risk management at each lifecycle phase; its rationale distinguishes accountability, responsibility and liability. [oecd, P9]
24. The OECD overview states that the EU, Council of Europe, US and UN use the OECD definition of an AI system and lifecycle in legislative or regulatory frameworks and guidance. [oecd, overview] (As stated by the OECD page; not independently verified.)
25. NIST AI 100-1 says core concepts in responsible AI emphasise human centricity, social responsibility and sustainability, and that AI risk management is a key component of responsible development and use; the framework is voluntary. [nist, Executive Summary pp. 1–2]
26. NIST lists seven characteristics of trustworthy AI: valid and reliable; safe; secure and resilient; accountable and transparent; explainable and interpretable; privacy-enhanced; fair with harmful bias managed. [nist, §3 p. 12]
27. NIST: documentation can enhance transparency, improve human review and bolster accountability (§5.1); teams document risks and impacts (GOVERN 4.2); documentation of knowledge limits and human oversight (MAP 2.2); test sets and metrics documented (MEASURE 2.1); feedback and appeal processes (MEASURE 3.3). [nist, pp. 22–31]
28. Raji et al. propose internal audits that check development against declared ethical expectations such as AI principles; their SMACTR stages are Scoping, Mapping, Artifact Collection, Testing, Reflection, each producing documents; the artifact stage includes a design checklist, model cards and datasheets. [raji, §1, §4, §4.4]
29. Raji et al. note internal auditors share organisational interests with the audit target and that audits risk becoming reputation management; internal audits are one part of a broader system of checks. [raji, §5]
30. Raji et al. used five principles paraphrased from the most commonly identified AI principles in Jobin's survey for their hypothetical company. [raji, §4]

## Equations

$$f_p=\frac{1}{N}\sum_{d=1}^{N}\mathbf 1[p\in P_d],\qquad J(p,q)=\frac{|D_p\cap D_q|}{|D_p\cup D_q|}$$

$N$ number of documents, $P_d$ set of principles coded in document $d$, $f_p$ share of documents naming principle $p$; $D_p$ set of documents naming $p$; $J$ Jaccard co-occurrence. Notation ours; Jobin et al. report counts out of 84.

$$C=\frac{\#\{\text{filled fields}\}}{\#\{\text{required fields}\}},\qquad \text{release}=\begin{cases}\text{pass} & \text{no critical field missing or stale}\\ \text{block} & \text{otherwise}\end{cases}$$

Completeness share and gate rule — our construction.

## Worked example (example.py output)

- Part 1 (synthetic corpus of 12 documents, hand-written, no randomness; built so that five principles cross half — by construction, to mirror the published pattern): justice, non-maleficence, transparency 10/12 = 0.83; responsibility 8 (0.67); privacy 7 (0.58); autonomy, beneficence 4 (0.33); trust 3; dignity, sustainability 2; solidarity 1. No principle in every document. Justice: 13 mentions vs 10 documents (counting mentions inflates).
- Jaccard: justice–privacy 0.70 (7 both); justice–transparency 0.67; non-maleficence–privacy 0.42; transparency–privacy 0.42.
- Transparency: 10 documents, 10 name a means, 5 different means (plain-language explanation 3; audit, model documentation, notify users, publish source code 2 each).
- Justice by issuer type: academic 1/2, company 3/4, government 3/3, intergovernmental 1/1, ngo 2/2 (tiny counts; illustration only).
- Jobin Table 2 shares: 0.869, 0.810, 0.714, 0.714, 0.560 (> half), beneficence 0.488, … solidarity 0.071.
- Part 2: triage-v3 9/10 = 0.9 pass (missing appeal_channel, non-critical); loan-pre-screen-v2 7/10 = 0.7 BLOCK (missing out_of_scope_uses, metrics_by_group, known_limitations); photo-tagger-v5 8/10 = 0.8 BLOCK (missing human_oversight, appeal_channel — both non-critical — but record describes v4 while v5 is deployed).

## Exercises

1. (Understanding) Why do Jobin et al. say "convergence" and "divergence" at once? — Answer: five principles each appear in more than half the 84 documents (convergence in names), but the thematic analysis finds different interpretations, justifications, scopes and implementation means (divergence in content). [jobin]
2. (Hand calculation) In 20 documents, transparency appears in 15, privacy in 9, both in 7. Compute $f$ for each and $J$. — Answer: $f_T=0.75$, $f_P=0.45$; union $=15+9-7=17$; $J=7/17\approx0.41$. Privacy is below half here.
3. (Boundary) A model record is 90% complete. Is it safe to release? — Answer: not necessarily; completeness counts fields, not their quality or criticality. In the toy, photo-tagger-v5 is 80% complete but blocked because its record describes v4; triage-v3 passes at 90% because only a non-critical field is missing. A filled field can also be wrong or vague.
4. (Evidence judgment) A company publishes a code of ethics. What does Mittelstadt's cited evidence suggest about its effect? — Answer: a cited meta-analysis found the mere existence of a code has no discernible effect on unethical behaviour; effects appear when codes are embedded in culture and enforced. So look for enforcement, review processes and documentation, not the code alone.
5. (Transfer) A team must turn OECD principle 1.3 (transparency and explainability) into requirements for a loan-screening tool. Sketch the steps. — Answer: specify mid-level norms (tell applicants AI is used; give main factors behind an adverse decision; provide a route to challenge), then low-level requirements (notice text, reason codes, appeal form, documentation fields), each justified for this context (Mittelstadt §2.3); record them in documentation and test them; check tensions with privacy and accuracy (OECD 1.3 rationale; NIST §3).

## Chinese terminology

responsible AI 负责任 AI; AI ethics guidelines AI 伦理准则; principle 原则; transparency 透明; justice and fairness 公正与公平; non-maleficence 不伤害; responsibility 责任; privacy 隐私; beneficence 行善; freedom and autonomy 自由与自主; trust 信任; sustainability 可持续性; dignity 尊严; solidarity 团结; scoping review 范围综述; grey literature 灰色文献; coding 编码; co-occurrence 共现; Jaccard index Jaccard 指数; essentially contested concept 本质上有争议的概念; fiduciary duty 受托义务; principlism 原则主义; accountability 问责; liability 法律责任; traceability 可追溯性; trustworthy AI 可信 AI; documentation 文档; model card 模型卡; datasheet 数据表; internal audit 内部审计; risk management 风险管理; AI actor AI 参与者; lifecycle 生命周期.

## Pitfalls for the writer

- The 84/11/five numbers come from the arXiv preprint; say so. Do not claim the Nature MI version was read.
- "Convergence" is the authors' word for principles in more than half the documents; it is not consensus on meaning.
- Mittelstadt's argument is a position paper; present it as his argument. The "virtue signalling" view is a critique he reports, not a fact.
- Raji's "63 initiatives" figure (citing an earlier Mittelstadt version) differs from 84; do not mix them silently.
- OECD: describe what the page says; do not claim legal force; do not use the live adherent count.
- The toy corpus is designed; its five-above-half result is by construction.
- No legal advice; credit example is a synthetic documentation record only.

## Checker corrections (2026-12-04)

- Journal details: the arXiv abstract pages list journal references for both papers. Jobin et al.: Nat. Mach. Intell. (2019), related DOI 10.1038/s42256-019-0088-2. Mittelstadt: Nat Mach Intell 1, 501–507 (2019), related DOI 10.1038/s42256-019-0114-4. The journal versions were still not read; numbers come from the arXiv versions (Jobin v1, Mittelstadt v2 of 18 Feb 2020).
- Claim 11 wording in the article: Jobin et al. name a possible English-language bias (their inclusion criteria also admitted German, French, Italian and Greek documents); the article no longer says the search was "mainly in English".
- Raji et al. §4 use the five Jobin-derived principles for a hypothetical example company ("Company X"); the article now says so.
- example.py: the count of documents naming a transparency means now requires that the document also names transparency. In this corpus the two sets coincide, so the printed output is unchanged.
