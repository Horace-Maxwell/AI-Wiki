# fraud-detection — fact sheet (batch 019)

## Scope

**This article answers:** what machine-learning fraud detection is (scoring payment transactions or accounts so that a small team of investigators checks the most suspicious ones), why it is hard (extreme class imbalance; labels that arrive late and only for investigated cases; patterns that drift because customers change and fraudsters adapt), how a real system layers expert rules and a learned model, why the right metric is precision within a daily alert budget (precision at k) rather than accuracy or AUC alone, and how to evaluate on time-ordered data with a label-delay gap instead of a random split. A synthetic transaction stream (0.2% fraud, drifting fraud pattern) shows the gap between a random split and deployment, the effect of retraining frequency and of label delay on precision at k.

**Neighbouring topics (catalogue IDs):**
- Published, link: `imbalanced-learning` (resampling, class weights), `cost-sensitive-learning` (cost matrices), `precision-recall`, `pr-auc`, `roc-auc`, `confusion-matrix`, `concept-drift` (drift in general), `data-drift`, `data-leakage`, `train-test-splits`, `logistic-regression`, `random-forests`, `isolation-forest` and `local-outlier-factor` (unsupervised outlier scoring), `active-learning` (choosing labels to buy), `ml-monitoring`, `graph-neural-networks` (network features), `sampling-bias`.
- Batch-019 siblings, inline code only: `tabular-prediction`, `cybersecurity-ai`, `credit-modeling` (written in the same pair; link only if published at integration — use inline code), `ai-risk-management`.

## Kind and level

`engineering`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `dalpozzolo-fraud-realistic-2018-scoped-019` (new) | A. Dal Pozzolo, G. Boracchi, O. Caelen, C. Alippi, G. Bontempi, "Credit Card Fraud Detection: A Realistic Modeling and a Novel Learning Strategy", IEEE Transactions on Neural Networks and Learning Systems (2018), DOI 10.1109/TNNLS.2017.2736643. Read the accepted manuscript (post-print) PDF from the Politecnico di Milano repository (re.public.polimi.it/bitstream/11311/1044896/1/08038008.pdf), as pdftotext output, whole body: abstract, §I, §II A–D (five layers of control, feature augmentation, supervised information, system update), §III (Eqs. 1–6: alerts as top-k, feedbacks, delayed samples, P_k, CP_k, NCP_k), §IV A–C (related work; AUC, average precision, cost-based measures; class imbalance, concept drift, alert–feedback interaction and sample selection bias), §V (learning strategy, Eqs. 7–9, Algorithm 1, implementation with balanced random forests), §VI A–F (data sets, settings with k = 100 cards, δ = 7, M = 8, Q = 15; separation of feedbacks; concept drift; SSB and importance weighting Eq. 10; parameters), §VII. Table contents (numbers in Tables I–VI) did not survive text extraction and were not read; only numbers stated in the prose are used. |
| `leborgne-fraud-handbook-2022-scoped-019` (new) | Y.-A. Le Borgne, W. Siblini, B. Lebichot, G. Bontempi, "Reproducible Machine Learning for Credit Card Fraud Detection — Practical Handbook", Université Libre de Bruxelles, 2022, online Jupyter Book (fraud-detection-handbook.github.io). HTML fetched with curl and read as text: Foreword (license, authors, reproducibility motivation), §2.2 "Credit card fraud scenarios" (CP vs CNP, cat-and-mouse), §2.3 "Credit card fraud detection system" (five layers, investigators, feedback), §2.4 "Machine learning for credit card fraud detection" (baseline methodology, challenges list), §4.1 "Performance metrics — Introduction", §4.4 "Precision top-k metrics" (prose; code cells skimmed), §5.2 "Validation strategies" (hold-out with delay, repeated hold-out, prequential; prose), §6.1 "Imbalanced learning — Introduction". Not read: the rest of chapters 3–7, code outputs, references. |

Not read (not cited): Bolton & Hand 2002, "Statistical fraud detection: a review", Statistical Science — Project Euclid returned a bot-check page to curl and an empty page to the fetch tool; no other legitimate full-text copy found, so it is not cited. Dal Pozzolo et al. 2015 on undersampling and calibration was not read. No notes from the user's Obsidian vault were consulted.

## Key claims

1. Dal Pozzolo et al. name three challenges of card fraud detection: concept drift (customer habits and fraud strategies change), class imbalance (genuine transactions far outnumber frauds) and verification latency (only a small set of transactions is checked in time). [dalpozzolo Abstract, §I]
2. In their two European e-commerce data sets (more than 75 million transactions over three years), frauds account for about 0.2% of all transactions. [dalpozzolo Abstract, §VI-A]
3. The handbook says fraudulent transactions are typically well under 1% of real data, and can be as low as 0.01%. [handbook §2.4; §6.1]
4. A real fraud-detection system has five layers: terminal checks, transaction-blocking rules, scoring rules, a data-driven model, and human investigators; the first four are automatic. [dalpozzolo §II-A; handbook §2.3]
5. Blocking rules are expert-written if-then rules applied in real time; they must be fast and very precise. Scoring rules are expert-written too and assign a fraud score; they only catch already-known fraud strategies, are subjective, and (per the handbook) hard to maintain. [dalpozzolo §II-A.2–3; handbook §2.3]
6. The data-driven model estimates a fraud probability from a feature vector that includes aggregated features (e.g., a customer's average spending, number of transactions per day, location of previous purchases), computed by "feature augmentation". [dalpozzolo §II-A.4, §II-B]
7. Investigators can check only a few alerts per day; they call cardholders and label the alerted transactions. The primary goal of the model is to return precise alerts, since investigators may ignore alerts when there are too many false alarms. [dalpozzolo §II-A.5; handbook §2.3]
8. Labels come in two kinds: a few recent "feedbacks" from investigated alerts, and "delayed" labels for the vast majority, which arrive after cardholder disputes or after a period (e.g., one month) after which undisputed transactions are taken as genuine. [dalpozzolo §II-C]
9. Feedbacks are not a random sample: they are the transactions the current model found most suspicious, so a model trained on them faces sample selection bias. [dalpozzolo §I, §IV-C.3, §V]
10. Most of the literature unrealistically assumes every label is available the next day. [dalpozzolo §I, §IV-C.3, §VII]
11. Dal Pozzolo et al. formalise alerts as the k most risky transactions of the day and measure alert precision P_k = TP/k; they prefer card precision (counting each card once, since investigators check all recent transactions of a card). [dalpozzolo §III Eqs. 1, 4, 5]
12. Global measures such as AUC, and cost-based measures, ignore that only a few alerts can be checked each day. [dalpozzolo §I, §IV-B]
13. The maximum achievable precision at k is below 1 when there are fewer than k frauds that day; the normalised card precision divides by that maximum (example: 40 of 100 checked cards fraudulent, 50 fraudulent cards in total: CP = 0.4, NCP = 0.8). [dalpozzolo §III Eq. 6; handbook §4.4]
14. The handbook calls the misclassification error a poor metric: with 0.1% fraud, predicting "genuine" for everything already gives high accuracy (the handbook states 0.99). It also reports that AUC is the de facto metric but has been shown to be misleading for highly imbalanced problems, with PR curves and average precision recommended instead. [handbook §4.1]
15. Their learning strategy trains one classifier on recent feedbacks and one on delayed labels and averages their posteriors with weight α (they use α = 0.5; an adaptive α did not beat 0.5). [dalpozzolo §V Eqs. 7–9, §VI-F]
16. Separating feedbacks from delayed samples gave higher alert precision than pooling them; the feedback-only classifier ranked all transactions badly by AUC, while a classifier trained on all recent transactions ranked best by AUC — the best model by AUC is not the best by precision at k. [dalpozzolo §VI-C]
17. A classifier trained on the most recent (ideal, fully labelled) transactions beat one trained on δ-days-old transactions, which the authors read as evidence of a nonstationary stream; a never-updated static model was compared with updated ones to show concept drift over 10 months of 2014–2015 data. [dalpozzolo §VI-C, §VI-D]
18. With artificial abrupt drift (juxtaposed months), card precision fell 7.7% for their aggregated model versus 12.5% for the delayed-only sliding-window model. [dalpozzolo §VI-D]
19. Importance weighting (w = P(s=1)/P(s=1|x,y)) did not fix the selection bias of feedbacks, because selection probability and fraud probability are highly correlated; it did work in a sanity check where selection depended only on x (amount above a threshold, covariate shift). [dalpozzolo §VI-E Eq. 10]
20. Drift adaptation is active (change detection triggers retraining) or passive (continuous updating, e.g., sliding windows or ensembles); the model is usually retrained once a day. [dalpozzolo §II-D, §IV-C.2]
21. Fraud detection is a "cat and mouse game": fraudsters move to new vulnerabilities as old ones are fixed. Card-not-present fraud accounted for 54% of fraud losses in 2018 while less than 15% of purchase volume, per the 2019 Nilson Report as cited by the handbook. [handbook §2.2]
22. Validation must respect time: training and validation sets are separated by a delay period equal to the label delay, older blocks may be dropped due to drift, and the validation period has the same length as the test period. [handbook §5.2]
23. Prequential validation repeats hold-out validation while shifting the training and validation windows back in time, giving confidence intervals; the handbook prefers it for model selection, at higher computational cost. [handbook §5.2]
24. In the handbook's simulated data, AUC on validation pointed to a tree depth of 50, which performed poorly on the test set, while average precision and card precision followed the test trends better under prequential validation. [handbook §5.2]
25. Imbalanced learning techniques split into cost-sensitive methods and resampling (undersampling, oversampling, or both). [handbook §6.1; dalpozzolo §IV-C.1]
26. Cost-based methods that make missed frauds expensive (e.g., proportional to the amount) push the classifier toward false alerts, while investigators need precise alerts. [dalpozzolo §IV-C.1]
27. In Dal Pozzolo et al.'s experiments, each tree of a 100-tree random forest is trained on a balanced bootstrap that undersamples genuine transactions. [dalpozzolo §V-A]
28. Removing the card ID from the features matters: a model that sees it could learn to flag repeat frauds on the same card in historical data, which a real system blocks after the first detection. [dalpozzolo §VI-A]
29. Only one public real card-fraud data set exists (released on Kaggle by the authors' team in 2016; two days, obfuscated features), per the handbook. [handbook §2.4]

## Equations

Precision at k for day d (handbook §4.4; Dal Pozzolo Eq. 4):
$$P@k(d)=\frac{\lvert\mathcal A_d^{\text{fraud}}\rvert}{k}$$
𝒜_d: the k alerts of day d; 𝒜_d^fraud: those that are fraud. Averaged over days.

Aggregated posterior (Dal Pozzolo Eq. 9):
$$P_{A}(+\mid x)=\alpha\,P_{F}(+\mid x)+(1-\alpha)\,P_{D}(+\mid x)$$
P_F: classifier on recent investigator feedback; P_D: classifier on delayed labels; α ∈ [0,1], 0.5 in the paper.

Importance weight (Dal Pozzolo Eq. 10):
$$w=\frac{P(s=1)}{P(s=1\mid x,y)}$$
s = 1 if a transaction is in the feedback set.

## Worked example (example.py; synthetic, seed 19 chosen as the batch number, not tuned; ~2 s)

World: 100 days × 10,000 transactions, 6 Gaussian features; each transaction is fraud with probability 0.002. Fraud transactions are shifted by a mean vector with a stable part (1.5 on feature 3) and a moving part of length 4.0 that rotates by 0.6π over 100 days (fraudsters changing tactics). Genuine traffic has a weekly cycle on feature 4. Model: logistic regression by Newton's method, trained on all frauds plus 5% of genuine rows (undersampling). Alert budget k = 20 per day.

Printed numbers:
- mean frauds per day 19.6; fraud share 0.0020; accuracy of "never fraud" 0.9980; random alerts precision about 0.002.
- Three estimates after training on days 0–69: random 70/30 transaction split, P@6 on 30% of each day (6 = 30% of 20): 0.695; time split (train 0–48, 7-day gap, validate 56–69), P@20: 0.546; deployment (model of days 0–62, used on days 70–99 without retraining): P@20 0.325.
- Retraining frequency on days 40–99, labels 7 days late, 28-day window: never 0.348 (418 of 1166 frauds caught); every 30 days 0.577 (692); every 7 days 0.700 (840); daily 0.719 (863).
- Label delay with daily retraining: 0 days 0.755; 7 days 0.719; 28 days 0.549.

Interpretation: accuracy is useless at this base rate. A random split lets the model train on the same fraud pattern it is tested on and overstates deployed precision (0.695 vs 0.325). A time split with a delay gap is closer but still optimistic if the model is then left alone while drift continues. Retraining more often and getting labels sooner both help under drift; the 0-day delay line is not achievable in practice (it assumes every transaction is labelled the next day). The toy does not simulate the alert–feedback selection bias; that is described from the paper.

## Exercises (with answers)

1. (Understanding) Why do Dal Pozzolo et al. call investigator feedback a biased training set? Answer: it contains only cards the current model ranked most suspicious, so its fraud share and feature distribution differ from daily traffic (sample selection bias); a model trained only on it learns the high-risk region and ranks the bulk of genuine traffic poorly (their feedback-only classifier had the worst AUC).
2. (Hand calculation) A team checks k = 50 alerts on a day with 30 frauds. 24 of the alerts are fraud. What are P@50, the maximum achievable P@50, the normalised value, and recall? Answer: P@50 = 24/50 = 0.48; maximum = 30/50 = 0.60; normalised = 0.48/0.60 = 0.80; recall = 24/30 = 0.80.
3. (Boundary) A model has higher AUC than another but lower precision at k = 20. Which should a team with 20 daily checks prefer, and when might the answer change? Answer: the one with higher P@20, because only the top 20 are ever acted on; AUC averages over all thresholds, most of which are irrelevant. If the budget grows a lot, or the score is also used for other decisions (e.g., automatic blocking at another threshold), evaluate at those operating points too.
4. (Evidence judgment) In the toy, a random split reports P@6 = 0.695 but the deployed model gets 0.325. List two reasons. Answer: the random split trains on transactions from the same days (same fraud pattern) as the test set, so drift is invisible; and it ignores the label delay, i.e., uses labels that would not yet exist. Use a time split with a delay gap, or prequential validation.
5. (Transfer) An online marketplace wants to detect fake seller accounts; reviewers can audit 200 accounts a week and confirmed cases surface only after buyer complaints, often weeks later. Design the evaluation. Answer: rank accounts weekly and report precision at 200 (and recall where known) per week; split by time with a gap at least as long as the typical complaint delay; validate prequentially over several past weeks; keep audited accounts and late complaints as separate label sources and watch for selection bias; retrain on a schedule and compare against a never-retrained baseline.

## Chinese terminology

| English | Chinese |
|---|---|
| fraud detection | 欺诈检测 |
| fraud detection system (FDS) | 欺诈检测系统 |
| transaction / card | 交易 / 卡 |
| class imbalance | 类别不平衡 |
| concept drift | 概念漂移 |
| verification latency / label delay | 核实延迟 / 标签延迟 |
| delayed labels | 延迟标签 |
| investigator | 调查员 |
| alert | 警报 |
| alert budget | 警报预算 |
| feedback (investigator labels) | 反馈（调查员给出的标签） |
| alert–feedback interaction | 警报–反馈交互 |
| sample selection bias | 样本选择偏差 |
| importance weighting | 重要性加权 |
| precision at k / card precision | 前 k 精确率（P@k）/ 卡片精确率 |
| blocking rule / scoring rule | 拦截规则 / 评分规则 |
| data-driven model | 数据驱动模型 |
| feature augmentation (aggregated features) | 特征增强（聚合特征） |
| undersampling | 欠采样 |
| time-ordered split / prequential validation | 按时间切分 / 前序验证（prequential validation） |
| card-not-present fraud | 无卡交易欺诈 |
| sliding window | 滑动窗口 |

## Pitfalls for the writer

- The 0.2% figure is for Dal Pozzolo et al.'s two data sets; the handbook's ranges ("well under 1%", "as low as 0.01%") are general statements. Do not present one rate as universal.
- The 54%/15% card-not-present figures are the 2019 Nilson Report as cited by the handbook; we did not read the report.
- The 7.7% vs 12.5% result is on artificially juxtaposed months.
- The importance-weighting result is the authors' interpretation of their experiment.
- Toy numbers are synthetic and only show direction; the "0-day delay" line is an unattainable reference.
- Do not describe or imply specific companies' systems beyond the paper's industrial partner (Worldline is named in the paper as an author affiliation; the handbook calls Worldline its industrial partner).
- Bolton & Hand 2002 was not read; do not cite it.

## Checker corrections (independent check, 2026-12-04)

- Dal Pozzolo et al. §IV-C.2 give holidays as the example of changing customer behaviour; seasons are not mentioned. The article now says "for example during holidays".
- In the example's retraining comparison the largest gain is from never retraining to retraining every 30 days (0.348 to 0.577), not from monthly to weekly (0.577 to 0.700); the article now says so.
- Dal Pozzolo et al.'s explanation of why importance weighting failed on feedbacks is stated as their belief; the article now marks it as their reading in the theory section too.
