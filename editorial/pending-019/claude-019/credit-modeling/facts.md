# credit-modeling — fact sheet (batch 019)

## Scope

**This article answers:** what credit scoring is (estimating an applicant's probability of default, PD, to support lending decisions), what a classic scorecard is (logistic regression on binned, weight-of-evidence-coded features), how scorecards are validated (discrimination: AUC, Gini, KS; calibration and probability accuracy: Brier score and predicted-versus-observed default rates), the selection problem and reject inference (outcomes exist only for approved applicants), what a US regulator's circular says about explaining adverse decisions made with complex algorithms, what benchmark evidence says about logistic regression versus newer classifiers, and, briefly, how fairness enters credit scoring. A synthetic applicant population shows a WoE scorecard built from scratch, holdout validation, and how training only on approved applicants underestimates default rates for rejected-like applicants.

No advice to individuals about their credit. Legal content is limited to describing what CFPB Circular 2022-03 says; its later status is not tracked.

**Neighbouring topics (catalogue IDs):**
- Published, link: `logistic-regression`, `roc-auc` (AUC; Gini = 2AUC − 1 is stated there), `calibration-metrics` (Brier score, reliability), `imbalanced-learning`, `sampling-bias` (selection), `semi-supervised-learning` and `pseudo-labeling` (self-learning for reject inference), `interpretable-models`, `shap`, `lime`, `feature-importance`, `data-drift` (population stability in credit), `survival-analysis` (time to default), `gradient-boosting`, `random-forests`, `cost-sensitive-learning`, `isolation-forest`.
- Batch-019 siblings, inline code only: `fairness-definitions`, `fairness-tradeoffs`, `algorithmic-discrimination`, `tabular-prediction`, `ai-risk-management`, `fraud-detection` (same pair).

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `lessmann-credit-benchmark-2015-scoped-019` (new) | S. Lessmann, B. Baesens, H.-V. Seow, L. C. Thomas, "Benchmarking state-of-the-art classification algorithms for credit scoring: An update of research", European Journal of Operational Research, 2015. Read the authors' manuscript titled "...: A ten-year update" (30 pp.) from KU Leuven's Lirias repository (lirias.kuleuven.be/retrieve/319952) as pdftotext output: abstract, §1, §2 (Table 1 conclusions), §3 (classifiers; scorecard definition), §4 (data, performance measures incl. PCC, AUC, partial Gini, H-measure, Brier, KS; WoE coding; Nx2 cross-validation), §5 (Table 4/5 discussion in prose, financial implications, correspondence of measures), §6 conclusions. Table values did not survive extraction; only numbers in the prose are used. The published EJOR version was not read. |
| `kozodoi-fair-credit-2022-scoped-019` (new) | N. Kozodoi, J. Jacob, S. Lessmann, "Fairness in Credit Scoring: Assessment, Implementation and Profit Implications", arXiv:2103.01907v4 (17 Jun 2022; arXiv comment: accepted to European Journal of Operational Research). Read pdftotext: abstract, §1, §2 (processors; independence, separation, sufficiency, Eqs. 1–6), §3 (prior work incl. selection bias; adequacy of criteria), §4 (Table 1 catalog; eight processors), §5 (data: seven data sets, age < 25 as sensitive attribute; setup; profit Eqs. 14–16), §6 (correlations; Table 5 discussion; cost of fairness), start of §7. Table values not used except numbers stated in prose. |
| `kozodoi-reject-inference-2019-scoped-019` (new) | N. Kozodoi, P. Katsas, S. Lessmann, L. Moreira-Matias, K. Papakonstantinou, "Shallow Self-Learning for Reject Inference in Credit Scoring", arXiv:1909.06108v1 (13 Sep 2019; arXiv comment: accepted to ECML PKDD 2019). Read the whole paper as text: abstract, §1, §2 (Table 1 of reject-inference methods), §3 (self-learning, Algorithms 1–2, kickout measure Eq. 1), §4 (data incl. Table 2, setup, Tables 3–4, Experiment II), §5. |
| `raymaekers-woe-2021-scoped-019` (new) | J. Raymaekers, W. Verbeke, T. Verdonck, "Weight-of-evidence through shrinkage and spline binning for interpretable nonlinear classification", arXiv:2101.01494v3 (24 Sep 2021). Read: abstract, §1, §2 (logistic regression; WoE definition Eq. 1; GAM), §3.1 (WoE as empirical log-odds, offset, shrinkage). Not read: §3.2 onward, experiments, conclusions. |
| `cfpb-circular-2022-03-scoped-019` (new) | Consumer Financial Protection Bureau, "Consumer Financial Protection Circular 2022-03: Adverse action notification requirements in connection with credit decisions based on complex algorithms", consumerfinance.gov web page (publication date May 26, 2022; page says last modified Aug. 28, 2024). Read the whole circular text and all endnotes (HTML converted to text). The PDF version was not read. |

Not read (not cited): Hand & Henley 1997 (JRSS A; no open copy found); the published EJOR versions of Lessmann et al. and Kozodoi et al.; Regulation B and ECOA themselves (only as quoted in the circular); Siddiqi's scorecard book; Liu et al. 2018 and Banasik & Crook (only as described by Kozodoi). No notes from the user's Obsidian vault were consulted.

## Key claims

1. A credit score is a model-based estimate of the probability that a borrower will show some undesirable behaviour; in application scoring, lenders use predictive models called scorecards to estimate how likely an applicant is to default, and such PD scorecards are routinely built with classification algorithms. [lessmann §1]
2. A scorecard estimates p(default | x); the analyst approves if the estimate is at or below a threshold τ and rejects otherwise. [lessmann §3]
3. The Basel II Capital Accord requires financial institutions to estimate probability of default (PD), exposure at default (EAD) and loss given default (LGD). [lessmann §2]
4. PD models are built mainly with classification or with survival analysis (which also predicts when default happens). [lessmann §2]
5. Logistic regression remains among the most used methods in industry; Raymaekers et al. suggest regulation requiring interpretable and accurate models (e.g., the Basel framework) as one explanation, alongside experience and inertia. Lessmann et al. call LR the industry standard. [raymaekers §1; lessmann §5]
6. Weight of evidence (WoE) transforms a category (or a bin of a continuous variable) into ln((P_j/P)/(F_j/F)), with P_j, F_j the counts of the two classes in the category and P, F the totals. [raymaekers §2 Eq. 1]
7. WoE equals the category's empirical log-odds minus a constant, so in a logistic regression the constant is absorbed by the intercept. [raymaekers §3.1]
8. WoE is popular because it balances interpretability and predictive power and fits naturally with logistic regression; its estimates have high variance for small categories, and empty-class categories need an offset or merging, and merging is somewhat arbitrary. [raymaekers §1, §2, §3.1]
9. Lessmann et al. encode nominal variables with WoE for classifiers that need numeric inputs. [lessmann §4]
10. Performance measures for scorecards come in three types: discrimination (e.g., AUC), accuracy of probability predictions (e.g., Brier score), and correctness of categorical predictions (e.g., percentage correctly classified). Financial institutions need PD estimates that are accurate and well calibrated; none of the studies Lessmann et al. reviewed used the Brier score. [lessmann §2]
11. KS is the maximum difference between the cumulative score distributions of the two classes; AUC is the probability that a random positive gets a higher score than a random negative; Brier score is the mean squared error between predicted probability and the 0/1 outcome. [lessmann §4]
12. Accuracy in the low-risk tail matters most because only applicants below the threshold are accepted; the partial Gini index focuses on that part. [lessmann §4]
13. Lessmann et al. compared 41 classifiers on eight retail credit data sets with six measures. Heterogeneous ensembles took the first eleven places; random forest had average rank 14.8; the best individual classifier (a neural network) 18.8; logistic regression 19.3. [lessmann §1, §5]
14. In their pairwise comparison, LR predicted significantly less accurately than ANN, RF and the best ensemble (HCES-Bag). Average error-cost reductions over LR were 3.4% (ANN), 5.7% (RF) and 4.8% (HCES-Bag); the most accurate classifier was not always the most profitable. [lessmann §5]
15. Classifier rankings by AUC, H-measure, KS and PCC agreed closely (correlations around 0.9); the Brier score and partial Gini added different information, and the authors recommend reporting AUC, partial Gini and Brier score. [lessmann §5]
16. Lessmann et al. caution that laboratory benchmarks may overestimate the advantage of advanced classifiers, and that regulation and organisational acceptance constrain advanced scoring methods; dynamic ensemble selection might violate regulatory requirements because different customers would get different scorecards. [lessmann §3, §6]
17. Scorecards are trained only on previously accepted applicants, whose repayment was observed; this sample bias degrades performance on the full applicant population. Reject inference assigns labels to rejected applicants to correct it. [kozodoi2019 Abstract, §1]
18. Reject-inference approaches include labelling all rejects as bad, hard-cutoff augmentation, parcelling, re-weighting by acceptance probability, and bivariate (Heckman-style) models; empirical studies have found little evidence that these classic techniques improve scorecards. [kozodoi2019 §2]
19. Evaluating on accepted applicants can mislead: in Kozodoi et al.'s data, the rank correlation between model AUC on accepts and on an unbiased sample was 0.0132 in one comparison and did not exceed 0.01 in absolute value in another. [kozodoi2019 §3.2, §4.3.2]
20. Their unbiased sample consisted of 1,967 applicants granted loans without scoring; its default rate (0.66) was 1.7 times that of accepted cases (0.39) in that micro-loan data set. Obtaining such a sample is costly because it means lending to applicants who would normally be rejected. [kozodoi2019 §1, §4.1 Table 2]
21. Their shallow self-learning approach gave modest but significant gains over ignoring rejects on the unbiased sample; "label all as bad" did better on accepts but worse on the unbiased sample. [kozodoi2019 §4.3.1]
22. Kozodoi et al. (2022) summarise Liu et al.: selection bias from training on accepted cases can lead scorecards to overestimate the creditworthiness of some groups and perpetuate unfairness. [kozodoi2022 §3.1]
23. Fairness criteria: independence (equal acceptance rates), separation (equal false positive and false negative rates), sufficiency (equal positive predictive value); Kozodoi et al. argue separation suits credit scoring best because it accounts for unequal misclassification costs. [kozodoi2022 §2.2, §3.2]
24. In their experiments on seven data sets (sensitive attribute: age under 25), independence and separation correlated at 0.95; reducing the separation gap below 0.2 cost less than €0.01 profit per euro issued (on average 4.91% of profit), while full separation required sacrificing more than 35% of profit. [kozodoi2022 §5.1, §6.1, §6.3]
25. In-processing fairness methods change the scorecard itself, which in a regulated domain may require regulatory approval; post-processors are easier to deploy. [kozodoi2022 §2.1, §6.2]
26. CFPB Circular 2022-03 answers "yes": creditors using complex algorithms must still give applicants against whom adverse action is taken a statement of specific reasons, as ECOA and Regulation B require; the requirements apply regardless of the technology. [cfpb Question, Response]
27. Adverse actions include denying an application, terminating an account, unfavourable changes to terms and refusing to increase a credit limit. [cfpb Analysis]
28. The circular quotes Regulation B: reasons must be specific and indicate the principal reasons; saying only that the applicant failed to reach a qualifying score is insufficient; reasons must relate to factors actually scored, and no principal reason may be left out. A creditor need not describe how or why a factor adversely affected the applicant. [cfpb Analysis, endnotes 6–9]
29. The circular says a creditor's lack of understanding of its own methods is not a defence; and that post-hoc explanation methods approximate models, so creditors must be able to validate those approximations, which may not be possible with less interpretable models. [cfpb Analysis, endnote 1]
30. The circular describes the notice requirement's twin goals of consumer protection (discouraging discrimination ex ante) and education (letting consumers act on the reasons or correct mistakes). [cfpb Analysis]

## Equations

Weight of evidence for bin j (positives = defaults, so higher = riskier; sign conventions vary):
$$\mathrm{WoE}_j=\ln\frac{B_j/B}{G_j/G}$$
B_j, G_j: defaults and non-defaults in bin j; B, G: totals.

Scorecard:
$$\ln\frac{\hat p(x)}{1-\hat p(x)}=\beta_0+\sum_{i=1}^{m}\beta_i\,\mathrm{WoE}_i(x_i)$$

KS:
$$\mathrm{KS}=\max_t\,\lvert F_B(t)-F_G(t)\rvert$$
F_B, F_G: cumulative distributions of predicted PD among defaulters and non-defaulters.

Brier score:
$$\mathrm{BS}=\frac{1}{n}\sum_{i=1}^{n}(\hat p_i-y_i)^2$$

## Worked example (example.py; synthetic, seed 2019, arbitrary and not tuned; < 1 s)

World: 60,000 applicants; features log_income (normal), debt_ratio (Beta(2,4)), past_delinquencies (Poisson 0.5), history_years (Gamma(2,3)); a hidden variable seen by the historical decision process but not stored. True default log-odds: −2.4 − 0.8·income + 8·max(debt − 0.35, 0) + 0.6·delinq − 0.08·history + 0.8·hidden. Historical policy approves the lowest 55% of a noisy version of the true log-odds (so it used the hidden variable), plus a 2% random-approval sample. New scorecard: 5 quantile bins per continuous feature (delinquencies 0/1/2/3+), WoE with 0.5 count offset, logistic regression by Newton's method, trained on 70% of policy-approved applicants.

Printed numbers:
- 33,534 approved (56%) incl. random approvals.
- debt_ratio WoE by bin: −0.149, −0.109, +0.046, −0.126, +0.285 (cut points 0.147, 0.229, 0.306, 0.392); coefficients [−2.772, 1.199, 1.384, 1.385, 1.607].
- Holdout of approved (n = 9,686): AUC 0.617, Gini 0.234, KS 0.176, Brier 0.0574; mean predicted 0.059 vs observed 0.062; quintiles predicted/observed 0.030/0.028, 0.044/0.047, 0.055/0.066, 0.069/0.076, 0.098/0.092.
- Default rates: policy-approved 0.060, random-approval sample 0.173, rejected 0.334, everyone 0.183.
- Rejected applicants: approved-only model predicts 0.100 vs true 0.334. AUC on approved holdout 0.617 vs on all applicants 0.745.
- "Label all rejects bad" model predicts 0.746 for rejected. Recalibrating the approved-only score on the 1,249 random approvals predicts 0.256 for rejected.
- Riskiest 45% by the new score: true 0.300; approved-only 0.109; all-bad 0.782; recalibrated 0.290.
- One declined applicant: log_income −0.91 adds 1.06 to log-odds vs the safest bin; history_years 3.07 adds 0.33; model PD 0.095.

Interpretation: the scorecard looks well calibrated on approved applicants, but the approved sample hides the risky part of the population. The approved-only model predicts about a third of the true default rate among rejected and rejected-like applicants. Labelling all rejects bad overshoots. A small random-approval sample (an unbiased sample, as in Kozodoi et al. 2019) lets the lender recalibrate; the recalibrated model is close for the riskiest 45% by score (0.290 vs 0.300) but still below the actual rejected group (0.256 vs 0.334) because the old policy used information the new model does not have. AUC on the approved holdout (0.617) understates AUC on everyone (0.745): range restriction. The noisy, non-monotone debt-ratio WoE shows why practitioners merge or constrain bins. The "risk added versus safest bin" ranking is our illustration of one way to pick reasons; the circular does not prescribe a method.

## Exercises (with answers)

1. (Understanding) Why can't a lender check its scorecard's calibration on rejected applicants directly? Answer: rejected applicants never received loans, so their outcomes are never observed. The lender sees outcomes only for approved applicants, a sample selected by the old policy. Options: an unbiased sample of applicants approved without scoring (costly), or reject-inference assumptions that cannot be fully checked.
2. (Hand calculation) A bin holds 30 of 300 defaulters and 200 of 4,700 non-defaulters. WoE (defaults over non-defaults)? If a scorecard's AUC is 0.745, what is its Gini? Answer: WoE = ln((30/300)/(200/4700)) = ln(0.1/0.04255) = ln(2.35) ≈ 0.854 (riskier than average). Gini = 2·0.745 − 1 = 0.490.
3. (Boundary) A team reports AUC 0.617 on an approved-applicant holdout and concludes the model is weak. Is that right? Answer: not necessarily. The holdout lacks the riskiest applicants, so scores vary less and AUC is lower; in the toy the same model has AUC 0.745 on all applicants. Conversely, a model can look fine on accepts and be badly miscalibrated on rejects (0.100 predicted vs 0.334 true).
4. (Evidence judgment) Lessmann et al. find that random forests and ensembles beat logistic regression on eight data sets. Should a lender replace its scorecard? Answer: the evidence says LR is significantly less accurate in their benchmark, with error-cost reductions of a few percent; but the authors warn lab benchmarks may overstate gains, the most accurate model was not always most profitable, and regulation, explanation duties (e.g., the CFPB circular's specific-reasons requirement) and organisational acceptance also matter. A decision needs out-of-time validation on the lender's own data, calibration checks and the ability to give accurate reasons.
5. (Transfer) A health insurer wants to model claim risk but only has outcomes for people it previously insured. What carries over? Answer: the same selection problem: outcomes exist only for the accepted, so models trained on them may underestimate risk for those previously declined, and evaluation on the accepted can mislead. Seek an unbiased sample, state assumptions explicitly, check calibration on whatever unbiased data exist, and consider fairness criteria and legal explanation duties in that domain.

## Chinese terminology

| English | Chinese |
|---|---|
| credit scoring | 信用评分 |
| credit modeling | 信用建模 |
| scorecard | 评分卡 |
| application scoring | 申请评分 |
| probability of default (PD) | 违约概率（PD） |
| exposure at default / loss given default | 违约风险暴露（EAD）/ 违约损失率（LGD） |
| default | 违约 |
| weight of evidence (WoE) | 证据权重（WoE） |
| binning | 分箱 |
| discrimination (ranking power) | 区分能力 |
| calibration | 校准 |
| Gini coefficient | 基尼系数 |
| Kolmogorov–Smirnov statistic (KS) | KS 统计量 |
| Brier score | Brier 分数 |
| reject inference | 拒绝推断 |
| accepts / rejects | 获批申请人 / 被拒申请人 |
| sample selection bias | 样本选择偏差 |
| unbiased sample (approved without scoring) | 无偏样本（不经评分直接放贷） |
| augmentation / parcelling | 扩充法 / 分组赋值法（parcelling） |
| self-learning | 自学习 |
| adverse action | 不利行动 |
| statement of specific reasons | 具体理由说明 |
| independence / separation / sufficiency | 独立性 / 分离性 / 充分性 |
| range restriction | 取值范围受限 |

## Pitfalls for the writer

- Describe the CFPB circular only as what it says, dated; do not say whether it is in force today, and give no legal or personal credit advice.
- The 0.66 vs 0.39 default rates are from one micro-loan lender's data in Kozodoi et al. 2019; do not generalise.
- Lessmann et al.'s rankings are for eight data sets and specific settings; they themselves caution about external validity.
- Kozodoi et al. 2022 profit figures depend on their profit model (Verbraken-style EMP with fixed ROI and loss distribution).
- WoE sign conventions differ across texts; say ours.
- The reason-ranking method in the toy is ours, not from the circular.
- Gini = 2AUC − 1 is stated in the published roc-auc article; link there rather than citing a source not read.
- Hand & Henley 1997 not read; do not cite.

## Checker corrections (independent check, 2026-12-04)

- The example's KS function measured the gap inside groups of tied scores, which slightly overstated KS (the WoE scorecard gives only about 400 distinct scores on the holdout). It now evaluates the gap only at score thresholds, and the AUC function uses mid-ranks for ties. The holdout KS is 0.173, not 0.176; AUC (0.617, 0.745), Gini (0.234) and every other printed number are unchanged.
- Lessmann et al. §4.2 classify KS (with PCC) as a measure of the correctness of categorical predictions, not of discriminatory ability; AUC, H-measure and partial Gini are their discrimination measures. The article now says so rather than listing KS as a ranking measure on Lessmann's authority.
- Lessmann et al. do not state Gini = 2·AUC − 1 anywhere in the manuscript read; the article attributes it to the published roc-auc article only.
- Hard-cutoff augmentation in Kozodoi et al. 2019 §2 uses a model trained on the accepts to label rejects, not "the old model".
