# data-consent — fact sheet (batch 020, research step only)

Prepared 2026-12-05 by the Claude research subagent. Prose is to be written by Gemini (Neon) from this file per `GEMINI-WRITER.md`. Every fact below carries its source ID and locator. Do not add facts that are not here. **This article describes dated official texts, a technical standard and audit studies. It gives no legal advice, does not say whether any company or dataset complies with anything, and makes no claim about the current state of the web beyond the dated studies.** Every legal statement must carry its jurisdiction and the date of the text.

## Scope

**This article answers:** what "consent" and "authorization" mean for data used in AI, by separating four mechanisms that are often confused: (1) data-protection consent as one of several legal bases for processing personal data (EU GDPR Articles 6–7, 2016); (2) informed consent of research participants (US Common Rule, 45 CFR 46, 2018 revision); (3) website preference signals to crawlers — robots.txt (RFC 9309, 2022) and terms of service — and what a 2024 audit found about their rapid spread and inconsistency; (4) licences attached to datasets and what a 2023 provenance audit found about missing and wrong licence labels. It also notes the EU copyright opt-out for text and data mining as a machine-readable reservation (detail in `ai-copyright`). A synthetic crawl simulation shows how much of a token pool stays usable under different respect policies and why naming crawlers one by one leaks.

**Not here (neighbours, by catalogue ID):**
- Published, link: `privacy-engineering` (GDPR definitions incl. Article 4 and principles of Article 5 — reuse, don't repeat), `ai-privacy` (inference and contextual integrity), `dataset-documentation` (datasheets ask whether consent was obtained and can be revoked; link there), `data-labeling`, `membership-inference`, `differential-privacy`, `data-pipelines`, `data-mixtures`, `scaling-laws`, `responsible-ai`, `sampling-bias`.
- Batch-020 siblings, inline code only: `ai-copyright` (TDM exceptions, AI Act copyright policy, memorization), `provenance-watermarking`, `deepfakes` (consent to use a likeness), `eu-ai-act`, `ai-accountability`, `ai-audits`, `model-cards`, `global-ai-governance`.

## Kind, level, titles, descriptions

- kind: `concept`; level: `intermediate`.
- en title: **Data consent and authorization: legal bases, crawler opt-outs and dataset licenses**
- zh title: **数据同意与授权：合法依据、爬虫退出信号与数据集许可**
- en description: Data used to build AI can be authorized in different ways — data-protection consent or another legal basis, research participants' informed consent, website signals to crawlers, and dataset licenses — and this article explains what each covers, what dated texts and audits say about their limits, and simulates how crawler opt-outs shrink a usable data pool.
- zh description: 构建 AI 所用的数据可以通过不同方式获得授权：数据保护法下的同意或其他合法依据、研究参与者的知情同意、网站对爬虫的信号、数据集许可。本文说明每种方式覆盖什么，介绍有日期的文本和审计研究揭示的局限，并模拟爬虫退出信号如何缩小可用数据池。

## Sources actually read (fetched 2026-12-05 with curl; read as text)

| ID | URL (for reference links) | What was read |
|---|---|---|
| `gdpr-2016-679-scoped-018` (reused row, unchanged) | https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32016R0679 | GDPR, OJ L 119, 4 May 2016, read as Official Journal XHTML from the EU Publications Office cellar (CELEX 32016R0679). For this topic read: Article 4(11) (definition of consent); Article 6 in full; Article 7 in full; Recitals 32, 33, 42, 43; Article 99(2) (applies from 25 May 2018). Not read: other articles; no guidance documents. |
| `longpre-consent-in-crisis-2024-scoped-020` | https://arxiv.org/abs/2407.14933v2 | Longpre et al., "Consent in Crisis: The Rapid Decline of the AI Data Commons", arXiv v2 (24 Jul 2024). Read: abstract; §1 incl. the four key findings; §2 Methodology (Tables 1–2, head and random samples, Wayback Machine collection Jan 2016–Apr 2024, definition of restricted tokens); §3.1 with Figs. 1–2 captions and footnotes 2–3; §3.2 incl. Table 3 and Fig. 3 caption; §3.3 with Table 4 caption; §3.4 (read; not used); §4 Discussion; §5; §6; Impact & Ethics Statement. Not read: appendices (annotation guidelines, agent list, SARIMA details). |
| `longpre-data-provenance-2023-scoped-020` | https://arxiv.org/abs/2310.16787v3 | Longpre et al., "The Data Provenance Initiative: A Large Scale Audit of Dataset Licensing & Attribution in AI", arXiv v3 (4 Nov 2023). Read: abstract; §1; §2 opening, §2.1, §2.2 (licence annotation steps), §2.3; §3.1 incl. Table 2 and its caption; §3.2 opening paragraphs incl. Table 3 caption; §4 Legal Discussion (to the licences paragraph). Not read: §3.2 figures in detail, §3.3 onward, appendices. |
| `rfc-9309-robots-exclusion-2022-scoped-020` | https://www.rfc-editor.org/rfc/rfc9309 | IETF RFC 9309, "Robots Exclusion Protocol", Standards Track, September 2022 (Koster, Illyes, Zeller, Sassman). Read in full (plain-text version): §1, §2.1–2.5, §3, §5 examples. |
| `us-common-rule-45cfr46-scoped-020` | https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-A/part-46 | US Federal Policy for the Protection of Human Subjects ("Common Rule"), 45 CFR part 46, as shown by the eCFR point-in-time API for 1 Sep 2026; the eCFR version history lists 2018-07-19 as the last substantive amendment of §46.116. Read: §46.116 (a), (b), (c) opening, (f), (g) opening; §46.104(d)(4). Not read: §46.116(d)–(e) in detail, (h)–(j), other sections, OHRP guidance. The eCFR is an editorial compilation, not the official legal edition. |
| `eu-dsm-directive-2019-790-scoped-020` | https://eur-lex.europa.eu/eli/dir/2019/790/oj | Directive (EU) 2019/790, OJ L 130, 17 May 2019, read as OJ XHTML from the cellar: Recital 18; Arts. 2(2), 3, 4, 29(1), 30(1). (Shared with `ai-copyright`; here only Art. 4(3) and Recital 18 are used.) |

Tried and not read: the Belmont Report page on hhs.gov returned HTTP 403 (Access Denied) to a plain request; it was left unread and must not be described or cited.

## Key claims (each one sentence; locators in brackets)

### Consent is one legal basis among six (EU, GDPR, 2016)
1. The GDPR (Regulation (EU) 2016/679, OJ 4 May 2016, applicable from 25 May 2018) defines consent as a freely given, specific, informed and unambiguous indication of wishes, by a statement or clear affirmative action, agreeing to processing of one's personal data. [gdpr-2016-679-scoped-018, Art. 4(11); Art. 99(2)]
2. Article 6(1) says processing is lawful only if at least one of six bases applies: consent; necessity for a contract; a legal obligation; vital interests; a public-interest task or official authority; or legitimate interests of the controller or a third party, unless overridden by the data subject's interests or rights, in particular where the data subject is a child. [gdpr-2016-679-scoped-018, Art. 6(1)(a)–(f)]
3. The legitimate-interests basis does not apply to public authorities performing their tasks. [gdpr-2016-679-scoped-018, Art. 6(1) second subparagraph]
4. When data are used for a new purpose not based on consent or on law, the controller must weigh compatibility, considering among other things the link between purposes, the context of collection, the nature of the data, the possible consequences and safeguards such as encryption or pseudonymisation. [gdpr-2016-679-scoped-018, Art. 6(4)]
5. Where processing relies on consent, the controller must be able to demonstrate it, and a consent request inside a written declaration must be clearly distinguishable, intelligible and in clear and plain language. [gdpr-2016-679-scoped-018, Art. 7(1)–(2)]
6. The data subject may withdraw consent at any time; withdrawal does not make earlier processing unlawful; it must be as easy to withdraw as to give consent, and people must be told this before consenting. [gdpr-2016-679-scoped-018, Art. 7(3)]
7. In judging whether consent is freely given, utmost account is taken of whether a contract or service is made conditional on consent to processing that is not necessary for it. [gdpr-2016-679-scoped-018, Art. 7(4)]
8. Recital 32 says silence, pre-ticked boxes or inactivity should not constitute consent, and that consent should cover all purposes when processing has several. [gdpr-2016-679-scoped-018, Recital 32]
9. Recital 42 says that for consent to be informed the person should know at least the controller's identity and the purposes, and consent is not freely given if the person has no genuine choice or cannot refuse or withdraw without detriment. [gdpr-2016-679-scoped-018, Recital 42]
10. Recital 43 says consent should not be a valid ground where there is a clear imbalance between data subject and controller, in particular where the controller is a public authority. [gdpr-2016-679-scoped-018, Recital 43]
11. Recital 33 says that because research purposes often cannot be fully identified at collection, people may be allowed to consent to certain areas of scientific research in keeping with recognised ethical standards. [gdpr-2016-679-scoped-018, Recital 33]

### Informed consent in research (US, Common Rule, 2018 revision)
12. Under the US Common Rule (45 CFR 46.116, last substantively amended 19 July 2018, as shown in the eCFR for 1 Sep 2026), investigators must obtain legally effective informed consent before involving a human subject in covered research, in circumstances that minimise coercion or undue influence and in understandable language. [us-common-rule-45cfr46-scoped-020, §46.116(a)(1)–(3)]
13. The rule requires informed consent to begin with a concise, focused presentation of the key information most likely to help a person decide whether to take part. [us-common-rule-45cfr46-scoped-020, §46.116(a)(5)(i)]
14. Basic elements include the purposes and procedures, foreseeable risks, benefits, confidentiality, a statement that participation is voluntary and can be stopped at any time without penalty, and — for research collecting identifiable private information — a statement on whether de-identified information may be used or shared for future research without further consent. [us-common-rule-45cfr46-scoped-020, §46.116(b)(1)–(9)]
15. An institutional review board (IRB) may waive or alter consent only if it finds and documents, among other things, that the research involves no more than minimal risk and could not practicably be carried out without the waiver. [us-common-rule-45cfr46-scoped-020, §46.116(f)(3)]
16. Secondary research use of identifiable private information is exempt from the rule's consent requirement in listed cases, including when the information is publicly available. [us-common-rule-45cfr46-scoped-020, §46.104(d)(4)(i)] (Writer: say "exempt category in the regulation"; do not say "public web data needs no consent" in general.)

### Website signals to crawlers: robots.txt (technical standard, 2022)
17. RFC 9309 (IETF Standards Track, September 2022) specifies the Robots Exclusion Protocol, originally defined in 1994, by which service owners say how crawlers may access their content; it states that these rules are not a form of access authorization. [rfc-9309-robots-exclusion-2022-scoped-020, Abstract; §1]
18. Rules live in a file named /robots.txt at the top level of a site, in groups that begin with one or more user-agent lines naming a crawler's product token, followed by allow and disallow rules. [rfc-9309-robots-exclusion-2022-scoped-020, §2.1; §2.3]
19. A crawler must match its product token case-insensitively; if no group names it, it obeys the group for "*"; if there is neither, no rules apply. [rfc-9309-robots-exclusion-2022-scoped-020, §2.2.1]
20. Among matching rules, the most specific (longest) path match wins, and if an allow and a disallow rule are equivalent, allow should be used. [rfc-9309-robots-exclusion-2022-scoped-020, §2.2.2]
21. If robots.txt is "unavailable" (for HTTP, a 4xx status) the crawler may access anything; if "unreachable" (e.g. 5xx server errors) it must assume complete disallow; crawlers should not use a cached copy for more than 24 hours unless the file is unreachable. [rfc-9309-robots-exclusion-2022-scoped-020, §2.3.1.3; §2.3.1.4; §2.4]
22. The RFC's security section says the protocol is not a substitute for real access-control measures, and listing paths in robots.txt makes them publicly discoverable. [rfc-9309-robots-exclusion-2022-scoped-020, §3]

### What an audit found about crawler opt-outs (Longpre et al., 2024)
23. Longpre et al. audited the consent signals of the web domains behind three open training corpora built from Common Crawl — C4, RefinedWeb and Dolma — describing it as, to their knowledge, the first large-scale longitudinal audit of this kind, covering 14,000 web domains. [longpre-consent-in-crisis-2024-scoped-020, abstract; §1]
24. Their sample combined the top 2,000 domains by tokens from each corpus (a 3.95k-domain union they call HEAD, "the most critical" domains) with 10,000 random domains from the corpora's intersection, 2,000 of which were annotated by people. [longpre-consent-in-crisis-2024-scoped-020, §2 "Head sample and random sample"]
25. They collected monthly historical versions of each site's robots.txt and terms-of-service pages from the Wayback Machine, January 2016 to April 2024. [longpre-consent-in-crisis-2024-scoped-020, §2 "Measuring website administrators' intentions"]
26. They define "restricted tokens" for robots.txt as the share of a corpus's tokens from domains that fully restrict one or more of the AI organizations' crawlers they tracked. [longpre-consent-in-crisis-2024-scoped-020, §2]
27. They write that robots.txt is not legally enforceable but is respected by all major search engines. [longpre-consent-in-crisis-2024-scoped-020, §2] (Attribute to the authors.)
28. About 1% of C4, RefinedWeb and Dolma tokens were fully restricted by robots.txt in mid-2023 versus 5–7% in April 2024; among the head domains, 20–33% of tokens were restricted versus under 3% a year earlier. [longpre-consent-in-crisis-2024-scoped-020, §3.1]
29. The abstract summarizes this as about 5%+ of all C4 tokens, or 28%+ of the most actively maintained critical C4 sources, becoming fully restricted in a single year (2023–2024), and states that a full 45% of C4 is restricted by terms of service. [longpre-consent-in-crisis-2024-scoped-020, abstract]
30. The rise came directly after the introduction of the GPTBot and Google-Extended crawler agents, mainly from sites that previously had moderate restrictions. [longpre-consent-in-crisis-2024-scoped-020, §3.1; Fig. 1]
31. In April 2024, within the C4 head sample, crawlers were restricted for different shares of tokens: OpenAI 25.9%, Anthropic and Common Crawl 13.3% each, Google's AI crawler 9.8%, Cohere 4.9%, Meta 4.1%, the Internet Archive 3.2% and Google Search 1.0%. [longpre-consent-in-crisis-2024-scoped-020, §3.1; Fig. 1 legend]
32. When at least one tracked organization was restricted, OpenAI's crawler was also restricted 91.5% of the time, Common Crawl and Anthropic 83.4%, Google-Extended 72.0%, Cohere 52.3%, Meta 52.2%, Internet Archive 32.3% and Google Search 17.1% — the authors read the omissions of smaller developers as administrators being unaware of, or unable to track, every crawler. [longpre-consent-in-crisis-2024-scoped-020, §3.2; Table 3]
33. They found 4.5% of websites disallowed user agents that Anthropic says it does not use, while not disallowing its documented crawler, which they read as evidence of the burden of tracking agent names. [longpre-consent-in-crisis-2024-scoped-020, §3.2 "Unrecognized crawler agents"] (Writer: may describe generically as "agent names the company does not recognise"; avoid listing the strings.)
34. Robots.txt and terms of service often disagree: the authors say robots.txt is machine-readable but rigid, while terms can express nuanced conditions but lack practical deterrence without robots.txt; they report many sites with anti-crawling terms but no robots.txt and others with restrictive robots.txt but no terms. [longpre-consent-in-crisis-2024-scoped-020, §3.2 "Contradictions"; Fig. 3]
35. News sites drove much of the change: nearly 45% of news-site tokens in the head sample were fully restricted by robots.txt, compared with 3% in 2023. [longpre-consent-in-crisis-2024-scoped-020, §3.1; Fig. 2b]
36. Head domains were much more often monetized (ads, paywalls) and restricted than the random long-tail sample, so crawlers that respect restrictions would increasingly lose news, forum and multimodal content. [longpre-consent-in-crisis-2024-scoped-020, §3.3]
37. Their SARIMA forecasts suggested a further absolute 2–4% of these corpora's tokens would be fully restricted by robots.txt by April 2025. [longpre-consent-in-crisis-2024-scoped-020, §3.1] (Writer: this is a forecast made in 2024 — label it as such; no claim whether it came true.)
38. The authors make no assertion that a missing robots.txt or missing restrictions implies consent to use data. [longpre-consent-in-crisis-2024-scoped-020, §3.1]
39. They note that website administrators are often imperfect proxies for the actual copyright holders, e.g. forums and social sites hosting others' content. [longpre-consent-in-crisis-2024-scoped-020, Impact & Ethics Statement]
40. They argue the protocol puts a large burden on site owners to anticipate every crawler, and suggest a protocol that lets owners state how content may be used (for example search only, non-commercial AI, or AI that attributes sources) rather than who may crawl. [longpre-consent-in-crisis-2024-scoped-020, §4 "The web needs better protocols"]
41. They warn that blanket blocks (for example the "*" wildcard, or blocking Common Crawl or the Internet Archive) also hit non-profit archives and academic research. [longpre-consent-in-crisis-2024-scoped-020, §4 "Rising expressions of non-consent"]
42. They say they do not prescribe legal or ethical answers, and that which preference signals should be enforceable, and how, remains open. [longpre-consent-in-crisis-2024-scoped-020, Impact & Ethics Statement]

### A copyright opt-out that is machine-readable (EU, 2019)
43. In the EU, the general text-and-data-mining exception in Directive 2019/790 (OJ 17 May 2019) does not apply where the rightholder has expressly reserved TDM in an appropriate manner, such as machine-readable means for online content; Recital 18 says such means include metadata and the terms and conditions of a website or service. [eu-dsm-directive-2019-790-scoped-020, Art. 4(3); Recital 18] (Detail in `ai-copyright`.)

### Dataset licences and provenance (Longpre et al., 2023)
44. The Data Provenance Initiative traced 44 widely used instruction-finetuning data collections made of 1,858 datasets, recording sources, creators, licences and later use. [longpre-data-provenance-2023-scoped-020, §1; §2 opening]
45. On GitHub, Hugging Face and Papers with Code, 72%, 69% and 70% of these datasets' licences were "Unspecified"; the authors' own re-annotation lowered unspecified licences to about 30%. [longpre-data-provenance-2023-scoped-020, §3.1 "Missing or Unspecified Licenses"; Table 2]
46. The aggregators' licence labels were too permissive in 29% (GitHub), 27% (Hugging Face) and 16% (Papers with Code) of cases, which the authors attribute often to code licences being mistaken for data licences. [longpre-data-provenance-2023-scoped-020, §3.1 "Incorrectly Specified Licenses"; Table 2]
47. Their introduction reports that 66% of analysed Hugging Face licences fell in a different use category from the original author's licence, often more permissive. [longpre-data-provenance-2023-scoped-020, §1]
48. Their licence annotation looked for a licence given specifically to the data by its authors, then grouped licences by permitted use (commercial vs non-commercial/academic), attribution and share-alike, taking the strictest when several applied. [longpre-data-provenance-2023-scoped-020, §2.2]
49. They stress that their protocol is a best effort to verify self-reported licences and not legal advice, and that licence enforceability depends on factors such as whether dataset creators hold copyright in what they release. [longpre-data-provenance-2023-scoped-020, §2.2]
50. Non-commercial or academic-only datasets showed greater variety of tasks, topics and sources than commercially usable ones, and 45% of them were synthetic (model-generated) versus under 14% in more permissive categories. [longpre-data-provenance-2023-scoped-020, §3.2; Table 3]
51. They describe many open-source licences as designed for software, not data, so terms about derivatives are unclear for trained models, and combining datasets with conflicting share-alike terms can make it hard to respect all of them. [longpre-data-provenance-2023-scoped-020, §4 "Licenses used for datasets are often ill-suited"]

## Equations (identical in both languages)

Usable token share (used by the toy; mirrors Longpre et al.'s token-weighted measure):
$$U_{a,\pi}(t)=\frac{\sum_{i} w_i\,\mathbf{1}\left[\text{site } i \text{ permits crawler } a \text{ under policy } \pi \text{ at month } t\right]}{\sum_{i} w_i}$$
Symbols: $i$ a site; $w_i$ its number of tokens; $a$ a crawler; $\pi$ the respect policy (ignore signals, obey robots.txt, obey robots.txt and terms); $\mathbf{1}[\cdot]$ is 1 if true, 0 otherwise. Plain reading: the share of all text, counted in tokens, that a crawler may still use. Longpre et al.'s "restricted tokens" for robots.txt is close to one minus this, with "fully restricts at least one tracked AI crawler" as the condition. [longpre-consent-in-crisis-2024-scoped-020, §2]

## Worked example (example.py → example.stdout.txt; quote only these numbers)

What it does (synthetic, numpy only, < 0.1 s, seed 7, not tuned; all names invented: BotA and BotB are AI crawlers, ArchiveBot an archive, SearchBot a search engine): Part 1 implements the main RFC 9309 rules (group choice by case-insensitive name, "*" fallback, longest match, allow wins ties, 4xx = allowed, 5xx = blocked) and prints seven decisions for BotA. Part 2 creates 4,000 sites with heavy-tailed token counts (top 200 sites = 0.612 of all tokens). Sites start restricting AI crawlers at a low monthly rate, which jumps at month 12 when "BotA is announced" (head sites 4%/month, others 0.4%/month after; 0.2% and 0.05% before). A restricting site picks one robots.txt style: name BotA only (50%), name BotA and BotB (20%), wildcard "*" block with SearchBot allowed (20%), or a misspelled name "BotA-AI" (10%). 60% of restricting sites also ban AI use in their terms; separately some sites ban AI only in their terms (30% of head sites, 5% of others) from month 12. Terms are applied only to the AI crawlers.

Exact output numbers to quote:
- Part 1 decisions for BotA: no file (HTTP 404) allowed; server error (HTTP 503) blocked; names BotA, disallow all → blocked; names botb only → allowed; wildcard disallow all → blocked; misspelled name BotA-AI → allowed; disallow /news with allow /news/open, path /news/open/1 → allowed.
- Part 2, BotA usable share if it obeys robots.txt (all sites / top-200): month 0: 1.000/1.000; 3: 0.998/0.998; 6: 0.998/0.998; 9: 0.996/0.994; 12: 0.984/0.980; 15: 0.935/0.905; 18: 0.894/0.848; 21: 0.866/0.815; 24: 0.804/0.719.
- Part 3, month 24 (all / top-200): BotA ignore 1.000/1.000, robots 0.804/0.719, robots+terms 0.647/0.490; BotB 1.000/1.000, 0.894/0.845, 0.669/0.520; ArchiveBot 1.000/1.000, 0.948/0.925, 0.948/0.925; SearchBot 1.000/1.000 in all three.
- Part 4, month 24: 295 of 4000 sites restrict in robots.txt (69 of the top 200); 27 of them misspelled the crawler name (0.033 of all tokens); 61 used the wildcard, which also blocks the archive (0.052 of all tokens); 209 sites ban AI in their terms while robots.txt is silent (0.136 of all tokens); top-200 share of tokens 0.612.

How to read it: restrictions concentrate on big sites, so the top-200 share falls faster (0.719 vs 0.804 at month 24), echoing Longpre et al.'s head-vs-corpus gap (claims 28–29) — but the toy numbers are invented and must not be compared with theirs. BotB keeps more (0.894) than BotA because many sites name only the famous crawler, echoing the asymmetry in claims 31–32. The archive loses 0.052 of tokens it was never meant to lose, through wildcard blocks (claim 41). Misspelled names give no protection (claim 33). Terms-only bans matter only to a crawler that reads and obeys terms (claim 34); with terms obeyed, BotA's top-200 share drops to 0.490.

**Disclosures the article must make next to the numbers:** all sites, rates, crawler names and styles are invented for illustration, not calibrated to any study; seed 7 was not tuned. The robots.txt parser handles only the rules listed (no `*`/`$` path wildcards, no redirects or caching). The code was changed once after the first run: terms-of-service bans had also been applied to the archive crawler and were then limited to the AI crawlers BotA and BotB, because terms bind AI use (only ArchiveBot's robots+terms figures changed); print labels were also shortened. Say this in the article.

## Outline of the six sections (key point of each)

1. **intuition** — Plain 2–3 sentence summary: "consent" for AI data covers several different things — a person agreeing to use of their personal data, a research participant agreeing to a study, a website signalling crawlers, and a dataset's license — and each has different rules and limits. Then a concrete example: one forum post can be personal data, research material, a page behind a robots.txt file and part of a licensed dataset, all at once. Define authorization (permission from someone entitled to give it) and opt-out (a signal saying "not for this use").
2. **theory** — (a) GDPR: six legal bases (Art. 6), consent conditions (Art. 4(11), Art. 7, Recitals 32, 42, 43), purpose compatibility (6(4)), research consent areas (Recital 33). (b) Common Rule informed consent: elements, key-information-first, waiver criteria, the public-information exemption — US, 2018 text. (c) robots.txt per RFC 9309: groups, matching, status codes, "not access authorization", security note. (d) EU TDM opt-out by machine-readable means (one paragraph, link to `ai-copyright`). (e) Dataset licences: what the provenance audit recorded and found. Equation for usable share with plain reading.
3. **implementation** — Program: RFC rules table, then the crawl simulation; reading as above with disclosures.
4. **limitations** — robots.txt is voluntary and not authorization (claims 17, 22, 27); signals name crawlers, not uses (claim 40); site owners are imperfect proxies for rights holders and data subjects (claim 39); missing signal is not consent (claim 38); robots and terms disagree (claim 34); licence labels on aggregators are often missing or wrong (claims 45–47); research-ethics and GDPR rules are jurisdiction-specific and dated; the audit's forecasts are forecasts (claim 37); the toy is invented.
5. **exercises** — four below.
6. **research** — Open questions as stated by sources: better preference protocols based on use, not crawler identity (claim 40); which signals should be enforceable and how (claim 42); effects on archives and research (claim 41); provenance tooling like Data Provenance Cards (§2.3 of the 2023 paper: an auto-generated, structured bibliography of datasets — can be mentioned). Pointers: `ai-copyright`, `dataset-documentation`, `privacy-engineering`, `ai-privacy`, `model-cards`, `ai-audits`.

## Exercises (with full answers)

1. **Understanding.** Why is a robots.txt file not the same as consent from the people whose data appear on a website? *Answer:* RFC 9309 says its rules are not a form of access authorization; they are requests crawlers are asked to honour, and the RFC says the protocol is not a substitute for real access controls. Longpre et al. note that website administrators are often imperfect proxies for the actual rights holders (for example forums hosting users' posts), and they explicitly make no assertion that a missing robots.txt means consent. Data-protection consent under the GDPR is an indication given by the data subject themselves, freely, specifically and informed. [claims 1, 17, 22, 38, 39]
2. **Hand calculation.** Five sites hold 40, 25, 15, 12 and 8 million tokens. Site 1 blocks crawler "BotA" by name; site 2 blocks "*" (all crawlers); site 3 blocks "BotA-AI" (a name no crawler uses); sites 4 and 5 have no robots.txt. What share of tokens may BotA use if it obeys robots.txt, and what share may an archive crawler use? *Answer:* Total 100 million. BotA is blocked by site 1 (named) and site 2 (wildcard, since no group names it); site 3's group does not match BotA, so no rules apply to it there. BotA may use (15+12+8)/100 = 0.35. The archive crawler is blocked only by site 2: (40+15+12+8)/100 = 0.75. [claims 19, 33; equation]
3. **Boundary / counterexample.** A company says: "We asked users to tick a pre-ticked box, and anyway they can't use the app without agreeing to model training, so we have consent under the GDPR." What do the dated texts say about each point? *Answer:* Recital 32 says pre-ticked boxes, silence or inactivity should not constitute consent. Article 7(4) says that when judging whether consent is freely given, utmost account is taken of whether a service is made conditional on consent to processing not necessary for it, and Recital 43 says consent is presumed not freely given in that situation. Consent is also only one of six bases in Article 6(1); whether another basis could apply is a separate legal question this article does not answer. [claims 2, 7, 8, 10]
4. **Transfer / method choice.** A team wants to build a fine-tuning dataset by combining 30 public datasets from a hosting site. What does the provenance audit suggest they check, and why? *Answer:* Trace each dataset to its original source and find a licence given specifically to the data by its authors, rather than relying on the hosting site's label: the audit found 69–72% of licences "Unspecified" on aggregators, labels too permissive in 16–29% of cases (often code licences mistaken for data licences), and 66% of analysed Hugging Face licences in a different use category from the author's. Record permitted use, attribution and share-alike conditions, and note that share-alike terms in combined datasets may conflict. The authors stress their protocol is not legal advice and enforceability depends on case details. [claims 45–49, 51]

## Chinese terminology

| English | Chinese |
|---|---|
| consent | 同意 |
| informed consent | 知情同意 |
| authorization | 授权 |
| legal basis (for processing) | 合法依据（处理的） |
| personal data | 个人数据 |
| data subject | 数据主体 |
| controller | 控制者 |
| processing | 处理 |
| legitimate interests | 正当利益 |
| freely given, specific, informed and unambiguous | 自由给出、具体、知情且明确 |
| withdraw consent | 撤回同意 |
| pre-ticked box | 预先勾选的复选框 |
| purpose compatibility | 目的兼容性 |
| human subject / research participant | 人类受试者 / 研究参与者 |
| institutional review board (IRB) | 机构审查委员会（IRB） |
| waiver of consent | 豁免知情同意 |
| minimal risk | 最低风险 |
| secondary research | 二次研究 |
| Common Rule | 《共同规则》 |
| crawler | 爬虫 |
| robots.txt / Robots Exclusion Protocol | robots.txt / 机器人排除协议 |
| user agent / product token | 用户代理 / 产品标识 |
| wildcard | 通配符 |
| terms of service | 服务条款 |
| opt-out / preference signal | 选择退出 / 偏好信号 |
| restricted tokens | 受限词元 |
| head / long tail (of domains) | 头部 / 长尾（域名） |
| data provenance | 数据来源（数据溯源） |
| license (dataset) | 许可 / 许可证（数据集） |
| attribution | 署名 |
| share-alike | 相同方式共享 |
| non-commercial | 非商业 |
| aggregator (dataset hosting site) | 聚合平台（数据集托管网站） |
| text and data mining (TDM) | 文本与数据挖掘（TDM） |
| machine-readable | 机器可读 |
| token | 词元 |

## Pitfalls for the writer

- Do not equate robots.txt, terms of service or dataset licences with data-protection consent; keep the four mechanisms separate.
- Do not say robots.txt is "legally binding" or "unenforceable" in your own voice; attribute "not legally enforceable but respected by all major search engines" to Longpre et al., and "not a form of access authorization" to RFC 9309.
- Company names (OpenAI, Anthropic, Google, Common Crawl, Meta, Cohere, Internet Archive) appear only as Longpre et al. report them about April 2024; do not describe any company's current crawler policy or practice. Do not repeat accusations of bypassing robots.txt (the paper mentions reports it says it cannot confirm).
- The 5%/28%/45% headline figures are about C4 (and the head sample) in 2023–2024; keep "about", "in their audit", corpus names and dates. The SARIMA numbers are forecasts.
- Fig. 3 percentages (35.1%, 20.3%) were left out on purpose because their unit is ambiguous in the text; do not add them.
- In the provenance paper, Fig. 2 and §3.1 give different attribution/share-alike percentages (73%/33% vs 85%/30%); these were left out on purpose; do not add them.
- GDPR: say "the GDPR's text says"; do not tell readers which basis to use. Common Rule: US federal rule for covered research; do not generalise to all countries.
- The Belmont Report was not read (site refused); do not cite or describe it.
- Do not repeat GDPR Article 4/5 definitions in depth; link `privacy-engineering`.
- Dates of robots.txt: RFC 9309 says the protocol was originally defined in 1994; Longpre et al. say it was first introduced in 1995 and codified in 2022. When citing the RFC use 1994; do not mix them.
- Chinese: write 同意 for consent; avoid "至关重要"; a bold label ending in Chinese punctuation must use `<strong>…</strong>`.

## Checker corrections (independent check, 2026-12-06)

- Outline item 4 says site owners are imperfect proxies "for rights holders and data subjects". Longpre et al. (2024, Impact & Ethics Statement) say web administrators are often imperfect proxies for the actual **copyright holders**; data subjects are not mentioned there. The article says "copyright holders" only.
- Worked example: the terms-only bans (`tos_only`) apply only to sites that never start restricting in robots.txt during months 0–24 (30% of such top-200 sites, 5% of the others), from month 12. The article says so.
