# concept-drift — fact sheet (batch 018)

## Scope

**This article answers:** what concept drift is (a change over time in the joint distribution P(x, y), and in particular in the relationship P(y|x) between inputs and the target), how it differs from virtual drift (a change in P(x) alone) and from label shift (a change in the class priors P(y) with P(x|y) fixed), the shapes drift takes over time (sudden, incremental, gradual, recurring; outliers are not drift), why input-only drift tests cannot see a pure P(y|x) change, how detectors that watch a model's error rate work (DDM from Gama et al. 2004; ADWIN from Bifet & Gavaldà 2007), how label shift can be estimated and corrected from unlabelled data with a black-box classifier (BBSE, Lipton, Wang & Smola 2018), and how models adapt (fixed and adaptive windows, example weighting, retraining on alarm, keeping models for recurring concepts), with the trade-off between reacting fast and being robust to noise. A synthetic stream shows all of these.

**Neighbouring topics (catalogue IDs):**
- Published, link: `ml-lifecycle` (its toy compares retraining schedules and alarm-triggered retraining on a stream with combined covariate and concept drift; do not repeat), `domain-adaptation` (covariate, label and conditional shift as adaptation assumptions; importance weighting), `online-learning` (predict-then-update protocol and regret; Hedge), `imbalanced-learning` (class priors), `training-pipelines`, `model-registry`, `model-serving`, `hypothesis-testing`, `multiple-testing`, `importance-sampling`, `uncertainty-calibration`, `confidence-intervals`.
- Batch-018 siblings or later, inline code only: `data-drift` (statistics of detecting P(x) change: KS, MMD, PSI; this article only uses one KS test to show its blind spot), `ml-monitoring` (what to watch and alert on), `out-of-distribution`, `continual-learning` (catastrophic forgetting; not covered here), `model-rollback`.

## Kind and level

`concept`, level `intermediate`.

## Sources actually read (2026-12-04)

| ID | What was read |
|---|---|
| `gama-concept-drift-survey-2014-scoped-018` (new) | J. Gama, I. Žliobaitė, A. Bifet, M. Pechenizkiy, A. Bouchachia, "A Survey on Concept Drift Adaptation". Published in ACM Computing Surveys 46(4), April 2014, DOI 10.1145/2523813 (journal details from the Crossref record for that DOI; the ACM page was not opened). Read the authors' accepted manuscript hosted at TU Eindhoven (win.tue.nl/~mpechen/publications/pubs/Gama_ACMCS_AdaptationCD_accepted.pdf; running header "ACM Computing Surveys, Vol. 1, No. 1, Article 1, January 2013", 35 pp.), pdftotext. Read in full: abstract, §1, §2 (2.1 setting and definitions incl. Eqs. 1–2, real vs virtual drift, Fig. 1; 2.2 patterns of change, Fig. 2; 2.3 requirements; 2.4 online adaptive learning procedure, Fig. 3; 2.5 applications), §3 (3.1 memory incl. windows, abrupt and gradual forgetting; 3.2 change detection incl. 3.2.1 SPRT/CUSUM/Page-Hinkley, 3.2.2 SPC/DDM and EWMA, 3.2.3 two-window methods and ADWIN, 3.2.4 contextual; Tables II–III; 3.3 learning: retraining vs incremental, blind vs informed, global vs local replacement, ensembles, recurring concepts; 3.4 loss estimation; 3.5 discussion on label delay), §4.1 metrics incl. detection criteria (probability of true detection, false alarms, delay), §4.2 opening and 4.2.1 holdout, prequential, controlled permutations. Not read: §4.2.2–4.3 in detail, §5, appendix algorithms. Page locators below use the manuscript's "1:N" page numbers. |
| `lu-concept-drift-review-2018-scoped-018` (new) | J. Lu, A. Liu, F. Dong, F. Gu, J. Gama, G. Zhang, "Learning under Concept Drift: A Review", arXiv:2004.05785v1 (13 Apr 2020); arXiv lists related DOI 10.1109/TKDE.2018.2876857 (IEEE TKDE). pdftotext. Read: abstract, §1 (incl. framework Fig. 2: detection, understanding, adaptation), §2.1 (definition, three sources of drift, Fig. 3), §2.2 (four types, Fig. 4; intermediate concepts), §3.1 (four-stage detection framework, Fig. 5) and the opening of §3.2. Not read: §3.2.1 onward (algorithm catalogue), §§4–8, dataset lists. |
| `gama-ddm-2004-scoped-018` (new) | J. Gama, P. Medas, G. Castillo, P. Rodrigues, "Learning with Drift Detection", SBIA 2004, LNCS 3171, pp. 286–295 (bibliographic details from the Gama et al. survey's reference list and the Crossref record for DOI 10.1007/978-3-540-28645-5_29). Read the 10-page author copy hosted at the University of Aveiro (sweet.ua.pt/gladys/Papers/GamaMedasCastilloRodriguesSBIA04.pdf), pdftotext, in full: abstract, §1 (contexts; gradual and abrupt change), §2 (blind windows/weights vs detect-then-adapt; window size dilemma), §3 (the method: Bernoulli error, s_i, p_min/s_min, warning at 2s, drift at 3s, n > 30, new model from k_w, false alarm when error falls after warning), §4 (eight artificial datasets, Table 1 caption; ELEC2 with Table 2 values; ADULT no drift detected), §5. Table 1 cell values not reliably extracted and not used. Cited by section. |
| `bifet-adwin-2007-scoped-018` (new) | A. Bifet, R. Gavaldà, "Learning from Time-Changing Data with Adaptive Windowing", SIAM SDM 2007, pp. 443–448 (venue and pages from the Gama survey's reference list). Read the authors' 6-page version dated 17 October 2006 hosted at UPC (cs.upc.edu/~gavalda/papers/adwin06.pdf), pdftotext: abstract, §1, §2 (comparison with Gama's DDM: prefix vs all splits), §3.1–3.3 (setting, ADWIN algorithm Fig. 1, cut with δ′, Theorem 3.1 false-positive/false-negative bounds, Bernstein-style cut Eq. 3.1 with δ′ = δ/ln n, behaviour on abrupt change at t=1000 cut 10 steps later and on gradual slope; ADWIN2 buckets, Theorem 3.2), §4 text (false-positive experiment, estimator comparison, change-detection comparison with Gama's method incl. the observation that DDM detects more changes early on), §5 text (Naive Bayes "outside" vs "inside"; ELEC2). Table cell values not used. This is the pre-publication author version; the SDM proceedings version was not opened. |
| `lipton-bbse-2018-scoped-018` (new) | Z. C. Lipton, Y.-X. Wang, A. J. Smola, "Detecting and Correcting for Label Shift with Black Box Predictors", ICML 2018 (PMLR 80), arXiv:1802.03916v3 (26 Jul 2018), pdftotext. Read: abstract, §1, §2, §3 (assumptions A.1–A.3), §4 (Lemma 1, Eq. 1, matrix form, estimators, Proposition 2, Theorem 3 and its discussion; proof skimmed), §5.1 BBSD (Propositions 4–5), §5.2 BBSC (Algorithm 1, clipping negative weights), §6 (simulation protocols, MNIST detection, weight estimation and correction, CIFAR-10, KMM baselines; values only from figure captions), §7 discussion (training-set construction, sporadic shift, known predictor, degenerate confusion matrices, streaming future work). Not read: appendices. |

Notes consulted for orientation only: none from the user's Obsidian vault (no matching note set for drift).

Primary sources NOT read (cite only as reported, or not at all): Schlimmer & Granger 1986 and Widmer & Kubat 1996 (origin of the term, as reported by Gama §1 and Lu §2.1); Page 1954 CUSUM/Page-Hinkley (only as described in Gama §3.2.1); Klinkenberg 2004 exponential weighting (as described in Gama §3.1.2); Kifer et al. 2004 two-window tests; Saerens et al. 2002 EM prior adjustment (named in BBSE §2 only); Moreno-Torres et al. 2012 dataset-shift taxonomy.

## Key claims

1. Gama et al. describe concept drift as an online supervised setting in which the relation between input data and the target variable changes over time. [Gama abstract, §1]
2. Formally, concept drift between times t0 and t1 means the joint distribution differs: there is an x with p_t0(x, y) ≠ p_t1(x, y). [Gama §2.1 Eq. 2; Lu §2.1]
3. The change can be in the class priors p(y), in the class-conditional p(x|y), and as a result in the posterior p(y|x) that drives predictions; Gama et al. use Bayes' rule p(y|x) = p(y)p(x|y)/p(x). [Gama §2.1 Eq. 1 and list]
4. Real concept drift is a change in p(y|x), with or without a change in p(x); virtual drift is a change in p(x) that leaves p(y|x) unchanged (the term has had several meanings; Gama et al. adopt this one). Only changes that affect the prediction decision require adaptation. [Gama §2.1]
5. Gama et al.'s news example: a change in writing style is virtual drift; more articles about dwelling houses with the same user interest is a change in priors; the user starting to look for holiday homes instead is real concept drift. [Gama §2.1]
6. Lu et al. split drift into three sources by the factorisation P_t(X, y) = P_t(X) P_t(y|X): source I changes only P(X) (virtual), source II changes only P(y|X) (actual drift, moves the decision boundary), source III changes both. [Lu §2.1, Fig. 3]
7. Over time drift may be sudden/abrupt (switch to a new concept), incremental (many intermediate concepts, e.g. a sensor slowly wearing), gradual (the new concept appears more and more often while the old one still returns for a while), or recurring (an earlier concept comes back, e.g. seasonal); a one-off outlier is not drift and needs no adaptation. [Gama §2.2, Fig. 2; Lu §2.2, Fig. 4]
8. Most adaptive methods assume a subset of drift types, often sudden non-recurring drift, while real data mix types. [Gama §2.2]
9. Techniques for real concept drift typically need feedback about predictive performance (labels); changes in priors, virtual drift and novelty can often be tracked without labels. A pure p(y|x) change is not visible from the input distribution. [Gama §2.1]
10. Requirements: detect drift and adapt as soon as possible, distinguish drift from noise, and operate within the example arrival time and fixed memory. [Gama §2.3]
11. The online adaptive loop is predict, diagnose when the true label arrives (loss), update; labels may arrive late or not at all. [Gama §2.4, Fig. 3; §3.5 (credit-scoring labels after one year)]
12. Fixed sliding windows face a size dilemma: small windows react fast but are noisy in stable periods; large windows are accurate when stable but slow to react. [Gama §3.1.1; DDM §2; ADWIN §1]
13. Gradual forgetting weights examples by age, for example exponentially w = exp(−λj) for an example seen j steps ago; λ = 0 weights all examples equally. [Gama §3.1.2]
14. Windows assume recency equals relevance; this fails when data are noisy, when concepts recur, or when slow change lasts longer than the window. [Gama §3.1.1]
15. Blind adaptation retrains on a schedule without detecting change and forgets at a constant speed; informed adaptation reacts to a trigger such as a change detector. [Gama §3.3.2; DDM §2]
16. DDM treats each prediction as a Bernoulli trial; with error rate p_i after i examples and s_i = sqrt(p_i(1 − p_i)/i), it keeps the minimum of p_i + s_i (p_min, s_min), signals a warning when p_i + s_i ≥ p_min + 2 s_min (about 95% confidence) and drift when p_i + s_i ≥ p_min + 3 s_min (about 99%), using the normal approximation for more than 30 examples. [DDM §3; Gama §3.2.2]
17. On drift, DDM declares a new context from the warning point k_w and learns a new model from the examples since k_w; a warning followed by a falling error is treated as a false alarm. It can wrap any learner. [DDM abstract, §3, §5]
18. In DDM's experiments the method also never signalled drift on the ADULT census data, which the authors treat as evidence of robustness to false alarms; on ELEC2 the text says its 1-day test error equalled the infeasible best-segment lower bound (Table 2 extraction shows 0.104 for that bound; the other cells did not extract cleanly, so no further values are used). [DDM §4, Table 2] (Use cautiously; single-dataset result.)
19. ADWIN keeps a variable-length window of recent values (for example 0/1 errors) and drops the older part whenever some split into an older and a newer sub-window shows means differing by more than a threshold ε_cut, so the window grows when stable and shrinks after change. [ADWIN §1, §3.2, Fig. 1; Gama §3.2.3]
20. ADWIN's guarantees: if the mean is constant, the probability of shrinking at a step is at most δ; if two parts differ by more than 2ε_cut, it shrinks with probability 1 − δ. The practical cut uses the window variance (a Bernstein-style bound) with δ′ = δ/ln n. [ADWIN Theorem 3.1, Eq. 3.1]
21. Because ADWIN tests all splits, it can detect a sudden change after T stable steps without waiting for the whole history to be outweighed, unlike DDM, which compares against the best prefix; Bifet & Gavaldà report that DDM detects many more changes early on when its window is small. [ADWIN §2, §4]
22. ADWIN2 stores the window in exponential-histogram buckets with O(log W) memory and update time. [ADWIN §3.3, Theorem 3.2; Gama §3.2.3, Table II]
23. Change detectors are evaluated by probability of true detection, false-alarm rate (or average run length between false alarms) and detection delay, measured on synthetic data where drift times are known. [Gama §4.1]
24. Prequential (interleaved test-then-train) evaluation tests each example before using it for training. [Gama §4.2.1]
25. For recurring concepts, storing old models and reusing them can beat retraining from scratch. [Gama §3.3.3]
26. Label shift assumes p(x|y) = q(x|y) while q(y) may differ from p(y); covariate shift assumes p(y|x) fixed. Label shift fits anticausal settings such as diagnosis (diseases cause symptoms). [BBSE §1, §3 A.1]
27. Under label shift, for any fixed classifier f, q(ŷ) = Σ_y p(ŷ, y) w(y) with w(y) = q(y)/p(y); in matrix form μ_ŷ = C_ŷ,y w, so w can be estimated as Ĉ⁻¹ μ̂_ŷ from a labelled source holdout (confusion matrix) and unlabelled target predictions, and q̂(y) = diag(ν̂_y) ŵ. [BBSE §4, Lemma 1, Eq. 1]
28. BBSE needs the expected confusion matrix to be invertible and every target class present in the source; it works even if f is biased, inaccurate or uncalibrated; the error bound grows with ‖w‖ and shrinks with the smallest singular value of the confusion matrix and with sample size. [BBSE abstract, §3 A.2–A.3, Theorem 3]
29. Testing whether the distribution of f(x) changed (BBSD) is a one-dimensional test that, under label shift, is equivalent to testing q(y) = p(y). [BBSE §5.1, Prop. 4]
30. BBSC corrects the classifier by importance-weighted ERM with weights ŵ(y), clipping negative weights to 0; for sporadic shift the authors suggest correcting only when a shift is detected. [BBSE §5.2 Algorithm 1, §7]

## Equations

Concept drift (Gama Eq. 2; Lu §2.1):
$$\exists\,x:\quad p_{t_0}(x,y)\neq p_{t_1}(x,y),\qquad p_t(x,y)=p_t(x)\,p_t(y\mid x)$$

Bayes' rule linking the parts (Gama Eq. 1):
$$p(y\mid x)=\frac{p(y)\,p(x\mid y)}{p(x)}$$

DDM rules (DDM §3):
$$s_i=\sqrt{\frac{p_i(1-p_i)}{i}},\qquad \text{warning: } p_i+s_i\ge p_{\min}+2s_{\min},\qquad \text{drift: } p_i+s_i\ge p_{\min}+3s_{\min}$$

ADWIN cut (Bifet & Gavaldà Eq. 3.1):
$$\varepsilon_{\text{cut}}=\sqrt{\frac{2}{m}\,\sigma_W^2\ln\frac{2}{\delta'}}+\frac{2}{3m}\ln\frac{2}{\delta'},\qquad m=\frac{1}{1/n_0+1/n_1},\qquad \delta'=\frac{\delta}{\ln n}$$
n0, n1: lengths of the older and newer sub-windows; n = n0 + n1; σ²_W: variance of values in the window (for 0/1 errors μ(1 − μ)); drop the older part when |μ̂0 − μ̂1| ≥ ε_cut.

Exponential forgetting (Gama §3.1.2):
$$w(j)=e^{-\lambda j}$$

BBSE (Lipton et al. Eq. 1 and estimator):
$$q(\hat y)=\sum_{y}p(\hat y,y)\,w(y),\qquad \hat w=\hat C^{-1}\hat\mu_{\hat y},\qquad \hat q(y)=\hat p(y)\,\hat w(y)$$

## Worked example (example.py; synthetic, seed 2014, ~1 s)

Inputs x ~ N(0, I₂) at all times. Concepts: A boundary x1 + x2 > 0, B x1 − x2 > 0, C −x1 + x2 > 0; 5% of labels flipped. Model: logistic regression (Newton).

1. Sudden A→B at t = 2000; KS test on 1000 inputs before vs after: x1 D = 0.041, p = 0.36; x2 D = 0.053, p = 0.12. Static model error 0.055 before, 0.508 after.
2. 20 runs per stream, 4000 steps, change starts at 2000 (gradual = B with rising probability over 1000 steps; incremental = boundary rotates 90° over 1000 steps; recurring = B for 1000 steps then A). DDM as in the paper (warm-up 30; minimum updated only when s > 0); ADWIN with δ = 0.002, checks every 16 steps, sub-windows ≥ 16.
   - No drift: DDM 33 false alarms in 80000 steps (22 of them at t < 500); ADWIN 0.
   - Sudden: DDM 20/20, mean delay 60, 21 false alarms before the change (17 at t < 500); ADWIN 20/20, delay 33, 0.
   - Gradual: DDM 20/20, 348, 25 (17); ADWIN 20/20, 313, 0.
   - Incremental: DDM 20/20, 339, 16 (12); ADWIN 20/20, 345, 0.
   - Recurring: DDM 20/20, 53, 28 (17); ADWIN 20/20, 33, 0.
3. One stream of 6000: A (to 1499), B (1500–2999), A again (3000–4499), gradual A→C over 4500–4999 then C. Prequential error by segment (A 300–1499 / B / A / A→C / all):
   - static 0.057 / 0.519 / 0.052 / 0.429 / 0.275
   - all data, retrain every 100: 0.061 / 0.391 / 0.229 / 0.526 / 0.314
   - window 200: 0.069 / 0.124 / 0.118 / 0.129 / 0.112
   - window 1000: 0.061 / 0.218 / 0.210 / 0.210 / 0.181
   - exponential decay λ = 0.005 (half-life ≈ 139 examples): 0.068 / 0.128 / 0.129 / 0.135 / 0.118
   - DDM, retrain on examples since warning: 0.057 / 0.099 / 0.100 / 0.219 / 0.122
   - DDM + model pool (reuse a stored model if its error on recent examples < 0.2): 0.057 / 0.099 / 0.065 / 0.207 / 0.110
4. Label shift, three Gaussian classes (means (0,0), (2,0), (0,2), unit variance), priors (0.5, 0.3, 0.2) → (0.2, 0.3, 0.5); 4000 each for training, source holdout, target. Predicted-class shares on target 0.36 / 0.274 / 0.365 (naive). BBSE ŵ = 0.39 / 0.998 / 2.499; q̂ = 0.192 / 0.307 / 0.502 (L1 error 0.016). Target accuracy: unweighted 0.749, BBSE-weighted 0.815, true weights 0.817.

Interpretation: input tests see nothing when only P(y|x) moves; error-based detectors need labels. ADWIN at δ = 0.002 had no false alarms and the shortest delays for abrupt change; DDM's false alarms cluster right after start or reset, when its estimates rest on few examples (consistent with Bifet & Gavaldà's remark). Slow drift (gradual, incremental) takes both detectors hundreds of examples. No single window wins: the long window and the all-data model are slow after each switch; the short window is a little worse while stable (0.069 vs 0.057) but best on the slow move to C; DDM is best after sudden switches but worse than a short window on the gradual mixture; a model pool helps when A recurs (0.100 → 0.065). BBSE recovers priors close to the truth, while raw predicted shares are biased toward the source; correcting with ŵ recovers nearly all of the accuracy available with the true weights.

## Exercises (with answers)

1. (Understanding) A spam filter's input word frequencies are unchanged, but users start marking newsletters as spam. Which kind of drift is this and which monitor sees it? Answer: real concept drift (p(y|x) changes, p(x) fixed); only label-based monitoring (error rate, user feedback) can see it; an input drift test cannot.
2. (Hand calculation, DDM) After 200 examples a model has 12 errors and this is the recorded minimum. At 300 examples it has 27 errors; at 320 it has 33. What does DDM signal? Answer: p_min = 0.06, s_min = sqrt(0.06·0.94/200) = 0.0168; warning level 0.0936, drift level 0.1104. At 300: p = 0.09, s = 0.0165, p + s = 0.1065 → warning. At 320: p = 0.1031, s = 0.0170, p + s = 0.1201 → drift; DDM retrains from the warning point.
3. (Hand calculation, BBSE) Two classes, source p(y) = (0.5, 0.5), joint confusion matrix on source holdout rows = predicted, columns = true: [[0.45, 0.10], [0.05, 0.40]]; on target the classifier predicts class 1 for 30% and class 2 for 70%. Estimate w and q. Answer: solve 0.45w1 + 0.10w2 = 0.30, 0.05w1 + 0.40w2 = 0.70; det = 0.175; w1 = (0.12 − 0.07)/0.175 = 0.286, w2 = (0.315 − 0.015)/0.175 = 1.714; q = (0.143, 0.857). The naive predicted share 0.70 underestimates class 2.
4. (Boundary) Why can a fixed window of 200 beat DDM on the A→C segment, and when would it lose? Answer: during a gradual mixture the error rises slowly and noisily, so DDM signals late and retrains on a short mixed sample; a short sliding window keeps tracking. In long stable stretches the short window is noisier (0.069 vs 0.057 in segment A) and it forgets a recurring concept that a model pool could reuse.
5. (Transfer) A credit model's default labels arrive after 12 months. Which tools fit? Answer: error-rate detectors (DDM, ADWIN) are useless for the first year; watch inputs and predictions (`data-drift`), score-distribution tests (BBSD), and if label shift is plausible (default rate moves, applicant profile per class stable) estimate the new default rate with BBSE; plan retraining windows by the label delay; label a sample early where possible.

## Chinese terminology

| English | Chinese |
|---|---|
| concept drift | 概念漂移 |
| real (actual) concept drift | 真实概念漂移 |
| virtual drift | 虚拟漂移 |
| label shift / prior probability shift | 标签偏移 / 先验概率偏移 |
| covariate shift | 协变量偏移 |
| joint / conditional / marginal distribution | 联合 / 条件 / 边缘分布 |
| class prior | 类别先验 |
| posterior | 后验 |
| decision boundary | 决策边界 |
| sudden / abrupt drift | 突变漂移 |
| incremental drift | 增量漂移 |
| gradual drift | 渐变漂移 |
| recurring concepts | 反复出现的概念（复现概念） |
| outlier | 离群值 |
| error rate | 错误率 |
| drift detector | 漂移检测器 |
| warning level / drift level | 警告水平 / 漂移水平 |
| detection delay | 检测延迟 |
| false alarm | 误报 |
| sliding window / adaptive window | 滑动窗口 / 自适应窗口 |
| forgetting, fading factor | 遗忘、衰减因子 |
| blind / informed adaptation | 盲适应 / 知情适应 |
| model pool | 模型池 |
| prequential evaluation (test-then-train) | 前序评估（先测后训） |
| confusion matrix | 混淆矩阵 |
| importance weighting | 重要性加权 |
| black box shift estimation (BBSE) | 黑箱偏移估计（BBSE） |
| label delay | 标签延迟 |

## Pitfalls for the writer

- Gama's DDM thresholds 2 and 3 standard deviations are the paper's settings; "95%" and "99%" are their stated confidence levels under a normal approximation.
- The ADWIN version read is the 2006 author preprint of the SDM 2007 paper; cite as Bifet & Gavaldà (SDM 2007) and say the preprint was read.
- Our ADWIN checks every 16 steps with sub-windows ≥ 16 (a simplification, like the "clock" in later implementations); it is the exact-split ADWIN with the Eq. 3.1 cut, not ADWIN2's bucket structure. Delays are therefore multiples of the 16-step check grid.
- Our DDM change: minimum updated only when s > 0 (avoids an instant alarm when the first 30 predictions have no errors). Mention as our implementation choice.
- Detection numbers come from one toy, one model and one δ; they are not a benchmark. ADWIN's zero false alarms depend on δ = 0.002.
- DDM's ELEC2 and ADULT results are single-dataset claims from the original paper.
- Label shift changes p(y|x) through the prior (Bayes' rule); it is a special, correctable case. BBSE's guarantees need A.1–A.3; under real concept drift BBSE's assumption fails.
- Do not teach KS/MMD/PSI in depth (that is `data-drift`) nor retraining schedules with cost (that is `ml-lifecycle`).
