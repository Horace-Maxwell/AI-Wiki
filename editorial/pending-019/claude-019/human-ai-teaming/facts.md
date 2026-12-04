# human-ai-teaming — fact sheet (batch 019)

## Scope

**This article answers:** what it means for a person and an AI system to decide together (AI-assisted decisions where the human keeps the final say, and deferral systems where a rule sends each case to the model or the person), when such a team can beat both members ("complementarity"), and the evidence that it often does not: over-reliance (automation bias), under-reliance (algorithm aversion), explanations that raise agreement whether or not the AI is right, and a meta-analysis finding that combinations on average underperformed the better of human or AI. It covers the role of calibrated confidence in reliance and the theory of learning to defer. A synthetic simulation compares human alone, AI alone, uniform reliance, confidence-based reliance with calibrated and inflated confidence, and a plug-in deferral rule across four scenarios.

**Neighbouring topics (catalogue IDs):**
- Published, link: `calibration-metrics`, `uncertainty-calibration`, `conformal-prediction`, `human-evaluation`, `shap`, `lime`, `interpretable-models`, `counterfactuals`, `clinical-prediction`, `credit-modeling`, `fraud-detection`, `customer-support-ai`, `autonomous-driving`, `slice-evaluation`, `evaluation-reporting`, `cost-sensitive-learning`, `bayesian-decision-theory`, `human-robot-interaction`, `agent-permissions`.
- Batch-019 siblings, inline code: `public-sector-ai`, `fairness-definitions`, `fairness-tradeoffs`, `algorithmic-discrimination`, `responsible-ai`, `ai-risk-management`, `application-failure-analysis`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `bansal-complementary-2021-scoped-019` (new) | G. Bansal, T. Wu, J. Zhou, R. Fok, B. Nushi, E. Kamar, M. T. Ribeiro, D. S. Weld, "Does the Whole Exceed its Parts? The Effect of AI Explanations on Complementary Team Performance", CHI '21, arXiv:2006.14779v3 (12 Jan 2021), pdftotext. Read pp. 1–13: abstract, §1, §2 incl. Table 1, §3 pilot, §4 final study (4.1–4.3), §5 results (5.1–5.3, Table 3, Figs. 4–9 captions), §6 discussion (6.1–6.3), §7 conclusions. Not read: appendix, references. |
| `mozannar-defer-2020-scoped-019` (new) | H. Mozannar, D. Sontag, "Consistent Estimators for Learning to Defer to an Expert", ICML 2020 (arXiv comment), arXiv:2006.01862v3 (25 Jan 2021), pdftotext. Read pp. 1–19 and conclusion: §1–2, §3 problem formulation (Eqs. 1–3), §4 surrogate loss (Eqs. 4–10, Props. 1–2, Thm. 1), §5 analysis (5.1 failure of confidence scores, 5.2 mixture of experts, 5.3 generalisation bound), §6 experiments (synthetic Table 1, CIFAR-10, CIFAR-100, CIFAR10H Table 2, hate speech, CheXpert Table 3), conclusion. Not read: appendices A–C (proofs). |
| `dietvorst-aversion-2014-scoped-019` (new) | B. J. Dietvorst, J. P. Simmons, C. Massey, "Algorithm Aversion: People Erroneously Avoid Algorithms After Seeing Them Err", Journal of Experimental Psychology: General, DOI 10.1037/xge0000033; the copy read is the APA advance online version headed "2014, Vol. 143, No. 6, 000", 12 pp., hosted on the Wharton marketing department site; pdftotext. Read the whole text pp. 1–12 incl. Tables 1–7 and the general discussion. Figure 3 bar values are an image and were not read. The final journal issue and pagination were not checked (the batch brief cites it as 2015). |
| `green-chen-disparate-2019-scoped-019` (new; shared with `public-sector-ai`) | B. Green, Y. Chen, "Disparate Interactions: An Algorithm-in-the-Loop Analysis of Fairness in Risk Assessments", FAT* '19, author-hosted PDF, pdftotext. Read pp. 1–9 body incl. Table 1, §4.2–4.4, §5, 5.1, 5.2. Not read: appendix, references. |
| `vaccaro-meta-2024-scoped-019` (new) | M. Vaccaro, A. Almaatouq, T. Malone, "When combinations of humans and AI are useful: A systematic review and meta-analysis", Nature Human Behaviour 8, 2293–2303 (2024), open access (CC BY 4.0), published 28 Oct 2024; nature.com HTML converted to text. Read: abstract, Main, Results, Discussion (incl. limitations and roadmap), Methods (eligibility, search, coding, effect size, model, bias tests, sensitivity). Not read: Supplementary Information, figures beyond captions. |

## Key claims

Complementarity and the evidence
1. Bansal et al. define complementary performance as a human–AI team that is more accurate than either the human or the AI alone. [bansal abstract, §1]
2. In the prior explanation studies they summarise (Table 1), teams beat humans alone but not the AI alone; e.g., one deceptive-review study had human 51.1%, AI 87.0%, team 74.6%. [bansal §2, Table 1]
3. Their studies (1,626 users; beer and book review sentiment, LSAT questions) matched AI accuracy to humans: AI 84% on the sentiment samples vs unassisted pilots 87% and 85%; RoBERTa 65% on 20 LSAT questions vs 67% for humans. [bansal §1, §4.2]
4. Showing the AI's recommendation and calibrated confidence produced complementary performance: beer 0.89 ± 0.05 vs AI 0.84 and human 0.82 ± 0.09; relative gains over unassisted workers of 2.2% (book) and 20.1% (LSAT). [bansal §5.1]
5. Explanations did not significantly improve on showing confidence alone (e.g., beer 0.89 vs 0.88, p = .24). [bansal §5.1]
6. Explanations raised accuracy when the AI was right and lowered it when the AI was wrong; they increased acceptance of the recommendation regardless of correctness. [bansal abstract, §5.1, §7]
7. RoBERTa's confidence was poorly calibrated; the authors recalibrated it with isotonic regression on validation data before showing it. [bansal §4.2.1]
8. Among participants who said they used confidence (90), 27% reported an explicit threshold, mostly between 80 and 100; 13% of coded responses said they went with the AI when unsure. [bansal §5.3, Table 3]
9. Comparable accuracy does not guarantee complementary partners; in the book task AI errors correlated more with human errors and gains were smaller. [bansal §6.3]
10. Limits: crowdworkers, accuracy-only metric, text tasks; may not generalise to experts in high-stakes domains. [bansal §6.1]
11. Vaccaro et al. meta-analysed 106 experiments (370 effect sizes) published 1 Jan 2020–30 Jun 2023 that reported human alone, AI alone and the combination. [vaccaro abstract, Methods]
12. On average the combination was worse than the better of human or AI alone (Hedges' g = −0.23, 95% CI −0.39 to −0.07), but better than humans alone (g = 0.64, 95% CI 0.53 to 0.74). [vaccaro Results]
13. Decision tasks showed losses (g = −0.27); creation tasks showed gains (g = 0.19, not significant alone, n = 34) with a significant difference between them. [vaccaro Results]
14. When the human alone outperformed the AI, combinations gained (g = 0.46); when the AI outperformed the human, they lost (g = −0.54). [vaccaro Results]
15. Explanations and AI confidence were not significant moderators in the meta-analysis. [vaccaro Results, Discussion]
16. Heterogeneity was very high (I² = 97.7% for synergy); possible publication bias was found for the human-augmentation comparison but not for synergy; >95% of the systems had humans make the final decision. [vaccaro Results, Methods, Discussion]

Automation bias and algorithm aversion
17. Automation bias: omission errors (not noticing when automation errs) and commission errors (following it despite contradicting information), as summarised by Green & Chen. [green §2.1]
18. Green & Chen (554 MTurk participants, pretrial risk task): with the risk assessment, participants improved (Brier reward 0.756 → 0.786) but underperformed the assessment alone (0.807); only 23.7% beat it. [green §4.2, Table 1]
19. Participants could not evaluate their own or the tool's accuracy; self-reported confidence was negatively associated with performance. [green §4.3]
20. "Disparate interactions": participants deviated to higher risk 30.0% of the time for Black vs 22.0% for White defendants; the risk score had 25.9% stronger influence upward for Black defendants. [green §4.4]
21. Dietvorst et al.: in five studies, people who saw an algorithm forecast (and err) were less confident in it and less likely to bet on it over an inferior human, even when they saw it outperform the human. [dietvorst abstract, General Discussion]
22. The model beat humans in all studies; humans made 15–29% more error (MBA task) and 90–97% more (airline task); 610 of 741 (83%) model-and-human participants saw the model outperform the human. [dietvorst Results]
23. Seeing the model err reduced confidence in it in all four relevant studies; seeing the human err reduced confidence in the human in only one. [dietvorst Confidence]

Learning to defer
24. Mozannar & Sontag: learn a classifier h and a rejector r; the system loss charges the classifier's error when it predicts and the expert's error when it defers (Eq. 3). [mozannar §3]
25. The Bayes-optimal rule defers when the best class probability is no larger than the probability that the expert is right (Prop. 2). [mozannar §4]
26. They propose a convex surrogate loss (cross-entropy over K+1 outputs, with the defer output rewarded when the expert is right) and prove it consistent. [mozannar §4, Thm. 1]
27. The "confidence score" method (learn the classifier alone, model expert accuracy separately, defer to whoever is more confident) is consistent but cannot adapt the classifier to the expert, which can fail with limited model classes. [mozannar §5.1]
28. On CIFAR-10H the joint method reached 96.29 ± 0.25 system accuracy vs 95.09 ± 0.40 for the confidence baseline; with 2,000 CIFAR-10 training points 70.12% vs 62.33%. [mozannar §6.2, Table 2]
29. With a "fair" synthetic expert on hate-speech data, the confidence-score system's false-positive-rate gap between dialect groups was 0.449 versus 0.226 for the classifier alone and 0.03 for the expert: fairness does not compose. [mozannar §6.5]

## Equations

$$\text{complementarity:}\quad \mathrm{acc}(\text{team})>\max\big(\mathrm{acc}(H),\,\mathrm{acc}(A)\big)$$

$$\mathrm{acc}_b=\mathrm{acc}(H)+b\,\big[P(A\text{ right},H\text{ wrong})-P(H\text{ right},A\text{ wrong})\big]$$

$b$ = probability of switching to the AI when the two disagree, independent of correctness. The line runs from acc(H) at b = 0 to acc(A) at b = 1, so it never exceeds both.

$$L_{0\text{-}1}(h,r)=\mathbb E\big[\mathbf 1[h(x)\ne y]\,\mathbf 1[r(x)=0]+\mathbf 1[m\ne y]\,\mathbf 1[r(x)=1]\big]$$

$$r^{B}(x)=\mathbf 1\Big[\max_{y}P(Y=y\mid x)\le P(M=Y\mid x)\Big]$$

## Worked example (example.py, seed 42; numbers to quote)

Case type z ~ U(0,1); evidence strength k(z) for AI and human; AI probability calibrated by construction; inflated display = sigmoid(3 × |logit|).

- A (comparable, opposite strengths): human 0.860, AI 0.863, ceiling 0.993, both wrong 0.007; uniform reliance b=0.5: 0.863, b=1: 0.863; calibrated confidence ≥0.8: 0.962 (follows 0.685); inflated: 0.917 (follows 0.865; mean shown 0.937 vs AI acc 0.863); deferral 0.972 (defers 0.442); deferral fed inflated confidence 0.955 (defers 0.265).
- B (AI stronger): human 0.750, AI 0.949; b=0.5 0.850; b=1 0.949; calibrated 0.952 (0.903); inflated 0.952 (0.970; 0.984 vs 0.949); deferral 0.954 (0.055); inflated deferral 0.952 (0.017).
- C (same hard cases): human 0.861, AI 0.858, ceiling 0.966, both wrong 0.034; b 0.860/0.858; calibrated 0.894; inflated 0.883; deferral 0.899 (0.321); inflated 0.885.
- D (human stronger): human 0.950, AI 0.749; b=0.5 0.848; b=1 0.749; calibrated ≥0.8: 0.927 (follows 0.406); inflated 0.840 (0.763; 0.888 vs 0.749); deferral 0.951 (defers 0.950); inflated deferral 0.906 (0.472).
- Analytic check A at z=0.5: both 0.903.
- Design disclosure: scenario D and the "deferral fed inflated confidence" row were added after a first run showed no scenario where over-reliance pulls the team below the human; A–C numbers are unchanged by the addition (they run first).

## Exercises (with answers)

1. (Understanding) Why can't a human who follows the AI on a fixed fraction of disagreements beat both? — Team accuracy is linear in b between acc(H) and acc(A) (equation), so it lies between them; gains need reliance that depends on who is likely right.
2. (Hand calculation) acc(H)=0.80, P(A right, H wrong)=0.12, P(H right, A wrong)=0.07. acc(A)? Team at b=0.4? — acc(A)=0.80+0.12−0.07=0.85; team = 0.80 + 0.4 × 0.05 = 0.82.
3. (Evidence judgment) A vendor study shows clinicians with AI beat clinicians alone. Does that show complementarity? — No; it shows augmentation. Need AI alone too; Vaccaro found g = 0.64 vs humans but −0.23 vs the better of the two.
4. (Boundary) Model's displayed confidence is 0.95 on average but it is right 0.86 of the time. What happens to a "follow if ≥0.8" rule? — It follows too often, including wrong cases; scenario A drops from 0.962 to 0.917. Recalibrate (as Bansal did with isotonic regression) before display.
5. (Transfer) Expert labels exist for only a sample of cases. How to build a deferral rule? — Estimate P(expert right | x) from the labelled sample (Mozannar's CIFAR10H setting imputes expert-error labels), compare with calibrated model confidence (plug-in rule), or train jointly with the surrogate loss; check per-group error rates because fairness does not compose.

## Chinese terminology

human–AI teaming 人机协作决策；complementarity / complementary performance 互补性 / 互补表现；human augmentation 人类增强；synergy 协同；AI-assisted decision making AI 辅助决策；automation bias 自动化偏差；omission / commission error 遗漏错误 / 执行错误（照做错误）；algorithm aversion 算法厌恶；over-reliance / under-reliance 过度依赖 / 依赖不足；appropriate reliance 恰当依赖；explanation 解释；confidence 置信度；calibration 校准；isotonic regression 保序回归；learning to defer 学习转交；deferral / rejector 转交 / 转交器；surrogate loss 替代损失；consistency 一致性；Bayes-optimal 贝叶斯最优；selective classification 选择性分类；coverage 覆盖率；Hedges' g（保留英文）；heterogeneity 异质性；publication bias 发表偏倚；disparate interactions 差别化交互；anchoring 锚定效应。

## Pitfalls for the writer

- Bansal: complementarity was observed in every team condition, but explanations did not beat confidence; do not say "explanations hurt" overall — they hurt when the AI was wrong and helped when it was right, net minimal.
- Vaccaro: average over lab experiments 2020–2023, mostly decision tasks; high heterogeneity; not a statement about any deployed system.
- Green & Chen: laypeople, not judges.
- Dietvorst: choice behaviour after seeing errors; it is not "people always distrust algorithms" — the authors note that nontrivial shares kept using the algorithm after seeing it err, and that other drivers of aversion remain unexplained.
- Our deferral rule is the plug-in "confidence score" style, not Mozannar & Sontag's joint surrogate method.
- The simulation's evidence model, thresholds and inflation factor are invented.

## Checker corrections (2026-12-04, independent AI check)

- Dietvorst, Simmons & Massey: Crossref (DOI 10.1037/xge0000033) gives Journal of Experimental Psychology: General vol. 144, issue 1, pp. 114–126, issued 2015; the record was created online on 17 November 2014. The copy read is the 2014 advance online version. The source row year is now 2015 and the article says the paper was published online in 2014 and appeared in the journal's 2015 volume.
- Claim 22 wording: 610 of 741 is the number of model-and-human participants who saw the model outperform the human; the article now states that even these participants chose the model less often than those who had not seen it perform.
- Claim 13: the creation-task gain (g = 0.19, 95% CI −0.09 to 0.48, n = 34) was not significant on its own; the difference from decision tasks (g = −0.27) was. The article now says this.
- Green & Chen Table 1 compares separate control and treatment groups (0.756 vs 0.786); the article no longer says the reward "rose".
