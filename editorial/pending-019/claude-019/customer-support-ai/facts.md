# customer-support-ai — fact sheet (batch 019)

## Scope

**This article answers:** how AI is used in customer service, and how to judge it. It covers routing tickets by intent (intent classification), the split between agent assist (suggested replies and knowledge links shown only to a human agent) and fully automated answers, assistants grounded in a knowledge base, confidence thresholds and escalation to humans, how support work is measured (average handle time, chats per hour, resolution rate, resolutions per hour, net promoter score, requests to speak to a manager), what the best field evidence found (Brynjolfsson, Li and Raymond, "Generative AI at Work"), and the risk of an automated assistant stating a policy that does not exist (one tribunal decision). A synthetic ticket queue shows routing errors, the threshold trade-off between automation, wrong answers and human workload, the effect of a "knowledge-base article retrieved" gate, a cost rule for the threshold, and an invented illustration of uneven gains by agent tenure.

**Neighbouring topics (catalogue IDs):**
- Published, link: `dialogue-systems` (dialogue state, clarification, task success), `text-classification` (classifiers, abstention), `rag` (retrieval-augmented generation), `rag-evaluation`, `llm-hallucinations`, `llm-calibration` and `calibration-metrics` (whether confidence matches accuracy), `conformal-prediction`, `tool-use`, `agent-evaluation`, `human-evaluation`, `llm-as-judge`, `difference-in-differences` (the evidence design), `application-selection` (just published: which problems suit AI), `fraud-detection` (alert budgets, a similar capacity trade-off).
- Batch-019 siblings, unpublished, inline code only: `human-ai-teaming`, `product-experimentation`, `roi-measurement`.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `brynjolfsson-genai-at-work-2023-scoped-019` (new) | E. Brynjolfsson, D. Li, L. Raymond, "Generative AI at Work". arXiv:2304.11771v2 (6 Nov 2024; title page "November 7, 2024, First Draft: 23 April 2023"), PDF fetched from arxiv.org and read as pdftotext output. The arXiv abstract page gives the journal reference Quarterly Journal of Economics 140(2), 889–942 (2025), DOI 10.1093/qje/qjae044; the NBER page for w31161 lists the same published version (issue date April 2023, revised November 2023). Read the whole main text, pp. 1–36: abstract, introduction, §1 (technical primer; economic impacts), §2 (customer support and generative AI; data firm background incl. the three industry metrics; AI system design), §3 (rollout; summary statistics; empirical strategy, Eq. 1), §4 (overall impacts incl. Tables 2–3 as described in the text; RCT pilot; IV; robustness; heterogeneity by skill and tenure; experience curve), §5 (adherence; learning during outages; routine vs non-routine topics; English fluency; textual convergence), §6 (customer sentiment; requests to speak to a manager; attrition), §7 conclusion. Not read: the appendix (pp. 37 onward: references, appendix figures and tables A.1–A.18, sample construction). Table and figure values are used only where the text states them. |
| `casanueva-banking77-2020-scoped-019` (new) | I. Casanueva, T. Temčinas, D. Gerz, M. Henderson, I. Vulić, "Efficient Intent Detection with Dual Sentence Encoders", arXiv:2003.04807v1 (10 Mar 2020), PolyAI. PDF read in full as pdftotext (both plain and layout modes for tables): abstract, §1, §2 (dual encoders, MLP classifier), §3 (BANKING77: 13,083 queries, 77 intents; Tables 1–2), §4 (few-shot setups of 10 and 30 examples per intent; models), §5 (Table 3 accuracies, Table 4 hyperparameter variation, Tables 5–6 resource efficiency, discussion), §6 conclusion. References skimmed. The venue is not stated in the arXiv v1 PDF, so the article calls it a 2020 arXiv paper. |
| `moffatt-air-canada-2024-scoped-019` (new) | Moffatt v. Air Canada, 2024 BCCRT 149, Civil Resolution Tribunal of British Columbia, small claims, decision issued 14 February 2024 (file SC-2023-005609, tribunal member Christopher C. Rivers). Read the full reasons, paragraphs 1–47 and footnotes 1–2, from the tribunal's own decision site (decisions.civilresolutionbc.ca, item 525448, iframe view), fetched as HTML and converted to text. |

Notes from the user's Obsidian vault: none consulted.

Not read (not cited): the QJE published version itself (publisher page not opened; the arXiv v2 text was read); appendix of the Brynjolfsson paper; any vendor documentation for support chatbots or agent-assist products; news coverage of the tribunal case; studies of fully automated chatbots' effect on customers (none read, so the article does not claim such effects); the BANKING77 venue page.

## Key claims

1. Brynjolfsson, Li and Raymond study the staggered introduction of a generative AI conversational assistant using data from 5,172 customer support agents; in total they observe 3 million chats, of which 1.2 million by 1,636 agents after AI access. [bryn abstract; §3.2]
2. The data firm is a Fortune 500 enterprise software company; agents (mostly in the Philippines; 89% outside the US) answer technical support questions from US small businesses by chat; chats were assigned by agent availability; sessions average about 40 minutes. [bryn §2.2; §3.2]
3. The firm measures agents with three standard industry metrics: average handle time (average time to finish a chat), resolution rate (share of conversations resolved) and net promoter score (share of surveyed customers who would recommend the agent minus share who would not). [bryn §2.2]
4. The authors' main productivity measure is resolutions per hour (RPH); they also measure average handle time (AHT), chats per hour (CPH, which counts multitasking), resolution rate (RR) and net promoter score (NPS). [bryn §3.2]
5. The tool builds on a recent GPT model fine-tuned on customer–agent conversations labelled with outcomes (resolution, handle time) and flagged for top performers, with further training similar in spirit to Ouyang et al. to favour empathy, appropriate technical documentation and professional language. [bryn §2.3]
6. It produces real-time suggested replies and links to the firm's internal technical documentation, based on the conversation history; it is shown only to the agent, who may use, edit or ignore it; it gives no suggestion when it has too little training data for the situation. The authors say giving the agent final decision rights reduces the chance that off-topic or incorrect output reaches customers. [bryn §2.3]
7. Rollout took place mainly in fall 2020 and winter 2021 after a small randomized pilot; access timing varied because of limited onboarding sessions and a fixed licence budget, effectively at the individual level within teams. [bryn §3.1]
8. The main estimate is a difference-in-differences regression with year-month fixed effects, agent fixed effects and tenure fixed effects (Eq. 1); dynamics use the Sun and Abraham interaction-weighted estimator; results are similar with other robust estimators. [bryn §3.3; §4.1.3]
9. With agent and tenure fixed effects, AI access raises resolutions per hour by 0.30 chats, 15.2% over the pre-treatment mean of 1.97; without agent fixed effects the estimate is 0.47 chats (23.9%). [bryn §4.1, Table 2 as stated in text]
10. AI access lowers average chat duration by 3.7 minutes (8.5% of a 43-minute baseline), raises chats per hour by 0.37 (about 15% of 2.4), raises resolution rate by a small and statistically insignificant 1.3 percentage points (baseline 82%), and leaves net promoter score essentially unchanged (−0.12 points, mean 80%). [bryn §4.1, Table 3 as stated in text]
11. A pilot with about 50 workers, about half randomized to treatment (22 identifiable treated workers), shows similar magnitudes for resolutions per hour and handle time. An instrumental-variables version using team-level adoption dates gives 0.55 resolutions per hour. [bryn §4.1.1; §4.1.2]
12. Gains are uneven by pre-AI skill: the lowest skill quintile gains 0.5 resolutions per hour (36%); the most skilled see no productivity increase and small but statistically significant declines in resolution rate and customer satisfaction. [bryn §4.2.1] (The introduction gives "approximate increase of 30%" for less-skilled and less-experienced workers; quote §4.2.1's 36% for the lowest skill quintile.)
13. Gains are uneven by tenure: agents with less than one month of tenure gain 0.7 resolutions per hour; agents with more than a year show no effect on resolutions per hour, and small but statistically significant negative effects on resolution rate and customer satisfaction. [bryn §4.2.2]
14. Treated agents with two months of tenure perform as well as or better than untreated agents with more than six months on many outcomes. [bryn introduction; §4.2.3]
15. Agents follow suggestions selectively: average adherence is 38% (interquartile range 23–50%); estimated gains rise from about 10% in the lowest adherence quintile to close to 25% in the highest. Adherence rises over time; the authors note top agents may over-rely on suggestions. [bryn §5.1]
16. During software outages when no suggestions were available, previously exposed workers still handled chats faster than before AI, more so with longer exposure and higher adherence; the authors read this as durable learning. [bryn §5.2]
17. The largest handle-time reductions were for moderately rare problems (about 14%, topics in the 75th–90th percentile of rarity), versus about 10% for the most routine topics and about 11% for the rarest. [bryn §5.3]
18. Customer sentiment in chats improved by 0.18 points (about half a standard deviation); customer requests to speak to a manager fell by almost 25% from a baseline of about 6 percentage points; attrition fell for agents with under 6 months of tenure (about 10 points, 40% of a 25% baseline), a result the authors say needs more caution. [bryn §6.1–6.3]
19. The authors caution that the findings concern one tool, one firm and one occupation, are partial-equilibrium and medium-run, and do not show wage or employment effects; a back-of-the-envelope calculation suggests the same volume could be handled with 12% fewer worker-hours. [bryn introduction; §7]
20. They note LLM-based tools can produce false or misleading information unpredictably, and that human–AI combinations in earlier decision-support studies often underperformed. [bryn §1.2]
21. Intent detection classifies a user's utterance into one of several predefined intents; Casanueva et al. call a wrong intent the first point of failure of a conversational agent. [casanueva §1 and footnote 1]
22. BANKING77 contains 13,083 customer service queries labelled with 77 fine-grained intents in one domain (banking); some intents overlap, such as reverted versus failed top-up. [casanueva §3, Tables 1–2]
23. The authors argue few-shot setups (10 or 30 examples per intent) resemble how commercial systems start in a new domain. [casanueva §4]
24. On BANKING77, a classifier on fixed USE+ConveRT sentence encodings reaches 85.19% accuracy with 10 examples per intent and 93.36% with full data; fine-tuned BERT-large reaches 83.42% and 93.66%. Dual encoders help most in few-shot settings and train in minutes on a CPU. [casanueva Table 3; §5; §6]
25. The authors list out-of-scope prediction as future work. [casanueva §6]
26. In Moffatt v. Air Canada (2024 BCCRT 149), an airline website chatbot told a customer they could apply for a bereavement fare retroactively within 90 days; the airline's linked "Bereavement travel" webpage said the policy did not apply after travel. [moffatt ¶2, ¶15–17]
27. The airline argued it was not liable for information from the chatbot; the tribunal called this "a remarkable submission" and held the company responsible for all information on its website, whether from a static page or a chatbot; customers should not have to double-check one part of a website against another. [moffatt ¶27–29]
28. The tribunal found negligent misrepresentation and ordered the airline to pay $650.88 in damages, $36.14 in pre-judgment interest and $125 in fees ($812.02 in total). [moffatt ¶32, ¶40, ¶44]
29. The airline did not provide information about the nature of its chatbot; the decision does not say whether it used a language model. [moffatt ¶14]

## Equations

Resolutions per hour (an identity we use; consistent with the paper's baseline means 2.4 × 0.82 ≈ 1.97):
$$\text{RPH}=\text{CPH}\times\text{RR}$$
CPH: chats handled per hour; RR: share of chats resolved.

The paper's main regression (Eq. 1):
$$y_{it}=\delta_t+\alpha_i+\beta\,\text{AI}_{it}+\gamma X_{it}+\epsilon_{it}$$
y: outcome for agent i in month t; δ: month fixed effects; α: agent fixed effects; AI: 1 once the agent has access; X: tenure fixed effects; β: the effect of access.

Overall resolution under a confidence threshold (ours):
$$R(\tau)=a(\tau)\,\big(1-e(\tau)\big)+\big(1-a(\tau)\big)\,r_h$$
a: share automated at threshold τ; e: wrong-answer rate among automated answers; r_h: resolution rate of human-handled tickets.

Cost rule for automating (ours; assumes the confidence c is calibrated):
$$\text{automate}\iff (1-c)\,C_w<C_h\iff c>1-\frac{C_h}{C_w}$$
C_w: cost of a wrong automated answer; C_h: cost of a human handling.

## Worked example (example.py; synthetic, seed 2019 = batch number, not tuned; < 0.1 s)

- 20,000 tickets over 7 intents (password 30%, billing 20%, payroll 18%, bank transfer 12%, tax form 8%, refund policy 7%, other 5%). Knowledge-base articles exist for the first five; none for refund policy or other.
- Intent classifier accuracy assumed 0.92; realised 0.916, 1,674 misrouted tickets.
- Without automation: 20,000 human tickets, resolved 0.852 (assumed human resolution 0.85).
- Assistant answers when confidence ≥ τ (no gate): τ = 0.50: 90.2% automated, 28.3% of them wrong, 255.1 wrong per 1000 tickets, 789 wrong refund-policy answers, resolved 0.731. τ = 0.90: 25.3%, 15.2%, 38.5, 159, resolved 0.852. τ = 0.95: 12.7%, 12.2%, 15.4, 70, 17,468 human tickets, resolved 0.856.
- With the gate "a KB article was retrieved": τ = 0.50: 80.4% automated, 23.1% wrong, 185.9 per 1000, 84 policy errors, resolved 0.786. τ = 0.80: 47.1%, 15.2%, 71.4, 50, 10,582 human, 0.850. τ = 0.90: 23.8%, 11.7%, 27.9, 30, 15,238 human, 0.861. τ = 0.95: 12.1%, 9.3%, 11.2, 14, 17,588 human, 0.859.
- Cost rule with C_w = 10, C_h = 1: threshold 0.90. Cost per ticket (gate on): 2.055 (0.50), 1.544 (0.70), 1.243 (0.80), 1.041 (0.90), 0.992 (0.95). All-human cost would be 1.000 (derived: 1 × 20,000 / 20,000).
- Illustration (invented rule: assistant closes half the gap to a ceiling of 2.9 RPH, minus 0.03): tenure 0–2 months 1.76 → 2.30 (+31%); 2–6: 2.27 → 2.55 (+13%); 6–12: 2.58 → 2.71 (+5%); 12–24: 2.75 → 2.80 (+2%); all agents +5%.

Interpretation: a confidence threshold trades automation for errors. Two error sources are invisible to the confidence score: misrouted tickets (wrong article) and questions with no article (the model improvises a policy). The gate removes most improvised policy answers (789 → 84 at τ = 0.50; 159 → 30 at 0.90), but misrouted policy questions still get answers from the wrong article. Among gated answers at τ = 0.90, only 88.3% are right (1 − 0.117), below the 0.90 the cost rule assumes, so the cheapest threshold here is stricter (0.95), and even it saves little against all-human handling (0.992 vs 1.000). The "resolved" column treats a correct automated answer as resolved, which favours automation; real resolution needs the customer's confirmation. The productivity illustration shows why an average depends on the mix of agents: big gains for new agents can coexist with a small average when most agents are experienced. It is not a reproduction of the paper's estimates.

## Exercises (with answers)

1. (Understanding) Why is agent assist (suggestions shown only to the agent) lower-risk than sending the assistant's text straight to customers? Answer: a person reads every message before it goes out and can ignore or edit it; Brynjolfsson et al. say final decision rights reduce the chance that off-topic or incorrect outputs reach customers, and their tool stays silent without enough training data. Fully automated answers lack that check, so errors reach customers directly and the business answers for them (the tribunal case).
2. (Hand calculation) An agent handles 2.4 chats per hour and resolves 82% of them. What is RPH? If AI raises RPH by 0.30, what percentage gain is that over a 1.97 baseline? Answer: 2.4 × 0.82 = 1.968 ≈ 1.97; 0.30 / 1.97 = 15.2%. Second part: with C_w = 10 and C_h = 1, what threshold does the cost rule give, and what is the toy's cost per ticket at τ = 0.90 given 27.9 wrong answers per 1000 tickets and 15,238 of 20,000 tickets sent to people? Answer: 1 − 1/10 = 0.90; 10 × 0.0279 + 15,238/20,000 = 0.279 + 0.762 = 1.041.
3. (Boundary/counterexample) A team raises the confidence threshold from 0.90 to 0.99, expecting wrong answers to vanish. Why might they not? Answer: errors that the model is confident about remain: misrouted tickets answered from the wrong article and questions with no article. In the toy at τ = 0.95 with the gate, 9.3% of automated answers are still wrong, and 14 refund-policy errors remain because misrouted policy questions retrieved some other article. Fix the inputs too: better routing, coverage checks, and answering only when the retrieved article actually covers the question.
4. (Evidence judgment) A vendor slide says "Generative AI at Work proved that AI raises customer satisfaction." Is that accurate? Answer: no. Net promoter score did not change significantly on average (−0.12 points), and the most skilled and most experienced agents saw small significant declines in resolution rate and satisfaction. What did improve was customer sentiment in chat text (+0.18) and fewer requests for a manager (almost 25% fewer). And it is one tool in one firm.
5. (Transfer/method choice) A company pilots suggested replies and reports a 5% average gain in resolutions per hour. What should it check before deciding? Answer: break results down by tenure and skill (in our invented illustration, +31% for agents under two months but +5% overall because most agents are experienced); check quality measures (resolution rate, satisfaction) for top agents; use a credible comparison (staggered rollout with difference-in-differences, or a randomized pilot) rather than before/after; watch adherence; and remember the gains were measured with an assist design, not full automation.

## Chinese terminology

| English | Chinese |
|---|---|
| customer support / customer service | 客户支持 / 客服 |
| ticket | 工单 |
| intent classification / intent detection | 意图分类 / 意图识别 |
| routing | 路由（分派） |
| agent (human support agent) | 客服人员（坐席） |
| agent assist | 坐席辅助 |
| suggested reply | 建议回复 |
| knowledge base, article | 知识库、知识库文章 |
| grounded answer | 有依据的回答（基于检索到的文章作答） |
| retrieval-augmented generation | 检索增强生成 |
| confidence threshold | 置信度阈值 |
| automation rate | 自动化率 |
| escalation / handoff to a human | 升级 / 转人工 |
| hallucination | 幻觉 |
| average handle time (AHT) | 平均处理时长（AHT） |
| chats per hour (CPH) | 每小时会话数（CPH） |
| resolution rate (RR) | 解决率（RR） |
| resolutions per hour (RPH) | 每小时解决数（RPH） |
| net promoter score (NPS) | 净推荐值（NPS） |
| customer sentiment | 客户情绪 |
| adherence | 采纳率 |
| tenure | 任职时长 |
| difference-in-differences | 双重差分 |
| staggered rollout | 分批推行 |
| fixed effects | 固定效应 |
| few-shot | 少样本 |
| out-of-scope query | 超出范围的问题 |
| negligent misrepresentation | 过失性失实陈述 |
| attrition | 离职率 |

## Pitfalls for the writer

- The 15% is an average effect of access to one assistant on resolutions per hour in one firm; not a general productivity number for AI in customer service.
- Resolution rate and NPS did not change significantly on average; do not say AI improved satisfaction. Sentiment and manager requests did change.
- Report the heterogeneity exactly: lowest skill quintile +36% (0.5 RPH); tenure under one month +0.7 RPH; no RPH effect for the most skilled or for tenure over a year; small significant declines in resolution rate and satisfaction for the most skilled and most experienced.
- The tool was agent assist, not a customer-facing chatbot. Do not transfer the results to full automation.
- The tribunal decision does not say the chatbot was generative AI; describe it as a website chatbot. It is a small-claims decision of one provincial tribunal; do not present it as general law. No advice to readers.
- BANKING77 accuracies are on a benchmark, not deployment; at full data, fine-tuned BERT was slightly higher (93.66 vs 93.36).
- The threshold formula, cost rule, RPH identity and all toy numbers are ours; the seed (2019) was the batch number, not chosen for the result.
- The illustration of uneven gains uses an invented rule; it echoes the direction of the paper's finding, not its magnitudes.

## Checker corrections (independent AI check, 2026-12-04)

- Claim 26: the chatbot's screenshot (¶15) gives the 90-day window as counted from the date the ticket was issued, not from travel; the article now says so.
- Claim 11: the pilot's control-group data were not available to the researchers (§4.1.1); they compared the 22 identifiable treated workers with then-untreated colleagues. The article now states this.
- Adherence: §5.1 gives 38% (IQR 23–50%), while the paper's own overview at the start of §5 says 35%; the article reports 38% and notes the discrepancy.
- The tribunal decision writes amounts with a plain dollar sign; Canadian dollars is an inference from the tribunal's location, and the article now says so.
- The claim that the decision "is often cited in discussions of AI liability" had no read source and was removed.
