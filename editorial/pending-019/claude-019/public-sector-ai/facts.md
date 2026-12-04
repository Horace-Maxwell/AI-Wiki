# public-sector-ai — fact sheet (batch 019)

## Scope

**This article answers:** what "AI in public services" usually means in practice (risk scores that decide which benefit claims, hotline calls or tax files get human attention; document processing; chatbots), why the stakes differ from commerce (rights and benefits, no exit option for the public, legal duties of fairness and lawfulness), what two documented cases show when read in their own primary documents (the Allegheny Family Screening Tool, from its developers' 2018 FAT* paper; the Dutch childcare-benefit risk-classification model, from the Dutch Data Protection Authority's 16 July 2020 investigation report), how algorithm registers and procurement terms try to make tools visible (the UK Algorithmic Transparency Recording Standard, from its GOV.UK pages), and why accountability needs a working review and appeal path. A synthetic benefits agency shows false positives among eligible claimants at a review cut-off, how a proxy weight shifts who gets flagged, how much an appeal route corrects given an appeal rate, and how a debt rule that averages annual income invents debts for honest people with irregular income.

**Neighbouring topics (catalogue IDs):**
- Published, link: `fraud-detection` (alert queues, precision at capacity), `credit-modeling` (adverse decisions and reasons), `clinical-prediction` (risk scores in care, dataset shift), `customer-support-ai` (chatbots), `document-intelligence` (document processing), `calibration-metrics`, `uncertainty-calibration`, `slice-evaluation`, `evaluation-reporting`, `dataset-documentation`, `human-evaluation`, `shap`, `lime`, `interpretable-models`, `counterfactuals`, `application-selection`.
- Batch-019 siblings, inline code only: `fairness-definitions`, `fairness-tradeoffs`, `algorithmic-discrimination`, `ai-risk-management`, `responsible-ai`, `ai-privacy`, `application-failure-analysis`, and `human-ai-teaming` (written in the same pair; link only if both publish together — the integrator decides; drafts keep it as inline code).
- Not covered here: legal analysis of any jurisdiction; national AI strategies; the EU AI Act (`eu-ai-act`, unpublished).

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `chouldechova-afst-2018-scoped-019` (new) | A. Chouldechova, E. Putnam-Hornstein, D. Benavides-Prado, O. Fialko, R. Vaithianathan, "A case study of algorithm-assisted decision making in child maltreatment hotline screening decisions", Proceedings of Machine Learning Research 81 (Conference on Fairness, Accountability and Transparency, 2018), PDF from proceedings.mlr.press, pdftotext. Read the whole body pp. 1–14: abstract, §1 intro, §2 models (2.1 then and now, 2.2 data, current model, validation issues, rebuild, Table 1), §3 predictive bias (human bias, calibration, accuracy equity and error rates, Figs. 2–5 captions), §4 (oracle test, fairness as a process property, ethical review), §5 (selective labels, implementation challenges). Not read: references and the supplement. |
| `ap-toeslagen-nationaliteit-2020-scoped-019` (new) | Autoriteit Persoonsgegevens (Dutch Data Protection Authority), "Belastingdienst/Toeslagen: De verwerking van de nationaliteit van aanvragers van kinderopvangtoeslag", investigation report z2018-22445, signed The Hague 16 July 2020, 84-page PDF in Dutch from autoriteitpersoonsgegevens.nl, pdftotext. Read: table of contents, Samenvatting (p. 3–4), Inleiding (pp. 5–6, first part), §2.3 on the risk-classification model (pp. 14–18), the closing paragraph of §3 "Ten slotte" (p. 57), §4 Eindconclusie (pp. 58–59). Not read: §2.1, §2.2, §2.4, §3.1–3.9 reasoning, annexes. Translations below are mine. |
| `uk-atrs-hub-scoped-019` (new) | GOV.UK collection page "Algorithmic Transparency Recording Standard Hub" (Government Digital Service), read via the GOV.UK content API: first published 2023-01-05, last public update 2025-05-08 (change history: template update 2025-05-08; scope policy added 2024-12-17; new template and records search page 2024-03-07). Whole page body read. |
| `uk-atrs-scope-policy-2024-scoped-019` (new) | GOV.UK "Algorithmic Transparency Recording Standard (ATRS) mandatory scope and exemptions policy", published 2024-12-17 (no later change), read in full via the content API: §1 summary, §2 introduction, §3 organisations in scope (3.1, 3.2 phases), §4 tools in scope (4.1–4.3), §5 exemptions (5.1–5.3 incl. commercial sensitivity), Annex 1 examples. |
| `green-chen-disparate-2019-scoped-019` (new; shared with `human-ai-teaming`) | B. Green, Y. Chen, "Disparate Interactions: An Algorithm-in-the-Loop Analysis of Fairness in Risk Assessments", FAT* '19, author-hosted PDF (benzevgreen.com), pdftotext. Read pp. 1–9 body: abstract, §1, §2 related work (automation bias, algorithm aversion), §3 design, §4 results (Table 1, 4.2–4.4), §5 discussion, 5.1 algorithm-in-the-loop, 5.2 limitations. Not read: appendix tables and figures A.x, references. |

**Not read, so not used:** the Royal Commission into the Robodebt Scheme report (robodebt.royalcommission.gov.au timed out for curl and for the fetch tool on 2026-12-04; the APO mirror returned HTTP 403; not worked around). The article therefore says nothing about Robodebt; the income-averaging part of the example is a generic, labelled illustration. The Dutch parliamentary inquiry report and the AP's later fine were not read and are not mentioned. GDPR text on EUR-Lex returned an empty bot-check response; not used.

## Key claims

Allegheny Family Screening Tool (AFST)
1. US child protection agencies receive more than 3.6 million referrals a year; screening practice is left to each jurisdiction. [chouldechova §1]
2. The paper frames predictive analytics in child welfare as contentious: families in poverty or particular racial and ethnic groups may be disadvantaged because more administrative data are kept about them, while caseworker judgement is itself potentially biased. [chouldechova abstract, §1]
3. Before the tool (April 2010–May 2016), 52% of reports were screened out; 53% of screened-out children were re-referred within 2 years. [chouldechova §2.1]
4. The deployed AFST shows call screeners a score from 1 to 20 for the likelihood of out-of-home placement within 2 years, conditional on being screened in; placement was chosen partly because screeners do not decide it, which limits a feedback loop. [chouldechova §2.1]
5. The tool was never intended to replace human decisions; it uses administrative data only and not the allegation, so it can miss acute incidents described in the call. [chouldechova §2.1]
6. Data: 76,964 referral records (April 2010–July 2014), over 800 variables; models trained only on screened-in cases (46,503 records), a version of the selective labels problem. [chouldechova §2.2.1, §5.1]
7. The deployed model (since August 2016) is a logistic regression on 71 features; its score is the ventile of the predicted probability; the top 15% (scores 18+) were flagged as "mandatory screen-ins", which supervisors can override. [chouldechova §2.2.2]
8. The authors report two validation mistakes in the original evaluation — records of the same referral split between train and test, and feature selection on the full data — which made reported AUCs over-optimistic; they say this would not have changed the deployment decision. [chouldechova §2.2.3]
9. In the 2017 rebuild (corrected split, top-25% cut-off at score 16), test AUC/TPR/FPR were: AFST copy 0.74/0.54/0.20; random forest 0.77/0.58/0.20; XGBoost 0.80/0.61/0.19. [chouldechova Table 1]
10. Calibration by race for the AFST copy: screened-in referrals scoring 20 led to placement in 50% of cases involving Black children and 30% involving White children. [chouldechova §3.2, Fig. 4]
11. At the 25% cut-off, false positive rates differed across groups, significantly higher for the Mixed-race subgroup; whether error-rate imbalance indicates bias is described as widely contested. [chouldechova §3.3]
12. "Oracle test": even with perfect prediction, concerns remain — target variable bias, mismatch between the target and the decision criteria, explainability, effects of interventions. [chouldechova §4.1]
13. In practice, supervisors overrode nearly 1 in 4 mandatory screen-ins, with rates varying across supervisors; screening decisions tracked the call workers' own risk-safety ratings more closely than the AFST score; the authors conclude fairness is a process property, not just a model property. [chouldechova §4.2, §5.2]
14. An independent ethical review commissioned before deployment shaped use: scores are not shared with investigating workers, to avoid confirmation bias. [chouldechova §4.3]

Dutch childcare benefit (AP report, 16 July 2020)
15. About 583 thousand households received childcare benefit; the benefits office (Toeslagen) grants, pays and recovers it. [ap Samenvatting p. 3]
16. Since 2013 Toeslagen used a self-learning "risk-classification model" that compares each application with examples of correct and incorrect ones, uses some tens of indicators, outputs a score between 0 and 1, and selects high-risk applications for manual review; selected decisions were not issued automatically. [ap §2.3.1]
17. Per Toeslagen's statements in the report: the 100 highest-scoring applications per month went to staff, in principle all with score above 0.8; the reviewing employee could not see which indicators produced the score; consequences could include holding back advance payments and requests for documents. [ap §2.3.1]
18. "Dutch / non-Dutch nationality" was an indicator in the model, documented from at least March 2016 until October 2018, when it was removed because it no longer added predictive value. [ap §2.3.2–2.3.3]
19. The AP concluded that three kinds of nationality processing were unlawful (not necessary for the public task) and that two — the model indicator and use in tackling organised fraud — were discriminatory and therefore "improper" (onbehoorlijk) under data-protection law. These are the regulator's conclusions in this report. [ap Samenvatting, §4]
20. The AP remarks that processing, even unintentionally, can be discriminatory, and asks organisations to reconsider which data they hold and who needs access. [ap Samenvatting p. 3–4]
21. Context stated in the report: from 2011 Toeslagen's focus shifted toward fraud control; in 2019 media and parliament reported parents wrongly labelled as fraudsters, sometimes repaying thousands of euros ("Toeslagenaffaire"); the National Ombudsman (2017) and an advisory committee had criticised the approach. [ap §1]

Registers and procurement
22. The ATRS is a standard way for public sector bodies to publish how and why they use algorithmic tools; it is mandatory for UK government departments and for arm's-length bodies that deliver public or frontline services, and recommended more widely. [atrs-hub]
23. It was piloted from 2022, mandated across government departments on 6 Feb 2024; the scope policy was published 17 Dec 2024. [atrs-scope §2; atrs-hub]
24. A record is required for tools that have significant influence on a decision-making process with public effect, or directly interact with the public; examples in scope include a score to help determine benefit eligibility and a website chatbot; mandatory for tools in beta/pilot or production. [atrs-scope §4.2–4.3, Annex 1]
25. Context matters: the same image-to-text tool is out of scope for archiving but in scope when it digitises application forms, since poor performance on some handwriting could affect applicants. [atrs-scope §4.2]
26. Exemptions follow the Freedom of Information Act logic; commercial-sensitivity exemptions should be applied with care, and buyers should state transparency expectations in tenders. [atrs-scope §5.1, §5.3]

Human oversight evidence (shared)
27. In an online experiment with 554 lay participants, people shown a pretrial risk assessment did better than without it but worse than the assessment alone (average Brier reward 0.786 vs 0.807; false positive rate 14.8% vs 10.1%), and deviated toward higher risk more often for Black than White defendants (30.0% vs 22.0%). The authors stress participants were not judges. [green §4.2, §4.4.2, §5.2]

## Equations

Screening cut-off and the false positive rate among eligible claimants:

$$\text{flag}_i=\mathbf 1[s_i\ge c],\qquad \mathrm{FPR}=P(\text{flag}\mid\text{eligible})$$

$s_i$ risk score, $c$ cut-off chosen so a fixed share is flagged.

Appeal correction (independent appeal decisions assumed):

$$E[\text{corrected}]=R\cdot a\cdot w,\qquad E[\text{still wrong}]=R\,(1-a\,w)$$

$R$ wrongful refusals, $a$ appeal rate, $w$ chance an appeal by an eligible person succeeds.

Averaging rule (our illustration):

$$b(I)=\max\!\big(0,\;B-\tau\max(0,\,I-F)\big),\qquad D_{\text{avg}}=\sum_{m\in\text{on}}\big[b(I_m)-b(\bar I)\big],\quad \bar I=\tfrac{1}{12}\sum_{m=1}^{12} I_m$$

$B$ full benefit, $F$ income-free area, $\tau$ taper, $I_m$ income in month $m$, "on" = months on benefit.

## Worked example (example.py, seed 2019; numbers to quote)

- 100,000 claims; 3,425 incorrect (0.034); incorrect-claim rate group 0.042, others 0.032 (group = 20% of claimants; designed small difference).
- Score without group weight, flag top 10% (10,000): catches 0.486 of incorrect claims, precision 0.167; eligible flagged: all 0.086, group 0.090, others 0.085.
- Score with a 0.6 weight on group membership: catches 0.478, precision 0.164; eligible flagged all 0.087, group 0.184, others 0.063.
- 8,335 eligible claimants flagged (83.3% of flags); with an 0.85 chance of being cleared at review, 1,209 are refused wrongly.
- Appeal win rate 0.90. Appeal rate 0.1: corrected 109 (0.090), still wrong 1,100; 0.3: 322 (0.266), 887; 0.6: 657 (0.543), 552. Formula: 0.3 × 0.9 = 0.27.
- Debt rule: steady 600/month on benefit all year → averaged debt 0; seasonal (6 months 2,400 off benefit, 6 months 0 on benefit) → averaged debt 2,700 while true debt 0.
- Population of 10,000 honest people with irregular work: 8,409 (0.841) get a false debt, mean 2,132; among those with some but not all months of work, 0.993.

## Exercises (with answers)

1. (Understanding) Why did the AFST team predict placement rather than re-referral or substantiation? — Placement is observable, a proxy for severe harm, and not decided by screeners, which limits a feedback loop where staff make the predicted outcome happen; the re-referral model lacked buy-in and re-referral was judged a poor measure. [chouldechova §2.1]
2. (Hand calculation) 1,000 eligible claimants are wrongly refused, 20% appeal and 85% of appeals succeed. How many remain wrongly refused? — 1000 × (1 − 0.2 × 0.85) = 830.
3. (Hand calculation) Benefit 1,000, free area 300, taper 0.5. Someone earns 3,000 in each of 4 months off benefit and 0 in 8 months on benefit. Averaged-rule debt? — Average = 12,000/12 = 1,000; b(1000) = 1000 − 0.5 × 700 = 650; debt = 8 × (1000 − 650) = 2,800; true debt 0.
4. (Boundary) A team removes a protected attribute and shows the score is calibrated by group. Is the screening fair? — Not settled: the AFST paper shows calibration and error-rate balance can conflict when base rates differ, the target may be a biased proxy, and humans override the score; fairness is a process property. See also `fairness-tradeoffs`.
5. (Transfer) An agency buys a chatbot that answers benefit questions and a vendor scoring tool. What would the ATRS scope policy say? — Both are in scope (direct public interaction; significant influence on a decision with public effect, e.g., eligibility); commercial exemptions should be applied with care and tenders should state transparency expectations.

## Chinese terminology

public sector 公共部门；public services 公共服务；benefits eligibility 福利资格；fraud screening 欺诈筛查；risk score 风险评分；child welfare hotline 儿童保护热线；screen in / screen out 筛入（立案调查）/ 筛出；out-of-home placement 安置离家（寄养安置）；mandatory screen-in 强制筛入；override 推翻（人工改判）；selective labels 选择性标签；calibration 校准；false positive rate 假阳性率；precision 精确率；recall/TPR 召回率（真阳性率）；oracle test 神谕测试；target variable bias 目标变量偏差；risk-classification model 风险分类模型；indicator 指标；data protection authority 数据保护机构；algorithm register 算法登记册；Algorithmic Transparency Recording Standard 算法透明度记录标准（ATRS）；arm's-length body 政府独立机构；procurement 采购；tender 招标；appeal 申诉；administrative review 行政复核；income averaging 收入平均；income-free area 免扣收入额；taper rate 递减率；proxy 代理变量；accountability 问责。

## Pitfalls for the writer

- Do not say "the Dutch tool was racist" or any legal conclusion of your own; write "the Dutch Data Protection Authority concluded in its 16 July 2020 report that…".
- Do not mention Robodebt, the Dutch fine, the 2021 cabinet resignation or any number not in the read documents.
- AFST numbers are from the developers' own paper (2018); later evaluations were not read.
- Green & Chen used laypeople on Mechanical Turk, not judges.
- ATRS: "mandatory for central government departments and in-scope ALBs" — not for all public bodies.
- The example's group weight, rates and costs are invented; it demonstrates mechanisms only.

## Checker corrections (2026-12-04, independent AI check)

- Claim 17: the AP report says the model scores all applications each month and the 100 highest-scoring ones are offered for manual checking; separately, according to Toeslagen, in principle all applications scoring above 0.8 are checked by hand, topped up with the highest scorers below 0.8 (§2.3.1). The article now keeps these two statements apart.
- Claim 22: the ATRS hub says the standard is mandatory for all government departments and for arm's-length bodies that deliver public or frontline services or directly interact with the general public. The scope policy says the mandatory requirement currently applies to central government (§3.1).
- Claim 9: Table 1 of the AFST paper reports five models (also logistic regression on all variables, 0.70/0.49/0.21, and SVM, 0.77/0.57/0.20); the article shows three and says so.
